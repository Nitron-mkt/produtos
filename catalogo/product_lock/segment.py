"""Recorte do produto: gera a camada protegida (RGBA) a partir da foto original.

Dois caminhos:
- `recortar(foto)`: modelo de segmentação (rembg). Para plástico opaco.
- `recortar_transparente(foto_fundo_branco, foto_fundo_preto)`: matting por triangulação
  (Smith & Blinn). Para cristal/transparente: exige as duas fotos com câmera e luz fixas.
  A transparência real sai da diferença entre os dois fundos, não de um palpite de IA.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

_SESSOES: dict[str, object] = {}
MODELO_PADRAO = "isnet-general-use"


def _sessao(modelo: str):
    from rembg import new_session

    if modelo not in _SESSOES:
        _SESSOES[modelo] = new_session(modelo)
    return _SESSOES[modelo]


def recortar(foto: Image.Image, modelo: str = MODELO_PADRAO) -> Image.Image:
    """Devolve RGBA cujos pixels RGB são EXATAMENTE os da foto; só o alfa é calculado."""
    from rembg import remove

    foto = foto.convert("RGB")
    mascara = remove(foto, session=_sessao(modelo), only_mask=True, post_process_mask=True)
    mascara = mascara.convert("L").resize(foto.size)
    rgba = foto.copy()
    rgba.putalpha(mascara)
    return rgba


def recortar_transparente(fundo_branco: Image.Image, fundo_preto: Image.Image) -> Image.Image:
    """Matting por triangulação: C_b = a*F, C_w = a*F + (1-a)*255  ->  a = 1 - (C_w - C_b)/255."""
    w = np.asarray(fundo_branco.convert("RGB"), dtype=np.float32)
    b = np.asarray(fundo_preto.convert("RGB"), dtype=np.float32)
    if w.shape != b.shape:
        raise ValueError("As duas fotos precisam ter o mesmo tamanho (câmera fixa).")
    alfa = 1.0 - (w - b).mean(axis=2) / 255.0
    alfa = np.clip(alfa, 0.0, 1.0)
    # cor do objeto desmultiplicada: F = C_b / a
    with np.errstate(divide="ignore", invalid="ignore"):
        cor = np.where(alfa[..., None] > 1e-3, b / alfa[..., None], 0)
    cor = np.clip(cor, 0, 255).astype(np.uint8)
    rgba = np.dstack([cor, (alfa * 255).round().astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA")


def enquadrar(rgba: Image.Image, margem: int = 4) -> Image.Image:
    """Corta a camada no retângulo do produto (sem reamostrar pixels)."""
    caixa = rgba.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not caixa:
        raise ValueError("Recorte vazio: o modelo não encontrou o produto na foto.")
    x0, y0, x1, y1 = caixa
    return rgba.crop((max(0, x0 - margem), max(0, y0 - margem),
                      min(rgba.width, x1 + margem), min(rgba.height, y1 + margem)))
