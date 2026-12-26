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
5. Extrai Kenpachi.rar para chars/Kenpachi, valida os arquivos referenciados pelo DEF e registra Kenpachi/Kenpachi.def como uma segunda entrada independente.
6. Preserva os arquivos originais de Kenpachi; não altera seus sprites, comandos, CNS, AIR, sons ou paletas.
7. Preserva o executável e o readme/licença do motor sem modificá-los.
8. Cria o ZIP com \`mugen.exe\` na raiz da pasta do jogo e um arquivo SHA-256.

### Importar Kenpachi em uma instalação MUGEN existente

Com o repositório extraído e o 7-Zip/p7zip instalado no ambiente, execute:

```bash
python tools/import_kenpachi.py "CAMINHO/DA/PASTA_MUGEN"
```

O importador cria chars/Kenpachi usando os arquivos de Kenpachi.rar e acrescenta Kenpachi/Kenpachi.def à lista de seleção ativa do motif. Ele cria um backup .seireiken.bak de select.def quando altera a lista e se recusa a sobrescrever uma pasta chars/Kenpachi que já exista. O Tenshi e o KFM não são modificados.

**Limitação conhecida do personagem:** o arquivo de origem o descreve como uma versão *alpha/beta*. O readme incluído informa que há grupos de sprites ausentes e registra movimentos e correções ainda pendentes. A integração preserva essa versão sem reparar nem completar o personagem. O registro na tela de seleção é validado automaticamente; a abertura e o combate no motor MUGEN 1.0 ainda precisam ser testados no ambiente de jogo.

### Gerar pelo GitHub Actions

Abra **Actions → Build full game ZIP → Run workflow** e informe uma URL HTTPS direta para o ZIP MUGEN 1.0 que você tem autorização para usar. O workflow baixa esse arquivo apenas durante a execução, monta o jogo e publica o ZIP como artefato temporário do Actions. O arquivo do motor não é salvo no repositório.

Não use links de distribuições cuja licença não permita redistribuição. O MUGEN deve continuar gratuito e não comercial; confira e preserve o arquivo de licença incluído na distribuição-base.

## Estado atual de Tenshi

- Motor-alvo: MUGEN 1.0.
- Kenpachi é importado como personagem independente a partir de Kenpachi.rar e listado separadamente de Tenshi.
- Tenshi é instalado como personagem separado e registrado no seletor ativo.
- O controlador acompanha os limiares de vida em `var(10)`: normal, fase despertada, fase avançada e limiar final.
- Foram adicionados quatro especiais **desarmados**, com comandos próprios e efeitos de energia: impacto de palma, golpe de avanço, sequência de dois impactos e golpe carregado (consome 300 de energia).
- Os especiais usam temporariamente as animações marciais 1400, 1410 e 1420 do KFM. O patch confere os IDs de estado para não sobrescrever entradas existentes.

**Limites desta build:** o sprite, retrato, sons e movimentos comuns ainda são os do KFM. A aparência original de Tenshi (cabelo branco, camisa branca e calça preta) e os visuais definitivos das fases ainda precisam ser produzidos. Esta etapa já inclui técnicas desarmadas próprias, mas não representa a versão artística final do personagem. O teste automatizado não substitui a abertura do MUGEN 1.0 e a conferência do `mugen.log`.

## Arquivos de desenvolvimento

- \`tools/build_full_game.py\`: monta o ZIP completo a partir de uma distribuição-base fornecida.
- \`tools/install_tenshi.py\`: instala o template Tenshi em uma pasta MUGEN existente.
- \`tools/apply_tenshi_phase_patch.py\`: aplica identidade e controlador CNS.
- \`tools/apply_tenshi_combat_patch.py\`: instala comandos e estados especiais do Tenshi.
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
