# Análise regional: sul_de_minas

Base: **3330** município-safras, **90** municípios, safras 1989-2025 (critério: >= 30 safras e >= 500 ha de café). Rendimento médio 22.96 sacas/ha.

Erros em sacas/ha. `kfold` = 5 partes embaralhadas (como no TCC); `safra_fora` = todos os municípios de uma safra saem juntos do treino (a validação honesta para prever um ano novo). `MAE_safras_evento` = só nas safras 1995, 2001, 2014, 2015, 2022.

## Métricas por cenário

| validacao | cenario | n_variaveis | MAE | RMSE | R2 | MAE_safras_evento |
|---|---|---|---|---|---|---|
| kfold | Persistencia M(t) | | 5.76 | 7.92 | 0.063 | 5.4 |
| safra_fora | Persistencia M(t) | | 5.76 | 7.92 | 0.063 | 5.4 |
| kfold | C1 | 2 | 5.02 | 6.86 | 0.296 | 4.88 |
| kfold | C2 | 8 | 4.78 | 6.62 | 0.345 | 4.61 |
| kfold | C2E | 15 | 4.75 | 6.6 | 0.349 | 4.6 |
| kfold | C3_NDVI | 6 | 4.94 | 6.78 | 0.313 | 4.88 |
| kfold | C4_NDVI | 12 | 4.77 | 6.61 | 0.346 | 4.6 |
| kfold | C5_NDVI | 19 | 4.75 | 6.59 | 0.351 | 4.58 |
| kfold | C3_EVI | 6 | 4.94 | 6.77 | 0.314 | 4.84 |
| kfold | C4_EVI | 12 | 4.76 | 6.62 | 0.345 | 4.58 |
| kfold | C5_EVI | 19 | 4.75 | 6.61 | 0.348 | 4.58 |
| safra_fora | C1 | 2 | 6.2 | 8.13 | 0.012 | 5.36 |
| safra_fora | C2 | 8 | 5.83 | 7.93 | 0.06 | 6.14 |
| safra_fora | C2E | 15 | 5.9 | 8.01 | 0.041 | 6.32 |
| safra_fora | C3_NDVI | 6 | 6.05 | 7.99 | 0.046 | 5.58 |
| safra_fora | C4_NDVI | 12 | 5.82 | 7.89 | 0.07 | 5.93 |
| safra_fora | C5_NDVI | 19 | 5.83 | 7.9 | 0.067 | 5.9 |
| safra_fora | C3_EVI | 6 | 6.08 | 8.0 | 0.044 | 5.63 |
| safra_fora | C4_EVI | 12 | 5.84 | 7.9 | 0.066 | 6.25 |
| safra_fora | C5_EVI | 19 | 5.88 | 7.96 | 0.053 | 6.31 |

## Comparações (Wilcoxon por safra, ajuste de Holm)

`dif_MAE_B_menos_A` negativo = B erra menos. Significativo se `p_safra_holm` < 0,05.

| validacao | A | B | dif_MAE_B_menos_A | p_obs | p_safra | safras_B_melhor | safras | p_safra_holm |
|---|---|---|---|---|---|---|---|---|
| kfold | C1 | C2 | -0.244 | 0.0 | 0.0 | 30 | 37 | 0.0 |
| kfold | C1 | C2E | -0.271 | 0.0 | 0.0 | 30 | 37 | 0.0 |
| kfold | C2 | C2E | -0.027 | 0.0 | 0.1969 | 24 | 37 | 1.0 |
| kfold | C1 | C3_NDVI | -0.081 | 0.0009 | 0.0423 | 24 | 37 | 0.5076 |
| kfold | C2 | C4_NDVI | -0.009 | 0.5297 | 0.7093 | 20 | 37 | 1.0 |
| kfold | C4_NDVI | C5_NDVI | -0.019 | 0.006 | 0.4111 | 20 | 37 | 1.0 |
| kfold | C2E | C5_NDVI | -0.001 | 0.8074 | 0.8115 | 17 | 37 | 1.0 |
| kfold | C1 | C3_EVI | -0.082 | 0.0002 | 0.0509 | 25 | 37 | 0.5599 |
| kfold | C2 | C4_EVI | -0.012 | 0.1908 | 0.4372 | 21 | 37 | 1.0 |
| kfold | C4_EVI | C5_EVI | -0.014 | 0.0031 | 0.5809 | 20 | 37 | 1.0 |
| kfold | C2E | C5_EVI | 0.002 | 0.9704 | 0.9406 | 17 | 37 | 1.0 |
| kfold | C3_NDVI | C3_EVI | -0.001 | 0.4843 | 0.8698 | 20 | 37 | 1.0 |
| kfold | C4_NDVI | C4_EVI | -0.003 | 0.4989 | 0.6872 | 18 | 37 | 1.0 |
| kfold | C5_NDVI | C5_EVI | 0.002 | 0.6173 | 0.7542 | 17 | 37 | 1.0 |
| safra_fora | C1 | C2 | -0.37 | 0.0 | 0.1105 | 22 | 37 | 1.0 |
| safra_fora | C1 | C2E | -0.294 | 0.0 | 0.2947 | 21 | 37 | 1.0 |
| safra_fora | C2 | C2E | 0.075 | 0.1522 | 0.5505 | 17 | 37 | 1.0 |
| safra_fora | C1 | C3_NDVI | -0.147 | 0.0 | 0.1139 | 26 | 37 | 1.0 |
| safra_fora | C2 | C4_NDVI | -0.011 | 0.0168 | 0.858 | 21 | 37 | 1.0 |
| safra_fora | C4_NDVI | C5_NDVI | 0.015 | 0.2938 | 0.2947 | 22 | 37 | 1.0 |
| safra_fora | C2E | C5_NDVI | -0.072 | 0.0 | 0.1326 | 24 | 37 | 1.0 |
| safra_fora | C1 | C3_EVI | -0.116 | 0.0 | 0.1366 | 23 | 37 | 1.0 |
| safra_fora | C2 | C4_EVI | 0.009 | 0.1736 | 0.6872 | 20 | 37 | 1.0 |
| safra_fora | C4_EVI | C5_EVI | 0.042 | 0.0808 | 0.9287 | 19 | 37 | 1.0 |
| safra_fora | C2E | C5_EVI | -0.024 | 0.0 | 0.2612 | 23 | 37 | 1.0 |
| safra_fora | C3_NDVI | C3_EVI | 0.031 | 0.1021 | 0.7316 | 19 | 37 | 1.0 |
| safra_fora | C4_NDVI | C4_EVI | 0.021 | 0.0017 | 0.5505 | 15 | 37 | 1.0 |
| safra_fora | C5_NDVI | C5_EVI | 0.047 | 0.0 | 0.2424 | 13 | 37 | 1.0 |

