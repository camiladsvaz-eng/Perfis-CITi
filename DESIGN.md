---
name: Perfis CITi
description: Ferramenta de trabalho vestida de CITi night - preto-verde, verde #50E078, Poppins, densidade de operação.
colors:
  night: "#030504"
  surface: "#0A100D"
  surface-recessed: "#07100C"
  surface-raised: "#0F1A14"
  line: "#24332B"
  signal-green: "#50E078"
  signal-green-hover: "#6BEA8E"
  on-signal: "#04140B"
  green-deep: "#3E6B52"
  green-muted: "#2B7A43"
  ink: "#F2F5F3"
  ink-soft: "#E3EAE6"
  muted: "#A9B5AF"
  dim: "#71877C"
  error: "#FF8C7A"
  area-1: "#45B164"
  area-2: "#A780E6"
  area-3: "#CD8800"
  area-4: "#1AA2EB"
  area-5: "#E66E68"
  area-6: "#00B3B5"
  area-7: "#96A212"
  area-8: "#D76FAD"
  ramp-1: "#50E078"
  ramp-2: "#E3EAE6"
  ramp-3: "#A9B5AF"
  ramp-4: "#7F948A"
  ramp-5: "#5A7466"
typography:
  display:
    fontFamily: "Poppins, Arial, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Poppins, Arial, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Poppins, Arial, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Open Sans, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Poppins, Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.2
  numeric:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "0.8125rem"
    fontWeight: 500
    fontFeature: "tnum"
rounded:
  control: "12px"
  card: "18px"
  cell: "14px"
  dialog: "24px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.signal-green}"
    textColor: "{colors.on-signal}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 20px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.signal-green-hover}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0 20px"
    height: "44px"
  button-secondary-hover:
    backgroundColor: "{colors.surface-raised}"
  input-field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "44px"
  profile-card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "16px"
  profile-card-hover:
    backgroundColor: "{colors.surface-raised}"
  team-cell:
    backgroundColor: "{colors.surface-recessed}"
    textColor: "{colors.ink}"
    rounded: "{rounded.cell}"
    size: "72px"
  chart-panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.card}"
    padding: "20px 22px 22px"
---

# Design System: Perfis CITi

## Overview

**Creative North Star: "A Bancada do CITi"**

Uma ferramenta de trabalho vestida de CITi night. A identidade entra como paleta, tipo e densidade; a navegação e os controles ficam padrão e legíveis (abas, busca, selects, grade de cards, modal). A marca é texto: "CITi" em Poppins 700 ao lado de "Perfis". O logo oficial não está no projeto e não é desenhado.

O fundo é preto-verde quase puro, as superfícies sobem em degraus mínimos de verde escuro e as linhas de 1,5px fazem o trabalho que sombras fariam. Um halo verde difuso no canto inferior direito da página ecoa o fundo de conteúdo da marca. O verde #50E078 é o sinal: ação primária, aba ativa, foco e o dado em destaque.

O gesto próprio é a célula da tabela periódica do time: iniciais como símbolo, semestre de entrada como número atômico, cor por área.

**Key Characteristics:**
- Escuro por identidade, não por moda: toda superfície é derivada de #030504.
- Verde só como sinal; cores de área só para área.
- Pílulas para ações, 12px para campos, 18px para cards.
- Linhas de 1,5px em vez de sombras para estrutura.
- Números em JetBrains Mono tabular, texto em Open Sans, títulos e rótulos em Poppins.

## Colors

Um preto-verde com um único verde de sinal, oito matizes de dataviz para áreas e uma rampa de verde para o resto.

