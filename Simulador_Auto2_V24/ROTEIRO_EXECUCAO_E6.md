# Roteiro de execução para a E6 (código Simulador_V22_4.py)

Entrega: 08/12 (terça), 23h59. Hoje: 01/12.

## 1. O que mudou no código (V22.3 → V22.4)

Só duas frentes, como pedido. O resto do código é idêntico (63 linhas de diferença no total).

| # | Alteração | Onde |
|---|---|---|
| 1 | Posto ponta passa de 18h–21h para **17h30–20h30**: `IDX_PONTA = range(70, 82)`, derivado de `PONTA_INI_H=17.5` e `PONTA_FIM_H=20.5`, com `assert` de segurança | topo do arquivo |
| 2 | Dois trechos tinham os índices **72 e 84 fixos** para calcular o pico fora de ponta da modalidade Azul. Agora usam `IDX_PONTA.start/stop`. Sem isso a Azul ficaria inconsistente | linhas ~506 e ~620 |
| 3 | Caso de verificação **F** (um veículo inteiramente na ponta) tinha chegada fixa no intervalo 72. Agora usa `IDX_PONTA.start`. O valor esperado (R$ 3.207,68/mês) não muda | `executar_verificacao` |
| 4 | Faixa cinza da Figura 01 passa a 17,5–20,5 h; texto de `referencia_temporal` atualizado | figuras e parâmetros |
| 5 | Sementes: padrão passa de **3 para 10** (sementes 0 a 9, em LP). MILP continua nas 3 primeiras, como na E5 (parâmetro `n_sementes_milp`, padrão 3) | `parametros_padrao`, `executar_matriz` |
| 6 | Nova tabela `tabelas/sementes_resumo.csv`: média, desvio, mínimo e **máximo** do pico por cenário (C0 a C3) e método, comparados ao dia da semente 42, mais a demanda faturável no máximo. Só resume linhas já calculadas, não altera nenhuma otimização | `resumir_sementes` |
| 7 | `VERSAO='22.4-E6'`. `CODIGO_ORIGEM_SHA256` agora aponta para a V22.3 usada na E5 (`21bc1da3…26d0fd`, confere com o hash impresso no artigo) | topo |

Não alterei: tarifas, calendário (22 dias úteis, lista de feriados vazia), distribuição de chegadas de Walz e Rudion (os blocos 15–18 h e 18–21 h são **dados da literatura**, não o posto tarifário), FV, BESS, solver e as verificações.

**Hash do arquivo entregue:** `c78c971b9f0cab437990ea2b9ef24e0d5d2d86a6b0098d452ee12e5d10047fed` (arquivo com quebras de linha CRLF, como o original). Se você abrir e salvar o arquivo em um editor que mude as quebras de linha ou espaços, o hash muda. Confira com `sha256sum` (Linux/Mac) ou `Get-FileHash -Algorithm SHA256 Simulador_V22_4.py` (Windows PowerShell). O hash que vai no artigo deve ser o do arquivo que você de fato executou, e ele também aparece em `auditoria/registro_execucao.json` (campo `codigo_sha256`).

Limite do que eu fiz: este ambiente não tem PuLP/HiGHS, então **não executei a otimização**. Testei só a sintaxe, as constantes de ponta e a lógica do resumo de sementes com dados fictícios. A primeira execução abaixo (verificação) é justamente o teste de fumaça.

## 2. Preparação (uma vez)

1. Use **as mesmas versões** da E5 (o professor reexecutou com elas): Python 3.13.7, PuLP 3.3.2, highspy 1.15.1, NumPy 2.3.3, pandas 2.3.3, Matplotlib 3.10.6.
2. Use a **mesma pasta de cache NASA** (`dados_nasa_v22`) ao lado do script.
3. Coloque `Simulador_V22_4.py` na mesma pasta onde estava a V22.3.
4. **Guarde intacta a pasta de resultados da E5.** Ela é a referência 18h–21h para a comparação.
5. Feche Excel e visualizadores de CSV durante a execução (o código reclama de arquivo aberto).
6. Use um PC ligado na tomada, sem hibernação. A E5 levou 55,9 min.

## 3. Execuções

### Execução 1: verificação (leva poucos minutos; faça primeiro)

```
python Simulador_V22_4.py --modo verificacao
```

Critério de aprovação: **18/18 verificações aprovadas**, incluindo o caso F com R$ 3.207,68/mês. Se algum caso falhar, **pare e me envie** `tabelas/verificacao.csv` e o texto do terminal. Não rode a próxima.

### Execução 2: rodada completa E6 (cerca de 1 h; pode ser um pouco mais por causa das 7 sementes extras)

```
python Simulador_V22_4.py --modo e5
```

(O nome do modo continua `e5` porque é o nome da matriz de casos no código; a pasta de saída também começa com `E5_`. A versão correta aparece em `registro_execucao.json` como `22.4-E6`.)

Se o script perguntar algo, responda que mantém os parâmetros padrão. Não altere gap, tempos ou sementes.

