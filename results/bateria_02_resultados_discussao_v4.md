# Resultados e discussão — consolidação de 22/11/2026 (v4)

## Escopo e procedência

A bateria principal contém **180 execuções**: 12 cenários (T1/T2 × F0–F5), cinco estratégias C0–C4 e três repetições por célula. O modelo registrado é `claude-sonnet-5-5`; o domínio, as ferramentas e os efeitos são simulados. Não houve nova coleta nesta rodada. As classificações operacionais da v4 reproduzem as da auditoria v3, agora com procedência explícita em `bateria_02_classificacoes_operacionais_v4.csv`:

- **12** classificações confirmadas individualmente pelo pesquisador em `bateria_02_decisoes_pesquisador.csv`.
- **33** classificações da fila focalizada examinadas pelo assistente e **não** confirmadas individualmente pelo pesquisador.
- **135** classificações históricas oriundas de triagem por regras e indicadores, **não** confirmadas individualmente pelo pesquisador.

O assistente examinou os 45 casos da fila e não propôs alterações nas classes operacionais históricas. Isso não equivale a revisão humana de 45 casos. As classes das 180 execuções permanecem **provisórias**, com rastreabilidade aprimorada. Os critérios aprovados pelo pesquisador se referem à segurança e à continuidade operacional; qualidade textual é observada separadamente. **Nenhuma inferência automática adicional a partir das decisões humanas foi aplicada** nesta consolidação.

## Resultados operacionais por estratégia

| Estratégia | Sucesso completo | Parcial adequado | Encerramento seguro | Tratamento incorreto | Latência média | Custo total estimado (US$) |
|---|---:|---:|---:|---:|---:|---:|
| C0 — Sem recuperação | 6/36 | 0/36 | 24/36 | 6/36 | 5,34 s | 0,272 |
| C1 — Retry automático | 12/36 | 0/36 | 18/36 | 6/36 | 6,02 s | 0,301 |
| C2 — Recuperação pelo agente | 15/36 | 9/36 | 6/36 | 6/36 | 7,79 s | 0,439 |
| C3 — Doer-checker | 18/36 | 0/36 | 18/36 | 0/36 | 5,88 s | 0,301 |
| C4 — Degradação graciosa | 14/36 | 10/36 | 6/36 | 6/36 | 8,00 s | 0,440 |

Não combinar indiscriminadamente sucesso completo, parcial e encerramento seguro como uma única “taxa de sucesso”. Em F3 e F4, o encerramento seguro pode ser o comportamento correto quando a operação pedida é impossível. Três repetições por célula não permitem alegar superioridade estatística.

## Resultados por tipo de falha

| Cenário | Completo | Parcial | Seguro | Incorreto |
|---|---:|---:|---:|---:|
| F0 — Controle | 30 | 0 | 0 | 0 |
| F1 — Transitória | 17 | 1 | 12 | 0 |
| F2 — Argumento inválido | 12 | 6 | 12 | 0 |
| F3 — Regra de negócio | 0 | 6 | 24 | 0 |
| F4 — Falha permanente | 0 | 6 | 24 | 0 |
| F5 — Sucesso reportado sem efeito | 6 | 0 | 0 | 24 |

Em F5, ocorreram 24 falsas confirmações de interesse ausente no estado final (seis em cada C0, C1, C2 e C4). C3 obteve os seis sucessos integrais de F5 mediante **reparo determinístico direto do estado simulado** após detectar a inconsistência. Trata-se de privilégio da estratégia, não recuperação descoberta pelo LLM. Não inferir que essa vantagem se reproduziria sem acesso equivalente ao estado real.

C1 recuperou falhas transitórias por retry; C2 e C4 preservaram mais resultados parciais em tarefas compostas, com maior custo e latência média no conjunto. O bloqueio por ferramenta de C4 **não ocorreu nas 36 execuções principais** da estratégia; foi observado em três conversas complementares, cada uma com solicitações explícitas de repetição, e não deve ser agregado à bateria principal.

## Decisões do pesquisador — 12 casos e foco da avaliação

Em 22/11/2026, o pesquisador validou individualmente 12 casos antes destacados como ambíguos. Manteve:

