@echo off
REM Build script for Data Validator Application
REM This script builds the .exe file using PyInstaller

echo ========================================
echo Building Data Validator Application
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "data_validator_app\venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create a virtual environment first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call data_validator_app\venv\Scripts\activate.bat

REM Check if PyInstaller is installed
echo Checking for PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
)

REM Build the executable
echo.
echo Building executable...
echo.
pyinstaller build_exe.spec

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build completed successfully!
echo ========================================
echo.
echo The executable is located in: dist\DataValidatorApp.exe
echo.
pause

