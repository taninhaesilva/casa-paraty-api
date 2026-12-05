"""
Casa Paraty API - versao simples.

API para controlar o aluguel de temporada de uma casa em Paraty:
cadastrar reservas (de Airbnb, Booking ou diretas), anotar despesas
e ver se o mês deu lucro ou prejuízo.

Este arquivo tem todas as rotas. Ele usa:
  - banco.py   -> abre o banco e cria as tabelas
  - schemas.py -> formato dos dados (e a documentação do Swagger)
"""
from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

import banco
import schemas

# ---- Criacao do app ----
info = Info(title="Casa Paraty API", version="1.0.0",
            description="Controle de reservas, despesas e lucro de uma casa de temporada.")
app = OpenAPI(__name__, info=info)
CORS(app)  # libera o front-end (o index.html aberto no navegador) a chamar a API

banco.cria_tabelas()  # cria as tabelas na primeira vez que a API sobe

# Comissao (%) que cada plataforma cobra. Reserva direta nao tem comissao.
COMISSOES = {"Airbnb": 15, "Booking": 15, "Direto": 0}

# Etiquetas que agrupam as rotas na tela do Swagger
tag_reserva = Tag(name="Reserva", description="Cadastro e consulta de reservas.")
tag_despesa = Tag(name="Despesa", description="Gastos da casa.")
tag_resumo = Tag(name="Resumo", description="Lucro ou prejuízo do período.")


# ====== PAGINA INICIAL ======

@app.get("/")
def home():
    """Leva para a documentação da API (escolha Swagger)."""
    return redirect("/openapi")


# ====== RESERVAS ======

@app.post("/reserva", tags=[tag_reserva],
          responses={"201": schemas.CadastroSaida, "400": schemas.MensagemSaida,
                     "409": schemas.MensagemSaida})
def cadastra_reserva(body: schemas.ReservaEntrada):
    """Cadastra uma nova reserva.

    Não deixa cadastrar se a saída for antes da entrada (400),
    nem se as datas baterem com outra reserva (409).
    """
    # 1) a saida tem que ser depois da entrada
    if body.check_out <= body.check_in:
        return {"mensagem": "A data de saída deve ser depois da entrada."}, 400

    conexao = banco.conecta()

    # 2) verifica se ja existe reserva nessas datas
    ocupada = conexao.execute(
        "SELECT * FROM reserva WHERE check_in < ? AND check_out > ?",
        (body.check_out, body.check_in)
    ).fetchone()
    if ocupada is not None:
        conexao.close()
        return {"mensagem": "Já existe uma reserva nessas datas."}, 409

    # 3) grava a reserva
    cursor = conexao.execute(
        "INSERT INTO reserva (hospede, plataforma, check_in, check_out, valor) "
        "VALUES (?, ?, ?, ?, ?)",
        (body.hospede, body.plataforma, body.check_in, body.check_out, body.valor)
    )
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return {"id": novo_id, "mensagem": "Reserva cadastrada com sucesso!"}, 201


@app.get("/reservas", tags=[tag_reserva],
         responses={"200": schemas.ListaReservas})
def lista_reservas():
    """Lista todas as reservas, ordenadas pela data de entrada."""
    conexao = banco.conecta()
    linhas = conexao.execute("SELECT * FROM reserva ORDER BY check_in").fetchall()
    conexao.close()

    reservas = []
    for linha in linhas:
        reservas.append(dict(linha))  # transforma cada linha em um dicionario
    return {"reservas": reservas}, 200


@app.put("/reserva", tags=[tag_reserva],
         responses={"200": schemas.MensagemSaida, "400": schemas.MensagemSaida,
                    "404": schemas.MensagemSaida, "409": schemas.MensagemSaida})
