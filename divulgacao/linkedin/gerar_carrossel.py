"""Gera o carrossel do post do LinkedIn (PNG 1080x1350 por lâmina + PDF).

Todos os números vêm de resultados/ e dados/processados/ deste repositório.
Uso: python divulgacao/linkedin/gerar_carrossel.py && node divulgacao/linkedin/renderizar.js
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = Path(__file__).resolve().parent

# ---------------------------------------------------------------- dados
base = pd.read_csv(RAIZ / "dados/processados/base_modelagem.csv")
serie = (base.groupby("Ano").Rendimento_kg_ha.mean() / 60).round(1)
t1 = pd.read_csv(RAIZ / "resultados/tabela1_cenarios.csv")
t1 = t1[t1.conjunto == "serie_completa"].set_index("cenario")
t3 = pd.read_csv(RAIZ / "resultados/tabela3_safras_de_evento.csv").set_index("Safra")
mun = pd.read_csv(RAIZ / "resultados/erro_por_municipio.csv")

MAE_M = t1.loc["Persistência histórica M(t)", "MAE"]
MAE = {k: t1.loc[k, "MAE"] for k in ["C1 Base", "C2 Base + clima", "C3 Base + NDVI", "C4 Completo"]}
MAE_FORA = t1.loc["C4 Completo, safra inteira fora", "MAE"]

# ---------------------------------------------------------------- paleta
CAFE = "#3B2418"
CREME = "#F6F0E6"
PAPEL = "#FFFBF5"
FOLHA = "#2F6B45"
OURO = "#C8902A"
ALERTA = "#B8432B"
CINZA = "#7A6E64"
GRADE = "#E4DACB"


def fmt(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


# ---------------------------------------------------------------- gráficos SVG
def svg_serie():
    W, H, ml, mr, mt, mb = 940, 560, 60, 20, 30, 50
    anos = list(serie.index)
    x = lambda a: ml + (a - anos[0]) / (anos[-1] - anos[0]) * (W - ml - mr)
    y = lambda v: mt + (1 - v / 40) * (H - mt - mb)
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    for v in range(0, 41, 10):
        out.append(f'<line x1="{ml}" x2="{W-mr}" y1="{y(v)}" y2="{y(v)}" stroke="{GRADE}" stroke-width="1"/>')
        out.append(f'<text x="{ml-12}" y="{y(v)+7}" text-anchor="end" class="ax">{v}</text>')
    for a in [1990, 2000, 2010, 2020]:
        out.append(f'<text x="{x(a)}" y="{H-14}" text-anchor="middle" class="ax">{a}</text>')
    # faixas dos eventos (safra seguinte ao evento)
    eventos = [(1995, "Geada\n1994", ALERTA), (2015, "Seca\n2014", OURO), (2022, "Geada\n2021", ALERTA)]
    for a, rot, cor in eventos:
        out.append(f'<rect x="{x(a)-11}" y="{mt}" width="22" height="{H-mt-mb}" fill="{cor}" opacity="0.13"/>')
    pts = " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v in serie.items())
    out.append(f'<polyline points="{pts}" fill="none" stroke="{CAFE}" stroke-width="4" stroke-linejoin="round"/>')
    for a, v in serie.items():
        out.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="4.5" fill="{CAFE}"/>')
    # quedas destacadas, com o texto em áreas livres do gráfico e uma linha-guia
    quedas = [(1994, 1995, "start", 1996.0, 6.5, "geada de julho de 1994"),
              (2020, 2021, "end", 2023.0, 15.0, "florada seca de 2020 + bienalidade")]
    for a0, a1, anc, tx, tv, causa in quedas:
        v0, v1 = serie[a0], serie[a1]
        q = abs((v1 - v0) / v0 * 100)
        out.append(f'<line x1="{x(a1):.1f}" y1="{y(v1):.1f}" x2="{x(a1):.1f}" y2="{y(tv)-26:.1f}" '
                   f'stroke="{ALERTA}" stroke-width="2" stroke-dasharray="4 4"/>')
        out.append(f'<circle cx="{x(a1):.1f}" cy="{y(v1):.1f}" r="9" fill="{ALERTA}"/>')
        linhas = [(f"{a0}→{a1}: −{q:.0f}%", "anot"), (f"{fmt(v0)} → {fmt(v1)} sc/ha", "anot2"), (causa, "anot2")]
        for k, (txt, cls) in enumerate(linhas):
            out.append(f'<text x="{x(tx):.1f}" y="{y(tv)+k*27:.1f}" text-anchor="{anc}" class="{cls}" fill="{ALERTA}">{txt}</text>')
    for a, rot, cor in eventos:
        l1, l2 = rot.split("\n")
        out.append(f'<text x="{x(a)}" y="{mt+22}" text-anchor="middle" class="ev" fill="{cor}">{l1}</text>')
        out.append(f'<text x="{x(a)}" y="{mt+44}" text-anchor="middle" class="ev" fill="{cor}">{l2}</text>')
    out.append("</svg>")
    return "".join(out)


def svg_mae():
    itens = [("Persistência\n(média das 3 safras anteriores)", MAE_M, CINZA),
             ("Cenário 1\ntendência + bienalidade", MAE["C1 Base"], FOLHA),
             ("Cenário 2\n+ clima", MAE["C2 Base + clima"], FOLHA),
             ("Cenário 3\n+ NDVI (satélite)", MAE["C3 Base + NDVI"], FOLHA),
             ("Cenário 4\n+ clima + NDVI", MAE["C4 Completo"], FOLHA)]
    W, rowh, ml = 940, 92, 330
    H = rowh * len(itens) + 10
    sx = lambda v: v / 7 * (W - ml - 110)
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    for i, (rot, v, cor) in enumerate(itens):
        y0 = i * rowh + 10
        l1, l2 = rot.split("\n")
        out.append(f'<text x="0" y="{y0+30}" class="lab">{l1}</text>')
        out.append(f'<text x="0" y="{y0+58}" class="lab2">{l2}</text>')
        out.append(f'<rect x="{ml}" y="{y0+8}" width="{sx(v):.1f}" height="56" rx="6" fill="{cor}"/>')
        out.append(f'<text x="{ml+sx(v)+14:.1f}" y="{y0+47}" class="val" fill="{cor}">{fmt(v,2)}</text>')
    out.append("</svg>")
    return "".join(out)


def svg_eventos():
    grupos = [(1995, "Safra 1995 · após a geada de 1994"), (2022, "Safra 2022 · após a geada de 2021")]
    series_ = [("Real (IBGE)", "Real", CAFE), ("Persistência", "Persistência", CINZA),
               ("Modelo só tendência + bienalidade", "C1", FOLHA), ("Modelo + NDVI", "C3", "#5E9B6E"),
               ("Modelo + clima + NDVI", "C4", OURO)]
    W, H, mt, mb = 940, 520, 20, 110
    y = lambda v: mt + (1 - v / 30) * (H - mt - mb)
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    for v in range(0, 31, 10):
        out.append(f'<line x1="0" x2="{W}" y1="{y(v)}" y2="{y(v)}" stroke="{GRADE}"/>')
    bw, gap = 72, 14
    for g, (ano, titulo) in enumerate(grupos):
        gx = 20 + g * 470
        for k, (_, col, cor) in enumerate(series_):
            v = t3.loc[ano, col]
            xx = gx + k * (bw + gap)
            out.append(f'<rect x="{xx}" y="{y(v):.1f}" width="{bw}" height="{y(0)-y(v):.1f}" rx="4" fill="{cor}"/>')
            out.append(f'<text x="{xx+bw/2}" y="{y(v)-10:.1f}" text-anchor="middle" class="valp" fill="{cor}">{fmt(v)}</text>')
        out.append(f'<text x="{gx}" y="{y(0)+42}" class="lab">{titulo}</text>')
    out.append("</svg>")
    leg = "".join(f'<span class="lg"><i style="background:{c}"></i>{n}</span>' for n, _, c in series_)
    return "".join(out), leg


def svg_municipios():
    m = mun.sort_values("reducao_pct", ascending=False)
    W, rowh, ml = 940, 40, 190
    H = rowh * len(m)
    sx = lambda v: (v + 10) / 62 * (W - ml - 90)
    x0 = ml + sx(0)
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    out.append(f'<line x1="{x0}" x2="{x0}" y1="0" y2="{H}" stroke="{CINZA}"/>')
    for i, r in enumerate(m.itertuples()):
        yy = i * rowh
        nome = r.Municipio.replace("Guaxupe", "Guaxupé").replace("Guaranesia", "Guaranésia").replace("Jacui", "Jacuí")
        cor = FOLHA if r.reducao_pct > 0 else ALERTA
        w = sx(r.reducao_pct) - sx(0)
        xr = x0 if w >= 0 else x0 + w
        out.append(f'<text x="0" y="{yy+27}" class="lab2">{nome}</text>')
        out.append(f'<rect x="{xr:.1f}" y="{yy+8}" width="{abs(w):.1f}" height="26" rx="4" fill="{cor}"/>')
        tx = x0 + w + (10 if w >= 0 else -10)
        anc = "start" if w >= 0 else "end"
        sinal = "−" if r.reducao_pct > 0 else "+"
        out.append(f'<text x="{tx:.1f}" y="{yy+28}" text-anchor="{anc}" class="valp" fill="{cor}">{sinal}{abs(r.reducao_pct):.0f}%</text>')
    out.append("</svg>")
    return "".join(out)


ev_svg, ev_leg = svg_eventos()
reducao = (1 - MAE["C1 Base"] / MAE_M) * 100

# ---------------------------------------------------------------- lâminas
RODAPE = "Luiz Felipe V. D. da Silva · TCC Engenharia Agronômica · IFSULDEMINAS Muzambinho"


def lamina(n, total, corpo, fundo=PAPEL, escuro=False):
    cls = "slide escuro" if escuro else "slide"
    return f"""<section class="{cls}" style="background:{fundo}">
{corpo}
<footer><span>{RODAPE}</span><span>{n}/{total}</span></footer>
</section>"""


laminas = []

laminas.append(f"""
<div class="kicker claro">Café · clima · dados públicos</div>
<h1 class="capa">A safra de café de 2022 começou a ser decidida no inverno de 2021.</h1>
<p class="sub claro">35 safras, 10 municípios do Sul de Minas, clima por fase do cafeeiro, imagens de satélite e Random Forest.<br><br>
O que os dados públicos conseguem (e o que ainda não conseguem) dizer sobre o café num clima que está mudando.</p>
<div class="selo">Microrregião de São Sebastião do Paraíso · MG · 1989–2023</div>
""")

laminas.append(f"""
<div class="kicker">O problema</div>
<h2>Uma safra pode perder um terço da produtividade de um ano para o outro.</h2>
<div class="card">{svg_serie()}
<div class="nota">Produtividade média dos 10 municípios, em sacas/ha (IBGE, PAM). Faixas: safras após geada (vermelho) e seca (dourado).</div></div>
<p class="txt">A queda vem da soma de <b>bienalidade</b> (alternância de carga), <b>clima</b> (geada, seca na florada) e <b>manejo</b>. Separar uma coisa da outra é o primeiro passo para saber onde agir.</p>
""")

laminas.append(f"""
<div class="kicker">Por que modelar</div>
<h2>Errar a estimativa da safra é errar para onde o recurso vai.</h2>
<div class="fluxo">
  <div class="origem">Eventos climáticos mais frequentes e intensos<br><small>geadas, secas na florada, calor no enchimento</small></div>
  <div class="seta">↓</div>
  <div class="origem verde">Estimativa antecipada e regional da safra<br><small>qual município, qual fase, quanto caiu</small></div>
  <div class="seta">↓</div>
  <div class="grade4">
    <div><b>Crédito e custeio</b><span>prazos e renegociação ajustados à perda real</span></div>
    <div><b>Seguro rural</b><span>preço do risco e indenização baseados em dado, não em média</span></div>
    <div><b>Cooperativas</b><span>armazenagem, logística e comercialização planejadas</span></div>
    <div><b>Assistência técnica</b><span>irrigação, cultivares e manejo onde o risco é maior</span></div>
  </div>
