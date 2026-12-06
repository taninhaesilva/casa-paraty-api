from typing import List

from pydantic import BaseModel, Field

from model.reserva import Reserva


class ReservaSchema(BaseModel):
    """Dados para cadastrar ou editar uma reserva."""
    hospede: str = Field(description="Nome do hóspede.")
    plataforma: str = Field(description="Airbnb, Booking ou Direto.")
    check_in: str = Field(description="Data de entrada, no formato AAAA-MM-DD.")
    check_out: str = Field(description="Data de saída, no formato AAAA-MM-DD.")
    valor: float = Field(description="Valor total pago pelo hóspede, em reais.")


class ReservaBuscaSchema(BaseModel):
    """Identifica uma reserva pelo número (id). Vai na URL: /reserva?id=1"""
    id: int = Field(description="Número da reserva.")


class ReservaViewSchema(BaseModel):
    """Como uma reserva é devolvida pela API."""
    id: int
    hospede: str
    plataforma: str
    check_in: str
    check_out: str
    valor: float


class ListagemReservasSchema(BaseModel):
    """Como a lista de reservas é devolvida."""
    reservas: List[ReservaViewSchema]


def apresenta_reserva(reserva: Reserva):
    """Transforma uma reserva do banco no formato do ReservaViewSchema."""
    return {
        "id": reserva.id,
        "hospede": reserva.hospede,
        "plataforma": reserva.plataforma,
        "check_in": reserva.check_in,
        "check_out": reserva.check_out,
        "valor": reserva.valor,
    }


def apresenta_reservas(reservas: List[Reserva]):
    """Transforma uma lista de reservas no formato do ListagemReservasSchema."""
    resultado = []
    for reserva in reservas:
        resultado.append(apresenta_reserva(reserva))
    return {"reservas": resultado}
