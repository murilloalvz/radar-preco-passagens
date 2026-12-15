import csv
import sqlite3

conn = sqlite3.connect("radar.db")
cursor = conn.cursor()

with open("schema.sql", "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

cursor.execute("PRAGMA foreign_keys = ON;")

rotas_cache = {}

with open("precos-ficticios.csv", "r", encoding="utf-8", newline="") as f:
    for linha in csv.DictReader(f):
        chave_rota = (linha["origem"].strip(), linha["destino"].strip())

        if chave_rota not in rotas_cache:
            cursor.execute(
                "INSERT OR IGNORE INTO rotas (origem, destino) VALUES (?, ?)",
                chave_rota,
            )
            cursor.execute(
                "SELECT id FROM rotas WHERE origem = ? AND destino = ?",
                chave_rota,
            )
            rotas_cache[chave_rota] = cursor.fetchone()[0]

        rota_id = rotas_cache[chave_rota]
        companhia = linha["companhia"].strip()
        numero_voo = linha["numero_voo"].strip()

        cursor.execute(
            "INSERT OR IGNORE INTO voos (rota_id, companhia, numero_voo) VALUES (?, ?, ?)",
            (rota_id, companhia, numero_voo),
        )
        cursor.execute(
            "SELECT id FROM voos WHERE rota_id = ? AND companhia = ? AND numero_voo = ?",
            (rota_id, companhia, numero_voo),
        )
        voo_id = cursor.fetchone()[0]

        cursor.execute(
            "INSERT OR IGNORE INTO precos (voo_id, data, preco) VALUES (?, ?, ?)",
            (voo_id, linha["data"].strip(), float(linha["preco"])),
        )

conn.commit()

for tabela in ("rotas", "voos", "precos"):
    total = cursor.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
    print(f"{tabela}: {total}")

conn.close()
