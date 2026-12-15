import csv
import sqlite3

DB_PATH = "radar.db"
SCHEMA_PATH = "schema.sql"
CSV_PATH = "precos-ficticios.csv"


def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Cria as 3 tabelas a partir do schema.sql
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        cursor.executescript(f.read())

    cursor.execute("PRAGMA foreign_keys = ON;")

    # 2. Lê o CSV em UTF-8 e popula as tabelas normalizadas
    with open(CSV_PATH, "r", encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            origem = linha["origem"].strip()
            destino = linha["destino"].strip()
            companhia = linha["companhia"].strip()
            numero_voo = linha["numero_voo"].strip()
            data = linha["data"].strip()
            preco = float(linha["preco"])

            # Insere ou ignora a rota e recupera o id
            cursor.execute(
                "INSERT OR IGNORE INTO rotas (origem, destino) VALUES (?, ?)",
                (origem, destino),
            )
            cursor.execute(
                "SELECT id FROM rotas WHERE origem = ? AND destino = ?",
                (origem, destino),
            )
            rota_id = cursor.fetchone()[0]

            # Insere ou ignora o voo e recupera o id
            cursor.execute(
                """
                INSERT OR IGNORE INTO voos (rota_id, companhia, numero_voo)
                VALUES (?, ?, ?)
                """,
                (rota_id, companhia, numero_voo),
            )
            cursor.execute(
                """
                SELECT id FROM voos
                WHERE rota_id = ? AND companhia = ? AND numero_voo = ?
                """,
                (rota_id, companhia, numero_voo),
            )
            voo_id = cursor.fetchone()[0]

            # Insere o preço do dia
            cursor.execute(
                """
                INSERT OR IGNORE INTO precos (voo_id, data, preco)
                VALUES (?, ?, ?)
                """,
                (voo_id, data, preco),
            )

    conn.commit()

    # 3. Valida a quantidade de registros carregados
    for tabela in ("rotas", "voos", "precos"):
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        total = cursor.fetchone()[0]
        print(f"Tabela '{tabela}': {total} registros")

    conn.close()


if __name__ == "__main__":
    main()
