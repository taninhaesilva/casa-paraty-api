"""
Cuida do banco de dados.

Aqui a gente cria as tabelas e tem a funcao conecta(), que abre o
banco para as rotas usarem. O banco e o SQLite: ele guarda tudo
em um unico arquivo (casa_paraty.db), sem precisar instalar um
servidor de banco separado.
"""
import sqlite3

ARQUIVO_BANCO = "casa_paraty.db"


def conecta():
    """Abre a conexao com o banco e devolve ela."""
    conexao = sqlite3.connect(ARQUIVO_BANCO)
    # row_factory faz a gente acessar as colunas pelo nome (ex.: linha["hospede"])
    conexao.row_factory = sqlite3.Row
    return conexao


def cria_tabelas():
    """Cria as duas tabelas, se elas ainda nao existirem."""
    conexao = conecta()

    # Tabela 1: as reservas da casa
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS reserva (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            hospede    TEXT    NOT NULL,
            plataforma TEXT    NOT NULL,
            check_in   TEXT    NOT NULL,
            check_out  TEXT    NOT NULL,
            valor      REAL    NOT NULL
        )
    """)

    # Tabela 2: as despesas da casa
    # reserva_id liga uma despesa a uma reserva (esse e o relacionamento
    # entre as duas tabelas). Pode ficar vazio em despesas gerais, como IPTU.
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS despesa (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            data       TEXT    NOT NULL,
            categoria  TEXT    NOT NULL,
            descricao  TEXT    NOT NULL,
            valor      REAL    NOT NULL,
            reserva_id INTEGER,
            FOREIGN KEY (reserva_id) REFERENCES reserva (id)
        )
    """)

    conexao.commit()
    conexao.close()
