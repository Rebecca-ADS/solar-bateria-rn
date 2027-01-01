# Etapa 2: cortes do Assú Sol em 2026

Dados do ONS de janeiro a novembro de 2026 (dezembro ainda não publicado), só do `Conj. Assu Sol` (`CJU_RNASO`). Gerado por `python -m src.anual`.

## Por mês

| Mês | Gerou (MWh) | Cortado (MWh) | Corte |
| --- | ---: | ---: | ---: |
| jan | 121.005 | 105 | 0,1% |
| fev | 132.760 | 0 | 0,0% |
| mar | 138.652 | 0 | 0,0% |
| abr | 120.085 | 241 | 0,2% |
| mai | 102.499 | 105 | 0,1% |
| jun | 100.854 | 268 | 0,3% |
| jul | 91.602 | 13 | 0,0% |
| ago | 97.913 | 418 | 0,4% |
| set | 106.600 | 76.203 | 41,7% |
| out | 135.953 | 61.448 | 31,1% |
| nov | 128.096 | 48.060 | 27,3% |
| **Total** | **1.276.017** | **186.859** | **12,8%** |

## Por motivo

| Motivo | Cortado (MWh) | Parte do total |
| --- | ---: | ---: |
| ENE: sobra de energia | 140.973 | 75,4% |
| CNF: segurança da rede | 23.710 | 12,7% |
| REL: equipamento externo | 22.176 | 11,9% |
## Motivo mês a mês (meses com corte relevante)

| Mês | CNF (rede) | ENE (sobra) | REL (equipamento) | Total |
| --- | ---: | ---: | ---: | ---: |
| set | 13.490 (18%) | 58.356 (77%) | 4.357 (6%) | 76.203 |
| out | 9.539 (16%) | 46.663 (76%) | 5.245 (9%) | 61.448 |
| nov | 514 (1%) | 35.099 (73%) | 12.447 (26%) | 48.060 |

- A sobra de energia (ENE) foi o motivo principal nos três meses.
- Os três motivos saltaram juntos em setembro: confirmar se foi mudança real ou de registro do ONS.
- Em novembro, o REL subiu para 26%: possível manutenção de linha ou subestação perto do Assú.
## O que chama atenção

- De janeiro a agosto, o corte ficou abaixo de 0,5% em todos os meses.
- Setembro, outubro e novembro concentram 99% do corte do ano.
- Três quartos do corte foram por sobra de energia (ENE), o tipo em que uma bateria mais pode ajudar.

## A investigar

- O salto de setembro é real ou houve mudança na forma de registro do ONS?
- Hipótese: segundo semestre com mais vento e sol no Nordeste, gerando sobra de energia.
- Próximo passo: ver os motivos mês a mês e procurar notícias ou notas do ONS sobre setembro de 2026.

## Validação

- [x] Os testes passam (8 passed).
- [x] Todos os meses estão completos (1.344 meias horas em fevereiro; 1.440 ou 1.488 nos demais).
- [x] A soma dos motivos bate com o total cortado (186.859 MWh).
## Investigação do salto de setembro (01/01/2027)

Feita com `python -m src.diagnostico`, que soma mês a mês todas as colunas do ONS para o Assú Sol.

| Mês | Gerou (MWh) | Referência: poderia gerar (MWh) | Meias horas com motivo de corte |
| --- | ---: | ---: | ---: |
| jan | 121.005 | 13.725 | 492 |
| ago | 97.913 | 18.069 | 630 |
| set | 106.600 | 179.541 | 636 |
| out | 135.953 | 196.814 | 593 |
| nov | 128.096 | 163.947 | 576 |

- De janeiro a agosto, a geração de referência ficou abaixo da própria geração, o que é impossível se ela representasse a usina inteira. Por isso, o corte apurado deu perto de zero.
- De setembro a novembro, a referência fica perto de geração + corte: os dados são consistentes.
- O ONS registrou motivo de corte o ano todo (221 a 630 meias horas por mês).

**Conclusão:** o salto de setembro vem, em grande parte, do cálculo do ONS. O total do ano está subestimado, e a base confiável para a etapa 4 são setembro a novembro.

**Hipótese a confirmar:** em 2026, o ONS refez as funções de produtividade das usinas solares por causa da Portaria MME 140 (prazo final em 30/09/2026).