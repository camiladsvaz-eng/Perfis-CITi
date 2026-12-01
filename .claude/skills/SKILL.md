---
name: skills
description: "Smart full-stack feature workflow com roteamento por tipo (back-end/UI/ambos) E por complexidade (trivial/padrão/complexa). Reaproveita design system, DESIGN.md e grafo de código já existentes em vez de regenerar, funde etapas que leem o mesmo contexto, só gera protótipos quando o padrão visual é genuinamente novo, e troca o plan-phase por /write-plan (superpowers) + graphify pra cortar a reexploração de repositório. Mesma cobertura de teste/verificação/acessibilidade do feature-flow original — a diferença é o que roda e quantas vezes, nunca o que é checado. Use para qualquer trabalho de feature."
argument-hint: "[feature description ou intenção]"
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - Agent
  - AskUserQuestion
  - WebFetch
  - mcp__21st__*
---

# Feature Flow Lean — Smart Orchestrator (token-aware)

Mesmo objetivo do feature-flow original: orquestrar features com back-end + UI, salvando estado e retomando de onde parou. A diferença é um gate de COMPLEXIDADE antes do roteamento por tipo, gates de reuso antes de qualquer geração de design/lib, fusão de etapas que competem pelo mesmo contexto, e o plan-phase trocado por ferramentas mais baratas pra exploração de repositório.

## Modos disponíveis (tipo)

| Modo | Quando usar | Etapas executadas |
|---|---|---|
| **FULL** | Feature nova com back-end + UI | 1 → 12 |
| **UI-ONLY** | Melhorar/refatorar interface existente | 4 → 12 |
| **BACK-ONLY** | Só lógica/API, sem interface | 1 → 3 |

## Gate 0 — Complexidade (roda depois de definir o modo)

| Tier | Critério | O que muda |
|---|---|---|
| **TRIVIAL** | ajuste de prop/copy/cor/espaçamento, bugfix pontual, zero componente novo | pula Etapas 4, 5, 6, 8 inteiras; Etapa 1 vira 1 pergunta direta; Etapas 9+10+11 fundidas numa passada |
| **PADRÃO** | componente/fluxo novo, mas dentro do design system já existente | Etapas 4/5/6 só rodam se o gate de reuso não achar o que precisa; Etapa 8 pulada; Etapa 11 fundida |
| **COMPLEXA** | área nova do produto, sem design system de referência, alta incerteza visual | roda tudo — aqui o custo de pular etapa é maior que o de token |

Detecção automática por linguagem natural: "muda a cor de", "ajusta o texto", "corrige o bug" → TRIVIAL. "cria um componente/tela de" → PADRÃO. "área nova", "do zero", "sem referência visual" → COMPLEXA. Na dúvida entre PADRÃO e COMPLEXA, pergunte — errar pra COMPLEXA custa token, errar pra PADRÃO custa qualidade.

## Skills utilizadas

