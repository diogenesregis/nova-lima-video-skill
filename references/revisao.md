# Revisão obrigatória

`python src/revisa.py` mede. Depois, os olhos e os ouvidos: abra as folhas em tamanho grande e **ouça o vídeo inteiro com fone**. O barulho que voltou três vezes no primeiro vídeo não aparecia em nenhuma medida geral.

1. **Som, emenda por emenda.**
   - Entre uma fala e outra só pode haver o fundo da sala: nada de clique, baque ou respiro forte.
   - Todo `BAQUE GRAVE` do `prepara.py`/`voz.py` precisa estar resolvido: o corte fica fora dele ou o trecho vai para `LIMPA`.
   - Para conferir um ponto, meça o grave (<150 Hz) do `voz.wav` em janelas de 20 ms. Na pausa ele fica abaixo de −50 dB.
2. **`pior_rosto.jpg`:** o momento em que o selo chega mais perto do queixo. A folga precisa ser positiva (o vídeo aprovado tem 369 px).
3. **`emendas.jpg`:** o último e o primeiro quadro de cada corte. Procure:
   - legenda que sobrou;
   - olho fechado longo;
   - dois planos iguais;
   - quadro nítido dela antes de uma tela de tipografia.
4. **`varredura.jpg`:** leia como história.
   - A imagem de banco combina com a frase?
   - A cabeça e as mãos estão inteiras no recorte?
   - Tem texto em inglês?
5. **Fala:** 95% ou mais igual ao roteiro. Diferença no fim de uma fala costuma ser corte comendo a palavra: aumente o fim em 0,1 s. Um "e aí" na cartela é o Whisper inventando palavra em cima da trilha.
   - `PODE PARECER TRAVADO` é obrigatório resolver.
6. **Ritmo:** nenhum plano passa de 6 s, e nenhuma imagem de banco ou tela cai num silêncio.
7. **Trilha:** de 15 a 18 LU abaixo da voz (o `mix.py` imprime), sem cara de Disney nem de balada.
8. **Cartório:** a legenda e as telas dizem só o que ela disse, com o nome do ato e a grafia conferidos.

Conserto é no `roteiro.py`. Mudou FALAS, VEL, PAUSAS ou LIMPA: rode o `voz.py` de novo antes do `monta.py`.
