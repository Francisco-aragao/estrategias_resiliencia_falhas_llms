# Manifesto de integridade e reprodutibilidade

Data do arquivamento local: 2026-11-22T18:38:45-03:00. A cópia foi verificada por SHA-256; está no mesmo computador e não constitui backup independente contra perda do dispositivo. Não publicar os brutos indiscriminadamente.

| Arquivo | Bytes | Linhas | SHA-256 | Cópia local privada |
|---|---:|---:|---|---|
| bateria_02_180.jsonl | 911702 | 180 | `882590d5d63e18d27058de2b700885c4d84958bab3e0a7da8820cc78853bdccb` | `/home/francisco/Documents/Francisco/evidencias_privadas_essi/bateria_02_180.jsonl` |
| c4_complementar.jsonl | 42562 | 3 | `60382bfd6b1d614b6d5ce0d0dec4e2e1c1ef79fbacd3b79b40cfaaea53b6a9b9` | `/home/francisco/Documents/Francisco/evidencias_privadas_essi/c4_complementar.jsonl` |

## Snapshot

- Commit atual: `cbfdecc2f58db5d2fc8fec2ab42b755de91c8be9`; revisão registrada em ambas as coletas: `bb41583b63acdc2326d663b43de2e9fa70f80732`. O hash de código é o identificador mais preciso para código não commitado.
- Principal: SHA-256 de código `3b91f92ed012e34edb29ee4983aabcde593e9b389071b817b38e2585df1a2dba`; 2026-11-05 19:31:21 a 19:51:02 UTC. Complementar: `42b8b82571ccb8c02080425baf2c7d2d454df60623b9ab58b376f51ba5498124`; 22:13:44 a 22:14:08 UTC.
- Ambos registram modelo `claude-sonnet-5-5`, limite global 12, limite de saída por chamada 2048, preços estimados US$ 2 entrada/US$ 10 saída por milhão de tokens.
- Código atual configura cliente Anthropic com `max_retries=0`, timeout 60 s, `tool_choice` automático e chamadas de ferramenta paralelas desabilitadas. Esses parâmetros não foram individualmente registrados no JSONL; o código atual não prova sozinho a configuração exata histórica. Temperatura e versão interna do modelo: não registradas.
- Ambiente disponível em 2026-11-22: Python 3.14.10, ambiente `.venv`: anthropic 2.4.0 e python-dotenv 1.2.4. Versões efetivas na coleta: não registradas.
- Hash de código cobre Python de src; dependências, ambiente e versão interna do provedor não estão incluídos. Custos são estimativas, não faturas.
- Integridade offline: `python -m src.revisao_focalizada --out-dir <diretório-novo> --decisoes results/bateria_02_decisoes_pesquisador.csv`; o comando não chama a API e não sobrescreve saídas.
- Backup externo independente: pendente; a pasta privada local depende do mesmo dispositivo.
