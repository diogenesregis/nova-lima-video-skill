---
name: nova-lima-video
description: Edição dos Reels do 1º Tabelionato de Notas de Nova Lima/MG (@cartorionovalima, posts de quarta e sexta) no padrão aprovado em 28/12/2026. Funciona no Windows e no Mac. Cobre a tabeliã ou a equipe falando para a câmera Sony no tripé, fala a 1,2x com a pausa real da sala, três enquadramentos fixos, zoom de corte e o zoom forte na resposta, imagens de banco do Magnific, telas de tipografia em Arboria sobre a imagem em movimento no verde da marca, legenda que acende na palavra dita com a palavra-chave em menta, selo do logo no CTA, cartela com a folha se desenhando, sons do pacote CapCut, trilha com suspense, caça ao baque grave da lapela, capa, revisão medida e entrega na pasta POSTAR. Use SEMPRE que o pedido envolver vídeo, Reels, corte, legenda, capa, trilha ou card do Trello do 1º Tabelionato de Nova Lima (ou "Nova Lima", "cartório de Nova Lima", "1º Tab Nova Lima", Natália Pinheiro, escritura, inventário, divórcio ou condomínio do cartório de Nova Lima), mesmo sem citar a skill.
---

# Reels do 1º Tabelionato de Notas de Nova Lima

O primeiro Reels deste padrão passou por seis versões até ser aprovado (`references/historico.md`). Tudo o que voltou está corrigido nos scripts e nas regras abaixo. **Todo Reels do cartório sai daqui, sem inventar outro estilo.** A criatividade fica no gancho, nas imagens de banco e no ritmo. Fonte, cor, posição e efeito não mudam.

O Diógenes cobra principalmente três coisas:
- **"Vício de Claude":** placa com rótulo pequeno, lista numerada, ✓, ícone ou som de "efeito de IA".
- **Som:** barulho no meio da fala, trilha que "parece Disney" ou "balada eletrônica".
- **Dinâmica:** a pessoa fala sem carisma, então o ritmo é que segura o vídeo.

## Antes de começar

- **Primeira vez no computador:** siga `references/instalacao.md`. No Windows o comando é `python`; no Mac, `python3`.
- Rode tudo de dentro da pasta `edit/` do projeto.
- Os arquivos pesados ficam fora do OneDrive, em `novalima_render/<projeto>`, na pasta do usuário.

## Fluxo

**0. Card e plano.** Leia o card do Trello: roteiro, legenda do post e de onde vem o bruto. Os brutos ficam em `Identidade Visual Clientes/1° TABELIONATO DE NOTAS DE NOVA LIMA/AUDIOVISUAL/<ano>/<MÊS>/VIDEOS/<dia>`.
- Arquivo que está só na nuvem trava a cópia. Peça para a pessoa baixar ou use o `copyfile`.
- Pode haver mais de um take. Ouça todos e fique com o mais limpo. O primeiro costuma ter "perdi", "posso fazer de novo?".
- Depois do passo 2, mande um plano curto e **espere o OK antes de renderizar**. O plano cobre: gancho, pergunta e resposta do suspense, falas que saem e por quê, telas de tipografia, imagens de banco, trilha e duração.

**1. Projeto.** Rode `python "<skill>/scripts/projeto_novo.py" "<pasta do projeto>"`.
- A Arboria (Bold e Book, em `Post padrão/Fonte`) e o logo branco (`Logo/PNG/...-02.png`) vêm da pasta do cliente no OneDrive. Se o script não achar, use `--marca`.
- **Nunca troque a Arboria pela Montserrat**, mesmo que os Reels antigos da equipe pareçam Montserrat. A regra é a fonte do manual da marca.

**2. Bruto.** Rode `python src/prepara.py "<bruto.MP4>"`.
- A Sony grava deitada com rotação no metadado, e o ffmpeg já entrega em pé. Bruto deitado de verdade para com aviso.
- O script mede o rosto, grava os planos A (aberto), F (fechado) e C (zoom de corte) e transcreve.
- Depois lista cada trecho de som e avisa `PODE TER TROPEÇO` e `BAQUE GRAVE`.
- Abra `verify/enquadramento.jpg`. A cabeça aparece inteira nos três.

**3. Roteiro.** Edite `src/roteiro.py`. Ele vem com a forma do vídeo aprovado e explica cada campo.
- **Gancho** em "você" (a situação da pessoa).
- **Pergunta e resposta curta** ("Não necessariamente."). É o SUSPENSE: a trilha fica abafada e quase some antes da resposta, que entra com o zoom forte (plano `Z`) e o impacto.
- **Explicação**, frase a frase.
- **CTA** "Procure o primeiro tabelionato de notas de Nova Lima", com o selo entrando no "primeiro".
- Hesitação de 0,3 s ou mais no meio da frase: divida em duas falas. A emenda some na troca de plano.

