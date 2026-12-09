# Sul/Sudoeste de Minas: o que a análise regional mostra

Rodada de 08/12/2026 (Colab), com a busca de hiperparâmetros completa. Base: **3.330 município-safras**, **90 municípios** (série da PAM com 30 safras ou mais e 500 ha ou mais de café), safras **1989-2025**. É 9,5 vezes a base do TCC (350 = 10 × 35). Números completos em [`RELATORIO_REGIONAL.md`](RELATORIO_REGIONAL.md).

## 1. A coleta regional reproduz a do TCC

Nos 10 municípios em comum ([`conferencia_com_tcc.csv`](conferencia_com_tcc.csv)):

| Grupo | Correlação | Diferença média | Leitura |
|---|---|---|---|
| Clima (6 janelas + enchimento) | 0,999 a 1,000 | ≤ 0,02 °C e ≤ 1,2 mm | mesmo dado: a média ponderada em 1 km equivale ao polígono vetorizado |
| NDVI e EVI por sensor | 0,995 a 1,000 | ≤ 0,002 | mesmo dado, apesar da malha do IBGE no lugar do GAUL |
| PAM | 1,000 | 0 | idêntica |
| Balanço hídrico | 0,82 a 0,97 | DEF_Florada 4 mm menor | esperado: área de café no ERA5-Land × ponto da sede no Open-Meteo |
| `N_imagens` | 0,81 | +118 | só metadado: o r4 conta as cenas da região inteira, não do município; não entra no modelo |

O clima de 2025 vem incompleto (o ERA5-Land tem atraso de alguns meses), mas isso só afetaria a safra de 2026, que não está na base.

## 2. Com mais municípios, o clima passa a ajudar

| Cenário | TCC, K-Fold | Região, K-Fold | Região, safra fora |
|---|---|---|---|
| Persistência M(t) | 6,26 | 5,76 | 5,76 |
| C1 controles | 4,54 | 5,02 | 6,20 |
| C2 + clima | 4,71 | **4,78** | **5,83** |
| C3 + NDVI | 4,76 | 4,94 | 6,05 |
| C4 + clima + NDVI | 4,69 | 4,77 | 5,82 |
| C5 + intensidade de evento (NDVI) | — | 4,75 | 5,83 |

MAE em sacas/ha.

- **No TCC, o clima não melhorava o C1** (4,54 → 4,71; p = 0,35). **Na região, melhora:** −0,24 sc/ha no K-Fold, menor erro em 30 de 37 safras, p ajustado por Holm < 0,001. Com 10 municípios, as árvores não tinham exemplos suficientes para separar o efeito do clima do ruído; com 90, têm.
- **Com a safra inteira fora, o ganho é maior em sacas (−0,37), mas não é significativo por safra** (22 de 37 safras; p = 0,11, Holm = 1). O clima ajuda bem a distinguir municípios dentro de uma safra conhecida; para uma safra nova, o ganho existe, mas ainda não é seguro com 37 safras.
- O C1 regional erra mais do que o do TCC (5,02 × 4,54). É esperado: são municípios mais heterogêneos, com bienalidade e tendência diferentes.

## 3. O índice de vegetação continua sem acrescentar ao clima, e o EVI empata com o NDVI

- **Sozinho, o índice ajuda pouco:** C3 × C1, −0,08 sc/ha no K-Fold (Holm 0,51) e −0,15 com a safra fora (p = 0,11).
- **Somado ao clima, não acrescenta nada:** C4 × C2, −0,01 sc/ha (p ≥ 0,44).
- **NDVI × EVI:** diferenças de no máximo 0,05 sc/ha em todos os cenários, nenhuma significativa. Com a safra fora, o NDVI fica levemente à frente.

É a conclusão do TCC confirmada numa base 9,5 vezes maior. O EVI satura menos e calibra melhor entre sensores (R² do L7→L8 no vigor: 0,60 no EVI × 0,37 no NDVI), mas isso não vira ganho de previsão. Nas lavouras adultas, o índice anual mede um dossel que muda pouco de um ano para o outro, enquanto a produtividade oscila com a bienalidade e o clima.

## 4. Os índices de intensidade de evento não melhoram o modelo, e as safras de evento continuam o ponto fraco

- C2E × C2 e C5 × C4: diferenças de −0,03 a +0,08 sc/ha, nenhuma significativa.
- **Nas safras de evento (1995, 2001, 2014, 2015 e 2022), com a safra fora, todos os modelos com clima erram mais do que o C1:** 5,9 a 6,3 sc/ha contra 5,36. O modelo aprende a relação clima-produtividade nos anos normais, e ela não vale nos anos extremos. Na média de todas as safras o clima ajuda; justamente nas safras que mais importam para o previsor, atrapalha.

É o resultado mais importante para o objetivo final: um Random Forest com variáveis climáticas agregadas por janela não basta para prever a quebra em ano de intempérie.

## 5. Intensidade × quebra entre municípios: sinal fraco e, nas geadas, invertido

Spearman entre o índice de intensidade e a quebra relativa Y(t)/M(t) − 1, entre os 90 municípios de cada safra de evento:

- **Seca de 2014, safra 2015:** municípios com mais déficit hídrico tiveram mais quebra (DEF na expansão dos grãos, rho = −0,28, p = 0,007; DEF na florada, −0,26, p = 0,015). É o sinal esperado.
- **Geada de 1994, safra 1995:** nenhuma relação (|rho| < 0,05), apesar de uma quebra média de 20%.
- **Geada de 2021, safra 2022:** relação **invertida**. Os municípios com mínima mais baixa tiveram **menos** quebra (Tmin, rho = −0,35, p = 0,0007; graus-dia de geada, rho = +0,24).

Possíveis causas, a testar antes de concluir qualquer coisa sobre o efeito da geada:

1. **Escala:** a geada é um fenômeno de relevo (baixadas e faces de encosta), e o ERA5-Land, com ~9 km, suaviza exatamente essa variação. A mínima da célula não é a mínima da lavoura.
2. **Medida de dano:** Y(t)/M(t) mistura o evento com a fase do ciclo bienal. Um município que vinha de safra baixa em 2021 tende a subir em 2022 com ou sem geada. A nova medida `residuo_C1` (abaixo) corrige isso.
3. **Altitude como confundidor:** os municípios mais frios são os mais altos, com outras cultivares, manejo e produtividade. Falta a altitude como controle.
4. **A PAM** é uma estimativa municipal, com revisões e valores repetidos; o dano real pode não aparecer nela no ano certo.

## 6. Próximos passos

1. **Rodar só a análise de intensidade com a nova medida de dano**, o resíduo do C1 com a safra fora (leva segundos; os modelos não rodam de novo). No Colab, com o repositório atualizado:

       !git pull
       !python etapa1_coleta/sul_de_minas/r6_analise_regional.py --so-intensidade

   Precisa dos arquivos `base_modelagem_regional.csv` e `r6_previsoes.csv` da rodada anterior, que ficam na sessão do Colab. Se a sessão reiniciou, rode o r6 completo de novo.
2. **Altitude** (SRTM, média da área de café) como controle e como modificador do efeito da geada.
3. **Temperatura mais fina para geada:** temperatura de superfície noturna do MODIS (1 km, desde 2000) ou estações do INMET, no lugar da mínima do ERA5-Land.
4. **Validação espacial:** microrregião inteira fora, para saber se o modelo serve para municípios que não viu.
5. **Previsor de intempéries:** como as variáveis agregadas não capturam o dano, o próximo modelo deve prever o **resíduo do C1** (a quebra que o histórico não explica), treinado com mais peso nas safras de evento e com intervalos calibrados.
