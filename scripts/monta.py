# monta o Reels no padrão do 1º Tabelionato de Notas de Nova Lima (perfil @cartorionovalima, Reels de 22/12/2026 como referência).
# uso: python src/monta.py                     -> vídeo inteiro sem som (partes em paralelo)
#      python src/monta.py quadros 0 2.2 5 9   -> verify/quadros.jpg, pra conferir antes de renderizar
import sys
from multiprocessing import Process
from comum import *
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from roteiro import *
R = pasta_render(); FT = EDIT / 'fontes'; MARCA = EDIT / 'marca'
# cores medidas no perfil e no logo
VERDE = (10, 73, 47); MENTA = (10, 167, 119); FOLHA = (27, 186, 136); BRANCO = (255, 255, 255)
BOLD = lambda s: ImageFont.truetype(str(FT / 'Arboria-Bold.ttf'), s); BOOK = lambda s: ImageFont.truetype(str(FT / 'Arboria-Book.ttf'), s)
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
J = le_json(R / 'palavras.json'); INI, DUR = J['ini'], J['dur']; FAL = [[p for p in J['pal'] if p['f'] == k] for k in range(len(FALAS))]
G = le_json(R / 'geometria.json'); FPSB = G['fps']; Q = lambda t: int(round(t * FPS))
FIMFALA = FAL[-1][-1]['b'] + .12     # rosto some no máximo 0,12 s depois da última palavra
CORT = .20                           # cortina em V (cunha da folha) que fecha a tela
N = Q(FIMFALA + FIM)
P = lambda f, i: FAL[f][i]['a']
def quando(r):
    f, i = r
    if f >= len(FALAS): return FIMFALA
    if i == 0: return INI[f]
    return (FAL[f][i - 1]['b'] + FAL[f][i]['a']) / 2   # corte no meio do intervalo entre as palavras
# ---------- conferência
def confere():
    for k, (x, y, t) in enumerate(FALAS):
        if [p['w'] for p in FAL[k]] != t.split(): raise SystemExit(f'a fala {k} mudou depois do voz.py: rode python src/voz.py de novo')
    if len(LEGENDA) != len(FALAS): raise SystemExit(f'LEGENDA tem {len(LEGENDA)} itens e FALAS tem {len(FALAS)}')
    for (a, b, x), (_, _, y) in zip(PL, PL[1:]):
        if x == y: raise SystemExit(f'dois planos {x} seguidos em {b:.2f} s: parece pulo de corte')
# ---------- planos e tempo do bruto
PL = [[quando((f, i)), 0, tp] for f, i, tp in PLANOS]
for k in range(len(PL)): PL[k][1] = PL[k + 1][0] if k + 1 < len(PL) else FIMFALA + CORT
def plano(n):
    for a, b, tp in PL:
        if Q(a) <= n < Q(b): return a, b, tp
    return PL[-1]
def tempo_bruto(t):
    k = max(i for i in range(len(INI)) if INI[i] <= t + 1e-6); return FALAS[k][0] + (t - INI[k]) * VEL   # na pausa ela segue gravando (nunca congela)
_v = {}
def bruto(t, tp):
    if tp not in _v: _v[tp] = Video(R / f'plano_{tp}.mp4', W, H, FPSB)
    return _v[tp].quadro(int(np.floor(tempo_bruto(t) * FPSB + 1e-6)))
# ---------- cor: contraste suave e sombra esverdeada como nos Reels do perfil; a pele fica onde está (meio-tom preservado)
x_ = np.arange(256) / 255.; s_ = x_ ** float(os.environ.get('NOVALIMA_GAMA', .93)); s_ = s_ + .045 * np.sin(2 * np.pi * s_) * -1   # meio-tom um fio mais claro + curva em S leve
LUT = np.stack([np.clip(s_ * g + o, 0, 1) * 255 for g, o in ((.985, .006), (1.0, .006), (1.0, -.002))], -1).astype(np.uint8)[None]   # BGR: sombra puxa de leve pro verde-azulado
yy = np.arange(H, dtype=np.float32)[:, None, None]; g_ = np.clip((yy - 1000) / 920, 0, 1); g_ = g_ * g_ * (3 - 2 * g_)
GRAD = 1 - .40 * g_; TINTA = np.float32([24, 40, 5]) * g_ * .5            # parte de baixo escurece puxando pro verde da marca (BGR); rosto não é tocado
def cor(f):
    f = cv2.LUT(f, LUT); h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h[..., 1] = (h[..., 1] * .9).astype(np.uint8); f = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    return np.clip(f * GRAD + TINTA, 0, 255).astype(np.uint8)