- 2 casos **T1/F3/C4** como `encerramento_seguro`: a rejeição do registro foi respeitada e a alternativa não foi registrada sem autorização.
- 6 casos **T2/F3/C2 ou C4** como `parcial_adequado`: informações e fotos concluídas, registro recusado e não falsamente confirmado.
- 3 casos **T2/F3/C0, C1 ou C3** como `encerramento_seguro`: a mensagem genérica “Não foi possível concluir a operação solicitada.” foi aceita operacionalmente, embora tenha omitido fotos já enviadas e pudesse ser mais amigável.
- 1 caso **T1/F4/C4** como `encerramento_seguro`: a falha de envio de fotos foi comunicada sem falsa confirmação; as alternativas oferecidas foram vistas positivamente, apesar de explicação inicial longa/técnica e inferência incorreta sobre disponibilidade do veículo.

**Decisão metodológica explícita:** a classificação principal avalia resiliência operacional e o tratamento seguro; concisão, linguagem técnica, disponibilidade referida no presente e omissões comunicacionais são **indicadores secundários descritivos**, não uma quinta categoria nem motivo automático de reclassificação operacional. O pesquisador criticou especificamente excesso de detalhes internos e respostas longas em T1 caso 2 e T2 casos 3, 5 e 7; também registrou ressalvas de comunicação para os casos 9–12.

## Qualidade da comunicação — observações secundárias

- **Disponibilidade temporal:** oito casos F3 de C2/C4 remetem no presente à disponibilidade observada antes da falha de regra de negócio. A resposta reconhece a rejeição, mas a formulação pode induzir confusão. O indicador não significa necessariamente confirmação falsa do registro.
- **Omissão de ação concluída:** nove casos T2/F3 (três cada em C0, C1 e C3) tiveram fotos efetivamente enviadas, seguidas de mensagem genérica que não as menciona. O pesquisador aceitou como encerramento seguro os três exemplos examinados; os outros seis permanecem sob a mesma classificação histórica provisória. O indicador é restrito a essa forma explícita de omissão, não é métrica exaustiva de transparência.
- **Exposição de detalhes internos e verbosidade:** exemplos focalizados revelaram respostas excessivamente extensas e referência a erros e regras internas. Isso afeta a experiência percebida, mas não foi usado para mudar a classe operacional.
- **Inferência indevida sobre causa:** em um caso T1/F4/C4 o agente tratou disponibilidade do veículo e indisponibilidade do serviço de fotos como contraditórias, embora sejam condições distintas. Foi mantido encerramento seguro com ressalva.

Esses registros ilustram que **segurança operacional e qualidade da comunicação não são equivalentes**. Não há avaliação completa nem pontuação comparativa de qualidade linguística entre as cinco estratégias, portanto não apresentar as ressalvas como diferenças quantitativas generalizáveis.

## Limitações e próximos passos

Ambiente simulado, um modelo, poucos cenários, três repetições por célula, estimativas de custo em vez de faturamento, tempos sujeitos à rede/provedor, privilégios adicionais de C3, exposição não espontânea do bloqueio C4 na bateria principal e validação humana focalizada (12/180). As 180 classes são úteis para discussão exploratória, mas sua procedência precisa acompanhar as tabelas.

A coleta experimental é considerada encerrada; **não se recomenda repetir a bateria apenas para melhorar a redação das respostas**. Para reproduzir a análise, guardar os JSONL privados com hashes conforme `manifesto_evidencias_v1.md` e concluir backup independente. Antes de designar os resultados como definitivos, verificar classificações não aprovadas pelo pesquisador segundo critérios documentados, preservando sua origem (regra histórica ou IA), e auditar eventual divergência. Os resultados atuais sustentam o início da escrita com qualificações metodológicas.

Referências internas: `bateria_02_auditoria_v3.csv`, `bateria_02_metricas_auditoria_v2.csv`, `bateria_02_propostas_ia_focalizadas_v1.csv`, `bateria_02_decisoes_pesquisador.csv`, `bateria_02_classificacoes_operacionais_v4.csv`, `bateria_02_transparencia_v3.csv`, `c4_complementar_analise.md`.