</div>
<p class="txt">Adaptação às mudanças climáticas passa por <b>priorizar</b>: com recurso limitado, a pergunta é onde e quando ele faz mais diferença.</p>
""")

laminas.append(f"""
<div class="kicker">Agronomia antes do algoritmo</div>
<h2>O clima que forma a safra acontece no ano anterior à colheita.</h2>
<div class="tl">
  <div class="fase" style="background:#E9EEF3"><em>jun–ago · ano anterior</em><b>Inverno</b><span>risco de geada, repouso e indução floral</span><strong>33%</strong></div>
  <div class="fase" style="background:#FBEFD8"><em>set–nov · ano anterior</em><b>Florada</b><span>chuva e temperatura definem o pegamento</span><strong>44%</strong></div>
  <div class="fase" style="background:#E3EFE4"><em>dez–abr</em><b>Enchimento</b><span>água e calor definem peso e qualidade do grão</span><strong>23%</strong></div>
  <div class="fase" style="background:#EFE6DA"><em>mai–jul</em><b>Colheita</b><span>a produtividade que o IBGE registra</span><strong>&nbsp;</strong></div>
</div>
<p class="txt">Percentuais: participação de cada fase na importância (MDI) das variáveis climáticas no Random Forest. A <b>florada do ano anterior</b> foi a fase que o modelo mais usou, estável nos 5 modelos da validação (41% a 51%).</p>
<p class="txt">Por isso a base foi montada no <b>ano agrícola</b>, com janelas defasadas, e não no ano civil.</p>
""")

laminas.append(f"""
<div class="kicker">Como foi feito</div>
<h2>Só dados públicos, abertos e reprodutíveis.</h2>
<div class="pipe">
  <div><b>IBGE · PAM</b><span>produtividade municipal, 1988–2023 · 350 observações</span></div>
  <div><b>ERA5-Land</b><span>chuva e temperatura mínima por fase, só sobre a área de café</span></div>
  <div><b>Landsat 5, 7 e 8 + MapBiomas</b><span>NDVI só nos pixels de café; sensores harmonizados (regressão RMA)</span></div>
