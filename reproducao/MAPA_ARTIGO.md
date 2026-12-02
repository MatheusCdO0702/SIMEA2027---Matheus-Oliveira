# Mapa de reprodução do artigo E6

Referência: Word `E6_Artigo_versao2_corrigida.docx`. Numeração referente a essa versão; alterações posteriores exigem atualizar este mapa.

Todos os caminhos abaixo são relativos a `Simulador_Auto2_V24/resultados/E5_20261201_163441_109583_e5`, salvo indicação contrária. A execução `--modo e5` gera todos os blocos; `--modo verificacao` gera apenas os testes. Separador dos CSVs: `;`, decimal: vírgula. Filtrar por **bloco, cenário e modalidade**, não apenas cenário, pois registros se repetem entre blocos.

## Tabelas

| Artigo | Arquivo / seleção / cálculo |
|---|---|
| Tabela 1: parâmetros físicos | `auditoria/registro_execucao.json`, objeto `parametros`; origens bibliográficas são as citadas no artigo. |
| Tabela 2: tarifas e custos | Mesmo registro: tarifas Verde/Azul, Fio B, CAPEX, taxa de desconto e horizontes. São entradas, não estimativas obtidas do solver. |
| Tabela 3: cenários | Estratégias definidas no artigo e no simulador: C0/C0b sem FV/BESS, C1 otimizado sem FV/BESS, C2 com FV, C3 com FV/BESS. |
| Tabela 4: verificação | `tabelas/verificacao.csv`: casos A/B/C/D/E/F e grandezas indicadas. A tabela resume sete linhas dos 18 testes. |
| Tabela 5: convergência | `tabelas/cenarios.csv`: estados `CONVERGIDO` ou `VIAVEL_COM_GAP`; agrupar pelo primeiro componente de `bloco`; contar linhas e calcular máximos de `gap_pct` e `tempo_total_s`. `perfil`, `solar`, `capacidade`, `robustez` correspondem aos rótulos perfil de chegada, baixa geração, dimensionamento, regularizador. Não contar heurísticas ou diagnósticos. |
| Tabela 6: base técnica | `cenarios.csv`, `bloco=base`, `modalidade=verde`: `pico_kW`, `reducao_pico_vs_C0_pct`, `fator_carga`, `energia_ponta_kWh_dia`. Conferir coincidência com Azul. |
| Tabela 7: base financeira | Mesmo bloco; `demanda_Rmes`, `energia_Rmes`, `fatura_Rmes`, divididos por 1.000; Verde e C0 Azul. |
| Tabela 8: permanência | `bloco=permanencia/4.0h`, `6.0h`, `8.0h`, `10.0h`, Verde: faturas C2/C3 e diferença /1.000; regularizador = `100*regularizador_Rmes(C3)/(fatura(C2)-fatura(C3))`, indefinido com economia zero. |
| Tabela 9: fluxos | Mesmos blocos: `autoconsumo_FV_pct`, `injecao_kWh_dia`, `energia_ponta_kWh_dia`, `EFC_mes`. |
| Tabela 10: carregadores | `bloco=carregadores/N`, Verde, C1–C3: faturas /1.000 e maior gap entre os três. N=1 é diagnóstico de inviabilidade, sem fatura comparável. |
| Tabela 11: FV anual | `tabelas/financeiro_anual.csv`, `componente=FV`: CAPEX, economia /1.000, payback, VPL /1.000.000. Horizonte 25 anos, taxa 10%. |
| Tabela 12: dimensionamento | `tabelas/capacidade_bess.csv`: capacidade, crédito, economia /1.000, EFC anual, `CAPEX_liquido_FOM_RkWh`. |
| Tabela 13: baixa geração | `cenarios.csv`, C2 Verde, blocos `base`, `solar/p5_p15`, `solar/p10_observado`: pico, fatura /1.000 e economia = [C1 base − C2 do perfil]/1.000. C3 coincide. |
| Tabela 14: sementes | `cenarios.csv`, `sementes/LP/0` a `sementes/LP/9`, Verde: picos C0–C3; calcular média e máximo. Linha base = semente 42, bloco `base`. `sementes_resumo.csv` contém estatísticas consolidadas; três sementes MILP são um conjunto distinto. |

