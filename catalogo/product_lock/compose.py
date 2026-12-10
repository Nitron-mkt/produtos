"""Composição: o passo que garante o Product Lock.

Regra única: os pixels do produto na imagem final são copiados da foto original.
Nenhum pixel do produto sai do modelo de IA. A IA contribui só com o que está fora
da máscara (ambiente, sombra, reflexo na bancada).
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image, ImageFilter


@dataclass
class Posicao:
    x: int
    y: int
    escala: float = 1.0  # escala aplicada à camada protegida ANTES de colar (uma vez, documentada)


def posicao_padrao(canvas: tuple[int, int], produto: tuple[int, int],
                   ocupacao: float = 0.55, linha_apoio: float = 0.80) -> Posicao:
    """Centraliza o produto com a base apoiada em `linha_apoio` da altura do canvas."""
    cw, ch = canvas
    pw, ph = produto
    escala = min(cw * ocupacao / pw, ch * ocupacao / ph)
    w, h = int(pw * escala), int(ph * escala)
    return Posicao(x=(cw - w) // 2, y=int(ch * linha_apoio) - h, escala=escala)


def camada_escalada(rgba: Image.Image, escala: float) -> Image.Image:
    if abs(escala - 1.0) < 1e-6:
        return rgba
    w, h = max(1, round(rgba.width * escala)), max(1, round(rgba.height * escala))
    return rgba.resize((w, h), Image.LANCZOS)


def rascunho(canvas: tuple[int, int], camada: Image.Image, pos: Posicao,
             cinza=(128, 128, 128)) -> Image.Image:
    base = Image.new("RGB", canvas, cinza)
    base.paste(camada, (pos.x, pos.y), camada)
    return base


def sombra_contato(canvas: tuple[int, int], camada: Image.Image, pos: Posicao,
                   intensidade: float = 0.45) -> Image.Image:
    """Sombra elíptica sob a base, para o modo 'vazio' (cena sem produto)."""
    w, h = canvas
    s = Image.new("L", canvas, 0)
    alfa = np.asarray(camada.getchannel("A"))
    linhas = np.where(alfa.max(axis=1) > 20)[0]
    if len(linhas) == 0:
        return s
    base_y = pos.y + int(linhas[-1])
    cols = np.where(alfa[linhas[-1] - min(10, len(linhas) - 1):linhas[-1] + 1].max(axis=0) > 20)[0]
    x0, x1 = pos.x + int(cols.min()), pos.x + int(cols.max())
    from PIL import ImageDraw

    d = ImageDraw.Draw(s)
    altura = max(6, (x1 - x0) // 10)
    d.ellipse([x0 - 6, base_y - altura // 2, x1 + 6, base_y + altura // 2], fill=int(255 * intensidade))
    return s.filter(ImageFilter.GaussianBlur(altura * 0.8))


def localizar(cena_ia: Image.Image, camada: Image.Image, pos: Posicao,
              busca: float = 0.15) -> tuple[int, int, float]:
    """Acha onde a IA deixou o produto (pode ter deslocado). Devolve (x, y, score)."""
    cena = cv2.cvtColor(np.asarray(cena_ia), cv2.COLOR_RGB2GRAY)
    prod = cv2.cvtColor(np.asarray(camada.convert("RGB")), cv2.COLOR_RGB2GRAY)
    mask = (np.asarray(camada.getchannel("A")) > 128).astype(np.uint8) * 255
    ph, pw = prod.shape
    mx, my = int(pw * busca), int(ph * busca)
    x0, y0 = max(0, pos.x - mx), max(0, pos.y - my)
    x1, y1 = min(cena.shape[1], pos.x + pw + mx), min(cena.shape[0], pos.y + ph + my)
    janela = cena[y0:y1, x0:x1]
    if janela.shape[0] < ph or janela.shape[1] < pw:
        return pos.x, pos.y, 0.0
    res = cv2.matchTemplate(janela, prod, cv2.TM_CCORR_NORMED, mask=mask)
    res = np.nan_to_num(res, nan=0.0, posinf=0.0, neginf=0.0)
    _, score, _, loc = cv2.minMaxLoc(res)
    return x0 + loc[0], y0 + loc[1], float(score)


def fundo(cena: Image.Image, sombra: Image.Image | None = None) -> Image.Image:
    """Cena + sombra sintética: tudo o que fica ATRÁS do produto."""
    f = cena.convert("RGB").copy()
    if sombra is not None:
        f = Image.composite(Image.new("RGB", f.size, (20, 16, 12)), f, sombra)
    return f


def travar(fundo_img: Image.Image, camada: Image.Image, pos: Posicao) -> Image.Image:
    """Cola a camada protegida por cima do fundo. Esta é a imagem que vai para o catálogo.
    Como o produto é colado por último, nada gerado pela IA fica na frente dele."""
    final = fundo_img.convert("RGB").copy()
    final.paste(camada, (pos.x, pos.y), camada)
    return final
