@echo off
cd C:\CodigoFonte\ConvertHEIC2JPG
echo === Step: git init ===
git init
echo.
echo === Step: git remote add origin ===
git remote add origin https://github.com/svjr/convert_heic_2_jpg.git
echo.
echo === Step: git add . ===
git add .
echo.
echo === Step: git status ===
git status
echo.
echo === Step: git commit ===
git commit -m "feat: initial commit - HEIC to JPG converter

- GUI application using tkinter for HEIC to JPG conversion
- Supports batch conversion with progress tracking
- DPI awareness for high-resolution displays
- Build scripts for PyInstaller executable generation

Co-authored-by: Copilot ^<223556219+Copilot@users.noreply.github.com^>"
echo.
echo === Step: git branch -M main ===
git branch -M main
echo.
echo === Step: git push -u origin main ===
git push -u origin main
