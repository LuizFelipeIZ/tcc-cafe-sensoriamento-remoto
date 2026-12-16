# Post do LinkedIn

Anexar `carrossel_linkedin.pdf` como documento (carrossel). Título sugerido do documento:
"Clima, satélite e a safra de café: o que 35 anos de dados públicos dizem"

Texto para colar (o LinkedIn não lê markdown; o texto abaixo já está pronto):

---

A safra de café de 2022 começou a ser decidida no inverno de 2021.

Quem trabalha com café sabe: a geada de julho, a chuva que falta na florada de setembro, o calor no enchimento dos grãos. O clima que forma a produtividade acontece meses antes da colheita, e cada vez com mais eventos fora do padrão.

No meu TCC em Engenharia Agronômica (IFSULDEMINAS, Campus Muzambinho), fiz uma pergunta simples: dá para usar dados públicos de clima e de satélite para estimar e antecipar a produtividade do café arábica no Sul de Minas?

Por que isso importa? Porque errar a estimativa da safra é errar para onde o recurso vai. Crédito e custeio, seguro rural, planejamento das cooperativas, assistência técnica: num cenário de mudanças climáticas, com recurso limitado, a pergunta deixa de ser "vai faltar café?" e passa a ser "onde, quando e quanto vai faltar?".

O que foi feito:
🌱 35 safras (1989 a 2023) em 10 municípios da microrregião de São Sebastião do Paraíso, MG
🌦️ Clima do ERA5-Land separado por fase do cafeeiro: inverno e florada do ano anterior e enchimento dos grãos, só sobre a área de café
🛰️ NDVI do Landsat 5, 7 e 8, apenas nos pixels de café do MapBiomas, com os sensores harmonizados
🌳 Random Forest em seis cenários, comparado à média das três safras anteriores, com validação rigorosa (inclusive deixando a safra inteira fora do treino)

O que encontrei:
📉 Os modelos erraram 27% menos que a média histórica (4,5 contra 6,3 sacas/ha) e acompanharam a queda depois das geadas de 1994 e 2021.
🌸 A florada do ano anterior foi a fase do clima que o modelo mais usou (44% da importância do clima), seguida do inverno (33%) e do enchimento (23%).
⚠️ Mas, sendo honesto: acrescentar clima e satélite não reduziu o erro além do que a tendência tecnológica e a bienalidade já explicavam. A hipótese foi rejeitada.

E isso, para mim, foi o resultado mais importante. O gargalo não foi o algoritmo, foi o dado: o IBGE repete o rendimento do ano anterior em 42 safras, tivemos só quatro eventos extremos em 35 anos, e a reanálise climática, com cerca de 11 km, suaviza a geada de baixada que o produtor conhece bem.

Se queremos usar modelagem para orientar a adaptação da cafeicultura ao clima, precisamos de levantamento de safra georreferenciado, de estações meteorológicas locais e de integração entre pesquisa, cooperativas, seguro e assistência técnica. O método está pronto e é replicável; o próximo passo é dado de melhor qualidade.

Todo o código, os dados e os resultados estão abertos no GitHub: github.com/LuizFelipeIZ/tcc-cafe-sensoriamento-remoto

Agradeço ao meu orientador, Prof. Allan Arantes Pereira, e à banca, Prof. Lucas Eduardo de Oliveira Aparecido e MSc. Eduarda Goulart, pelas contribuições.

Os infográficos estão no carrossel abaixo 👇 Quem trabalha com previsão de safra, seguro ou cooperativa: que dado faria mais diferença para vocês?

#Cafeicultura #Agronomia #MudançasClimáticas #SensoriamentoRemoto #AgriculturaDeDados #CaféArábica #SulDeMinas #MachineLearning #IFSULDEMINAS
