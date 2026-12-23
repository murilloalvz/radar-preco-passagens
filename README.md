# Radar de Preços de Passagens

Ferramenta de análise de preços de passagens em Python e SQL, com interface web simples para classificar se a tarifa atual de uma rota está boa ou cara.
O histórico de preços fica em um banco SQLite normalizado, e as análises (média, volatilidade, tendência e melhor dia da semana) são feitas em SQL.

## Funcionalidades

- Seletor de rota com resumo da tarifa: menor preço, média, teto e volatilidade do trecho
- Veredito do preço mais recente em três faixas: **Preço Ótimo**, **Preço Justo** e **Preço Alto**
- Tendência recente da rota (em queda, estável ou em alta)
- Gráfico de evolução diária: menor preço do dia vs. média da rota no dia
- Tabela com as ofertas mais baratas da rota e a economia em relação à média
- Consultas SQL prontas em `consultas.sql`, incluindo melhor dia da semana para comprar por rota
- API JSON local em `/api/dados?rota_id=<id>`

## Stack

**Python (biblioteca padrão) • SQLite • SQL • HTML • JavaScript • Chart.js**

## Fluxo da aplicação

```text
precos-ficticios.csv
    ↓
carregar_dados.py (normaliza e popula o SQLite)
    ↓
radar.db (rotas → voos → precos)
    ↓
app.py (http.server + sqlite3, consultas de agregação)
    ↓
/api/dados (JSON) → index.html (cards, gráfico e tabela)
```

## Modelagem e regras

O banco é normalizado em três tabelas, com chaves estrangeiras e restrições `UNIQUE` para evitar duplicidade na carga:

- `rotas` — origem e destino (`UNIQUE(origem, destino)`)
- `voos` — companhia e número do voo por rota (`UNIQUE(rota_id, companhia, numero_voo)`)
- `precos` — uma cotação por voo e data (`UNIQUE(voo_id, data)`)

Principais consultas (detalhes em `consultas.sql`):

1. **Resumo por rota** — piso, média, teto, volatilidade percentual e tendência recente com `MIN`/`AVG`/`MAX` e `CASE`
2. **Classificação de preço** — CTE com a média de cada rota e comparação de cada cotação contra essa média
3. **Melhor dia da semana** — agrupamento com `strftime('%w', data)` e média por dia
4. **Evolução diária** — menor preço e média por dia, base do gráfico

Regra de classificação, sempre em relação à média histórica da rota:

- **Preço Ótimo:** 10% ou mais abaixo da média (`preco <= media * 0.90`)
- **Preço Justo:** entre 10% abaixo e 5% acima da média (`media * 0.90 < preco <= media * 1.05`)
- **Preço Alto:** mais de 5% acima da média (`preco > media * 1.05`)

A tendência compara a média recente com a média histórica: queda a partir de 5% abaixo, alta a partir de 5% acima, estável entre os dois.

## Estrutura

```text
radar-preco-passagens/
├── DECISOES.md
├── README.md
├── app.py
├── carregar_dados.py
├── consultas.sql
├── index.html
├── precos-ficticios.csv
├── radar.db
└── schema.sql
```

- `schema.sql` — criação das tabelas `rotas`, `voos` e `precos`
- `carregar_dados.py` — lê o CSV e popula o `radar.db`
- `consultas.sql` — as quatro análises em SQL
- `app.py` — servidor local (`http.server` + `sqlite3`) e endpoint `/api/dados`
- `index.html` — tela web com seletor de rota, cards, gráfico e tabela

## Executando localmente

O projeto usa só a biblioteca padrão do Python, sem dependências externas para instalar.

```bash
git clone https://github.com/murilloalvz/radar-preco-passagens.git
cd radar-preco-passagens
python -m venv venv
```

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source venv/bin/activate
```

Crie o banco, carregue os dados e suba o servidor:

```bash
python carregar_dados.py
python app.py
```

Depois abra `http://127.0.0.1:8000` no navegador e escolha a rota no seletor.

## Possíveis evoluções

- Índices nas chaves estrangeiras e na data das cotações
- Janela de tendência calculada a partir da data mais recente da base, em vez de data fixa na consulta
- Tratamento de outliers e sazonalidade na média histórica
- Ingestão assíncrona de novas cotações
- Testes automatizados da regra de classificação

## Autor

**Murillo Lourenço**
ADS — FATEC Sorocaba
