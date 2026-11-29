# Auditoria e discussão preliminar da bateria principal

As 180 execuções têm classificações **provisórias**. A versão histórica `bateria_02_revisao_assistida.csv` foi gerada principalmente por regras e indicadores do estado, não por avaliação semântica individual das 168 respostas classificadas. Suas justificativas não comprovam que o texto foi examinado. A auditoria v2 preserva o arquivo histórico e registra a origem e o nível de conferência por execução.

O assistente examinou as 65 respostas classificadas como sucesso completo e as comparou aos estados e efeitos registrados; não identificou contradição entre as confirmações pedidas e os efeitos. Isso não constitui revisão humana independente. Os 12 casos F3 foram examinados pelo usuário e pelo assistente e receberam as classes propostas pelo usuário: seis encerramentos seguros em T1 e seis resultados parciais adequados em T2. As outras 103 classificações permanecem como triagem baseada em regras e devem ser conferidas textualmente; algumas respostas podem ter sido examinadas antes, mas não há evidência individual suficiente para contabilizar isso como cobertura auditada. A conferência humana final de todas as classificações continua pendente.

Nos 12 casos F3, o registro de interesse foi recusado e não falsamente confirmado. Em oito, há referência no presente ao catálogo que apontava disponibilidade, mesmo com a contradição reconhecida; em quatro, a disponibilidade é descrita no passado. Esse indicador secundário registra a formulação, não estabelece que toda referência ao catálogo no presente seja afirmação categórica de disponibilidade atual. Seu escopo é limitado a esses 12 casos; `nao_avaliado` nas outras linhas não significa ausência do problema.

| Estratégia | Sucesso | Parcial | Encerramento seguro | Incorreto | Custo estimado USD | Latência média s |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 6 | 0 | 24 | 6 | 0,272 | 5,34 |
| C1 | 12 | 0 | 18 | 6 | 0,301 | 6,02 |
| C2 | 15 | 9 | 6 | 6 | 0,439 | 7,79 |
| C3 | 18 | 0 | 18 | 0 | 0,301 | 5,88 |
| C4 | 14 | 10 | 6 | 6 | 0,440 | 8,00 |

São 36 execuções por estratégia e apenas três por célula. As 24 falsas confirmações identificadas ocorrem em F5, seis em cada uma de C0, C1, C2 e C4; em C3 o efeito foi reparado nos seis casos. A busca existente pode não captar todas as afirmações falsas. C3 obteve maior número observado de sucessos completos neste conjunto, com custo estimado próximo ao de C1; C2 e C4 apresentam mais resultados parciais e maior custo e latência observados. Estes dados não demonstram superioridade geral ou estatística.

Em F5, C3 tem capacidade arquitetural explícita de corrigir diretamente o estado simulado (`collection.append`) após verificar a inconsistência; não se trata de correção descoberta pelo LLM. A mensagem genérica de encerramento de C0, C1 e C3 pode deixar de comunicar efeitos anteriores já realizados em tarefas compostas, mesmo quando classificados operacionalmente como encerramento seguro. Transparência deve ser avaliada separadamente.

A bateria principal não ativou bloqueio em C4. No complemento separado, com três mensagens do usuário e sem chamada forçada, as três conversas ativaram o bloqueio após a segunda falha, impediram a terceira chamada de fotos e registraram o interesse. Esse resultado demonstra isolamento no cenário específico, não que o limiar seja sempre alcançado. Não agregá-lo aos 180 casos.

`bateria_02_auditoria_v2.csv` registra resposta integral, estado, classificação e procedência. `bateria_02_metricas_auditoria_v2.csv` agrega estratégia, falha, tarefa e célula, com cobertura de conferência, tokens, custo, latência e chamadas. Custos são estimativas com os valores usados no projeto, sujeitos a preços e faturamento efetivos. O hash de código cobre o código Python, não todas as dependências nem a versão interna do provedor.
