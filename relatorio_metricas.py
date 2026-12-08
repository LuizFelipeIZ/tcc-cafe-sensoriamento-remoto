"""
Relatório de métricas: tudo o que o projeto calcula, num lugar só, e o que
mudou desde a última versão
==========================================================================

Para revisar qualquer alteração no código sem abrir dezenas de arquivos.

O que faz
---------
1. Lê TODOS os resultados numéricos de resultados/ (os JSON e as tabelas
   CSV pequenas; as predições observação a observação ficam de fora) e os
   grava, um por linha, em resultados/metricas_todas.csv:
       fonte, chave, valor
   Esse arquivo vai para o git, então o "diff" dele no GitHub mostra
   exatamente quais números mudaram em cada commit.

2. Compara com a versão do mesmo arquivo num commit de referência (por
   padrão, o último commit, HEAD) e escreve resultados/RELATORIO_METRICAS.md:
     * resumo: quantas métricas mudaram, surgiram ou sumiram;
     * tabela de mudanças: valor anterior, novo e diferença;
     * as tabelas principais do TCC (1, 2 e 3) e as dos experimentos novos.

Como rodar
----------
    python relatorio_metricas.py                 # compara com o último commit
    python relatorio_metricas.py --contra main   # compara com outro commit/branch
    INDICE_VEGETACAO=EVI python relatorio_metricas.py   # resultados do EVI (resultados/evi/)
Roda sozinho no final de `python executar_tudo.py`.

Fluxo para revisar uma alteração: rodar executar_tudo.py, abrir
resultados/RELATORIO_METRICAS.md e conferir a seção "O que mudou".
"""
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
from config import RESULTADOS  # noqa: E402  (resultados/ no NDVI, resultados/evi/ no EVI)
SAIDA_CSV = RESULTADOS / "metricas_todas.csv"
SAIDA_MD = RESULTADOS / "RELATORIO_METRICAS.md"
TOLERANCIA = 1e-9

# Tabelas por observação (centenas de linhas): ficam fora do consolidado
IGNORAR = {"predicoes_kfold.csv", "cenarios_predicoes.csv", "5i_predicoes_safra_fora.csv",
           "previsor_seca.csv", "previsor_geada.csv", "e9_evi_predicoes.csv", "metricas_todas.csv",
           "comparativo_ndvi_evi.csv"}

# Tabelas mostradas por inteiro no relatório (as que existirem)
TABELAS = [
    ("tabela1_cenarios.csv", "Tabela 1: cenários 1 a 4 (MAE, RMSE em sacas/ha)"),
    ("tabela2_previsores.csv", "Tabela 2: previsores de seca e de geada (cenários 5 e 6)"),
    ("tabela3_safras_de_evento.csv", "Tabela 3: safras de evento (média dos municípios, sacas/ha)"),
    ("erro_por_municipio.csv", "Erro por município (Cenário 4 × persistência)"),
    ("e9_evi_cenarios.csv", "Experimento 9: EVI × NDVI"),
]


