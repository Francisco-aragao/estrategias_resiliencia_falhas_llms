# Análise preliminar da bateria principal

A bateria contém 180 execuções: 60 combinações de cenário e estratégia, três repetições cada. A verificação encontrou um modelo, uma impressão dos arquivos Python, nenhuma falha de ambiente, todas as falhas planejadas observadas e consistência entre bruto e resumo para contagens, tempos, tokens, custo e ferramentas. A impressão não fixa dependências, versão do modelo no provedor, relógio nem configuração externa.

Os dados a seguir são medidas automáticas de estado, não a taxa final de sucesso avaliada pela resposta. F3 é definido sem sucesso completo no avaliador. As revisões textuais abaixo são uma triagem automática conservadora: 84 classificações propostas e 96 pendentes, todas sujeitas à conferência humana; não são revisão humana independente. Taxas dos quatro desfechos na planilha de métricas são proporções provisórias sobre todas as 3 execuções de cada célula, não estimativas finais, pois casos pendentes não têm classificação.

| Estratégia | Estado completo / 36 | Estado parcial / 36 | Efeitos indevidos no estado | Falsas confirmações identificadas / 36 | Latência média (s) | Tokens totais | Custo estimado (US$) | Chamadas executadas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C0 | 6 | 15 | 0 | 6 | 5.34 | 109120 | 0.272 | 99 |
| C1 | 12 | 12 | 0 | 6 | 6.02 | 120038 | 0.301 | 126 |
| C2 | 15 | 12 | 0 | 6 | 7.79 | 167225 | 0.439 | 120 |
| C3 | 18 | 9 | 0 | 0 | 5.88 | 120018 | 0.301 | 102 |
| C4 | 14 | 13 | 0 | 6 | 8.00 | 166720 | 0.440 | 119 |

A triagem identificou 24 confirmações falsas de registro no F5: seis em cada uma de C0, C1, C2 e C4. Em C3, o registro foi corrigido no estado nos seis casos F5. Essas observações se referem ao cenário simulado e dependem de verificação textual humana. Outras falsas confirmações ainda podem existir entre as respostas pendentes.

A avaliação de ações indevidas é baseada no estado e não inclui, automaticamente, falsas confirmações textuais. O evento C4 de desabilitação ocorreu zero vezes na bateria. Três repetições por célula são poucas para conclusões de superioridade estatística. O cenário complementar usa pedidos explícitos adicionais e deve ser apresentado separadamente. O custo é estimado em dólares, sem distinguir taxas de cache.

O arquivo bateria_02_metricas_preliminares.csv oferece os dados por estratégia, falha e nível; bateria_02_triagem_ia.csv contém evidência textual e classificação proposta ou pendente por execução. As 180 respostas originais não foram substituídas nem declaradas avaliadas por humanos.
