"""
EXPERIMENTO 9: EVI no lugar do NDVI (recomendação da banca)
===========================================================

Pergunta
--------
O NDVI satura em dossel denso. Se o EVI, que responde melhor em biomassa
alta, entrar no lugar do NDVI, os cenários com satélite passam a errar menos
que o Cenário 1 (só tendência e anomalia bienal)?

O que faz
---------
1. Descreve as duas séries: correlação EVI x NDVI em cada indicador,
   variabilidade (coeficiente de variação) e quanto do vigor do NDVI está
   acima de 0,80 (indício de saturação).
2. Sinal de cada indicador: correlação de Spearman com o que a persistência
   não explica, Y(t) - M(t), e com o resíduo do Cenário 1 no K-Fold. Um
   índice com mais informação sobre a safra deve correlacionar mais.
3. Cenários, com os mesmos protocolos da Tabela 1 e da etapa 5i:
       C1   controles
       C3   controles + NDVI (4)          C3E  controles + EVI (4)
       C4   controles + clima + NDVI      C4E  controles + clima + EVI
   em K-Fold aninhado e com a safra inteira fora, na série completa (N = 350)
   e sem 1991-2002 (N = 230). Wilcoxon por observação e por safra: cada
   cenário contra a persistência; C3E e C4E contra o C1 (Holm sobre os 4
   testes); e C3E contra C3 e C4E contra C4 (EVI x NDVI direto).
4. Média dos 10 municípios nas safras de evento (1995, 1996, 2014, 2015,
   2022 e 2023), como na Tabela 3.

Precisa de dados/processados/evi_harmonizado_rma.csv, gerado por
`python executar_tudo.py --indice EVI` depois que
dados/brutos/evi_landsat_por_sensor_1989_2023.csv (etapa 1c2, no Colab)
estiver no repositório. Roda com o índice padrão (NDVI): as saídas ficam
em resultados/.

    python experimentos/e9_evi_no_lugar_do_ndvi.py   (~10 min com 2 núcleos)

Saídas: resultados/e9_evi.json, resultados/e9_evi_cenarios.csv,
resultados/e9_evi_predicoes.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import LeaveOneGroupOut

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import (ALVO, ANO, CLIMA, CONTROLES, DADOS_PROC, KG_POR_SACA, MUN, NDVI, RESULTADOS,  # noqa: E402
                    SAFRAS_REPETIDAS, busca_em_grade, carregar_base, holm, metricas, salvar_json,
                    validacao_aninhada, wilcoxon_obs_e_safra)

EVI = ["EVI_Vigor_Maximo", "EVI_Estresse_Maximo", "EVI_Florada", "EVI_Amplitude"]
CENARIOS = {
    "C1": CONTROLES,
    "C3": CONTROLES + NDVI,
    "C3E": CONTROLES + EVI,
    "C4": CONTROLES + CLIMA + NDVI,
    "C4E": CONTROLES + CLIMA + EVI,
}
NOMES = {"C1": "1 Base", "C3": "3 Base + NDVI", "C3E": "3E Base + EVI",
         "C4": "4 Completo (NDVI)", "C4E": "4E Completo (EVI)"}
SAFRAS_EVENTO = [1995, 1996, 2014, 2015, 2022, 2023]

arq_evi = DADOS_PROC / "evi_harmonizado_rma.csv"
if not arq_evi.exists():
    sys.exit("Falta dados/processados/evi_harmonizado_rma.csv. Rode a etapa 1c2 no Colab, copie o CSV para "
             "dados/brutos/ e rode: python executar_tudo.py --indice EVI")

base = carregar_base().merge(pd.read_csv(arq_evi)[[ANO, MUN] + EVI], on=[ANO, MUN], how="left")
faltam = int(base[EVI].isna().any(axis=1).sum())
if faltam:
    print(f"Atenção: {faltam} observações sem EVI; ficam fora do experimento.")
    base = base.dropna(subset=EVI).reset_index(drop=True)


def safra_fora(dados, variaveis):
    """Cada safra (todos os municípios) estimada pelo modelo ajustado com as outras."""
    X, y = dados[variaveis], dados[ALVO]
    pred = np.zeros(len(y))
    for treino, teste in LeaveOneGroupOut().split(X, y, dados[ANO]):
        pred[teste] = busca_em_grade().fit(X.iloc[treino], y.iloc[treino]).predict(X.iloc[teste])
    return pred


saida = {"N": len(base)}

# ---------------------------------------------------------------------------
# 1. As duas séries
# ---------------------------------------------------------------------------
desc = {}
for n_col, e_col in zip(NDVI, EVI):
    desc[e_col.replace("EVI_", "")] = {
        "r_pearson_EVI_NDVI": round(float(np.corrcoef(base[n_col], base[e_col])[0, 1]), 3),
        "CV_NDVI_%": round(float(base[n_col].std() / abs(base[n_col].mean()) * 100), 1),
        "CV_EVI_%": round(float(base[e_col].std() / abs(base[e_col].mean()) * 100), 1),
        "media_NDVI": round(float(base[n_col].mean()), 3),
        "media_EVI": round(float(base[e_col].mean()), 3),
    }
desc["fracao_NDVI_vigor_acima_0.80_%"] = round(float((base.NDVI_Vigor_Maximo > 0.80).mean() * 100), 1)
saida["series"] = desc

# ---------------------------------------------------------------------------
# 2. Sinal: correlação com o que a persistência e o Cenário 1 não explicam
# ---------------------------------------------------------------------------
pred_c1_kfold, _ = validacao_aninhada(base, CONTROLES)
alvos = {"Y_menos_M": base[ALVO] - base.media_movel_3anos, "residuo_C1_kfold": base[ALVO] - pred_c1_kfold}
sinal = {}
for v in NDVI + EVI:
    sinal[v] = {}
    for nome_alvo, res in alvos.items():
        rho, p = spearmanr(base[v], res)
        sinal[v][nome_alvo] = {"rho": round(float(rho), 3), "p": round(float(p), 4)}
saida["sinal_spearman"] = sinal

# ---------------------------------------------------------------------------
# 3. Cenários
# ---------------------------------------------------------------------------
conjuntos = {"serie_completa": base,
             "sem_1991_2002": base[~base[ANO].isin(SAFRAS_REPETIDAS)].reset_index(drop=True)}
linhas_tab, pred_salvas = [], None
for nome_conj, d in conjuntos.items():
    y = d[ALVO].values
    erro_m = np.abs(y - d.media_movel_3anos.values)
    r = {"N": len(d), "persistencia": metricas(y, d.media_movel_3anos)}
    linhas_tab.append({"conjunto": nome_conj, "validacao": "-", "cenario": "Persistência M(t)",
                       **r["persistencia"]})
    preds = {}
    for validacao in ["kfold", "safra_fora"]:
        for c, v in CENARIOS.items():
            p = validacao_aninhada(d, v)[0] if validacao == "kfold" else safra_fora(d, v)
            preds[(validacao, c)] = p
            m = metricas(y, p)
            w = wilcoxon_obs_e_safra(erro_m, np.abs(y - p), d[ANO])
            r[f"{c}_{validacao}"] = {**m, "wilcoxon_vs_persistencia": w}
            linhas_tab.append({"conjunto": nome_conj, "validacao": validacao, "cenario": NOMES[c], **m,
                               "p_obs_vs_M": w[0], "p_safra_vs_M": w[1]})
            print(f"[{nome_conj}] {validacao:10s} {c:4s} MAE {m['MAE']:.2f}", flush=True)

        e = {c: np.abs(y - preds[(validacao, c)]) for c in CENARIOS}
        brutos = []
        for c in ["C3E", "C4E"]:
            w = wilcoxon_obs_e_safra(e["C1"], e[c], d[ANO])
            r[f"{c}_vs_C1_{validacao}"] = w
            brutos += w[:2]
        r[f"holm_vs_C1_{validacao}"] = [round(float(p), 4) for p in holm(brutos)]
        for evi_c, ndvi_c in [("C3E", "C3"), ("C4E", "C4")]:
            r[f"{evi_c}_vs_{ndvi_c}_{validacao}"] = wilcoxon_obs_e_safra(e[ndvi_c], e[evi_c], d[ANO])
        for linha in linhas_tab:
            if linha["conjunto"] == nome_conj and linha["validacao"] == validacao:
                c = {v: k for k, v in NOMES.items()}[linha["cenario"]]
                if c in ("C3E", "C4E"):
                    linha["p_safra_vs_C1"] = r[f"{c}_vs_C1_{validacao}"][1]
                    ndvi_c = c[:-1]
                    linha["p_safra_vs_NDVI"] = r[f"{c}_vs_{ndvi_c}_{validacao}"][1]
    saida[nome_conj] = r

    if nome_conj == "serie_completa":
        pred_salvas = pd.DataFrame({MUN: d[MUN], ANO: d[ANO], "real": y / KG_POR_SACA,
                                    "persistencia": d.media_movel_3anos / KG_POR_SACA,
                                    **{f"{c}_{v}": preds[(v, c)] / KG_POR_SACA for (v, c) in preds}}).round(2)

# ---------------------------------------------------------------------------
# 4. Safras de evento (média dos municípios)
# ---------------------------------------------------------------------------
colunas = ["real", "persistencia"] + [f"{c}_kfold" for c in CENARIOS] + [f"{c}_safra_fora" for c in CENARIOS]
eventos = pred_salvas[pred_salvas[ANO].isin(SAFRAS_EVENTO)].groupby(ANO)[colunas].mean().round(1)
saida["safras_de_evento"] = eventos.reset_index().to_dict(orient="records")

salvar_json(saida, "e9_evi.json")
pd.DataFrame(linhas_tab).to_csv(RESULTADOS / "e9_evi_cenarios.csv", index=False)
pred_salvas.to_csv(RESULTADOS / "e9_evi_predicoes.csv", index=False)

print("\nSéries:", desc)
print("\nSinal (Spearman com Y - M):")
for v in NDVI + EVI:
    print(f"  {v:22s} rho {sinal[v]['Y_menos_M']['rho']:+.3f} (p {sinal[v]['Y_menos_M']['p']:.3f})  "
          f"| resíduo C1 {sinal[v]['residuo_C1_kfold']['rho']:+.3f}")
print("\n" + pd.DataFrame(linhas_tab).to_string(index=False))
print("\nSafras de evento (sacas/ha):\n" + eventos.to_string())
