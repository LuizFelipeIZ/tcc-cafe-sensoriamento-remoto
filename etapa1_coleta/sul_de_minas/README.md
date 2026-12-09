# Coleta regional: Sul/Sudoeste de Minas

Arcabouço para levar a base do TCC (10 municípios) à mesorregião inteira (146 municípios), com mais safras (até 2025, se a PAM já tiver publicado) e com o dado diário de clima para medir a **intensidade** de cada evento em cada município. É o primeiro passo para o objetivo final: um modelo que preveja a safra quando houver intempéries.

> **Por que mais municípios não dão "mais eventos" sozinhos.** As geadas de 1994, 2000 e 2021 e a seca de 2014 atingiram a região inteira: são os mesmos anos em todos os municípios. O que a expansão acrescenta é **variação de intensidade** dentro de cada evento (a geada de 2021 foi severa em uns municípios e fraca em outros), e é isso que o modelo precisa para aprender a relação entre a intensidade e o dano. Por isso o `r5` calcula índices de intensidade por município (graus-dia de geada, dias de calor na florada, maior veranico).

## Passo a passo

Tudo o que precisa do Earth Engine roda no **Google Colab**; o resto, em qualquer computador com internet. Os parâmetros (região, anos, projeto do Earth Engine, pasta do Drive) ficam em [`regiao.py`](regiao.py).

| Passo | Script | Onde | O que gera | Tempo |
|---|---|---|---|---|
| 1 | `r1_municipios_e_malha.py` | internet | lista dos municípios (código IBGE) e Malha Municipal do IBGE em GeoJSON | 1 min |
| 2 | `r2_producao_pam.py` | internet | produção, área e rendimento (PAM, Tabela 1613) de todos os municípios e um resumo para escolher quem entra no modelo | 5 min |
| 3a | `r3_clima_diario_gee.py --preparar` | Colab + Earth Engine | asset com a fração de café em pixels de 1 km (uma tarefa) | ~30 min |
| 3b | `r3_clima_diario_gee.py` | Colab + Earth Engine | uma tarefa por ano com o clima **diário** na área de café (tmin, tmed, tmax, chuva) → Google Drive | horas (no servidor) |
| 4 | `r4_indices_vegetacao_gee.py` | Colab + Earth Engine | NDVI **e** EVI por sensor e safra (Landsat 5, 7, 8 e 9) → Google Drive | horas (no servidor) |
| 5 | `r5_consolidar.py` | qualquer lugar | junta tudo no formato de `dados/brutos/`, calcula as janelas, o balanço hídrico e os índices de evento, e **confere** os 10 municípios do TCC | 2 min |
| 6 | `r6_analise_regional.py` | qualquer lugar | escolhe os municípios, harmoniza NDVI e EVI entre sensores, monta a base e roda os cenários (C1 a C5, NDVI e EVI) com K-Fold e **safra fora**, Wilcoxon por safra com Holm e a relação **intensidade do evento x quebra** entre municípios → `resultados/sul_de_minas/RELATORIO_REGIONAL.md` | ~1 h |
| 7 | `r7_altitude_e_geada_modis_gee.py` | Colab + Earth Engine | altitude da área de café (SRTM) e geada vista pelo satélite: temperatura da superfície à noite (MODIS, 1 km, desde 2000), mínima do inverno e **fração da lavoura que geou** em cada município → Google Drive; o r5 copia para `dados/sul_de_minas/` | ~30 min (no servidor) |
| 8 | `r8_previsor_intemperies.py` | qualquer lugar | **previsor em datas fixas** (setembro, dezembro, abril): o histórico (C1) prevê a safra e o clima até a data prevê só o desvio; safra inteira fora, erro nas safras de evento, intervalos P10-P90 com cobertura | 20-40 min |

No Colab:

