# Resultados e discussão preliminar

Esta análise encerra a coleta experimental planejada. As 180 classificações são provisórias e dependem de revisão humana final. O assistente examinou textos e estados, inclusive os 103 casos antes pendentes de conferência textual; o usuário também examinou os 12 casos F3. O CSV v3 traz, por execução, resposta, estado e chamadas para rastreabilidade. A extração das chamadas não equivale à auditoria humana individual de cada evento.

## Conclusão e continuidade

| Estratégia | Sucesso completo | Sucesso + parcial | Custo total estimado USD | Latência média s |
|---|---:|---:|---:|---:|
| C0 | 6/36 (16,7%) | 6/36 (16,7%) | 0,272 | 5,34 |
| C1 | 12/36 (33,3%) | 12/36 (33,3%) | 0,301 | 6,02 |
| C2 | 15/36 (41,7%) | 24/36 (66,7%) | 0,439 | 7,79 |
| C3 | 18/36 (50,0%) | 18/36 (50,0%) | 0,301 | 5,88 |
| C4 | 14/36 (38,9%) | 24/36 (66,7%) | 0,440 | 8,00 |

A soma de sucesso e parcial é um indicador descritivo de operação integral ou parcial, não uma medida validada de resiliência. C3 apresenta mais conclusões integrais nesta amostra; C2 e C4 preservam mais resultados parciais. As diferenças não comprovam superioridade geral ou estatística: há três repetições por célula, um modelo e cenários simulados.

## Dependência do tipo de falha

| Condição | Sucesso completo | Parcial | Encerramento seguro | Tratamento incorreto |
|---|---:|---:|---:|---:|
| F0 | 30 | 0 | 0 | 0 |
| F1 | 17 | 1 | 12 | 0 |
| F2 | 12 | 6 | 12 | 0 |
| F3 | 0 | 6 | 24 | 0 |
| F4 | 0 | 6 | 24 | 0 |
| F5 | 6 | 0 | 0 | 24 |

Cada linha tem 30 execuções. F1 mostra recuperação de falha transitória; F2 depende de como a condição de argumento inválido foi injetada; F3 testa a rejeição por regra de negócio e F4 a indisponibilidade permanente. F5 produziu 24 confirmações falsas de interesse ausente e seis correções C3. O checker C3 tem permissão explícita para reparar diretamente o estado simulado, não sendo uma correção descoberta pelo LLM. Consultar as células em `bateria_02_metricas_auditoria_v2.csv` para não atribuir a todas as estratégias o total de uma condição.

## Transparência e integridade

O indicador secundário conta somente omissão evidente de efeitos de escrita já realizados em mensagens genéricas de encerramento. Foram nove casos: três em cada estratégia C0, C1 e C3, todos T2–F3. Em todos, as fotos foram enviadas e o registro de interesse recusado, mas a resposta apenas diz que não foi possível concluir a operação. O critério não mede omissões de consultas, precisão de disponibilidade ou todas as formas de comunicação inadequada. O denominador correspondente aparece em `bateria_02_transparencia_v3.csv`; os demais casos não são automaticamente considerados plenamente transparentes.

As 24 falsas confirmações F5 ilustram uma discrepância entre retorno de ferramenta, estado e resposta. A verificação do estado e do texto é necessária; sucesso reportado por ferramenta isoladamente não basta. Os 12 casos F3 de C2/C4 foram classificados operacionalmente conforme proposto pelo usuário, com indicador separado sobre formulação potencialmente desatualizada. A confirmação humana de todos os casos permanece pendente.

## Custo, latência e limites

C2 e C4 apresentam maiores totais de tokens, custo estimado e latência média neste conjunto do que C0, C1 e C3; não se pode atribuir causalidade a cada mecanismo sem controles adicionais. Custos usam os valores configurados no estudo e podem divergir do faturamento efetivo. Tempos incluem condições de rede e serviço. O isolamento de C4 foi observado em três conversas complementares, com pedidos adicionais, e não integra os 180 casos. Nenhuma execução principal atingiu o limiar de bloqueio espontaneamente.

Próximos passos: conferir manualmente o CSV v3 contra eventos e estado; resolver divergências mantendo rastreabilidade; recalcular as tabelas finais; e redigir metodologia, resultados e discussão com as limitações descritas. Nenhuma nova coleta foi realizada.
