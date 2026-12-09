"""
R5: junta as exportações do Earth Engine e monta os arquivos da região
======================================================================

Roda localmente (sem internet), depois que os CSVs do r3 e do r4 estiverem
em dados/sul_de_minas/gee/ (ou numa pasta do Drive montado no Colab).

O que faz
---------
1. Clima diário (r3) -> dados/sul_de_minas/clima_diario.csv.gz
2. Janelas do TCC, com as mesmas definições das etapas 1b e 1b2
   (-> clima_janelas.csv):
     ano civil: Tmin_Abs, Precip_Anual, Dias_Abaixo_3C (jun-ago),
                Precip_ e Tmin_Abs_ Florada (set-nov) e Inverno_Risco_Geada (jun-ago)
     safra t:   Precip_ e Tmin_Abs_ Enchimento_Graos (1º/dez de t-1 a 30/abr de t)
   A etapa 3 do pipeline faz a defasagem (florada e inverno de t-1).
3. Índices de intensidade de evento, novos, para o previsor de intempéries
   (-> clima_eventos.csv; ano civil, como as janelas):
     GD_Geada_Inverno ........ graus-dia abaixo de 3 °C em jun-ago: soma de (3 - tmin) nos dias com tmin < 3
     Dias_Abaixo_1C_Inverno .. dias com tmin < 1 °C em jun-ago
     Dias_Tmax_34_Florada .... dias com tmax >= 34 °C em set-nov (abortamento floral)
     Max_Dias_Secos_Florada .. maior sequência de dias com chuva < 1 mm em set-nov
     Dias_Tmax_34_Enchimento . dias com tmax >= 34 °C de dez de t-1 a abr de t (safra t)
4. Balanço hídrico de Thornthwaite e Mather (CAD 100 mm), com a MESMA função
   da etapa 1d, mas com o clima da área de café e não de um ponto na sede
   (-> balanco_hidrico.csv: DEF_Florada, DEF_Expansao_Graos, Tmax_Expansao_Graos).
5. NDVI e EVI por sensor (r4) no formato das etapas 1c e 1c2
   (-> ndvi_landsat_por_sensor.csv e evi_landsat_por_sensor.csv).
6. Conferência com o TCC: para os 10 municípios do TCC, compara cada variável
   com os arquivos de dados/brutos/ (correlação e diferença média)
   (-> conferencia_com_tcc.csv). Diferenças pequenas são esperadas: limites do
   IBGE x GAUL, média ponderada em 1 km x polígono vetorizado, área x ponto.

    python etapa1_coleta/sul_de_minas/r5_consolidar.py
    python etapa1_coleta/sul_de_minas/r5_consolidar.py --pasta /content/drive/MyDrive/gee_sul_de_minas
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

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
from regiao import ARQ_MUNICIPIOS, ARQ_PRODUCAO, NOME_CURTO, PASTA, PASTA_GEE, RAIZ, SAFRA_FIM, SAFRA_INICIO  # noqa: E402

# Mesma função do balanço hídrico da etapa 1d (o nome do arquivo começa com número)
_spec = importlib.util.spec_from_file_location("bh_1d", RAIZ / "etapa1_coleta" / "1d_balanco_hidrico_openmeteo.py")
_bh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bh)

FLORADA, INVERNO = [9, 10, 11], [6, 7, 8]


def ler(padrao, pasta):
    arquivos = sorted(pasta.glob(padrao))
    if not arquivos:
        return None
    print(f"  {len(arquivos)} arquivos {padrao}")
    return pd.concat([pd.read_csv(a) for a in arquivos], ignore_index=True)


def maior_sequencia(seco):
    """Maior número de dias seguidos com valor verdadeiro."""
    maior = atual = 0
    for s in seco:
        atual = atual + 1 if s else 0
        maior = max(maior, atual)
    return maior


def janelas_e_eventos(d):
    d = d.sort_values(["codigo", "data"])
    jan, ev = [], []
    for (cod, ano), g in d.groupby(["codigo", "Ano"]):
        inv, flo = g[g.Mes.isin(INVERNO)], g[g.Mes.isin(FLORADA)]
        jan.append({"codigo": cod, "Ano": ano, "Tmin_Abs": g.tmin.min(), "Precip_Anual": g.chuva.sum(),
                    "Dias_Abaixo_3C": int((inv.tmin < 3).sum()),
                    "Precip_Florada": flo.chuva.sum(), "Tmin_Abs_Florada": flo.tmin.min(),
                    "Precip_Inverno_Risco_Geada": inv.chuva.sum(), "Tmin_Abs_Inverno_Risco_Geada": inv.tmin.min(),
                    "Dias_civil": len(g)})
        ev.append({"codigo": cod, "Ano": ano,
                   "GD_Geada_Inverno": float((3 - inv.tmin).clip(lower=0).sum()),
                   "Dias_Abaixo_1C_Inverno": int((inv.tmin < 1).sum()),
                   "Dias_Tmax_34_Florada": int((flo.tmax >= 34).sum()),
                   "Max_Dias_Secos_Florada": maior_sequencia((flo.chuva < 1).values)})
    jan, ev = pd.DataFrame(jan), pd.DataFrame(ev)

    # Enchimento da safra t: 1º/dez de t-1 a 30/abr de t (etapa 1b2)
    d = d.assign(Safra=np.where(d.Mes == 12, d.Ano + 1, d.Ano))
    enc = d[d.Mes.isin([12, 1, 2, 3, 4])].groupby(["codigo", "Safra"]).agg(
        Precip_Enchimento_Graos=("chuva", "sum"), Tmin_Abs_Enchimento_Graos=("tmin", "min"),
        Dias_Tmax_34_Enchimento=("tmax", lambda s: int((s >= 34).sum())), Dias_enchimento=("tmin", "size"),
    ).reset_index().rename(columns={"Safra": "Ano"})
    enc_ok = enc[enc.Dias_enchimento >= 150]          # janela completa (150 a 152 dias)
    jan = jan.merge(enc_ok.drop(columns="Dias_Tmax_34_Enchimento"), on=["codigo", "Ano"], how="left")
    ev = ev.merge(enc_ok[["codigo", "Ano", "Dias_Tmax_34_Enchimento"]], on=["codigo", "Ano"], how="left")
    return jan, ev


def balanco(d, nomes):
    mensal = d.groupby(["codigo", "Ano", "Mes"]).agg(Tmax=("tmax", "mean"), Tmean=("tmed", "mean"),
                                                     Precip=("chuva", "sum")).reset_index()
    mensal["Municipio"] = mensal.codigo.map(nomes)
    bh = _bh.balanco_hidrico(mensal)
    linhas = []
    for (cod, mun), g in bh.groupby(["codigo", "Municipio"]):
        for safra in range(SAFRA_INICIO, SAFRA_FIM + 1):
            flo = g[(g.Ano == safra - 1) & g.Mes.isin(FLORADA)]
            exp = g[((g.Ano == safra - 1) & (g.Mes == 12)) | ((g.Ano == safra) & g.Mes.isin([1, 2, 3]))]
            linhas.append({"codigo": cod, "Municipio": mun, "Ano": safra,
                           "DEF_Florada": round(flo.DEF.sum(), 2) if len(flo) == 3 else np.nan,
                           "DEF_Expansao_Graos": round(exp.DEF.sum(), 2) if len(exp) == 4 else np.nan,
                           "Tmax_Expansao_Graos": round(exp.Tmax.mean(), 2) if len(exp) == 4 else np.nan})
    return pd.DataFrame(linhas)


def conferir(nome, regional, arquivo_tcc, chaves=("Municipio", "Ano"), filtro=None):
    caminho = RAIZ / "dados" / "brutos" / arquivo_tcc
    if regional is None or not caminho.exists():
        return []
    tcc = pd.read_csv(caminho)
    if filtro:
        tcc, regional = filtro(tcc), filtro(regional)
    j = tcc.merge(regional, on=list(chaves), suffixes=("_tcc", "_reg"))
    linhas = []
    for c in [c[:-4] for c in j.columns if c.endswith("_tcc")]:
        if c + "_reg" not in j or not pd.api.types.is_numeric_dtype(j[c + "_tcc"]):
            continue
        a, b = j[c + "_tcc"], j[c + "_reg"]
        ok = a.notna() & b.notna()
        if ok.sum() < 3:
            continue
        linhas.append({"arquivo": nome, "variavel": c, "N": int(ok.sum()),
                       "r": round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 3) if a[ok].std() > 0 and b[ok].std() > 0
                       else np.nan,
                       "media_tcc": round(float(a[ok].mean()), 3), "media_regional": round(float(b[ok].mean()), 3),
                       "dif_media": round(float((b[ok] - a[ok]).mean()), 3),
                       "dif_abs_media": round(float((b[ok] - a[ok]).abs().mean()), 3)})
    return linhas


def main():
    pasta = Path(sys.argv[sys.argv.index("--pasta") + 1]) if "--pasta" in sys.argv else PASTA_GEE
    mun = pd.read_csv(ARQ_MUNICIPIOS)
    nomes = dict(zip(mun.codigo, mun.Municipio))
    print(f"Lendo exportações de {pasta}")
    clima = ler(f"{NOME_CURTO}_clima_diario_*.csv", pasta)
    indices = ler(f"{NOME_CURTO}_indices_*.csv", pasta)
    conf = []
    j_tcc = None

    if clima is not None:
        clima["data"] = pd.to_datetime(clima.data)
        clima["Ano"], clima["Mes"] = clima.data.dt.year, clima.data.dt.month
        sem_cafe = clima.groupby("codigo").tmin.apply(lambda s: s.isna().all())
        if sem_cafe.any():
            print(f"  [aviso] {int(sem_cafe.sum())} municípios sem café na pegada (clima vazio): "
                  f"{[nomes.get(c) for c in sem_cafe[sem_cafe].index]}")
        clima = clima.dropna(subset=["tmin"])
        dup = clima.duplicated(["codigo", "data"]).sum()
        if dup:
            print(f"  [aviso] {dup} dias repetidos (exportação duplicada?); mantido o primeiro")
            clima = clima.drop_duplicates(["codigo", "data"])
        clima.drop(columns=["Ano", "Mes"]).assign(data=clima.data.dt.strftime("%Y-%m-%d")).to_csv(
            PASTA / "clima_diario.csv.gz", index=False)
        jan, ev = janelas_e_eventos(clima)
        bh = balanco(clima, nomes)
        for df, arq in [(jan, "clima_janelas.csv"), (ev, "clima_eventos.csv"), (bh, "balanco_hidrico.csv")]:
            if "Municipio" not in df:
                df.insert(1, "Municipio", df.codigo.map(nomes))
            df.to_csv(PASTA / arq, index=False)
            print(f"  Salvo: dados/{NOME_CURTO}/{arq} ({len(df)} linhas)")
        incompletos = jan[jan.Dias_civil < 365]
        if len(incompletos):
            print(f"  [aviso] {len(incompletos)} município-anos com menos de 365 dias "
                  f"(anos: {sorted(incompletos.Ano.unique().tolist())})")
        conf += conferir("clima (janelas do ano civil)", jan.drop(columns=["Precip_Enchimento_Graos",
                                                                            "Tmin_Abs_Enchimento_Graos"]),
                         "clima_era5land_janelas_1988_2023.csv")
        conf += conferir("clima (enchimento dez-abr)", jan[["Municipio", "Ano", "Precip_Enchimento_Graos",
                                                            "Tmin_Abs_Enchimento_Graos"]],
                         "clima_enchimento_dez_abr_1988_2023.csv")
        conf += conferir("balanço hídrico (área x sede)", bh, "balanco_hidrico_openmeteo_1988_2023.csv")

    if indices is not None:
        indices.insert(1, "Municipio", indices.codigo.map(nomes))
        for idx in ["NDVI", "EVI"]:
            cols = [f"{idx}_Vigor_Maximo", f"{idx}_Estresse_Maximo", f"{idx}_Florada"]
            t = indices[["Ano", "codigo", "Municipio", "Sensor"] + cols + ["N_obs_medio_pixel", "N_imagens"]].copy()
            t[f"{idx}_Amplitude"] = t[cols[0]] - t[cols[1]]
            t = t.dropna(subset=cols[:2]).sort_values(["codigo", "Sensor", "Ano"])
            t.to_csv(PASTA / f"{idx.lower()}_landsat_por_sensor.csv", index=False)
            print(f"  Salvo: dados/{NOME_CURTO}/{idx.lower()}_landsat_por_sensor.csv ({len(t)} linhas)")
            arq_tcc = f"{idx.lower()}_landsat_por_sensor_1989_2023.csv"
            conf += conferir(f"{idx} por sensor", t, arq_tcc, chaves=("Municipio", "Ano", "Sensor"))

    # Altitude e geada no MODIS (r7), se já exportadas
    for arq, saida in [(f"{NOME_CURTO}_altitude_cafe.csv", "altitude_cafe.csv"),
                       (f"{NOME_CURTO}_lst_inverno.csv", "lst_inverno.csv")]:
        if (pasta / arq).exists():
            t = pd.read_csv(pasta / arq)
            t.insert(1, "Municipio", t.codigo.map(nomes))
            t.to_csv(PASTA / saida, index=False)
            print(f"  Salvo: dados/{NOME_CURTO}/{saida} ({len(t)} linhas)")

    if ARQ_PRODUCAO.exists():
        conf += conferir("produção (PAM)", pd.read_csv(ARQ_PRODUCAO), "producao_ibge_pam_1988_2023.csv")

    if conf:
        c = pd.DataFrame(conf)
        c.to_csv(PASTA / "conferencia_com_tcc.csv", index=False)
        print("\nConferência com os 10 municípios do TCC (r = correlação; dif = regional - TCC):")
        print(c.to_string(index=False))
    else:
        print("\nNada para conferir com o TCC ainda.")


if __name__ == "__main__":
    main()