# ---------------------------------------------------------------------------
# Coleta
# ---------------------------------------------------------------------------
def _achatar(obj, prefixo=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _achatar(v, f"{prefixo}.{k}" if prefixo else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _achatar(v, f"{prefixo}[{i}]")
    else:
        yield prefixo, obj


def _linhas_json(caminho):
    for chave, valor in _achatar(json.loads(caminho.read_text(encoding="utf-8"))):
        yield caminho.name, chave, valor


def _linhas_csv(caminho):
    df = pd.read_csv(caminho)
    texto = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    id_cols = [df.columns[0]] + [c for c in texto if c != df.columns[0]]
    for _, linha in df.iterrows():
        rotulo = " | ".join(str(linha[c]) for c in id_cols if not pd.isna(linha[c]))
        for c in df.columns:
            if c in id_cols:
                continue
            yield caminho.name, f"{rotulo} :: {c}", linha[c]


def coletar(pasta=RESULTADOS):
    """Todas as métricas de uma pasta de resultados: DataFrame (fonte, chave, valor)."""
    linhas = []
    for caminho in sorted(pasta.glob("*.json")):
        linhas += list(_linhas_json(caminho))
    for caminho in sorted(pasta.glob("*.csv")):
        if caminho.name not in IGNORAR:
            linhas += list(_linhas_csv(caminho))
    df = pd.DataFrame(linhas, columns=["fonte", "chave", "valor"])
    df["valor"] = df["valor"].map(_normalizar)
    return df.drop_duplicates(["fonte", "chave"]).sort_values(["fonte", "chave"]).reset_index(drop=True)


def _normalizar(v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return ""
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    if isinstance(v, (int, float, np.integer, np.floating)):
        return f"{float(v):.10g}"
    return str(v)


# ---------------------------------------------------------------------------
# Comparação com a referência
# ---------------------------------------------------------------------------
def referencia(ref):
    rel = SAIDA_CSV.relative_to(RAIZ).as_posix()
    r = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return pd.read_csv(io.StringIO(r.stdout), dtype=str, keep_default_na=False)


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def comparar(atual, anterior):
    a = atual.set_index(["fonte", "chave"]).valor
    b = anterior.set_index(["fonte", "chave"]).valor
    mudou, novas, removidas = [], [], []
    for k in a.index.union(b.index):
        if k not in b.index:
            novas.append((*k, a[k]))
        elif k not in a.index:
            removidas.append((*k, b[k]))
        else:
            va, vb = _num(a[k]), _num(b[k])
            if va is not None and vb is not None:
                if abs(va - vb) > TOLERANCIA:
                    mudou.append((*k, b[k], a[k], va - vb))
            elif a[k] != b[k]:
                mudou.append((*k, b[k], a[k], None))
    return mudou, novas, removidas


# ---------------------------------------------------------------------------
# Relatório
# ---------------------------------------------------------------------------
def _md_tabela(df):
    df = df.fillna("")
    cab = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    corpo = ["| " + " | ".join(str(v).replace("|", "/") for v in linha) + " |" for linha in df.values]
    return "\n".join([cab, sep, *corpo])


def _commit(ref):
    r = subprocess.run(["git", "log", "-1", "--format=%h %s", ref], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() or ref


def escrever(atual, ref, comparacao):
    md = ["# Relatório de métricas",
          "",
          "Gerado por `relatorio_metricas.py` (roda no fim de `executar_tudo.py`). "
          f"{len(atual)} métricas de {atual.fonte.nunique()} arquivos de `resultados/` "
          "(lista completa em [`metricas_todas.csv`](metricas_todas.csv)).",
          "",
          "## O que mudou",
          ""]
    if comparacao is None:
        md.append(f"Sem referência para comparar (`{SAIDA_CSV.name}` ainda não existe em `{ref}`). "
                  "Este relatório passa a ser a referência a partir do próximo commit.")
    else:
        mudou, novas, removidas = comparacao
        md.append(f"Referência: `{_commit(ref)}`.")
        md.append("")
        md.append(f"* **{len(mudou)}** métricas mudaram, **{len(novas)}** são novas e "
                  f"**{len(removidas)}** deixaram de existir.")
        if not (mudou or novas or removidas):
            md.append("* Nenhum número mudou: a alteração não afetou os resultados.")
        if mudou:
            df = pd.DataFrame(mudou, columns=["arquivo", "métrica", "antes", "agora", "diferença"])
            df["diferença"] = df["diferença"].map(lambda d: "" if d is None else f"{d:+.4g}")
            md += ["", "### Métricas que mudaram", "", _md_tabela(df)]
        if novas:
            df = pd.DataFrame(novas, columns=["arquivo", "métrica", "valor"])
            resumo = df.groupby("arquivo").size().rename("nº de métricas novas").reset_index()
            md += ["", "### Métricas novas (por arquivo)", "", _md_tabela(resumo)]
        if removidas:
            df = pd.DataFrame(removidas, columns=["arquivo", "métrica", "valor"])
            md += ["", "### Métricas que deixaram de existir", "", _md_tabela(df)]

    md += ["", "## Tabelas principais", ""]
    for arquivo, titulo in TABELAS:
        caminho = RESULTADOS / arquivo
        if caminho.exists():
            md += [f"### {titulo}", "", f"`{arquivo}`", "", _md_tabela(pd.read_csv(caminho)), ""]
    SAIDA_MD.write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    ref = sys.argv[sys.argv.index("--contra") + 1] if "--contra" in sys.argv else "HEAD"
    atual = coletar()
    anterior = referencia(ref)
    comparacao = None if anterior is None else comparar(atual, anterior)
    atual.to_csv(SAIDA_CSV, index=False)
    escrever(atual, ref, comparacao)
    print(f"{len(atual)} métricas em {SAIDA_CSV.relative_to(RAIZ)}")
    if comparacao is None:
        print(f"Sem referência em {ref}; relatório gerado sem comparação.")
    else:
        mudou, novas, removidas = comparacao
        print(f"Em relação a {_commit(ref)}: {len(mudou)} mudaram, {len(novas)} novas, {len(removidas)} removidas")
        for f, k, antes, agora, d in mudou[:30]:
            print(f"  {f} :: {k}: {antes} -> {agora}")
        if len(mudou) > 30:
            print(f"  ... e mais {len(mudou) - 30} (ver {SAIDA_MD.relative_to(RAIZ)})")
    print(f"Relatório: {SAIDA_MD.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
