# nova-lima-video

Skill do Claude Code para os Reels do 1º Tabelionato de Notas de Nova Lima/MG, no padrão aprovado em 28/12/2026. **Funciona no Windows e no Mac.**

## Instalar (instruções para o Claude)

O `SKILL.md` precisa ficar direto em `~/.claude/skills/nova-lima-video/`.

Windows (PowerShell):
```powershell
git clone --depth 1 https://github.com/diogenesregis/nova-lima-video-skill "$env:USERPROFILE\.claude\skills\nova-lima-video"
```
Mac:
```bash
git clone --depth 1 https://github.com/diogenesregis/nova-lima-video-skill ~/.claude/skills/nova-lima-video
```

Se a skill já estiver instalada, rode `git -C <pasta> pull`. Depois siga `references/instalacao.md`; o teste é opcional. Se a skill não aparecer, abra uma conversa nova ou leia o `SKILL.md` direto.

A fonte (Arboria) e o logo do cliente não vêm neste repositório. O `projeto_novo.py` busca os dois na pasta do cliente, no OneDrive da agência.

## Incluídos
- `assets/modelos/yunet.onnx`: o detector de rosto YuNet, do OpenCV Zoo (licença MIT).
- `assets/capcut/`: os 6 efeitos do pacote CapCut da agência usados no padrão.

O `tests/teste_sintetico.py` roda a skill inteira com imagem e voz sintéticas.
