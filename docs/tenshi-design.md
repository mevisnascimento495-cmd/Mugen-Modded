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

## Implementação técnica — etapa atual
O controlador CNS utiliza `var(10)` como marcador de fase:
- `0`: forma normal.
- `1`: tentáculos.
- `2`: espada espiritual.
- `3`: limiar do World Slash.

`var(11)` fica reservado para impedir uma segunda execução do World Slash quando o estado cinematográfico for implementado.

O controlador já monitora percentuais de `LifeMax` e só avança de fase, inclusive quando um único golpe atravessa mais de um limiar. Ele não altera ainda o visual nem executa ataques: o Tenshi continua usando os sprites/animações temporários do KFM até a criação dos sprites originais e dos estados correspondentes.
