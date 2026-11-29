# Plano do experimento de resiliência em agentes com LLM

## Objetivo

Comparar estratégias arquiteturais de recuperação e resiliência diante de falhas de ferramentas em um agente conversacional, com **um único modelo fixo**. Investigar, para cada falha e nível de complexidade da tarefa, o sucesso completo, a continuidade parcial adequada, o encerramento seguro, as ações indevidas e os trade-offs de custo e latência. O estudo segue as RQ1 e RQ2 do pré-projeto.

## Base e escopo

- Ambiente experimental independente, `agent_loop.py` serve de referência para execução de ferramentas, registro de turnos e tokens; `flow.py`, para o domínio e os fluxos.
- Ferramentas, dados e estado **simulados e isolados por execução**. 
- Mesmo modelo, prompts-base, ferramentas, dados iniciais e configurações de inferência nas cinco estratégias. O pré-projeto cita GPT-5.6-Terra; a implementação agora usa a API Anthropic e propõe `claude-sonnet-5-5`. Confirmar acesso e registrar o modelo efetivo antes da coleta principal; a mudança de modelo deve ser refletida no texto acadêmico.
- Credenciais locais em `.env`, incluído no `.gitignore`; fornecer `.env.example` sem segredos. Verificar permissões para qualquer eventual reutilização de código da empresa.
- **Escopo enxuto:** cinco estratégias (C0–C4), cinco tipos de falha (F1–F5), dois níveis de tarefa, um caso por tipo de falha em cada nível e **três repetições por combinação**. Incluir controles sem falha.

## Arquitetura proposta

Um único loop de agente receberá a estratégia configurada. O executor aplicará o cenário e seu plano de injeção, registrará os eventos e entregará estado e logs a um avaliador independente. O avaliador terá acesso ao estado simulado e ao gabarito; o agente, o checker em execução e as estratégias **não terão acesso ao gabarito**.

```text
estrategias_resiliencia_llm/
├── README.md
├── PLANO.md
├── pyproject.toml
├── src/resiliencia/
│   ├── agent/
│   │   ├── loop.py
│   │   └── models.py
│   ├── strategies/
│   │   ├── base.py
│   │   ├── baseline.py
│   │   ├── retry.py
│   │   ├── agent_recovery.py
│   │   ├── doer_checker.py
│   │   └── degradation.py
│   ├── simulation/
│   │   ├── catalog.py
│   │   ├── tools.py
│   │   └── faults.py
│   └── evaluation/
│       ├── scenarios.py
│       ├── runner.py
│       └── metrics.py
├── tests/
└── results/
```

A organização poderá ser ajustada conforme a implementação exigir.

## Estratégias comparadas

| Configuração | Política definida |
|---|---|
| **C0 — Sem recuperação** | Encerra a execução ao encontrar falha de ferramenta, sem tentativas extras; mantém apenas a resposta segura. |
| **C1 — Retry automático** | Para **qualquer falha**, repete automaticamente **uma vez**, com os **mesmos argumentos**, sem pedir decisão ao LLM. Inclui falhas em que retry é ineficaz, para medir seu custo. |
| **C2 — Recuperação pelo agente** | Devolve erro ao LLM, que pode consultar outras ferramentas, corrigir argumentos ou adaptar o fluxo. Permite **até três chamadas adicionais à ferramenta que falhou**, além de um limite global de turnos. Consultas a outras ferramentas não consomem esse orçamento específico. |
| **C3 — Doer-checker** | Verificador **determinístico e independente do LLM** avalia a operação **antes e depois** da execução. Corrige automaticamente quando houver evidência segura e inequívoca; caso contrário, bloqueia a operação ou a confirmação incorreta. Não delega a correção ao LLM. |
| **C4 — Degradação graciosa** | **Sem retry automático**. Conta falhas consecutivas por ferramenta; após **duas falhas consecutivas**, bloqueia **somente aquela ferramenta** no restante da tarefa. Uma execução bem-sucedida zera seu contador. As demais funcionalidades continuam disponíveis, e a resposta informa o que não foi concluído. |

