"""
R6: análises do TCC na base regional (Sul/Sudoeste de Minas)
===========================================================

Roda depois do r5, sem internet. Repete, na região inteira, o que as etapas
2 a 5 fazem com os 10 municípios do TCC, e acrescenta a pergunta que leva ao
previsor de intempéries: a INTENSIDADE do evento em cada município explica o
tamanho da quebra?

1. Escolha dos municípios: série da PAM com pelo menos MIN_SAFRAS safras e
   área colhida média de pelo menos AREA_MIN ha (opções --min-safras, --area-min).
2. NDVI e EVI na escala do Landsat 8, pela mesma regressão RMA da etapa 2b
   (L5->L7 em 2000-2011 sem 2003; L7->L8 em 2014-2022), ajustada com todos os
   municípios juntos.
3. Base município-safra com as mesmas variáveis da etapa 3 (controles, clima
   com florada e inverno defasados, índice de vegetação) e, além delas, os
   índices de intensidade de evento do r5 e o déficit hídrico na área de café.
4. Cenários, todos com Random Forest e busca em grade aninhada:
     C1  controles (anomalia bienal e tendência)
     C2  C1 + clima (as 6 janelas do TCC)
     C2E C2 + intensidade de evento e déficit hídrico
     C3  C1 + índice de vegetação          (NDVI e EVI)
     C4  C2 + índice de vegetação          (NDVI e EVI)
     C5  C4 + intensidade de evento e déficit hídrico (NDVI e EVI)
   Duas validações: K-Fold (5 partes, como no TCC) e SAFRA FORA (GroupKFold
   por safra, 7 grupos: todos os municípios de uma safra saem juntos).
   Comparação com o C1 pelo Wilcoxon por safra, com ajuste de Holm, e MAE
   também só nas safras de evento.
5. Intensidade x dano: em cada safra de evento, correlação de Spearman entre
   o índice de intensidade e a quebra relativa Y(t)/M(t) - 1 entre os
   municípios. É o que a expansão regional acrescenta (com 10 municípios a
   correlação tem pouco poder).

Como rodar
----------
    python etapa1_coleta/sul_de_minas/r6_analise_regional.py
    python etapa1_coleta/sul_de_minas/r6_analise_regional.py --area-min 1000 --min-safras 33
    python etapa1_coleta/sul_de_minas/r6_analise_regional.py --rapido     # grade menor, para testar
    python etapa1_coleta/sul_de_minas/r6_analise_regional.py --so-intensidade   # refaz só o item 5

Saídas em resultados/sul_de_minas/:
    r6_resumo.json, r6_metricas.csv, r6_wilcoxon.csv, r6_intensidade_dano.csv,
    r6_calibracao_sensores.csv, RELATORIO_REGIONAL.md
e a base em dados/sul_de_minas/base_modelagem_regional.csv.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GridSearchCV, GroupKFold, KFold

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
from regiao import ARQ_PRODUCAO, NOME_CURTO, PASTA, RAIZ  # noqa: E402

sys.path.insert(0, str(RAIZ))
from config import GRADE, KG_POR_SACA, SEMENTE, holm, metricas, wilcoxon_obs_e_safra  # noqa: E402

SAIDA = RAIZ / "resultados" / NOME_CURTO

CONTROLES = ["anomalia_bienal_t_1", "tendencia_temporal"]
CLIMA = ["Precip_Florada_t1", "Tmin_Abs_Florada_t1", "Precip_Enchimento_Graos", "Tmin_Abs_Enchimento_Graos",
         "Precip_Inverno_Risco_Geada_t1", "Tmin_Abs_Inverno_Risco_Geada_t1"]
EVENTOS = ["GD_Geada_Inverno_t1", "Dias_Abaixo_1C_Inverno_t1", "Dias_Tmax_34_Florada_t1",
           "Max_Dias_Secos_Florada_t1", "Dias_Tmax_34_Enchimento", "DEF_Florada", "DEF_Expansao_Graos"]


def indice(prefixo):
    return [f"{prefixo}_Vigor_Maximo", f"{prefixo}_Estresse_Maximo", f"{prefixo}_Florada", f"{prefixo}_Amplitude"]


# Safras de colheita afetadas por cada evento (as mesmas do TCC) e o índice de
# intensidade que deveria explicar a quebra entre os municípios
SAFRAS_EVENTO = {"geada 1994": [1995], "geada 2000": [2001], "seca 2014": [2014, 2015], "geada 2021": [2022]}
GEADA_MODIS = ["LST_Min_Inverno_t1", "Frac_Cafe_LST_abaixo_0_t1", "Frac_Cafe_LST_abaixo_m3_t1",
               "Noites_LST_abaixo_0_t1"]          # r7; só a partir do inverno de 2000
INTENSIDADE = {
    "geada 1994": ["GD_Geada_Inverno_t1", "Dias_Abaixo_1C_Inverno_t1", "Tmin_Abs_Inverno_Risco_Geada_t1"],
    "geada 2000": ["GD_Geada_Inverno_t1", "Dias_Abaixo_1C_Inverno_t1", "Tmin_Abs_Inverno_Risco_Geada_t1"]
    + GEADA_MODIS,
    "seca 2014": ["DEF_Expansao_Graos", "DEF_Florada", "Max_Dias_Secos_Florada_t1", "Dias_Tmax_34_Enchimento"],
    "geada 2021": ["GD_Geada_Inverno_t1", "Dias_Abaixo_1C_Inverno_t1", "Tmin_Abs_Inverno_Risco_Geada_t1"]
    + GEADA_MODIS,
}
ALTITUDE = ["Alt_Media", "Alt_DP"]                 # r7
PARES_SENSORES = {"L7->L8": ("L7", "L8", list(range(2014, 2023))),
                  "L5->L7": ("L5", "L7", [a for a in range(2000, 2012) if a != 2003])}


def opcao(nome, padrao, tipo=float):
    return tipo(sys.argv[sys.argv.index(nome) + 1]) if nome in sys.argv else padrao


# ---------------------------------------------------------------------------
# 1 e 2: municípios e índices harmonizados
# ---------------------------------------------------------------------------
def escolher_municipios(prod, min_safras, area_min):
    g = prod.dropna(subset=["Rendimento_kg_ha"]).groupby("codigo")
    resumo = pd.DataFrame({"safras": g.size(), "area_media_ha": g.Area_Colhida_ha.mean()})
    resumo["entra"] = (resumo.safras >= min_safras) & (resumo.area_media_ha >= area_min)
    return resumo


def rma(x, y):
    r = np.corrcoef(x, y)[0, 1]
    b = np.sign(r) * y.std(ddof=1) / x.std(ddof=1)
    return y.mean() - b * x.mean(), b, r ** 2


def harmonizar(d, prefixo):
    """Série do índice na escala do Landsat 8 (L5 até 1999, L7 até 2013, L8 depois), como na etapa 2b."""
    cols = indice(prefixo)[:3]
    d = d.copy()
    d[cols[2]] = d.groupby(["Sensor", "Ano"])[cols[2]].transform(lambda s: s.fillna(s.mean()))
    largo = d.pivot_table(index=["Ano", "codigo"], columns="Sensor", values=cols)
    coef, calib = {}, []
    for c in cols:
        for par, (origem, destino, anos) in PARES_SENSORES.items():
            if (c, origem) not in largo or (c, destino) not in largo:
                raise SystemExit(f"[ERRO] faltam dados do {origem} ou do {destino} para calibrar {c}")
            sub = largo.loc[largo.index.get_level_values(0).isin(anos), [(c, origem), (c, destino)]].dropna()
            a, b, r2 = rma(sub.iloc[:, 0], sub.iloc[:, 1])
            coef[(c, par)] = (a, b)
            calib.append({"indice": prefixo, "variavel": c, "par": par, "N": len(sub), "a": round(a, 4),
                          "b": round(b, 4), "R2": round(r2, 3)})
    linhas = []
    for (ano, cod), r in largo.iterrows():
        sensor = "L8" if ano >= 2014 else ("L7" if ano >= 2000 else "L5")
        linha = {"Ano": ano, "codigo": cod}
        for c in cols:
            v = r.get((c, sensor), np.nan)
            if sensor == "L5":
                a, b = coef[(c, "L5->L7")]
                v = a + b * v
            if sensor in ("L5", "L7"):
                a, b = coef[(c, "L7->L8")]
                v = a + b * v
            linha[c] = v
        linhas.append(linha)
    serie = pd.DataFrame(linhas)
    serie[f"{prefixo}_Amplitude"] = serie[cols[0]] - serie[cols[1]]
    return serie, calib


# ---------------------------------------------------------------------------
# 3: base de modelagem
# ---------------------------------------------------------------------------
def montar_base(pasta, min_safras, area_min):
    arq_prod = pasta / ARQ_PRODUCAO.name if (pasta / ARQ_PRODUCAO.name).exists() else \
        next(iter(sorted(pasta.glob("producao_ibge_pam_[0-9]*_[0-9]*.csv"))), None)
    faltam = [a for a in ["clima_janelas.csv", "clima_eventos.csv", "balanco_hidrico.csv",
                          "ndvi_landsat_por_sensor.csv", "evi_landsat_por_sensor.csv"] if not (pasta / a).exists()]
    if arq_prod is None or faltam:
        raise SystemExit(f"[ERRO] faltam arquivos em {pasta}: {faltam or ['producao_ibge_pam_*.csv']}. "
                         "Rode antes o r2 e o r5.")
    prod = pd.read_csv(arq_prod)
    sel = escolher_municipios(prod, min_safras, area_min)
    cods = sel.index[sel.entra]
    print(f"Municípios: {len(cods)} de {len(sel)} (>= {min_safras} safras e >= {area_min:.0f} ha de café)")

    df = prod[prod.codigo.isin(cods)][["codigo", "Municipio", "Ano", "Area_Colhida_ha", "Rendimento_kg_ha"]]
    df = df.sort_values(["codigo", "Ano"]).reset_index(drop=True)
    g = df.groupby("codigo").Rendimento_kg_ha
    df["produtividade_t_1"] = g.shift(1)
    df["media_movel_3anos"] = g.transform(lambda x: x.shift(1).rolling(3, min_periods=1).mean())
    df["anomalia_bienal_t_1"] = df.produtividade_t_1 - df.media_movel_3anos
    df["tendencia_temporal"] = df.Ano - 1988
    df["quebra_relativa"] = df.Rendimento_kg_ha / df.media_movel_3anos - 1

    jan = pd.read_csv(pasta / "clima_janelas.csv")
    ev = pd.read_csv(pasta / "clima_eventos.csv")
    bh = pd.read_csv(pasta / "balanco_hidrico.csv")
    civil = jan.drop(columns=["Municipio"], errors="ignore").merge(
        ev.drop(columns=["Municipio", "Dias_Tmax_34_Enchimento"], errors="ignore"), on=["codigo", "Ano"], how="left")
    defasar = ["Precip_Florada", "Tmin_Abs_Florada", "Precip_Inverno_Risco_Geada", "Tmin_Abs_Inverno_Risco_Geada",
               "GD_Geada_Inverno", "Dias_Abaixo_1C_Inverno", "Dias_Tmax_34_Florada", "Max_Dias_Secos_Florada"]
    t1 = civil[["codigo", "Ano"] + defasar].assign(Ano=civil.Ano + 1).rename(columns={c: c + "_t1" for c in defasar})
    df = df.merge(civil[["codigo", "Ano", "Precip_Enchimento_Graos", "Tmin_Abs_Enchimento_Graos"]],
                  on=["codigo", "Ano"], how="left")
    df = df.merge(t1, on=["codigo", "Ano"], how="left")
    df = df.merge(ev[["codigo", "Ano", "Dias_Tmax_34_Enchimento"]], on=["codigo", "Ano"], how="left")
    df = df.merge(bh[["codigo", "Ano", "DEF_Florada", "DEF_Expansao_Graos"]], on=["codigo", "Ano"], how="left")

    calib = []
    for p in ["NDVI", "EVI"]:
        serie, c = harmonizar(pd.read_csv(pasta / f"{p.lower()}_landsat_por_sensor.csv"), p)
        calib += c
        df = df.merge(serie, on=["Ano", "codigo"], how="left")

    if (pasta / "altitude_cafe.csv").exists():
        df = df.merge(pd.read_csv(pasta / "altitude_cafe.csv")[["codigo"] + ALTITUDE], on="codigo", how="left")
        print("  com altitude da área de café (r7)")
    if (pasta / "lst_inverno.csv").exists():
        lst = pd.read_csv(pasta / "lst_inverno.csv")
        cols = [c[:-3] for c in GEADA_MODIS]
        lst = lst[["codigo", "Ano"] + cols].assign(Ano=lst.Ano + 1).rename(columns={c: c + "_t1" for c in cols})
        df = df.merge(lst, on=["codigo", "Ano"], how="left")
        print("  com geada no MODIS (r7), safras", int(lst.Ano.min()), "em diante")
    if (pasta / "municipios.csv").exists():
        df = df.merge(pd.read_csv(pasta / "municipios.csv")[["codigo", "microrregiao"]], on="codigo", how="left")

    completas = CONTROLES + CLIMA + EVENTOS + indice("NDVI") + indice("EVI") + ["Rendimento_kg_ha"]
    if "Alt_Media" in df:
        completas += ALTITUDE
    base = df.dropna(subset=completas).reset_index(drop=True)
    perdidas = df[df.Ano >= 1989].dropna(subset=["Rendimento_kg_ha"])
    print(f"Base: {len(base)} linhas ({base.codigo.nunique()} municípios, safras {base.Ano.min()}-{base.Ano.max()}); "
          f"{len(perdidas) - len(base)} município-safras ficaram de fora por falta de alguma variável")
    return base, sel, pd.DataFrame(calib)


# ---------------------------------------------------------------------------
# 4: cenários
# ---------------------------------------------------------------------------
def prever(base, variaveis, divisor, grupos, grade):
    X, y = base[variaveis], base.Rendimento_kg_ha
    pred = np.zeros(len(y))
    for treino, teste in divisor.split(X, y, grupos):
        busca = GridSearchCV(RandomForestRegressor(random_state=SEMENTE), grade, cv=3,
                             scoring="neg_mean_absolute_error", n_jobs=-1)
        busca.fit(X.iloc[treino], y.iloc[treino])
        pred[teste] = busca.predict(X.iloc[teste])
    return pred


def cenarios(base):
    c = {"C1": CONTROLES, "C2": CONTROLES + CLIMA, "C2E": CONTROLES + CLIMA + EVENTOS}
    if "Alt_Media" in base:
        c["C1A"] = CONTROLES + ALTITUDE
        c["C2A"] = CONTROLES + CLIMA + ALTITUDE
    for p in ["NDVI", "EVI"]:
        c[f"C3_{p}"] = CONTROLES + indice(p)
        c[f"C4_{p}"] = CONTROLES + CLIMA + indice(p)
        c[f"C5_{p}"] = CONTROLES + CLIMA + EVENTOS + indice(p)
    return c


def avaliar(base, grade):
    anos_evento = sorted({a for v in SAFRAS_EVENTO.values() for a in v})
    no_evento = base.Ano.isin(anos_evento).values
    y = base.Rendimento_kg_ha.values
    validacoes = {"kfold": (KFold(n_splits=5, shuffle=True, random_state=SEMENTE), None),
                  "safra_fora": (GroupKFold(n_splits=min(7, base.Ano.nunique())), base.Ano.values)}
    if "microrregiao" in base and base.microrregiao.nunique() >= 3:
        # Microrregião inteira fora: o modelo serve para municípios que nunca viu?
        validacoes["microrregiao_fora"] = (GroupKFold(n_splits=base.microrregiao.nunique()),
                                           base.microrregiao.values)
    escolhidas = opcao("--validacoes", ",".join(validacoes), str).split(",")
    validacoes = {k: v for k, v in validacoes.items() if k in escolhidas}
    linhas, testes, previsoes = [], [], base[["codigo", "Municipio", "Ano", "Rendimento_kg_ha"]].copy()
    persist = base.media_movel_3anos.values
    for val in validacoes:
        linhas.append({"validacao": val, "cenario": "Persistencia M(t)", **metricas(y, persist),
                       "MAE_safras_evento": round(np.mean(np.abs(y - persist)[no_evento]) / KG_POR_SACA, 2)})
    for val, (divisor, grupos) in validacoes.items():
        erros = {}
        for nome, vars_ in cenarios(base).items():
            pred = prever(base, vars_, divisor, grupos, grade)
            previsoes[f"{nome}_{val}"] = pred.round(1)
            erros[nome] = np.abs(y - pred)
            m = {"validacao": val, "cenario": nome, "n_variaveis": len(vars_), **metricas(y, pred),
                 "MAE_safras_evento": round(erros[nome][no_evento].mean() / KG_POR_SACA, 2)}
            linhas.append(m)
            print(f"  {val:10s} {nome:8s} MAE {m['MAE']:.2f}  eventos {m['MAE_safras_evento']:.2f}  R² {m['R2']:.3f}")
        comp = ([("C1", "C2"), ("C1", "C2E"), ("C2", "C2E")]
                + [par for p in ["NDVI", "EVI"]
                   for par in [("C1", f"C3_{p}"), ("C2", f"C4_{p}"), (f"C4_{p}", f"C5_{p}"), ("C2E", f"C5_{p}")]]
                + [(f"{c}_NDVI", f"{c}_EVI") for c in ["C3", "C4", "C5"]])
        if "C1A" in erros:
            comp += [("C1", "C1A"), ("C2", "C2A")]
        bloco = []
        for a, b in comp:
            p_obs, p_safra, melhores, n = wilcoxon_obs_e_safra(erros[a], erros[b], base.Ano.values)
            bloco.append({"validacao": val, "A": a, "B": b,
                          "dif_MAE_B_menos_A": round((erros[b].mean() - erros[a].mean()) / KG_POR_SACA, 3),
                          "p_obs": p_obs, "p_safra": p_safra, "safras_B_melhor": melhores, "safras": n})
        ajust = holm([t["p_safra"] for t in bloco])
        for t, p in zip(bloco, ajust):
            t["p_safra_holm"] = round(float(p), 4)
        testes += bloco
    met = pd.DataFrame(linhas)
    met["n_variaveis"] = met.n_variaveis.astype("Int64")
    return met[["validacao", "cenario", "n_variaveis", "MAE", "RMSE", "R2", "MAE_safras_evento"]], pd.DataFrame(testes), previsoes


# ---------------------------------------------------------------------------
# 5: intensidade x dano
# ---------------------------------------------------------------------------
def parcial_altitude(ok, var, medida):
    """Spearman parcial: tira a altitude dos postos das duas variáveis e correlaciona os resíduos."""
    if "Alt_Media" not in ok or len(ok) < 8:
        return {}
    r = ok.rank()
    resid = {}
    for c in (var, medida):
        b = np.polyfit(r.Alt_Media, r[c], 1)
        resid[c] = r[c] - np.polyval(b, r.Alt_Media)
    rho = float(np.corrcoef(resid[var], resid[medida])[0, 1])
    n = len(ok)
    t = rho * np.sqrt((n - 3) / max(1e-12, 1 - rho ** 2))
    from scipy.stats import t as dist_t
    return {"rho_parcial_altitude": round(rho, 3), "p_parcial": round(float(2 * dist_t.sf(abs(t), n - 3)), 4)}


def intensidade_dano(base, previsoes=None):
    """Spearman entre a intensidade do evento e o dano, entre os municípios de cada safra de evento.

    Duas medidas de dano:
      quebra_relativa  Y(t)/M(t) - 1: simples, mas mistura o evento com a fase do ciclo bienal;
      residuo_C1       Y(t)/previsão do C1 com a safra fora - 1: o quanto a safra ficou abaixo do
                       que o histórico do município (bienalidade e tendência) previa, sem ter visto
                       aquela safra. Isola melhor o efeito do evento.
    p ajustado por Holm dentro de cada medida.
    """
    base = base.copy()
    medidas = ["quebra_relativa"]
    if previsoes is not None and "C1_safra_fora" in previsoes:
        p = previsoes[["codigo", "Ano", "C1_safra_fora"]]
        base = base.merge(p, on=["codigo", "Ano"], how="left")
        base["residuo_C1"] = base.Rendimento_kg_ha / base.C1_safra_fora - 1
        medidas.append("residuo_C1")
    linhas = []
    for medida in medidas:
        for evento, safras in SAFRAS_EVENTO.items():
            for safra in safras:
                sub = base[base.Ano == safra]
                for var in INTENSIDADE[evento]:
                    if var not in sub:
                        continue
                    ok = sub[[var, medida] + (["Alt_Media"] if "Alt_Media" in sub else [])].dropna()
                    if len(ok) < 5 or ok[var].nunique() < 3:
                        continue
                    rho, pv = spearmanr(ok[var], ok[medida])
                    linhas.append({"medida_dano": medida, "evento": evento, "safra": safra, "variavel": var,
                                   "N_municipios": len(ok), "rho_spearman": round(float(rho), 3),
                                   "p": round(float(pv), 4),
                                   "intensidade_min": round(float(ok[var].min()), 2),
                                   "intensidade_max": round(float(ok[var].max()), 2),
                                   "dano_medio_pct": round(float(ok[medida].mean()) * 100, 1),
                                   **parcial_altitude(ok, var, medida)})
    d = pd.DataFrame(linhas)
    if not d.empty:
        d["p_holm"] = d.groupby("medida_dano").p.transform(lambda s: holm(s.values).round(4))
    return d


def relatorio(resumo, met, wil, dano, calib):
    def tab(df):
        if df.empty:
            return "_sem dados_\n"
        cols = list(df.columns)
        linhas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        linhas += ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
        return "\n".join(linhas) + "\n"

    md = [f"# Análise regional: {resumo['regiao']}\n",
          f"Base: **{resumo['N']}** município-safras, **{resumo['municipios']}** municípios, safras "
          f"{resumo['safras'][0]}-{resumo['safras'][1]} (critério: >= {resumo['min_safras']} safras e >= "
          f"{resumo['area_min_ha']:.0f} ha de café). Rendimento médio {resumo['rendimento_medio_sacas_ha']} sacas/ha.\n",
          "Erros em sacas/ha. `kfold` = 5 partes embaralhadas (como no TCC); `safra_fora` = todos os municípios de "
          "uma safra saem juntos do treino (a validação honesta para prever um ano novo). "
          "`MAE_safras_evento` = só nas safras " + ", ".join(str(a) for v in SAFRAS_EVENTO.values() for a in v) + ".\n",
          "## Métricas por cenário\n", tab(met),
          "## Comparações (Wilcoxon por safra, ajuste de Holm)\n",
          "`dif_MAE_B_menos_A` negativo = B erra menos. Significativo se `p_safra_holm` < 0,05.\n", tab(wil),
          "## Intensidade do evento x quebra entre municípios\n",
          "Spearman entre o índice de intensidade e o dano na safra afetada. `quebra_relativa` = Y(t)/M(t) - 1; "
          "`residuo_C1` = Y(t)/previsão do C1 com a safra fora - 1 (tira a fase do ciclo bienal e a tendência). "
          "Para graus-dia de geada, dias frios e déficit espera-se rho negativo (mais intensidade, mais dano); "
          "para a temperatura mínima, positivo. `p_holm` ajusta pelos testes de cada medida.\n", tab(dano),
          "## Calibração entre sensores (RMA, todos os municípios)\n", tab(calib)]
    (SAIDA / "RELATORIO_REGIONAL.md").write_text("\n".join(md), encoding="utf-8")


def main():
    pasta = Path(sys.argv[sys.argv.index("--pasta") + 1]) if "--pasta" in sys.argv else PASTA
    min_safras = opcao("--min-safras", 30, int)
    area_min = opcao("--area-min", 500.0)
    grade = {"n_estimators": [100], "max_depth": [5], "min_samples_split": [5]} if "--rapido" in sys.argv else GRADE
    SAIDA.mkdir(parents=True, exist_ok=True)

    if "--so-intensidade" in sys.argv:
        # Refaz só a análise intensidade x dano, com a base e as previsões de uma rodada anterior
        base = pd.read_csv(pasta / "base_modelagem_regional.csv")
        prev = pd.read_csv(SAIDA / "r6_previsoes.csv")
        dano = intensidade_dano(base, prev)
        dano.to_csv(SAIDA / "r6_intensidade_dano.csv", index=False)
        print(dano.to_string(index=False))
        return
    base, sel, calib = montar_base(pasta, min_safras, area_min)
    base.to_csv(pasta / "base_modelagem_regional.csv", index=False)
    sel.reset_index().to_csv(SAIDA / "r6_municipios_escolhidos.csv", index=False)
    print("\nCenários:")
    met, wil, prev = avaliar(base, grade)
    dano = intensidade_dano(base, prev)

    resumo = {"regiao": NOME_CURTO, "N": len(base), "municipios": int(base.codigo.nunique()),
              "safras": [int(base.Ano.min()), int(base.Ano.max())], "min_safras": min_safras,
              "area_min_ha": area_min, "grade_rapida": "--rapido" in sys.argv,
              "rendimento_medio_sacas_ha": round(float(base.Rendimento_kg_ha.mean()) / KG_POR_SACA, 2),
              "metricas": {f"{r.validacao} | {r.cenario}": {"MAE": r.MAE, "RMSE": r.RMSE, "R2": r.R2,
                                                           "MAE_safras_evento": r.MAE_safras_evento}
                           for r in met.itertuples()}}
    (SAIDA / "r6_resumo.json").write_text(json.dumps(resumo, indent=1, ensure_ascii=False, default=float),
                                          encoding="utf-8")
    met.to_csv(SAIDA / "r6_metricas.csv", index=False)
    wil.to_csv(SAIDA / "r6_wilcoxon.csv", index=False)
    dano.to_csv(SAIDA / "r6_intensidade_dano.csv", index=False)
    calib.to_csv(SAIDA / "r6_calibracao_sensores.csv", index=False)
    prev.to_csv(SAIDA / "r6_previsoes.csv", index=False)
    relatorio(resumo, met, wil, dano, calib)
    print(f"\nSalvo em resultados/{NOME_CURTO}/ (veja RELATORIO_REGIONAL.md)")
    if not dano.empty:
        print("\nIntensidade x quebra (Spearman entre municípios):")
        print(dano[["medida_dano", "evento", "safra", "variavel", "N_municipios", "rho_spearman", "p", "p_holm"]]
              .to_string(index=False))


if __name__ == "__main__":
    main()
