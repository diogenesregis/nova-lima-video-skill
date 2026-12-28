# teste do começo ao fim sem material do cliente: rosto de domínio público (NASA), voz do sistema, marca e banco falsos.
# uso: python tests/teste_sintetico.py [pasta temporária]
import os, sys, shutil, subprocess, tempfile, platform
from pathlib import Path
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SK = Path(__file__).resolve().parent.parent; T = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()) / 'João Ação é teste'; T.mkdir(parents=True, exist_ok=True)   # acento e espaço de propósito
os.environ.update(NOVALIMA_RENDER=str(T / 'render'), NOVALIMA_PARTES=os.environ.get('NOVALIMA_PARTES', '2'), WHISPER_MODELO=os.environ.get('WHISPER_MODELO', 'small'), PYTHONUTF8='1')
def roda(*c, **k): print('>', *[Path(str(x)).name for x in c][:6], flush=True); subprocess.run([str(x) for x in c], check=True, **k)
sis = next(f for f in ('C:/Windows/Fonts/arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f))
# marca falsa, com a mesma organização de pastas da verdadeira
M = T / '1° TABELIONATO DE NOTAS DE NOVA LIMA'; F = M / 'Post padrão' / 'Fonte'; L = M / 'Logo' / 'PNG'; F.mkdir(parents=True, exist_ok=True); L.mkdir(parents=True, exist_ok=True)
for n in ('Arboria-Bold.ttf', 'Arboria-Book.ttf'): shutil.copyfile(sis, F / n)
im = Image.new('RGBA', (2000, 700)); d = ImageDraw.Draw(im); d.polygon([(40, 650), (190, 60), (340, 650)], fill=(255, 255, 255, 255)); d.text((420, 120), '1º TABELIONATO\nDE NOTAS TESTE', font=ImageFont.truetype(sis, 190), fill=(255, 255, 255, 255)); im.save(L / '1° TABELIONATO DE NOTAS DE NOVA LIMA-02.png')
# voz: espeak (pt-br) se houver; senão a voz do Windows ou do Mac
FR = ['Você comprou um imóvel com seu irmão?', 'Será que é preciso vender a casa?', 'Não necessariamente.', 'Procure o primeiro tabelionato de notas de Nova Lima.']; wav = []
esp = shutil.which('espeak-ng') or next((p for p in ('C:/Program Files/eSpeak NG/espeak-ng.exe',) if os.path.exists(p)), None)
for i, f in enumerate(FR):
    o = T / f'f{i}.wav'; (T / 'frase.txt').write_text(f, encoding='utf-8')
    if esp: roda(esp, '-v', 'pt-br', '-s', '140', '-b', '1', '-w', o.name, '-f', 'frase.txt', cwd=T)   # nome relativo: o espeak não aceita acento no caminho
    elif platform.system() == 'Darwin': roda('say', '-v', 'Luciana', '-o', T / f'f{i}.aiff', f); roda('ffmpeg', '-y', '-v', 'error', '-i', T / f'f{i}.aiff', o)
    else: (T / 'f.ps1').write_text(f"Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('{o}'); $s.Speak('{f}'); $s.Dispose()", encoding='utf-8-sig'); roda('powershell', '-ExecutionPolicy', 'Bypass', '-File', T / 'f.ps1')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(o), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-20', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True); wav.append(np.frombuffer(r.stdout, np.float32))
P = [np.zeros(48000 * 3, np.float32)]; t = 3.0; TP = []
for w in wav: TP.append((round(t - .06, 2), round(t + len(w) / 48000 + .08, 2))); P += [w, np.zeros(33600, np.float32)]; t += len(w) / 48000 + .7
P.append(np.zeros(48000 * 3, np.float32))
a = np.concatenate(P) + np.random.default_rng(0).normal(0, 1e-4, sum(map(len, P))).astype(np.float32)
q0 = int((TP[1][0] - .35) * 48000); a[q0:q0 + 9600] += (.3 * np.sin(2 * np.pi * 70 * np.arange(9600) / 48000) * np.exp(-np.arange(9600) / 2500)).astype(np.float32)   # baque grave antes da 2ª fala: o detector tem que avisar
a.tofile(T / 'a.f32'); D = len(a) / 48000
# imagem: sala esverdeada + rosto da astronauta Eileen Collins (NASA, domínio público), câmera no tripé
from skimage import data
r = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR); g = cv2.resize(r[:400, 60:400], None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC); m = np.zeros(g.shape[:2], np.uint8); cv2.ellipse(m, (330, 260), (180, 260), 0, 0, 360, 255, -1); cv2.rectangle(m, (40, 540), (660, 800), 255, -1); al = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255
X, Y = np.meshgrid(np.linspace(0, 1, 1080), np.linspace(0, 1, 1920)); bg = np.stack([60 + 30 * X, 90 + 30 * Y, 70 + 20 * X], -1).astype(np.float32)
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30000/1001', '-i', '-', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', str(T / 'a.f32'), '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-c:a', 'aac', '-shortest', str(T / 'bruto ção.MP4')], stdin=subprocess.PIPE); rg = np.random.default_rng(1)
for n in range(int(D * 29.97)):
    f = bg.copy(); dx, dy = int(6 * np.sin(n / 17)), int(4 * np.sin(n / 11)); y, x = 520 + dy, 200 + dx; h, w = g.shape[:2]; f[y:y + h, x:x + w] = f[y:y + h, x:x + w] * (1 - al) + g * al; p.stdin.write(np.clip(f + rg.normal(0, 1.5, f.shape), 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait() == 0
PJ = T / 'Projeto ção'; py = sys.executable; roda(py, SK / 'scripts' / 'projeto_novo.py', PJ, '--marca', M); E = PJ / 'edit'
(E / 'src' / 'roteiro.py').write_text(f'''VEL = 1.20
PAUSA = 0.18
FIM = 3.4
MUSICA = 1
MUSICA_FIM = 20.0
SUSPENSE = ((1, 0), (2, 0))
FALAS = {[(a_, b_, f) for (a_, b_), f in zip(TP, FR)]!r}
LIMPA = []
PAUSAS = {{1: 0}}
PLANOS = [(0, 0, 'F'), (0, 3, 'B:7'), (1, 0, 'A'), (2, 0, 'Z'), (3, 0, 'C'), (3, 3, 'T:0'), (3, 6, 'A')]
BANCO = {{'7': (0.0, None)}}
TELAS = [dict(fundo=('7', 0.5), linhas=[('TABELIONATO', 3, 3, 3), ('DE NOTAS', 3, 4, 5)])]
LEGENDA = ['Você comprou | um imóvel | com seu *irmão?*', 'Será que é preciso | *vender* a casa?', 'Não *necessariamente.*', 'Procure o primeiro | tabelionato de notas | de *Nova Lima.*']
SELO = (3, 2)
''', encoding='utf-8')
B = T / 'render' / PJ.name / 'banco'; B.mkdir(parents=True, exist_ok=True); roda('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=30:d=8', '-pix_fmt', 'yuv420p', B / '7.mp4'); roda('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'sine=f=220:d=30', B / '1.mp3')
r = subprocess.run([py, 'src/prepara.py', str(T / 'bruto ção.MP4')], cwd=E, capture_output=True, text=True, encoding='utf-8'); print(r.stdout[-3000:], r.stderr[-2000:]); assert r.returncode == 0
assert 'BAQUE GRAVE' in r.stdout, 'o detector de baque não avisou o baque de teste'
for s in ('voz', 'monta', 'mix', 'revisa'): roda(py, f'src/{s}.py', cwd=E)
roda(py, 'src/capa.py', str(TP[0][0] + .5), 'F', 'Comprei com meu *irmão*', 'PRECISO VENDER | O IMÓVEL?', cwd=E)
(E / 'legenda_post.txt').write_text('legenda de teste', encoding='utf-8'); roda(py, 'src/entrega.py', 'Tésté ção', cwd=E)
q = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height', '-of', 'csv=p=0', str(next((PJ / 'POSTAR').glob('*.mp4')))], capture_output=True, text=True, check=True).stdout; print(q); assert 'h264,1080,1920' in q and 'aac' in q
assert next((PJ / 'POSTAR').glob('*CAPA*.png'), None), 'faltou a capa'
print('saídas em', PJ); print('TESTE OK')
