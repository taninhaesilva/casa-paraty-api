"""
Schemas: dizem qual e o formato dos dados que entram e saem da API.

O flask-openapi3 usa esses schemas para montar a documentacao do
Swagger sozinho. Cada classe e so uma lista de campos com seus tipos.
"""
from typing import Optional

from pydantic import BaseModel, Field


class ReservaEntrada(BaseModel):
    """Dados para cadastrar ou editar uma reserva."""
    hospede: str = Field(description="Nome do hospede.")
    plataforma: str = Field(description="Airbnb, Booking ou Direto.")
    check_in: str = Field(description="Data de entrada, no formato AAAA-MM-DD.")
    check_out: str = Field(description="Data de saida, no formato AAAA-MM-DD.")
    valor: float = Field(description="Valor total pago pelo hospede, em reais.")


class DespesaEntrada(BaseModel):
    """Dados para cadastrar uma despesa."""
    data: str = Field(description="Data do gasto, no formato AAAA-MM-DD.")
    categoria: str = Field(description="Ex.: manutencao, limpeza, contas, impostos.")
    descricao: str = Field(description="O que foi o gasto.")
    valor: float = Field(description="Valor do gasto, em reais.")
    reserva_id: Optional[int] = Field(default=None,
        description="Opcional: numero da reserva ligada a essa despesa.")


class BuscaPorId(BaseModel):
    """Usado para achar um registro pelo seu numero (id)."""
    id: int = Field(description="Numero do registro.")


class BuscaResumo(BaseModel):
    """Periodo do resumo financeiro."""
    periodo: str = Field(description="Use AAAA-MM para um mes (ex.: 2027-01) "
                                     "ou AAAA para o ano todo (ex.: 2027).")
