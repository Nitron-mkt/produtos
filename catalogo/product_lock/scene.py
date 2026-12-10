"""Geração do cenário. A IA só desenha o AMBIENTE; o produto volta por cima depois.

Backends:
- "gemini": API do Gemini (modelo de imagem). Recebe um rascunho com o produto já
  posicionado sobre cinza neutro e devolve o ambiente desenhado em volta. Assim luz,
  sombra e contato com a superfície saem coerentes com o produto.
- "local": cenário procedural (parede + bancada). Sem custo e sem chave: serve para
  testar o fluxo de ponta a ponta e para o catálogo padrão.
"""
from __future__ import annotations

import io
import os

import numpy as np
from PIL import Image, ImageFilter

CENARIOS = {
    "cozinha": "a bright modern Brazilian kitchen, light stone countertop, soft daylight from a window on the left, shallow depth of field",
    "banheiro": "a clean modern bathroom, white tiles, light wood vanity countertop, soft diffuse daylight",
    "lavanderia": "a tidy laundry room, white cabinets, light wood shelf, soft daylight",
    "organizacao": "a minimalist closet with light wood shelves, neutral tones, soft daylight",
    "mesa_posta": "a dining table set for breakfast, linen tablecloth, warm morning light, shallow depth of field",
    "estudio": "a seamless light grey photo studio backdrop with a soft floor shadow",
}

PROMPT_GUIADO = (
    "This image shows a product placed on a flat neutral grey background. "
    "Replace ONLY the grey background with: {cena}. "
    "The product must stay EXACTLY where it is, with the same size, shape, colour, lid, "
    "texture, logo and proportions. Do not redraw, restyle, recolour, rotate or move the "
    "product. Do not add objects in front of the product or touching it. Add a natural "
    "contact shadow under it consistent with the scene lighting. Photorealistic, catalogue "
    "photography, no text, no watermark."
)

PROMPT_VAZIO = (
    "Empty {cena}. The centre of the surface is clear and empty, ready for a product to be "
    "placed. No products, no text, no watermark. Photorealistic catalogue photography."
)


def cenario_local(tamanho: tuple[int, int], linha_bancada: float = 0.62,
                  parede=(236, 232, 226), bancada=(214, 206, 196)) -> Image.Image:
    w, h = tamanho
    y = np.linspace(0, 1, h)[:, None]
    yb = int(h * linha_bancada)
    img = np.zeros((h, w, 3), dtype=np.float32)
    img[:] = np.array(parede, dtype=np.float32) * (1.02 - 0.10 * y)[..., None]
    img[yb:] = np.array(bancada, dtype=np.float32) * (0.92 + 0.10 * y[yb:])[..., None]
    img[yb - 2:yb + 1] *= 0.86  # quina da bancada
    ruido = np.random.default_rng(7).normal(0, 2.0, img.shape)
    im = Image.fromarray(np.clip(img + ruido, 0, 255).astype(np.uint8), "RGB")
    return im.filter(ImageFilter.GaussianBlur(0.6))


def _gemini_imagem(prompt: str, imagem: Image.Image | None) -> Image.Image:
    from google import genai

    cliente = genai.Client()  # lê GEMINI_API_KEY / GOOGLE_API_KEY do ambiente
    modelo = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    conteudo = [prompt] + ([imagem] if imagem is not None else [])
    resp = cliente.models.generate_content(model=modelo, contents=conteudo)
    for parte in resp.candidates[0].content.parts:
        if getattr(parte, "inline_data", None) and parte.inline_data.data:
            return Image.open(io.BytesIO(parte.inline_data.data)).convert("RGB")
    raise RuntimeError("O Gemini não devolveu imagem (possível recusa ou filtro).")


def gerar_guiado(rascunho: Image.Image, cena: str, backend: str) -> Image.Image:
    texto = CENARIOS.get(cena, cena)
    if backend == "gemini":
        out = _gemini_imagem(PROMPT_GUIADO.format(cena=texto), rascunho)
        return out.resize(rascunho.size, Image.LANCZOS)
    # local: o "cenário" é procedural e o produto é colado depois, como no modo real
    return cenario_local(rascunho.size)


def gerar_vazio(tamanho: tuple[int, int], cena: str, backend: str) -> Image.Image:
    texto = CENARIOS.get(cena, cena)
    if backend == "gemini":
        return _gemini_imagem(PROMPT_VAZIO.format(cena=texto), None).resize(tamanho, Image.LANCZOS)
    return cenario_local(tamanho)
