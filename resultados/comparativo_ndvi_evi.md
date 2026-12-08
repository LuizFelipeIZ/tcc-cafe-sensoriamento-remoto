# Comparativo NDVI × EVI

Gerado por `comparar_indices.py` a partir de `resultados/` (NDVI, o do TCC) e `resultados/evi/` (EVI, recomendação da banca). Mesmos dados, protocolos e sementes; só muda o índice de vegetação (4 indicadores: vigor P90, estresse P10, florada e amplitude). MAE e RMSE em sacas/ha. Diferença = EVI − NDVI (negativa no MAE: o EVI errou menos).

## 1. Cenários 1 a 4 (Tabela 1)

| conjunto | cenário | MAE NDVI | MAE EVI | dif. | R² NDVI | R² EVI | p × C1 [Holm] NDVI | p × C1 [Holm] EVI |
|---|---|---|---|---|---|---|---|---|
| serie_completa | Persistência histórica M(t) | 6.26 | 6.26 | +0.00 | 0.054 | 0.054 |  |  |
| serie_completa | C1 Base | 4.54 | 4.54 | +0.00 | 0.438 | 0.438 |  |  |
| serie_completa | C2 Base + clima | 4.71 | 4.71 | +0.00 | 0.405 | 0.405 | 0.3507 [1.0] | 0.3507 [1.0] |
| serie_completa | C3 Base + índice | 4.76 | 4.72 | -0.04 | 0.415 | 0.400 | 0.3341 [1.0] | 0.2449 [1.0] |
| serie_completa | C4 Completo | 4.69 | 4.65 | -0.04 | 0.415 | 0.414 | 0.2947 [1.0] | 0.6215 [1.0] |
| serie_completa | C4 Completo, safra inteira fora | 6.05 | 6.20 | +0.15 | 0.113 | 0.066 |  |  |
| sem_1991_2002 | Persistência histórica M(t) | 6.20 | 6.20 | +0.00 | 0.104 | 0.104 |  |  |
| sem_1991_2002 | C1 Base | 4.18 | 4.18 | +0.00 | 0.570 | 0.570 |  |  |
| sem_1991_2002 | C2 Base + clima | 4.24 | 4.24 | +0.00 | 0.556 | 0.556 | 0.9168 [1.0] | 0.9168 [1.0] |
| sem_1991_2002 | C3 Base + índice | 4.34 | 4.16 | -0.18 | 0.545 | 0.570 | 0.2467 [1.0] | 0.9168 [1.0] |
| sem_1991_2002 | C4 Completo | 4.19 | 4.10 | -0.09 | 0.569 | 0.583 | 0.709 [1.0] | 0.601 [1.0] |
| sem_1991_2002 | C4 Completo, safra inteira fora | 6.08 | 6.24 | +0.16 | 0.175 | 0.128 |  |  |

p × C1: Wilcoxon por safra contra o Cenário 1 (entre colchetes, após o ajuste de Holm).

## 2. Safra inteira fora do treino (etapa 5i)

A validação em que o modelo não conhece nenhum município da safra estimada: é onde o índice teria chance de fazer diferença.

| conjunto | cenário | MAE NDVI | MAE EVI | dif. | R² NDVI | R² EVI | p × C1 NDVI | p × C1 EVI |
|---|---|---|---|---|---|---|---|---|
| serie_completa | C1 | 6.21 | 6.21 | +0.00 | 0.078 | 0.078 |  |  |
| serie_completa | C2 | 6.08 | 6.08 | +0.00 | 0.075 | 0.075 | 0.3945 | 0.3945 |
| serie_completa | C3 | 5.85 | 6.07 | +0.22 | 0.166 | 0.098 | 0.1954 | 0.7158 |
| serie_completa | C4 | 6.05 | 6.20 | +0.15 | 0.113 | 0.066 | 0.5654 | 0.9163 |
| sem_1991_2002 | C1 | 6.13 | 6.13 | +0.00 | 0.111 | 0.111 |  |  |
| sem_1991_2002 | C2 | 5.93 | 5.93 | +0.00 | 0.195 | 0.195 | 0.2345 | 0.2345 |
| sem_1991_2002 | C3 | 6.33 | 6.36 | +0.03 | 0.059 | 0.058 | 0.5202 | 0.4452 |
| sem_1991_2002 | C4 | 6.08 | 6.24 | +0.16 | 0.175 | 0.128 | 0.7314 | 0.9168 |

## 3. Safras de evento (Tabela 3, média dos municípios, sacas/ha)

| Safra | Evento | Real | Persistência | C1 | C3 NDVI | C3 EVI | C4 NDVI | C4 EVI |
|---|---|---|---|---|---|---|---|---|
| 1995 | Geada 1994, 1ª safra | 13.1 | 20.3 | 16.9 | 15.6 | 18.0 | 17.3 | 18.4 |
| 1996 | Geada 1994, 2ª safra | 19.9 | 18.1 | 18.9 | 19.6 | 20.5 | 20.9 | 20.8 |
| 2014 | Seca 2014, enchimento | 26.9 | 25.6 | 28.4 | 28.9 | 29.7 | 28.3 | 28.7 |
| 2015 | Seca 2014, florada | 26.6 | 27.5 | 28.0 | 28.0 | 27.1 | 28.0 | 27.7 |
| 2022 | Geada 2021, 1ª safra | 20.5 | 27.3 | 21.5 | 21.6 | 21.5 | 21.4 | 20.9 |
| 2023 | Geada 2021, 2ª safra | 24.6 | 24.6 | 23.4 | 24.7 | 24.6 | 25.0 | 25.3 |

## 4. Importância MDI no Cenário 4 (%)

| variável | NDVI | EVI |
|---|---|---|
| Grupo do índice (soma) | 15.5 | 15.3 |
| Vigor Maximo | 3.8 | 2.0 |
| Estresse Maximo | 2.9 | 5.1 |
| Florada | 5.1 | 4.0 |
| Amplitude | 3.7 | 4.2 |

## 5. Calibração entre sensores (etapa 2b)

| indicador / par | R² NDVI | R² EVI | dp preservado NDVI | dp preservado EVI |
|---|---|---|---|---|
| Vigor_Maximo / L7->L8 | 0.534 | 0.791 | 1.066 | 1.003 |
| Vigor_Maximo / L5->L7 | 0.583 | 0.629 | 1.048 | 1.036 |
| Estresse_Maximo / L7->L8 | 0.736 | 0.838 | 1.023 | 1.023 |
| Estresse_Maximo / L5->L7 | 0.718 | 0.705 | 1.004 | 1.035 |
| Florada / L7->L8 | 0.726 | 0.459 | 1.048 | 1.077 |
| Florada / L5->L7 | 0.755 | 0.785 | 1.055 | 1.042 |

R² entre os dois sensores nos anos de sobreposição; dp preservado: razão de desvios padrão na validação deixando uma safra de fora (1 = variabilidade preservada).

## Todas as métricas

[`comparativo_ndvi_evi.csv`](comparativo_ndvi_evi.csv): 2732 métricas, 705 iguais nas duas versões (as que não dependem do índice: cenários 1 e 2, previsores, auditoria) e 2027 diferentes ou presentes em só uma delas.
