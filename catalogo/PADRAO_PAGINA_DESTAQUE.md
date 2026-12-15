# Padrão — Página Destaque (Catálogo Nitron 2027)

Referência: pág. 2 do design Canva `DAHdXPVb_z8` (Caixa Organizadora Rattan, Areia).
Medido em 14/12/2026 direto dos elementos do Canva.

## Formato

- Página 813 × 1077 px = **215 × 285 mm** (205 × 275 corte + 5 mm de sangria em cada lado).
- 1 mm ≈ 3,78 px. A sangria tem ~19 px.
- O texto "GUIA CORTE 205x275 – apagar antes de exportar" fica fora da área útil e sai antes do PDF.

## Foto

- **Full screen**: um retângulo travado (`isLocked`) de 0,0 a 813 × 1077, com a foto como preenchimento.
  A imagem passa da página na vertical (813 × 1220, top −130) para preencher a sangria sem barra.
- Foto **ambientada** (cenário real: piso, parede, planta, manta), com a família inteira na cena,
  peças abertas mostrando conteúdo, e **espaço vazio no topo esquerdo para o título** e
  **na faixa de baixo para o rodapé técnico**.
- Alt text da foto segue o código do arquivo: `... (P006_T1_F001_v1)`.
- Obs.: há uma segunda imagem (`MAHdW7aBpJ0`) no fundo da página, escondida atrás do retângulo.
  É redundante.

## Tipografia (5 famílias, identificadas pelo fontRef do Canva)

| Papel | fontRef | Peso | Tamanho | Entrelinha | Tracking | Cor | Posição |
|---|---|---|---|---|---|---|---|
| Título PT | `YAFdJld5jms` | bold | **41 pt** | 1,05 | −0,01 | #1F1F1F | left 48, top 76, largura 444 → quebra em 2 linhas |
| Subtítulo EN / ES | `YAGfpQ5_MC8` | light | 11 pt | 1,5 | −0,01 | #222222 | logo abaixo do título, EN numa linha, ES na outra |
| Litragem na foto | `YAFcfr0ZwUA` | light | **29,3 pt** | 1,5 | −0,01 | #1A1A1A | junto de cada peça na foto |
| Medida na foto | `YAFdJsMWVVc` | regular | 9 pt | 1,5 | −0,01 | #1A1A1A | ~30 px abaixo da litragem, mesmo alinhamento à esquerda |
| Rodapé: litragem | `YAFdJsMWVVc` | semibold | 13,3 pt | 1,5 | −0,01 | #1A1A1A | top 918 |
| Rodapé: referência | `YAFcfr0ZwUA` | bold | 9 pt | 1,5 | −0,01 | #1A1A1A | top 933 |
| Nome da cor | `YAFdtQi73Xs` | ultrabold | 19 pt | 1,5 | **+0,10** | #1F1F1F | CAIXA ALTA, à direita das colunas (left 529, top 952) |
| Fólio (nº página) | `YAFdJsMWVVc` | semibold | 11 pt | 1,5 | −0,01 | #1F1F1F | left 40, top 1024 |

Regras:
- Título só em PT. EN e ES vão no subtítulo, pequenos e light.
- Medida sempre no formato `C × L × A cm`, com vírgula decimal e "×" (não "x").
- Litragem com vírgula decimal (`4,5L`), sem espaço antes do L.

## Rodapé técnico (bloco de colunas)

- Uma coluna por tamanho, ordenadas do **maior para o menor**, da esquerda para a direita (16L · 8L · 4L · 2L).
- Coluna = litragem (semibold 13,3) → referência (bold 9) → código de barras.
- Colunas em left 48,23 / 168,6 / 289,0 / 409,4 → **passo de 120,4 px (31,8 mm)**.
- Código de barras: retângulo de **100 × 38 px (26,5 × 10 mm)** com a imagem do EAN-13 recortada dentro.
  Alt text no formato `EAN <13 dígitos> ref <referência>`.
- O nome da cor fica na mesma faixa, à direita do bloco, alinhado ao meio dos códigos de barras.

## Checklist antes de fechar uma Página Destaque

1. **Referência completa** no formato `NNN.012.NNN`, sem `XX`. Conferir no Sankhya
   (`AD_VW_COM_CADPRODUTOS`), nunca truncada.
2. **EAN da própria referência e da própria cor**, cada coluna com o seu. Puxar `EAN13` da
   mesma view e conferir `EAN13_SITUACAO = 'OK'`.
3. **A cor da foto existe no cadastro.** Cor de lançamento (selo NOVA COR) pode ainda não ter
   venda, mas precisa ter ref `.NNN.` e EAN cadastrados antes de fechar a página.
4. A embalagem (`.006.` / `.012.`) é a de canal, a mesma usada nas páginas de variação.
5. **Margem única de 48,23 px (~7,7 mm do corte)** para título, subtítulo, rodapé, fólio e,
   espelhada à direita, para o selo (borda direita em 764,77 px).
6. Remover a guia de corte antes de exportar.

## Código de barras — decisão de design (14/12/2026)

- **Formato achatado é escolha do layout, não erro.** Manter o retângulo de 100 × 38 px com a
  imagem recortada dentro (imageBox 102,06 × 51,67, top −6,05, left −1). A versão em 80% da GS1
  foi testada e recusada: aumenta o branco sem ganho visual.
- Selo de novidade (ex.: "NOVA COR") vai no canto superior direito, na margem de 48,23 px.

---

# Padrão — Página Destaque 2 (variação de cores)

Referência: pág. 5 do design (Caixa Org. Baixa Rattan), aplicado em 15/12/2026. Mesma família da pág. 3.

- Foto full screen com prateleiras: uma cor por prateleira, tamanhos do maior para o menor.
- Abaixo (ou acima) de cada prateleira, o **mesmo bloco do rodapé da Destaque 1**:
  - colunas em left 48,23 / 168,6 / 289,0 / 409,4 (passo 120,4 px);
  - litragem `YAFdJsMWVVc` semibold 13,3 → ref `YAFcfr0ZwUA` bold 9 (+14,84 px) →
    código de barras 100 × 38 px achatado (+26,46 px);
  - texto em #1A1A1A (ref em preto, não cinza).
- Nome da cor: `YAFdtQi73Xs` ultrabold 19, tracking +0,10, CAIXA ALTA, #1F1F1F, a ~23 px da
  última coluna, centrado na altura do código de barras. **Sem etiqueta/pílula de cor.**
- Página ímpar: fólio, "Nitron" e "VARIAÇÃO DE CORES" alinhados a 48,23 px da borda direita.
- A aba lateral "CATEGORIA ORGANIZAÇÃO" sangra de propósito; o aviso de sobreposição do Canva
  nela é falso positivo.

## Regra de trabalho

O usuário autorizou (15/12/2026): **aplicar e salvar as edições no Canva sem pedir confirmação.**
