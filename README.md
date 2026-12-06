# Casa Paraty API

API para controlar o **aluguel de temporada** de uma casa em Paraty (RJ).

A casa é anunciada em plataformas como Airbnb e Booking, e também é alugada diretamente. Esta API ajuda a:

- cadastrar as **reservas** de todas as origens, sem deixar duas na mesma data;
- anotar as **despesas** da casa (manutenção, limpeza, contas, impostos, condomínio);
- ver um **resumo** que mostra se o mês (ou o ano) deu **lucro ou prejuízo**.

> MVP da Sprint 1 da disciplina de Desenvolvimento Full Stack Básico (Pós-graduação em Engenharia de Software — PUC-Rio).
>
> O front-end está no repositório [casa-paraty-front](https://github.com/taninhaesilva/casa-paraty-front).

## Tecnologias

- Python
- Flask e flask-openapi3 (documentação no Swagger)
- SQLAlchemy com banco SQLite
- Pydantic (validação dos dados)
- flask-cors (permite que o front-end, aberto direto pelo `index.html`, chame a API)

## Estrutura do projeto

```
casa-paraty-api/
├── app.py            # as rotas da API
├── logger.py         # registra o que acontece (Terminal e log/api.log)
├── popular.py        # coloca dados de exemplo no banco
├── requirements.txt  # bibliotecas usadas
├── model/            # as tabelas do banco (SQLAlchemy)
│   ├── __init__.py   # conexão com o banco e criação das tabelas
│   ├── base.py
│   ├── reserva.py
│   └── despesa.py
└── schemas/          # formato dos dados que entram e saem (e o Swagger)
    ├── __init__.py
    ├── reserva.py
    ├── despesa.py
    ├── resumo.py
    ├── mensagem.py
    └── error.py
```

As pastas `database/` (banco) e `log/` (registros) são criadas sozinhas quando a API roda.

## Tabelas

- **reserva**: hóspede, plataforma, check-in, check-out e valor.
- **despesa**: data, categoria, descrição, valor e, se quiser, a reserva ligada a ela.

**Relacionamento:** uma reserva pode ter várias despesas ligadas (ex.: a faxina depois da estadia). Se a reserva for apagada, as despesas continuam, só perdem o vínculo.

## Como instalar e rodar

1. Crie o ambiente virtual e ative:
   ```
   python3 -m venv env
   source env/bin/activate
   ```
   (no Windows, o comando de ativar é `env\Scripts\activate`)

2. Instale as bibliotecas:
   ```
   pip install -r requirements.txt
   ```

3. (Opcional) Coloque dados de exemplo:
   ```
   python popular.py
   ```

4. Rode a API:
   ```
   flask run --port 5000
   ```

5. Abra **http://localhost:5000** no navegador e escolha **Swagger** para ver e testar as rotas.

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| POST | `/reserva` | Cadastra uma reserva |
| GET | `/reservas` | Lista todas as reservas |
| PUT | `/reserva?id=` | Edita uma reserva |
| DELETE | `/reserva?id=` | Apaga uma reserva |
| POST | `/despesa` | Cadastra uma despesa |
| GET | `/despesas` | Lista todas as despesas |
| PUT | `/despesa?id=` | Edita uma despesa |
| DELETE | `/despesa?id=` | Apaga uma despesa |
| GET | `/resumo?periodo=` | Lucro ou prejuízo de um mês (`2026-01`) ou de um ano (`2026`) |

### Códigos de resposta

- **200**: deu certo (consulta, edição ou exclusão)
- **201**: registro criado
- **400**: dado errado (ex.: data de saída antes da entrada)
- **404**: registro não encontrado
- **409**: as datas batem com outra reserva
- **422**: faltou algum campo ou veio no tipo errado

## Regras de negócio

- **Conflito de datas:** duas reservas não podem se sobrepor. O dia do check-out pode ser o check-in do próximo hóspede.
- **Comissões:** Airbnb e Booking descontam 15% e reserva direta não tem comissão (ajustável no `app.py`).
- **Resultado:** receita − comissões − despesas. Cada reserva conta no mês do seu check-in.

## Ideias para melhorar depois

- Importar as reservas direto do calendário do Airbnb e do Booking.
- Mostrar um calendário com os dias ocupados.
- Tela de login.
