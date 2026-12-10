# Catálogo Nitron — motor por trás do Canva

Dois catálogos a partir da mesma planilha mestre:

| | Catálogo padrão (impresso) | Revista digital |
|---|---|---|
| Preço | **nunca** | sim, com variações (aba `Precos`) |
| Foto | produto recortado, fundo limpo | ambientada por IA, com **Product Lock** |
| Diagramação | Canva (modelos de marca) | Canva (modelos de marca) |

## Planilha mestre
Gerada a partir da `Nitron_Produtos_V4.xlsx` (635 SKUs). Não fica no repositório.
CATEGORIA e PAGINA foram congeladas em valor (na V4 eram fórmulas para outro arquivo,
`Matriz_SKU`). Colunas novas: ATIVO, NO_CATALOGO_PADRAO, NA_REVISTA, REVISTA_DESTAQUE,
CHAMADA_REVISTA, TIPO_FOTO, FOTO_ARQUIVO, FOTO_FUNDO_PRETO, CENARIO_IA.
Aba `Precos` em formato longo: uma linha por referência × variação (Lista, Atacado,
Campanha...), com PRECO_DE para "de/por" e QTD_MINIMA. O catálogo padrão nunca lê essa aba.
137 SKUs são transparentes/fumê e precisam de foto dupla (fundo branco + fundo preto).

## Product Lock — `product_lock/`
A IA desenha só o ambiente. O produto é sempre a foto original, colada por último.

```
foto original ─► recorte (rembg) ou matting branco/preto (transparente)
             ─► rascunho: produto sobre cinza
             ─► IA (Gemini) desenha o ambiente em volta       [modo guiado]
                 ou cena vazia + sombra sintética              [modo vazio, risco zero]
             ─► cola a camada original por cima (travar)
             ─► laudo: APROVADO / REVISAR / REPROVADO + painel para aprovação humana
```

Checagens do laudo (`verify.py`):
1. **identidade_pixel** — o final é exatamente "camada original sobre o fundo", pixel a
   pixel (vale para transparente). Falhou = REPROVADO.
2. **delta_e** — desvio de cor depois de exportar em JPEG.
3. **sobra_ia** — a IA redesenhou o produto maior que o original e sobrou borda em volta.
4. **deriva** — a IA deslocou o produto.

Testado com imagens sintéticas: opaco e transparente (APROVADO), tampa alterada
(REPROVADO), produto 8% maior pela IA (REVISAR), deslocamento (REVISAR), IA fiel (APROVADO).
Ainda não testado com fotos reais nem com o Gemini de verdade.

```bash
pip install -r requirements.txt
python -m product_lock.pipeline --foto 062.012.086.jpg --cena cozinha --saida saida/
python -m product_lock.pipeline --foto 233.012.001.jpg --foto-preto 233.012.001_preto.jpg
GEMINI_API_KEY=... python -m product_lock.pipeline --foto X.jpg --backend gemini --modo guiado
```

Cenas: cozinha, banheiro, lavanderia, organizacao, mesa_posta, estudio (ou texto livre).

## Falta
- Fotos reais (estão na rede interna da Nitron).
- Chave do Gemini para o backend `gemini` (hoje só o `local` foi testado).
- Canva: conectar e montar os modelos de marca (padrão e revista) com campos de autopreenchimento.
- Lote: rodar a planilha inteira e gerar o CSV de autopreenchimento do Canva.
