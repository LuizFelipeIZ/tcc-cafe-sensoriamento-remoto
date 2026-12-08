"""
R3: clima DIÁRIO do ERA5-Land na área de café de cada município (Earth Engine)
=============================================================================

O que faz
---------
Para cada dia e cada município da região, a média do ERA5-Land
(ECMWF/ERA5_LAND/DAILY_AGGR) ponderada pela área de café:
    tmin, tmed, tmax (°C) e chuva (mm)
A ponderação usa a FRAÇÃO de café de cada pixel de 1 km (pegada do TCC: a
união da classe 46 do MapBiomas em 2000, 2010, 2015, 2020 e 2023). É o mesmo
princípio do TCC (média sobre a área de café), sem vetorizar a máscara.

Por que diário
--------------
Com o dado diário, as janelas do TCC (florada, inverno, enchimento), o
balanço hídrico e qualquer índice de intensidade de evento (graus-dia abaixo
de 3 °C, dias acima de 34 °C na florada, maior sequência sem chuva...) são
calculados localmente (r5), sem voltar ao Earth Engine.

Dois passos
-----------
1. Uma vez só: grava a fração de café em 1 km como asset do Earth Engine
       %run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py --preparar
   (uma tarefa; espere ela terminar na aba Tasks do Code Editor ou em
   https://code.earthengine.google.com/tasks).
2. Uma tarefa de exportação por ano, para o Google Drive (pasta PASTA_DRIVE):
       %run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py              # todos os anos
       %run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py 2021 2023    # só alguns anos
   Cada ano tem ~146 municípios x 365 dias = 53 mil linhas.

Depois, baixe os CSVs da pasta do Drive para dados/sul_de_minas/gee/ e rode
o r5. No Colab, o próprio r5 pode ler direto do Drive montado.

Saída (no Drive): <regiao>_clima_diario_<ano>.csv
    codigo, data, tmin, tmed, tmax, chuva, cafe_km2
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
from regiao import (ANOS_ANCORA_CAFE, CLASSE_CAFE, CLIMA_FIM, CLIMA_INICIO, ESCALA_CLIMA_M, MAPBIOMAS,  # noqa: E402
                    MEU_PROJETO, NOME_CURTO, PASTA_DRIVE, iniciar_ee, municipios_ee)

ASSET_FRACAO = f"projects/{MEU_PROJETO}/assets/{NOME_CURTO}_cafe_fracao_1km"

ee = iniciar_ee()
municipios = municipios_ee(ee)
regiao = municipios.geometry().bounds()


def preparar_fracao():
    """Fração de café (0 a 1) em pixels de ~1 km, da pegada de cinco anos-âncora."""
    mb = ee.Image(MAPBIOMAS)
    uniao = None
    for ano in ANOS_ANCORA_CAFE:
        m = mb.select(f"classification_{ano}").eq(CLASSE_CAFE)
        uniao = m if uniao is None else uniao.Or(m)
    proj_1km = ee.Projection("EPSG:4326").atScale(ESCALA_CLIMA_M)
    fracao = (uniao.unmask(0).rename("fracao_cafe")
              .reduceResolution(reducer=ee.Reducer.mean(), maxPixels=2048)
              .reproject(proj_1km).toFloat())
    tarefa = ee.batch.Export.image.toAsset(
        image=fracao, description=f"{NOME_CURTO}_cafe_fracao_1km", assetId=ASSET_FRACAO,
        region=regiao, crs="EPSG:4326", scale=ESCALA_CLIMA_M, maxPixels=1e10)
    tarefa.start()
    print(f"Tarefa iniciada: {ASSET_FRACAO}. Espere terminar antes de rodar sem --preparar.")


def exportar_ano(ano, fracao):
    inicio = max(f"{ano}-01-01", CLIMA_INICIO)
    fim = min(f"{ano + 1}-01-01", CLIMA_FIM)
    dias = (ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR").filterDate(inicio, fim)
            .select(["temperature_2m_min", "temperature_2m", "temperature_2m_max", "total_precipitation_sum"],
                    ["tmin", "tmed", "tmax", "chuva"]))

    def por_dia(img):
        valores = img.select(["tmin", "tmed", "tmax"]).subtract(273.15).addBands(
            img.select("chuva").multiply(1000))                     # K -> °C, m -> mm
        ponderado = valores.multiply(fracao).addBands(fracao)      # soma(valor x fração) e soma(fração)
        somas = ponderado.reduceRegions(collection=municipios, reducer=ee.Reducer.sum(),
                                        scale=ESCALA_CLIMA_M, crs="EPSG:4326", tileScale=4)
        data = img.date().format("YYYY-MM-dd")

        def media(f):
            peso = ee.Number(f.get("fracao_cafe"))
            props = {"codigo": f.get("codigo"), "data": data, "cafe_km2": peso}
            for b in ["tmin", "tmed", "tmax", "chuva"]:
                props[b] = ee.Algorithms.If(peso.gt(0), ee.Number(f.get(b)).divide(peso), None)
            return ee.Feature(None, props)

        return somas.map(media)

    tabela = dias.map(por_dia).flatten()
    nome = f"{NOME_CURTO}_clima_diario_{ano}"
    tarefa = ee.batch.Export.table.toDrive(
        collection=tabela, description=nome, folder=PASTA_DRIVE, fileNamePrefix=nome, fileFormat="CSV",
        selectors=["codigo", "data", "tmin", "tmed", "tmax", "chuva", "cafe_km2"])
    tarefa.start()
    print(f"  {ano}: tarefa {nome} iniciada")


if __name__ == "__main__":
    if "--preparar" in sys.argv:
        preparar_fracao()
    else:
        try:
            fracao = ee.Image(ASSET_FRACAO).select("fracao_cafe")
            fracao.bandNames().getInfo()
        except Exception:
            raise SystemExit(f"Falta o asset {ASSET_FRACAO} (ou a tarefa --preparar ainda não terminou). "
                             "Rode antes: %run etapa1_coleta/sul_de_minas/r3_clima_diario_gee.py --preparar")
        anos_arg = [int(a) for a in sys.argv[1:] if a.isdigit()]
        ano_ini, ano_fim = int(CLIMA_INICIO[:4]), int(CLIMA_FIM[:4])
        anos = range(anos_arg[0], anos_arg[-1] + 1) if anos_arg else range(ano_ini, ano_fim + 1)
        for ano in anos:
            exportar_ano(ano, fracao)
        print(f"\nAcompanhe em https://code.earthengine.google.com/tasks. Os CSVs vão para a pasta "
              f"'{PASTA_DRIVE}' do Google Drive.")
