@echo off
setlocal
cd /d "%~dp0"

echo [1/2] Checking Python syntax...
python -m compileall -q gui.py main.py di models presenters services views tests
if errorlevel 1 (
    echo [FAIL] Python syntax check failed.
    exit /b 1
)

echo [2/2] Running unit tests...
python -m unittest discover -v
if errorlevel 1 (
    echo [FAIL] Tests failed.
    exit /b 1
)

echo.
echo [OK] Syntax checks and unit tests passed.
exit /b 0