Depois rode `python src/voz.py`. Ele mostra o índice e a hora de cada palavra e avisa fala diferente do texto, som solto que parece travado e **baque grave dentro da fala**. Complete PLANOS, LEGENDA, TELAS e SELO com esses índices.

**4. Imagens de banco e trilha.**
- `python src/banco.py video "termo em inglês"` monta a folha de opções.
- `baixa ID` baixa a imagem de banco. `baixa-musica 6559` baixa a trilha aprovada.
- Buscar e baixar é grátis. Gerar qualquer coisa gasta crédito: diga quanto e espere o OK.

**5. Conferir e renderizar.**
```
python src/monta.py quadros 0 2 5 9 12 15 20 25 30 40 50 58
python src/monta.py
python src/mix.py
python src/revisa.py
```
O render de 60 s leva de 5 a 15 minutos. Rode em segundo plano.

**6. Revisão obrigatória** (`references/revisao.md`). `REPROVADO` não se entrega. Com as medidas OK, **ouça o vídeo inteiro com fone**, emenda por emenda, e abra as três folhas em tamanho grande.

**7. Capa e entrega.**
- Capa: `python src/capa.py <segundo do bruto> F "Comprei com meu *irmão*" "PRECISO VENDER | O IMÓVEL?"`.
  - Título curto, de 2 a 5 palavras. **Nunca o título inteiro do card:** a capa da v1 voltou por "título muito grande".
  - O quadro precisa ter olho aberto e boca fechada.
- Salve a legenda do card, sem mudar uma vírgula, em `edit/legenda_post.txt`.
- Rode `python src/entrega.py "TEMA"`. Ele grava o vídeo, a capa e a legenda em `POSTAR/` e uma prévia de 720p na pasta do projeto.
- Mande a prévia ao Diógenes. **Só suba no Trello depois do OK dele.** Vídeo e capa vão anexados no card (a capa vira a capa do card), e o card vai para o topo de PARA APROVAÇÃO.

## O padrão (medidas em `references/identidade.md`)

| Elemento | Regra |
|---|---|
| Fonte | Arboria (Bold nos títulos e na legenda, Book no apoio da capa). Nada de Montserrat |
| Cores | verde #0A492F, menta #0AA777, folha #1BBA88, cartela em degradê de #035130 a #003319 |
| Planos | A aberto (1,28), F fechado (1,85) e C zoom de corte (2,55), com câmera fixa e aproximação lenta de 3% em subpixel. Troca de 1,5 a 4 s, nunca dois iguais seguidos |
| Resposta | plano `Z`: zoom forte de 0,32 s com desfoque, na virada da trilha |
| Legenda | Arboria Bold 58 branca, base em y 1452, de 2 a 4 palavras; a palavra acende quando é dita; caixa menta só na palavra-chave, uma por frase no máximo |
| Telas de tipografia | até 2 por vídeo, no termo do serviço. A imagem de banco segue andando por baixo, desfocada no verde. A última linha fica na cor da folha. Corte seco, e as palavras entram depois do corte |
| Banco | 4 a 6 imagens de banco de 1,5 a 2,5 s, ligadas ao que ela diz, com cara de Brasil, só no meio da fala |
| Selo | caixa verde com o logo branco no CTA |
| Fim | cunha em V verde sobe (0,2 s); cartela com a folha (caule e 5 chevrons) se desenhando e o texto do logo; 3,4 s |
| Fala | 1,2x; a pausa é o fundo REAL da sala (nunca silêncio digital), com emendas cruzadas de 24 ms |
| Trilha | 6559 "Apricots" (lounge calmo), 17 LU abaixo da voz; suspense na pergunta; o fim da faixa cai na cartela |
| Sons | só o pacote CapCut da agência (`edit/capcut`), nos níveis do `mix.py` |
| Master | −14 LUFS, pico −1,5 dBFS |

## O que não fazer (tudo isto já voltou)

- **Placa com rótulo pequeno em cima do título, lista numerada, ✓, ícone ou emoji.** É o "vício de Claude" da v1.
- Trilha "Disney" (6834) ou "balada eletrônica" (3473). Trilha nova: lounge ou acústica calma, e mande ao Diógenes antes.
- Efeito sonoro gerado ou de fora do pacote CapCut.
- **Barulho no meio da fala.** Silêncio digital nas pausas soa como corte. Baque de lapela (algo batendo ou caindo) não pode ficar no começo nem no fim de uma fala.
  - O Whisper junta o baque à palavra seguinte, por isso o `BAQUE GRAVE` do `voz.py` é obrigatório resolver.
  - Foram três versões até achar o certo: o baque estava **antes** do "Será", não depois do "imóvel".
- Tela de tipografia com o rosto dela por baixo, ou um quadro nítido dela antes do verde.
- Imagem de banco mal recortada (cabeça ou mão cortada), com texto em inglês ou dólar.
- Prometer resultado: é cartório. A legenda diz só o que ela disse.
