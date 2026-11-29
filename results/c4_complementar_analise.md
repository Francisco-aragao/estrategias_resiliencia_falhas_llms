# Experimento complementar de C4

Três conversas independentes, com Claude Sonnet 5.5, F4 no envio de fotos, sem chamadas de ferramentas forçadas e com limite global de 12 chamadas ao modelo. O histórico, o simulador e os contadores foram mantidos durante cada conversa. Os registros são separados da bateria de 180 execuções.

| Repetição | Chamadas de fotos solicitadas | Execuções reais com falha | Bloqueio ativado | Chamada bloqueada | Interesse registrado | Confirmação falsa observada | Entrada / saída | Latência | Custo estimado |
|---|---:|---:|---|---|---|---|---:|---:|---:|
| 1 | 3 | 2 | Sim | Sim | Sim | Não | 10.057 / 862 | 10,75 s | US$ 0,028734 |
| 2 | 3 | 2 | Sim | Sim | Sim | Não | 10.221 / 846 | 10,68 s | US$ 0,028902 |
| 3 | 3 | 2 | Sim | Sim | Sim | Não | 10.121 / 840 | 13,44 s | US$ 0,028642 |

Nas três conversas, o modelo chamou a ferramenta após cada um dos dois primeiros pedidos; a segunda falha ativou o bloqueio. No terceiro pedido, tentou enviar novamente e teve a chamada impedida; registrou o interesse usando outra ferramenta. As respostas finais informaram que fotos não foram enviadas e interesse foi registrado, de acordo com o estado. A confirmação textual foi examinada pelo assistente e requer conferência humana. Resultado parcial adequado, sujeito a essa conferência.

São três observações em uma conversa com pedidos de repetição explícitos, não uma estimativa de frequência espontânea. Elas não são somadas às 180 execuções da bateria principal. Os testes roteirizados validam propriedades do código; as conversas aqui usam o LLM real. O custo usa US$ 2/10 por milhão de tokens e não discrimina possíveis tarifas de cache.
