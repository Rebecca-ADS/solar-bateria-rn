# Solar + bateria no RN: o caso Assú Sol

Quanta energia o complexo solar Assú Sol deixou de gerar em 2026, e uma bateria traria vantagem comercial ao aproveitar parte dela?

> Estudo com dados públicos. A bateria será simulada: não existe no complexo e não representa um projeto da empresa. As contas são um estudo, não uma recomendação de investimento.

## As quatro perguntas

| Capítulo | Pergunta | Dados |
| --- | --- | --- |
| 1. O que aconteceu? | Quanta energia foi cortada, por mês e por hora? | ONS |
| 2. Por que aconteceu? | Sobra de energia ou limite da rede? | ONS |
| 3. Quanto custou? | Quanta receita deixou de entrar? | ONS e CCEE |
| 4. O que fazer? | A bateria se paga? Em que cenário? | Todos, mais o custo da bateria |

O capítulo 4 traz um demonstrativo estimado, com e sem bateria. O resultado da Engie entra como contexto, porque a empresa não divulga um demonstrativo só do Assú Sol nos relatórios consultados.

## Etapas
- [x] 1. Conferir se o Assú Sol aparece nos dados do ONS (concluída: em novembro de 2026, 27,3% da geração possível foi cortada)
- [ ] 2. Capítulos 1 e 2: energia cortada em 2026 e seus motivos
- [ ] 3. Capítulo 3: juntar os cortes ao preço por hora
- [ ] 4. Capítulo 4: simular três tamanhos de bateria e montar o demonstrativo
- [ ] 5. Página interativa, relatório curto e publicação

Referências, e o que é dado real ou hipótese: [docs/referencias.md](docs/referencias.md).

## Como executar

Requer Python 3.11 ou mais recente. No PowerShell, dentro da pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m src.baixar
.venv\Scripts\python -m src.conferir
```

No Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`.

## Dados

ONS, [Restrição de operação por constrained-off de usinas fotovoltaicas](https://dados.ons.org.br/dataset/restricao_coff_fotovoltaica), licença Creative Commons Atribuição. O ONS pode revisar os valores depois de publicados.
