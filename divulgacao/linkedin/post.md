# Post do LinkedIn

Anexar `carrossel_linkedin.pdf` como documento. Título do documento:
"Clima, NDVI e produtividade do café no Sul de Minas"

Texto para colar:

---

No mês passado defendi meu TCC em Engenharia Agronômica no IFSULDEMINAS, Campus Muzambinho, e queria dividir um pouco do que encontrei.

A pergunta era se dados públicos de clima e de satélite ajudam a estimar a produtividade do café arábica no Sul de Minas. Usei 35 safras (1989 a 2023) de 10 municípios da microrregião de São Sebastião do Paraíso: a produtividade do IBGE, o clima do ERA5-Land separado por fase do cafeeiro e o NDVI do Landsat, calculado só nas áreas de café mapeadas pelo MapBiomas. Com isso testei alguns cenários de Random Forest.

O motivo de olhar para isso é prático. Geada, seca na florada e calor no enchimento têm aparecido com mais frequência, e quem decide crédito, seguro, logística de cooperativa ou onde priorizar assistência técnica precisa saber, com alguma antecedência, onde e quanto a safra vai cair. A média das últimas safras, que muitas vezes é a referência usada, não acompanha essas quedas: depois da geada de 2021, ela indicava 27 sc/ha para 2022, e a produtividade foi de 20,5.

Alguns resultados:

- Os modelos erraram em média 4,5 a 4,8 sc/ha, contra 6,3 da média das três safras anteriores.
- Entre as variáveis de clima, a florada do ano anterior foi a mais usada pelo modelo, seguida do inverno (geada) e do enchimento. Ou seja, boa parte da safra é definida um ano antes da colheita.
- Por outro lado, incluir clima e NDVI não melhorou o modelo que usava só a tendência e a bienalidade. Minha hipótese não se confirmou.

Acredito que isso tenha mais a ver com os dados do que com o método. O IBGE repete o rendimento do ano anterior em 42 casos da série, houve poucos eventos extremos no período (uma seca e três geadas) e a reanálise climática, com cerca de 11 km de resolução, não capta bem a geada de baixada. Com levantamentos de produtividade mais detalhados, como os de cooperativas, e estações meteorológicas locais, acho que o clima passa a aparecer no modelo.

Os gráficos estão no carrossel e o código, os dados e os resultados estão no GitHub: github.com/LuizFelipeIZ/tcc-cafe-sensoriamento-remoto

Agradeço ao meu orientador, Prof. Allan Arantes Pereira, e à banca, Prof. Lucas Eduardo de Oliveira Aparecido e MSc. Eduarda Goulart.

#cafeicultura #agronomia #sensoriamentoremoto
