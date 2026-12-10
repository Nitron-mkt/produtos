"""Product Lock — de uma foto original a uma foto ambientada com laudo.

Uso:
  python -m product_lock.pipeline --foto 062.012.002.jpg --cena cozinha --saida out/
  python -m product_lock.pipeline --foto 233.012.001.jpg --foto-preto 233.012.001_preto.jpg ...
  --backend gemini   (precisa de GEMINI_API_KEY)   |   --backend local (padrão, sem custo)
  --modo guiado      (IA vê o produto: luz/sombra coerentes, conferimos a deriva)
  --modo vazio       (IA gera cena vazia; produto + sombra sintética: risco zero)

Saídas em --saida: <ref>_final.jpg, <ref>_final.png, <ref>_camada.png, <ref>_laudo.json,
<ref>_painel.jpg (original | cena IA | final | diferença) para aprovação humana.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import compose, scene, segment, verify


def processar(foto: Path, saida: Path, cena: str = "cozinha", backend: str = "local",
              modo: str = "guiado", foto_preto: Path | None = None,
              canvas: tuple[int, int] = (1600, 1600), tentativas: int = 2) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    ref = foto.stem
    if foto_preto:
        camada = segment.recortar_transparente(Image.open(foto), Image.open(foto_preto))
    else:
        camada = segment.recortar(Image.open(foto))
    camada = segment.enquadrar(camada)
    pos = compose.posicao_padrao(canvas, camada.size)
    camada = compose.camada_escalada(camada, pos.escala)
    camada.save(saida / f"{ref}_camada.png")

    melhor = None
    for t in range(1, tentativas + 1):
        deriva = None
        if modo == "guiado":
            rasc = compose.rascunho(canvas, camada, pos)
            cena_ia = scene.gerar_guiado(rasc, cena, backend)
            if backend == "local":
                x, y, sombra = pos.x, pos.y, compose.sombra_contato(canvas, camada, pos)
            else:
                x, y, _ = compose.localizar(cena_ia, camada, pos)
                deriva = float(np.hypot(x - pos.x, y - pos.y))
                sombra = None  # a sombra veio da IA, coerente com a cena
        else:
            cena_ia = scene.gerar_vazio(canvas, cena, backend)
            x, y, sombra = pos.x, pos.y, compose.sombra_contato(canvas, camada, pos)
        fundo = compose.fundo(cena_ia, sombra)
        final = compose.travar(fundo, camada, compose.Posicao(x, y))
        laudo = verify.conferir(final, camada, x, y, fundo=fundo,
                                cena_ia=cena_ia if (modo == "guiado" and backend != "local") else None,
                                deriva_px=deriva, transparente=foto_preto is not None)
        laudo_d = {"referencia": ref, "cena": cena, "backend": backend, "modo": modo,
                   "tentativa": t, "posicao": [x, y], **laudo.dict()}
        if melhor is None or (laudo.status == "APROVADO" and melhor[2]["status"] != "APROVADO"):
            melhor = (final, cena_ia, laudo_d)
        if laudo.status == "APROVADO":
            break

    final, cena_ia, laudo_d = melhor
    final.save(saida / f"{ref}_final.png")
    final.convert("RGB").save(saida / f"{ref}_final.jpg", quality=92, subsampling=0)
    _painel(foto, cena_ia, final, camada, *laudo_d["posicao"]).save(saida / f"{ref}_painel.jpg", quality=88)
    (saida / f"{ref}_laudo.json").write_text(json.dumps(laudo_d, ensure_ascii=False, indent=2))
    return laudo_d


def _painel(foto: Path, cena_ia: Image.Image, final: Image.Image, camada: Image.Image,
            x: int, y: int, lado: int = 480) -> Image.Image:
    """Folha de aprovação: original | cena da IA | final travado | mapa de diferença no produto."""
    orig = Image.open(foto).convert("RGB")
    fin_crop = np.asarray(final.convert("RGB").crop((x, y, x + camada.width, y + camada.height)), np.int16)
    dif = np.abs(fin_crop - np.asarray(camada.convert("RGB"), np.int16)).max(axis=2)
    dif = np.where(np.asarray(camada.getchannel("A")) == 255, dif, 0)
    mapa = Image.fromarray(np.clip(dif * 20, 0, 255).astype(np.uint8)).convert("RGB")
    telas = [orig, cena_ia, final, mapa]
    nomes = ["ORIGINAL", "CENA DA IA", "FINAL (TRAVADO)", "DIFERENÇA NO PRODUTO (preto = idêntico)"]
    painel = Image.new("RGB", (lado * 4, lado + 36), "white")
    d = ImageDraw.Draw(painel)
    try:
        from PIL import ImageFont
        fonte = ImageFont.truetype("DejaVuSans.ttf", 16)
    except Exception:
        fonte = None
    for i, (im, n) in enumerate(zip(telas, nomes)):
        im = im.copy(); im.thumbnail((lado, lado))
        painel.paste(im, (i * lado + (lado - im.width) // 2, 36 + (lado - im.height) // 2))
        d.text((i * lado + 8, 8), n, fill="black", font=fonte)
    return painel


def main():
    ap = argparse.ArgumentParser(description="Product Lock: ambienta sem alterar o produto")
    ap.add_argument("--foto", type=Path, required=True)
    ap.add_argument("--foto-preto", type=Path)
    ap.add_argument("--cena", default="cozinha")
    ap.add_argument("--backend", default="local", choices=["local", "gemini"])
    ap.add_argument("--modo", default="guiado", choices=["guiado", "vazio"])
    ap.add_argument("--saida", type=Path, default=Path("saida"))
    a = ap.parse_args()
    laudo = processar(a.foto, a.saida, a.cena, a.backend, a.modo, a.foto_preto)
    print(json.dumps(laudo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
