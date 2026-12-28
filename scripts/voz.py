# monta a fala (cortes do roteiro, velocidade VEL, PAUSA entre falas) e acha a hora de cada palavra na voz pronta.
# corte de graves em 110 Hz (duas vezes): tira baque de lapela sem mexer na voz feminina.
# uso: python src/voz.py   -> imprime fala, índice e tempo de cada palavra; avisa se alguma fala saiu diferente do texto do roteiro
import sys, re, difflib, unicodedata
from comum import *
from roteiro import FALAS, VEL, PAUSA, PAUSAS
try: from roteiro import LIMPA
except ImportError: LIMPA = []
import numpy as np
R = pasta_render(); SR = 48000; a = np.fromfile(R / 'bruto.f32', np.float32)
from scipy.signal import butter, sosfiltfilt
for t0, t1 in LIMPA:   # baque de lapela: passa-alta de 220 Hz só no trecho (fase zero, bordas cruzadas em 10 ms)
    i0, i1 = int((t0 - .02) * SR), int((t1 + .02) * SR); f = sosfiltfilt(butter(4, 220, 'hp', fs=SR, output='sos'), a[i0 - SR // 10:i1 + SR // 10])[SR // 10:SR // 10 + i1 - i0].astype(np.float32)
    k = np.clip(np.minimum(np.arange(i1 - i0), np.arange(i1 - i0)[::-1]) / (.01 * SR), 0, 1).astype(np.float32); a = a.copy() if not a.flags.writeable else a; a[i0:i1] = a[i0:i1] * (1 - k) + f * k
# cada fala leva junto a pausa de verdade da gravação (o fundo da sala nunca some: nada de silêncio digital no meio)
# e as emendas são cruzadas em 24 ms. Fala colada na seguinte no bruto vira um trecho contínuo, sem emenda nenhuma.
XF = int(.024 * SR); E_ = []
for k, (x, y, _) in enumerate(FALAS):
    p_ = PAUSAS.get(k, PAUSA) * VEL if k + 1 < len(FALAS) else 0
    nx = FALAS[k + 1][0] if k + 1 < len(FALAS) else 1e9
    E_.append(nx if y - 1e-3 <= nx <= y + p_ else y + p_)
L = [int(round((e - x) * SR)) for (x, _, _), e in zip(FALAS, E_)]; OFF = np.concatenate([[0], np.cumsum(L)]).astype(int); buf = np.zeros(OFF[-1] + XF, np.float32)
for k, (x, y, _) in enumerate(FALAS):
    i0 = int(round(x * SR)); pre = XF // 2 if k else 0; pos = XF // 2 if k + 1 < len(FALAS) else 0
    s = a[i0 - pre:i0 + L[k] + pos].copy(); colado = k and abs(FALAS[k - 1][0] * 0 + E_[k - 1] - x) < 1e-3
    r = np.linspace(0, 1, XF, dtype=np.float32); fi = r if colado else np.sin(r * np.pi / 2); fo = (1 - r) if (k + 1 < len(FALAS) and abs(E_[k] - FALAS[k + 1][0]) < 1e-3) else np.cos(r * np.pi / 2)
    if pre: s[:XF] *= fi
    if pos: s[-XF:] *= fo
    buf[OFF[k] - pre:OFF[k] - pre + len(s)] += s
buf[:OFF[-1]].tofile(R / 'tmp' / 'v.f32'); f32 = ['-f', 'f32le', '-ar', SR, '-ac', 1, '-i', R / 'tmp' / 'v.f32']
roda(['ffmpeg', '-y', '-v', 'error', *f32, '-af', f'atempo={VEL}', R / 'voz_bruta.wav'])
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'voz_bruta.wav', '-af', 'highpass=f=110,highpass=f=110,equalizer=f=190:t=q:w=1:g=1,equalizer=f=320:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.5:g=1,deesser=i=.4,acompressor=threshold=-26dB:ratio=2:attack=12:release=180:makeup=2,loudnorm=I=-16:TP=-2:LRA=7', '-ar', SR, R / 'voz.wav'])
v = le_audio(R / 'voz_bruta.wav', 16000); lim = lambda w: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())
out, ini, t0, ruim, trava = [], [], 0.0, [], []
for k, (x, y, txt) in enumerate(FALAS):
    d = (y - x) / VEL; seg = v[int(t0 * 16000):int((t0 + d) * 16000)]; z = np.zeros(8000, np.float32); H_, ouviu = transcreve(np.concatenate([z, seg, z])); ws = txt.split(); T = [None] * len(ws)
    m = difflib.SequenceMatcher(None, [lim(w) for w in ws], [lim(h[2]) for h in H_])
    if m.ratio() < .9: ruim.append((k, txt, ouviu))
    for b in m.get_matching_blocks():
        for i in range(b.size): T[b.a + i] = (H_[b.b + i][0] - .5, H_[b.b + i][1] - .5)
    for i in range(len(ws)):
        if T[i] is None:
            p = T[i - 1][1] if i else 0; j = next((j for j in range(i + 1, len(ws)) if T[j]), None); q = T[j][0] if j else d; T[i] = (p, max(p + .05, p + (q - p) / ((j or len(ws)) - i)))
    e = 20 * np.log10(np.array([np.sqrt((seg[j:j + 160] ** 2).mean() + 1e-12) for j in range(0, len(seg) - 160, 160)])); on = np.where(e > max(-46, np.percentile(e, 95) - 24))[0]
    if len(on): T[0] = (on[0] / 100, max(T[0][1], on[0] / 100 + .08)); T[-1] = (T[-1][0], (on[-1] + 1) / 100)
    # som curto isolado antes da fala (estalo de boca, respiro) ou pausa longa no meio: no vídeo parece que travou
    g = np.split(on, np.where(np.diff(on) > 20)[0] + 1) if len(on) else []
    if len(g) > 1 and len(g[0]) < 25: trava.append(f'fala {k}: começa com um som de {len(g[0]) / 100:.2f} s e depois {(g[1][0] - g[0][-1]) / 100:.2f} s de silêncio. Se for estalo ou respiro, comece a fala em {x + (g[1][0] / 100 - .06) * VEL:.2f}')
    for u, w in zip(g[1:], g[2:]):
        if w[0] - u[-1] > 32: trava.append(f'fala {k}: {(w[0] - u[-1]) / 100:.2f} s de silêncio no meio, em {t0 + u[-1] / 100:.2f} s do vídeo. Divida em duas falas ou cubra com imagem de banco')
    for i in range(1, len(T)): T[i] = (max(T[i][0], T[i - 1][0] + .04), T[i][1])
    for w, (p, q) in zip(ws, T): out.append(dict(f=k, w=w, a=round(t0 + p, 3), b=round(t0 + min(max(q, p + .05), d), 3)))
    print(f'fala {k:2d}  {t0:6.2f}s  ' + ' '.join(f'{i}:{w}[{t0 + p:.2f}]' for i, (w, (p, q)) in enumerate(zip(ws, T)))); ini.append(round(t0, 4)); t0 = OFF[k + 1] / SR / VEL
