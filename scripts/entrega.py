# entrega. uso: python src/entrega.py "TEMA DO VÍDEO"   -> POSTAR/ (vídeo grande + capa de verify/capa.png + LEGENDA.txt) e PREVIA 720p na pasta do projeto
# a legenda do post vem do card SEM mudar uma vírgula: salve antes em edit/legenda_post.txt
import sys, shutil
from comum import *
if len(sys.argv) < 2: raise SystemExit('diga o tema: python src/entrega.py "EXTINCAO DE CONDOMINIO"')
R = pasta_render(); nome = '1º TAB NOVA LIMA - ' + sys.argv[1].upper(); D = PROJ / 'POSTAR'; D.mkdir(exist_ok=True)
shutil.copy2(R / 'final.mp4', D / f'{nome} - REELS.mp4')
if (EDIT / 'verify' / 'capa.png').exists(): shutil.copy2(EDIT / 'verify' / 'capa.png', D / f'{nome} - CAPA (REELS).png')
if (EDIT / 'legenda_post.txt').exists(): shutil.copy2(EDIT / 'legenda_post.txt', D / f'{nome} - LEGENDA.txt')
else: print('AVISO: falta edit/legenda_post.txt (a legenda do card)')
pv = R / 'previa.mp4'   # grava fora do OneDrive e só depois copia
roda(['ffmpeg', '-y', '-v', 'error', '-i', R / 'final.mp4', '-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', '22', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', pv])
o = PROJ / f'PREVIA 720p - {sys.argv[1].upper()}.mp4'; shutil.copy2(pv, o)
if abs(info(o)['dur'] - info(R / 'final.mp4')['dur']) > .1: raise SystemExit('a prévia saiu incompleta: rode de novo')
print('pronto em', D)
