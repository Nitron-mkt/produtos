import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, outdir = sys.argv[1], sys.argv[2]
names = {1:'4L_062',2:'16L_069',3:'8L_068',4:'2L_065'}
sheet=[]
for i in range(1,5):
    a = np.asarray(Image.open(f'{src}/{i}.jpg').convert('RGB')).astype(float)
    nearw = a.min(axis=2) > 238
    lab,_ = ndimage.label(nearw)
    border = set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))) - {0}
    bg = np.isin(lab, list(border))
    prod = ~bg
    prod = ndimage.binary_fill_holes(prod)  # keep interior light spots
    alpha = Image.fromarray((prod*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    L = a @ [0.299,0.587,0.114]
    v = L[prod]; p1,p99 = np.percentile(v,1), np.percentile(v,99.5)
    t = np.clip((L-p1)/(p99-p1),0,1)
    out = {}
    out['chumbo'] = a
    w = 120 + 135*t**0.75            # branco: sombras ~120, faces ~230-250
    out['branco'] = np.stack([w*0.995,w*0.998,w],-1)
    k = 10 + 95*t**1.35              # preto: base ~20-40, brilho até ~105
    out['preto'] = np.stack([k,k,k*1.02],-1)
    ys,xs = prod.nonzero(); pad=20
    box=(xs.min()-pad, ys.min()-pad, xs.max()+pad, ys.max()+pad)
    for cor,rgb in out.items():
        im = Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).convert('RGBA')
        im.putalpha(alpha)
        im.crop(box).save(f'{outdir}/caixa_rattan_{names[i]}_{cor}.png')
