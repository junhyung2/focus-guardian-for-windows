#!/usr/bin/env python3
"""
Focus Guardian for Windows - Build Script
Windows 실행 파일 (.exe) 빌드 스크립트

사용법:
    python build_windows.py

필요 조건:
    pip install pyinstaller
"""
import subprocess
import sys
import shutil
from pathlib import Path


def check_pyinstaller():
    """PyInstaller 설치 확인"""
    try:
        import PyInstaller
        print(f"PyInstaller version: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("PyInstaller가 설치되어 있지 않습니다.")
        print("설치하려면: pip install pyinstaller")
        return False


def build():
    """Windows 실행 파일 빌드"""
    if not check_pyinstaller():
        sys.exit(1)

    # 프로젝트 루트 경로
    project_root = Path(__file__).parent
    src_dir = project_root / "src"
    dist_dir = project_root / "dist"
    build_dir = project_root / "build"

    # 이전 빌드 정리
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    if build_dir.exists():
        shutil.rmtree(build_dir)

    # PyInstaller 옵션
    options = [
        "pyinstaller",
        "--name=FocusGuardian",
        "--windowed",  # GUI 앱 (콘솔 창 없음)
        "--onefile",   # 단일 실행 파일
        f"--add-data={project_root / 'config'};config",
        "--hidden-import=PySide6.QtCore",
        "--hidden-import=PySide6.QtWidgets",
        "--hidden-import=PySide6.QtGui",
        f"--distpath={dist_dir}",
        f"--workpath={build_dir}",
        f"--specpath={build_dir}",
        "--noconfirm",
        str(src_dir / "main.py"),
    ]

    # 아이콘 파일이 있으면 추가
    icon_path = project_root / "assets" / "icon.ico"
    if icon_path.exists():
        options.insert(-1, f"--icon={icon_path}")

    print("Building Focus Guardian for Windows...")
    print(f"Command: {' '.join(options)}")

    try:
        subprocess.run(options, check=True)
        print("\n✅ Build successful!")
        print(f"실행 파일 위치: {dist_dir / 'FocusGuardian.exe'}")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Build failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    build()
