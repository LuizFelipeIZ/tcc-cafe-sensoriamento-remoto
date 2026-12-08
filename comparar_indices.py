"""
Comparativo NDVI x EVI: as mesmas análises do TCC, lado a lado
================================================================

Depois de rodar o pipeline com os dois índices,
    python executar_tudo.py                 # NDVI -> resultados/
    python executar_tudo.py --indice EVI    # EVI  -> resultados/evi/
este script (que também roda sozinho no fim do executar_tudo.py) junta as
duas versões e escreve:

  resultados/comparativo_ndvi_evi.md   quadro para leitura:
      1. Tabela 1 (cenários 1 a 4, K-Fold aninhado) com NDVI e com EVI;
      2. safra inteira fora (etapa 5i), a validação mais exigente;
      3. safras de evento (Tabela 3) nos cenários 3 e 4;
      4. importância MDI do grupo do índice e de cada indicador;
      5. calibração entre sensores (R² e variabilidade preservada pelo RMA).
  resultados/comparativo_ndvi_evi.csv  TODAS as métricas que existem nas
      duas versões, com o valor no NDVI, no EVI e a diferença (EVI - NDVI).

Os cenários 1 e 2 não usam o índice: os valores devem ser iguais nas duas
versões, o que serve de conferência.

    python comparar_indices.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
from relatorio_metricas import _md_tabela, _num, coletar  # noqa: E402

P_NDVI = RAIZ / "resultados"
P_EVI = RAIZ / "resultados" / "evi"
SAIDA_MD = P_NDVI / "comparativo_ndvi_evi.md"
SAIDA_CSV = P_NDVI / "comparativo_ndvi_evi.csv"


def _normal(texto, indice):
    """Troca o nome do índice por 'IV' para casar as chaves das duas versões."""
    return str(texto).replace(indice, "IV")


def _json(pasta, nome):
    return json.loads((pasta / nome).read_text(encoding="utf-8"))


def _f(v, casas=2):
    return "" if v is None or v == "" else f"{float(v):.{casas}f}"


def _dif(a, b, casas=2):
    try:
        return f"{float(b) - float(a):+.{casas}f}"
    except (TypeError, ValueError):
        return ""


if not (P_EVI / "metricas_todas.csv").exists():
    sys.exit("Falta resultados/evi/. Rode antes: python executar_tudo.py --indice EVI")

md = ["# Comparativo NDVI × EVI",
      "",
      "Gerado por `comparar_indices.py` a partir de `resultados/` (NDVI, o do TCC) e `resultados/evi/` "
      "(EVI, recomendação da banca). Mesmos dados, protocolos e sementes; só muda o índice de vegetação "
      "(4 indicadores: vigor P90, estresse P10, florada e amplitude). MAE e RMSE em sacas/ha. "
      "Diferença = EVI − NDVI (negativa no MAE: o EVI errou menos).",
      ""]

# 1. Tabela 1 --------------------------------------------------------------------
t_n = pd.read_csv(P_NDVI / "tabela1_cenarios.csv")
t_e = pd.read_csv(P_EVI / "tabela1_cenarios.csv")
t_n["chave"] = t_n.conjunto + "|" + t_n.cenario.map(lambda c: _normal(c, "NDVI"))
t_e["chave"] = t_e.conjunto + "|" + t_e.cenario.map(lambda c: _normal(c, "EVI"))
t = t_n.merge(t_e, on="chave", suffixes=("_n", "_e"))
col_holm = "p_safra_vs_C1_[Holm]"
linhas = [[r.conjunto_n, r.cenario_n.replace("NDVI", "índice"), _f(r.MAE_n), _f(r.MAE_e), _dif(r.MAE_n, r.MAE_e),
           _f(r.R2_n, 3), _f(r.R2_e, 3), r[f"{col_holm}_n"] if pd.notna(r[f"{col_holm}_n"]) else "",
           r[f"{col_holm}_e"] if pd.notna(r[f"{col_holm}_e"]) else ""] for _, r in t.iterrows()]
md += ["## 1. Cenários 1 a 4 (Tabela 1)", "",
       _md_tabela(pd.DataFrame(linhas, columns=["conjunto", "cenário", "MAE NDVI", "MAE EVI", "dif.", "R² NDVI",
                                                "R² EVI", "p × C1 [Holm] NDVI", "p × C1 [Holm] EVI"])),
       "", "p × C1: Wilcoxon por safra contra o Cenário 1 (entre colchetes, após o ajuste de Holm).", ""]

# 2. Safra inteira fora (5i) --------------------------------------------------------
r_n, r_e = _json(P_NDVI, "5i_robustez.json"), _json(P_EVI, "5i_robustez.json")
linhas = []
for conj in r_n:
    for c in ["C1", "C2", "C3", "C4"]:
        a, b = r_n[conj][f"{c}_safra_fora"], r_e[conj][f"{c}_safra_fora"]
        p_a = r_n[conj].get(f"{c}_vs_C1_safra_fora", ["", ""])[1]
        p_b = r_e[conj].get(f"{c}_vs_C1_safra_fora", ["", ""])[1]
        linhas.append([conj, c, _f(a["MAE"]), _f(b["MAE"]), _dif(a["MAE"], b["MAE"]), _f(a["R2"], 3), _f(b["R2"], 3),
                       p_a, p_b])
md += ["## 2. Safra inteira fora do treino (etapa 5i)", "",
       "A validação em que o modelo não conhece nenhum município da safra estimada: é onde o índice "
       "teria chance de fazer diferença.", "",
       _md_tabela(pd.DataFrame(linhas, columns=["conjunto", "cenário", "MAE NDVI", "MAE EVI", "dif.", "R² NDVI",
                                                "R² EVI", "p × C1 NDVI", "p × C1 EVI"])), ""]

# 3. Safras de evento (Tabela 3) -----------------------------------------------------
e_n = pd.read_csv(P_NDVI / "tabela3_safras_de_evento.csv")
e_e = pd.read_csv(P_EVI / "tabela3_safras_de_evento.csv")
ev = e_n[["Safra", "Evento", "Real", "Persistência", "C1"]].copy()
for c in ["C3", "C4"]:
    ev[f"{c} NDVI"] = e_n[c].values
    ev[f"{c} EVI"] = e_e[c].values
md += ["## 3. Safras de evento (Tabela 3, média dos municípios, sacas/ha)", "", _md_tabela(ev), ""]

# 4. Importância MDI ---------------------------------------------------------------
m_n, m_e = _json(P_NDVI, "5a_importancia.json"), _json(P_EVI, "5a_importancia.json")
linhas = [["Grupo do índice (soma)", _f(m_n["por_grupo"]["NDVI"]["MDI"], 1), _f(m_e["por_grupo"]["EVI"]["MDI"], 1)]]
for ind in ["Vigor_Maximo", "Estresse_Maximo", "Florada", "Amplitude"]:
    linhas.append([ind.replace("_", " "), _f(m_n["MDI_pct"].get(f"NDVI_{ind}"), 1),
                   _f(m_e["MDI_pct"].get(f"EVI_{ind}"), 1)])
md += ["## 4. Importância MDI no Cenário 4 (%)", "",
       _md_tabela(pd.DataFrame(linhas, columns=["variável", "NDVI", "EVI"])), ""]

# 5. Calibração entre sensores --------------------------------------------------------
c_n, c_e = _json(P_NDVI, "2b_calibracao_ndvi.json"), _json(P_EVI, "2b_calibracao_evi.json")
linhas = []
for k, v in c_n["validacao_safra_fora"].items():
    k_e = k.replace("NDVI", "EVI")
    w = c_e["validacao_safra_fora"].get(k_e)
    if w:
        linhas.append([k.replace("NDVI_", ""), v["R2"], w["R2"], v["RMA"]["razao_desvio_padrao"],
                       w["RMA"]["razao_desvio_padrao"]])
md += ["## 5. Calibração entre sensores (etapa 2b)", "",
       _md_tabela(pd.DataFrame(linhas, columns=["indicador | par", "R² NDVI", "R² EVI", "dp preservado NDVI",
                                                "dp preservado EVI"])),
       "", "R² entre os dois sensores nos anos de sobreposição; dp preservado: razão de desvios padrão "
       "na validação deixando uma safra de fora (1 = variabilidade preservada).", ""]

# Todas as métricas lado a lado ----------------------------------------------------------
a = coletar(P_NDVI)
b = coletar(P_EVI)
a["k"] = a.fonte.map(lambda s: _normal(s, "NDVI")) + " :: " + a.chave.map(lambda s: _normal(s, "NDVI"))
b["k"] = b.fonte.map(lambda s: _normal(s, "EVI")) + " :: " + b.chave.map(lambda s: _normal(s, "EVI"))
todas = a[["k", "valor"]].merge(b[["k", "valor"]], on="k", how="outer", suffixes=("_NDVI", "_EVI"))
todas["diferenca_EVI_menos_NDVI"] = [
    "" if _num(x) is None or _num(y) is None else f"{_num(y) - _num(x):.6g}"
    for x, y in zip(todas.valor_NDVI, todas.valor_EVI)]
todas = todas.rename(columns={"k": "metrica"}).sort_values("metrica")
todas.to_csv(SAIDA_CSV, index=False)
iguais = (todas.valor_NDVI == todas.valor_EVI).sum()
md += ["## Todas as métricas", "",
       f"[`comparativo_ndvi_evi.csv`](comparativo_ndvi_evi.csv): {len(todas)} métricas, {iguais} iguais nas duas "
       "versões (as que não dependem do índice: cenários 1 e 2, previsores, auditoria) e "
       f"{len(todas) - iguais} diferentes ou presentes em só uma delas."]
SAIDA_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"Comparativo: {SAIDA_MD.relative_to(RAIZ)} e {SAIDA_CSV.relative_to(RAIZ)}")
print("\n".join(md[:40]))