def atualiza_reserva(query: schemas.BuscaPorId, body: schemas.ReservaEntrada):
    """Edita uma reserva que já existe."""
    if body.check_out <= body.check_in:
        return {"mensagem": "A data de saída deve ser depois da entrada."}, 400

    conexao = banco.conecta()

    existe = conexao.execute("SELECT * FROM reserva WHERE id = ?", (query.id,)).fetchone()
    if existe is None:
        conexao.close()
        return {"mensagem": "Reserva não encontrada."}, 404

    # verifica conflito de datas, sem contar a propria reserva (id != ?)
    ocupada = conexao.execute(
        "SELECT * FROM reserva WHERE check_in < ? AND check_out > ? AND id != ?",
        (body.check_out, body.check_in, query.id)
    ).fetchone()
    if ocupada is not None:
        conexao.close()
        return {"mensagem": "Já existe uma reserva nessas datas."}, 409

    conexao.execute(
        "UPDATE reserva SET hospede = ?, plataforma = ?, check_in = ?, "
        "check_out = ?, valor = ? WHERE id = ?",
        (body.hospede, body.plataforma, body.check_in, body.check_out, body.valor, query.id)
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Reserva atualizada com sucesso!"}, 200


@app.delete("/reserva", tags=[tag_reserva],
            responses={"200": schemas.MensagemSaida, "404": schemas.MensagemSaida})
def deleta_reserva(query: schemas.BuscaPorId):
    """Apaga uma reserva pelo número (id)."""
    conexao = banco.conecta()

    existe = conexao.execute("SELECT * FROM reserva WHERE id = ?", (query.id,)).fetchone()
    if existe is None:
        conexao.close()
        return {"mensagem": "Reserva não encontrada."}, 404

    conexao.execute("DELETE FROM reserva WHERE id = ?", (query.id,))
    conexao.commit()
    conexao.close()
    return {"mensagem": "Reserva removida com sucesso!"}, 200


# ====== DESPESAS ======

@app.post("/despesa", tags=[tag_despesa],
          responses={"201": schemas.CadastroSaida})
def cadastra_despesa(body: schemas.DespesaEntrada):
    """Cadastra uma despesa da casa."""
    conexao = banco.conecta()
    cursor = conexao.execute(
        "INSERT INTO despesa (data, categoria, descricao, valor, reserva_id) "
        "VALUES (?, ?, ?, ?, ?)",
        (body.data, body.categoria, body.descricao, body.valor, body.reserva_id)
    )
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return {"id": novo_id, "mensagem": "Despesa cadastrada com sucesso!"}, 201


@app.get("/despesas", tags=[tag_despesa],
         responses={"200": schemas.ListaDespesas})
def lista_despesas():
    """Lista todas as despesas, das mais novas para as mais antigas."""
    conexao = banco.conecta()
    linhas = conexao.execute("SELECT * FROM despesa ORDER BY data DESC").fetchall()
    conexao.close()

    despesas = []
    for linha in linhas:
        despesas.append(dict(linha))
    return {"despesas": despesas}, 200


@app.put("/despesa", tags=[tag_despesa],
         responses={"200": schemas.MensagemSaida, "404": schemas.MensagemSaida})
def atualiza_despesa(query: schemas.BuscaPorId, body: schemas.DespesaEntrada):
    """Edita uma despesa que já existe."""
    conexao = banco.conecta()

    existe = conexao.execute("SELECT * FROM despesa WHERE id = ?", (query.id,)).fetchone()
    if existe is None:
        conexao.close()
        return {"mensagem": "Despesa não encontrada."}, 404

    conexao.execute(
        "UPDATE despesa SET data = ?, categoria = ?, descricao = ?, valor = ?, "
        "reserva_id = ? WHERE id = ?",
        (body.data, body.categoria, body.descricao, body.valor, body.reserva_id, query.id)
    )
    conexao.commit()
    conexao.close()
    return {"mensagem": "Despesa atualizada com sucesso!"}, 200


@app.delete("/despesa", tags=[tag_despesa],
            responses={"200": schemas.MensagemSaida, "404": schemas.MensagemSaida})
def deleta_despesa(query: schemas.BuscaPorId):
    """Apaga uma despesa pelo número (id)."""
    conexao = banco.conecta()

    existe = conexao.execute("SELECT * FROM despesa WHERE id = ?", (query.id,)).fetchone()
    if existe is None:
        conexao.close()
        return {"mensagem": "Despesa não encontrada."}, 404

    conexao.execute("DELETE FROM despesa WHERE id = ?", (query.id,))
    conexao.commit()
    conexao.close()
    return {"mensagem": "Despesa removida com sucesso!"}, 200


# ====== RESUMO ======

@app.get("/resumo", tags=[tag_resumo],
         responses={"200": schemas.ResumoSaida})
def resumo(query: schemas.BuscaResumo):
    """Mostra se a casa deu lucro ou prejuízo no período.

    Conta: receita das reservas - comissoes das plataformas - despesas.
    O período pode ser um mês (2027-01) ou um ano inteiro (2027).
    """
    periodo = query.periodo

    conexao = banco.conecta()
    # O LIKE com % pega tudo que comeca com o periodo.
    # "2027-01%" pega janeiro; "2027%" pega o ano todo.
    reservas = conexao.execute(
        "SELECT * FROM reserva WHERE check_in LIKE ?", (periodo + "%",)
    ).fetchall()
    despesas = conexao.execute(
        "SELECT * FROM despesa WHERE data LIKE ?", (periodo + "%",)
    ).fetchall()
    conexao.close()

    # Soma a receita e as comissoes das reservas
    receita = 0
    comissoes = 0
    for r in reservas:
        receita = receita + r["valor"]
        percentual = COMISSOES.get(r["plataforma"], 0)  # 0 se a plataforma não estiver na lista
        comissoes = comissoes + r["valor"] * percentual / 100

    # Soma as despesas
    total_despesas = 0
    for d in despesas:
        total_despesas = total_despesas + d["valor"]

    resultado = receita - comissoes - total_despesas

    if resultado >= 0:
        situacao = "lucro"
    else:
        situacao = "prejuizo"

    return {
        "periodo": periodo,
        "receita": round(receita, 2),
        "comissoes": round(comissoes, 2),
        "despesas": round(total_despesas, 2),
        "resultado": round(resultado, 2),
        "situacao": situacao,
        "quantidade_reservas": len(reservas)
    }, 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
