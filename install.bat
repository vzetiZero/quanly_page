@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo Cai dat thu vien cho Facebook Page Manager
echo ========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [LOI] Khong tim thay Python trong PATH.
    echo Hay cai Python 3.8+ va chon "Add Python to PATH", sau do chay lai file nay.
    echo.
    pause
    exit /b 1
)

python -c "import sys; print('Python', sys.version.split()[0])"
if errorlevel 1 (
    echo [LOI] Khong the chay Python.
    pause
    exit /b 1
)

echo.
echo Dang nang cap pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo [LOI] Khong nang cap duoc pip.
    pause
    exit /b 1
)

echo.
echo Dang cai dat cac thu vien trong requirements.txt...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [LOI] Cai dat that bai. Hay kiem tra ket noi Internet va thu lai.
    pause
    exit /b 1
)

echo.
echo [OK] Da cai dat xong cac thu vien.
echo Ban co the chay ung dung bang START.bat.
echo.
pause
exit /b 0