| Skill | Etapa | Modo | Regra de economia |
|---|---|---|---|
| `graphify` | 0 | FULL, BACK-ONLY (repo sem grafo) | Onboarding único: gera `.knowledge-graph/` uma vez, evita reexploração via grep/read em toda etapa de planejamento seguinte |
| `AskUserQuestion` direto | 1 | TRIVIAL | Substitui qualquer agente de discussão — 1 pergunta em vez de um agente de coleta de requisitos |
| `/brainstorm` (superpowers) | 1 | PADRÃO, COMPLEXA | Substitui `gsd-discuss-phase`. Mesma família do `/write-plan` (Etapa 2) — saída compatível sem tradução entre convenções de framework |
| **`/write-plan` (superpowers)** | 2 | todos | **Substitui `gsd-plan-phase`.** Consulta `.knowledge-graph/` (se existir) em vez de reexplorar o repo do zero. Ganho de token vem da exploração já feita na Etapa 0 |
| `gsd-execute-phase` | 3 | FULL, BACK-ONLY | Onda 1 (back-end), sem mudança |
| `ui-ux-pro-max` | 4 | PADRÃO/COMPLEXA se necessário | **Gate de reuso**: se `design-system/MASTER.md` existe, faz check rápido de cobertura antes de rodar o script. Só executa se faltar token que a feature precisa |
| `impeccable` | 5 | idem 4 | **Gate de reuso**: se `DESIGN.md` já cobre o componente, pula |
| `pick-ui-library` | 6 | idem 4 | **Batch**: uma invocação cobrindo todas as necessidades de UI da feature, nunca uma chamada por componente. Se `package.json` já cobre tudo, pula |
| `gsd-ui-phase` | 7 | FULL, UI-ONLY | sem mudança — é o contrato, define o resto |
| `prototype` | 8 | **só COMPLEXA**, ou PADRÃO se o padrão visual for genuinamente novo | maior corte de token do fluxo — protótipos de variante são o item mais caro e o mais descartado |
| `find-animation-opportunities` + `taste-skill` | 9 | todos exceto TRIVIAL sem UI | **Fundidas numa passada**: uma invocação de agente cobrindo mapeamento de motion + anti-slop check, em vez de duas leituras separadas do UI-SPEC |
| Magic MCP (`mcp__21st__*`) | 9c | todos | só consulta se `Grep` local não achar componente equivalente primeiro |
| `gsd-execute-phase` (Onda 2) + `animate` | 10 | todos | mesma invocação quando há ≤3 animações; separa só se o volume for grande |
| `review-animations` + `meta-refactor-ui` | 11 | todos | **Fundidas numa auditoria**: uma leitura dos arquivos de UI, checklist combinado (motion + Refactoring UI + taste pre-flight) |
| `gsd-verify-work` | 12 | todos | **nunca pulada, nunca reduzida** — é o gate de qualidade final |

### Skills de suporte (invocar quando relevante, sem mudança do original)

`apple-design`, `emil-design-eng`, `improve-animations`, `animate-expo`, `animation-vocabulary`, `ask-sonner` — mesmas regras de uso do feature-flow original.

---

## INÍCIO — Roteamento e detecção de estado (SEMPRE EXECUTE PRIMEIRO)

### Passo A — Verificar estado salvo

```bash
cat .planning/feature-flow-state.md 2>/dev/null
```

Se existir com `status: em_progresso`, mostre ao usuário e pergunte se quer retomar ou recomeçar. Se retomar, pule direto pra etapa salva — não reprocesse gates já resolvidos.

### Passo B — Perguntar a intenção (tipo) e classificar complexidade (tier)

Se não há sessão pra retomar:

▎ "O que você quer fazer?"
▎ 1. Feature completa — back-end + UI do zero (FULL)
▎ 2. Só melhorar a interface/UI (UI-ONLY)
▎ 3. Só back-end/lógica (BACK-ONLY)

Classifique o tier (TRIVIAL/PADRÃO/COMPLEXA) pela tabela do Gate 0. Salve modo e tier no state file.

### Passo C — Onboarding de repositório (Etapa 0)

graphify tem dois tipos de extração com custo muito diferente: **estrutural** (AST, código-fonte — determinística, sem LLM, sem chave, praticamente de graça) e **semântica** (docs/PDFs/imagens — usa LLM de verdade). A semântica só é barata se `GEMINI_API_KEY`/`GOOGLE_API_KEY` estiver configurada; sem isso, ela cai pro agente que estiver rodando (no Claude Code, isso significa subagentes consumindo sua sessão/limite de conta — acontece tanto em chat quanto via terminal, porque o fallback usa sua assinatura Claude de qualquer forma).

**Padrão: só mapeie código.** Docs de planejamento (`.planning/`, `docs/`) geralmente têm nome previsível por fase/tipo — ler o arquivo específico com `Read` quando precisar é mais barato do que extrair semanticamente a pasta inteira pra descobrir cross-references que talvez nunca sejam consultadas. Grafo de doc só compensa em corpus grande e desorganizado, onde não dá pra saber de antemão qual arquivo tem a resposta.

