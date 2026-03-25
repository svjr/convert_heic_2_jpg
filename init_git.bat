@echo off
cd /d C:\CodigoFonte\ConvertHEIC2JPG

echo === Step: git init ===
git init

echo.
echo === Step: git remote ===
git remote get-url origin >nul 2>&1
if %errorlevel% == 0 (
    git remote set-url origin https://github.com/svjr/convert_heic_2_jpg.git
    echo Remote atualizado para HTTPS.
) else (
    git remote add origin https://github.com/svjr/convert_heic_2_jpg.git
    echo Remote adicionado.
)

echo.
echo === Step: git add . ===
git add .

echo.
echo === Step: git status ===
git status

echo.
echo === Step: git commit ===
git commit -m "feat: initial commit - HEIC to JPG converter"

echo.
echo === Step: git branch -M main ===
git branch -M main

echo.
echo === Step: git push -u origin main ===
git push -u origin main

