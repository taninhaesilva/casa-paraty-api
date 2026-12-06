"""
Logger: registra o que acontece na API.

As mensagens aparecem no Terminal e também ficam gravadas no
arquivo log/api.log, para consultar depois (ex.: quando algo deu errado).
"""
import logging
import os

PASTA_LOG = "log"

# Cria a pasta dos logs, se ela ainda não existir
if not os.path.exists(PASTA_LOG):
    os.makedirs(PASTA_LOG)

logging.basicConfig(
    level=logging.INFO,
    # Formato de cada linha: [data e hora] NÍVEL função() - mensagem
    format="[%(asctime)s] %(levelname)s %(funcName)s() - %(message)s",
    handlers=[
        logging.FileHandler(PASTA_LOG + "/api.log", encoding="utf-8"),  # grava no arquivo
        logging.StreamHandler(),                                        # mostra no Terminal
    ],
)

logger = logging.getLogger("casa_paraty")
