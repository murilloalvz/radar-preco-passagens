# Decisões do Projeto - PassHub

## O que priorizei
Como o tempo era curto, foquei primeiro em deixar o fluxo principal funcionando bem de ponta a ponta antes de inventar coisas extras:
- Dividi o banco SQLite em três tabelas (`rotas`, `voos` e `precos`) com chaves estrangeiras e `UNIQUE` para não repetir nome de rota e companhia o tempo todo nem duplicar dados se eu rodasse o script de novo.
- Fiz tanto a importação do CSV (`carregar_dados.py`) quanto o servidor (`app.py`) usando só bibliotecas nativas do Python (`csv`, `sqlite3`, `http.server` e `json`). Assim qualquer pessoa roda o projeto direto sem precisar instalar pandas ou flask.
- Foquei em consultas que ajudam a decidir rápido: menor preço, média da rota, tendência dos últimos 7 dias e a classificação em três faixas (`Preço Ótimo`, `Preço Justo` e `Preço Alto`).
- Na tela (`index.html`), priorizei fazer o `<select>` buscar os dados da rota pelo `fetch` e atualizar tudo sem recarregar a página, sem gastar tempo demais estilizando.

## O que ficou de fora por falta de tempo
- Comparativo com milhas: queria mostrar quanto a mesma passagem sairia em pontos (Smiles, LATAM Pass, Azul) para comparar se compensa mais pagar no dinheiro ou emitir em milhas.
- Busca de voos em tempo real: usei só a base CSV do desafio, sem criar um robô para coletar preços novos na internet.
- Alertas automáticos: não deu tempo de fazer um aviso por WhatsApp ou e-mail quando surgir um `Preço Ótimo`.
- Mais filtros na tela: faltou colocar filtro por companhia aérea e escolha de período direto na página.

## Onde discordei do assistente da Clari e o que mudei
- Manter 3 classificações em vez de 2: na etapa da interface, o assistente sugeriu simplificar o aviso para só "Bom preço" ou "Caro". Preferi manter as três faixas (`Preço Ótimo`, `Preço Justo` e `Preço Alto`) porque para quem compra passagem faz diferença saber se o valor está só na média normal ou se é um desconto real de pelo menos 10%.
- Trocar a importação do SQLite por script Python: a ideia inicial de usar `.import` direto no terminal do SQLite deu problema no meu Windows e quebrou os acentos (como na companhia "VoeJá"). Resolvi escrevendo o `carregar_dados.py` forçando `encoding="utf-8"` e usando um dicionário em memória para guardar os IDs das rotas.
- Limpar regra repetida no `app.py`: no primeiro rascunho do servidor, a mesma regra de `CASE WHEN` tinha ficado duplicada dentro do SQL com vários `?` repetidos, mesmo já existindo a função `classificar_preco()` no Python. Tirei isso da query e deixei a regra num lugar só.
