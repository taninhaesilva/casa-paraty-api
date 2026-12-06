"""
Coloca dados de exemplo no banco, para testar a tela e gravar o vídeo.
Tem reservas e despesas de 2026 e de 2027.

Para rodar:  python popular.py
Atenção: apaga as reservas e despesas que já estiverem no banco.
"""
from model import Despesa, Reserva, Session

with Session() as session:
    # Apaga o que já existe, para não duplicar
    session.query(Despesa).delete()
    session.query(Reserva).delete()

    # ---------- RESERVAS ----------
    # (hóspede, plataforma, entrada, saída, valor)
    dados_reservas = [
        # 2026 - janeiro (4 reservas)
        ("Carla Mendes",     "Airbnb",  "2026-01-02", "2026-01-06", 3600),
        ("Lucas Andrade",    "Booking", "2026-01-08", "2026-01-12", 3800),
        ("Familia Tavares",  "Direto",  "2026-01-15", "2026-01-22", 6300),
        ("Sophie Laurent",   "Airbnb",  "2026-01-24", "2026-01-29", 4200),
        # 2026 - fevereiro (3 reservas)
        ("Roberto Dias",     "Direto",  "2026-02-05", "2026-02-08", 2400),
        ("Grupo da Bia",     "Airbnb",  "2026-02-13", "2026-02-18", 6500),
        ("Henrique Prado",   "Booking", "2026-02-20", "2026-02-23", 2100),
        # 2026 - junho (1 reserva)
        ("Juliana Costa",    "Direto",  "2026-06-12", "2026-06-14", 1200),
        # 2026 - outubro (1 reserva)
        ("Marcos Viana",     "Booking", "2026-10-09", "2026-10-13", 2800),
        # 2027
        ("Mariana Souza",    "Airbnb",  "2027-01-02", "2027-01-06", 3200),
        ("John Miller",      "Booking", "2027-01-08", "2027-01-15", 5250),
        ("Familia Rezende",  "Direto",  "2027-01-16", "2027-01-20", 4500),
        ("Pedro Lima",       "Direto",  "2027-02-12", "2027-02-17", 5000),
    ]

    # Guarda cada reserva pelo nome do hóspede, para ligar despesas a ela
    reservas = {}
    for hospede, plataforma, entrada, saida, valor in dados_reservas:
        reserva = Reserva(hospede, plataforma, entrada, saida, valor)
        session.add(reserva)
        reservas[hospede] = reserva

    session.commit()  # grava as reservas; agora cada uma tem seu id

    # ---------- DESPESAS ----------
    # (data, categoria, descrição, valor, hóspede da reserva ligada)
    dados_despesas = [
        # 2026
        ("2026-01-06", "limpeza",    "Faxina depois do check-out",   180, "Carla Mendes"),
        ("2026-01-12", "limpeza",    "Faxina depois do check-out",   180, "Lucas Andrade"),
        ("2026-01-20", "contas",     "Conta de luz",                 480, None),
        ("2026-01-22", "limpeza",    "Faxina depois do check-out",   180, "Familia Tavares"),
        ("2026-02-10", "impostos",   "IPTU (parcela)",               310, None),
        ("2026-02-18", "limpeza",    "Faxina pós-Carnaval",          250, "Grupo da Bia"),
        ("2026-06-03", "manutencao", "Conserto do telhado",         3500, None),
        ("2026-06-20", "contas",     "Conta de luz",                 380, None),
        ("2026-10-05", "manutencao", "Pintura do portão",            900, None),
        ("2026-10-13", "limpeza",    "Faxina depois do check-out",   180, "Marcos Viana"),
        # 2027
        ("2027-01-06", "limpeza",    "Faxina depois do check-out",   180, "Mariana Souza"),
        ("2027-01-10", "manutencao", "Conserto da bomba da piscina", 650, None),
        ("2027-01-20", "contas",     "Conta de luz",                 420, None),
        ("2027-01-25", "impostos",   "IPTU (parcela)",               310, None),
        ("2027-02-05", "manutencao", "Pintura da varanda",          1800, None),
    ]
    for data, categoria, descricao, valor, hospede in dados_despesas:
        reserva_id = None
        if hospede:
            reserva_id = reservas[hospede].id
        session.add(Despesa(data, categoria, descricao, valor, reserva_id))

    session.commit()

print("Pronto!", len(dados_reservas), "reservas e", len(dados_despesas), "despesas cadastradas.")