# o Whisper adianta o início da palavra que vem depois de uma pausa: puxa o início pro fim do silêncio de verdade
E = 20 * np.log10(np.sqrt((v[:len(v) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-9); lim_ = max(-48, np.percentile(E, 95) - 26); mudo = E < lim_
for j in range(1, len(out)):
    p_, w_ = out[j - 1], out[j]
    if p_['f'] != w_['f']: continue
    a, b = int((p_['a'] + .08) * 100), int((w_['a'] + .35) * 100); k = a; ult = None
    while k < b:
        if mudo[k]:
            m = k
            while m < len(mudo) and mudo[m]: m += 1
            if m - k >= 15: ult = (k, m)
            k = m
        k += 1
    nx = out[j + 1]['a'] if j + 1 < len(out) and out[j + 1]['f'] == w_['f'] else 1e9
    if ult and w_['a'] < ult[1] / 100 < min(nx - .06, w_['b'] - .08):
        w_['a'] = round(ult[1] / 100 - .02, 3); p_['b'] = round(min(p_['b'], ult[0] / 100 + .03), 3); w_['b'] = max(w_['b'], w_['a'] + .05)
grava_json(R / 'palavras.json', dict(dur=OFF[-1] / SR / VEL, ini=ini, pal=out)); print(f'fala pronta: {t0:.2f} s')
for k, a_, b_ in ruim: print(f'CONFIRA a fala {k}: roteiro "{a_}" | ouvido "{b_}" (texto trocado, corte no meio da palavra ou repetição)')
for m in trava: print('PODE PARECER TRAVADO -', m)
br = np.fromfile(R / 'bruto.f32', np.float32)
for k, (x, y, _) in enumerate(FALAS):
    for p, q in baques(br, SR, x, y):
        if not any(a_ - .03 <= p and q <= b_ + .03 for a_, b_ in LIMPA): print(f'BAQUE GRAVE na fala {k}, de {p:.2f} a {q:.2f} s do bruto (barulho de algo caindo). No começo ou no fim: mude o corte pra fora dele. Embaixo da palavra: ponha em LIMPA. Rode o voz.py de novo')
