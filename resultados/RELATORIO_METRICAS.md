# Relatório de métricas

Gerado por `relatorio_metricas.py` (roda no fim de `executar_tudo.py`). 2095 métricas de 27 arquivos de `resultados/` (lista completa em [`metricas_todas.csv`](metricas_todas.csv)).

## O que mudou

Referência: `b755781 Relatório de métricas: todas as métricas num arquivo e o que mudou desde o último commit`.

* **0** métricas mudaram, **42** são novas e **42** deixaram de existir.

### Métricas novas (por arquivo)

| arquivo | nº de métricas novas |
|---|---|
| 4a_desempenho.csv | 16 |
| 4a_modelos_reduzidos.csv | 2 |
| tabela1_cenarios.csv | 24 |

### Métricas que deixaram de existir

| arquivo | métrica | valor |
|---|---|---|
| 4a_desempenho.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: MAE | 6.2 |
| 4a_desempenho.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: R2 | 0.104 |
| 4a_desempenho.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: RMSE | 7.79 |
| 4a_desempenho.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: dp_MAE |  |
| 4a_desempenho.csv | sem_1991_2002 / Rendimento de dois anos antes Y(t-2) / nan :: MAE | 5.73 |
| 4a_desempenho.csv | sem_1991_2002 / Rendimento de dois anos antes Y(t-2) / nan :: R2 | 0.189 |
| 4a_desempenho.csv | sem_1991_2002 / Rendimento de dois anos antes Y(t-2) / nan :: RMSE | 7.52 |
| 4a_desempenho.csv | sem_1991_2002 / Rendimento de dois anos antes Y(t-2) / nan :: dp_MAE |  |
| 4a_desempenho.csv | serie_completa / Persistência histórica M(t) / nan :: MAE | 6.26 |
| 4a_desempenho.csv | serie_completa / Persistência histórica M(t) / nan :: R2 | 0.054 |
| 4a_desempenho.csv | serie_completa / Persistência histórica M(t) / nan :: RMSE | 8.11 |
| 4a_desempenho.csv | serie_completa / Persistência histórica M(t) / nan :: dp_MAE |  |
| 4a_desempenho.csv | serie_completa / Rendimento de dois anos antes Y(t-2) / nan :: MAE | 6.24 |
| 4a_desempenho.csv | serie_completa / Rendimento de dois anos antes Y(t-2) / nan :: R2 | -0.055 |
| 4a_desempenho.csv | serie_completa / Rendimento de dois anos antes Y(t-2) / nan :: RMSE | 8.66 |
| 4a_desempenho.csv | serie_completa / Rendimento de dois anos antes Y(t-2) / nan :: dp_MAE |  |
| 4a_modelos_reduzidos.csv | sem_1991_2002 / completo / nan / nan :: MAE | 4.19 |
| 4a_modelos_reduzidos.csv | serie_completa / completo / nan / nan :: MAE | 4.69 |
| tabela1_cenarios.csv | sem_1991_2002 / C1 Base / nan :: MAE | 4.18 |
| tabela1_cenarios.csv | sem_1991_2002 / C1 Base / nan :: R2 | 0.57 |
| tabela1_cenarios.csv | sem_1991_2002 / C1 Base / nan :: RMSE | 5.4 |
| tabela1_cenarios.csv | sem_1991_2002 / C1 Base / nan :: p_safra_vs_M | 0.0091 |
| tabela1_cenarios.csv | sem_1991_2002 / C4 Completo, safra inteira fora / nan :: MAE | 6.08 |
| tabela1_cenarios.csv | sem_1991_2002 / C4 Completo, safra inteira fora / nan :: R2 | 0.175 |
| tabela1_cenarios.csv | sem_1991_2002 / C4 Completo, safra inteira fora / nan :: RMSE | 7.47 |
| tabela1_cenarios.csv | sem_1991_2002 / C4 Completo, safra inteira fora / nan :: p_safra_vs_M | 0.709 |
| tabela1_cenarios.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: MAE | 6.2 |
| tabela1_cenarios.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: R2 | 0.104 |
| tabela1_cenarios.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: RMSE | 7.79 |
| tabela1_cenarios.csv | sem_1991_2002 / Persistência histórica M(t) / nan :: p_safra_vs_M |  |
| tabela1_cenarios.csv | serie_completa / C1 Base / nan :: MAE | 4.54 |
| tabela1_cenarios.csv | serie_completa / C1 Base / nan :: R2 | 0.438 |
| tabela1_cenarios.csv | serie_completa / C1 Base / nan :: RMSE | 6.26 |
| tabela1_cenarios.csv | serie_completa / C1 Base / nan :: p_safra_vs_M | 0.0032 |
| tabela1_cenarios.csv | serie_completa / C4 Completo, safra inteira fora / nan :: MAE | 6.05 |
| tabela1_cenarios.csv | serie_completa / C4 Completo, safra inteira fora / nan :: R2 | 0.113 |
| tabela1_cenarios.csv | serie_completa / C4 Completo, safra inteira fora / nan :: RMSE | 7.86 |
| tabela1_cenarios.csv | serie_completa / C4 Completo, safra inteira fora / nan :: p_safra_vs_M | 0.728 |
| tabela1_cenarios.csv | serie_completa / Persistência histórica M(t) / nan :: MAE | 6.26 |
| tabela1_cenarios.csv | serie_completa / Persistência histórica M(t) / nan :: R2 | 0.054 |
| tabela1_cenarios.csv | serie_completa / Persistência histórica M(t) / nan :: RMSE | 8.11 |
| tabela1_cenarios.csv | serie_completa / Persistência histórica M(t) / nan :: p_safra_vs_M |  |