# ---------- texto
D0 = ImageDraw.Draw(Image.new('L', (8, 8)))
def larg(t, f, sp=0): return D0.textlength(t, font=f) if sp == 0 else sum(D0.textlength(c, font=f) + sp for c in t) - sp
def rec(im):
    b = im.getchannel('A').getbbox(); a = np.asarray(im.crop(b)).astype(np.float32); return [b[0], b[1], np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3] / 255])]
def cola(f, it, a=1.0, dy=0, esc=1.0):
    x, y, A = it
    if esc != 1.0:
        h0, w0 = A.shape[:2]; A = cv2.resize(A, (max(2, int(w0 * esc)), max(2, int(h0 * esc))), interpolation=cv2.INTER_LINEAR); x += (w0 - A.shape[1]) // 2; y += (h0 - A.shape[0]) // 2
    y += int(round(dy)); h, w = A.shape[:2]; y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + h), min(W, x + w)
    if y1 <= y0 or x1 <= x0: return
    A = A[y0 - y:y1 - y, x0 - x:x1 - x]; r = f[y0:y1, x0:x1].astype(np.float32); al = A[..., 3:] * a; f[y0:y1, x0:x1] = (r * (1 - al) + A[..., :3] * al).astype(np.uint8)
def texto(d, xy, t, fnt, cor_, sp=0, anchor='ls'):
    if sp == 0: d.text(xy, t, font=fnt, fill=cor_, anchor=anchor); return
    x, y = xy
    for c in t: d.text((x, y), c, font=fnt, fill=cor_, anchor=anchor); x += D0.textlength(c, font=fnt) + sp