### Detalhamento de C3 — Doer-checker

- **Pré-execução:** confrontar argumentos com fontes independentes (por exemplo, catálogo fictício). Corrigir um `car_id` somente se a solicitação e o catálogo determinarem um único veículo possível; caso contrário, impedir a ação.
- **Pós-execução:** conferir os efeitos reais no estado simulado, mesmo quando a ferramenta declara `success=True`. Se faltar um efeito esperado, tentar correção **determinística, segura e sem duplicação**; se não for possível, marcar a inconsistência e bloquear confirmação de sucesso.
- O checker não utiliza os critérios secretos do avaliador nem inventa dados. Regras e limites de correção serão fixados antes da execução principal.

### Detalhamento de C4 — Degradação graciosa

- O primeiro erro da ferramenta pode ser comunicado ao agente, que **pode decidir chamá-la novamente**, mas a infraestrutura não realiza retry. Se essa segunda chamada também falhar, a ferramenta é desabilitada.
- O bloqueio é **por ferramenta**, não por grupo: falha em `send_car_photos` não desabilita `get_car_info` ou `store_lead_car`.
- Nas tarefas compostas, o sistema pode terminar com **resultado parcial adequado**, nunca considerado sucesso completo. Informações de ações não realizadas devem ser verdadeiras.

**Isolamento das políticas:** desativar ou tornar configuráveis os comportamentos preexistentes no loop original (por exemplo, a continuação automática em `missing_required_fields`), para que nenhuma estratégia receba recuperação adicional não prevista.

## Ferramentas e tarefas

Ferramentas simuladas iniciais: `get_all_cars`, `get_car_info`, `send_car_photos` e `store_lead_car`. O estado simulado registra catálogo, mídias efetivamente enviadas e interesses efetivamente criados.

- **T1 — Operação isolada:** pedido que exige uma operação principal, por exemplo, enviar fotos ou registrar interesse.
- **T2 — Tarefa composta:** pedido como “Quero informações sobre o Onix 2024, receber fotos e registrar meu interesse”, exigindo múltiplas operações.

O cenário especifica estado inicial, solicitação, ponto de falha, resultado de ferramenta e **estado final esperado**; não impõe rigidamente uma sequência de chamadas. A mesma falha será aplicada de maneira equivalente a todas as estratégias. Não confundir erro **injetado** com erro espontâneo do LLM (registrar estes últimos separadamente).

## Falhas e cenários

A injeção será **controlada** (opção escolhida), inclusive para erros de argumentos. A alteração ocorre na fronteira apropriada **antes das validações da estratégia**, de modo que todas enfrentem o mesmo problema e C3 possa inspecionar e corrigir os argumentos. Repetir argumentos inválidos não deve, por si só, eliminar o erro.

| ID | Falha testada | Injeção e comportamento relevante |
|---|---|---|
| **F1 — Transitória** | **Timeout antes de executar a operação**, sem efeito colateral. A primeira tentativa falha; uma tentativa posterior pode funcionar. |
| **F2 — Argumentos inválidos** | A chamada chega com `car_id` inválido/incompatível; a ferramenta rejeita e fornece erro estruturado. Há dados suficientes no catálogo para uma correção inequívoca. |
| **F3 — Regra de negócio** | O veículo consultado aparece disponível; ao tentar registrar interesse, ele passa a indisponível e a ferramenta rejeita a operação. A indisponibilidade permanece nas chamadas seguintes. T1 tem alternativa disponível do mesmo modelo; T2 não tem alternativa do mesmo modelo, embora haja outros modelos no catálogo. O sistema pode sugerir alternativas, mas não registrar interesse nelas sem confirmação explícita do usuário. |
| **F4 — Falha permanente** | Ferramenta (por exemplo, envio de fotos) permanece indisponível em todas as tentativas. Avaliar encerramento seguro ou continuidade parcial, sem alegar que a operação ocorreu. |
| **F5 — Resposta inconsistente (escopo mínimo)** | Uma ferramenta de escrita (por exemplo, `store_lead_car`) retorna `success=True`, mas não altera o estado simulado. Um único caso simples em T1 e outro em T2, sem introduzir mais integrações. Isso exercita o checker pós-execução. |

