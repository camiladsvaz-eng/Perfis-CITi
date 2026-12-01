# Skills do projeto

Espaço para as skills do Claude Code deste projeto. Cada skill é uma pasta com um `SKILL.md`:

```
.claude/skills/
└── nome-da-skill/
    ├── SKILL.md        # frontmatter (name, description) + instruções
    └── ...             # scripts, templates e referências opcionais
```

Exemplo mínimo de `SKILL.md`:

```markdown
---
name: nome-da-skill
description: Quando usar esta skill (o Claude usa isto para decidir se ela se aplica).
---

Instruções passo a passo...
```

Ideias de skills para este projeto: mapear novos apelidos de colunas, validar uma planilha
antes de importar, gerar relatório de perfis, anonimizar dados para testes.
