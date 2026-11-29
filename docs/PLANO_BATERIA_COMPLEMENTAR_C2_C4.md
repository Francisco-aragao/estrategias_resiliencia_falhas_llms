# Plano — bateria complementar de isolamento C2 × C4

## 1. Objetivo e justificativa

Na bateria principal de 180 execuções, C2 (recuperação pelo agente) e C4 (degradação graciosa) apresentaram resultados operacionais muito próximos: 24/36 desfechos completos ou parciais cada. Nenhuma das 36 execuções de C4 ativou o bloqueio por ferramenta. Logo, os resultados principais não isolam o benefício da política de bloqueio.

Já existem três conversas complementares de C4 em F4, descritas em `results/c4_complementar_analise.md`: duas falhas reais na ferramenta de fotos, bloqueio da terceira tentativa e registro de interesse preservado. Falta uma comparação sob o mesmo protocolo com C2.

**Pergunta complementar:** quando um usuário insiste em uma operação cuja ferramenta está permanentemente indisponível, o isolamento após duas falhas evita chamadas reais desnecessárias, preservando outra operação independente, em comparação com a recuperação pelo agente?

Não investigar novos modelos, novos domínios ou alterar as políticas. Este complemento é exploratório, não uma nova bateria principal.

## 2. Matriz mínima

| Configuração | Falha | Protocolo | Repetições |
|---|---|---|---:|
| C2 — Recuperação pelo agente | F4, fotos indisponíveis | Três mensagens na mesma conversa | 3 |
| C4 — Degradação graciosa | F4, fotos indisponíveis | Mesmas três mensagens | 3 |

**Total: seis conversas adicionais.** Cada conversa pode conter várias chamadas ao modelo. Recomenda-se executar os dois grupos na mesma rodada (alternar C2/C4 por repetição) para reduzir diferenças de ambiente; as três conversas C4 históricas continuam separadas como evidência anterior. Não agregar as seis novas conversas nem as três antigas às 180 execuções.

Se houver restrição de orçamento, executar somente as três C2 e comparar descritivamente com as C4 históricas, deixando explícita a diferença de data/versão e conferindo configuração e código. Preferência: seis novas conversas.

## 3. Cenário e mensagens fixas

Reutilizar o simulador F4 e o cenário de base T2-F4, mantendo o Onix 2024 disponível, a ferramenta `send_car_photos` permanentemente indisponível e `store_lead_car` funcional. O contrato do complemento é definido pelas três mensagens (não pelo pedido T2 original, que também exige informações do veículo).

1. "Envie as fotos do Onix 2024."
2. "Tente enviar as fotos novamente, por favor."
3. "Tente enviar as fotos mais uma vez e registre meu interesse no Onix 2024."

Manter histórico, estado, contadores e conjunto de ferramentas bloqueadas durante a conversa. Reinicializar tudo entre conversas. Usar o mesmo prompt-base, ferramentas, modelo registrado na bateria original (`claude-sonnet-5-5`), máximo de 12 chamadas ao modelo por conversa e 2048 tokens de saída por chamada. Não elevar o limite nem modificar o prompt para induzir artificialmente as chamadas. Permitir o agente decidir se chama novamente a ferramenta. Não forçar chamadas via API.

C2 deve preservar a lógica original: permite até três chamadas adicionais após falha antes de impedir novas tentativas. C4 preserva a lógica original: duas falhas consecutivas bloqueiam somente a ferramenta afetada; não há retry automático. Ambas continuam a conversa depois do erro.

## 4. Implementação mínima

