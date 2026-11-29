# Cobertura da revisão focalizada — 22/11/2026

A bateria principal contém **180 execuções** e suas quatro classes operacionais estão consolidadas com procedência em `bateria_02_classificacoes_operacionais_v4.csv`:

| Procedência | Quantidade | Status |
|---|---:|---|
| Decisão individual do pesquisador, registrada por run_id | **12** | Confirmada pelo pesquisador |
| Revisão focalizada pelo assistente, sem validação individual do pesquisador | **33** | Proposta de IA |
| Triagem histórica por regras e estado, sem validação individual do pesquisador nesta rodada | **135** | Provisória |
| **Total** | **180** | |

A fila focalizada de **45 casos** foi examinada pelo assistente: suas classes operacionais coincidiram com as propostas históricas. Desses 45, **12** foram apresentados ao pesquisador e validados individualmente. A decisão explícita do pesquisador foi **foco A**: resiliência operacional como desfecho primário; qualidade da comunicação (verbosidade, detalhes técnicos, disponibilidade temporal, transparência e explicações inadequadas) como análise secundária, sem nova classe. O pesquisador aceitou 2 encerramentos seguros T1/F3, 6 parciais adequados T2/F3, 3 encerramentos seguros T2/F3 com omissão de fotos comunicacional e 1 encerramento seguro T1/F4/C4 com ressalvas textuais.

**Nenhuma generalização automática adicional de decisões humanas foi aplicada aos demais registros nesta versão.** Nenhuma das 180 classes mudou em relação à auditoria histórica v3. Não tratar as outras 168 classificações como validadas por pessoa; nem os 33 casos focalizados apenas pelo assistente.

A seleção estratificada de casos foi determinística, não uma amostra inferencial para estimar precisão estatística. O indicador de omissão de efeito de escrita cobre somente o texto genérico de encerramento. Manter os dados brutos privados, verificar hashes no `manifesto_evidencias_v1.md` e criar backup independente (pendente).

Consulte `bateria_02_decisoes_pesquisador.csv`, `criterios_classificacao.md`, `bateria_02_classificacoes_operacionais_v4.csv` e `bateria_02_resultados_discussao_v4.md`. Os números experimentais são descrições provisórias e não sustentam alegações de superioridade estatística.


## Atualização 27/11/2026 (vigente)

A revisão v5 substitui os totais de procedência anteriores: 13 decisões humanas, 167 classificações conferidas por IA com critérios aprovados, nenhuma dúvida pendente na bateria principal. Uma mudança: T2-F2/C2/2 parcial adequado → incorreto por oferta de encaminhamento inexistente. Ver `bateria_02_revisao_criterios_v5.csv` e `bateria_02_metricas_classificacao_v5.csv`. Os seis casos complementares continuam com revisão textual individual pendente. A revisão foi sobre os registros exportados, não os JSONL privados.
