# Recarga inteligente de caminhões com geração fotovoltaica e BESS

**Autor: Matheus Carneiro de Oliveira.** Material de reprodução do artigo “Análise de Demanda de Potência e Estratégias de Recarga Inteligente com Integração Fotovoltaica para Frotas de Veículos Pesados Elétricos”, desenvolvido na disciplina PME3541, com preparação para o SIMEA 2027. O repositório não implica aceite ou publicação no congresso.

O estudo compara recarga não coordenada (C0), uma regra de evitar a ponta (C0b), recarga otimizada (C1), integração FV (C2) e FV com armazenamento estacionário (C3). Examina pico, fatura, flexibilidade operacional e CAPEX de equilíbrio do BESS. O armazenamento ocioso no caso-base de 10 h é um resultado do modelo, não uma falha a corrigir.

## Qual versão usar

| Pasta | Uso |
|---|---|
| `Simulador_Auto2_V24` | Execução da E6; script `Simulador_V22_4.py`, versão interna `22.4-E6`. |
| `Simulador_Auto2_V22_3` | Histórico da E5. Não misturar suas tabelas com as da E6. |
| `reproducao` | Mapa do artigo, checagem de integridade e reprodução de gráficos sem solver. |
| `figuras_artigo` | PNGs efetivamente inseridos no Word da E6, preservados sem recompressão. |

Os nomes `V24` (pasta), `V22_4` (script) e `22.4-E6` identificam a mesma execução documentada. O modo de linha de comando ainda se chama `e5`; ele executa também esta matriz da E6. Alguns textos de console preservam rótulos antigos. O arquivo executado é identificado pelo hash, não por esses rótulos.

## Resultados de referência

Pasta da execução completa:
`Simulador_Auto2_V24/resultados/E5_20261201_163441_109583_e5`.

- Caso-base Verde: C0 = 3.335,56 kW e R$ 269.826/mês; C1 = 618,81 kW e R$ 169.625/mês; C2 e C3 = 585,73 kW e R$ 110.520/mês.
- Reduções C0→C1: 81,45% no pico e 37,14% na fatura.
- BESS: economia incremental aproximada de R$ 26.251, R$ 4.659 e R$ 2.116/mês em 4, 6 e 8 h; zero na base de 10 h. O valor de 8 h inclui a incerteza do incumbente de C2.
- 18 verificações aprovadas; 401 registros de cenários (não 401 otimizações independentes).
- Dez sementes em LP e três confirmações em MILP, conforme descrito abaixo.

## Conferir sem executar a otimização

Os CSVs usam `;` como separador e vírgula decimal. `N/D` indica ausência de valor, não zero. Consulte [o mapa de reprodução](reproducao/MAPA_ARTIGO.md) para a origem de cada tabela e figura.

Na raiz do repositório, com Python:

```powershell
python reproducao/verificar_integridade.py
```

O comando verifica os hashes dos arquivos de referência, sem instalar dependências nem chamar o solver. A lista cobre o código, entradas, resultados, figuras editoriais e utilitários da E6; não pretende auditar todo o histórico E5.

## Ambiente e instalação

Ambiente da execução: Windows 11, Python **3.13.7**, PuLP **3.3.2**, HiGHS via highspy **1.15.1**, NumPy **2.3.3**, pandas **2.3.3**, Matplotlib **3.10.6**. O `requirements.txt` fixa as versões dos pacotes, mas não instala o Python.

