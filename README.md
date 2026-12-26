# Mugen-Modded — Seirei Ken

Projeto de jogo de luta 2D baseado no MUGEN 1.0, começando pelos personagens originais de **Seirei Ken**.

## Entrega do jogo completo

O arquivo final esperado é um ZIP extraível com esta estrutura:

\`\`\`text
Seirei-Ken-MUGEN/
├── mugen.exe
├── data/
├── chars/
├── stages/
├── font/
└── SEIREI-KEN-START.txt
\`\`\`

O ZIP não é gerado a partir deste repositório sozinho porque o motor MUGEN e os arquivos-base não estão versionados aqui. Para montar o jogo, forneça uma distribuição MUGEN 1.0 válida em ZIP.

### Gerar o ZIP no computador

Na raiz do repositório, execute:

\`\`\`bash
python tools/build_full_game.py "CAMINHO/DO/MUGEN-1.0.zip"
\`\`\`

O arquivo será criado em \`dist/Seirei-Ken-MUGEN.zip\`. Para escolher outro destino:

\`\`\`bash
python tools/build_full_game.py "CAMINHO/DO/MUGEN-1.0.zip" --output "Seirei-Ken-MUGEN.zip"
\`\`\`

O montador:
1. Extrai o arquivo em uma pasta temporária e rejeita caminhos inseguros no ZIP.
2. Confere o executável PE, a identificação MUGEN 1.0, a licença e as pastas essenciais.
3. Verifica os arquivos-base do Kung Fu Man usados como template temporário.
4. Instala o personagem Tenshi e o registra no seletor ativo.
5. Preserva o executável e o readme/licença do motor sem modificá-los.
6. Cria o ZIP com \`mugen.exe\` na raiz da pasta do jogo e um arquivo SHA-256.

### Gerar pelo GitHub Actions

Abra **Actions → Build full game ZIP → Run workflow** e informe uma URL HTTPS direta para o ZIP MUGEN 1.0 que você tem autorização para usar. O workflow baixa esse arquivo apenas durante a execução, monta o jogo e publica o ZIP como artefato temporário do Actions. O arquivo do motor não é salvo no repositório.

Não use links de distribuições cuja licença não permita redistribuição. O MUGEN deve continuar gratuito e não comercial; confira e preserve o arquivo de licença incluído na distribuição-base.

## Estado real do projeto

- Motor-alvo: MUGEN 1.0.
- Primeiro personagem: **Tenshi**.
- A pasta e o registro de Tenshi continuam baseados temporariamente no Kung Fu Man (KFM).
- O controlador monitora as fases de vida: normal, tentáculos, espada espiritual e limiar de World Slash.
- **Fase dos tentáculos (50%–30%):** QCF+Z executa um avanço com quatro ajudantes invisíveis em alturas diferentes, cada um com uma hitbox; QCB+Z executa um golpe de varredura.
- **Fase da espada (30%–1%):** QCB+Z executa um corte espiritual; QCF+Z executa um corte carregado que consome 300 de poder.
- **World Slash (1% ou menos):** é ativado automaticamente uma única vez por rodada. A pausa cinematográfica bloqueia a guarda comum. O dano é calculado como metade da vida que o adversário tinha no início da rodada.

**Limitação visual importante:** a lógica dos golpes e as hitboxes foram adicionadas, mas os sprites continuam sendo os temporários do KFM. O avanço dos tentáculos usa ajudantes invisíveis para as hitboxes; não desenha quatro tentáculos reais. Os cortes reutilizam animações do KFM com efeitos de paleta roxos. A espada, os tentáculos visíveis e a animação original do World Slash ainda precisam de arte e animações próprias. O código foi coberto por testes automatizados, mas ainda precisa ser executado no MUGEN 1.0 para validar o comportamento visual e o timing dentro do jogo.

## Arquivos de desenvolvimento

- \`tools/build_full_game.py\`: monta o ZIP completo a partir de uma distribuição-base fornecida.
- \`tools/install_tenshi.py\`: instala o template Tenshi em uma pasta MUGEN existente.
- \`tools/apply_tenshi_phase_patch.py\`: aplica identidade e controlador CNS.
- \`patches/Tenshi/\`: arquivos de referência do personagem.
- \`docs/tenshi-design.md\`: especificação visual e de combate.
- \`docs/tenshi-sprite-production.md\`: plano de produção e integração de sprites.
- \`tests/\`: testes automatizados.

## Testes

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

Os testes validam os scripts e o empacotador. Eles não substituem a abertura do jogo no Windows/ambiente compatível e a conferência do \`mugen.log\`.

## Licença e distribuição

O executável e o ambiente MUGEN continuam pertencendo à Elecbyte. A distribuição-base deve manter sua licença original, sem alterações. Antes de publicar ou compartilhar a build, confirme que a base usada é a distribuição redistribuível autorizada e que todas as licenças dos recursos incluídos foram respeitadas. O repositório não contém nem hospeda o executável do motor.