### Primary
- **Verde Sinal** (#50E078): botão primário, aba ativa, anel de foco, link, o maior valor em gráfico de magnitude, seleção de texto. Texto sobre ele é sempre **Tinta Sobre Sinal** (#04140B). Hover do primário: #6BEA8E.
- **Verde Fundo** (#3E6B52): borda em hover de cards, controles e botões; borda tracejada da zona de soltar.
- **Verde Apagado** (#2B7A43): barras de magnitude que não são o máximo.

### Secondary (cores de área)
A cor de uma área é a posição dela na lista de áreas ordenada pelo servidor (`area-1` a `area-8`, módulo 8), igual em qualquer navegador. Oito matizes validadas para fundo escuro: #45B164, #A780E6, #CD8800, #1AA2EB, #E66E68, #00B3B5, #96A212, #D76FAD (`area-1` a `area-8`). Colorem a borda e o tom da célula, o ponto do chip e as fatias/barras quando o agrupamento é por área. "Não informado" usa **Cinza Verde** (#71877C, o mesmo `dim`).

### Tertiary (rampa de categoria)
`ramp-1` a `ramp-5` (#50E078, #E3EAE6, #A9B5AF, #7F948A, #5A7466): verde da marca na maior fatia e cinzas graduados nas demais, para cargo, período e tempo em roscas e legendas. A rosca mostra no máximo 5 entradas (4 mais "Outros" quando há mais); `ramp-5` é também a fatia "Outros". Não são matizes de área.

### Neutral
- **Noite** (#030504): fundo da página, topo, backdrop do diálogo (a 82%).
- **Superfície** (#0A100D): cards, campos, painéis, diálogo.
- **Superfície Rebaixada** (#07100C): bloco de filtro personalizado e fundo da célula.
- **Superfície Elevada** (#0F1A14): hover de cards, linhas de lista, tooltip, aviso.
- **Linha** (#24332B): toda divisória e borda de 1,5px.
- **Tinta** (#F2F5F3) / **Tinta Suave** (#E3EAE6): texto principal e secundário forte.
- **Mudo** (#A9B5AF) / **Apagado** (#71877C): texto de apoio, rótulos de tabela, placeholder.
- **Erro** (#FF8C7A): erros, avisos de importação, hover destrutivo.

### Named Rules
**The Area Color Rule.** As oito cores de área só significam área. Cargo, período e tempo usam a rampa de verde e cinzas; barras e colunas de magnitude usam verde sinal no maior valor e Verde Apagado nos demais.
**The Green Is Signal Rule.** O verde #50E078 marca o que é acionável ou selecionado. Não é decoração de superfície.
**The Not Color Alone Rule.** Cor nunca carrega sozinha: toda série tem rótulo, valor e versão em tabela.

## Typography

**Display/Label Font:** Poppins (Arial) - pesos 500, 600, 700
**Body Font:** Open Sans (Arial) - peso 400
**Mono Font:** JetBrains Mono - peso 500, só números e códigos

**Character:** Poppins dá a voz geométrica da marca nos títulos, abas, botões e rótulos; Open Sans mantém o texto corrido neutro e legível; mono aparece só onde o número precisa alinhar.

### Hierarchy
- **Display** (600, 1.75rem, 1.15): título de página (h1) e nome no perfil.
- **Headline** (600, 1.5rem, 1.2): h2.
- **Title** (600, 1.0625rem, 1.25): nome no card, h3.
- **Body** (400, 1rem, 1.55): texto corrido; cargo em .9375rem, apoio em .8125rem.
- **Label** (500, .8125rem, 1.2): rótulos de campo, chips, abas (1rem), cabeçalhos de tabela (.75rem, Apagado, sem caixa alta).
- **Numeric** (JetBrains Mono 500, .8125rem, tabular): valores de gráfico, número atômico da célula (.6875rem), exemplos do mapeamento.

### Named Rules
**The Mono Is For Numbers Rule.** JetBrains Mono nunca é usada em texto corrido nem em títulos.
**The Sentence Case Rule.** Rótulos e cabeçalhos ficam em caixa normal; a hierarquia vem de peso, tamanho e cor.

## Layout

Largura máxima de 1320px, margens laterais `clamp(16px, 3vw, 40px)`. Topo fixo de 72px com marca, abas e ação primária à direita. A página tem 32px acima e 96px abaixo. Ritmo em múltiplos de 4: 8, 12, 16, 24, 32.

A lista é uma grade `auto-fill` de cards de no mínimo 320px com 16px de vão; o dashboard usa painéis de no mínimo 440px. A barra de filtros é uma grade de busca, dois selects e ação. Abaixo de 860px os filtros passam a duas colunas, o diálogo vira coluna única e a arte decorativa sobe para o topo; abaixo de 640px a grade vira uma coluna e as abas ocupam uma linha própria de 44px.

## Elevation & Depth

Camadas tonais: cada degrau de superfície é um verde-escuro um pouco mais claro, e as bordas de 1,5px estruturam. Sombras existem só em elementos que flutuam sobre a página.

### Shadow Vocabulary
- **Diálogo** (`box-shadow: 0 30px 80px rgba(0,0,0,.6)`): modal do perfil.
- **Flutuante** (`box-shadow: 0 8px 24px rgba(0,0,0,.5)`): tooltip de gráfico; o aviso usa `0 12px 32px rgba(0,0,0,.5)`.

### Named Rules
**The Line Before Shadow Rule.** Cards, campos e painéis em repouso não têm sombra. Hover em card muda a borda para verde fundo, clareia a superfície e sobe 2px.

## Shapes

Pílula (999px) para botões, abas segmentadas, aviso e ícones-botão circulares. Campos a 12px. Cards e painéis a 18px, células a 14px (22px na versão grande de 128px), diálogo a 24px. Bordas de 1,5px em Linha (2px na célula grande); a célula leva a borda na cor da área. Zona de soltar com borda tracejada de 1,5px.

## Components

### Buttons
- **Shape:** pílula (999px), 44px de altura (36px na variante pequena), Poppins 600 .9375rem.
- **Primary:** Verde Sinal com texto #04140B, padding 0 20px; hover #6BEA8E.
- **Secondary:** Superfície com borda Linha; hover borda Verde Fundo e fundo Elevada. Variante de perigo troca a borda e o texto para Erro em hover.
- **Focus / Active:** anel de 3px em Verde Sinal com offset de 2px; ativo desce 1px. Desabilitado a 45%.

### Inputs / Fields
- **Style:** 44px, Superfície, borda 1,5px Linha, raio 12px; placeholder em Apagado; ícone de busca à esquerda; seta de select em SVG embutido.
- **Focus:** o mesmo anel verde de 3px; hover muda a borda para Verde Fundo. Rótulo sempre visível acima, Poppins 500 .8125rem em Mudo.

### Navigation
- Abas Poppins 500 em Mudo; a ativa fica em Tinta com sublinhado de 3px em Verde Sinal sobre a linha do topo. Transição de cor de 200ms.

### Cards / Containers
- **Perfil:** grade de célula de 72px e texto, padding 16px, raio 18px; nome Poppins 600, cargo em Mudo, chip de área, tempo em Apagado.
- **Painel de gráfico:** Superfície, borda Linha, raio 18px, padding 20px 22px 22px; ferramentas em controle segmentado de pílula (ativo em Verde Sinal) e botões circulares de 32px.

### Team Cell (componente próprio)
Célula quadrada de 72px: iniciais Poppins 600 como símbolo, semestre de entrada em mono no canto superior esquerdo como número, borda na cor da área sobre um tom de 16% dela misturado à Superfície Rebaixada. Com foto, a imagem cobre a célula. Versão de 128px no diálogo, onde o bloco de identidade (nome, cargo, chip de área) fica ao lado da foto e as ações de foto ficam sob o chip de área.

### Assets
`static/img/curvas.jpg`: raster decorativo das telas vazia e de importação, recortado da capa do artefato de marca do usuário, sem o logo, com comentário de proveniência embutido no arquivo. Aparece com máscara em degradê e nunca carrega informação.

### Charts
Barras horizontais, colunas e rosca em CSS/SVG puro. O subtítulo do painel, em Mudo .8125rem, resume o dado: "Mais comum: X · N pessoas" (empate: "Empate · N pessoas cada"). Linhas e fatias têm hover com fundo Elevada e brilho de 1,18; toda série tem rótulo, valor em mono e tabela equivalente.

## Do's and Don'ts

### Do:
- **Do** derivar toda superfície da escala #030504, #07100C, #0A100D, #0F1A14 e toda divisória de #24332B a 1,5px.
- **Do** usar #04140B como texto sobre Verde Sinal.
- **Do** manter o anel de foco de 3px em Verde Sinal em todo controle.
- **Do** mostrar números tabulares em JetBrains Mono.
- **Do** manter cores e tipografia como tokens no bloco `:root` para a marca poder ser trocada em um lugar.

### Don't:
- **Don't** desenhar ou aproximar o logo do CITi; a marca é o texto "CITi Perfis" até o arquivo oficial existir.
- **Don't** usar as cores de área para categorias que não são área.
- **Don't** usar Verde Sinal como preenchimento decorativo de superfície.
- **Don't** transmitir informação só por cor; acompanhe de rótulo, valor ou tabela.
- **Don't** usar o painel admin cinza e neutro como referência: o produto é CITi night, não um template.