```bash
echo "${GEMINI_API_KEY:-${GOOGLE_API_KEY:-unset}}"
graphify update <pasta-de-código> --no-cluster
```
Isso cobre estrutura de código sem tocar LLM nem exigir chave. Nunca inclua `.planning/`/`docs/` nesse comando por padrão.

Na Etapa 1 (`/brainstorm`), se o contexto exigir estado atual do projeto, leia diretamente os arquivos específicos conhecidos (`STATE.md`, `ROADMAP.md`, `PROJECT.md`, summary da fase anterior) via `Read` — não peça pro graphify mapear a pasta de docs inteira só pra isso.

**Exceção — grafo semântico de docs vale a pena quando:** a pasta de doc é grande e sem convenção de nome clara (você não sabe qual arquivo tem a resposta), ou o usuário pede explicitamente uma visão cruzada de toda a documentação. Nesses casos, confirme que há `GEMINI_API_KEY`/`GOOGLE_API_KEY` configurada antes de rodar `graphify .` completo — sem chave, ainda cai no fallback de subagentes.

Se `.knowledge-graph/` (ou `graphify-out/`) já existir e cobrir o escopo necessário, apenas confirme presença (`ls`, sem ler conteúdo) e siga — não regenere.

---

## Formato do arquivo de estado

```
# Feature Flow State
feature: "[descrição da feature]"
modo: "FULL|UI-ONLY|BACK-ONLY"
tier: "TRIVIAL|PADRAO|COMPLEXA"
stack: "[framework/linguagem]"
etapa: [número da etapa concluída]
etapa_nome: "[nome da próxima etapa]"
gates_reusados: ["design-system", "design-doc", "libs", "knowledge-graph"]
started_at: "[ISO timestamp]"
last_saved: "[ISO timestamp]"
status: "em_progresso"

## Concluído
- [x] Etapa 0 — Grafo de conhecimento reaproveitado (gates_reusados: knowledge-graph)
- [ ] Etapa 2 — Plano via /write-plan ← PRÓXIMA

## Contexto relevante
[Decisões importantes tomadas até aqui, stack confirmado, etc.]
```

`gates_reusados` serve de auditoria: se um projeto está sempre subindo pra COMPLEXA quando devia ser PADRÃO, o problema é o `MASTER.md`/`DESIGN.md`/grafo ficando desatualizado, não o fluxo.

Ao concluir na Etapa 12, mude `status` pra `concluido` e não apague o arquivo (fica como histórico).

---

## Workflow

Execute em ordem, respeitando os pulos do tier. Salve estado ao concluir cada etapa. Confirme com o usuário antes de avançar entre fases.

---

### ETAPA 1 — Requisitos

**TRIVIAL**: uma pergunta direta via `AskUserQuestion` ("o que exatamente muda e onde?") — não invoque agente de discussão nenhum.

**PADRÃO/COMPLEXA**: invoque `/brainstorm` (superpowers) — **não** `gsd-discuss-phase`. Mesma família do `/write-plan` da Etapa 2, então a saída já vem no formato que ele espera, sem tradução entre convenções de framework diferentes. Cobre o mesmo papel (explora abordagens, questiona premissas, coleta comportamento esperado/stack/critério de aceite) antes de decidir.

Ao concluir: salve `etapa: 1`, `etapa_nome: "Plano de implementação"`.

---

### ETAPA 2 — Plano de implementação

Invoque `/write-plan` (superpowers) — **não** `gsd-plan-phase`. Se `.knowledge-graph/` existir (Etapa 0), passe como contexto ao invés de deixar o agente reexplorar o repositório via grep/read.

Instrução obrigatória ao planejar (mantida do original):
- Organize o plano em duas ondas separadas: Onda 1 (back-end/lógica, testes unitários) e Onda 2 (UI, integração)
- A Onda 2 só começa após a Onda 1 estar completa e verificada

Ao concluir: salve `etapa: 2`, `etapa_nome: "Execução do back-end (Onda 1)"`.

---

### ETAPA 3 — Execução do back-end (Onda 1)

