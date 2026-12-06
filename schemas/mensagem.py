from pydantic import BaseModel


class MensagemSchema(BaseModel):
    """Resposta de sucesso com uma mensagem (edição ou exclusão)."""
    mensagem: str


class CadastroSchema(BaseModel):
    """Resposta de um cadastro: o número (id) criado e uma mensagem."""
    id: int
    mensagem: str
