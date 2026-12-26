@echo off
setlocal
echo Seirei Ken - MUGEN 1.0 - instalador Tenshi v0.1.0
echo.
set /p MUGEN_DIR=Informe o caminho da pasta que contem mugen.exe: 
if "%MUGEN_DIR%"=="" (
  echo Caminho vazio. Instalacao cancelada.
  pause
  exit /b 2
)
if exist "%MUGEN_DIR%\mugen.exe" goto run_installer
echo Nao encontrei mugen.exe nesse caminho.
pause
exit /b 2

:run_installer
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0tools\install_tenshi.py" "%MUGEN_DIR%"
  goto finish
)
where python >nul 2>nul
if %errorlevel%==0 (
  python "%~dp0tools\install_tenshi.py" "%MUGEN_DIR%"
  goto finish
)
echo Python 3.10+ nao foi encontrado. Consulte README-INSTALL.txt.
:finish
echo.
pause
