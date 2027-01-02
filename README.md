# Solar + bateria no RN: o caso Assú Sol

Quanta energia o complexo solar Assú Sol deixou de gerar em 2026, e uma bateria traria vantagem comercial ao aproveitar parte dela?

> Estudo com dados públicos. A bateria é simulada: não existe no complexo e não representa um projeto da empresa. As contas são um estudo, não uma recomendação de investimento.

## Resultado em uma frase

De setembro a novembro de 2026, o ONS cortou 27% a 42% da geração possível do Assú Sol a cada mês, quase sempre por sobra de energia ao meio-dia. Uma bateria vende essa energia à noite por cerca de quatro vezes o preço, mas só com ela não se paga: precisaria somar a receita do leilão de capacidade (LRCAP).

## As quatro perguntas

| Pergunta | Resposta | Detalhes |
| --- | --- | --- |
| 1. O que aconteceu? | De set a nov de 2026, 185.710 MWh cortados, de 27% a 42% da geração possível por mês | [Etapa 2](docs/etapa2_cortes_2026.md) |
| 2. Por que aconteceu? | 75% por sobra de energia (ENE). O salto de setembro vem, em grande parte, do cálculo do ONS: de jan a ago, o corte apurado está subestimado | [Etapa 2](docs/etapa2_cortes_2026.md) |
| 3. Quanto custou? | Cerca de R$ 11 milhões pelo PLD do Nordeste, em média R$ 59/MWh, quase o preço mínimo | [Etapa 3](docs/etapa3_receita.md) |
| 4. O que fazer? | A bateria vende a energia cortada por R$ 240 a R$ 250/MWh, mas leva de 26 a 75 anos para se pagar só com isso. Precisa somar receita de capacidade (LRCAP) | [Etapa 4](docs/etapa4_bateria.md) |

## Etapas

- [x] 1. Encontrar o Assú Sol nos dados do ONS: `Conj. Assu Sol`, código `CJU_RNASO` ([etapa 1](docs/etapa1_dados.md))
- [x] 2. Energia cortada em 2026 e seus motivos ([etapa 2](docs/etapa2_cortes_2026.md))
- [x] 3. Juntar os cortes ao preço por hora ([etapa 3](docs/etapa3_receita.md))
- [x] 4. Simular três tamanhos de bateria ([etapa 4](docs/etapa4_bateria.md))
- [ ] 5. Página interativa, relatório curto e publicação

Referências, e o que é dado real ou hipótese: [docs/referencias.md](docs/referencias.md).

## Um achado sobre os dados

Até agosto de 2026, a geração de referência do ONS (o quanto a usina poderia gerar) ficou abaixo da própria geração da usina, e o corte apurado saiu perto de zero, embora o ONS tenha registrado motivo de corte em 221 a 630 meias horas por mês. Por isso, as contas de preço e de bateria usam só setembro a novembro. O programa `src/diagnostico.py` mostra a comparação.

## Como executar

Requer Python 3.11 ou mais recente. No PowerShell, dentro da pasta do projeto:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest

# Dados do ONS: um mês, ou janeiro a novembro de 2026
.venv\Scripts\python -m src.baixar 2026-11
1..11 | ForEach-Object { .venv\Scripts\python -m src.baixar ("2026-{0:D2}" -f $_) }

.venv\Scripts\python -m src.conferir      # etapa 1: procura o Assú Sol
.venv\Scripts\python -m src.anual         # etapa 2: cortes por mês e por motivo
.venv\Scripts\python -m src.diagnostico   # etapa 2: confere o que o ONS preencheu
.venv\Scripts\python -m src.receita       # etapa 3: valor da energia cortada
.venv\Scripts\python -m src.bateria       # etapa 4: simulação da bateria
```

As etapas 3 e 4 precisam do arquivo `pld_horario_2026.csv`, baixado à mão na CCEE (o site bloqueia downloads por programa) e colocado em `dados/brutos`.

No Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`.

## Dados

- ONS, [Restrição de operação por constrained-off de usinas fotovoltaicas](https://dados.ons.org.br/dataset/restricao_coff_fotovoltaica), licença Creative Commons Atribuição. O ONS pode revisar os valores depois de publicados.
- CCEE, [PLD horário](https://dadosabertos.ccee.org.br/dataset/pld_horario).

Os dados não ficam no repositório (`.gitignore`): os programas baixam ou leem os arquivos em `dados/brutos`.