</div>
<div class="seta">↓ Google Earth Engine + Python</div>
<div class="pipe um"><div class="verde"><b>Random Forest · 6 cenários</b><span>tendência + bienalidade · + clima · + NDVI · completo · previsores de seca e de geada</span></div></div>
<div class="seta">↓</div>
<div class="pipe um"><div><b>Validação rigorosa</b><span>validação cruzada aninhada, safra inteira fora do treino, janela expansiva (só o passado prevê o futuro) e teste por safra</span></div></div>
""")

laminas.append(f"""
<div class="kicker">Resultado 1</div>
<h2>O modelo errou {reducao:.0f}% menos que a média histórica.</h2>
<div class="card">{svg_mae()}
<div class="nota">Erro médio absoluto (MAE) em sacas/ha, 350 observações. Diferença contra a persistência significativa no teste por safra (p de 0,003 a 0,029).</div></div>
<div class="destaque">Em <b>9 de 10 municípios</b> o modelo completo errou menos que a média histórica: de −14% (Juruaia) a −51% (Guaxupé). Só em Monte Belo a média histórica foi melhor.</div>
<p class="txt">Mas atenção: os quatro cenários erram praticamente o mesmo. <b>Acrescentar clima e satélite não reduziu o erro</b> além da tendência tecnológica e da bienalidade.</p>
""")

laminas.append(f"""
<div class="kicker">Resultado 2 · eventos extremos</div>
<h2>Depois das geadas, os modelos chegaram perto da queda; a média histórica, não.</h2>
<div class="card">{ev_svg}<div class="leg">{ev_leg}</div>
<div class="nota">Média dos 10 municípios, sacas/ha. Em 2022 a produtividade caiu 6,8 sc/ha em relação às três safras anteriores.</div></div>
<p class="txt">Em 1995, o modelo com <b>NDVI</b> foi o que mais se aproximou da queda. Em 2022, todos acertaram quase o mesmo valor: o acerto veio dos municípios vizinhos da mesma safra, não das variáveis climáticas.</p>
""")

laminas.append(f"""
<div class="kicker">A lição honesta</div>
<h2>O gargalo não foi o algoritmo. Foi o dado.</h2>
<div class="lista">
  <div><strong>42</strong><span>safras em que o IBGE repete o rendimento do ano anterior, 83% delas entre 1991 e 2002</span></div>
  <div><strong>4</strong><span>eventos extremos em 35 anos (uma seca e três geadas): pouco para o modelo aprender o dano</span></div>
  <div><strong>~11 km</strong><span>resolução do ERA5-Land, que suaviza a temperatura mínima de uma geada de baixada</span></div>
  <div><strong>79–97%</strong><span>da variação do clima ocorre entre safras, não entre municípios vizinhos</span></div>
