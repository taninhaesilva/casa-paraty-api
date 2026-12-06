from typing import Optional

from sqlalchemy import Column, Float, ForeignKey, Integer, String

from model.base import Base


class Despesa(Base):
    """Um gasto da casa: manutenção, limpeza, contas, impostos etc."""
    __tablename__ = "despesa"

    id = Column(Integer, primary_key=True)
    data = Column(String(10), nullable=False)        # data no formato AAAA-MM-DD
    categoria = Column(String(20), nullable=False)
    descricao = Column(String(200), nullable=False)
    valor = Column(Float, nullable=False)

    # Chave estrangeira: liga a despesa a uma reserva.
    # Pode ficar vazia (nullable=True) em despesas gerais, como o IPTU.
    reserva_id = Column(Integer, ForeignKey("reserva.id"), nullable=True)

    def __init__(self, data: str, categoria: str, descricao: str,
                 valor: float, reserva_id: Optional[int] = None):
        """Cria uma despesa.

        Arguments:
            data: data do gasto (AAAA-MM-DD).
            categoria: manutencao, limpeza, contas, impostos, condominio ou outros.
            descricao: o que foi o gasto.
            valor: valor do gasto, em reais.
            reserva_id: (opcional) número da reserva ligada à despesa.
        """
        self.data = data
        self.categoria = categoria
        self.descricao = descricao
        self.valor = valor
        self.reserva_id = reserva_id