## Tabelas principais

### Tabela 1: cenários 1 a 4 (MAE, RMSE em sacas/ha)

`tabela1_cenarios.csv`

| conjunto | cenario | MAE | RMSE | R2 | p_safra_vs_M | p_safra_vs_C1_[Holm] |
|---|---|---|---|---|---|---|
| serie_completa | Persistência histórica M(t) | 6.26 | 8.11 | 0.054 |  |  |
| serie_completa | C1 Base | 4.54 | 6.26 | 0.438 | 0.0032 |  |
| serie_completa | C2 Base + clima | 4.71 | 6.44 | 0.405 | 0.0191 | 0.3507 [1.0] |
| serie_completa | C3 Base + NDVI | 4.76 | 6.38 | 0.415 | 0.0287 | 0.3341 [1.0] |
| serie_completa | C4 Completo | 4.69 | 6.38 | 0.415 | 0.0144 | 0.2947 [1.0] |
| serie_completa | C4 Completo, safra inteira fora | 6.05 | 7.86 | 0.113 | 0.728 |  |
| sem_1991_2002 | Persistência histórica M(t) | 6.2 | 7.79 | 0.104 |  |  |
| sem_1991_2002 | C1 Base | 4.18 | 5.4 | 0.57 | 0.0091 |  |
| sem_1991_2002 | C2 Base + clima | 4.24 | 5.48 | 0.556 | 0.0301 | 0.9168 [1.0] |
| sem_1991_2002 | C3 Base + NDVI | 4.34 | 5.55 | 0.545 | 0.0749 | 0.2467 [1.0] |
| sem_1991_2002 | C4 Completo | 4.19 | 5.4 | 0.569 | 0.0301 | 0.709 [1.0] |
| sem_1991_2002 | C4 Completo, safra inteira fora | 6.08 | 7.47 | 0.175 | 0.709 |  |

### Tabela 2: previsores de seca e de geada (cenários 5 e 6)

`tabela2_previsores.csv`

| previsor | safras | N | MAE_RF | MAE_so_controles | MAE_baseline | p_Wilcoxon_RF_vs_baseline |
|---|---|---|---|---|---|---|
| seca | 2014, 2015, 2016, 2017 | 40 | 4.16 | 4.27 | 4.21 | 0.995 |
| geada | 1994, 1995, 2000, 2001, 2021, 2022, 2023 | 70 | 6.9 | 7.28 | 5.91 | 0.984 |
| geada (sem 2000 e 2001) | 1994, 1995, 2021, 2022, 2023 | 50 | 4.61 | 5.87 | 5.71 | 0.015 |

### Tabela 3: safras de evento (média dos municípios, sacas/ha)

`tabela3_safras_de_evento.csv`

| Safra | Evento | Real | Queda | Persistência | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1995 | Geada 1994, 1ª safra | 13.1 | -7.2 | 20.3 | 16.9 | 18.0 | 15.6 | 17.3 |  | 16.9 |
| 1996 | Geada 1994, 2ª safra | 19.9 | -0.4 | 18.1 | 18.9 | 20.8 | 19.6 | 20.9 |  |  |
| 2014 | Seca 2014, enchimento | 26.9 | 1.4 | 25.6 | 28.4 | 28.0 | 28.9 | 28.3 | 24.1 |  |
| 2015 | Seca 2014, florada | 26.6 | 1.1 | 27.5 | 28.0 | 27.8 | 28.0 | 28.0 | 27.6 |  |
| 2022 | Geada 2021, 1ª safra | 20.5 | -6.8 | 27.3 | 21.5 | 21.2 | 21.6 | 21.4 |  | 26.1 |
| 2023 | Geada 2021, 2ª safra | 24.6 | -2.7 | 24.6 | 23.4 | 25.7 | 24.7 | 25.0 |  | 27.9 |

### Erro por município (Cenário 4 × persistência)

`erro_por_municipio.csv`

| Municipio | erro_rf | erro_baseline | reducao_pct |
|---|---|---|---|
| Itamogi | 6.85 | 8.66 | 20.87 |
| Monte Belo | 6.61 | 6.23 | -6.18 |
| Nova Resende | 5.74 | 7.27 | 21.01 |
| Arceburgo | 4.65 | 5.52 | 15.77 |
| Guaranesia | 4.5 | 6.09 | 26.14 |
| Jacui | 4.2 | 6.03 | 30.44 |
| Juruaia | 4.15 | 4.81 | 13.61 |
| Muzambinho | 4.02 | 5.73 | 29.93 |
| Cabo Verde | 3.29 | 6.35 | 48.17 |
| Guaxupe | 2.9 | 5.9 | 50.76 |

