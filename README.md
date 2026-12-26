# Mugen-Modded — Seirei Ken

Projeto de personalização do MUGEN 1.0 para um crossover de animes, começando pelos personagens originais de **Seirei Ken**.

## Estado atual

- Base: MUGEN 1.0.
- Primeiro personagem em desenvolvimento: **Tenshi**.
- A instalação de Tenshi ainda usa a pasta/sprites do Kung Fu Man (KFM) como base temporária.
- O instalador agora consegue criar a pasta `chars/Tenshi` a partir do KFM local, ajustar o nome, aplicar o rastreador de fases e adicionar Tenshi à lista ativa sem apagar os outros personagens.
- A arte de luta original, as mudanças visuais de fase e os golpes exclusivos ainda não estão implementados.

## Instalação do template

Use `tools/install_tenshi.py` com Python 3, apontando para a pasta que contém `mugen.exe`:

```bash
python tools/install_tenshi.py "/caminho/para/MUGEN"
```

O instalador:
1. Confere se a pasta informada é uma instalação MUGEN.
2. Copia para `chars/Tenshi` os arquivos do KFM que estiverem faltando, sem sobrescrever arquivos já existentes.
3. Altera `name` e `displayname` no DEF para Tenshi.
4. Acrescenta os controladores de fase ao `[Statedef -2]` existente, sem criar uma seção duplicada.
5. Localiza a lista de seleção usada pelo motif ativo e acrescenta Tenshi sem substituir os personagens já listados.
6. Cria backups `.seireiken.bak` dos arquivos alterados.

O instalador preserva uma pasta Tenshi que já exista e apenas completa os arquivos ausentes. Se ainda faltar algum arquivo essencial depois disso, ele interrompe a instalação sem apagar seus arquivos. O script requer Python 3.10 ou superior.

## Cadastro de personagens

O repositório mantém:
- `patches/select.def`: lista de seleção de diagnóstico com KFM e Tenshi.
- `patches/data/mugen1/select.def`: lista de referência do tema MUGEN1.
- `tools/apply_selection_patch.py`: patch antigo de lista de seleção para testes controlados.
- `tools/install_tenshi.py`: instalador não destrutivo recomendado para a instalação local.

## Tenshi — especificação de combate

1. **100%–51% de vida:** forma normal, ataques físicos e golpes velozes.
2. **50%–30,01%:** quatro tentáculos roxos escuros, com ataques de longo alcance e ataques simultâneos.
3. **30%–1,01%:** os tentáculos se retraem; Tenshi saca a espada das costas e libera cortes espirituais.
4. **1% ou menos, ainda vivo:** atinge o limiar do **Corte que corta o mundo: Corte Supremo — World Slash**. O golpe planejado será automático, cinematográfico, de uso único e terá dano-base de 50% da vida máxima do adversário. Bloqueio comum não reduz esse golpe; somente habilidades especiais de redução de dano podem mitigá-lo.

## Controlador de fases

- `patches/Tenshi/phase_controller.cns`: bloco CNS que monitora os limiares de vida.
- `tools/apply_tenshi_phase_patch.py`: aplica a identidade Tenshi no DEF e acrescenta/mescla o controlador no CNS, criando backups `.seireiken.bak`.
- `var(10)`: 0 normal, 1 limiar dos tentáculos, 2 limiar da espada, 3 limiar do World Slash.
- `var(11)`: reservado para a trava de uso único do World Slash.

**Limite desta etapa:** o controlador apenas registra a fase em `var(10)`. Ele ainda não troca sprites, não mostra tentáculos ou espada e não executa a cinemática/dano do World Slash. Enquanto os sprites originais não forem integrados, o personagem continuará visualmente baseado no KFM.

## Testes automatizados

Os testes de regressão verificam a criação de backups, a mesclagem do controlador em um `[Statedef -2]` existente, a preservação de arquivos personalizados, a resolução da lista ativa e a adição idempotente de Tenshi à seleção.

Execute localmente na raiz do repositório:

```bash
python -m unittest discover -s tests -v
```

O GitHub Actions executa essa mesma suíte a cada push na branch `main` e em pull requests direcionados a ela. Esses testes validam os scripts; não substituem um teste dentro do MUGEN 1.0.

## Próximas etapas

1. Criar e integrar sprites originais do Tenshi.
2. Substituir as animações temporárias e ajustar caixas de colisão.
3. Implementar os tentáculos, a espada espiritual e os ataques de cada fase.
4. Implementar a cinemática automática e a trava de uso único do World Slash.
5. Testar a build no MUGEN 1.0 e revisar o `mugen.log`.

## Observação de distribuição

Este repositório contém patches e materiais de desenvolvimento. O motor MUGEN e os recursos originais do KFM pertencem aos respectivos titulares.
