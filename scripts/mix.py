# som: voz em -16 LUFS; trilha 17 LU abaixo na fala, com a VIRADA da faixa caindo na palavra marcada (antes dela a trilha
# respira 0,25 s quase em silêncio); efeitos só do pacote CapCut do Diógenes (edit/capcut), pelo pico; master -14 LUFS.
# uso: python src/mix.py
import re
from comum import *
from roteiro import *
import monta as M
R = pasta_render(); SR = 48000; FF = M.FIMFALA; T = M.N / FPS; n = int(T * SR); t = np.arange(n) / SR
def cabe(a): b = np.zeros((n, 2), np.float32); m = min(n, len(a)); b[:m] = a[:m]; return b
def mede(a):
    r = subprocess.run(['ffmpeg', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=a.astype(np.float32).tobytes(), capture_output=True).stderr.decode('utf-8', 'replace'); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
mus = R / 'banco' / f'{MUSICA}.mp3'
if not mus.exists(): raise SystemExit(f'falta a trilha: python src/banco.py baixa-musica {MUSICA}')
ts, tv = M.quando(SUSPENSE[0]), M.quando(SUSPENSE[1])
ini = max(0.0, MUSICA_FIM - (FF + 1.4))   # o fim da faixa cai na cartela
v = cabe(le_audio(R / 'voz.wav', SR, 2)); m = cabe(le_audio(mus, SR, 2, f'atrim=start={ini:.3f},asetpts=PTS-STARTPTS,equalizer=f=2600:t=q:w=1.2:g=-4')).copy()
b = int(FF * SR); vl = mede(v[:b]); m *= 10 ** ((vl - 17 - mede(m[:b])) / 20)
# suspense: na pergunta a trilha fica abafada (passa-baixa 700 Hz) e some nos 0,25 s antes da resposta; na resposta volta cheia
ab = cabe(le_audio(mus, SR, 2, f'atrim=start={ini:.3f},asetpts=PTS-STARTPTS,lowpass=f=700,lowpass=f=700')) * (np.abs(m).mean() / max(1e-9, np.abs(cabe(le_audio(mus, SR, 2, f'atrim=start={ini:.3f},asetpts=PTS-STARTPTS'))).mean()))
w = np.interp(t, [ts - .2, ts + .2, tv - .02, tv], [0, 1, 1, 0])[:, None].astype(np.float32); m = m * (1 - w) + ab * w * 1.1
g = np.interp(t, [0, .6, tv - .4, tv - .25, tv - .02, tv, FF - .1, FF + .5, T - 1.0, T], [0, 1, 1, .15, .15, 1.1, 1.1, 2.6, 2.6, 0])
m *= g[:, None].astype(np.float32); x = v + m; fx = np.zeros_like(x)
def poe(arq, quando, db, pico):   # alinha o pico do efeito no instante e normaliza pelo pico
    s_ = le_audio(EDIT / 'capcut' / arq, SR, 2); s_ = s_ * (10 ** (db / 20) / max(1e-6, np.abs(s_).max())); a = int((quando - pico) * SR)
    if a < 0: s_ = s_[-a:]; a = 0
    e = min(n, a + len(s_))
    if e > a: fx[a:e] += s_[:e - a]
for (tt, _a, _b, arq, pk, db) in M.TRANS: poe(arq, tt, db, pk)
poe('tr_13.wav', tv, -16, .51)                                    # a virada: whoosh que termina em impacto grave, junto do zoom forte
for (a, b_, tp) in M.PL[1:]:
    if tp == 'C': poe('tr_08.wav', a, -27, .12)                    # swish baixinho no zoom de corte que fecha
poe('woosh_9.wav', M.SELO_A, -22, .37)                            # o selo do logo
poe('quick_whoosh.wav', FF + .08, -15, .58); poe('tr_18.wav', FF + 1.25, -15, .17)   # cortina da folha e o logo na cartela
x = x + fx
x.astype(np.float32).tofile(R / 'tmp' / 'x.f32'); ent = ['ffmpeg', '-y', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', str(R / 'tmp' / 'x.f32'), '-af']
q = json.loads(re.search(r'\{[^{}]*\}', roda(ent + ['loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr.decode('utf-8', 'replace')).group())
roda(ent + [f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true", '-ar', '48000', R / 'mix.wav'])
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'video.mp4', '-i', R / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{T:.3f}', R / 'final.mp4'])
print(f'voz {vl:.1f} LUFS, trilha na fala {mede(m[:b]):.1f} LUFS (15 a 18 abaixo da voz), faixa {MUSICA} desde {ini:.1f} s, virada em {tv:.2f} s do vídeo -> {R / "final.mp4"}')
