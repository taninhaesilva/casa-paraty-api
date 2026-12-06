"""
Casa Paraty API

API para controlar o aluguel de temporada de uma casa em Paraty:
cadastrar reservas (de Airbnb, Booking ou diretas), anotar despesas
e ver se o mês deu lucro ou prejuízo.

Este arquivo tem as rotas. Ele usa:
  - model/   -> as tabelas e a conexão com o banco (SQLAlchemy)
  - schemas/ -> o formato dos dados (e a documentação do Swagger)
  - logger   -> registra o que acontece no Terminal e em log/api.log
"""
from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from logger import logger
from model import Despesa, Reserva, Session
from schemas import *

info = Info(title="Casa Paraty API", version="1.0.0",
            description="Controle de reservas, despesas e lucro de uma casa de temporada.")
app = OpenAPI(__name__, info=info)
CORS(app)  # libera o front-end (o index.html aberto no navegador) a chamar a API

# Comissão (%) que cada plataforma cobra. Reserva direta não tem comissão.
COMISSOES = {"Airbnb": 15, "Booking": 15, "Direto": 0}

# Etiquetas que agrupam as rotas na tela do Swagger
documentacao_tag = Tag(name="Documentação", description="Escolha do estilo de documentação: Swagger, Redoc ou RapiDoc.")
reserva_tag = Tag(name="Reserva", description="Cadastro, consulta, edição e exclusão de reservas.")
despesa_tag = Tag(name="Despesa", description="Cadastro, consulta, edição e exclusão de despesas.")
resumo_tag = Tag(name="Resumo", description="Lucro ou prejuízo do período.")


# ====== DOCUMENTAÇÃO ======

@app.get("/", tags=[documentacao_tag])
def home():
    """Redireciona para /openapi, onde você escolhe o estilo de documentação."""
    return redirect("/openapi")


# ====== RESERVAS ======

@app.post("/reserva", tags=[reserva_tag],
          responses={"201": CadastroSchema, "400": ErroSchema, "409": ErroSchema})
def cadastra_reserva(body: ReservaSchema):
    """Cadastra uma nova reserva.

    Não deixa cadastrar se a saída for antes da entrada (400),
    nem se as datas baterem com outra reserva (409).
    """
    logger.info(f"Cadastrando reserva de '{body.hospede}'")

    # 1) a saída tem que ser depois da entrada
    if body.check_out <= body.check_in:
        logger.warning(f"Datas inválidas: {body.check_in} a {body.check_out}")
        return {"mensagem": "A data de saída deve ser depois da entrada."}, 400

    # "with" abre a sessão com o banco e fecha sozinho no fim do bloco
    with Session() as session:
        # 2) verifica se já existe reserva nessas datas
        conflito = session.query(Reserva).filter(
            Reserva.check_in < body.check_out,
            Reserva.check_out > body.check_in
        ).first()
        if conflito:
            logger.warning(f"Datas conflitam com a reserva {conflito.id} ({conflito.hospede})")
            return {"mensagem": f"Já existe uma reserva nessas datas ({conflito.hospede})."}, 409

        # 3) grava a reserva
        reserva = Reserva(body.hospede, body.plataforma, body.check_in,
                          body.check_out, body.valor)
        try:
            session.add(reserva)
            session.commit()
        except Exception as erro:
            session.rollback()  # desfaz o que estava pela metade
            logger.warning(f"Erro ao cadastrar reserva: {erro}")
            return {"mensagem": "Não foi possível salvar a reserva."}, 400

        logger.info(f"Reserva {reserva.id} cadastrada")
        return {"id": reserva.id, "mensagem": "Reserva cadastrada com sucesso!"}, 201


@app.get("/reservas", tags=[reserva_tag],
         responses={"200": ListagemReservasSchema})
def lista_reservas():
    """Lista todas as reservas, ordenadas pela data de entrada."""
    logger.info("Listando reservas")
    with Session() as session:
        reservas = session.query(Reserva).order_by(Reserva.check_in).all()
        return apresenta_reservas(reservas), 200