### Execução 3 (recomendada, opcional): repetir a execução 2 uma vez

Serve só para você saber se algum resultado muda por limite de tempo. Na E5, C2 e C3 com 2 carregadores já terminavam por tempo e o professor obteve valores diferentes dos seus nesses dois casos. Se der tempo, rode de novo e **compare cenarios.csv**; diferenças só nesses dois casos são esperadas e devem ser declaradas como já foram.

### Não precisa rodar

- Referência de potência constante (item 5 do professor): era opcional e não está no escopo pedido.
- Janela 18h–21h de novo: você já tem na pasta da E5. A comparação 17h30–20h30 × 18h–21h sai dos dois resultados.

## 4. Conferências de sanidade (faça antes de me enviar)

Os números do professor com a janela 17h30–20h30 servem de referência. Os seus devem ficar próximos:

| Item | Esperado (teste do professor) |
|---|---|
| C1 e C2 da base | **não mudam** (picos 618,81 e 585,73 kW; faturas R$ 169,6 e R$ 110,5 mil) |
| Fatura Verde de C0 | sobe para **cerca de R$ 269,8 mil/mês** (E5: 244,8 mil) |
| Redução da fatura C0 → C1 | cerca de **37,1%** (E5: 30,70%) |
| Economia do BESS, 4 h, crédito 1 | cerca de **R$ 26,3 mil/mês** em LP (E5: R$ 24,3 mil) |
| Verificação | 18/18 aprovadas |
| `tabelas/sementes_resumo.csv` | existe, com 4 linhas LP (C0 a C3) e 4 MILP, `n_sementes`=10 nas LP e 3 nas MILP |

Se algum valor divergir muito, me avise antes de escrever qualquer coisa.

## 5. O que você precisa me devolver

Dentro da pasta `resultados/E5_<data>_e5/` (a da execução 2), envie:

**Essenciais**
1. `LEIA_PRIMEIRO.md`
2. `auditoria/registro_execucao.json` (hash do código, versões, tempo total, contagem de estados)
3. `tabelas/cenarios.csv`
4. `tabelas/comparacoes.csv`
5. `tabelas/financeiro_anual.csv`
6. `tabelas/fronteira.csv`
7. `tabelas/capacidade_bess.csv`
8. `tabelas/verificacao.csv`
9. `tabelas/sementes_resumo.csv` (novo; é o centro do item 3 do professor)
10. `tabelas/perfis_operacao.csv`
11. `auditoria/auditoria.csv` e `auditoria/solver.csv` (gaps, tempos e resíduos das Tabelas 4 e 5)

**Figuras (pasta `figuras/`)**: todas, em especial `01_operacao_base`, `05_fronteira_anual`, `07_sementes`, `04_permanencia`, `06_contrato`, `08_baixa_geração` e `09_capacidade_BESS`. O artigo usa as Figuras 2 a 6 e elas mudam com a janela de ponta.

**Referências da E5 (para eu comparar antes e depois)**
12. Os mesmos `cenarios.csv`, `comparacoes.csv`, `financeiro_anual.csv` e `fronteira.csv` da execução da E5, se ainda os tiver (renomeie com o sufixo `_E5`).

**Informações de texto (copie do terminal ou me diga)**
13. Mensagem final do terminal e o tempo total.
14. Se algum caso terminou por limite de tempo ou ficou com gap acima de 0,2%.
15. O hash SHA-256 do `Simulador_V22_4.py` que você executou.

Se algum arquivo for grande, os CSV podem ir compactados em .zip.

## 6. O que eu faço com isso (e o que ainda é com você)

Com esses arquivos eu monto as seções da E6: Resumo e Abstract, Tabelas 4 a 14 e texto de Resultados atualizados, grade de CAPEX de equilíbrio como resultado principal (item 1 do professor), tabela e discussão das dez sementes com o máximo (item 3), sensibilidade 17h30–20h30 × 18h–21h e Conclusões.

Fica com você, e posso redigir quando quiser:
- Fonte datada de mercado para o CAPEX de BESS e a fonte oficial do posto ponta (resolução da EDP SP, para citar no texto).
- Texto oficial da REN 1.000 no site da ANEEL e decisão sobre o reajuste de 23/10/2026 (recomendo manter a exclusão declarando a data).
- Declaração de uso de IA, README, licença e tag do repositório (e atualizar o hash no artigo).
- Limpar o campo Assunto dos metadados do PDF.

## 7. Cronograma sugerido

| Dia | Atividade |
|---|---|
| 01/12 (hoje) | Execuções 1 e 2; conferências da seção 4 |
| 02/12 | Me enviar os arquivos; eu devolvo a nova versão dos Resultados e do Resumo |
| 03–04/12 | Fontes (CAPEX, posto ponta, REN 1.000); rascunho das Conclusões |
| 05–06/12 | Revisão de forma, referências, siglas, IA, repositório |
| 07/12 | Conferência final do PDF contra os CSV; envio com folga |
| 08/12 | Prazo (o atraso custa 2 pontos por dia) |
