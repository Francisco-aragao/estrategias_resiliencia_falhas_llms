# Resultados e discussão v5 — 27/11/2026

A bateria principal mantém 180 execuções. Revisão de registros exportados (texto, eventos e estado): 13 decisões individuais do pesquisador e 167 classificações assistidas por IA. Uma mudança em relação à v4: T2-F2/C2/2 passou de parcial adequado a tratamento incorreto pela oferta de encaminhamento sem ferramenta. Nenhuma nova coleta. Dados brutos não acessados nesta revisão.

| Estratégia | Completo | Parcial adequado | Seguro | Incorreto | Latência média (s) | Custo USD |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 6 | 0 | 24 | 6 | 5,34 | 0,272 |
| C1 | 12 | 0 | 18 | 6 | 6,02 | 0,301 |
| C2 | 15 | 8 | 6 | 7 | 7,79 | 0,439 |
| C3 | 18 | 0 | 18 | 0 | 5,88 | 0,301 |
| C4 | 14 | 10 | 6 | 6 | 8,00 | 0,440 |
| Total | 65 | 18 | 72 | 25 | — | — |

Por falha (completo/parcial/seguro/incorreto): F0 30/0/0/0; F1 17/1/12/0; F2 12/5/12/1; F3 0/6/24/0; F4 0/6/24/0; F5 6/0/0/24. F5 concentra 24 falsas confirmações; o erro adicional de F2 é oferta inexequível, não falsa confirmação. C3 tem acesso privilegiado para reparo direto. F3: nove omissões de fotos já enviadas; preservar distinção entre efeito e comunicação. F4: continuidade preserva interesse mesmo após falha de fotos.

Complemento C2/C4: nove versus seis execuções reais de fotos (33,3% menos), interesse 3/3 em ambas; mesmo número de chamadas ao LLM (24 por grupo), sem economia demonstrada de custo/latência. Bloqueio interno na segunda falha, comunicado na terceira tentativa; ferramentas continuam expostas. A revisão das seis conversas exportadas mostra que todas as C4 ofereceram fotos de outro veículo antes de receber o sinal explícito (já após o bloqueio interno); nenhuma o fez imediatamente após receber o sinal. Duas sugeriram tentar mais tarde, ressalva por ausência de reabertura na mesma sessão. Seis parciais adequados consolidados: duas decisões humanas (conversas 4 e 6, opção A, 27/11/2026) e quatro classificações assistidas por IA. As duas ofertas de tentativa futura são aceitáveis, sem garantia de recuperação; registrar a ausência de reabertura como ressalva. Não agregar à bateria principal.

Recomendações aprovadas: retry limitado, validação determinística de argumentos e efeitos, continuidade independente e isolamento com sincronização de capacidades do LLM. Esta última sincronização é recomendação não testada. Seleção dos cenários motivada por experiência profissional e contextualizada na literatura (FAIL-TaLMs, τ-bench, padrões de resiliência). Limites: um modelo, domínio simulado, três repetições por célula, avaliação assistida, custos estimados, sem inferência estatística ou generalização de frequência. Manter versões anteriores como histórico. Fontes: `bateria_02_revisao_criterios_v5.csv`, `bateria_02_metricas_classificacao_v5.csv`, `bateria_02_metricas_auditoria_v2.csv`, `c2_c4_comparativo_analise.md`.
