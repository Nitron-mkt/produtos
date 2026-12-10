"""Verificação: o cadeado só vale se for conferido. Cada imagem sai com um laudo.

Checagens:
1. identidade_pixel — final == "camada original sobre o fundo", pixel a pixel, em toda a
                      área do produto. Opaco e transparente. Falhou = REPROVADO.
2. delta_e          — desvio de cor (CIEDE2000) depois de exportar em JPEG.
3. sobra_ia         — no modo guiado, a IA desenha a versão dela do produto. Se for maior
                      que o original, sobra borda em volta. Medido na saída crua da IA.
4. deriva           — quanto a IA deslocou o produto no modo guiado.
Objeto "na frente" do produto não é possível: a camada protegida é colada por último.
"""
from __future__ import annotations

import io
from dataclasses import asdict, dataclass, field

import numpy as np
import cv2
from PIL import Image
from skimage.color import deltaE_ciede2000, rgb2lab

LIMITES = {
    "delta_e_p95": 2.0,      # < 2 = imperceptível a olho treinado
    "delta_e_max": 6.0,
    "sobra_ia_max": 0.02,    # fração da área do produto que a IA desenhou fora do contorno
    "deriva_px_max": 0.03,   # fração do maior lado do produto
}


@dataclass
class Laudo:
    status: str = "APROVADO"
    identidade_pixel: bool = True
    pixels_diferentes: int = 0
    delta_e_p95: float = 0.0
    delta_e_max: float = 0.0
    sobra_ia: float | None = None
    deriva: float | None = None
    motivos: list[str] = field(default_factory=list)

    def dict(self):
        return asdict(self)


def conferir(final: Image.Image, camada: Image.Image, x: int, y: int,
             fundo: Image.Image | None = None, cena_ia: Image.Image | None = None,
             deriva_px: float | None = None, transparente: bool = False,
             qualidade_jpeg: int = 92) -> Laudo:
    L = Laudo()
    alfa = np.asarray(camada.getchannel("A"))
    caixa = (x, y, x + camada.width, y + camada.height)

    # 1. identidade: o final tem de ser EXATAMENTE "camada original sobre o fundo".
    #    Vale para opaco (pixel = original) e para transparente (pixel = a*F + (1-a)*fundo).
    if fundo is not None:
        esperado = fundo.convert("RGB").copy()
        esperado.paste(camada, (x, y), camada)
        zona = alfa > 0
    else:
        esperado = Image.new("RGB", final.size)
        esperado.paste(camada.convert("RGB"), (x, y))
        zona = alfa == 255
    esp = np.asarray(esperado.crop(caixa))
    fin = np.asarray(final.convert("RGB").crop(caixa))
    L.pixels_diferentes = int(np.any(fin[zona] != esp[zona], axis=-1).sum())
    L.identidade_pixel = L.pixels_diferentes == 0
    if not L.identidade_pixel:
        L.motivos.append(f"{L.pixels_diferentes} pixels do produto foram alterados")

    # 2. cor após exportar no formato de entrega (JPEG)
    buf = io.BytesIO()
    final.convert("RGB").save(buf, "JPEG", quality=qualidade_jpeg, subsampling=0)
    exp = np.asarray(Image.open(buf).crop(caixa))
    zc = alfa > 128
    if zc.any():
        de = deltaE_ciede2000(rgb2lab(esp[zc][None] / 255.0), rgb2lab(exp[zc][None] / 255.0))[0]
        L.delta_e_p95 = round(float(np.percentile(de, 95)), 2)
        L.delta_e_max = round(float(de.max()), 2)
        if L.delta_e_p95 > LIMITES["delta_e_p95"]:
            L.motivos.append(f"cor desviou na exportação (ΔE p95 {L.delta_e_p95})")

    # 3. sobra: a IA desenhou a versão dela do produto (modo guiado). Se a versão dela
    #    for MAIOR que o original, a borda que excede fica visível em volta do produto
    #    colado (borda dupla, tampa maior). Mede-se na saída crua da IA.
    if cena_ia is not None and not transparente:
        from .segment import recortar

        m = max(8, int(0.10 * max(camada.size)))
        W, H = cena_ia.size
        bx0, by0 = max(0, x - m), max(0, y - m)
        bx1, by1 = min(W, caixa[2] + m), min(H, caixa[3] + m)
        ref = np.zeros((by1 - by0, bx1 - bx0), np.uint8)
        ref[y - by0:y - by0 + camada.height, x - bx0:x - bx0 + camada.width] = alfa > 128
        ref_folga = cv2.dilate(ref, np.ones((5, 5), np.uint8)) > 0
        ia = np.asarray(recortar(cena_ia.convert("RGB").crop((bx0, by0, bx1, by1))).getchannel("A")) > 128
        L.sobra_ia = round(float((ia & ~ref_folga).sum() / max(1, ref.sum())), 4)
        if L.sobra_ia > LIMITES["sobra_ia_max"]:
            L.motivos.append(f"a IA redesenhou o produto maior que o original; sobra visível "
                             f"em volta ({L.sobra_ia:.1%} da área)")

    # 4. deriva
    if deriva_px is not None:
        L.deriva = round(deriva_px / max(camada.size), 4)
        if L.deriva > LIMITES["deriva_px_max"]:
            L.motivos.append(f"a IA deslocou o produto ({L.deriva:.1%} do tamanho)")

    if not L.identidade_pixel:
        L.status = "REPROVADO"
    elif L.motivos:
        L.status = "REVISAR"
    return L
