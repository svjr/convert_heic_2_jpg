@echo off
REM ============================================================
REM  build.bat — Build completo do ConvertHEIC2JPG
REM  Etapas:
REM    1. Instala dependências Python
REM    2. Gera executável com PyInstaller (--onedir --windowed)
REM    3. Comprime a pasta dist\ConvertHEIC2JPG em ZIP de release
REM ============================================================
setlocal EnableDelayedExpansion

set "APP_NAME=ConvertHEIC2JPG"
set "SCRIPT=convert_heic.py"
set "DIST_DIR=dist\%APP_NAME%"
set "RELEASE_ZIP=%APP_NAME%_release.zip"

echo.
echo ============================================================
echo   BUILD: %APP_NAME%
echo ============================================================
echo.

REM --- Verifica se Python esta disponivel ---
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no PATH.
    echo        Instale Python 3.x em https://python.org e tente novamente.
    pause
    exit /b 1
)

for /f "tokens=*" %%V in ('python --version 2^>^&1') do echo [INFO] %%V
echo.

REM --- Etapa 1: Instalar dependencias ---
echo [ETAPA 1/3] Instalando dependencias...
echo.
pip install --upgrade pillow pillow-heif pyinstaller
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias.
    pause
    exit /b 1
)
echo.
echo [OK] Dependencias instaladas.
echo.

REM --- Etapa 2: Build com PyInstaller ---
echo [ETAPA 2/3] Gerando executavel com PyInstaller...
echo.

REM Limpa builds anteriores
if exist "build\%APP_NAME%" (
    echo [INFO] Removendo build anterior...
    rmdir /s /q "build\%APP_NAME%"
)
if exist "%DIST_DIR%" (
    echo [INFO] Removendo dist anterior...
    rmdir /s /q "%DIST_DIR%"
)

pyinstaller ^
    --onedir ^
    --windowed ^
    --name "%APP_NAME%" ^
    --hidden-import pillow_heif ^
    --hidden-import PIL ^
    --hidden-import PIL.Image ^
    --collect-all pillow_heif ^
    --noconfirm ^
    "%SCRIPT%"

if errorlevel 1 (
    echo.
    echo [ERRO] PyInstaller falhou. Verifique as mensagens acima.
    pause
    exit /b 1
)

REM Verifica se o executavel foi criado
if not exist "%DIST_DIR%\%APP_NAME%.exe" (
    echo.
    echo [ERRO] Executavel nao encontrado em %DIST_DIR%\%APP_NAME%.exe
    echo        Verifique o log do PyInstaller acima.
    pause
    exit /b 1
)

echo.
echo [OK] Executavel criado em: %DIST_DIR%\%APP_NAME%.exe
echo.

REM --- Etapa 3: Criar ZIP de release ---
echo [ETAPA 3/3] Criando ZIP de release...
echo.

REM Remove ZIP anterior se existir
if exist "%RELEASE_ZIP%" del /f /q "%RELEASE_ZIP%"

REM Usa Python para criar o ZIP (compativel com qualquer Windows sem depender de 7-Zip)
python -c "
import zipfile, os, pathlib, sys

dist_folder = pathlib.Path(r'%DIST_DIR%')
zip_name    = r'%RELEASE_ZIP%'

if not dist_folder.exists():
    print('[ERRO] Pasta dist nao encontrada:', dist_folder)
    sys.exit(1)

files_added = 0
with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for file_path in dist_folder.rglob('*'):
        if file_path.is_file():
            arcname = file_path.relative_to(dist_folder.parent)
            zf.write(file_path, arcname)
            files_added += 1

print(f'[OK] ZIP criado: {zip_name}  ({files_added} arquivos)')
"

if errorlevel 1 (
    echo [ERRO] Falha ao criar o ZIP.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   BUILD CONCLUIDO COM SUCESSO!
echo ============================================================
echo.
echo   Executavel : %DIST_DIR%\%APP_NAME%.exe
echo   Release ZIP: %RELEASE_ZIP%
echo.
echo   Para distribuir, envie o arquivo: %RELEASE_ZIP%
echo   O destinatario extrai o ZIP e executa %APP_NAME%.exe
echo.
pause