## Intensidade do evento x quebra entre municípios

Spearman entre o índice de intensidade e a quebra relativa Y(t)/M(t) - 1 na safra afetada. Para geada e seca espera-se rho negativo (mais intensidade, mais quebra); para a temperatura mínima, positivo.

| evento | safra | variavel | N_municipios | rho_spearman | p | intensidade_min | intensidade_max | quebra_media_pct |
|---|---|---|---|---|---|---|---|---|
| geada 1994 | 1995 | GD_Geada_Inverno_t1 | 90 | 0.04 | 0.707 | 0.0 | 5.4 | -19.7 |
| geada 1994 | 1995 | Dias_Abaixo_1C_Inverno_t1 | 90 | 0.033 | 0.7542 | 0.0 | 2.0 | -19.7 |
| geada 1994 | 1995 | Tmin_Abs_Inverno_Risco_Geada_t1 | 90 | -0.044 | 0.6786 | 0.38 | 5.78 | -19.7 |
| geada 2000 | 2001 | GD_Geada_Inverno_t1 | 90 | 0.072 | 0.498 | 0.0 | 1.38 | -7.7 |
| geada 2000 | 2001 | Tmin_Abs_Inverno_Risco_Geada_t1 | 90 | -0.226 | 0.032 | 1.62 | 7.6 | -7.7 |
| seca 2014 | 2014 | DEF_Expansao_Graos | 90 | -0.011 | 0.9152 | 0.0 | 59.55 | -10.2 |
| seca 2014 | 2014 | DEF_Florada | 90 | 0.282 | 0.007 | 0.0 | 26.12 | -10.2 |
| seca 2014 | 2015 | DEF_Expansao_Graos | 90 | -0.283 | 0.0068 | 0.0 | 8.39 | -5.6 |
| seca 2014 | 2015 | DEF_Florada | 90 | -0.256 | 0.0148 | 2.97 | 141.44 | -5.6 |
| seca 2014 | 2015 | Max_Dias_Secos_Florada_t1 | 90 | -0.146 | 0.1684 | 16.0 | 21.0 | -5.6 |
| seca 2014 | 2015 | Dias_Tmax_34_Enchimento | 90 | 0.112 | 0.2944 | 0.0 | 3.0 | -5.6 |
| geada 2021 | 2022 | GD_Geada_Inverno_t1 | 90 | 0.236 | 0.0252 | 0.0 | 4.08 | -21.8 |
| geada 2021 | 2022 | Tmin_Abs_Inverno_Risco_Geada_t1 | 90 | -0.35 | 0.0007 | 0.98 | 6.55 | -21.8 |

## Calibração entre sensores (RMA, todos os municípios)

| indice | variavel | par | N | a | b | R2 |
|---|---|---|---|---|---|---|
| NDVI | NDVI_Vigor_Maximo | L7->L8 | 1314 | 0.161 | 0.8273 | 0.372 |
| NDVI | NDVI_Vigor_Maximo | L5->L7 | 1604 | 0.1234 | 0.8799 | 0.386 |
| NDVI | NDVI_Estresse_Maximo | L7->L8 | 1314 | 0.145 | 0.8503 | 0.695 |
| NDVI | NDVI_Estresse_Maximo | L5->L7 | 1604 | 0.0203 | 1.0243 | 0.38 |
| NDVI | NDVI_Florada | L7->L8 | 1314 | 0.1732 | 0.7987 | 0.591 |
| NDVI | NDVI_Florada | L5->L7 | 1604 | 0.013 | 1.0118 | 0.462 |
| EVI | EVI_Vigor_Maximo | L7->L8 | 1314 | 0.0197 | 1.0063 | 0.599 |
| EVI | EVI_Vigor_Maximo | L5->L7 | 1604 | 0.0732 | 0.9038 | 0.43 |
| EVI | EVI_Estresse_Maximo | L7->L8 | 1314 | 0.0532 | 0.9492 | 0.789 |
| EVI | EVI_Estresse_Maximo | L5->L7 | 1604 | 0.0493 | 0.9009 | 0.551 |
| EVI | EVI_Florada | L7->L8 | 1314 | 0.0715 | 0.911 | 0.411 |
| EVI | EVI_Florada | L5->L7 | 1604 | 0.0353 | 0.9411 | 0.507 |
