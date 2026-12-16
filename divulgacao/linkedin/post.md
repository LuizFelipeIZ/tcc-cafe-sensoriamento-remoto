# Post do LinkedIn

Anexar `carrossel_linkedin.pdf` como documento, ou as imagens `lamina_01.jpg` a `lamina_03.jpg`. Título do documento:
"Clima e produtividade do café no Sul de Minas"

Texto para colar:

---

Em julho de 2021, a geada atingiu os cafezais do Sul de Minas. A produtividade da safra seguinte caiu cerca de 25% em relação à média das três anteriores nos municípios que estudei no meu TCC. Em 2020, a florada já tinha passado pela primavera mais seca dos 35 anos analisados.

Esses eventos não são novidade para quem vive do café, mas a sensação no campo é de que eles vêm ficando mais frequentes e mais difíceis de prever. E isso muda uma coisa importante: a média das últimas safras, que ainda é a referência para muita decisão, deixa de ser um bom guia. Depois da geada, ela indicava 27 sacas por hectare para 2022. A produtividade foi de 20,5.

Essa diferença não fica só na lavoura. É ela que define se o crédito de custeio vai ser suficiente, se o seguro vai cobrir a perda, quanto café a cooperativa vai receber e onde a assistência técnica deveria estar primeiro. Estimar bem a safra, e com antecedência, é uma forma de direcionar recurso para onde ele vai fazer falta.

No TCC (Engenharia Agronômica, IFSULDEMINAS Muzambinho), tentei fazer isso com dados públicos: produtividade do IBGE, clima por fase do cafeeiro e imagens de satélite das lavouras, em 10 municípios ao longo de 35 safras, usando Random Forest. Entre as variáveis de clima, as que o modelo mais usou foram as da florada e do inverno do ano anterior, o que bate com o que a agronomia já indica. Ou seja, existe uma janela de meses entre o evento e a colheita em que daria para agir.

Mas o resultado também mostrou o limite desses modelos. Quando já conhecia a produtividade dos municípios vizinhos, o modelo acertou a queda de 2022. Tentando prever antes da colheita, só com as safras passadas, ficou perto da média histórica. Em 35 anos houve poucas geadas e secas fortes, e o modelo não tem exemplos suficientes para aprender o tamanho do dano. Some-se a isso dados de produtividade que, em vários anos, só repetem o valor anterior, e um clima de reanálise com resolução de 11 km, que não enxerga a geada de baixada.

Fico com duas reflexões. A primeira é que modelo não substitui dado bom: sem levantamento de produtividade confiável e sem estações meteorológicas nas regiões produtoras, qualquer algoritmo vai ter dificuldade justamente nos anos que mais importam. A segunda é que, se os eventos extremos aumentarem, o passado vai explicar cada vez menos o futuro, e é preciso pensar em monitoramento contínuo das lavouras, e não só em previsões feitas a partir do histórico.

O código e os dados estão abertos no GitHub, para quem quiser replicar em outra região: github.com/LuizFelipeIZ/tcc-cafe-sensoriamento-remoto

Agradeço ao meu orientador, Prof. Allan Arantes Pereira, e à banca, Prof. Lucas Eduardo de Oliveira Aparecido e MSc. Eduarda Goulart.

#cafeicultura #agronomia #mudançasclimáticas
