# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack
Confirmado com o usuário: FastAPI (API) + HTML/CSS/JS puro servido pelo mesmo processo, sem build. Pasta do front: `src/perfis/web/`.

## Users
Gestão de pessoas e diretoria do CITi. Consultam o time no desktop, no escritório: acham alguém por nome, área ou tempo de casa, abrem o perfil completo e acompanham a composição do CITi num dashboard. Uma pessoa por vez sobe a planilha de membros (.xlsx ou .csv), em geral poucas vezes por semestre.

## Product Purpose
Banco de perfis do CITi. Recebe uma planilha, reconhece as colunas mesmo com nomes diferentes e cria um perfil por pessoa (iniciais ou foto, nome, cargo, área). Sucesso: a planilha vira perfis consultáveis em minutos, sem edição manual, e as perguntas "quantos somos por área?", "em que período da faculdade estamos?" e "como se distribuem os cargos?" respondem a um olhar.

## Positioning
Ferramenta interna, feita para a planilha que o CITi já tem: o mapeamento de colunas aceita nomes variados e mostra o que foi reconhecido antes de gravar. O tempo na empresa é contado em semestres de entrada (2022.1, 2022.2), a unidade em que o CITi pensa.

## Operating Context
- Entrada: planilha .xlsx/.csv com colunas como nome, e-mail, telefone, cargo, área, semestre de entrada (ex.: 2022.2) e período cursando; colunas extras viram campos do perfil.
- Semestre de entrada: `.1` = primeiro semestre (jan–jun), `.2` = segundo (jul–dez). Tempo na empresa = semestre atual menos semestre de entrada, em anos.
- Fotos de perfil são enviadas pessoa a pessoa, depois da importação.
- Rodar local nesta etapa; sem login.

## Capabilities and Constraints
- Importar .xlsx/.csv com prévia do mapeamento de colunas (campo reconhecido x campo extra) e correção manual antes de gravar.
- Reimportar atualiza pessoas existentes (chave: e-mail; sem e-mail, nome) em vez de duplicar.
- Lista de cards (iniciais ou foto, nome, cargo, área), busca por nome, filtro por área e por tempo na empresa.
- Perfil completo ao clicar no card, com upload/troca/remoção de foto (jpeg, png ou webp, até 5 MB).
- Aba Dashboard com gráficos configuráveis: pessoas por área, período cursando, distribuição de cargos, tempo na empresa; o usuário escolhe o agrupamento e o tipo de gráfico.
- Em aberto: autenticação (dados pessoais na planilha) antes de qualquer publicação; edição e exclusão de perfis.

## Brand Commitments
O usuário vai informar as cores e o logo oficiais do CITi. Até lá a interface usa uma identidade neutra, com todas as cores e a tipografia em tokens de um único arquivo, prontos para troca. Nenhum logo foi inventado.

## Evidence on Hand
Nenhuma planilha real nem fotos. Os exemplos em `data/` são sintéticos (nomes fictícios) e devem ser rotulados como tal. Não inventar métricas do CITi.

## Product Principles
1. A planilha manda: o sistema se adapta às colunas, não o contrário, e mostra o que entendeu antes de gravar.
2. Achar uma pessoa leva segundos: busca e filtros sempre à vista, resultado imediato.
3. O gráfico responde a uma pergunta; o usuário escolhe a pergunta.
4. Dados pessoais são tratados com cuidado: nada sai da máquina, nada é publicado sem decisão explícita.

## Accessibility & Inclusion
WCAG AA: contraste, foco visível, rótulos em todos os controles, navegação por teclado (cards e modal), `prefers-reduced-motion`. Todo gráfico tem versão em tabela e não depende só de cor.
