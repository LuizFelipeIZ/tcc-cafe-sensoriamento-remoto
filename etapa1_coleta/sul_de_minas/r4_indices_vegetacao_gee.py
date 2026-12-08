"""
R4: NDVI e EVI das lavouras de café de cada município (Landsat 5, 7, 8 e 9)
==========================================================================

O mesmo processamento das etapas 1c (NDVI) e 1c2 (EVI) do TCC, os dois
índices na mesma passagem, para todos os municípios da região:
  * reflectância de superfície, Coleção 2, nível 2; sem nuvem, sombra, cirro
    e saturação (QA_PIXEL, QA_RADSAT); EVI fora de [-1, 1] descartado;
  * só os pixels de café do MapBiomas (classe 46) do PRÓPRIO ano da safra;
  * por safra t (ano agrícola de julho de t-1 a junho de t), para cada índice:
      Vigor_Maximo (P90), Estresse_Maximo (P10), Florada (média set-nov t-1)
    e, calculada no r5, a Amplitude (vigor - estresse);
  * cada sensor extraído em todas as safras em que tem imagens, para a
    calibração entre sensores pelo RMA (etapa 2b).
O Landsat 9 (desde 2022, mesmo sensor OLI do Landsat 8) entra junto com o
Landsat 8, com o código "L8".

Como rodar (Colab, com o Earth Engine)
--------------------------------------
    python etapa1_coleta/sul_de_minas/r4_indices_vegetacao_gee.py              # todas as safras
    python etapa1_coleta/sul_de_minas/r4_indices_vegetacao_gee.py 2021 2025    # só algumas
Uma tarefa por sensor e safra (~60), exportadas para a pasta PASTA_DRIVE do
Google Drive. Baixe os CSVs para dados/sul_de_minas/gee/ e rode o r5.

Saída (no Drive): <regiao>_indices_<sensor>_<safra>.csv
    codigo, Ano, Sensor, NDVI_Vigor_Maximo, NDVI_Estresse_Maximo, NDVI_Florada,
    EVI_Vigor_Maximo, EVI_Estresse_Maximo, EVI_Florada, N_obs_medio_pixel, N_imagens
"""
import sys
from pathlib import Path

try:
    _AQUI = Path(__file__).resolve().parent
except NameError:   # código colado numa célula do Colab/Jupyter: procura a pasta do repositório
    _AQUI = next((p for p in [Path.cwd() / "etapa1_coleta" / "sul_de_minas", Path.cwd(),
                              Path("/content/tcc-cafe-sensoriamento-remoto/etapa1_coleta/sul_de_minas")]
                  if (p / "regiao.py").exists()), None)
    if _AQUI is None:
        raise SystemExit("Não achei etapa1_coleta/sul_de_minas/regiao.py. Clone o repositório e rode "
                         "%cd tcc-cafe-sensoriamento-remoto antes, ou use: !python etapa1_coleta/sul_de_minas/<script>.py")
sys.path.insert(0, str(_AQUI))
from regiao import (CLASSE_CAFE, MAPBIOMAS, MAPBIOMAS_ULTIMO_ANO, NOME_CURTO, PASTA_DRIVE,  # noqa: E402
                    SAFRA_FIM, SAFRA_INICIO, iniciar_ee, municipios_ee)

# sensor: lista de (coleção, NIR, RED, BLUE), primeira e última safra
SENSORES = {
    "L5": ([("LANDSAT/LT05/C02/T1_L2", "SR_B4", "SR_B3", "SR_B1")], 1989, 2012),
    "L7": ([("LANDSAT/LE07/C02/T1_L2", "SR_B4", "SR_B3", "SR_B1")], 2000, 2022),
    "L8": ([("LANDSAT/LC08/C02/T1_L2", "SR_B5", "SR_B4", "SR_B2"),
            ("LANDSAT/LC09/C02/T1_L2", "SR_B5", "SR_B4", "SR_B2")], 2014, 2100),
}
BANDAS = ["NDVI", "EVI"]

ee = iniciar_ee()
municipios = municipios_ee(ee)
regiao = municipios.geometry().bounds()


