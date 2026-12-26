# Mugen-Modded — Seirei Ken

Projeto de personalização do MUGEN 1.0 para um crossover de animes, começando pelos personagens originais de **Seirei Ken**.

## Estado atual

- Base utilizada: MUGEN 1.0.
- Primeiro personagem em desenvolvimento: **Tenshi**.
- A pasta `chars/Tenshi/` é, por enquanto, uma cópia de trabalho do Kung Fu Man (KFM), com o nome interno e o nome exibido alterados para Tenshi.
- Os sprites e as animações ainda são temporários. Tenshi ainda não possui arte de luta original nem as habilidades finais implementadas.

## Correção de cadastro

O pacote original contém vários arquivos `select.def` em locais diferentes. Para evitar que a tela de seleção leia uma lista antiga, o patch em `patches/select.def` deve ser copiado para:

- `mugen/select.def`
- `mugen/data/select.def`
- `mugen/data/kfm/select.def`
- `mugen/data/mugen1/select.def` (criar se não existir)

O patch mantém KFM e KFM720 e registra Tenshi por meio de `Tenshi/kfm.def`.

## Tenshi — especificação de combate

1. **100%–51% de vida:** forma normal, ataques físicos e golpes velozes.
2. **50%–31%:** quatro tentáculos roxos escuros, com ataques de longo alcance e ataques simultâneos.
3. **30%–1,01%:** os tentáculos se retraem; Tenshi saca a espada das costas e libera cortes espirituais.
4. **1%:** ativa automaticamente uma única vez o **Corte que corta o mundo: Corte Supremo — World Slash**. O dano-base é 50% da vida máxima do adversário. Bloqueio comum não reduz esse golpe; somente habilidades especiais de redução de dano podem mitigá-lo.

## Arquivos

- `patches/select.def`: lista de seleção corrigida e consistente.
- `patches/Tenshi/kfm.def`: arquivo DEF temporário com o nome Tenshi.
- `docs/tenshi-design.md`: especificação resumida do personagem.

## Observação de distribuição

Este repositório mantém patches e materiais de desenvolvimento. O motor MUGEN e os recursos originais do KFM pertencem aos respectivos titulares; este projeto não reivindica sua autoria.
