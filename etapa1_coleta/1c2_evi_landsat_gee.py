"""
ETAPA 1c2: EVI das lavouras de café com Landsat 5, 7 e 8 (Google Earth Engine)
==============================================================================

Por que o EVI
-------------
Recomendação da banca: o NDVI satura em dossel denso (lavouras adultas e
adensadas ficam todas perto de 0,8), o que pode esconder a perda de folhas
depois de uma seca ou de uma geada. O EVI (Huete et al., 2002) usa também a
banda do azul para corrigir o efeito da atmosfera e do solo e responde
melhor em biomassa alta:

    EVI = 2,5 * (NIR - RED) / (NIR + 6 * RED - 7,5 * BLUE + 1)

Este script é o 1c com o EVI no lugar do NDVI: mesmos sensores, mesma
máscara de nuvem e de café (MapBiomas, classe 46, do próprio ano), mesmos
municípios e mesmos quatro indicadores do ano agrícola:

  * EVI_Vigor_Maximo ... percentil 90 das imagens de julho de t-1 a junho de t
  * EVI_Estresse_Maximo  percentil 10 do mesmo período
  * EVI_Florada ........ média de setembro a novembro de t-1
  * EVI_Amplitude ...... vigor - estresse

Diferença em relação ao NDVI: o EVI fica fora de [-1, 1] quando o
denominador se aproxima de zero (pixels muito claros ou com resíduo de nuvem
que escapou do QA). Esses pixels são descartados antes dos percentis.

Cada sensor é extraído em todas as safras em que tem imagens, para que a
etapa 2b coloque a série na escala do Landsat 8 pelo RMA, como no NDVI.

Como rodar
----------
No Google Colab (~o mesmo tempo do 1c):
    !pip install earthengine-api pandas
    %run etapa1_coleta/1c2_evi_landsat_gee.py
Depois copie o CSV gerado para dados/brutos/ e rode as etapas 2b e 3 e o
experimento e9:
    python etapa2_preprocessamento/2b_calibracao_ndvi.py
    python experimentos/e9_evi_no_lugar_do_ndvi.py

Saída: evi_landsat_por_sensor_1989_2023.csv

Referência: HUETE, A. et al. Overview of the radiometric and biophysical
performance of the MODIS vegetation indices. Remote Sensing of Environment,
v. 83, p. 195-213, 2002.
"""
import ee
import pandas as pd

MEU_PROJETO = "spatial-garage-267618"
SAIDA = "evi_landsat_por_sensor_1989_2023.csv"

try:
    ee.Initialize(project=MEU_PROJETO)
except Exception:
    ee.Authenticate()
    ee.Initialize(project=MEU_PROJETO)

MUNICIPIOS = ["Arceburgo", "Cabo Verde", "Guaranesia", "Guaxupe", "Itamogi",
              "Jacui", "Juruaia", "Monte Belo", "Muzambinho", "Nova Resende"]
gaul = ee.FeatureCollection("FAO/GAUL/2015/level2").filter(ee.Filter.eq("ADM1_NAME", "Minas Gerais"))
municipios_fc = gaul.filter(ee.Filter.inList("ADM2_NAME", MUNICIPIOS))
print("Municípios encontrados no GAUL:", municipios_fc.aggregate_array("ADM2_NAME").getInfo())

MAPBIOMAS = ee.Image("projects/mapbiomas-public/assets/brazil/lulc/collection9/"
                     "mapbiomas_collection90_integration_v1")

# sensor: (coleção, banda NIR, banda RED, banda BLUE, primeira safra, última safra)
SENSORES = {
    "L5": ("LANDSAT/LT05/C02/T1_L2", "SR_B4", "SR_B3", "SR_B1", 1989, 2012),
    "L7": ("LANDSAT/LE07/C02/T1_L2", "SR_B4", "SR_B3", "SR_B1", 2000, 2022),
    "L8": ("LANDSAT/LC08/C02/T1_L2", "SR_B5", "SR_B4", "SR_B2", 2014, 2023),
}


def evi_mascarado(img, nir, red, blue, mascara_cafe):
    qa = img.select("QA_PIXEL")
    limpo = (qa.bitwiseAnd(1 << 1).eq(0)          # dilated cloud
             .And(qa.bitwiseAnd(1 << 2).eq(0))     # cirro
             .And(qa.bitwiseAnd(1 << 3).eq(0))     # nuvem
             .And(qa.bitwiseAnd(1 << 4).eq(0))     # sombra de nuvem
             .And(img.select("QA_RADSAT").eq(0)))  # sem saturação
    refl = img.select([nir, red, blue]).multiply(0.0000275).add(-0.2)
    evi = refl.expression(
        "2.5 * (N - R) / (N + 6 * R - 7.5 * B + 1)",
        {"N": refl.select(nir), "R": refl.select(red), "B": refl.select(blue)},
    ).rename("EVI")
    valido = evi.gte(-1).And(evi.lte(1))
    return ee.Image(evi.updateMask(limpo).updateMask(valido).updateMask(mascara_cafe)
                    .copyProperties(img, ["system:time_start"]))


linhas = []
for sensor, (colecao, nir, red, blue, s_ini, s_fim) in SENSORES.items():
    for safra in range(s_ini, s_fim + 1):
        masc = MAPBIOMAS.select(f"classification_{min(safra, 2023)}").eq(46).selfMask()
        base = ee.ImageCollection(colecao).filterBounds(municipios_fc)
        ano_agricola = base.filterDate(f"{safra - 1}-07-01", f"{safra}-07-01")
        florada = base.filterDate(f"{safra - 1}-09-01", f"{safra - 1}-12-01")
        n = ano_agricola.size().getInfo()
        if n == 0:
            print(f"{sensor} safra {safra}: sem imagens")
            continue
        col = ano_agricola.map(lambda i: evi_mascarado(i, nir, red, blue, masc))
        flo = florada.map(lambda i: evi_mascarado(i, nir, red, blue, masc))
        bandas = [col.reduce(ee.Reducer.percentile([90])).rename("Vigor"),
                  col.reduce(ee.Reducer.percentile([10])).rename("Estresse"),
                  col.count().rename("N_obs")]
        if florada.size().getInfo() > 0:
            bandas.append(flo.mean().rename("Florada"))
        est = ee.Image.cat(bandas).reduceRegions(collection=municipios_fc, reducer=ee.Reducer.mean(),
                                                 scale=30, tileScale=4).getInfo()
        for f in est["features"]:
            p = f["properties"]
            linhas.append({"Ano": safra, "Municipio": p["ADM2_NAME"], "Sensor": sensor,
                           "EVI_Vigor_Maximo": p.get("Vigor"), "EVI_Estresse_Maximo": p.get("Estresse"),
                           "EVI_Florada": p.get("Florada"), "N_obs_medio_pixel": p.get("N_obs"),
                           "N_imagens": n})
        print(f"{sensor} safra {safra}: {n} imagens")

df = pd.DataFrame(linhas)
df["EVI_Amplitude"] = df["EVI_Vigor_Maximo"] - df["EVI_Estresse_Maximo"]
df.to_csv(SAIDA, index=False)
print(df.groupby("Sensor")[["EVI_Vigor_Maximo", "EVI_Estresse_Maximo"]].describe().T)
print(f"Salvo: {SAIDA}  ->  copie para dados/brutos/")
