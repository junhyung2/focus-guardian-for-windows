@echo off
REM Focus Guardian for Windows - Install Script
REM 설치 스크립트

cd /d "%~dp0"

echo ============================================
echo   Focus Guardian for Windows - 설치
echo ============================================
echo.

REM Python 버전 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo [오류] Python이 설치되어 있지 않습니다.
    echo https://www.python.org/downloads/ 에서 Python 3.10 이상을 설치해주세요.
    echo 설치 시 "Add Python to PATH" 옵션을 체크하세요.
    pause
    exit /b 1
)

echo [1/3] Python 버전 확인...
python --version

echo.
echo [2/3] 가상환경 생성 중...
if not exist "venv" (
    python -m venv venv
)

echo.
echo [3/3] 의존성 설치 중...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ============================================
echo   설치 완료!
echo ============================================
echo.
echo 실행 방법:
echo   1. run.bat 더블클릭
echo   또는
echo   2. python src\main.py
echo.
pause
