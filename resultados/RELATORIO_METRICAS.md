# Relatório de métricas

Gerado em 08/12/2026 12:09 por `relatorio_metricas.py`. 2095 métricas de 27 arquivos de `resultados/` (lista completa em [`metricas_todas.csv`](metricas_todas.csv)).

## O que mudou

Sem referência para comparar (`metricas_todas.csv` ainda não existe em `HEAD`). Este relatório passa a ser a referência a partir do próximo commit.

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

