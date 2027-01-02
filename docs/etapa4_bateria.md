# Etapa 4: a bateria se paga?

Gerado por `python -m src.bateria`, com os dados reais de setembro a novembro de 2026 (ONS e PLD do Nordeste).

## Regra simulada, dia a dia

- Antes das 17h, a bateria carrega só com a energia cortada pelo ONS, limitada pela potência e pela capacidade.
- A partir das 17h, vende nas meias horas de PLD mais alto.
- Eficiência de ida e volta de 85%, duração de 4 horas, manutenção de 2% do custo por ano.
- A bateria não compra energia da rede.

## Resultado

| Bateria | Corte recuperado | Vendido (MWh) | Receita set–nov (R$) | Preço médio de venda (R$/MWh) |
| --- | ---: | ---: | ---: | ---: |
| 50 MW / 200 MWh | 9,2% | 14.510 | 3.618.278 | 249,4 |
| 100 MW / 400 MWh | 17,8% | 28.089 | 6.934.694 | 246,9 |
| 200 MW / 800 MWh | 33,5% | 52.811 | 12.633.830 | 239,2 |

## Anos para pagar (cenário otimista)

O otimista supõe que o ritmo de setembro a novembro se repete o ano todo. No cenário conservador (só setembro a novembro rendem), nenhuma bateria se paga.

| Bateria | R$ 1.250/kWh | R$ 1.742/kWh | R$ 1.900/kWh |
| --- | ---: | ---: | ---: |
| 50 MW | 26,3 | 46,2 | 55,0 |
| 100 MW | 28,1 | 50,2 | 60,2 |
| 200 MW | 32,6 | 61,1 | 75,0 |

## Conclusão

- Cada MWh recuperado vale cerca de R$ 240 a R$ 250, quatro vezes os R$ 59 do meio-dia.
- Só com a energia cortada, a bateria não se paga.
- A bateria de 50 MW renderia cerca de R$ 290 mil por MW por ano, perto dos R$ 300 mil/MW por ano estimados pela Modo Energy para a arbitragem no Brasil.
- Uma bateria nova precisa de cerca de R$ 1,13 milhão por MW por ano para empatar (Modo Energy): a energia cortada cobre de 22% a 26% disso. O restante teria de vir de receita de capacidade (leilão LRCAP).

## Comparação com o estudo da Alvarez & Marsal e ABEEólica

O corte recuperado (até 33,5%) ficou abaixo dos 54% do estudo, que usou uma bateria proporcionalmente maior: 30 MW para uma usina de 100 MW.

## Fontes das hipóteses

- Custo de R$ 1.250/kWh: Aurora Energy Research, R$ 5 mil por kW para 4 horas (eixos).
- Custo de R$ 1.742/kWh: estudo publicado pela Brasil Energia (US$ 120/kWh mais impostos).
- Custo de R$ 1.900/kWh: teto da faixa de mercado de R$ 1.100 a R$ 1.900/kWh (NeoFeed).
- Eficiência de 85%, arbitragem de R$ 300 mil/MW·ano e empate de R$ 1,13 milhão/MW·ano: Modo Energy.
- Manutenção de 2% ao ano: hipótese do projeto.