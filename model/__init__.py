"""
Pasta model: as tabelas do banco e a conexão com ele.

Aqui a gente:
  - cria a pasta do banco (database/), se ela não existir;
  - cria a conexão com o SQLite (engine);
  - cria o "abridor de sessões" (Session), usado pelas rotas;
  - cria as tabelas, se ainda não existirem.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Importa as tabelas. Elas precisam ser importadas antes do create_all().
from model.base import Base
from model.reserva import Reserva
from model.despesa import Despesa

PASTA_BANCO = "database"

# Cria a pasta do banco, se ela ainda não existir
if not os.path.exists(PASTA_BANCO):
    os.makedirs(PASTA_BANCO)

# Endereço do banco: um arquivo SQLite dentro da pasta database
URL_BANCO = "sqlite:///" + PASTA_BANCO + "/casa_paraty.sqlite3"

# engine: a conexão com o banco
engine = create_engine(URL_BANCO, echo=False)

# Session: cada rota abre uma sessão para conversar com o banco
Session = sessionmaker(bind=engine)

# Cria as tabelas que ainda não existem
Base.metadata.create_all(engine)
