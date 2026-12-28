# ROTEIRO do Reels. Modelo com a FORMA do 1º Reels aprovado (extinção de condomínio, 28/12/2026): 17 falas, 60 s.
# Tempos das FALAS em segundos do BRUTO (prepara.py lista as ilhas de som). Índice de palavra começa em 0 (voz.py mostra).
# Troque tudo abaixo pelo conteúdo do vídeo novo. Os textos e tempos daqui são só exemplo.
VEL = 1.20                      # velocidade da fala: 1,2x (fala lenta cansa). Não mude sem o OK do Diógenes
PAUSA = 0.18                    # respiro entre uma fala e a outra (s, já no vídeo pronto); é a pausa REAL da gravação, com o fundo da sala
FIM = 3.4                       # cartela final com a folha se desenhando (s)
MUSICA = 6559                   # id do banco grátis do Magnific ("Apricots", lounge calmo, APROVADA). Reprovadas: 6834 "parece Disney", 3473 "balada eletrônica"
MUSICA_FIM = 75.0               # segundo da faixa em que ela começa a terminar: cai na cartela
SUSPENSE = ((2, 0), (3, 0))     # da pergunta até a resposta: trilha abafada que some 0,25 s antes da resposta; na resposta ela volta cheia, com impacto e zoom forte (plano Z)

# (início, fim, texto exato). Uma fala por frase ou oração completa; o corte cai em silêncio de verdade.
# Hesitação no meio da frase (0,3 s ou mais): divida em duas falas; a emenda some com a troca de plano.
# BAQUE GRAVE avisado pelo prepara/voz: o corte de começo e de fim fica FORA dele (foi o "barulho de algo caindo" que voltou 3 vezes no 1º vídeo).
FALAS = [
    (18.34, 23.14, 'Você comprou um imóvel com seu irmão, mas os planos mudaram.'),     # GANCHO: situação da pessoa, em "você"
    (24.62, 30.97, 'Ele quer a parte dele em dinheiro, e você quer ficar com o imóvel.'),
    (32.75, 35.58, 'Será que é preciso vender a casa?'),                                  # PERGUNTA (abre o SUSPENSE)
    (35.68, 36.96, 'Não necessariamente.'),                                               # RESPOSTA curta (plano Z, virada da trilha)
    (45.72, 50.96, 'Existe um caminho para isso no cartório.'),                           # EXPLICAÇÃO, frase a frase
    (52.82, 55.80, 'Ele pode ser feito por escritura pública.'),
    (96.17, 98.86, 'Está passando por uma situação parecida?'),                           # CTA: pergunta
    (99.58, 106.04, 'Procure o primeiro tabelionato de notas de Nova Lima.'),             # CTA: o selo entra no "primeiro"
]
# baques graves EMBAIXO de uma palavra (mão na lapela): trechos do BRUTO que levam corte de graves em 220 Hz, sem mexer no resto
LIMPA = []
PAUSAS = {1: 0, 2: .06}         # pausa diferente depois de uma fala (pergunta emendada na resposta; lista que continua)

# planos: (fala, palavra que abre o plano, tipo). Corte seco, numa pausa ou entre palavras, de preferência NA palavra-chave.
#   A aberto | F fechado | C zoom de corte (rosto), só nas batidas | Z zoom forte em movimento (só na resposta do SUSPENSE)
#   'B:id' imagem de banco com a voz dela por cima | 'T:n' tela de tipografia n
# ritmo com contraste: planos de 1,5 a 4 s, nunca dois iguais seguidos, imagem de banco só no MEIO da fala (nunca num silêncio)
PLANOS = [
    (0, 0, 'F'), (0, 7, 'B:8889863'),
    (1, 0, 'A'), (1, 8, 'F'),
    (2, 0, 'A'), (3, 0, 'Z'),
    (4, 0, 'F'), (4, 4, 'B:4887993'),
    (5, 0, 'A'), (5, 4, 'B:3015360'), (5, 6, 'T:0'),
    (6, 0, 'F'), (7, 0, 'A'),
]
# imagens de banco (grátis, Magnific): id: (segundo de início no arquivo, centro x do recorte vertical no original). Cara de Brasil, sem texto em inglês.
BANCO = {
    '8889863': (0.0, 975),      # dois homens num terreno, um aponta
    '4887993': (3.0, 1180),     # chave passando de uma mão pra outra
    '3015360': (1.0, 2050),     # mão assinando o documento
}
# telas de tipografia (até 2 por vídeo, no termo do serviço): a imagem do banco segue andando por baixo, no verde da marca;
# cada palavra entra quando é dita, a última linha na cor da folha; sem legenda por cima. linhas: (texto, fala, 1ª palavra, última palavra)
TELAS = [
    dict(fundo=('3015360', 2.2), linhas=[('ESCRITURA', 5, 6, 6), ('PÚBLICA', 5, 7, 7)]),
]
# legenda: um item por fala; '|' separa os blocos (2 a 4 palavras, como no perfil); *palavra* ganha a caixa menta.
# Caixa menta é rara (uma palavra por frase, no máximo): em toda palavra vira enfeite. Na tela de tipografia a legenda some sozinha.
LEGENDA = [
    'Você comprou | um imóvel | com seu *irmão,* | mas os planos | mudaram.',
    'Ele quer | a parte dele | em *dinheiro,* | e você quer | ficar com o imóvel.',
    'Será que é preciso | *vender* a casa?',
    'Não *necessariamente.*',
    'Existe um caminho | para isso | no cartório.',
    'Ele pode ser feito | por *escritura pública.*',
    'Está passando | por uma situação | parecida?',
    'Procure o primeiro | tabelionato de notas | de *Nova Lima.*',
]

SELO = (7, 2)                   # caixa verde com o logo entra na palavra dita ("primeiro") e fica até o fim da fala
