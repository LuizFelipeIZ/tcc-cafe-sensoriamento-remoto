"""
R7: altitude e geada vista pelo satélite (MODIS) na área de café (Earth Engine)
==============================================================================

Por que
-------
Na análise regional (r6), a mínima do ERA5-Land (~9 km) não explicou a quebra
das geadas entre os municípios; em 2021 a relação saiu até invertida. A geada
depende do relevo (baixadas, faces de encosta), que a célula de 9 km suaviza,
e os municípios mais frios são também os mais altos (outro manejo, outras
cultivares). Este script traz as duas informações que faltam:

1. ALTITUDE da área de café de cada município (SRTM, 30 m, só pixels de café
   da pegada de cinco anos-âncora): média, desvio padrão, P10 e P90.
2. GEADA NO MODIS: temperatura da superfície à noite (LST_Night_1km, Terra
   ~22h30 e Aqua ~1h30, coleção 6.1), em pixels de 1 km, no inverno (jun-ago)
   de cada ano desde 2000. Para cada pixel: a menor temperatura noturna do
   inverno e o número de noites abaixo de 0 °C. Para cada município, na área
   de café (ponderado pela fração de café de 1 km do r3):
       LST_Min_Inverno ......... média da mínima noturna do inverno (°C)
       Frac_Cafe_LST_abaixo_0 .. fração da área de café com mínima < 0 °C
       Frac_Cafe_LST_abaixo_m3 . fração da área de café com mínima < -3 °C
       Noites_LST_abaixo_0 ..... noites com superfície < 0 °C (média dos pixels)
       Noites_validas .......... noites sem nuvem (média dos pixels)
   A temperatura da superfície da folha/solo cai abaixo da do ar a 2 m em
   noites claras; é ela que queima a folha. As frações medem QUANTO da lavoura
   de cada município geou, que é o que a média de 9 km não mostra.

Como rodar (Colab, depois do r3 --preparar, que cria a fração de café)
---------------------------------------------------------------------
    %run etapa1_coleta/sul_de_minas/r7_altitude_e_geada_modis_gee.py
Duas tarefas (altitude e LST), para a pasta PASTA_DRIVE do Google Drive.
Depois rode o r5 (copia os dois arquivos para dados/sul_de_minas/) e o r6.

Saídas (no Drive):
    <regiao>_altitude_cafe.csv      codigo, Alt_Media, Alt_DP, Alt_P10, Alt_P90
    <regiao>_lst_inverno.csv        codigo, Ano, LST_Min_Inverno, Frac_Cafe_LST_abaixo_0, ...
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
from regiao import (ANOS_ANCORA_CAFE, CLASSE_CAFE, ESCALA_CLIMA_M, MAPBIOMAS, MEU_PROJETO, NOME_CURTO,  # noqa: E402
                    PASTA_DRIVE, SAFRA_FIM, iniciar_ee, municipios_ee)

ASSET_FRACAO = f"projects/{MEU_PROJETO}/assets/{NOME_CURTO}_cafe_fracao_1km"
ANO_INICIO_MODIS = 2000          # Terra desde fev/2000 (inverno de 2000 completo); Aqua desde jul/2002

ee = iniciar_ee()
municipios = municipios_ee(ee)
regiao = municipios.geometry().bounds()


def pegada_cafe():
    mb = ee.Image(MAPBIOMAS)
    uniao = None
    for ano in ANOS_ANCORA_CAFE:
        m = mb.select(f"classification_{ano}").eq(CLASSE_CAFE)
        uniao = m if uniao is None else uniao.Or(m)
    return uniao


def exportar_altitude():
    alt = ee.Image("USGS/SRTMGL1_003").select("elevation").updateMask(pegada_cafe())
    redutor = (ee.Reducer.mean().combine(ee.Reducer.stdDev(), sharedInputs=True)
               .combine(ee.Reducer.percentile([10, 90]), sharedInputs=True))
    tab = alt.reduceRegions(collection=municipios, reducer=redutor, scale=30, tileScale=16)
    tab = tab.map(lambda f: ee.Feature(None, {
        "codigo": f.get("codigo"), "Alt_Media": f.get("mean"), "Alt_DP": f.get("stdDev"),
        "Alt_P10": f.get("p10"), "Alt_P90": f.get("p90")}))
    nome = f"{NOME_CURTO}_altitude_cafe"
    ee.batch.Export.table.toDrive(collection=tab, description=nome, folder=PASTA_DRIVE, fileNamePrefix=nome,
                                  fileFormat="CSV",
                                  selectors=["codigo", "Alt_Media", "Alt_DP", "Alt_P10", "Alt_P90"]).start()
    print(f"  tarefa {nome} iniciada")


def lst_noturna(nome):
    def prep(img):
        qc = img.select("QC_Night")
        boa = qc.bitwiseAnd(3).lte(1)                       # bits 0-1: 0 = boa, 1 = outra qualidade
        return (img.select("LST_Night_1km").multiply(0.02).subtract(273.15)
                .updateMask(boa).rename("lst").copyProperties(img, ["system:time_start"]))
    return ee.ImageCollection(nome).filterBounds(regiao).map(prep)


def exportar_lst(fracao):
    terra, aqua = lst_noturna("MODIS/061/MOD11A1"), lst_noturna("MODIS/061/MYD11A1")

    def por_ano(ano):
        ano = ee.Number(ano)
        ini, fim = ee.Date.fromYMD(ano, 6, 1), ee.Date.fromYMD(ano, 9, 1)
        noites = terra.filterDate(ini, fim).merge(aqua.filterDate(ini, fim))
        minimo = noites.min().rename("lst_min")
        abaixo0 = noites.map(lambda i: i.lt(0)).sum().rename("noites_abaixo_0")
        validas = noites.count().rename("noites_validas")
        # Cada banda vezes a fração de café: soma(valor x fração) / soma(fração) = média na área de café
        bandas = ee.Image.cat([minimo, minimo.lt(0).rename("abaixo_0"), minimo.lt(-3).rename("abaixo_m3"),
                               abaixo0, validas])
        pond = bandas.multiply(fracao).addBands(fracao.rename("peso")).updateMask(minimo.mask())
        somas = pond.reduceRegions(collection=municipios, reducer=ee.Reducer.sum(),
                                   scale=ESCALA_CLIMA_M, crs="EPSG:4326", tileScale=4)

        def media(f):
            peso = ee.Number(f.get("peso"))
            props = {"codigo": f.get("codigo"), "Ano": ano, "peso_cafe": peso}
            for banda, saida in [("lst_min", "LST_Min_Inverno"), ("abaixo_0", "Frac_Cafe_LST_abaixo_0"),
                                 ("abaixo_m3", "Frac_Cafe_LST_abaixo_m3"),
                                 ("noites_abaixo_0", "Noites_LST_abaixo_0"), ("noites_validas", "Noites_validas")]:
                props[saida] = ee.Algorithms.If(peso.gt(0), ee.Number(f.get(banda)).divide(peso), None)
            return ee.Feature(None, props)

        return somas.map(media)

    tab = ee.FeatureCollection(ee.List.sequence(ANO_INICIO_MODIS, SAFRA_FIM).map(por_ano)).flatten()
    nome = f"{NOME_CURTO}_lst_inverno"
    ee.batch.Export.table.toDrive(
        collection=tab, description=nome, folder=PASTA_DRIVE, fileNamePrefix=nome, fileFormat="CSV",
        selectors=["codigo", "Ano", "LST_Min_Inverno", "Frac_Cafe_LST_abaixo_0", "Frac_Cafe_LST_abaixo_m3",
                   "Noites_LST_abaixo_0", "Noites_validas", "peso_cafe"]).start()
    print(f"  tarefa {nome} iniciada")


if __name__ == "__main__":
    try:
        fracao = ee.Image(ASSET_FRACAO).select("fracao_cafe")
        fracao.bandNames().getInfo()
    except Exception:
        raise SystemExit(f"Falta o asset {ASSET_FRACAO}. Rode antes: "
                         "%run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py --preparar")
    exportar_altitude()
    exportar_lst(fracao)
    print(f"\nAcompanhe em https://code.earthengine.google.com/tasks. Os CSVs vão para a pasta "
          f"'{PASTA_DRIVE}' do Google Drive.")