</div>
<p class="txt">Sem a safra no treino, o modelo completo errou {fmt(MAE_FORA,2)} sc/ha, perto da persistência ({fmt(MAE_M,2)}). Num teste exploratório sem os valores suspeitos do IBGE, o clima reduziu o erro de 6,68 para 5,97 sc/ha (ainda sem significância após a correção de Holm). <b>Dado melhor pode mudar a resposta.</b></p>
""")

laminas.append(f"""
<div class="kicker claro">Para onde ir</div>
<h2 class="claro">Num clima que muda, prever a safra é planejar a adaptação.</h2>
<div class="cta">
  <div>📍 Levantamento de safra <b>georreferenciado</b>, por talhão ou cooperativa</div>
  <div>🌡️ <b>Estações meteorológicas</b> locais para capturar geada e calor que a reanálise suaviza</div>
  <div>🤝 Integração entre pesquisa, cooperativas, seguro e assistência técnica</div>
  <div>🔁 Protocolo aberto: replicável em outras regiões cafeeiras</div>
</div>
<p class="sub claro">Código, dados e resultados no GitHub:<br><b class="url">github.com/LuizFelipeIZ/tcc-cafe-sensoriamento-remoto</b></p>
""")

TOTAL = len(laminas)
html_laminas = []
for i, c in enumerate(laminas, 1):
    escuro = i in (1, TOTAL)
    html_laminas.append(lamina(i, TOTAL, c, fundo=CAFE if escuro else PAPEL, escuro=escuro))

CSS = f"""
@page {{ size: 1080px 1350px; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Inter, sans-serif; color: {CAFE}; }}
.slide {{ width: 1080px; height: 1350px; padding: 80px 70px 0; position: relative; overflow: hidden; page-break-after: always; display: flex; flex-direction: column; gap: 30px; }}
.slide.escuro {{ color: {CREME}; }}
.kicker {{ font-size: 24px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: {FOLHA}; }}
.kicker.claro {{ color: {OURO}; }}
h1.capa {{ font-family: 'Inter Display', Inter; font-size: 86px; line-height: 1.04; font-weight: 800; letter-spacing: -0.02em; margin-top: 60px; }}
h2 {{ font-family: 'Inter Display', Inter; font-size: 56px; line-height: 1.1; font-weight: 800; letter-spacing: -0.015em; }}
h2.claro, .claro {{ color: {CREME}; }}
.sub {{ font-size: 34px; line-height: 1.4; }}
.sub.claro {{ color: #E8DCCB; }}
.url {{ font-size: 30px; white-space: nowrap; }}
.selo {{ margin-top: auto; margin-bottom: 120px; align-self: flex-start; border: 2px solid {OURO}; color: {OURO}; padding: 14px 24px; border-radius: 40px; font-size: 24px; font-weight: 600; }}
.txt {{ font-size: 29px; line-height: 1.45; }}
.card {{ background: #fff; border: 1px solid {GRADE}; border-radius: 20px; padding: 24px 30px 18px; display: flex; flex-direction: column; align-items: center; }}
.card svg {{ width: 100%; height: auto; }}
.nota {{ font-size: 20px; color: {CINZA}; padding: 8px 0 0; align-self: stretch; }}
.ax {{ font-size: 20px; fill: {CINZA}; }}
.ev {{ font-size: 19px; font-weight: 700; }}
.anot {{ font-size: 25px; font-weight: 800; }}
.anot2 {{ font-size: 20px; font-weight: 500; }}
.lab {{ font-size: 24px; font-weight: 700; fill: {CAFE}; }}
.lab2 {{ font-size: 21px; fill: {CINZA}; }}
.val {{ font-size: 32px; font-weight: 800; }}
.valp {{ font-size: 22px; font-weight: 800; }}
.leg {{ display: flex; flex-wrap: wrap; gap: 10px 22px; padding: 0; font-size: 20px; }}
.lg i {{ display: inline-block; width: 18px; height: 18px; border-radius: 4px; margin-right: 8px; vertical-align: -3px; }}
.destaque {{ background: #EEF5EF; border-left: 8px solid {FOLHA}; border-radius: 14px; padding: 20px 24px; font-size: 26px; line-height: 1.4; }}
.fluxo {{ display: flex; flex-direction: column; gap: 14px; }}
.origem {{ background: {ALERTA}; color: #fff; border-radius: 18px; padding: 24px 30px; font-size: 30px; font-weight: 700; text-align: center; }}
.origem.verde {{ background: {FOLHA}; }}
.origem small {{ display: block; font-size: 22px; font-weight: 500; opacity: .9; margin-top: 6px; }}
.seta {{ text-align: center; font-size: 34px; color: {CINZA}; font-weight: 700; }}
.grade4 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.grade4 div, .pipe div {{ background: #fff; border: 1px solid {GRADE}; border-left: 8px solid {OURO}; border-radius: 14px; padding: 20px 22px; }}
.grade4 b, .pipe b {{ display: block; font-size: 27px; margin-bottom: 6px; }}
.grade4 span, .pipe span {{ font-size: 22px; color: {CINZA}; line-height: 1.35; }}
.pipe {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }}
.pipe.um {{ grid-template-columns: 1fr; }}
.pipe div.verde {{ border-left-color: {FOLHA}; background: #EEF5EF; }}
.tl {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }}
.fase {{ border-radius: 16px; padding: 22px 18px; display: flex; flex-direction: column; gap: 10px; min-height: 360px; }}
.fase em {{ font-style: normal; font-size: 19px; color: {CINZA}; font-weight: 600; }}
.fase b {{ font-size: 32px; }}
.fase span {{ font-size: 21px; line-height: 1.35; }}
.fase strong {{ margin-top: auto; font-size: 64px; font-weight: 800; color: {FOLHA}; }}
.lista {{ display: flex; flex-direction: column; gap: 14px; }}
.lista div {{ display: flex; gap: 26px; align-items: center; background: #fff; border: 1px solid {GRADE}; border-radius: 16px; padding: 18px 26px; }}
.lista strong {{ font-size: 48px; font-weight: 800; color: {ALERTA}; min-width: 230px; white-space: nowrap; }}
.lista span {{ font-size: 25px; line-height: 1.35; }}
.cta {{ display: flex; flex-direction: column; gap: 18px; }}
.cta div {{ background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.18); border-radius: 16px; padding: 22px 26px; font-size: 29px; line-height: 1.35; color: {CREME}; }}
footer {{ position: absolute; left: 70px; right: 70px; bottom: 40px; display: flex; justify-content: space-between; font-size: 19px; color: {CINZA}; }}
.escuro footer {{ color: #B9A893; }}
"""

html = f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(html_laminas)}</body></html>"
(SAIDA / "carrossel.html").write_text(html, encoding="utf-8")

# ---------------------------------------------------------------- renderização
# As PNG e o PDF são gerados por renderizar.js (Playwright para Node):
#   node divulgacao/linkedin/renderizar.js
print(f"{TOTAL} lâminas escritas em {SAIDA / 'carrossel.html'}")
