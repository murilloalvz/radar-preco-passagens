# PassHub - Radar de Preços de Passagens

Sistema feito para consultar o histórico de preços de passagens por rota e ajudar a decidir se a tarifa atual está valendo a pena ou está cara.

## Arquivos do projeto
- `schema.sql`: cria as tabelas `rotas`, `voos` e `precos` no SQLite.
- `carregar_dados.py`: lê o `precos-ficticios.csv` e joga os dados no banco `radar.db`.
- `consultas.sql`: consultas SQL com menor preço, média, tendência recente, classificação das tarifas e melhor dia da semana.
- `app.py`: servidor local em Python puro que lê o `radar.db` e devolve os dados em JSON (`/api/dados`).
- `index.html`: página web com seletor de rota, cards de resumo, gráfico e tabela de tarifas.
- `DECISOES.md`: anotações sobre o que priorizei, o que ficou de fora e os ajustes feitos no caminho.

## Como rodar
1. Crie o banco e carregue os dados:
   ```bash
   python carregar_dados.py
   ```
2. Inicie o servidor local:
   ```bash
   python app.py
   ```
3. Abra `http://127.0.0.1:8000` no navegador.

## Regra de "Bom Preço"
- **Preço Ótimo:** 10% ou mais abaixo da média histórica da rota (`preco <= media * 0.90`).
- **Preço Justo:** entre 10% abaixo e 5% acima da média.
- **Preço Alto:** mais de 5% acima da média.

Defini 10% abaixo da média como "bom preço" porque os valores variam muito no mesmo trecho. Esse desconto já representa uma economia real sem depender de esperar pelo menor preço absoluto da história, que quase nunca aparece.

## Ideia criativa implementada
Além da lista simples de preços, coloquei um gráfico de evolução diária (menor preço vs. média do dia) usando Chart.js, junto com um card de tendência dos últimos 7 dias (`Em queda`, `Estável` ou `Em alta`) e os selos coloridos com as 3 faixas de preço.

Isso ajuda quem vai viajar a bater o olho e entender se o preço daquela rota está subindo ou caindo antes de fechar a compra, em vez de olhar só um valor solto sem contexto.