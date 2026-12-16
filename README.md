# PassHub - Radar de Preços de Passagens

Sistema feito para consultar o histórico de tarifas aéreas por rota e mostrar de forma rápida se o preço atual vale a pena ou está caro[cite: 9].

## Público-Alvo
- **Viajantes (usuário final da PassHub):** pessoas que querem comprar passagens para viajar e economizar, mas não têm tempo de ficar monitorando a oscilação de tarifas o dia todo[cite: 2, 17]. Precisam bater o olho na tela e saber se o preço de hoje está bom ou caro[cite: 2, 12].
- **Agentes de viagens e empresas parceiras:** profissionais que atendem clientes no piloto da PassHub e precisam consultar o histórico da rota, a tendência recente e o melhor dia da semana para orientar o momento certo da emissão[cite: 2].

## Arquivos do Projeto
- `schema.sql`: cria as tabelas normalizadas `rotas`, `voos` e `precos` no SQLite com chaves estrangeiras e restrições `UNIQUE`.
- `carregar_dados.py`: script em Python puro que lê o `precos-ficticios.csv` e popula o banco `radar.db`.
- `consultas.sql`: consultas SQL com menor preço, média, teto, volatilidade, tendência dos últimos 7 dias, classificação de tarifas e melhor dia da semana.
- `app.py`: servidor local em Python nativo (`http.server` + `sqlite3`) que lê o `radar.db` e entrega os dados em JSON na rota `/api/dados`.
- `index.html`: tela web em HTML/JS puro com seletor de rota, cards de decisão, gráfico e tabela comparativa.
- `DECISOES.md`: anotações sobre o que priorizei, o que ficou de fora por falta de tempo e onde discordei do assistente da Clari[cite: 10].

## Como Rodar
1. Crie o banco e carregue os dados do CSV:
   ```bash
   python carregar_dados.py
   ```
2. Suba o servidor local:
   ```bash
   python app.py
   ```
3. Abra `http://127.0.0.1:8000` no navegador e escolha a rota no menu superior.

## Regra de "Bom Preço"
- **Preço Ótimo:** 10% ou mais abaixo da média histórica da rota (`preco <= media * 0.90`).
- **Preço Justo:** entre 10% abaixo e 5% acima da média (`media * 0.90 < preco <= media * 1.05`).
- **Preço Alto:** mais de 5% acima da média (`preco > media * 1.05`).

**Por que 10% abaixo da média:**
Os preços variam muito no mesmo trecho ao longo dos meses (passando de 75% a 150% de diferença entre o menor e o maior valor na base analisada). Esperar pelo menor preço absoluto da história faz o viajante perder boas janelas de compra; um desconto de 10% ou mais já garante economia real com frequência.

## Análises Disponíveis no Sistema
- **Resumo por rota:** mostra o menor preço histórico, a média, o teto e a variação percentual do trecho.
- **Tendência recente (últimos 7 dias):** compara a média dos últimos 7 dias com a média histórica para indicar se os preços estão `Em queda` (-5% ou mais), `Estável` ou `Em alta` (+5% ou mais).
- **Melhor dia da semana:** identifica no SQL (`consultas.sql`, usando `strftime('%w', data)`) qual dia da semana costuma ter a menor tarifa média em cada rota.

## Ideia Criativa Implementada
Além da listagem básica de tarifas, coloquei na tela web um **gráfico de evolução diária (menor preço do dia vs. média da rota no dia)** usando `Chart.js`, junto com o card de **tendência dos últimos 7 dias** e os selos coloridos das **3 faixas de preço**[cite: 17, 18].

**Como isso ajuda o usuário final da PassHub:**
Olhar só um preço isolado não diz se a passagem está subindo ou caindo[cite: 18]. Com o gráfico histórico e a tendência recente lado a lado, quem vai viajar entende de relance o comportamento daquela rota e decide com segurança se compra na hora (`Preço Ótimo` ou tendência `Em alta`) ou espera alguns dias[cite: 12, 18].