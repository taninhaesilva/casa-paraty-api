"""
Pasta schemas: o formato dos dados que entram e saem da API.

O flask-openapi3 usa esses schemas para montar a documentação do Swagger
e para conferir os dados que chegam (se vier algo errado, responde 422).
"""
from schemas.error import ErroSchema
from schemas.mensagem import MensagemSchema, CadastroSchema
from schemas.reserva import (ReservaSchema, ReservaBuscaSchema, ReservaViewSchema,
                             ListagemReservasSchema, apresenta_reserva, apresenta_reservas)
from schemas.despesa import (DespesaSchema, DespesaBuscaSchema, DespesaViewSchema,
                             ListagemDespesasSchema, apresenta_despesa, apresenta_despesas)
from schemas.resumo import ResumoBuscaSchema, ResumoViewSchema
