# Etapa 1: entender os dados

## O que é constrained-off

É a redução da geração por ordem do ONS, com a usina em condições de gerar. Na imprensa, costuma aparecer como *curtailment* ou "corte".

## Como ler uma linha

Cada linha mostra uma usina, ou um conjunto de usinas, durante **30 minutos**.

| Coluna | Significado |
| --- | --- |
| `nom_usina` | Nome da usina ou do conjunto |
| `din_instante` | Início da meia hora, no horário de Brasília |
| `val_geracao` | Quanto gerou, em MW médios |
| `val_geracaonaorealizadaapurada` | Quanto deixou de gerar, em MW médios, calculado pelo ONS |
| `cod_razaorestricao` | Motivo do corte |
| `nom_pontoconexao` | Onde a usina se liga à rede |

## MW não é MWh

- **MW** é potência: o ritmo da geração em um instante.
- **MWh** é energia: a quantidade acumulada.

Como cada linha vale meia hora: **MWh = MW médios × 0,5**. Uma usina cortada em 40 MW durante 30 minutos perde 20 MWh.

## Motivos do corte

| Código | Motivo | Uma bateria ajudaria? |
| --- | --- | --- |
| `ENE` | Sobra de energia no sistema | Em tese, sim: guarda para a noite |
| `CNF` | Segurança da rede | Depende de haver espaço depois |
| `REL` | Equipamento externo indisponível | Depende da duração |
| `PAR` | Limite previsto no parecer de acesso | Depende do limite |

A última coluna é hipótese deste projeto, a ser discutida na etapa 4.

## Validação

- [ ] Os testes passam.
- [ ] Há 0 linhas repetidas.
- [ ] Novembro tem 1.440 meias horas por usina (30 dias × 48).
- [ ] O Assú Sol foi identificado pelo nome e pelo ponto de conexão.
