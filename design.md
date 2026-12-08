---
name: "Casa Organizada"
description: "Sistema de design limpo, acolhedor e de alto contraste para o sistema comunitário Casa Organizada, focado em acessibilidade e facilidade de uso."
---

## Overview

O **Casa Organizada** é um sistema web comunitário voltado para coordenadores e voluntários de ONGs, igrejas e associações de bairro com pouca experiência em tecnologia. O visual é limpo, acolhedor e altamente legível, inspirado na clareza estrutural do **shadcn/ui** com tons naturais e quentes. Cada tela prioriza poucos cliques, textos diretos em português do Brasil, alvos de toque generosos (44px de altura) e contraste elevado para leitura confortável tanto no computador quanto no celular.

## Colors

A paleta combina o verde institucional acolhedor (`#1F6F5C`) com um fundo quente em off-white (`#F6F4EF`) e superfícies brancas (`#FFFFFF`) para cards e tabelas. Bordas nítidas (`#D5D9DD`) definem a estrutura sem depender de sombras pesadas, mantendo o foco no conteúdo.

- **Primary (`#1F6F5C`):** Cor institucional usada na barra superior, botões principais e links ativos, sempre com texto branco (`#FFFFFF`).
- **Background (`#F6F4EF`):** Fundo geral das páginas, trazendo conforto visual e reduzindo o cansaço em telas claras.
- **Surface (`#FFFFFF`):** Cartões, formulários e tabelas, garantindo destaque claro sobre o fundo creme.
- **Text (`#1F2933`):** Texto principal com alto contraste para leitura fácil.

```yaml
colors:
  primary: "#1F6F5C"
  on-primary: "#FFFFFF"
  primary-hover: "#17594A"
  primary-container: "#E6F2EE"
  on-primary-container: "#0F3D32"
  secondary: "#3E4C59"
  on-secondary: "#FFFFFF"
  background: "#F6F4EF"
  on-background: "#1F2933"
  surface: "#FFFFFF"
  on-surface: "#1F2933"
  surface-subtle: "#F9F8F5"
  on-surface-muted: "#52606D"
  border: "#D5D9DD"
  outline: "#D5D9DD"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
  error-container: "#FFEDEA"
  on-error-container: "#410002"
  success: "#1F6F5C"
  on-success: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
```

## Typography

Toda a interface utiliza a família **Inter**, escolhida pela excelente legibilidade em telas digitais, abertura clara dos caracteres e suporte a algarismos tabulares (`tabular-nums`) para contagens, datas e relatórios.

```yaml
typography:
  metric-lg:
    fontFamily: "Inter"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.3px
  headline-md:
    fontFamily: "Inter"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: -0.1px
  body-md:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

O layout segue um grid fluido responsivo com largura máxima de `1120px` centralizada no desktop e margem lateral de `16px` no celular / `24px` no desktop. O espaçamento é generoso para evitar cliques acidentais, com campos de formulário e botões padronizados em `44px` de altura mínima (`min-h-[44px]`).

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

A hierarquia visual é construída por contraste de superfície (`#FFFFFF` sobre `#F6F4EF`) e bordas nítidas de `1px` na cor `#D5D9DD`. Sombras são mantidas sutis apenas em cartões de destaque como o login, preservando uma estética plana, limpa e compatível com `shadcn/ui`.

## Shapes

Os cantos arredondados variam entre `6px` e `8px`, equilibrando acolhimento com organização estrutural. Botões, campos de texto e seletores usam `6px` (`rounded-sm` / `rounded`), enquanto cards e tabelas usam `8px` (`rounded-md` / `rounded-lg`).

```yaml
rounded:
  sm: 6px
  DEFAULT: 6px
  md: 8px
  lg: 8px
  full: 9999px
```

## Motion & Micro-interaction

As transições são rápidas e discretas, reforçando o feedback de clique e foco sem distrair o usuário. Nenhum elemento se move de forma decorativa.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tom de voz:** Claro, respeitoso e direto, em português do Brasil acessível. Evita termos técnicos em inglês ou jargões administrativos.
- **Capitalização:** Frase padrão (apenas a primeira palavra em maiúscula e nomes próprios), facilitando a leitura rápida.
- **Botões e ações:** Verbos diretos que explicam o resultado (`Entrar`, `Cadastrar família`, `Registrar atendimento`, `Salvar`, `Ver histórico`, `Imprimir / exportar`).
- **Datas e números:** Datas no formato brasileiro (`DD/MM/AAAA`) e números com algarismos tabulares em tabelas e indicadores.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
