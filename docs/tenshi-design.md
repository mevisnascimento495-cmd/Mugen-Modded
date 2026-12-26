# Tenshi — Seirei Ken

## Visual
- Homem de cabelo branco.
- Camisa branca.
- Calça preta.

## Progressão de combate
- **100%–51%:** forma normal.
- **50%–30,01%:** fase visual planejada dos quatro tentáculos roxos escuros.
- **30%–1,01%:** os tentáculos se retraem; começa a fase visual da espada espiritual.
- **1% ou menos, ainda vivo:** limiar planejado para a sequência especial “Corte que corta o mundo: Corte Supremo — World Slash”.

## Implementação técnica — etapa atual
O controlador CNS utiliza `var(10)` como marcador de fase:
- `0`: forma normal.
- `1`: fase dos tentáculos.
- `2`: fase da espada espiritual.
- `3`: limiar reservado para World Slash.

O controlador monitora percentuais de `LifeMax` e avança de fase mesmo quando um único golpe atravessa mais de um limiar. Os estados especiais instalados são: `1600` (Tentacle Drive, primeira fase), `1610` (Spirit Wave, segunda fase; custo de 250 de energia) e `1620` (Final Spirit Pulse, acionado uma vez no limiar de 1%). Eles usam animações temporárias do KFM. O sistema de fases está conectado à lógica de combate, mas não cria os sprites originais de Tenshi ou dos tentáculos. A técnica final nomeada no conceito original permanece pendente.
