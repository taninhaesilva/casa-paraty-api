from pydantic import BaseModel, Field


class ResumoBuscaSchema(BaseModel):
    """Período do resumo. Vai na URL: /resumo?periodo=2026-01"""
    periodo: str = Field(description="Use AAAA-MM para um mês (ex.: 2026-01) "
                                     "ou AAAA para o ano todo (ex.: 2026).")


class ResumoViewSchema(BaseModel):
    """Como o resultado financeiro do período é devolvido."""
    periodo: str
    receita: float
    comissoes: float
    despesas: float
    resultado: float
    situacao: str
    quantidade_reservas: int
