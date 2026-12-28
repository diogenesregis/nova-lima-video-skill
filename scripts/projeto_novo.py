# projeto novo. uso: python "<pasta da skill>/scripts/projeto_novo.py" "<pasta do projeto>" [--marca "<pasta 1° TABELIONATO DE NOTAS DE NOVA LIMA>"]
# cria edit/ (src, fontes, marca, modelos, capcut, verify) e POSTAR/. Não apaga nem troca roteiro que já exista.
# A fonte (Arboria) e o logo são do cliente e não vêm na skill: saem da pasta dele em Identidade Visual Clientes, no OneDrive da agência.
import os, sys, shutil, unicodedata
from pathlib import Path
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
SK = Path(__file__).resolve().parent.parent; a = sys.argv[1:]; marca = None
if '--marca' in a: i = a.index('--marca'); marca = Path(a[i + 1]); del a[i:i + 2]
if not a: raise SystemExit('diga a pasta do projeto')
E = Path(a[0]).resolve() / 'edit'; nf = lambda s: unicodedata.normalize('NFC', s).lower().replace('º', '°')
for d in ('src', 'fontes', 'marca', 'modelos', 'capcut', 'verify'): (E / d).mkdir(parents=True, exist_ok=True)
(E.parent / 'POSTAR').mkdir(exist_ok=True)
for f in (SK / 'scripts').glob('*.py'):
    if f.name == 'projeto_novo.py': continue
    o = E / 'src' / ('roteiro.py' if f.name == 'roteiro_modelo.py' else f.name)
    if o.name == 'roteiro.py' and o.exists(): continue
    shutil.copy2(f, o)
for d in ('modelos', 'capcut'):
    for f in (SK / 'assets' / d).iterdir(): shutil.copy2(f, E / d / f.name)
NOME = '1° tabelionato de notas de nova lima'
def acha_marca():
    if os.environ.get('NOVALIMA_MARCA'): return Path(os.environ['NOVALIMA_MARCA'])
    h = Path.home(); rz = [Path(os.environ[k]) for k in ('OneDriveCommercial', 'OneDrive', 'OneDriveConsumer') if os.environ.get(k)] + list(h.glob('OneDrive*')) + list((h / 'Library' / 'CloudStorage').glob('OneDrive*'))
    rz += [p for p in h.iterdir() if p.is_dir() and not p.name.startswith('.') and p.name not in ('Library', 'AppData')]   # pasta compartilhada sincronizada fora do OneDrive pessoal
    for r in rz:
        for m in ('*', '*/*', '*/*/*'):
            try:
                for p in r.glob(m):
                    if p.is_dir() and nf(p.name) == NOME and (p / 'Logo').exists(): return p
            except OSError: continue
marca = marca or acha_marca(); falta = []
# o vídeo aprovado usa Arboria Bold (título, legenda) e Book (apoio da capa); logo branco com a folha (o "-02" da pasta Logo/PNG)
QUER = {'fontes/Arboria-Bold.ttf': ('arboria-bold.ttf', ''), 'fontes/Arboria-Book.ttf': ('arboria-book.ttf', ''),
        'marca/logo_branco.png': (NOME + '-02.png', 'png')}
arqs = [Path(r) / f for r, _, fs in os.walk(marca) for f in fs] if marca and marca.exists() else []
for o, (nome, pasta) in QUER.items():
    if (E / o).exists(): continue
    c = [f for f in arqs if nf(f.name) == nome and (not pasta or nf(f.parent.name) == pasta)]
    if c: shutil.copyfile(c[0], E / o)   # copyfile: também baixa o arquivo que está só na nuvem
    else: falta.append(f'{o}  (arquivo "{nome}")')
print('projeto pronto em', E); print('marca:', marca or 'NÃO ACHEI a pasta do cliente')
if falta: print('FALTAM arquivos da marca:\n  ' + '\n  '.join(falta) + '\nPeça à pessoa o caminho da pasta "1° TABELIONATO DE NOTAS DE NOVA LIMA" (em Identidade Visual Clientes, no OneDrive da agência; a fonte fica em "Post padrão/Fonte") e rode de novo com --marca "<caminho>". Não troque por outra fonte.'); raise SystemExit(1)
print('próximo: entre na pasta edit e rode  python src/prepara.py "<bruto>"')
