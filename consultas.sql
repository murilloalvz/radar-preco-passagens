-- 1. Resumo geral por rota: Piso, Media, Teto, Volatilidade e Tendencia recente
SELECT
    r.id AS rota_id,
    r.origem || ' -> ' || r.destino AS rota,
    COUNT(p.id) AS total_cotacoes,
    ROUND(MIN(p.preco), 2) AS preco_minimo,
    ROUND(AVG(p.preco), 2) AS preco_medio,
    ROUND(MAX(p.preco), 2) AS preco_maximo,
    ROUND(((MAX(p.preco) - MIN(p.preco)) / MIN(p.preco)) * 100, 1) AS volatilidade_pct,
    ROUND(AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END), 2) AS media_ultimos_7_dias,
    CASE
        WHEN AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END) <= AVG(p.preco) * 0.95 THEN 'Em queda'
        WHEN AVG(CASE WHEN p.data >= '2026-12-07' THEN p.preco END) >= AVG(p.preco) * 1.05 THEN 'Em alta'
        ELSE 'Estável'
    END AS tendencia
FROM rotas r
JOIN voos v ON v.rota_id = r.id
JOIN precos p ON p.voo_id = v.id
GROUP BY r.id, r.origem, r.destino
ORDER BY volatilidade_pct DESC;

-- 2. Classificacao de preco (Preco Otimo, Justo ou Alto) e melhores oportunidades
WITH media_rotas AS (
    SELECT
        v.rota_id,
        AVG(p.preco) AS preco_medio
    FROM voos v
    JOIN precos p ON p.voo_id = v.id
    GROUP BY v.rota_id
)
SELECT
    r.origem || ' -> ' || r.destino AS rota,
    v.companhia,
    v.numero_voo,
    p.data,
    ROUND(p.preco, 2) AS preco_atual,
    ROUND(m.preco_medio, 2) AS media_rota,
    ROUND(m.preco_medio - p.preco, 2) AS economia_reais,
    ROUND(((m.preco_medio - p.preco) / m.preco_medio) * 100, 1) AS economia_pct,
    CASE
        WHEN p.preco <= m.preco_medio * 0.90 THEN 'Preço Ótimo'
        WHEN p.preco <= m.preco_medio * 1.05 THEN 'Preço Justo'
        ELSE 'Preço Alto'
    END AS classificacao
FROM precos p
JOIN voos v ON v.id = p.voo_id
JOIN rotas r ON r.id = v.rota_id
JOIN media_rotas m ON m.rota_id = r.id
WHERE p.preco <= m.preco_medio * 0.90
ORDER BY economia_pct DESC
LIMIT 10;

-- 3. Melhor dia da semana para comprar por rota
SELECT
    r.origem || ' -> ' || r.destino AS rota,
    CASE strftime('%w', p.data)
        WHEN '0' THEN 'Domingo'
        WHEN '1' THEN 'Segunda'
        WHEN '2' THEN 'Terça'
        WHEN '3' THEN 'Quarta'
        WHEN '4' THEN 'Quinta'
        WHEN '5' THEN 'Sexta'
        WHEN '6' THEN 'Sábado'
    END AS dia_semana,
    COUNT(p.id) AS qtd_voos,
    ROUND(AVG(p.preco), 2) AS preco_medio_dia,
    ROUND(MIN(p.preco), 2) AS menor_preco_dia
FROM rotas r
JOIN voos v ON v.rota_id = r.id
JOIN precos p ON p.voo_id = v.id
GROUP BY r.id, strftime('%w', p.data)
ORDER BY r.origem, r.destino, preco_medio_dia ASC;

-- 4. Evolucao diaria de precos de uma rota (base para o grafico de tendencia)
SELECT
    r.origem || ' -> ' || r.destino AS rota,
    p.data,
    ROUND(MIN(p.preco), 2) AS menor_preco_dia,
    ROUND(AVG(p.preco), 2) AS preco_medio_dia
FROM rotas r
JOIN voos v ON v.rota_id = r.id
JOIN precos p ON p.voo_id = v.id
WHERE r.origem = 'GRU' AND r.destino = 'GIG'
GROUP BY r.id, p.data
ORDER BY p.data ASC;
