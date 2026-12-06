from pydantic import BaseModel


class ErroSchema(BaseModel):
    """Como uma mensagem de erro é devolvida."""
    mensagem: str
