"""
R2: produção de café de todos os municípios da região (IBGE, PAM, Tabela 1613)
=============================================================================

O mesmo da etapa 1a do TCC, para a lista de municípios do r1 e com pedidos
em lote (vários municípios por pedido). Mantém a regra do TCC:
  * até 2012: "Café (em grão) Total" (a tabela não separa o arábica);
  * de 2013 em diante: "Café (em grão) Arábica".
Também guarda o café total de 2013 em diante, para conferir quanto canéfora
há em cada município (no Sul de Minas deve ser quase zero).

Pede todos os anos publicados (p/all) e informa o último ano com dado, para
saber se a PAM já tem 2024 e 2025.

Como rodar (precisa de internet)
--------------------------------
    pip install pandas requests
    python etapa1_coleta/sul_de_minas/r2_producao_pam.py

Saídas:
    dados/sul_de_minas/producao_ibge_pam_<ini>_<fim>.csv
        codigo, Municipio, Ano, Area_Colhida_ha, Producao_t, Rendimento_kg_ha, Produto
    dados/sul_de_minas/producao_ibge_pam_bruta.csv
        tudo o que veio da API (os dois produtos, todos os anos)
    dados/sul_de_minas/producao_resumo_municipios.csv
        por município: safras com dado, área média, safras repetidas e se a
        série está completa (base para escolher os municípios do modelo)
"""
import sys
import time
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
from regiao import ARQ_MUNICIPIOS, ARQ_PRODUCAO, PASTA, SAFRA_FIM, SAFRA_INICIO  # noqa: E402

TABELA = "1613"
PRODUTOS = {"total": "café (em grão) total", "arabica": "café (em grão) arábica"}
VARIAVEIS = {"Area_Colhida_ha": "Área colhida", "Producao_t": "Quantidade produzida",
             "Rendimento_kg_ha": "Rendimento médio da produção"}
LOTE = 40   # municípios por pedido


def sem_acento(texto):
    return unicodedata.normalize("NFKD", str(texto)).encode("ASCII", "ignore").decode("ASCII").lower().strip()


def obter(url, tentativas=5):
    for t in range(1, tentativas + 1):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            return r.json()
        except Exception as erro:
            print(f"  [aviso] tentativa {t}: {erro}; aguardando {2 ** t} s")
            time.sleep(2 ** t)
    raise SystemExit(f"[ERRO] não foi possível baixar: {url}")


def descritor():
    desc = obter(f"https://apisidra.ibge.gov.br/DescritoresTabela/t/{TABELA}")
    produtos = {}
    for chave, produto in PRODUTOS.items():
        for classe in desc.get("classificacoes", desc.get("Classificacoes", [])):
            for cat in classe.get("categorias", classe.get("Categorias", [])):
                if sem_acento(produto) in sem_acento(cat.get("nome", cat.get("Nome", ""))):
                    produtos[chave] = (classe.get("id", classe.get("Id")), cat.get("id", cat.get("Id")))
    variaveis = {}
    for coluna, nome in VARIAVEIS.items():
        for v in desc.get("variaveis", desc.get("Variaveis", [])):
            if sem_acento(nome) in sem_acento(v.get("nome", v.get("Nome", ""))):
                variaveis[coluna] = v.get("id", v.get("Id"))
                break
    if len(produtos) < 2 or len(variaveis) < 3:
        raise SystemExit(f"[ERRO] descritor incompleto: produtos {produtos}, variáveis {variaveis}")
    return produtos, variaveis


def baixar(codigos, cod_var, classe, categoria):
    url = (f"https://apisidra.ibge.gov.br/values/t/{TABELA}/n6/{','.join(map(str, codigos))}"
           f"/p/all/v/{cod_var}/c{classe}/{categoria}")
    resposta = obter(url)
    cab, linhas = resposta[0], resposta[1:]
    k_ano = next(k for k, v in cab.items() if k.endswith("N") and sem_acento(v).startswith("ano"))
    k_mun = next(k for k, v in cab.items() if k.endswith("C") and "municipio" in sem_acento(v))
    return [{"codigo": int(li[k_mun]), "Ano": int(li[k_ano]), "Valor": pd.to_numeric(li["V"], errors="coerce")}
            for li in linhas]


