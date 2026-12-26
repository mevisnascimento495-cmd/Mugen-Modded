# Tenshi — Seirei Ken

## Visual original planejado
- Homem de cabelo branco.
- Camisa branca.
- Calça preta.
- Silhueta e proporções consistentes em todas as animações.

## Progressão de vida
- **100%–50,01%:** forma normal.
- **50%–30,01%:** fase despertada; etapa visual planejada para os quatro tentáculos roxo-escuros.
- **30%–1,01%:** fase avançada; etapa visual planejada para a manifestação da espada espiritual e retração dos tentáculos.
- **1% ou menos, ainda vivo:** limiar reservado à sequência final “Corte que corta o mundo: Corte Supremo — World Slash”.

O controlador CNS usa `var(10)` como marcador monotônico: `0` normal, `1` despertada, `2` avançada e `3` limiar final. Ele monitora `LifeMax` e pode avançar diretamente para uma fase posterior se um único golpe cruzar mais de um limite.

## Combate implementado nesta etapa
Foram adicionados quatro especiais **desarmados**, selecionados conforme a fase:

| Comando | Fase | Estado | Função |
|---|---:|---:|---|
| `↓, ↘, → + Z` | 1 | 2500 | Impacto de palma com efeito violeta |
| `↓, ↙, ← + Z` | 1 | 2515 | Golpe de avanço |
| `↓, ↘, → + Z` | 2 | 2520 | Sequência de dois impactos |
| `↓, ↙, ← + Z` | 2 | 2530 | Golpe carregado, consome 300 de energia |

As técnicas usam provisoriamente as animações marciais 1400, 1410 e 1420 já presentes no template KFM. As caixas de ataque vêm dessas animações; os efeitos de paleta e afterimage distinguem as técnicas. Os IDs de estado adicionados são verificados antes da instalação para evitar colisões.

## O que continua pendente
- Sprite original de Tenshi (cabelo branco, camisa branca e calça preta), incluindo retrato e paletas.
- Animações originais de idle, caminhada, defesa, saltos, golpes básicos e reações de dano.
- Arte visual da fase dos quatro tentáculos e da fase avançada.
- Integração dos efeitos visuais definitivos das fases.
- Teste de execução no MUGEN 1.0 com `mugen.log`.

A implementação atual é uma base de combate com quatro especiais desarmados sobre o template KFM, não a apresentação visual final de Tenshi. O plano de produção de sprites está em `docs/tenshi-sprite-production.md`.