Invoque `gsd-execute-phase` limitado à Onda 1. Rode os testes ao final e confirme:

▎ "Back-end da feature concluído. Posso avançar para a UI?"

Ao concluir: salve `etapa: 3`, `etapa_nome: "Design System (gate de reuso)"`.

Se `modo` é BACK-ONLY, pare aqui e vá direto pra Etapa 12.

Se confirmado, anuncie:

▎ "Iniciando Pipeline de UI (Etapas 4 → 11), tier [TIER]:
▎ [lista só as etapas que o tier vai efetivamente rodar]"

---

### ETAPA 4 — Design System (gate de reuso)

**TRIVIAL**: pule inteira, registre `gates_reusados: +design-system (tier trivial)`.

**PADRÃO/COMPLEXA**: se `design-system/MASTER.md` existir, leia e faça um check rápido (grep pelos tokens que a feature vai precisar). Se cobre tudo, pule e registre em `gates_reusados`. Se faltar algo, anuncie:

▎ "▶ Invocando skill ui-ux-pro-max — Etapa 4: complementando o design system existente (só o que falta, não regeração completa)."

```bash
python3 ~/.claude/skills/ui-ux-pro-max/scripts/search.py "<feature description>" --design-system -f markdown
```

O resultado só sobrescreve `MASTER.md` mediante confirmação explícita do usuário.

Ao concluir: salve `etapa: 4`, `etapa_nome: "Impeccable (gate de reuso)"`.

---

### ETAPA 5 — Impeccable (gate de reuso)

**TRIVIAL**: pule, registre em `gates_reusados`.

**PADRÃO/COMPLEXA**: se `DESIGN.md` já existe e cobre o componente em questão, pule e registre. Caso contrário:

▎ "▶ Invocando skill impeccable — Etapa 5: atualizando DESIGN.md com os tokens novos."

Invoque `impeccable init`, passando só o delta gerado na Etapa 4 (não o design system inteiro) como contexto.

Ao concluir: salve `etapa: 5`, `etapa_nome: "Bibliotecas (pick-ui-library, batch)"`.

---

### ETAPA 6 — Bibliotecas (batch)

**TRIVIAL**: pule.

**PADRÃO/COMPLEXA**: verifique `package.json` primeiro. Se as libs necessárias já estão instaladas, pule e registre. Caso contrário:

▎ "▶ Invocando skill pick-ui-library — Etapa 6: uma chamada cobrindo todas as necessidades de UI da feature."

Invoque `pick-ui-library` **uma única vez**, listando todos os tipos de componente necessários de uma vez (não uma chamada por componente). Documente escolhas no UI-SPEC.md (Etapa 7) como seção "Dependências".

Ao concluir: salve `etapa: 6`, `etapa_nome: "Contrato de UI (gsd-ui-phase)"`.

---

### ETAPA 7 — Contrato de UI

Invoque `gsd-ui-phase` normalmente, com design system, DESIGN.md e libs escolhidas (ou reaproveitadas) como contexto. UI-SPEC.md deve incluir paleta, tipografia, dependências, componentes, estados de UI, acessibilidade mínima (WCAG AA) — sem mudança do original.

Ao concluir: salve `etapa: 7`, `etapa_nome: "Prototipagem (condicional)"`.

---

### ETAPA 8 — Prototipagem (condicional)

**TRIVIAL, PADRÃO com padrão visual já existente**: pule, registre `gates_reusados: +prototype`.

**COMPLEXA, ou PADRÃO com padrão visual genuinamente novo**:

▎ "▶ Invocando skill prototype — Etapa 8: construindo variantes antes de implementar."

Gere pelo menos 2 variantes genuinamente diferentes. Mostre ao usuário, aguarde escolha. Se o usuário disser "vai direto", pule mesmo em COMPLEXA e registre.

Ao concluir: salve `etapa: 8`, `etapa_nome: "Animações + taste check (fundidas)"`. Registre a variante escolhida.

---

### ETAPA 9 — Animações + taste check (fundida)

**TRIVIAL sem UI nova**: pule inteira.

