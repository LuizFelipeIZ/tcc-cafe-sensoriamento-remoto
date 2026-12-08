"""
Parâmetros da coleta regional (Sul/Sudoeste de Minas) e funções comuns
=====================================================================

Tudo o que define a região e o período fica aqui, para que a mesma coleta
sirva para outra região (Cerrado Mineiro, Mogiana etc.) trocando só este
arquivo.

Diferenças em relação à coleta do TCC (etapa 1), todas intencionais:
  * municípios identificados pelo CÓDIGO do IBGE, com a Malha Municipal do
    IBGE (no TCC: nome no FAO/GAUL 2015, com limites um pouco diferentes);
  * clima DIÁRIO exportado (temperatura mínima, média e máxima e chuva), na
    média ponderada pela área de café; as janelas e o balanço hídrico são
    calculados localmente (r5), na área de café e não num ponto da sede;
  * NDVI e EVI extraídos juntos, com o Landsat 9 a partir de 2022;
  * exportação para o Google Drive (tarefas que rodam no servidor do Earth
    Engine), e não getInfo(), o que permite centenas de municípios.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Região
# ---------------------------------------------------------------------------
# Mesorregião geográfica do IBGE (divisão de 1989, ainda servida pela API de
# Localidades). 3110 = Sul/Sudoeste de Minas, 146 municípios. O script r1
# confere o nome devolvido pela API antes de seguir.
MESORREGIAO = 3110
NOME_ESPERADO = "Sul/Sudoeste de Minas"
NOME_CURTO = "sul_de_minas"          # prefixo de arquivos e pasta do Drive

# ---------------------------------------------------------------------------
# Período
# ---------------------------------------------------------------------------
# Safra t = colheita de maio a agosto do ano t. A safra de 1988 entra só para
# as defasagens, como no TCC. ANO_FIM pode passar de 2023 se a PAM já tiver o
# ano publicado (a PAM de um ano sai em setembro do ano seguinte); o r2
# informa o último ano disponível.
SAFRA_INICIO, SAFRA_FIM = 1988, 2025
# Clima: começa em julho de SAFRA_INICIO - 1 (inverno da safra seguinte e
# defasagens) e vai até agosto de SAFRA_FIM.
CLIMA_INICIO = f"{SAFRA_INICIO - 1}-01-01"
CLIMA_FIM = f"{SAFRA_FIM}-12-31"

# ---------------------------------------------------------------------------
# Earth Engine
# ---------------------------------------------------------------------------
MEU_PROJETO = "spatial-garage-267618"          # ID do projeto no Earth Engine
PASTA_DRIVE = f"gee_{NOME_CURTO}"              # pasta do Google Drive que recebe as exportações
# Opcional: a malha como asset do Earth Engine (mais rápido nas exportações).
# Se vazio, o GeoJSON baixado no r1 é enviado junto com cada tarefa.
ASSET_MUNICIPIOS = ""                          # ex.: "projects/<projeto>/assets/sul_de_minas_municipios"

MAPBIOMAS = ("projects/mapbiomas-public/assets/brazil/lulc/collection9/"
             "mapbiomas_collection90_integration_v1")
MAPBIOMAS_ULTIMO_ANO = 2023    # safras posteriores usam a máscara do último ano disponível
CLASSE_CAFE = 46
ANOS_ANCORA_CAFE = (2000, 2010, 2015, 2020, 2023)   # pegada de café do clima (igual ao TCC)
ESCALA_CLIMA_M = 1000          # escala da média ponderada pela área de café (ERA5-Land tem ~11 km)

# ---------------------------------------------------------------------------
# Pastas e arquivos
# ---------------------------------------------------------------------------
PASTA = RAIZ / "dados" / NOME_CURTO
PASTA_GEE = PASTA / "gee"                      # CSVs baixados do Google Drive (r3 e r4)
ARQ_MUNICIPIOS = PASTA / "municipios.csv"      # r1
ARQ_MALHA = RAIZ / "dados" / "limites" / f"{NOME_CURTO}_municipios.geojson"   # r1
ARQ_PRODUCAO = PASTA / f"producao_ibge_pam_{SAFRA_INICIO}_{SAFRA_FIM}.csv"   # r2
for _p in (PASTA, PASTA_GEE):
    _p.mkdir(parents=True, exist_ok=True)


def municipios_ee(ee):
    """FeatureCollection dos municípios (propriedades: codigo, nome), do asset ou do GeoJSON do r1."""
    if ASSET_MUNICIPIOS:
        return ee.FeatureCollection(ASSET_MUNICIPIOS).select(["codigo", "nome"])
    import json
    if not ARQ_MALHA.exists():
        raise SystemExit(f"Falta {ARQ_MALHA}. Rode antes: python etapa1_coleta/sul_de_minas/r1_municipios_e_malha.py")
    return ee.FeatureCollection(json.loads(ARQ_MALHA.read_text(encoding="utf-8")))


def iniciar_ee():
    """Inicializa o Earth Engine. No Colab, rode os scripts com %run (dentro do notebook):
    com !python o script vira outro processo, que não consegue abrir o login do Colab."""
    import ee
    try:
        ee.Initialize(project=MEU_PROJETO)
        return ee
    except Exception:
        pass
    try:
        from IPython import get_ipython
        dentro_do_notebook = get_ipython() is not None and getattr(get_ipython(), "kernel", None) is not None
    except ImportError:
        dentro_do_notebook = False
    if not dentro_do_notebook:
        raise SystemExit(
            "\n[Earth Engine sem login]\n"
            "No Colab, rode este script com %run (e não com !python), depois de autenticar no notebook:\n"
            "    import ee; ee.Authenticate(); ee.Initialize(project='" + MEU_PROJETO + "')\n"
            "    %run etapa1_coleta/sul_de_minas/<script>.py\n"
            "No seu computador: rode 'earthengine authenticate' uma vez no terminal.")
    ee.Authenticate()
    ee.Initialize(project=MEU_PROJETO)
    return ee
