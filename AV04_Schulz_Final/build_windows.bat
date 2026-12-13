@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --windowed --onedir --name Schulz_Calibracao --add-data "04_classes.py;." 07_gerador_certificado.py
if errorlevel 1 (
  echo Falha ao gerar o executavel.
  pause
  exit /b 1
)
xcopy /E /I /Y certificados dist\Schulz_Calibracao\certificados >nul
echo Executavel gerado em dist\Schulz_Calibracao\Schulz_Calibracao.exe
pause