Com Python 3.13.7 previamente instalado, a partir da raiz:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Simulador_Auto2_V24/requirements.txt
```

Em Linux/macOS, o executável do ambiente é `.venv/bin/python`. O ambiente de referência e os tempos publicados são os do Windows registrado no manifesto.

## Repetir a execução

Primeiro, rode as verificações. Confira a aprovação das 18 linhas em `tabelas/verificacao.csv` antes da rodada completa.

```powershell
.\.venv\Scripts\python.exe Simulador_Auto2_V24/Simulador_V22_4.py --modo verificacao --dados Simulador_Auto2_V24/dados_nasa_v22 --saida resultados_reproduzidos
.\.venv\Scripts\python.exe Simulador_Auto2_V24/Simulador_V22_4.py --modo e5 --dados Simulador_Auto2_V24/dados_nasa_v22 --saida resultados_reproduzidos
```

Esses comandos preservam as saídas publicadas e criam subpastas datadas em `resultados_reproduzidos`. Use os padrões do script e o cache incluído, sem configuração adicional. Os parâmetros efetivos estão em `auditoria/registro_execucao.json`; os caminhos absolutos desse registro descrevem a máquina original e não precisam existir na máquina do leitor. `--dados` informa o caminho local.

A rodada completa original levou aproximadamente 54 minutos; isso não é garantia de duração. O HiGHS usa uma thread e semente 42, tolerância de gap de 0,2%, teto de 600 s por tentativa e orçamento de 900 s por caso estrito. Tempos e incumbentes podem variar com hardware e limites de tempo, especialmente com dois carregadores. Diferencie solução viável com gap, problema comprovadamente inviável e resultado heurístico.

### Sementes e calendário

- Frota-base: semente 42; mesmas realizações entre cenários comparáveis.
- Sensibilidade: sementes 0–9 em LP, com MILP adicional nas sementes 0–2.
- Posto ponta: 17h30–20h30 na grade temporal adotada; passo de 15 min.
- Mês representativo: 30 dias, 22 com ponta e 8 sem.
- Avaliação anual: 2027, dois perfis sazonais, 365 dias, 261 dias de segunda a sexta, **lista de feriados vazia**. A estimativa editorial de exclusão de feriados não é uma rodada otimizada adicional.
- Tarifas históricas EDP SP/A4, registros de 01/01 a 22/10/2026; não incluem o reajuste posterior.

### Dados solares

O cache em `Simulador_Auto2_V24/dados_nasa_v22` contém a série NASA POWER 2019–2023 e sua proveniência. Não o substitua por download atualizado se quiser reproduzir os números arquivados. Localidade: latitude −23,45°, longitude −46,53°; inclinação 23°, PR 0,80. A origem é a [NASA POWER Hourly API](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/). O Atlas INPE é referência comparativa regional, não a série horária local.

## Figuras do artigo

As imagens de `figuras_artigo` são as efetivamente inseridas no Word. Os gráficos automáticos do simulador têm outra apresentação. Para reconstruir o conteúdo numérico das Figuras 2–6, sem nova otimização:

```powershell
.\.venv\Scripts\python.exe reproducao/gerar_figuras.py
```

O script salva em `figuras_reproduzidas`, sem sobrescrever as imagens originais. Fontes, espaçamentos e pixels podem diferir; dados, unidades e seleção LP/MILP são explicitados. A Figura 1 é um esquema conceitual, não saída de simulação.

## Limitações

Frota sintética; informação perfeita; dias representativos, não cronologia mensal/anual; série solar horária replicada em intervalos de 15 min; ocupação livre dos carregadores; ausência de restrições elétricas da conexão; tarifas históricas; crédito de exportação simplificado; calendário sem feriados. O máximo de dez sementes não é o máximo de um mês real. A faixa de CAPEX é análise paramétrica, não orçamento do sistema instalado. O estudo não constitui validação experimental ou recomendação de investimento.

## Uso de inteligência artificial

Assistentes de IA generativa, incluindo ChatGPT/Codex (OpenAI) e Claude (Anthropic), apoiaram a preparação do código, a conferência de resultados e a revisão do texto. A formulação, as simulações, a verificação, a interpretação e as conclusões permanecem sob responsabilidade do autor, que revisa e aprova o conteúdo. Esses assistentes não são autores científicos.

## Integridade e citação

SHA-256 do `Simulador_Auto2_V24/Simulador_V22_4.py` executado:

```text
c78c971b9f0cab437990ea2b9ef24e0d5d2d86a6b0098d452ee12e5d10047fed
```

O mesmo hash consta da cópia `auditoria/codigo_executado.py` e do registro da execução. SHA-256 do arquivo não é o hash de um commit Git. Ao citar, indique autor, título, versão `22.4-E6`, ano 2026, URL do repositório e a **tag ou o commit exato** consultado. Não use apenas o endereço mutável da branch `main`. A tag final deve apontar para o commit que contém este pacote completo; não se declara aqui uma tag já criada.

## Licença

O código autoral é disponibilizado sob [licença MIT](LICENSE). Dados de terceiros, incluindo NASA POWER, mantêm sua origem e condições próprias; a MIT não transfere direitos sobre esses materiais. A licença do código não se estende automaticamente ao texto do artigo, às imagens editoriais ou a publicações de terceiros. Preserve a atribuição das fontes.
