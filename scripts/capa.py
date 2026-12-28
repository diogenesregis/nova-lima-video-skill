# capa do Reels no molde do "padrão reels captação" da marca: foto dela, degradê verde embaixo, texto em Arboria, logo no pé.
# uso: python src/capa.py <segundo do BRUTO> <A|F> "linha de apoio, *negrito* entre asteriscos" "TÍTULO EM CAIXA ALTA" [saída.png]
#      | quebra a linha onde você quiser (evita palavra sozinha na última linha)
# texto dentro do recorte 3:4 do grid (y 240 a 1680); o logo fica abaixo, como no modelo. Escolha um quadro com sorriso de verdade e olho aberto.
import sys
from comum import *
import cv2
from PIL import Image, ImageDraw
import monta as M
t, tp, apoio, titulo = float(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]; out = Path(sys.argv[5]) if len(sys.argv) > 5 else EDIT / 'verify' / 'capa.png'
v = Video(M.R / f'plano_{tp}.mp4', W, H, M.FPSB); f = M.cor(v.quadro(int(t * M.FPSB))); v.fecha()
yy = np.arange(H, dtype=np.float32)[:, None, None]; g = np.clip((yy - 820) / 700, 0, 1); g = g * g * (3 - 2 * g)
f = (f * (1 - .78 * g) + np.float32([30, 52, 4]) * .78 * g).astype(np.uint8)   # degradê verde-escuro da marca (BGR), como no modelo
im = Image.fromarray(f[..., ::-1]).convert('RGBA'); d = ImageDraw.Draw(im)
def quebra(txt, fnt, maxl):
    if '|' in txt: return [l.split() for l in txt.split('|')]   # quebra escolhida à mão
    ls, cur = [], []
    for w in txt.split():
        if cur and M.larg(' '.join(c.strip('*') for c in cur + [w]), fnt) > maxl: ls.append(cur); cur = []
        cur.append(w)
    return ls + [cur]
tam = 100; lt = quebra(titulo, M.BOLD(tam), 880)
while max(M.larg(' '.join(l), M.BOLD(tam)) for l in lt) > 880: tam -= 2   # título nunca encosta na borda
fT = M.BOLD(tam); PT = int(tam * 1.12); fa, fb = M.BOOK(52), M.BOLD(52); la = quebra(apoio, fa, 860)
y = 1640 - len(lt) * PT   # título termina perto de y 1640 (dentro do grid); o apoio fica logo acima
ya = y - 40 - len(la) * 66
for l in la:
    neg = False; partes = []
    for w in l:
        neg = neg or w.startswith('*'); partes.append((w.strip('*'), neg)); neg = neg and not w.endswith('*')
    tot = sum(M.larg(p + ' ', fb if n else fa) for p, n in partes) - M.larg(' ', fa); x = (W - tot) / 2; ya += 66
    for p, n in partes: d.text((x, ya), p, font=fb if n else fa, fill=(255, 255, 255), anchor='ls'); x += M.larg(p + ' ', fb if n else fa)
for l in lt:
    y += PT; s = ' '.join(l); d.text(((W - M.larg(s, fT)) / 2, y), s, font=fT, fill=(255, 255, 255), anchor='ls')
lg = M.lg.resize((430, int(M.lg.height * 430 / M.lg.width)), Image.LANCZOS); im.alpha_composite(lg, ((W - 430) // 2, 1745))
im.convert('RGB').save(out); print('capa ->', out)
