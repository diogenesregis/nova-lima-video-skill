# prepara o bruto: mede o rosto, calcula os dois enquadramentos (A aberto, F fechado), grava cada um em 1080x1920 e transcreve.
# uso: python src/prepara.py "<bruto.MP4>" [--so-fala]
# câmera no tripé: o recorte é FIXO por plano (nada de zoom andando, que treme). Plano nunca corta a cabeça.
# Sony 4K deitado com rotação no metadado (o ffmpeg já entrega em pé) ou iPhone em HDR (convertido aqui).
import sys
from comum import *
R = pasta_render(); src = Path(sys.argv[1]).resolve(); i = info(src)
# o Sony grava deitado com rotação no metadado: o ffmpeg já entrega em pé
r = json.loads(roda(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream_side_data=rotation:stream_tags=rotate', '-of', 'json', src]).stdout)
rot = abs(int(float((r['streams'][0].get('side_data_list') or [{}])[0].get('rotation', r['streams'][0].get('tags', {}).get('rotate', 0)) or 0)))
BW, BH = (i['h'], i['w']) if rot in (90, 270) else (i['w'], i['h'])
print(f"bruto {BW}x{BH} (rotação {rot}) {i['fps']:.3f} qps {i['dur']:.1f} s", 'HDR' if i['hdr'] else 'SDR')
tom = 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,' if i['hdr'] else ''
if BW > BH: raise SystemExit('o bruto está DEITADO de verdade (sem metadado de rotação): confira antes de seguir')
if '--so-fala' not in sys.argv:
    v = Video(src, BW, BH, i['fps']); F = []   # (no HDR a cor sai lavada aqui, mas o rosto é achado do mesmo jeito)
    for t in np.linspace(3, i['dur'] - 3, 30):
        q = rosto(v.quadro(int(t * i['fps'])))
        if q: F.append(q)
    v.fecha()
    if len(F) < 15: raise SystemExit('rosto não encontrado na maior parte do take')
    md = {k: float(np.median([f[k] for f in F])) for k in F[0]}; topo = float(np.percentile([f['y'] for f in F], 5)); mexe = float(np.std([f['cx'] for f in F]))
    print(f"rosto: olhos y {md['olhos']:.0f}, queixo {md['queixo']:.0f}, topo da cabeça ~{topo - .25 * md['h']:.0f}, centro x {md['cx']:.0f} (balança {mexe:.0f} px)")
    G = le_json(R / 'geometria.json') if (R / 'geometria.json').exists() else dict(BW=BW, BH=BH, fps=i['fps'], cam={})
    # zoom = quanto do bruto cabe no quadro (1 = bruto inteiro). Olhos na altura do Reels aprovado (22/12): aberto 23%, fechado 25%.
    # C = zoom de corte (rosto e ombros), só nas batidas: "Não necessariamente", a palavra-chave
    for nome, z, y_olhos in (('A', float(os.environ.get('ZOOM_A', 1.28)), .23), ('F', float(os.environ.get('ZOOM_F', 1.85)), .25), ('C', float(os.environ.get('ZOOM_C', 2.55)), .31)):
        if (R / f'plano_{nome}.mp4').exists() and not os.environ.get('REFAZ'): print(f'plano {nome}: já existe'); continue
        cw, ch = int(BW / z) // 2 * 2, int(BH / z) // 2 * 2
        T = int(np.clip(md['olhos'] - y_olhos * ch, 0, BH - ch)); L = int(np.clip(md['cx'] - cw / 2, 0, BW - cw))
        if T > topo - .3 * md['h']: T = max(0, int(topo - .3 * md['h']))   # nunca corta o alto da cabeça
        G['cam'][nome] = dict(x=L, y=T, w=cw, h=ch, z=z)
        o = R / f'plano_{nome}.mp4'
        print(f'plano {nome}: recorte {cw}x{ch} em ({L},{T}) -> {o.name}', flush=True)
        roda(['ffmpeg', '-y', '-v', 'error', '-i', src, '-an', '-vf', f'{tom}crop={cw}:{ch}:{L}:{T},scale={W}:{H}:flags=lanczos,format=yuv420p,setsar=1',
              '-c:v', 'libx264', '-crf', '11', '-g', '15', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', o])
    grava_json(R / 'geometria.json', G)
    import cv2; q = []
    for nome in G['cam']:
        v = Video(R / f'plano_{nome}.mp4', W, H, i['fps']); q.append(cv2.resize(v.quadro(int(min(40, i['dur'] / 2) * i['fps'])), (540, 960))); v.fecha()
    (EDIT / 'verify').mkdir(exist_ok=True); imwrite(EDIT / 'verify' / 'enquadramento.jpg', np.hstack(q))
a = le_audio(src, 48000, 1); a.astype(np.float32).tofile(R / 'bruto.f32')
grava_json(R / 'bruto.json', dict(fps=i['fps'], dur=i['dur'], origem=str(src)))
a16 = le_audio(src, 16000, 1); n = len(a16) // 160
e = 20 * np.log10(np.sqrt((a16[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-9); lim = max(np.percentile(e, 5) + 8, np.percentile(e, 95) - 25); vv = e > lim
il = []; k = 0
while k < n:   # ilha = som contínuo; pausa = 0,15 s ou mais de silêncio
    if vv[k]:
        j = k
        while j < n and vv[j:j + 15].any(): j += 1
        if j - k >= 6: il.append([k / 100, j / 100])
        k = j
    k += 1
if not (R / 'fala.json').exists():
    ws, txt = transcreve(a16, '1º Tabelionato de Notas de Nova Lima. Escritura pública, inventário, divórcio, procuração, ata notarial, condomínio, imóvel, registro de imóveis, tabeliã.')
    grava_json(R / 'fala.json', dict(ilhas=il, palavras=ws, limiar=float(lim)))
ws = le_json(R / 'fala.json')['palavras']
print(f'\nFALA (limiar {lim:.0f} dB). Corte 0,05 a 0,10 s antes do início e depois do fim de uma ilha. Transcreva CADA frase escolhida sozinha: o Whisper esconde tropeço no arquivo inteiro.')
for q, (x, y) in enumerate(il):
    t = ' '.join(w for p, r_, w in ws if x - .15 <= (p + r_) / 2 < (il[q + 1][0] - .15 if q + 1 < len(il) else 1e9))
    print(f'{x:7.2f} -{y:7.2f}  pausa {il[q + 1][0] - y if q + 1 < len(il) else 0:4.2f}  {t}')
for k, (p, r_, w) in enumerate(ws):
    prox = ws[k + 1][0] if k + 1 < len(ws) else r_
    if min(prox, r_ + .6) - p > .6 + .07 * len(w): print(f'PODE TER TROPEÇO em {p:.2f}-{prox:.2f} ("{w}" durou {min(prox, r_ + .6) - p:.1f} s): transcreva pedaços de 1 s desse trecho')
for x, y in baques(a):
    print(f'BAQUE GRAVE (algo batendo na lapela) em {x:.2f}-{y:.2f} s: nenhuma fala começa nem termina dentro dele. Se cair embaixo de uma palavra, ponha o trecho em LIMPA no roteiro')