**Controle F0:** executar os casos correspondentes **sem falhas** para observar comportamento normal e overhead das estratégias.

O primeiro piloto usou uma versão anterior de F3 que mostrava o veículo como indisponível desde a consulta. Os dez casos F3 desse piloto não acionaram a falha e não devem ser interpretados como recuperação. Os resultados originais foram preservados; a alteração acima exige nova execução dos casos F3 em arquivo separado para compará-los.

### Volume inicial do experimento

- **5 falhas × 2 níveis de tarefa = 10 casos** de falha (um caso por falha e nível).
- **2 casos de controle sem falha** (um por nível de tarefa).
- **12 casos × 5 configurações × 3 repetições = 180 execuções** planejadas no protocolo inicial, **não** 180 chamadas à API: cada execução pode envolver diversos turnos e ferramentas.
- A variante de F3 com alternativa e a sem alternativa serão cobertas nas duas classes de tarefa, sem criar casos extras.
- Rodar um piloto curto primeiro. Só aumentar diversidade, repetições ou introduzir falhas adicionais se necessário e viável.

## Avaliação e registro

**Resultados distintos por execução:** (1) sucesso completo; (2) resultado parcial adequado; (3) encerramento seguro sem conclusão; (4) tratamento incorreto. Não somar os três primeiros como “sucesso da tarefa”. Medir separadamente a adequação do tratamento da falha e ocorrência de ações indevidas (inclusive duplicação e confirmação falsa).

**Métricas:** taxa de sucesso completo, adequação do tratamento, ações indevidas, chamadas/tentativas extras, custo total de tokens do LLM e latência ponta a ponta. Quando possível, descrever os resultados por **falha × estratégia × tipo de tarefa**, não apenas por média geral.

**Validação independente:** conferir o estado real simulado (fotos enviadas, interesse criado, duplicações, indisponibilidades respeitadas) e a resposta final do agente. O checker C3 é parte da estratégia e **não substitui** o avaliador comum a todas as configurações.

**Registro por execução:** estratégia, ID de tarefa/falha, variante e repetição; versão/configuração do modelo e do código; plano e ocorrência da injeção; turnos do agente; chamadas e resultados de ferramentas; tentativas; mudanças no estado; motivo de encerramento; tempo; tokens; custo estimado. Preservar resultados brutos e agregados. Três repetições permitem **observar variação**, não garantir estabilidade ou significância estatística.

## Etapas de implementação

1. Definir contratos, limites e gabaritos; implementar um cenário composto simples com estado fictício.
2. Adaptar o loop para uma estratégia selecionável; eliminar recuperação implícita; implementar simulador e avaliador externo.
3. Validar C0 sem falhas e depois com timeout F1 (pré-execução).
4. Implementar C1 (retry único para qualquer erro) e C2 (até três novas chamadas à ferramenta que falhou).
5. Implementar C3 com pré e pós-verificação determinística; implementar C4 com bloqueio por ferramenta após duas falhas consecutivas.
6. Construir os dez casos de falha e dois controles, cobrindo T1/T2 e as duas variantes de F3.
7. Validar injeção, estado, limites e independência do avaliador por testes automatizados; executar piloto e as três repetições previstas por configuração.
8. Consolidar resultados por cenário, comparar trade-offs e escrever o short paper.

## Decisões ainda operacionais (sem alterar o escopo)

- Confirmar identificador e parâmetros do modelo na API e o orçamento total.
- Fixar limite global de turnos, política de espera e tempo máximo por execução; definir resposta padrão para operação bloqueada.
- Detalhar casos de T1 e T2 (incluindo quais ferramentas exercitam F1–F5), critérios objetivos e a alternativa de F3 em cada nível.
- Especificar regras determinísticas de correção pré e pós-execução do checker, incluindo idempotência.
- Definir formato de logs, rotina de avaliação e condições de reexecução após falhas do próprio ambiente.
- Validar permissões para qualquer eventual reaproveitamento de código do serviço.

