"""
R1: municípios da região e Malha Municipal do IBGE
==================================================

O que faz
---------
1. Lista os municípios da mesorregião (API de Localidades do IBGE), com o
   código de 7 dígitos, o nome e a microrregião.
2. Baixa a Malha Municipal do IBGE da mesorregião, dividida por município
   (API de Malhas, versão 3), e grava em GeoJSON com as propriedades
   `codigo` e `nome`, prontas para o Earth Engine (r3 e r4).
3. Confere: o nome da mesorregião, o número de municípios e se cada
   polígono da malha tem o seu município na lista (e vice-versa).

Como rodar (precisa de internet: no seu computador ou no Colab)
---------------------------------------------------------------
    pip install pandas requests geopandas
    python etapa1_coleta/sul_de_minas/r1_municipios_e_malha.py

Saídas:
    dados/sul_de_minas/municipios.csv                codigo, Municipio, nome, microrregiao, area_km2, lon, lat
    dados/limites/sul_de_minas_municipios.geojson    polígonos (codigo, nome)

`Municipio` é o nome sem acento, a grafia usada nas bases do TCC
(Guaxupe, Guaranesia, Jacui), para juntar com os dados antigos.
"""
import json
import sys
import unicodedata
from pathlib import Path

import pandas as pd
import requests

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
from regiao import ARQ_MALHA, ARQ_MUNICIPIOS, MESORREGIAO, NOME_ESPERADO  # noqa: E402

API = "https://servicodados.ibge.gov.br/api"


def sem_acento(texto):
    return unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode("ASCII").strip()


def municipios():
    url = f"{API}/v1/localidades/mesorregioes/{MESORREGIAO}/municipios"
    dados = requests.get(url, timeout=60).json()
    meso = dados[0]["microrregiao"]["mesorregiao"]["nome"]
    if sem_acento(meso).lower() != sem_acento(NOME_ESPERADO).lower():
        raise SystemExit(f"[ERRO] a mesorregião {MESORREGIAO} é '{meso}', não '{NOME_ESPERADO}'. Corrija regiao.py")
    return pd.DataFrame([{
        "codigo": int(m["id"]), "Municipio": sem_acento(m["nome"]), "nome": m["nome"],
        "microrregiao": m["microrregiao"]["nome"], "cod_microrregiao": int(m["microrregiao"]["id"]),
    } for m in dados]).sort_values("codigo").reset_index(drop=True)


def malha():
    url = (f"{API}/v3/malhas/mesorregioes/{MESORREGIAO}"
           "?formato=application/vnd.geo+json&qualidade=intermediaria&intrarregiao=municipio")
    return requests.get(url, timeout=120).json()


def main():
    mun = municipios()
    print(f"{len(mun)} municípios em {NOME_ESPERADO}, {mun.microrregiao.nunique()} microrregiões")

    gj = malha()
    nomes = dict(zip(mun.codigo, mun.nome))
    feicoes = []
    for f in gj["features"]:
        cod = int(f["properties"]["codarea"])
        f["properties"] = {"codigo": cod, "nome": nomes.get(cod, "")}
        feicoes.append(f)
    gj["features"] = feicoes
    na_malha = {f["properties"]["codigo"] for f in feicoes}
    faltam = set(mun.codigo) - na_malha
    sobram = na_malha - set(mun.codigo)
    if faltam or sobram:
        raise SystemExit(f"[ERRO] malha x lista: faltam {sorted(faltam)}, sobram {sorted(sobram)}")

    # Área e um ponto interno de cada município (para mapas e conferências)
    try:
        import geopandas as gpd
        g = gpd.GeoDataFrame.from_features(feicoes, crs="EPSG:4674")
        area = g.to_crs("EPSG:5880").area / 1e6          # Policônica do Brasil, km²
        ponto = g.representative_point()
        extra = pd.DataFrame({"codigo": g.codigo.astype(int), "area_km2": area.round(1).values,
                              "lon": ponto.x.round(4).values, "lat": ponto.y.round(4).values})
        mun = mun.merge(extra, on="codigo", how="left")
    except ImportError:
        print("[aviso] geopandas não instalado: municipios.csv sai sem área e ponto interno")

    ARQ_MALHA.write_text(json.dumps(gj, ensure_ascii=False), encoding="utf-8")
    mun.to_csv(ARQ_MUNICIPIOS, index=False)
    tamanho = ARQ_MALHA.stat().st_size / 1e6
    print(f"Salvo: {ARQ_MUNICIPIOS}\nSalvo: {ARQ_MALHA} ({tamanho:.1f} MB)")
    if tamanho > 8:
        print("[aviso] malha grande para enviar junto com as tarefas do Earth Engine: "
              "suba como asset e preencha ASSET_MUNICIPIOS em regiao.py")


if __name__ == "__main__":
    main()
