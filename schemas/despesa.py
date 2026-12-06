from typing import List, Optional

from pydantic import BaseModel, Field

from model.despesa import Despesa


class DespesaSchema(BaseModel):
    """Dados para cadastrar ou editar uma despesa."""
    data: str = Field(description="Data do gasto, no formato AAAA-MM-DD.")
    categoria: str = Field(description="Use: manutencao, limpeza, contas, impostos, "
                                       "condominio ou outros.")
    descricao: str = Field(description="O que foi o gasto.")
    valor: float = Field(description="Valor do gasto, em reais.")
    reserva_id: Optional[int] = Field(default=None,
                                      description="Opcional: número da reserva ligada a essa despesa.")


class DespesaBuscaSchema(BaseModel):
    """Identifica uma despesa pelo número (id). Vai na URL: /despesa?id=1"""
    id: int = Field(description="Número da despesa.")


class DespesaViewSchema(BaseModel):
    """Como uma despesa é devolvida pela API."""
    id: int
    data: str
    categoria: str
    descricao: str
    valor: float
    reserva_id: Optional[int] = None


class ListagemDespesasSchema(BaseModel):
    """Como a lista de despesas é devolvida."""
    despesas: List[DespesaViewSchema]


def apresenta_despesa(despesa: Despesa):
    """Transforma uma despesa do banco no formato do DespesaViewSchema."""
    return {
        "id": despesa.id,
        "data": despesa.data,
        "categoria": despesa.categoria,
        "descricao": despesa.descricao,
        "valor": despesa.valor,
        "reserva_id": despesa.reserva_id,
    }


def apresenta_despesas(despesas: List[Despesa]):
    """Transforma uma lista de despesas no formato do ListagemDespesasSchema."""
    resultado = []
    for despesa in despesas:
        resultado.append(apresenta_despesa(despesa))
    return {"despesas": resultado}