```python
!git clone -b claude/bold-ride-abyfu6 https://github.com/LuizFelipeIZ/tcc-cafe-sensoriamento-remoto.git
%cd tcc-cafe-sensoriamento-remoto
!pip install -q earthengine-api geopandas
!python etapa1_coleta/sul_de_minas/r1_municipios_e_malha.py
!python etapa1_coleta/sul_de_minas/r2_producao_pam.py
# Earth Engine: autentique no notebook e rode com %run (com !python o login do Colab não funciona)
import ee; ee.Authenticate(); ee.Initialize(project="spatial-garage-267618")
%run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py --preparar
# ... espere a tarefa terminar em https://code.earthengine.google.com/tasks ...
%run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py
%run etapa1_coleta/sul_de_minas/r4_indices_vegetacao_gee.py
%run etapa1_coleta/sul_de_minas/r7_altitude_e_geada_modis_gee.py   # altitude e geada no MODIS
# ... quando as tarefas terminarem:
from google.colab import drive; drive.mount("/content/drive")
!python etapa1_coleta/sul_de_minas/r5_consolidar.py --pasta /content/drive/MyDrive/gee_sul_de_minas
!python etapa1_coleta/sul_de_minas/r6_analise_regional.py
!python etapa1_coleta/sul_de_minas/r8_previsor_intemperies.py
# copia os resultados para o Drive (o Claude lê de lá) — a pasta gee/ não vai junto
!mkdir -p /content/drive/MyDrive/gee_sul_de_minas/resultados && cp resultados/sul_de_minas/* dados/sul_de_minas/*.csv /content/drive/MyDrive/gee_sul_de_minas/resultados/
```

Se a sessão do Colab reiniciou, rode de novo o `r1` e o `r2` (são rápidos) antes do `r5`: os arquivos deles ficam só na sessão.

As tarefas do Earth Engine rodam no servidor: dá para fechar o Colab depois de lançá-las e voltar quando estiverem prontas.

## O que muda em relação à coleta do TCC

| | TCC (etapa 1) | Regional |
|---|---|---|
| Municípios | 10, pelo nome no FAO/GAUL 2015 | todos da mesorregião, pelo **código IBGE**, Malha Municipal do IBGE |
| Clima | janelas calculadas a cada pedido (`getInfo`) | **diário** exportado para o Drive; janelas e índices calculados localmente |
| Média do clima | polígono vetorizado da pegada de café | média ponderada pela fração de café em pixels de 1 km (mesma pegada) |
| Balanço hídrico | Open-Meteo, um ponto na sede | mesma função (Thornthwaite e Mather, CAD 100 mm), com o clima da **área de café** |
| Índice de vegetação | NDVI (`1c`) e EVI (`1c2`) separados | NDVI e EVI na mesma passagem; Landsat 9 junto com o 8 desde 2022 |
| Safras | 1988-2023 | 1988 até o último ano da PAM (`SAFRA_FIM` em `regiao.py`) |
| Eventos | janelas do TCC | + graus-dia de geada, dias < 1 °C, dias ≥ 34 °C na florada e no enchimento, maior veranico na florada |

A **conferência** do `r5` (arquivo `dados/sul_de_minas/conferencia_com_tcc.csv`) compara cada variável com os dados do TCC nos 10 municípios em comum. Espera-se correlação alta e diferenças pequenas; uma variável com correlação baixa indica erro na coleta e deve ser investigada antes de modelar.

## Arquivos gerados em `dados/sul_de_minas/`

| Arquivo | Conteúdo |
|---|---|
| `municipios.csv` | código IBGE, nome, microrregião, área e um ponto interno |
| `producao_ibge_pam_<ini>_<fim>.csv` | produção, área e rendimento (mesma regra de produto do TCC) |
| `producao_resumo_municipios.csv` | por município: safras com dado, área média, valores repetidos, % não arábica |
| `clima_diario.csv.gz` | clima diário na área de café |
| `clima_janelas.csv` | janelas do TCC (mesmas colunas de `clima_era5land_janelas` + enchimento dez-abr) |
| `clima_eventos.csv` | índices de intensidade de evento |
| `balanco_hidrico.csv` | DEF_Florada, DEF_Expansao_Graos, Tmax_Expansao_Graos |
| `ndvi_landsat_por_sensor.csv`, `evi_landsat_por_sensor.csv` | índices por sensor, no formato das etapas 1c e 1c2 |
| `conferencia_com_tcc.csv` | regional × TCC nos 10 municípios em comum |

A pasta `gee/` (os CSVs brutos do Drive) fica fora do git.

## Próximos passos (depois da coleta)

1. Escolher os municípios do modelo pelo `producao_resumo_municipios.csv` (série completa, área mínima de café, poucos valores repetidos).
2. Levar as etapas 2 a 5 para a base regional (calibração dos sensores, base de modelagem, cenários), com o relatório de métricas mostrando o que muda em relação aos 10 municípios.
3. Previsor de intempéries: previsão em datas fixas (após o inverno, após a florada, em janeiro), validada com a safra inteira fora, usando os índices de intensidade.