@app.put("/reserva", tags=[reserva_tag],
         responses={"200": MensagemSchema, "400": ErroSchema,
                    "404": ErroSchema, "409": ErroSchema})
def atualiza_reserva(query: ReservaBuscaSchema, body: ReservaSchema):
    """Edita uma reserva que já existe."""
    logger.info(f"Editando reserva {query.id}")

    if body.check_out <= body.check_in:
        logger.warning(f"Datas inválidas: {body.check_in} a {body.check_out}")
        return {"mensagem": "A data de saída deve ser depois da entrada."}, 400

    with Session() as session:
        reserva = session.query(Reserva).filter(Reserva.id == query.id).first()
        if not reserva:
            logger.warning(f"Reserva {query.id} não encontrada")
            return {"mensagem": "Reserva não encontrada."}, 404

        # verifica conflito de datas, sem comparar a reserva com ela mesma
        conflito = session.query(Reserva).filter(
            Reserva.check_in < body.check_out,
            Reserva.check_out > body.check_in,
            Reserva.id != query.id
        ).first()
        if conflito:
            logger.warning(f"Datas conflitam com a reserva {conflito.id} ({conflito.hospede})")
            return {"mensagem": f"Já existe uma reserva nessas datas ({conflito.hospede})."}, 409

        # troca os dados da reserva pelos novos
        reserva.hospede = body.hospede
        reserva.plataforma = body.plataforma
        reserva.check_in = body.check_in
        reserva.check_out = body.check_out
        reserva.valor = body.valor
        try:
            session.commit()
        except Exception as erro:
            session.rollback()
            logger.warning(f"Erro ao editar reserva {query.id}: {erro}")
            return {"mensagem": "Não foi possível salvar as alterações."}, 400

        logger.info(f"Reserva {query.id} atualizada")
        return {"mensagem": "Reserva atualizada com sucesso!"}, 200


@app.delete("/reserva", tags=[reserva_tag],
            responses={"200": MensagemSchema, "404": ErroSchema})
def deleta_reserva(query: ReservaBuscaSchema):
    """Apaga uma reserva. As despesas ligadas a ela continuam, mas sem o vínculo."""
    logger.info(f"Apagando reserva {query.id}")
    with Session() as session:
        reserva = session.query(Reserva).filter(Reserva.id == query.id).first()
        if not reserva:
            logger.warning(f"Reserva {query.id} não encontrada")
            return {"mensagem": "Reserva não encontrada."}, 404

        # tira o vínculo das despesas ligadas a esta reserva (o relacionamento)
        for despesa in reserva.despesas:
            despesa.reserva_id = None

        session.delete(reserva)
        session.commit()
        logger.info(f"Reserva {query.id} apagada")
        return {"mensagem": "Reserva removida com sucesso!"}, 200


# ====== DESPESAS ======

@app.post("/despesa", tags=[despesa_tag],
          responses={"201": CadastroSchema, "400": ErroSchema, "404": ErroSchema})
def cadastra_despesa(body: DespesaSchema):
    """Cadastra uma despesa da casa. Pode ser ligada a uma reserva."""
    logger.info(f"Cadastrando despesa '{body.descricao}' de {body.data}")
    with Session() as session:
        # se informou uma reserva, ela precisa existir
        if body.reserva_id:
            reserva = session.query(Reserva).filter(Reserva.id == body.reserva_id).first()
            if not reserva:
                logger.warning(f"Reserva {body.reserva_id} não encontrada")
                return {"mensagem": "A reserva informada não existe."}, 404

        despesa = Despesa(body.data, body.categoria, body.descricao,
                          body.valor, body.reserva_id)
        try:
            session.add(despesa)
            session.commit()
        except Exception as erro:
            session.rollback()
            logger.warning(f"Erro ao cadastrar despesa: {erro}")
            return {"mensagem": "Não foi possível salvar a despesa."}, 400

        logger.info(f"Despesa {despesa.id} cadastrada")
        return {"id": despesa.id, "mensagem": "Despesa cadastrada com sucesso!"}, 201


@app.get("/despesas", tags=[despesa_tag],
         responses={"200": ListagemDespesasSchema})
