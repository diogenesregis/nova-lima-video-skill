# revisão obrigatória. uso: python src/revisa.py  -> mede e grava verify/varredura.jpg, verify/emendas.jpg e verify/pior_rosto.jpg (ABRA as três)
from comum import *
import cv2, difflib, re, unicodedata
import monta as M
R = M.R; V = EDIT / 'verify'; v = Video(R / 'final.mp4', W, H, FPS); erro = []
cortes = [M.Q(p[0]) for p in M.PL[1:]]; ant = None; rep = []; var = []; em = []; pior = (9999, 0)
def topo_placa(t): return 1150 if M.SELO_A <= t < M.FIMFALA else 9999   # só o selo fica sobre ela
for n in range(M.N):
    f = v.quadro(n); p = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA); t = n / FPS
    if ant is not None and t < M.FIMFALA and np.abs(p.astype(int) - ant).mean() < .02: rep.append(round(t, 2))
    ant = p.astype(int)
    if n % 45 == 20: var.append(cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA))
    if n + 1 in cortes or n in cortes: em.append(p)
    if n % 6 == 0 and t < M.FIMFALA and topo_placa(t) < 9999 and M.plano(n)[2] in ('A', 'F', 'C'):
        r = rosto(f)
        if r and topo_placa(t) - r['queixo'] < pior[0]: pior = (topo_placa(t) - r['queixo'], t)
if rep: erro.append(f'quadros repetidos (imagem parada) em {rep[:8]}')
print(f'menor folga entre o queixo e a placa: {pior[0]:.0f} px, em {pior[1]:.2f} s')
if pior[0] < 20: erro.append(f'placa encostando no rosto em {pior[1]:.2f} s')
imwrite(V / 'pior_rosto.jpg', cv2.resize(v.quadro(int(pior[1] * FPS)), (720, 1280)))
g = lambda o, c: np.vstack([np.hstack((o + [np.zeros_like(o[0])] * (-len(o) % c))[i:i + c]) for i in range(0, len(o), c)])
imwrite(V / 'varredura.jpg', g(var, 10)); imwrite(V / 'emendas.jpg', g(em, 12)); v.fecha()
for a, b, tp in M.PL:
    if b - a > 6: print(f'plano longo: {tp} de {a:.1f} a {b:.1f} s ({b - a:.1f} s)')
for a, b, tp in M.PL:
    if tp.startswith(('B:', 'T:')) and not any(a - .05 <= w['a'] <= b for w in M.J['pal']): erro.append(f'{tp} de {a:.1f} s cai num silêncio: imagem sem fala parece travada')
ws, ouviu = transcreve(le_audio(R / 'final.mp4', 16000)); L = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split(); q = ' '.join(f[2] for f in M.FALAS)
s = difflib.SequenceMatcher(None, L(q), L(ouviu)); print(f'fala do vídeo pronto x roteiro: {s.ratio() * 100:.0f}% igual')
for op, a, b, c, d in s.get_opcodes():
    if op != 'equal': print('   diferença:', ' '.join(L(q)[a:b]) or '(nada)', '->', ' '.join(L(ouviu)[c:d]) or '(nada)')
if s.ratio() < .95: erro.append('fala diferente do roteiro (veja as diferenças acima)')
r = roda(['ffmpeg', '-i', R / 'final.mp4', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr.decode('utf-8', 'replace'); print('som:', re.findall(r'I:\s+(-?[\d.]+ LUFS)', r)[-1], '| pico', re.findall(r'Peak:\s+(-?[\d.]+ dBFS)', r)[-1])
print('REPROVADO:\n  ' + '\n  '.join(erro) if erro else 'medidas OK. Agora abra varredura.jpg, emendas.jpg e pior_rosto.jpg e leia o vídeo como história.')