def indices(img, nir, red, blue, mascara):
    qa = img.select("QA_PIXEL")
    limpo = (qa.bitwiseAnd(1 << 1).eq(0).And(qa.bitwiseAnd(1 << 2).eq(0))
             .And(qa.bitwiseAnd(1 << 3).eq(0)).And(qa.bitwiseAnd(1 << 4).eq(0))
             .And(img.select("QA_RADSAT").eq(0)))
    refl = img.select([nir, red, blue], ["N", "R", "B"]).multiply(0.0000275).add(-0.2)
    ndvi = refl.normalizedDifference(["N", "R"]).rename("NDVI")
    evi = refl.expression("2.5 * (N - R) / (N + 6 * R - 7.5 * B + 1)",
                          {"N": refl.select("N"), "R": refl.select("R"), "B": refl.select("B")}).rename("EVI")
    evi = evi.updateMask(evi.gte(-1).And(evi.lte(1)))
    return (ndvi.addBands(evi).updateMask(limpo).updateMask(mascara)
            .copyProperties(img, ["system:time_start"]))


def colecao(fontes, inicio, fim, mascara):
    partes = None
    for nome, nir, red, blue in fontes:
        c = (ee.ImageCollection(nome).filterBounds(regiao).filterDate(inicio, fim)
             .map(lambda i, nir=nir, red=red, blue=blue: ee.Image(indices(i, nir, red, blue, mascara))))
        partes = c if partes is None else partes.merge(c)
    return partes


def exportar(sensor, safra):
    fontes = SENSORES[sensor][0]
    mascara = ee.Image(MAPBIOMAS).select(f"classification_{min(safra, MAPBIOMAS_ULTIMO_ANO)}").eq(CLASSE_CAFE)
    ano = colecao(fontes, f"{safra - 1}-07-01", f"{safra}-07-01", mascara)
    flo = colecao(fontes, f"{safra - 1}-09-01", f"{safra - 1}-12-01", mascara)
    vazio = ee.Image.constant([0, 0]).rename(["NDVI_Florada", "EVI_Florada"]).updateMask(0)
    florada = ee.Image(ee.Algorithms.If(flo.size().gt(0),
                                        flo.mean().rename(["NDVI_Florada", "EVI_Florada"]), vazio))
    p90 = ano.reduce(ee.Reducer.percentile([90])).rename(["NDVI_Vigor_Maximo", "EVI_Vigor_Maximo"])
    p10 = ano.reduce(ee.Reducer.percentile([10])).rename(["NDVI_Estresse_Maximo", "EVI_Estresse_Maximo"])
    n_obs = ano.select("NDVI").count().rename("N_obs_medio_pixel")
    imagem = ee.Image.cat([p90, p10, florada, n_obs])
    n_imagens = ano.size()
    tabela = imagem.reduceRegions(collection=municipios, reducer=ee.Reducer.mean(), scale=30, tileScale=8)
    tabela = tabela.map(lambda f: f.set({"Ano": safra, "Sensor": sensor, "N_imagens": n_imagens}))
    nome = f"{NOME_CURTO}_indices_{sensor}_{safra}"
    ee.batch.Export.table.toDrive(
        collection=tabela, description=nome, folder=PASTA_DRIVE, fileNamePrefix=nome, fileFormat="CSV",
        selectors=["codigo", "Ano", "Sensor", "NDVI_Vigor_Maximo", "NDVI_Estresse_Maximo", "NDVI_Florada",
                   "EVI_Vigor_Maximo", "EVI_Estresse_Maximo", "EVI_Florada", "N_obs_medio_pixel", "N_imagens"],
    ).start()
    print(f"  {sensor} safra {safra}: tarefa {nome} iniciada")


if __name__ == "__main__":
    anos_arg = [int(a) for a in sys.argv[1:] if a.isdigit()]
    s_ini, s_fim = (anos_arg[0], anos_arg[-1]) if anos_arg else (SAFRA_INICIO + 1, SAFRA_FIM)
    for sensor, (_, primeira, ultima) in SENSORES.items():
        for safra in range(max(s_ini, primeira), min(s_fim, ultima) + 1):
            exportar(sensor, safra)
    print(f"\nAcompanhe em https://code.earthengine.google.com/tasks. Os CSVs vão para a pasta "
          f"'{PASTA_DRIVE}' do Google Drive.")
