import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


def classificar_preco(preco, media):
    if preco <= media * 0.90:
        return "Preço Ótimo"
    if preco <= media * 1.05:
        return "Preço Justo"
    return "Preço Alto"


def buscar_dados_rota(rota_id):
    conn = sqlite3.connect("radar.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    rotas = [
        dict(r)
        for r in cur.execute(
            "SELECT id, origem || ' -> ' || destino AS nome FROM rotas ORDER BY nome"
        ).fetchall()
    ]

    if not rotas:
        conn.close()
        return {"rotas": []}

    ids_validos = {r["id"] for r in rotas}
    if rota_id not in ids_validos:
        rota_id = rotas[0]["id"]

    resumo = dict(
        cur.execute(
            """
            SELECT
                r.id AS rota_id,
                r.origem || ' -> ' || r.destino AS rota,
                COUNT(p.id) AS total_cotacoes,
                ROUND(MIN(p.preco), 2) AS preco_minimo,
                ROUND(AVG(p.preco), 2) AS preco_medio,
                ROUND(MAX(p.preco), 2) AS preco_maximo,
                ROUND(((MAX(p.preco) - MIN(p.preco)) / MIN(p.preco)) * 100, 1) AS volatilidade_pct,
                ROUND(AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END), 2) AS media_recente,
                CASE
                    WHEN AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END) <= AVG(p.preco) * 0.95 THEN 'Em queda'
                    WHEN AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END) >= AVG(p.preco) * 1.05 THEN 'Em alta'
                    ELSE 'Estável'
                END AS tendencia
            FROM rotas r
            JOIN voos v ON v.rota_id = r.id
            JOIN precos p ON p.voo_id = v.id
            WHERE r.id = ?
            GROUP BY r.id
            """,
            (rota_id,),
        ).fetchone()
    )

    ultimo_row = cur.execute(
        """
        SELECT p.preco, p.data, v.companhia, v.numero_voo
        FROM precos p
        JOIN voos v ON v.id = p.voo_id
        WHERE v.rota_id = ?
        ORDER BY p.data DESC, p.id DESC
        LIMIT 1
        """,
        (rota_id,),
    ).fetchone()

    ultimo_preco = round(ultimo_row["preco"], 2)
    diff_pct = round(((ultimo_preco - resumo["preco_medio"]) / resumo["preco_medio"]) * 100, 1)
    resumo["ultimo_preco"] = ultimo_preco
    resumo["ultima_data"] = ultimo_row["data"]
    resumo["veredito"] = classificar_preco(ultimo_preco, resumo["preco_medio"])

    if diff_pct < 0:
        resumo["detalhe_veredito"] = f"{abs(diff_pct)}% abaixo da média"
    elif diff_pct > 0:
        resumo["detalhe_veredito"] = f"{diff_pct}% acima da média"
    else:
        resumo["detalhe_veredito"] = "Na média histórica"

    historico = [
        dict(r)
        for r in cur.execute(
            """
            SELECT
                p.data,
                ROUND(MIN(p.preco), 2) AS menor_preco,
                ROUND(AVG(p.preco), 2) AS preco_medio
            FROM precos p
            JOIN voos v ON v.id = p.voo_id
            WHERE v.rota_id = ?
            GROUP BY p.data
            ORDER BY p.data ASC
            """,
            (rota_id,),
        ).fetchall()
    ]

    media_base = resumo["preco_medio"]
    ofertas = [
        dict(r)
        for r in cur.execute(
            """
            SELECT
                v.companhia,
                v.numero_voo,
                p.data,
                ROUND(p.preco, 2) AS preco,
                ROUND((? - p.preco), 2) AS economia_reais,
                ROUND(((? - p.preco) / ?) * 100, 1) AS economia_pct,
                CASE
                    WHEN p.preco <= ? * 0.90 THEN 'Preço Ótimo'
                    WHEN p.preco <= ? * 1.05 THEN 'Preço Justo'
                    ELSE 'Preço Alto'
                END AS classificacao
            FROM precos p
            JOIN voos v ON v.id = p.voo_id
            WHERE v.rota_id = ?
            ORDER BY p.preco ASC
            LIMIT 15
            """,
            (media_base, media_base, media_base, media_base, media_base, rota_id),
        ).fetchall()
    ]

    conn.close()
    return {
        "rotas": rotas,
        "resumo": resumo,
        "historico": historico,
        "ofertas": ofertas,
    }


class RadarHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            with open("index.html", "r", encoding="utf-8") as f:
                html = f.read().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/dados":
            params = parse_qs(parsed.query)
            rota_id = int(params.get("rota_id", ["1"])[0])
            payload = json.dumps(buscar_dados_rota(rota_id), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    servidor = HTTPServer(("127.0.0.1", 8000), RadarHandler)
    print("Radar de Precos rodando em http://127.0.0.1:8000 (Ctrl+C para encerrar)")
    servidor.serve_forever()
