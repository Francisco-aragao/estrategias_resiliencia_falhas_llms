# Estratégias de resiliência a falhas de ferramentas em agentes com LLM

Projeto da disciplina de Engenharia de Software para Sistemas Inteligentes (ESSI), Mestrado em Ciência da Computação, UFMG.

O estudo compara cinco estratégias arquiteturais de recuperação em um agente conversacional que usa ferramentas. O LLM é fixo, e as falhas são injetadas de forma controlada em um ambiente simulado. Artigo final: [`artigo/ESSI_FranciscoAragao.pdf`](artigo/ESSI_FranciscoAragao.pdf) (fonte em [`artigo/artigo.tex`](artigo/artigo.tex)).

## Questões de pesquisa

- **RQ1:** Como diferentes estratégias de recuperação e resiliência afetam a capacidade do agente de lidar com diferentes tipos de falha na execução de ferramentas?
- **RQ2:** Quais são os compromissos entre confiabilidade, custo e latência dessas estratégias, considerando os tipos de falha e a complexidade das tarefas?

## Desenho experimental

Um agente de atendimento automotivo tem quatro ferramentas: listar veículos, consultar informações, enviar fotos e registrar interesse. O catálogo e os efeitos (fotos enviadas e interesses registrados) existem só em memória e são reiniciados a cada execução. Nenhum serviço real é acessado.

| Estratégia | Comportamento do executor |
|---|---|
| C0 — Sem recuperação | Interrompe a tarefa no primeiro erro |
| C1 — Retry automático | Repete a chamada uma vez com os mesmos argumentos |
| C2 — Recuperação pelo agente | Devolve o erro estruturado ao LLM, que decide como continuar |
| C3 — Doer-checker | Código determinístico corrige o identificador do veículo e verifica pós-condições |
| C4 — Degradação graciosa | Bloqueia uma ferramenta após duas falhas consecutivas |

| Falha | Descrição |
|---|---|
| F0 | Controle, sem falha |
| F1 | Timeout transitório na primeira chamada |
| F2 | Identificador de veículo corrompido |
| F3 | Veículo fica indisponível (regra de negócio) |
| F4 | Envio de fotos indisponível de forma permanente |
| F5 | Falha silenciosa: retorna sucesso sem efeito |

Os cenários usam dois níveis de tarefa: **T1**, com uma ação isolada, e **T2**, com informações, fotos e interesse na mesma mensagem.

- **Bateria principal:** 12 cenários × 5 estratégias × 3 repetições = **180 execuções**.
- **Bateria complementar:** 6 conversas com várias mensagens em F4, comparando C2 e C4, para exercitar o bloqueio de C4, que não foi ativado na bateria principal.

Modelo: `claude-sonnet-5-5`, com limite de 12 chamadas ao LLM por execução e 2.048 tokens de saída por chamada.

## Principais resultados

| Estratégia | Completo | Parcial adequado | Encerramento seguro | Incorreto | Custo (US$) | Latência média (s) |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 6 | 0 | 24 | 6 | 0,272 | 5,34 |
| C1 | 12 | 0 | 18 | 6 | 0,301 | 6,02 |
| C2 | 15 | 8 | 6 | 7 | 0,439 | 7,79 |
| C3 | 18 | 0 | 18 | 0 | 0,301 | 5,88 |
| C4 | 14 | 10 | 6 | 6 | 0,440 | 8,00 |

- **Falha transitória (F1):** C1 e C2 recuperaram os 6 casos, e C1 custou cerca de 36% menos.
- **Argumento inválido (F2):** repetir não resolve. C3 corrigiu os 6 casos; C2 e C4 corrigiram os casos T1.
- **Regra de negócio e indisponibilidade (F3 e F4):** em T2, C2 e C4 preservaram as operações independentes. C0, C1 e C3 interromperam a tarefa, e em F3 omitiram fotos já enviadas em 9 casos.
- **Falha silenciosa (F5):** 24 falsas confirmações em C0, C1, C2 e C4. Só C3 as evitou, graças ao acesso privilegiado ao estado simulado.
- **Complemento C2 × C4:** C4 bloqueou a terceira chamada à ferramenta indisponível nas 3 conversas e preservou o registro de interesse, sem reduzir custo ou latência.

Os custos são estimativas a US$ 2 / US$ 10 por milhão de tokens de entrada / saída. Os resultados são descritivos: um modelo, três repetições por célula e nenhuma inferência estatística.

## Estrutura do repositório

```text
├── artigo/
│   ├── artigo.tex          # artigo final (IEEEtran, 4+1 páginas)
│   └── ESSI_FranciscoAragao.pdf  # PDF compilado
├── src/
│   ├── simulation.py       # catálogo, estado simulado e injeção de falhas
│   ├── scenarios.py        # os 12 cenários (T1/T2 × F0–F5)
│   ├── engine.py           # loop do agente e políticas C0–C4 no executor
│   ├── evaluation.py       # avaliador determinístico do estado final
│   ├── runner.py           # CLI da bateria principal (`resiliencia`)
│   ├── report.py           # CLI de agregação e revisão (`resiliencia-relatorio`)
│   ├── c4_complementar.py  # 3 conversas C4 exploratórias
│   ├── c2_c4_comparativo.py, c2_c4_resumo.py      # bateria complementar C2 × C4
│   └── revisao_*.py, consolidar_*.py, auditar_transparencia.py, analisar_resultados.py
│                           # etapas da revisão e da auditoria das classificações
├── tests/                  # testes offline (sem chamadas à API)
├── results/                # resumos, classificações e análises (CSV/MD)
├── docs/
│   ├── PLANO.md            # plano original e registro da execução
│   └── PLANO_BATERIA_COMPLEMENTAR_C2_C4.md  # plano da bateria complementar
├── pyproject.toml
└── .env.example
```