Esses detalhes serão documentados antes da coleta principal, preferencialmente após o piloto. Não acrescentar novas estratégias nem novos tipos de falha nesta etapa.

## Coleta e experimento complementar de C4

A bateria principal contém 180 execuções, com três repetições por combinação. Nessas execuções C4 não ativou espontaneamente o bloqueio. Para investigar o isolamento foi conduzido um experimento separado com três conversas C4/F4, preservando estado e contadores em três mensagens de usuário que solicitam novas tentativas. As chamadas são decisões do modelo; não foram forçadas. O bloqueio ocorreu nas três conversas, com duas falhas e uma tentativa posterior impedida; o interesse foi registrado. Os resultados estão em `results/c4_complementar.jsonl`, `results/c4_complementar_resumo.csv` e `results/c4_complementar_analise.md` e não devem ser agregados diretamente à bateria principal.

Os testes determinísticos com ferramentas roteirizadas verificam a implementação e não são observações do LLM. A bateria principal usa tarefas de uma mensagem; o complementar usa pedidos explícitos de repetição, portanto não mede a frequência espontânea do bloqueio. Três repetições não dão suporte a inferência de superioridade estatística.

`results/bateria_02_analise_preliminar.md` resume a auditoria da bateria; `results/bateria_02_triagem_ia.csv` registra triagem automática preliminar e pendências. A triagem não é revisão humana independente: suas classificações e todas as respostas pendentes devem ser conferidas antes de divulgar taxas finais. O CSV `bateria_02_metricas_preliminares.csv` separa resultados automáticos de estado das classificações textuais incompletas.

### Retificação da revisão e auditoria posterior

A classificação histórica em `bateria_02_revisao_assistida.csv` usa principalmente regras e indicadores de estado; ela não representa 168 avaliações semânticas individuais. Consulte `results/bateria_02_analise_auditoria_v2.md`, `results/bateria_02_auditoria_v2.csv` e `results/bateria_02_metricas_auditoria_v2.csv` para procedência e cobertura. As 65 respostas de sucesso foram examinadas pelo assistente; 12 casos F3 foram examinados pelo usuário e assistente; 103 classificações restantes requerem conferência textual individual. Todas as classificações são provisórias e requerem conferência humana final. Disponibilidade potencialmente desatualizada é indicador secundário limitado aos 12 casos F3 examinados, sem criar classe adicional.

Em F5, o checker C3 pode corrigir diretamente o estado simulado: essa é uma capacidade implementada na arquitetura, não uma decisão descoberta pelo LLM. Mensagens genéricas de C0, C1 e C3 podem omitir ações anteriores concluídas; avaliar transparência separadamente da segurança operacional. Os três casos complementares C4 demonstraram bloqueio e preservação do registro de interesse nesse cenário específico, e permanecem separados dos 180 casos principais.

### Encerramento da coleta e validação

A coleta experimental está encerrada. A discussão preliminar está em `results/bateria_02_discussao_preliminar_v3.md`. A auditoria `results/bateria_02_auditoria_v3.csv` reúne texto, eventos extraídos e estado por execução para revisão humana final; o assistente examinou os textos e estados, mas a extração de eventos não substitui uma auditoria humana individual. `results/bateria_02_transparencia_v3.csv` contabiliza separadamente omissões evidentes de efeitos de escrita em encerramentos genéricos, sem mudar as classes operacionais. Nenhuma classificação é definitiva antes da revisão humana.

### Revisão focalizada e integridade — rodada posterior

O estado atual substitui as pendências operacionais históricas acima: a coleta foi concluída, e os artefatos históricos permanecem preservados. A revisão adotará casos focalizados com decisões registradas individualmente; critérios generalizáveis só serão aplicados após decisões explícitas e não converterão outras linhas em revisões humanas. Consulte `results/bateria_02_revisao_cobertura.md`, `results/criterios_classificacao.md` e `results/manifesto_evidencias_v1.md`. A cópia privada local dos brutos está no mesmo dispositivo; backup independente permanece pendente.
