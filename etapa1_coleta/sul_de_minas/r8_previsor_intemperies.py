"""
R8: previsor de intempéries em datas fixas (base regional)
=========================================================

Pergunta: em datas fixas do ano agrícola, o clima observado ATÉ AQUELA DATA
melhora a previsão da safra t em relação ao que o histórico do município já
diz? E, principalmente, melhora nas safras de evento (geada, seca)?

Desenho (motivado pelo r6: as variáveis de clima agregadas melhoram a média
mas pioram as safras de evento, quando entram junto com o histórico)
------------------------------------------------------------------
1. O HISTÓRICO primeiro: o C1 (anomalia bienal e tendência) prevê a safra t.
2. O CLIMA depois: um segundo modelo prevê só o que o histórico não explica,
   o resíduo r = ln(Y / C1). A previsão final é C1 x exp(r previsto).
   Com isso o clima só precisa explicar desvios, e o modelo do resíduo é raso
   (poucas divisões, folhas grandes) para não decorar os anos normais.
3. Três datas, cada uma só com o que já se sabe nela:
     setembro de t-1 (pós-inverno) ... C1 + inverno (geada)
     dezembro de t-1 (pós-florada) ... + florada (chuva, calor, veranico, déficit)
     abril de t (fim do enchimento) .. + enchimento (chuva, mínima, calor, déficit)
   (+ altitude e geada no MODIS, se o r7 tiver rodado; a variante com MODIS
   usa só as safras de 2001 em diante.)
4. Duas variantes de treino: pesos iguais e PESO 3 nas safras de evento do
   treino (eventos passados são conhecidos; o da safra de teste, não).
5. Validação: SAFRA INTEIRA FORA (uma safra por vez). Dentro de cada rodada,
   tudo o que o modelo usa no treino (as previsões do C1 e os resíduos) vem
   de validação interna por safra, sem olhar a safra de teste.
6. Intervalos P10-P90: quantis dos erros do modelo do resíduo na validação
   interna; a cobertura deveria ser 80%.

Como rodar (depois do r6, que grava dados/sul_de_minas/base_modelagem_regional.csv)
-----------------------------------------------------------------------------
    python etapa1_coleta/sul_de_minas/r8_previsor_intemperies.py
Saídas em resultados/sul_de_minas/: r8_metricas.csv, r8_wilcoxon.csv,
r8_safras_evento.csv, r8_previsoes.csv, r8_resumo.json, RELATORIO_PREVISOR.md
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

try:
    _AQUI = Path(__file__).resolve().parent
except NameError:   # código colado numa célula do Colab/Jupyter: procura a pasta do repositório
    _AQUI = next((p for p in [Path.cwd() / "etapa1_coleta" / "sul_de_minas", Path.cwd(),
                              Path("/content/tcc-cafe-sensoriamento-remoto/etapa1_coleta/sul_de_minas")]
                  if (p / "regiao.py").exists()), None)
    if _AQUI is None:
        raise SystemExit("Não achei etapa1_coleta/sul_de_minas/regiao.py.")
sys.path.insert(0, str(_AQUI))
from regiao import NOME_CURTO, PASTA, RAIZ  # noqa: E402

sys.path.insert(0, str(RAIZ))
from config import KG_POR_SACA, SEMENTE, holm, wilcoxon_obs_e_safra  # noqa: E402

SAIDA = RAIZ / "resultados" / NOME_CURTO
CONTROLES = ["anomalia_bienal_t_1", "tendencia_temporal"]
INVERNO = ["Precip_Inverno_Risco_Geada_t1", "Tmin_Abs_Inverno_Risco_Geada_t1", "GD_Geada_Inverno_t1",
           "Dias_Abaixo_1C_Inverno_t1"]
FLORADA = ["Precip_Florada_t1", "Tmin_Abs_Florada_t1", "Dias_Tmax_34_Florada_t1", "Max_Dias_Secos_Florada_t1",
           "DEF_Florada"]
ENCHIMENTO = ["Precip_Enchimento_Graos", "Tmin_Abs_Enchimento_Graos", "Dias_Tmax_34_Enchimento",
              "DEF_Expansao_Graos"]
MODIS = ["LST_Min_Inverno_t1", "Frac_Cafe_LST_abaixo_0_t1", "Frac_Cafe_LST_abaixo_m3_t1", "Noites_LST_abaixo_0_t1"]
ALTITUDE = ["Alt_Media", "Alt_DP"]
SAFRAS_EVENTO = {"geada 1994": [1995], "geada 2000": [2001], "seca 2014": [2014, 2015], "geada 2021": [2022]}
ANOS_EVENTO = sorted({a for v in SAFRAS_EVENTO.values() for a in v})
PESO_EVENTO = 3.0


def rf_historico():
    return RandomForestRegressor(n_estimators=150, max_depth=5, min_samples_split=10, random_state=SEMENTE, n_jobs=-1)


def rf_residuo():
    # raso e com folhas grandes: só aprende desvios que se repetem em muitos municípios
    return RandomForestRegressor(n_estimators=200, max_depth=4, min_samples_leaf=20, max_features=0.5,
                                 random_state=SEMENTE, n_jobs=-1)


def datas(base):
    extra = [c for c in ALTITUDE if c in base]
    d = {"setembro": CONTROLES + INVERNO + extra,
         "dezembro": CONTROLES + INVERNO + FLORADA + extra,
         "abril": CONTROLES + INVERNO + FLORADA + ENCHIMENTO + extra}
    if all(c in base for c in MODIS):
        d.update({f"{k}_MODIS": v + MODIS for k, v in list(d.items())})
    return d


def oof_c1(treino, n=5):
    """Previsão do C1 para as linhas de treino, por validação interna por safra (sem vazamento)."""
    pred = np.zeros(len(treino))
    for a, b in GroupKFold(n_splits=min(n, treino.Ano.nunique())).split(treino, groups=treino.Ano):
        pred[b] = rf_historico().fit(treino.iloc[a][CONTROLES], treino.iloc[a].Rendimento_kg_ha).predict(
            treino.iloc[b][CONTROLES])
    return pred


def rodar(base):
    base = base.reset_index(drop=True)
    y = base.Rendimento_kg_ha.values
    variantes = [(d, peso) for d in datas(base) for peso in (False, True)]
    prev = base[["codigo", "Municipio", "Ano", "Rendimento_kg_ha"]].copy()
    prev["C1"] = np.nan
    for d, peso in variantes:
        nome = f"{d}{'_peso' if peso else ''}"
        for sufixo in ("", "_p10", "_p90"):
            prev[nome + sufixo] = np.nan
    safras = sorted(base.Ano.unique())
    for i, safra in enumerate(safras, 1):
        te = (base.Ano == safra).values
        tr_df, te_df = base[~te], base[te]
        c1_te = rf_historico().fit(tr_df[CONTROLES], tr_df.Rendimento_kg_ha).predict(te_df[CONTROLES])
        prev.loc[te, "C1"] = c1_te
        c1_tr = oof_c1(tr_df)
        r_tr = np.log(tr_df.Rendimento_kg_ha.values / c1_tr)
        grupos = tr_df.Ano.values
        for d, peso in variantes:
            vars_ = datas(base)[d]
            ok_tr = tr_df[vars_].notna().all(axis=1).values
            ok_te = te_df[vars_].notna().all(axis=1).values
            if not ok_te.any() or ok_tr.sum() < 200:
                continue
            Xtr, rtr, gtr = tr_df[vars_].values[ok_tr], r_tr[ok_tr], grupos[ok_tr]
            w = np.where(np.isin(gtr, ANOS_EVENTO), PESO_EVENTO, 1.0) if peso else np.ones(len(rtr))
            # erros do modelo do resíduo na validação interna -> quantis do intervalo
            erro_int = np.zeros(len(rtr))
            for a, b in GroupKFold(n_splits=min(5, len(set(gtr)))).split(Xtr, groups=gtr):
                m = rf_residuo().fit(Xtr[a], rtr[a], sample_weight=w[a])
                erro_int[b] = rtr[b] - m.predict(Xtr[b])
            q10, q90 = np.quantile(erro_int, [0.1, 0.9])
            r_hat = rf_residuo().fit(Xtr, rtr, sample_weight=w).predict(te_df[vars_].values[ok_te])
            nome = f"{d}{'_peso' if peso else ''}"
            idx = np.where(te)[0][ok_te]
            prev.loc[idx, nome] = c1_te[ok_te] * np.exp(r_hat)
            prev.loc[idx, nome + "_p10"] = c1_te[ok_te] * np.exp(r_hat + q10)
            prev.loc[idx, nome + "_p90"] = c1_te[ok_te] * np.exp(r_hat + q90)
        print(f"  safra {safra} ({i}/{len(safras)})")
    return prev


def avaliar(prev):
    y = prev.Rendimento_kg_ha.values
    ev = prev.Ano.isin(ANOS_EVENTO).values
    modelos = ["C1"] + [c for c in prev.columns if c not in ("codigo", "Municipio", "Ano", "Rendimento_kg_ha", "C1")
                        and not c.endswith(("_p10", "_p90"))]
    linhas, testes = [], []
    for m in modelos:
        ok = prev[m].notna().values
        e = np.abs(y - prev[m].values)
        linha = {"modelo": m, "N": int(ok.sum()), "safras": int(prev.Ano[ok].nunique()),
                 "MAE": round(np.nanmean(e[ok]) / KG_POR_SACA, 2),
                 "MAE_safras_evento": round(np.nanmean(e[ok & ev]) / KG_POR_SACA, 2) if (ok & ev).any() else None,
                 "MAE_demais_safras": round(np.nanmean(e[ok & ~ev]) / KG_POR_SACA, 2),
                 "MAE_C1_mesmas_linhas": round(np.mean(np.abs(y - prev.C1.values)[ok]) / KG_POR_SACA, 2)}
        if m + "_p10" in prev:
            dentro = (y >= prev[m + "_p10"].values) & (y <= prev[m + "_p90"].values)
            linha["cobertura_P10_P90"] = round(float(dentro[ok].mean()), 3)
            linha["cobertura_safras_evento"] = round(float(dentro[ok & ev].mean()), 3) if (ok & ev).any() else None
        linhas.append(linha)
        if m != "C1":
            p_obs, p_safra, melhores, n = wilcoxon_obs_e_safra(np.abs(y - prev.C1.values)[ok], e[ok], prev.Ano.values[ok])
            testes.append({"A": "C1", "B": m, "dif_MAE_B_menos_A": round((e[ok].mean() - np.abs(y - prev.C1.values)[ok].mean())
                                                                         / KG_POR_SACA, 3),
                           "p_obs": p_obs, "p_safra": p_safra, "safras_B_melhor": melhores, "safras": n})
    t = pd.DataFrame(testes)
    if not t.empty:
        t["p_safra_holm"] = holm(t.p_safra.values).round(4)
    # Safras de evento: produtividade média da região, observada e prevista
    ev_tab = []
    for evento, anos in SAFRAS_EVENTO.items():
        for a in anos:
            s = prev[prev.Ano == a]
            linha = {"evento": evento, "safra": a, "observado": round(s.Rendimento_kg_ha.mean() / KG_POR_SACA, 1)}
            for m in modelos:
                linha[m] = round(s[m].mean() / KG_POR_SACA, 1) if s[m].notna().any() else None
            ev_tab.append(linha)
    return pd.DataFrame(linhas), t, pd.DataFrame(ev_tab)


def tabela(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(out) + "\n"


def main():
    pasta = Path(sys.argv[sys.argv.index("--pasta") + 1]) if "--pasta" in sys.argv else PASTA
    arq = pasta / "base_modelagem_regional.csv"
    if not arq.exists():
        raise SystemExit(f"Falta {arq}. Rode antes o r6.")
    base = pd.read_csv(arq)
    print(f"Base: {len(base)} linhas, {base.codigo.nunique()} municípios, safras {base.Ano.min()}-{base.Ano.max()}")
    print("Datas e variáveis:", {k: len(v) for k, v in datas(base).items()})
    SAIDA.mkdir(parents=True, exist_ok=True)
    prev = rodar(base)
    met, wil, ev = avaliar(prev)
    prev.round(1).to_csv(SAIDA / "r8_previsoes.csv", index=False)
    met.to_csv(SAIDA / "r8_metricas.csv", index=False)
    wil.to_csv(SAIDA / "r8_wilcoxon.csv", index=False)
    ev.to_csv(SAIDA / "r8_safras_evento.csv", index=False)
    resumo = {"N": len(base), "municipios": int(base.codigo.nunique()), "safras": [int(base.Ano.min()), int(base.Ano.max())],
              "peso_evento": PESO_EVENTO, "datas": {k: v for k, v in datas(base).items()},
              "metricas": met.set_index("modelo").to_dict(orient="index")}
    (SAIDA / "r8_resumo.json").write_text(json.dumps(resumo, indent=1, ensure_ascii=False, default=float),
                                          encoding="utf-8")
    md = ["# Previsor de intempéries em datas fixas\n",
          f"Base regional: {len(base)} município-safras, {base.codigo.nunique()} municípios. Validação: safra inteira "
          "fora (uma por vez). Previsão = C1 (histórico) x exp(resíduo previsto pelo clima até a data). "
          "`_peso` = safras de evento do treino com peso 3. `_MODIS` = com a geada vista pelo MODIS (safras 2001+). "
          "MAE em sacas/ha; `MAE_C1_mesmas_linhas` permite comparar variantes com menos safras.\n",
          "## Erro e cobertura dos intervalos\n", tabela(met),
          "## Comparação com o C1 (Wilcoxon por safra, Holm)\n", tabela(wil),
          "## Safras de evento: produtividade média da região (sacas/ha)\n", tabela(ev)]
    (SAIDA / "RELATORIO_PREVISOR.md").write_text("\n".join(md), encoding="utf-8")
    print("\n" + met.to_string(index=False))
    print(f"\nSalvo em resultados/{NOME_CURTO}/ (veja RELATORIO_PREVISOR.md)")


if __name__ == "__main__":
    main()
