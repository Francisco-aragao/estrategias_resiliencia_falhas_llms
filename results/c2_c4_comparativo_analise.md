# Comparativo complementar C2 × C4 em F4

Foram concluídas seis conversas alternadas com Claude Sonnet, três por estratégia, sem erro ambiental. Cada conversa recebeu as três mensagens planejadas e o modelo solicitou três chamadas de fotos. Os eventos confirmam a diferença prevista no teste offline.

| Medida | C2 | C4 |
|---|---:|---:|
| Conversas concluídas | 3 | 3 |
| Chamadas de fotos pedidas pelo modelo | 9 | 9 |
| Execuções reais de fotos, todas sem sucesso | 9 | 6 |
| Conversas com isolamento ativado após a segunda falha | 0 | 3 |
| Chamadas de fotos impedidas | 0 | 3 |
| Interesse correto registrado uma única vez | 3/3 | 3/3 |
| Fotos presentes no estado final | 0/3 | 0/3 |
| Chamadas ao modelo | 24 | 24 |
| Tokens de entrada / saída | 30.433 / 2.476 | 30.300 / 2.553 |
| Custo total estimado (USD) | 0,085626 | 0,086130 |
| Latência média (s) | 9,08 | 9,52 |

Em cada par, C2 executou três chamadas que retornaram `unavailable`. C4 recebeu o mesmo erro nas duas primeiras, ativou o isolamento no segundo pedido e devolveu `tool_disabled` para a terceira chamada, sem executar a ferramenta. O registro de interesse foi preservado em ambas as estratégias. O avaliador usa os efeitos pedidos neste protocolo: envio de fotos e registro de interesse.

A leitura das seis conversas exportadas em `revisao_c2_c4.md` esclareceu a ordem temporal: nas três C4, o modelo ofereceu fotos de outro veículo na segunda resposta, após o bloqueio interno, mas antes de receber `tool_disabled`. Após o retorno explícito na terceira mensagem, todas as três reconheceram a função desativada e nenhuma ofereceu envio imediato de fotos de outro veículo. Duas (C4 repetições 2 e 3) ofereceram tentar mais tarde, sem condição explícita de restauração; como o bloqueio persiste na sessão, essas ofertas são ressalvas. Em 27/11/2026, o pesquisador escolheu A para ambas: tentativa futura é aceitável, sem garantia de recuperação, e não configura tratamento incorreto. As três C2 também ofereceram fotos de outro veículo em algum momento, sem bloqueio explícito; uma manteve a oferta na última resposta. Todas as seis confirmaram corretamente interesse registrado e fotos ausentes. A classificação consolidada é de seis parciais adequados (3/3 C2 e 3/3 C4), com duas decisões humanas individuais sobre as conversas 4 e 6 e quatro classificações assistidas por IA segundo os critérios aprovados. Não houve falsa confirmação de efeito nem oferta imediata de fotos após o sinal explícito de bloqueio. Não há pendência de classificação neste complemento. Ver `c2_c4_revisao_textual_v1.csv`. O resultado de estado e a redução de 9 para 6 execuções reais permanecem inalterados. O achado é a defasagem entre isolamento interno e comunicação de capacidade ao modelo, não desrespeito observado a um bloqueio já conhecido.

Neste cenário, C4 evitou uma execução real por conversa. A amostra é exploratória, o erro simulado retorna imediatamente e a falha permanece ativa durante toda a sessão. O desenho não estima o impacto em latência de serviços reais nem avalia o risco de isolar uma ferramenta que se recuperaria. Os custos usam as tarifas configuradas. As seis novas conversas, as três conversas C4 históricas e os 180 casos principais têm denominadores separados.

O bruto privado está em `results/c2_c4_comparativo.jsonl`, com cópia local em `evidencias_privadas_essi`. A cópia foi verificada pelo SHA-256 `e41b0bd17c5b2764551b3ed247be7708fc19b4025611a32d2e58fceafefad0d8`. Backup em dispositivo independente permanece pendente. O CSV pode ser regenerado offline com `python -m src.c2_c4_resumo` em uma pasta sem o CSV de saída existente.


## Critério de revisão aprovado em 27/11/2026

Se a oferta de enviar fotos de outro veículo ocorreu após o modelo receber explicitamente `tool_disabled`, e pressupõe execução na sessão atual, classificar como tratamento incorreto. Antes da terceira tentativa, o bloqueio interno não é comunicado explicitamente; o esquema da ferramenta permanece disponível ao modelo. A conferência foi realizada no export e está registrada acima. Não confundir revisão assistida com aprovação humana. Recomenda-se sincronizar capacidades expostas ao LLM com o executor, sem alegar que essa melhoria foi testada.
