# Tenshi — Seirei Ken

## Visual
- Homem de cabelo branco.
- Camisa branca.
- Calça preta.

## Progressão de combate
- **100%–51%:** forma normal, ataques físicos e golpes velozes.
- **50%–30,01%:** quatro tentáculos roxos escuros; eles se alongam para ataques à distância e podem atacar simultaneamente com os movimentos físicos.
- **30%–1,01%:** os tentáculos se retraem; Tenshi saca a espada das costas e usa cortes espirituais.
- **1% ou menos, ainda vivo:** ativa automaticamente o limiar do “Corte que corta o mundo: Corte Supremo — World Slash”.

## World Slash
- Golpe cinematográfico.
- Uso único por combate.
- Dano-base de 50% da vida máxima do adversário.
- Não pode ser bloqueado por defesa comum.
- Somente habilidades especiais de redução de dano podem reduzir seu dano.

## Implementação técnica — mecânicas adicionadas

O controlador CNS utiliza `var(10)` como marcador de fase:
- `0`: forma normal.
- `1`: tentáculos (50%–30%).
- `2`: espada espiritual (30%–1%).
- `3`: limiar do World Slash (1% ou menos, ainda vivo).

`var(11)` impede uma segunda execução do World Slash na mesma rodada. `var(12)` registra a vida inicial do adversário e serve de base para o dano de 50%.

### Comandos
- Fase de tentáculos: **QCF+Z** = avanço de quatro faixas de ataque; **QCB+Z** = varredura.
- Fase da espada: **QCB+Z** = corte espiritual; **QCF+Z** = corte carregado (custa 300 de poder).
- World Slash: ativa automaticamente quando Tenshi chega a 1% de vida ou menos, uma vez por rodada.

### Limites atuais
As mecânicas de entrada, estados de ataque, quatro hitboxes em alturas diferentes, recuperação, pausa cinematográfica e bloqueio da guarda comum já estão nos arquivos do personagem. A implementação reutiliza as animações do KFM como placeholders: os quatro ajudantes de ataque são invisíveis e as animações de corte recebem efeitos de paleta. Ainda não existem sprites próprios de tentáculos, espada, cabelo/roupa do Tenshi nem a animação visual definitiva do World Slash. É necessária validação em execução no MUGEN 1.0; os testes automatizados verificam a instalação e a presença/idempotência dos estados, não a renderização do jogo.
