# Casa Paraty API

API para controlar o **aluguel de temporada** de uma casa em Paraty (RJ).

A casa é anunciada em plataformas como Airbnb e Booking, e também é alugada diretamente. Esta API ajuda a:

- cadastrar as **reservas** de todas as origens, sem deixar duas na mesma data;
- anotar as **despesas** da casa (manutenção, limpeza, contas, impostos);
- ver um **resumo** que mostra se o mês deu **lucro ou prejuízo**.

> MVP da Sprint 1 da disciplina de Desenvolvimento Full Stack Básico (Pós-graduação em Engenharia de Software — PUC-Rio).

## Tecnologias

- Python
- Flask e flask-openapi3 (documentação no Swagger)
- SQLite (banco de dados em um único arquivo)

## Arquivos do projeto

| Arquivo | Para que serve |
|---|---|
| `app.py` | Todas as rotas da API |
| `banco.py` | Cria as tabelas e abre a conexão com o banco |
| `schemas.py` | Formato dos dados (e a documentação do Swagger) |
| `popular.py` | Coloca dados de exemplo no banco |
| `requirements.txt` | Lista das bibliotecas usadas |

## Tabelas

- **reserva**: hóspede, plataforma, check-in, check-out e valor.
- **despesa**: data, categoria, descrição, valor e, se quiser, o número da reserva ligada a ela (o relacionamento entre as duas tabelas).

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

O arquivo do banco (`casa_paraty.db`) é criado sozinho na primeira vez que a API roda.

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
| GET | `/resumo?periodo=` | Mostra o lucro ou prejuízo (ex.: `2027-01` ou `2027`) |

### Códigos de resposta

- **200**: deu certo (consulta, edição ou exclusão)
- **201**: registro criado
- **400**: dado errado (ex.: data de saída antes da entrada)
- **404**: registro não encontrado
- **409**: as datas batem com outra reserva

## Ideias para melhorar depois

- Importar as reservas direto do calendário do Airbnb e do Booking.
- Mostrar um calendário com os dias ocupados.
- Tela de login.
