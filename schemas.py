"""
Schemas: dizem qual é o formato dos dados que entram e saem da API.

O flask-openapi3 usa esses schemas para montar a documentação do
Swagger sozinho. Cada classe e so uma lista de campos com seus tipos.
"""
from typing import List, Optional

from pydantic import BaseModel, Field


class ReservaEntrada(BaseModel):
    """Dados para cadastrar ou editar uma reserva."""
    hospede: str = Field(description="Nome do hóspede.")
    plataforma: str = Field(description="Airbnb, Booking ou Direto.")
    check_in: str = Field(description="Data de entrada, no formato AAAA-MM-DD.")
    check_out: str = Field(description="Data de saída, no formato AAAA-MM-DD.")
    valor: float = Field(description="Valor total pago pelo hóspede, em reais.")


class DespesaEntrada(BaseModel):
    """Dados para cadastrar uma despesa."""
    data: str = Field(description="Data do gasto, no formato AAAA-MM-DD.")
    categoria: str = Field(description="Use: manutencao, limpeza, contas, impostos, condominio ou outros.")
    descricao: str = Field(description="O que foi o gasto.")
    valor: float = Field(description="Valor do gasto, em reais.")
    reserva_id: Optional[int] = Field(default=None,
        description="Opcional: número da reserva ligada a essa despesa.")


class BuscaPorId(BaseModel):
    """Usado para achar um registro pelo seu número (id)."""
    id: int = Field(description="Numero do registro.")


class BuscaResumo(BaseModel):
    """Periodo do resumo financeiro."""
    periodo: str = Field(description="Use AAAA-MM para um mês (ex.: 2027-01) "
                                     "ou AAAA para o ano todo (ex.: 2027).")


# ---- Formatos das RESPOSTAS (aparecem no Swagger) ----

class MensagemSaida(BaseModel):
    """Resposta com uma mensagem (sucesso ou erro)."""
    mensagem: str


class CadastroSaida(BaseModel):
    """Resposta de um cadastro: o número criado e uma mensagem."""
    id: int
    mensagem: str


class ReservaSaida(BaseModel):
    """Uma reserva, do jeito que esta no banco."""
    id: int
    hospede: str
    plataforma: str
    check_in: str
    check_out: str
    valor: float


class ListaReservas(BaseModel):
    reservas: List[ReservaSaida]


class DespesaSaida(BaseModel):
    """Uma despesa, do jeito que esta no banco."""
    id: int
    data: str
    categoria: str
    descricao: str
    valor: float
    reserva_id: Optional[int] = None


class ListaDespesas(BaseModel):
    despesas: List[DespesaSaida]


class ResumoSaida(BaseModel):
    """Resultado financeiro do período."""
    periodo: str
    receita: float
    comissoes: float
    despesas: float
    resultado: float
    situacao: str
    quantidade_reservas: int