def main():
    mun = pd.read_csv(ARQ_MUNICIPIOS)
    produtos, variaveis = descritor()
    print("Produtos:", produtos, "\nVariáveis:", variaveis)

    partes = []
    for chave, (classe, cat) in produtos.items():
        for coluna, cod_var in variaveis.items():
            for i in range(0, len(mun), LOTE):
                lote = mun.codigo.iloc[i:i + LOTE].tolist()
                reg = pd.DataFrame(baixar(lote, cod_var, classe, cat))
                reg["Produto"], reg["variavel"] = chave, coluna
                partes.append(reg)
                time.sleep(0.5)
            print(f"  {chave} / {coluna}: ok")
    bruta = pd.concat(partes, ignore_index=True)
    bruta = bruta.pivot_table(index=["codigo", "Ano", "Produto"], columns="variavel", values="Valor").reset_index()
    bruta = bruta.merge(mun[["codigo", "Municipio"]], on="codigo")
    bruta.to_csv(PASTA / "producao_ibge_pam_bruta.csv", index=False)

    ultimo = int(bruta.dropna(subset=["Rendimento_kg_ha"]).Ano.max())
    print(f"\nÚltimo ano publicado na PAM com rendimento: {ultimo}")
    fim = min(SAFRA_FIM, ultimo)
    if fim < SAFRA_FIM:
        print(f"[aviso] SAFRA_FIM = {SAFRA_FIM} em regiao.py, mas a PAM só vai até {ultimo}")

    regra = ((bruta.Produto == "total") & (bruta.Ano <= 2012)) | ((bruta.Produto == "arabica") & (bruta.Ano >= 2013))
    final = bruta[regra & bruta.Ano.between(SAFRA_INICIO, fim)]
    final = final[["codigo", "Municipio", "Ano"] + list(VARIAVEIS) + ["Produto"]].sort_values(["codigo", "Ano"])
    final.to_csv(ARQ_PRODUCAO, index=False)

    # Resumo por município: ajuda a escolher quem entra no modelo
    anos = fim - SAFRA_INICIO + 1
    g = final.dropna(subset=["Rendimento_kg_ha"]).sort_values(["codigo", "Ano"]).groupby(["codigo", "Municipio"])
    resumo = pd.DataFrame({
        "safras_com_dado": g.size(),
        "area_media_ha": g.Area_Colhida_ha.mean().round(0),
        "area_ultimo_ano_ha": g.Area_Colhida_ha.last(),
        "safras_repetidas": g.Rendimento_kg_ha.apply(lambda s: int(s.diff().eq(0).sum())),
    }).reset_index()
    resumo["serie_completa"] = resumo.safras_com_dado == anos
    canefora = bruta[(bruta.Ano >= 2013)].pivot_table(index="codigo", columns="Produto", values="Producao_t",
                                                       aggfunc="sum")
    if {"total", "arabica"} <= set(canefora.columns):
        resumo = resumo.merge(((1 - canefora.arabica / canefora.total) * 100).round(1)
                              .rename("pct_nao_arabica_2013_em_diante").reset_index(), on="codigo", how="left")
    resumo = resumo.sort_values("area_media_ha", ascending=False)
    resumo.to_csv(PASTA / "producao_resumo_municipios.csv", index=False)

    print(f"Salvo: {ARQ_PRODUCAO} ({len(final)} linhas, safras {SAFRA_INICIO}-{fim})")
    print(f"{int(resumo.serie_completa.sum())} de {len(mun)} municípios com a série completa; "
          f"{int((resumo.serie_completa & (resumo.area_media_ha >= 1000)).sum())} deles com 1.000 ha ou mais de café")


if __name__ == "__main__":
    main()