Arredondar somente na apresentação. As contas usam precisão integral. Na redação, R$ 2.116/mês em 8 h é diferença de incumbentes: cerca de R$ 22 correspondem ao gap de C2; substituir sua fatura pelo `fatura_min_LB` dá cerca de R$ 2.094/mês.

## Figuras

| Artigo | Origem |
|---|---|
| Figura 1 | `figuras_artigo/figura_01_esquema.png`; desenho conceitual do balanço e componentes. Parâmetros da Tabela 1; não está em escala. |
| Figura 2 | `tabelas/perfis_operacao.csv`, Verde, `base`: potência importada C0/C1/C2/C3 e fluxos FV/carga/descarga de C3. |
| Figura 3 | Mesmo CSV, Verde, `permanencia/4.0h`. |
| Figura 4 | `tabelas/cenarios.csv`, Verde, prefixo `frota/`: pico e fatura /1.000 por frota, cinco cenários. |
| Figura 5 | `tabelas/fronteira.csv`: grade permanência × crédito. Usar `CAPEX_MILP_bruto_RkWh`/`CAPEX_MILP_liquido_RkWh` nas oito células confirmadas; nas demais, colunas LP. Marcar as confirmações com asterisco; contornos 1.100 e 1.500 são interpolados. Não confundir os valores LP automáticos com os valores MILP apresentados no artigo. |
| Figura 6 | `tabelas/cenarios.csv`, Verde, prefixos `contrato/inverno/` e `contrato/p5_p15/`: faturas C2/C3 por contrato e diferença C2−C3 no mesmo contrato. Não interpretar diferença dos mínimos da grade como valor exclusivo do BESS. |

`reproducao/gerar_figuras.py` implementa a reprodução numérica das Figuras 2–6. Os PNGs de `figuras_artigo` são cópias das imagens efetivas do DOCX, para preservar a apresentação original. O script novo não é o programa original de diagramação e não promete identidade de pixels.

## Contas e interpretação

- Economia incremental: fatura da referência menos fatura da alternativa, para mesmo atendimento e mesmas entradas. Regularizador não integra a fatura.
- Anuidade: `a = (1-(1+i)**(-n))/i`. BESS: `i=0,10`, `n=10`.
- CAPEX de equilíbrio bruto = `economia_anual*a/capacidade_nominal`.
- CAPEX líquido = bruto / `(1+0,025*a)`; regularizador não é descontado novamente como FOM.
- VPL líquido = `-CAPEX+(economia_anual-0,025*CAPEX)*a`.
- Anualização: seis meses médios por perfil sazonal; 182/183 dias e 130/131 dias com ponta. Não substituir por `12*economia_mes_inverno`.
- Feriados: a estimativa textual preserva despachos, com seis exclusões no semestre de verão e três no inverno. Para cada crédito, partir das linhas anuais C2/C3 correspondentes da fronteira; descontar `6*ΔE_ponta_verao*(tar_ponta-tar_fora)+3*ΔE_ponta_inverno*(tar_ponta-tar_fora)` da economia anual, e recalcular o CAPEX líquido. É sensibilidade de primeira ordem, sem otimização adicional; não a confundir com uma rodada anual com feriados.
- Caso G: o manifesto preserva exemplo fixo de 764 kWh. O artigo explicita reconstrução posterior usando cerca de 844 kWh, obtidos dos 843,53 kWh de C2 em 4 h, e incorpora demais componentes. O teste unitário relevante é o valor por kWh em `verificacao.csv`, não igualdade entre os totais dos dois exemplos.
- Os limites físicos exportados estão em `auditoria/auditoria.csv`; os resíduos das soluções aceitas não incluem diagnósticos com déficit. Extremos de todos os limites internos não são exportados, conforme ressalva do artigo.

## Conferência realizada

O ZIP original foi conferido contra o Word corrigido: 253 comparações numéricas das Tabelas 4–14, sem divergências além do arredondamento permitido. Também foram conferidos o hash, as contas de equilíbrio, os perfis e os resultados centrais citados. Essa conferência não é reexecução independente do solver nem validação experimental.
