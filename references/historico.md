# Histórico: o que o Diógenes reprovou e aprovou

1º Reels, extinção de condomínio (28/12/2026): **v6 aprovada.** O roteiro real dessa versão fica no projeto do cliente, em `USE-VIDEO/NOVA LIMA 1TAB - EXTINCAO CONDOMINIO/edit/src/roteiro.py`, no OneDrive da agência.

| Versão | O que voltou | O que mudou |
|---|---|---|
| v1 | "muito vício de Claude", "o áudio não tá bom", "bateu alguma coisa no meio da fala", "essa menina é zero carisma", "título da capa muito grande" | Saíram as placas com rótulo, a lista numerada e os ✓. Pausa com o fundo real da sala no lugar do silêncio digital. Emenda que deixava buraco de 20 ms corrigida. Fala a 1,2x, imagens de banco, telas de tipografia e zoom de corte. Capa curta |
| v2 | "estouro antes do 'Será que'", "trilha parece Disney" (6834), "'Não necessariamente' mais dramático, com zoom em movimento forte", "melhorar os efeitos do CapCut", "motions usando o Magnific", "cuidado com motions e efeitos de Claude" | Plano Z na resposta, pacote CapCut nos níveis da Propulse, telas sobre a imagem de banco em movimento |
| v3 | "o estouro persiste… é só remover esse silêncio", "trilha horrível… que não pareça balada eletrônica" (3473) | Trilha 6559 "Apricots" e silêncio tirado |
| v4 | "entre 'integral do imóvel' e 'será que' o barulho da batida continua" | Corte antes de um baque depois do "imóvel" e LIMPA nesse trecho |
| v5 | "como se algo tivesse caindo… estamos na V5 e você ainda não conseguiu resolver" | **A causa real:** 0,3 s de baque grave ANTES do S do "Será", que o Whisper juntava à palavra. A fala passou a começar depois dele. Daí nasceu o detector `baques()` |
| v6 | aprovada: "finalmente" | — |

Lições que viraram regra:
- **"Bateu alguma coisa" ou "barulho de algo caindo":** procure grave forte com pouca voz em volta de TODAS as emendas, inclusive antes da palavra seguinte. Medir só depois da palavra anterior não basta.
- **A pessoa sem carisma não se resolve com mais efeito.** Ela se resolve com fala a 1,2x, troca de plano na palavra-chave, contraste entre a pergunta abafada e a resposta forte, e imagens de banco no meio da fala.
- Ela gagueja de leve. Se houver um take só, divida a fala na hesitação e cubra a emenda com troca de plano.