def lista_despesas():
    """Lista todas as despesas, das mais novas para as mais antigas."""
    logger.info("Listando despesas")
    with Session() as session:
        despesas = session.query(Despesa).order_by(Despesa.data.desc()).all()
        return apresenta_despesas(despesas), 200


@app.put("/despesa", tags=[despesa_tag],
         responses={"200": MensagemSchema, "400": ErroSchema, "404": ErroSchema})
def atualiza_despesa(query: DespesaBuscaSchema, body: DespesaSchema):
    """Edita uma despesa que já existe."""
    logger.info(f"Editando despesa {query.id}")
    with Session() as session:
        despesa = session.query(Despesa).filter(Despesa.id == query.id).first()
        if not despesa:
            logger.warning(f"Despesa {query.id} não encontrada")
            return {"mensagem": "Despesa não encontrada."}, 404

        if body.reserva_id:
            reserva = session.query(Reserva).filter(Reserva.id == body.reserva_id).first()
            if not reserva:
                logger.warning(f"Reserva {body.reserva_id} não encontrada")
                return {"mensagem": "A reserva informada não existe."}, 404

        despesa.data = body.data
        despesa.categoria = body.categoria
        despesa.descricao = body.descricao
        despesa.valor = body.valor
        despesa.reserva_id = body.reserva_id
        try:
            session.commit()
        except Exception as erro:
            session.rollback()
            logger.warning(f"Erro ao editar despesa {query.id}: {erro}")
            return {"mensagem": "Não foi possível salvar as alterações."}, 400

        logger.info(f"Despesa {query.id} atualizada")
        return {"mensagem": "Despesa atualizada com sucesso!"}, 200


@app.delete("/despesa", tags=[despesa_tag],
            responses={"200": MensagemSchema, "404": ErroSchema})
def deleta_despesa(query: DespesaBuscaSchema):
    """Apaga uma despesa pelo número (id)."""
    logger.info(f"Apagando despesa {query.id}")
    with Session() as session:
        despesa = session.query(Despesa).filter(Despesa.id == query.id).first()
        if not despesa:
            logger.warning(f"Despesa {query.id} não encontrada")
            return {"mensagem": "Despesa não encontrada."}, 404

        session.delete(despesa)
        session.commit()
        logger.info(f"Despesa {query.id} apagada")
        return {"mensagem": "Despesa removida com sucesso!"}, 200


# ====== RESUMO ======

@app.get("/resumo", tags=[resumo_tag],
         responses={"200": ResumoViewSchema})
def resumo(query: ResumoBuscaSchema):
    """Mostra se a casa deu lucro ou prejuízo no período.

    Conta: receita das reservas - comissões das plataformas - despesas.
    O período pode ser um mês (2026-01) ou um ano inteiro (2026).
    """
    periodo = query.periodo
    logger.info(f"Calculando resumo de {periodo}")

    with Session() as session:
        # like com % pega tudo que começa com o período:
        # "2026-01%" pega janeiro; "2026%" pega o ano todo.
        reservas = session.query(Reserva).filter(Reserva.check_in.like(periodo + "%")).all()
        despesas = session.query(Despesa).filter(Despesa.data.like(periodo + "%")).all()

        # soma a receita e as comissões das reservas
        receita = 0
        comissoes = 0
        for reserva in reservas:
            receita = receita + reserva.valor
            percentual = COMISSOES.get(reserva.plataforma, 0)  # 0 se a plataforma não estiver na lista
            comissoes = comissoes + reserva.valor * percentual / 100

        # soma as despesas
        total_despesas = 0
        for despesa in despesas:
            total_despesas = total_despesas + despesa.valor

        resultado = receita - comissoes - total_despesas
        if resultado >= 0:
            situacao = "lucro"
        else:
            situacao = "prejuizo"

        logger.info(f"Resumo de {periodo}: {situacao} de {round(resultado, 2)}")
        return {
            "periodo": periodo,
            "receita": round(receita, 2),
            "comissoes": round(comissoes, 2),
            "despesas": round(total_despesas, 2),
            "resultado": round(resultado, 2),
            "situacao": situacao,
            "quantidade_reservas": len(reservas)
        }, 200
