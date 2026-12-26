SEIREI KEN — MUGEN 1.0 — INSTALADOR DE TESTE v0.1.0

IMPORTANTE
Este pacote NÃO é um jogo MUGEN completo e NÃO contém o executável do MUGEN.
Ele instala um template de Tenshi baseado temporariamente nos arquivos locais do
Kung Fu Man (KFM). A aparência e os golpes ainda serão os do KFM. O controlador
apenas registra os limiares de fase; não cria tentáculos, espada ou World Slash.

REQUISITOS
- Uma instalação existente do MUGEN 1.0.
- A pasta chars/KFM com kfm.def e kfm.cns.
- Python 3.10 ou superior instalado no ambiente Windows/Winlator.

INSTALAÇÃO
1. Extraia esta pasta para qualquer local acessível.
2. Execute install_tenshi.bat.
3. Quando solicitado, informe o caminho da pasta principal do MUGEN (aquela que
   contém mugen.exe).
4. O instalador cria/completa chars/Tenshi, preserva arquivos Tenshi já existentes,
   adiciona Tenshi à lista de seleção do motif ativo e cria backups .seireiken.bak.

ALTERNATIVA
Abra um terminal na pasta extraída e execute:
python tools/install_tenshi.py "CAMINHO_DA_PASTA_MUGEN"

SEGURANÇA
- Não substitui arquivos existentes dentro de chars/Tenshi.
- Faz backup dos arquivos de configuração antes de alterá-los.
- Não inclui nem redistribui mugen.exe ou arquivos do KFM.
- Para desfazer manualmente, restaure os backups .seireiken.bak e remova somente
  os arquivos de Tenshi que foram criados por esta instalação.

ESTADO DO PROJETO
Este é um pacote técnico inicial para validar a instalação e a seleção de Tenshi.
Ainda não é o personagem original jogável de Seirei Ken. Sprites, animações,
estados de combate, efeitos de tentáculos/espada e a cinemática World Slash
continuam pendentes.
