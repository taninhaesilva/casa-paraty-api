from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import relationship

from model.base import Base


class Reserva(Base):
    """Uma reserva da casa (de Airbnb, Booking ou direta)."""
    __tablename__ = "reserva"

    id = Column(Integer, primary_key=True)
    hospede = Column(String(100), nullable=False)
    plataforma = Column(String(20), nullable=False)
    check_in = Column(String(10), nullable=False)    # data no formato AAAA-MM-DD
    check_out = Column(String(10), nullable=False)   # data no formato AAAA-MM-DD
    valor = Column(Float, nullable=False)

    # Relacionamento: uma reserva pode ter várias despesas ligadas a ela
    # (ex.: a faxina depois da estadia). Quem guarda a ligação é a tabela
    # despesa, na coluna reserva_id. O SQLAlchemy monta essa lista sozinho.
    despesas = relationship("Despesa")

    def __init__(self, hospede: str, plataforma: str, check_in: str,
                 check_out: str, valor: float):
        """Cria uma reserva.

        Arguments:
            hospede: nome do hóspede.
            plataforma: Airbnb, Booking ou Direto.
            check_in: data de entrada (AAAA-MM-DD).
            check_out: data de saída (AAAA-MM-DD).
            valor: valor total pago pelo hóspede, em reais.
        """
        self.hospede = hospede
        self.plataforma = plataforma
        self.check_in = check_in
        self.check_out = check_out
        self.valor = valor
