from sqlalchemy.orm import declarative_base

# Base é o "molde" de todas as tabelas.
# Toda classe que herda de Base vira uma tabela no banco.
Base = declarative_base()
