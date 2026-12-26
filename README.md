# Mugen-Modded — Seirei Ken

Projeto de personalização do MUGEN 1.0 para um crossover de animes, começando pelos personagens originais de **Seirei Ken**.

## Estado atual

- Base: MUGEN 1.0.
- Primeiro personagem em desenvolvimento: **Tenshi**.
- `chars/Tenshi/` é uma cópia de trabalho do Kung Fu Man (KFM), com o nome interno e o nome exibido alterados para Tenshi.
- Os sprites e as animações ainda são temporários. Tenshi ainda não possui arte de luta original nem as habilidades finais implementadas.
- A lista do tema ativo precisa existir em `data/mugen1/select.def`, porque `data/mugen.cfg` seleciona `data/mugen1/system.def` e esse tema referencia `select.def` relativamente à própria pasta.

## Cadastro de personagens

O repositório mantém:
- `patches/select.def`: lista de seleção de diagnóstico com KFM e Tenshi.
- `patches/data/mugen1/select.def`: lista do tema ativo MUGEN1, evitando depender de arquivos de fallback.
- `tools/apply_selection_patch.py`: aplica as listas consistentes e cria backups dos arquivos preexistentes.

## Tenshi — especificação de combate

1. **100%–51% de vida:** forma normal, ataques físicos e golpes velozes.
2. **50%–30,01%:** quatro tentáculos roxos escuros, com ataques de longo alcance e ataques simultâneos.
3. **30%–1,01%:** os tentáculos se retraem; Tenshi saca a espada das costas e libera cortes espirituais.
4. **1% ou menos, ainda vivo:** atinge o limiar do **Corte que corta o mundo: Corte Supremo — World Slash**. O golpe será automático, cinematográfico, de uso único e terá dano-base de 50% da vida máxima do adversário. Bloqueio comum não reduz esse golpe; somente habilidades especiais de redução de dano podem mitigá-lo.

## Controlador de fases

- `patches/Tenshi/phase_controller.cns`: bloco CNS que monitora os limiares de vida.
- `tools/apply_tenshi_phase_patch.py`: aplica o nome Tenshi no DEF e acrescenta o controlador ao CNS, criando backups `.seireiken.bak`.
- `var(10)`: 0 normal, 1 tentáculos, 2 espada espiritual, 3 limiar de World Slash.
- `var(11)`: reservado para a trava de uso único do World Slash.

**Limite desta etapa:** o controlador registra a fase em `var(10)`; ainda não troca sprites, animações, tentáculos ou espada e ainda não executa a cinemática/dano do World Slash. Isso depende dos sprites originais e dos estados de ataque que serão desenvolvidos depois.

## Observação de distribuição

Este repositório contém patches e materiais de desenvolvimento. O motor MUGEN e os recursos originais do KFM pertencem aos respectivos titulares.
