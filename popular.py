"""
Coloca dados de exemplo no banco, para testar a tela e gravar o vídeo.
Tem reservas e despesas de 2026 e de 2027.

Para rodar:  python popular.py
Atenção: apaga as reservas e despesas que já estiverem no banco.
"""
import banco

banco.cria_tabelas()
conexao = banco.conecta()

# Apaga o que já existe, para não duplicar
conexao.execute("DELETE FROM despesa")
conexao.execute("DELETE FROM reserva")

# ---------- RESERVAS ----------
# (hóspede, plataforma, entrada, saída, valor)
reservas = [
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

# Guarda o número (id) de cada reserva pelo nome do hóspede,
# para ligar algumas despesas às reservas logo abaixo.
ids = {}
for r in reservas:
    cursor = conexao.execute(
        "INSERT INTO reserva (hospede, plataforma, check_in, check_out, valor) "
        "VALUES (?, ?, ?, ?, ?)", r
    )
    ids[r[0]] = cursor.lastrowid

# ---------- DESPESAS ----------
# (data, categoria, descrição, valor, reserva ligada)
despesas = [
    # 2026
    ("2026-01-06", "limpeza",    "Faxina depois do check-out",   180, ids["Carla Mendes"]),
    ("2026-01-12", "limpeza",    "Faxina depois do check-out",   180, ids["Lucas Andrade"]),
    ("2026-01-20", "contas",     "Conta de luz",                 480, None),
    ("2026-01-22", "limpeza",    "Faxina depois do check-out",   180, ids["Familia Tavares"]),
    ("2026-02-10", "impostos",   "IPTU (parcela)",               310, None),
    ("2026-02-18", "limpeza",    "Faxina pós-Carnaval",          250, ids["Grupo da Bia"]),
    ("2026-06-03", "manutencao", "Conserto do telhado",         3500, None),
    ("2026-06-20", "contas",     "Conta de luz",                 380, None),
    ("2026-10-05", "manutencao", "Pintura do portão",            900, None),
    ("2026-10-13", "limpeza",    "Faxina depois do check-out",   180, ids["Marcos Viana"]),
    # 2027
    ("2027-01-06", "limpeza",    "Faxina depois do check-out",   180, ids["Mariana Souza"]),
    ("2027-01-10", "manutencao", "Conserto da bomba da piscina", 650, None),
    ("2027-01-20", "contas",     "Conta de luz",                 420, None),
    ("2027-01-25", "impostos",   "IPTU (parcela)",               310, None),
    ("2027-02-05", "manutencao", "Pintura da varanda",          1800, None),
]
for d in despesas:
    conexao.execute(
        "INSERT INTO despesa (data, categoria, descricao, valor, reserva_id) "
        "VALUES (?, ?, ?, ?, ?)", d
    )

conexao.commit()
conexao.close()
print("Pronto!", len(reservas), "reservas e", len(despesas), "despesas cadastradas.")