Uma única invocação de agente cobrindo:
1. Mapear oportunidades de motion (o que `find-animation-opportunities` faria — lista priorizada com propriedade/duração/easing, rejeitando candidatos onde animação não agrega)
2. Anti-slop check (o que `taste-skill` faria — Design Read + dials + regras aplicadas ao mesmo UI-SPEC)

Corrija qualquer violação de taste antes de avançar. Anuncie:

▎ "▶ Etapa 9: mapeamento de motion + taste check numa passada — [N] oportunidades, [status do taste check]."

Ao concluir: salve `etapa: 9`, `etapa_nome: "Execução da UI (Onda 2)"`. Liste oportunidades de motion no contexto.

---

### ETAPA 10 — Execução da UI (Onda 2)

Para cada componente do UI-SPEC.md: `Grep` local primeiro por equivalente já implementado no projeto. Só consulte Magic MCP se não achar nada.

Invoque `gsd-execute-phase` pra Onda 2 com UI-SPEC.md e variante escolhida (se houve Etapa 8) como contexto.

Animações: se ≤3 oportunidades mapeadas, implemente na mesma invocação da execução de componentes. Se for volume grande, separe em chamada própria de `animate`, na ordem de prioridade da Etapa 9.

Ao concluir: salve `etapa: 10`, `etapa_nome: "Auditoria final (fundida)"`.

---

### ETAPA 11 — Auditoria final (fundida)

Uma única leitura dos arquivos de UI implementados, checklist combinado cobrindo o que `review-animations` (craft bar de motion) e `meta-refactor-ui` (10 checks de Refactoring UI + taste pre-flight) fariam separadamente. Corrija qualquer issue antes de avançar.

Se nenhuma animação foi implementada, pule a parte de motion do checklist.

Anuncie:

▎ "▶ Etapa 11: auditoria combinada (motion + Refactoring UI + taste) — [N] issues corrigidos."

Ao concluir: salve `etapa: 11`, `etapa_nome: "Verificação final"`.

---

### ETAPA 12 — Verificação final (nunca reduzida)

Invoque `gsd-verify-work` completo, sem exceção de tier.

Checklist mínimo:
- [ ] Back-end: testes passando
- [ ] UI: segue o DESIGN.md
- [ ] UI: estados de loading/erro/vazio implementados
- [ ] UI: variante escolhida (se houve prototipagem) foi fiel ao protótipo
- [ ] UI: auditoria da Etapa 11 sem issues abertos
- [ ] UI: acessibilidade básica (contraste WCAG AA, labels, foco, reduced-motion)
- [ ] Integração back-end ↔ UI funcionando

Ao concluir: `status: "concluido"`, informe o usuário que a feature está completa e mostre um resumo do `gates_reusados` (o que foi economizado nessa rodada).

---

## Regras Invioláveis

1. Verificação final (Etapa 12) roda sempre, completa, pra todo tier — nunca é pulada ou reduzida
2. Testes de back-end nunca são pulados, mesmo em TRIVIAL
3. Acessibilidade mínima é checada mesmo com a auditoria da Etapa 11 fundida
4. Se um gate de reuso (design-system, DESIGN.md, grafo) achar o artefato desatualizado ou ausente, suba automaticamente o tier — nunca siga com contexto faltando só pra economizar token
5. Prototipagem pulada em PADRÃO só quando o padrão visual já existe de fato — na dúvida real, gere protótipo (retrabalho custa mais que o protótipo)
6. Salve estado após cada etapa — retomada de sessão não deve reprocessar gates já resolvidos
7. Nunca escreva código de UI antes do DESIGN.md estar coberto (gerado ou reaproveitado)
8. Nunca execute Onda 2 antes da Onda 1 verificada

## Ativação

Esta skill ativa quando o usuário:
- Usa `/feature-flow-lean`
- Pede para "criar uma feature" de forma geral (substitui o feature-flow original)
- Pede para "fazer o fluxo de uma feature, mas econômico em token"
- Pede para "retomar feature-flow-lean"
