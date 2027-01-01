# Etapa 3: quanto valia a energia cortada

Gerado por `python -m src.receita`. Junta o corte de cada meia hora do `Conj. Assu Sol` ao PLD horário do Nordeste (CCEE, [PLD horário 2026](https://dadosabertos.ccee.org.br/dataset/pld_horario)). Usa só setembro a novembro, os meses com corte apurado consistente (etapa 2).

## Por mês

| Mês | Cortado (MWh) | Valor pelo PLD (R$) | Preço médio do corte (R$/MWh) |
| --- | ---: | ---: | ---: |
| set | 76.203 | 4.695.015 | 61,6 |
| out | 61.448 | 3.547.217 | 57,7 |
| nov | 48.060 | 2.754.436 | 57,3 |
| **Total** | **185.710** | **10.996.668** | **59,2** |

## Por hora do dia

- O corte acontece das 5h às 17h, com pico entre 9h e 10h (cerca de 25 mil MWh em cada hora no período).
- Nessas horas, o PLD fica perto do piso de R$ 57,31/MWh.
- À noite, o PLD médio sobe: R$ 296,9/MWh às 18h e R$ 278,0/MWh às 19h. Das 17h às 21h, a média foi R$ 221,7/MWh.

## O que isso indica para a etapa 4

A energia cortada vale pouco na hora em que é cortada. Se fosse guardada e vendida das 17h às 21h, renderia cerca de R$ 195/MWh (R$ 221,7 × 88% de eficiência da bateria), mais de 3 vezes os R$ 59 de hoje. Conta aproximada, a confirmar na simulação.

## Limites

- O PLD é o preço de curto prazo. A usina também vende por contratos, com preços não públicos: o valor é uma estimativa, não o prejuízo exato da empresa.
- Janeiro a agosto ficaram de fora porque o corte apurado nesses meses está subestimado.

## Validação

- [x] Os testes passam (11 passed).
- [x] Todas as meias horas encontraram um preço (0 sem preço).s