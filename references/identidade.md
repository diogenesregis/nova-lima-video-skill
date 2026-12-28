# Identidade do 1º Tabelionato de Notas de Nova Lima (medida no perfil e no PSD "padrão reels captação")

A marca em uso é a da pasta `Identidade Visual Clientes/1° TABELIONATO DE NOTAS DE NOVA LIMA`.
- **Fonte: Arboria.** O PSD usa Black no título e Book no texto. A Black não existe na pasta, e o vídeo aprovado usa a Bold.
- Os Reels antigos da equipe parecem Montserrat, mas não vale: a fonte vem do manual da marca.

## Cores
| Uso | Cor |
|---|---|
| verde da marca (selo, tinta das telas) | #0A492F |
| menta (caixa da palavra-chave) | #0AA777 |
| folha do logo (última linha da tela, desenho da cartela) | #1BBA88 |
| cartela, em degradê de cima para baixo | #035130 a #003319, com 5 riscos diagonais discretos |

## Quadro (1080x1920, 30 qps)
- **Câmera fixa.** Sony 4K no tripé. O recorte de cada plano é fixo e só tem a aproximação lenta de 3% por warpAffine em subpixel. Zoom com `scale+crop` anda em degraus, e a tela treme.
- **Planos:**
  - A = 1,28 do bruto, olhos a 23% da altura;
  - F = 1,85, olhos a 25%;
  - C = 2,55, olhos a 31%.
  - Ajuste com `ZOOM_A`/`ZOOM_F`/`ZOOM_C` e `REFAZ=1` no `prepara.py`.
- **Z (resposta):** sai do F e chega a 1,40x em 0,32 s, com desfoque radial, e depois segue fechando devagar.
- **Transições:** zoom com desfoque, no padrão aprovado da Propulse.
  - Telas de tipografia: 6 quadros antes e 10 depois.
  - Imagens de banco: 3 e 5.
  - Entre planos dela, corte seco.
- **Cor:**
  - meio-tom um fio mais claro (`NOVALIMA_GAMA` 0,93) e curva em S leve;
  - sombra puxando de leve pro verde-azulado e saturação 0,9;
  - de y 1000 para baixo o quadro escurece rumo ao verde, onde a legenda fica, sem tocar o rosto.
- **Imagens de banco:** recorte vertical, cor puxada pro clima do vídeo (saturação 0,8, gama 1,08) e aproximação de 4%.

## Texto
- **Legenda:**
  - Arboria Bold 58, branca, sombra leve;
  - base em y 1452, até 780 px de largura, de 2 a 4 palavras por bloco;
  - o bloco entra com 50% de opacidade e cada palavra acende quando é dita;
  - caixa menta (raio 7) atrás da palavra-chave.
- **Telas de tipografia:**
  - Arboria Bold 118, espaçamento 2;
  - linhas centradas na altura do meio, última linha na cor da folha;
  - fundo: a imagem de banco andando, desfoque 2,5, saturação 0,5, misturada 58% ao verde;
  - se a tela vem logo depois da mesma imagem de banco, a imagem continua de onde estava.
- **Selo:**
  - caixa verde #0A492F (opacidade 245, raio 8), em y 1150, com o logo branco de 560 px;
  - entra na palavra do roteiro (`SELO`) e fica até 0,1 s antes do fim da fala.
- **Área segura:** nenhum texto abaixo de y 1536, onde fica a interface do Reels.

## Fim
- Cunha em V verde sobe de baixo em 0,2 s (o desenho das linhas da folha).
- Cartela de 3,4 s:
  - a folha se desenha: caule e depois os 5 pares de chevrons, linha de 8 px;
  - sobe 125 px;
  - o texto do logo entra embaixo.

## Som
- **Voz:**
  - 1,2x (atempo);
  - passa-alta de 110 Hz duas vezes, EQ leve, de-esser e compressor 2:1;
  - nivelada em −16 LUFS.
- **Pausas:** o fundo real da sala, com emendas cruzadas de 24 ms (seno/cosseno). Trecho contínuo no bruto vira linear.
- **Trilha:**
  - 6559 "Apricots", recorte de −4 dB em 2,6 kHz, 17 LU abaixo da voz;
  - sobe 2,6x na cartela;
  - o fim natural da faixa (`MUSICA_FIM`) cai na cartela.
- **Suspense:**
  - da pergunta até a resposta, a trilha passa por passa-baixa de 700 Hz;
  - 0,25 s antes da resposta ela cai para 15%;
  - na resposta volta cheia, junto com o tr_13.
- **Pacote CapCut** (pico alinhado no instante, nível pelo pico):

| Momento | Som | Nível |
|---|---|---|
| entrada da tela | quick_whoosh | −15 |
| entrada da imagem de banco | tr_09 | −22 |
| resposta | tr_13 | −16 |
| corte para C | tr_08 | −27 |
| selo | woosh_9 | −22 |
| cortina | quick_whoosh | −15 |
| logo da cartela | tr_18 | −15 |

- **Master:** −14 LUFS, pico −1,5 dBFS, 48 kHz.

## Capa
- A foto dela (plano F) com um degradê verde-escuro a partir de y 820.
- Texto dentro do recorte 3:4 do grid (y 240 a 1680):
  - linha de apoio em Arboria Book 52, com *negrito* em Bold;
  - título curto em Arboria Bold de até 100, que encolhe até caber em 880 px.
- O logo branco de 430 px fica no pé.
