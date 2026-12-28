# Instalação (uma vez por computador)

O Claude faz tudo isto sozinho quando a pessoa pede "prepara meu computador pra skill nova-lima-video". Tudo é gratuito.

## Windows 10/11
1. **Python 3.11 a 3.13:** rode `winget install Python.Python.3.12`. Feche e abra o terminal.
2. **ffmpeg completo:** rode `winget install Gyan.FFmpeg`. Para conferir, `ffmpeg -hide_banner -filters | findstr zscale` tem que mostrar uma linha. Sem o `zscale`, o vídeo HDR do iPhone não converte. Os brutos da Sony não precisam dele.
3. **Bibliotecas:** rode `python -m pip install -r "<pasta da skill>\requirements.txt"`.
4. **Transcrição:**
   - O modelo `large-v3` do Whisper (~3 GB) baixa sozinho no primeiro uso.
   - Com placa NVIDIA, usa a placa. Sem ela, um take de 100 s leva alguns minutos.
   - Em computador fraco, use `WHISPER_MODELO=medium` e confira mais o texto.
5. **Chave do Magnific** (só para baixar imagem de banco e trilha do banco grátis): a própria pessoa roda `python -m keyring set magnific-api-key cab` e cola a chave no terminal. Ela fica no Gerenciador de Credenciais. Nunca peça a chave no chat.
6. **Pasta do cliente:** `Identidade Visual Clientes\1° TABELIONATO DE NOTAS DE NOVA LIMA`, no OneDrive da agência, tem que estar sincronizada. Se ela fica em outro lugar, use `--marca` ou crie a variável `NOVALIMA_MARCA`.
7. Se aparecer caractere estranho no terminal, rode `setx PYTHONUTF8 1` e abra o terminal de novo.

No Git Bash, a variável vai na frente do comando: `WHISPER_MODELO=medium python src/voz.py`. No PowerShell: `$env:WHISPER_MODELO="medium"; python src/voz.py`.

## Mac
1. Rode `brew install ffmpeg`.
2. Crie um ambiente separado: `python3 -m venv ~/novalima-venv && ~/novalima-venv/bin/pip install -r <skill>/requirements.txt mlx-whisper`.
   - Use o Python 3.11 a 3.13. O 3.15 ainda não instala tudo.
   - O `mlx-whisper` é opcional e deixa a transcrição mais rápida em chip Apple.

## Ajustes
- `NOVALIMA_RENDER`: outra pasta para os arquivos pesados. Um projeto ocupa de 1 a 3 GB.
- `NOVALIMA_PARTES`: quantas partes renderizam ao mesmo tempo. Com menos de 16 GB de memória, use 2.

## Teste (opcional)
1. Instale um componente a mais: `python -m pip install scikit-image`.
2. Rode `python "<skill>/tests/teste_sintetico.py"`. Ele faz um vídeo curto do começo ao fim, com um baque de propósito, sem material do cliente e sem chave.
3. Se terminar com `TESTE OK`, está tudo pronto.