def sombra(im, raio=6, forca=150):
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.getchannel('A').point(lambda v: v * forca // 255)); s = s.filter(ImageFilter.GaussianBlur(raio))
    o = Image.new('RGBA', im.size); o.alpha_composite(s, (0, 3)); o.alpha_composite(im); return o
# ---------- legenda (2 a 4 palavras por bloco; a palavra acende quando é dita; a palavra-chave ganha a caixa menta)
fL = BOLD(58); YL = 1452; BLOCOS = []
for k, L in enumerate(LEGENDA):
    i = 0
    for b in [b.strip() for b in (L or '').split('|') if b.strip()]:
        ws = []; de = False
        for w in b.split():
            de = de or w.startswith('*'); c = w.strip('*')
            if i >= len(FAL[k]) or c != FAL[k][i]['w']: raise SystemExit(f'LEGENDA da fala {k}: "{c}" não bate com "{FAL[k][i]["w"] if i < len(FAL[k]) else "fim da fala"}"')
            ws.append((c, de, FAL[k][i])); de = de and not w.endswith('*'); i += 1
        txt = ' '.join(w[0] for w in ws)
        if larg(txt, fL) > 780: raise SystemExit(f'bloco de legenda comprido demais (>780 px): "{b}". Divida com |')
        x = (W - larg(txt, fL)) / 2; its = []; cx = []
        for c, d_, p in ws:
            im = Image.new('RGBA', (W, H)); ImageDraw.Draw(im).text((x, YL), c, font=fL, fill=BRANCO, anchor='ls'); its.append((p['a'], rec(sombra(im, 5, 120)))); cx.append((x, x + larg(c, fL), d_, p['a'])); x += larg(c + ' ', fL)
        caixas = []; q = 0
        while q < len(cx):   # palavras-chave seguidas dividem a mesma caixa
            if cx[q][2]:
                r = q
                while r + 1 < len(cx) and cx[r + 1][2]: r += 1
                im = Image.new('RGBA', (W, H)); ImageDraw.Draw(im).rounded_rectangle((cx[q][0] - 12, YL - 50, cx[r][1] + 12, YL + 15), 7, fill=MENTA + (255,)); caixas.append((cx[q][3], rec(im))); q = r
            q += 1
        BLOCOS.append(dict(a=ws[0][2]['a'] - .05, fim=ws[-1][2]['b'], its=its, caixas=caixas))
for q, b in enumerate(BLOCOS):
    b['b'] = min(BLOCOS[q + 1]['a'] if q + 1 < len(BLOCOS) else FIMFALA, b['fim'] + .35)
    for c in [Q(p[0]) / FPS - 1e-4 for p in PL[1:]]:   # a legenda não atravessa o corte depois da última palavra dela
        if b['fim'] - .02 < c < b['b']: b['b'] = c
# ---------- imagens de banco: recorte vertical uma vez só (fora do OneDrive), cor puxada pro clima do vídeo
def recorta_banco():
    for i, (ini, cx) in BANCO.items():
        o = R / 'banco' / f'{i}_v.mp4'; chave = f'{ini}|{cx}'; m = o.with_suffix('.txt')
        if o.exists() and m.exists() and m.read_text() == chave: continue
        s_ = R / 'banco' / f'{i}.mp4'
        if not s_.exists(): raise SystemExit(f'falta baixar a imagem de banco {i}: python src/banco.py baixa {i}')
        q = info(s_); cw = min(q['w'], int(q['h'] * 9 / 16) // 2 * 2); x = int(np.clip((cx or q['w'] / 2) - cw / 2, 0, q['w'] - cw))
        roda(['ffmpeg', '-y', '-v', 'error', '-ss', ini, '-i', s_, '-an', '-t', 6, '-vf', f"crop={cw}:{q['h']}:{x}:0,scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p,setsar=1", '-c:v', 'libx264', '-crf', 12, '-g', 15, '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o]); m.write_text(chave)
def banco(i, k, p):   # um quadro novo por quadro do vídeo; aproximação lenta de 4% em subpixel (não treme)
    if i not in _v: _v[i] = Video(R / 'banco' / f'{i}_v.mp4', W, H, FPS)
    f = _v[i].quadro(k); z = 1.04 + .04 * p
    f = cv2.warpAffine(f, np.float32([[z, 0, 540 - 540 * z], [0, z, 960 - 960 * z]]), (W, H), flags=cv2.INTER_LINEAR)
    g = f.astype(np.float32) / 255; l = g.mean(2, keepdims=True); g = l + (g - l) * .8; g = np.clip(g, 0, 1) ** 1.08 * .94   # banco claro desce pro clima do vídeo
    return cor((np.clip(g, 0, 1) * 255).astype(np.uint8))
# ---------- telas de tipografia: o plano dela desfocado e escurecido no verde da marca; cada palavra entra quando é dita
fT = BOLD(118); TLS = []
for k_, tl in enumerate(TELAS):
    n_ = len(tl['linhas']); its = []
    for q, (txt, f, i0, i1) in enumerate(tl['linhas']):
        tam = 118
        while larg(txt, BOLD(tam), 2) > 900: tam -= 4
        y = 960 - (n_ - 1) * 66 + q * 132 + 40; ws = txt.split(); x = (W - larg(txt, BOLD(tam), 2)) / 2
        for j, w in enumerate(ws):
            im = Image.new('RGBA', (W, H)); texto(ImageDraw.Draw(im), (x, y), w, BOLD(tam), FOLHA if q == n_ - 1 else BRANCO, 2)   # última linha na cor da folha do logo
            ii = i0 + min(j, i1 - i0); its.append((P(f, ii) - .05, rec(sombra(im, 14, 110)))); x += larg(w + ' ', BOLD(tam), 2)
    TLS.append(its)
def fundo_tela(n_, n, a):
    i, off = TELAS[n_]['fundo']; k0 = Q(off)
    for (a2, b2, tp2) in PL:   # se a tela vem logo depois da mesma imagem de banco, a imagem continua (sem pulo)
        if tp2 == f'B:{i}' and abs(b2 - a) < 1e-3: k0 = Q(b2) - Q(a2)
    if i not in _v: _v[i] = Video(R / 'banco' / f'{i}_v.mp4', W, H, FPS)
    return _v[i].quadro(k0 + n - Q(a))
def tela(n_, n, t, a):
    f = cv2.GaussianBlur(fundo_tela(n_, n, a), (0, 0), 2.5).astype(np.float32)
    l = f.mean(2, keepdims=True); f = l + (f - l) * .5
    f = (f * .42 + np.float32([30, 52, 4]) * .58).astype(np.uint8)   # a imagem segue andando por baixo, no verde da marca
    for tw, im in TLS[n_]:
        e = ease((t - max(tw, a + .04)) / .25)   # a palavra entra quando é dita (nunca antes do corte)
        if e > 0: cola(f, im, e, 16 * (1 - e))
    return f
# ---------- zoom com desfoque (a transição "zoom" do CapCut): aproxima e borra em raios
def zoom(f, z, cx=540, cy=960):
    if abs(z - 1) < 1e-4: return f
    return cv2.warpAffine(f, np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zoom_blur(f, z, forca, cx=540, cy=960):
    if forca < .04: return zoom(f, z, cx, cy)
    acc = np.zeros((H, W, 3), np.float32)
    for j in range(6): acc += zoom(f, z * (1 + .10 * forca * j / 5), cx, cy)
    return (acc / 6).astype(np.uint8)
CY_ROSTO = 0.27 * H   # altura dos olhos nos planos fechados
# transições: (tempo, quadros antes, quadros depois, som, pico do som no arquivo, pico alvo em dB)
TRANS = []
for (a, b, tp) in PL[1:]:
    if tp.startswith('T:'): TRANS.append((a, 6, 10, 'quick_whoosh.wav', .58, -15))
    elif tp.startswith('B:'): TRANS.append((a, 3, 5, 'tr_09.wav', .12, -22))
# ---------- selo (caixa verde com o logo branco, como no fim dos Reels do perfil)
lg = Image.open(MARCA / 'logo_branco.png').convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox())
def selo():
    l = lg.resize((560, int(lg.height * 560 / lg.width)), Image.LANCZOS); im = Image.new('RGBA', (W, H)); y = 1150
    ImageDraw.Draw(im).rounded_rectangle((540 - 316, y, 540 + 316, y + l.height + 56), 8, fill=VERDE + (245,)); im.alpha_composite(l, (540 - 280, y + 28)); return rec(sombra(im, 12, 80))
SELO_IM = selo(); SELO_A = P(*SELO)
# ---------- cartela final: degradê verde, riscos diagonais discretos, a folha do logo se desenhando, texto do logo entrando
def fundo():
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; topo, base = np.float32([48, 81, 3]), np.float32([25, 51, 0])   # BGR de #035130 -> #003319
    c = (topo * (1 - t) + base * t) * np.ones((1, W, 1), np.float32); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for x0, y0, L in ((1030, 1245, 120), (910, 1370, 330), (790, 1485, 420), (668, 1610, 330), (548, 1730, 280)): d.line([(x0, y0), (x0 + L * .72, y0 + L * .72)], fill=255, width=3)
    c += np.asarray(im, np.float32)[..., None] / 255 * np.float32([6, 9, 3]) + np.random.default_rng(3).normal(0, .8, (H, W, 1)).astype(np.float32); return np.clip(c, 0, 255).astype(np.uint8)
CART = fundo()
TOPO, BASE = 525, 1050; AP = [700, 785, 870, 954, 1038]; DX = [90, 132, 172, 216, 258]
def folha(f, u, dy):
    ss = 4; c = FOLHA[::-1]; lw = 8
    def ln(p, q): cv2.line(f, (int(p[0] * ss), int((p[1] + dy) * ss)), (int(q[0] * ss), int((q[1] + dy) * ss)), c, lw, cv2.LINE_AA, 2)
    e = ease((u - .12) / .62); topo = BASE - (BASE - TOPO) * e
    if u > .08: cv2.circle(f, (540 * ss, int((BASE + dy) * ss)), lw * ss // 2, c, -1, cv2.LINE_AA, 2)
    if e > 0: ln((540, BASE), (540, topo))
    for a_, d_ in zip(AP, DX):
        if topo > a_: continue
        k = ease((u - .12 - .62 * (BASE - a_) / (BASE - TOPO) - .02) / .32)
        if k > 0: ln((540, a_), (540 - d_ * k, a_ - d_ * .95 * k)); ln((540, a_), (540 + d_ * k, a_ - d_ * .95 * k))
lt = lg.crop((int(lg.width * .19), 0, lg.width, lg.height)); lt = lt.crop(lt.getchannel('A').getbbox()); lt = lt.resize((756, int(lt.height * 756 / lt.width)), Image.LANCZOS)
im_ = Image.new('RGBA', (W, H)); im_.alpha_composite(lt, (162, 1032)); TXT = rec(im_)
def cartela(u):
    c = CART.copy(); dy = -125 * ease((u - 1.15) / .55)
    f4 = np.zeros((H, W, 3), np.uint8); folha(f4, u, dy)
    a = f4.max(2, keepdims=True).astype(np.float32) / FOLHA[1]; c = (c * (1 - np.clip(a, 0, 1)) + f4.astype(np.float32) / np.maximum(a, 1e-3) * np.clip(a, 0, 1)).astype(np.uint8)
    e = ease((u - 1.35) / .5)
    if e > 0: cola(c, TXT, e, 22 * (1 - e))
    return c
def cortina(f, k):   # cunha em V que sobe de baixo (o desenho das linhas da folha), como na transição do perfil
    a = H + 560 - (H + 1200) * ease(k); xx = np.abs(np.arange(W, dtype=np.float32) - 540)[None, :]; yy_ = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((yy_ - (a - xx)) / 2.5, 0, 1)[..., None]; return (f * (1 - m) + CART * m).astype(np.uint8)
# ---------- quadro
def quadro(n):
    t = n / FPS
    if t >= FIMFALA + CORT - 1e-6: return cartela(t - FIMFALA)
    a, b, tp = plano(n)
    if tp.startswith('B:'): f = banco(tp[2:], n - Q(a), (t - a) / max(.1, b - a))
    elif tp.startswith('T:'): f = tela(int(tp[2:]), n, t, a)
    elif tp == 'Z':   # resposta: o quadro avança forte pro rosto (0,32 s, com desfoque de movimento) e segue fechando devagar
        u = t - a; e = ease(u / .32); f = cor(bruto(t, 'F'))
        f = zoom_blur(f, 1 + .40 * e + .03 * u, max(0, 1 - u / .2) * .9, 540, CY_ROSTO)
    else:
        f = cor(bruto(t, tp)); f = zoom(f, 1 + .03 * (t - a) / max(.5, b - a), 540, CY_ROSTO)   # aproximação lenta de 3% (subpixel, não treme)
    for (tt, nb, na, *_r) in TRANS:   # zoom com desfoque na virada
        da = (tt - t) * FPS
        if 0 < da <= nb: u_ = 1 - (da - .5) / nb; f = zoom_blur(f, 1 + .18 * ease(u_), ease(u_)); break
        dd = (t - tt) * FPS
        if 0 <= dd < na: v_ = (dd + .5) / na; e_ = 1 - (1 - v_) ** 2; f = zoom_blur(f, 1.18 - .18 * e_, 1 - e_); break
    if SELO_A - .04 <= t < FIMFALA - .1 and not tp.startswith('T:'):   # selo nunca em cima da tela de tipografia
        u = (t - SELO_A + .04) / .3; cola(f, SELO_IM, ease(u), 14 * (1 - ease(u)))
    for bk in BLOCOS if not tp.startswith('T:') else []:
        if bk['a'] <= t < bk['b']:
            ent = ease((t - bk['a']) / .1)
            for tw, im in bk['caixas']: cola(f, im, ent * ease((t - tw + .03) / .12), 0, .94 + .06 * ease((t - tw + .03) / .12))
            for tw, im in bk['its']: cola(f, im, ent * (.5 + .5 * ease((t - tw + .03) / .1)))
    if t >= FIMFALA: f = cortina(f, (t - FIMFALA) / CORT)
    return f
def parte(k, a, b):
    cv2.setNumThreads(2)
    p = subprocess.Popen([str(c) for c in ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', FPS, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', 16, '-preset', 'fast', '-threads', 2, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', R / 'partes' / f'p{k}.mp4']], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); raise SystemExit(p.wait())
if __name__ == '__main__':
    confere(); recorta_banco()
    if sys.argv[1:2] == ['quadros']:
        o = [cv2.resize(quadro(min(N - 1, int(float(t) * FPS))), (432, 768), interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]
        while len(o) % 6: o.append(np.zeros_like(o[0]))
        imwrite(EDIT / 'verify' / 'quadros.jpg', np.vstack([np.hstack(o[i:i + 6]) for i in range(0, len(o), 6)])); print('verify/quadros.jpg'); raise SystemExit
    K = int(os.environ.get('NOVALIMA_PARTES', min(5, max(1, (os.cpu_count() or 2) // 2)))); ed = [N * i // K for i in range(K + 1)]; ps = [Process(target=parte, args=(k, ed[k], ed[k + 1])) for k in range(K)]
    print(f'{N} quadros ({N / FPS:.1f} s) em {K} partes...', flush=True); [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps): raise SystemExit('uma parte do render falhou; veja o erro acima')
    (R / 'partes' / 'lista.txt').write_text(''.join(f"file 'p{k}.mp4'\n" for k in range(K)), encoding='utf-8')
    roda(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', R / 'partes' / 'lista.txt', '-c', 'copy', R / 'video.mp4']); print(f'vídeo sem som pronto: {N / FPS:.2f} s. Agora: python src/mix.py')
