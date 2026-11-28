"""
Coloca alguns dados de exemplo no banco, para voce ter o que mostrar
no video. Para rodar:  python popular.py
"""
import banco

banco.cria_tabelas()
conexao = banco.conecta()

# Apaga o que ja existe, para nao duplicar
conexao.execute("DELETE FROM despesa")
conexao.execute("DELETE FROM reserva")

reservas = [
    ("Mariana Souza",   "Airbnb",  "2027-01-02", "2027-01-06", 3200),
    ("John Miller",     "Booking", "2027-01-08", "2027-01-15", 5250),
    ("Familia Rezende", "Direto",  "2027-01-16", "2027-01-20", 4500),
    ("Pedro Lima",      "Direto",  "2027-02-12", "2027-02-17", 5000),
]
for r in reservas:
    conexao.execute(
        "INSERT INTO reserva (hospede, plataforma, check_in, check_out, valor) "
        "VALUES (?, ?, ?, ?, ?)", r
    )

despesas = [
    ("2027-01-06", "limpeza",    "Faxina depois do check-out",  180, None),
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
print("Pronto! 4 reservas e 5 despesas cadastradas.")