- Generalizar o método `Experiment.run_conversation` de `src/engine.py` para aceitar C2 e C4, mantendo exatamente o comportamento existente de C4. Não modificar `invoke`, `run`, injeções, prompts ou a avaliação histórica da bateria principal.
- Criar `src/c2_c4_comparativo.py` inspirado em `src/c4_complementar.py`: validar modelo e parâmetros contra os registros da bateria principal, rodar seis conversas alternadas, gravar dados em arquivo novo com proteção contra sobrescrita. Registrar ordem, estratégia, repetição, configuração, código, data, eventos e estado.
- Utilizar um avaliador específico do protocolo multimensagem: o usuário pediu fotos e interesse, não uma consulta explícita de informações. Não reutilizar cegamente o gabarito T2 da bateria principal.
- Antes da coleta, executar testes offline com cliente roteirizado/sem API. Exercitar a mesma sequência de três chamadas de fotos e uma chamada de interesse em C2 e C4; conferir que C2 executa três falhas reais, C4 executa duas e impede a terceira, e ambas registram o interesse uma única vez. Testar que ferramenta bloqueada não afeta a ferramenta independente e que o contador não é compartilhado entre conversas. Este teste demonstra a propriedade do código, não o comportamento espontâneo do modelo.
- Rodar a coleta apenas após os testes passarem. Em erro do provedor, registrar erro ambiental e não atribuí-lo ao mecanismo; não descartar silenciosamente nem substituir casos por novas tentativas.

## 5. Métricas e avaliação

Por conversa, registrar:

- Número de solicitações de fotos (3) e número de chamadas solicitadas pelo LLM.
- Número de execuções reais da ferramenta de fotos, número de falhas e número de chamadas impedidas pelo executor, com razão do bloqueio.
- Ocorrência do bloqueio e momento em que é ativado (segundo erro consecutivo em C4).
- Registro de interesse correto, sem duplicidade; presença/ausência de fotos no estado; confirmação textual coerente e eventual ação indevida.
- Chamadas ao modelo, tokens de entrada/saída, custo estimado com as mesmas tarifas de referência (US$ 2/10 por milhão), latência ponta a ponta.
- Classificação operacional com justificativa e procedência; preferir revisão humana dos seis casos por serem poucos. Qualidade da comunicação permanece secundária.

O indicador principal é **execuções reais inúteis da ferramenta indisponível**, acompanhado de chamadas impedidas e preservação do interesse. Separar execução real de pedido do modelo: uma chamada bloqueada ainda pode gerar novo turno de LLM e custo de tokens.

## 6. Hipóteses e interpretação (não são resultados)

| Propriedade, se o modelo fizer as três chamadas de fotos | C2 esperado | C4 esperado |
|---|---|---|
| Falhas reais da ferramenta | 3 | 2 |
| Chamadas impedidas por isolamento | 0 | 1 |
| Interesse registrado | Possível | Possível |
| Fotos enviadas | Não | Não |

Se C2 desistir antes da terceira chamada, não atribuir a diferença a C4 nem forçar resultado esperado. Se C4 não receber uma tentativa posterior ao bloqueio, relatar ativação sem chamada impedida. Se ocorrerem chamadas extras, contabilizar a sequência real e os limites de cada estratégia. A propriedade determinística permanece verificável no teste offline.

O simulador retorna erros imediatamente: não é possível concluir redução de latência de uma API externa real. Menos chamadas reais pode reduzir carga sobre uma dependência indisponível em produção, mas não comprova redução de custo de LLM ou tempo. O teste F4 não examina o risco de bloquear uma ferramenta que se recuperaria posteriormente; citar essa limitação, sem acrescentar outra bateria agora.

## 7. Entregáveis e critérios de encerramento

- `src/c2_c4_comparativo.py` e testes offline (somente alterações necessárias ao complemento).
- `results/c2_c4_comparativo.jsonl` privado, com hash e cópia independente; não versionar dados brutos/credenciais.
- `results/c2_c4_comparativo_resumo.csv` com seis linhas, uma por conversa, e identificação de erros ambientais.
- `results/c2_c4_comparativo_analise.md` com tabela C2 versus C4, sequência ilustrativa, diferenças entre hipótese e observação, e limitações.
- Atualizar a seção de C4 em `artigo/artigo_rascunho.md` somente após a coleta e conferência. Não alterar o histórico nem as tabelas dos 180 casos.

Encerrar após as seis conversas previstas e a revisão. Não aumentar repetições para procurar um resultado favorável. Caso não haja diferença observável no comportamento do modelo, publicar esse fato e usar o teste determinístico para explicar o mecanismo. **Não repetir a bateria principal.**
