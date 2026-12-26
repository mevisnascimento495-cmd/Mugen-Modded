# Mugen-Modded — Seirei Ken

Projeto de personalização do MUGEN 1.0 para um crossover de animes, começando pelos personagens originais de **Seirei Ken**.

## Estado atual

- Base: MUGEN 1.0.
- Primeiro personagem em desenvolvimento: **Tenshi**.
- `chars/Tenshi/` é uma cópia de trabalho do Kung Fu Man (KFM), com o nome interno e o nome exibido alterados para Tenshi.
- Os sprites e as animações ainda são temporários. Tenshi ainda não possui arte de luta original nem as habilidades finais implementadas.

## Correção do cadastro

O pacote original contém arquivos `select.def` em mais de um local. O tema ativo é `data/mugen1/system.def`. Para eliminar divergência entre listas, o patch registra KFM e Tenshi e deve ser aplicado de forma consistente aos arquivos de seleção do pacote.

Lista corrigida:

```ini
kfm, stages/kfm.def
Tenshi/kfm.def, stages/kfm.def
```

O arquivo `tools/apply_selection_patch.py` aplica a lista a:
- `select.def`
- `data/select.def`
- `data/kfm/select.def`
- `data/mugen1/select.def` (cria se não existir)

O script cria cópias `.bak` antes de substituir arquivos existentes.

## Tenshi — especificação de combate

1. **100%–51% de vida:** forma normal, ataques físicos e golpes velozes.
2. **50%–31%:** quatro tentáculos roxos escuros, com ataques de longo alcance e ataques simultâneos.
3. **30%–1,01%:** os tentáculos se retraem; Tenshi saca a espada das costas e libera cortes espirituais.
4. **1%:** ativa automaticamente uma única vez o **Corte que corta o mundo: Corte Supremo — World Slash**. O dano-base é 50% da vida máxima do adversário. Bloqueio comum não reduz esse golpe; somente habilidades especiais de redução de dano podem mitigá-lo.

## Arquivos do repositório

- `patches/select.def`: lista de seleção corrigida.
- `patches/Tenshi/kfm.def`: arquivo DEF temporário com o nome Tenshi.
- `docs/tenshi-design.md`: especificação do personagem.
- `tools/apply_selection_patch.py`: script para aplicar a lista no diretório local do MUGEN.

## Observação

O ZIP original foi corrigido como pacote separado para teste. O repositório contém os arquivos de patch e documentação; ele ainda não contém uma cópia integral dos binários do MUGEN. O motor e os recursos originais do KFM pertencem aos respectivos titulares.