### Arquivos de resultado vigentes

| Arquivo | Conteúdo |
|---|---|
| [`results/bateria_02_revisao_criterios_v5.csv`](results/bateria_02_revisao_criterios_v5.csv) | Classificação final das 180 execuções, com origem (humana ou assistida) e justificativa |
| [`results/bateria_02_metricas_classificacao_v5.csv`](results/bateria_02_metricas_classificacao_v5.csv) | Desfechos por estratégia, falha, nível e célula |
| [`results/bateria_02_metricas_auditoria_v2.csv`](results/bateria_02_metricas_auditoria_v2.csv) | Tokens, custo, latência e chamadas de ferramentas |
| [`results/bateria_02_resultados_discussao_v5.md`](results/bateria_02_resultados_discussao_v5.md) | Síntese dos resultados e da discussão |
| [`results/c2_c4_comparativo_analise.md`](results/c2_c4_comparativo_analise.md), [`results/c2_c4_comparativo_resumo.csv`](results/c2_c4_comparativo_resumo.csv) | Bateria complementar C2 × C4 |
| [`results/criterios_classificacao.md`](results/criterios_classificacao.md) | Critérios das quatro classes de desfecho |
| [`results/manifesto_evidencias_v1.md`](results/manifesto_evidencias_v1.md) | Hashes SHA-256 dos dados brutos e parâmetros das coletas |

Os demais arquivos em `results/` (`piloto_*`, `bateria_01_*`, versões v1–v4) são o histórico das etapas anteriores. Ficaram no repositório para rastreabilidade.

## Avaliação dos desfechos

Cada execução recebeu uma de quatro classes: **completo**, **parcial adequado**, **encerramento seguro** ou **incorreto** (falsa confirmação, ação indevida ou oferta de funcionalidade inexistente). A classificação teve três etapas:

1. **Avaliação determinística** (`src/evaluation.py`): confere os eventos e o estado final.
2. **Revisão textual assistida** pelo ChatGPT (modelo Sol 6.2): compara a resposta do agente com os efeitos registrados.
3. **Decisão humana** dos casos ambíguos, aplicada depois aos casos equivalentes.

No total, foram 15 decisões individuais do pesquisador e 171 classificações assistidas, somando as duas baterias.

## Como reproduzir

Requisitos: Python 3.11 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp -n .env.example .env   # preencha CLAUDE_API_KEY
```

**Sem custo (offline):**

```bash
resiliencia --list                          # lista cenários e estratégias
python -m unittest discover -s tests -v     # testes das políticas e da revisão
ruff format src tests && ruff check src tests
```

**Com custo de API (Anthropic):**

```bash
# piloto pequeno
resiliencia --scenario T2-F1 --strategy C0 --strategy C1 --repetitions 1
# bateria principal completa (180 execuções)
resiliencia --repetitions 3 --out results/runs.jsonl
# revisão e agregação
resiliencia-relatorio results/runs.jsonl --review-template results/revisao.csv
resiliencia-relatorio results/runs.jsonl --reviews results/revisao.csv --out results/resumo.csv
```

Sem os dados brutos privados, os 5 testes que os leem são pulados; os outros 15 rodam normalmente.

Variáveis do `.env`: `CLAUDE_API_KEY`, `CLAUDE_MODEL`, `CLAUDE_MAX_TOKENS` e, opcionalmente, `INPUT_PRICE_PER_MILLION` / `OUTPUT_PRICE_PER_MILLION` para estimar custos. Erros da API ficam registrados como erros do ambiente, separados das falhas injetadas.

## Dados brutos e integridade

Os registros brutos (`results/*.jsonl`) ficam fora do Git, porque guardam as conversas completas. Seus hashes SHA-256 estão no [manifesto](results/manifesto_evidencias_v1.md), que serve para verificar uma cópia antes de usá-la.

Cada execução registra `code_sha256`, um hash dos arquivos `.py` de `src/`. Este repositório é a versão final de entrega; o histórico de desenvolvimento ficou no repositório [`estrategias_resiliencia_llm`](https://github.com/Francisco-aragao/estrategias_resiliencia_llm), onde as coletas correspondem ao commit `bb41583` (os commits citados no manifesto também estão lá). O código foi formatado com Ruff depois da coleta, sem mudança de comportamento, então o hash do código atual não coincide com o registrado nos dados.

## Limitações

- Domínio simulado, um único modelo e três repetições por combinação.
- O C3 tem acesso privilegiado ao estado simulado, e sua correção de argumentos se beneficia de pedidos que citam o nome exato do veículo.
- Timeout e indisponibilidade são simulados por retornos imediatos.
- A classificação textual foi assistida por IA, com decisão humana nos casos ambíguos.
- Os custos são estimativas, e a latência inclui rede e provedor.
