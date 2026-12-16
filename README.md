# Radar de Preços de Passagens — PassHub

## O que esse projeto faz
O Radar de Preços de Passagens monitora e analisa o histórico de tarifas aéreas por rota, companhia e voo ao longo do tempo. A partir de uma base histórica armazenada em banco relacional (SQLite), o sistema calcula métricas como menor preço, preço médio, variação e tendência, classificando automaticamente se uma tarifa atual representa um "bom preço" ou está cara em relação ao histórico.

## Quem é o usuário
O usuário principal é o agente de viagens da PassHub, que atende clientes com agilidade (muitas vezes via WhatsApp) e precisa de argumentos objetivos e imediatos para fechar a emissão antes que a tarifa suba. Em vez de olhar apenas uma média genérica, o agente precisa bater o olho e enxergar piso e teto histórico, economia em reais e percentual, volatilidade da rota (para gerar senso de urgência real) e comparação entre emissão em dinheiro ou milhas.

## Regra de "Bom Preço"

Para ajudar o agente de viagens a decidir rápido se vale a pena fechar a emissão na hora, defini três faixas comparando o valor da passagem com a média histórica daquela rota:

- **Preço Ótimo (bom preço):** pelo menos **10% abaixo da média** da rota (`preco <= media * 0.90`).
- **Preço Justo:** entre **10% abaixo e 5% acima da média**.
- **Preço Alto:** mais de **5% acima da média**.

**Por que 10% abaixo da média?**
Tarifas aéreas oscilam bastante no mesmo trecho (nos dados analisados, a variação passa de 75% a 150% entre piso e teto). Uma queda de 10% ou mais já garante uma economia relevante para o cliente sem depender de esperar o menor preço absoluto da história, que é raro e pode fazer o agente perder o timing da venda.
