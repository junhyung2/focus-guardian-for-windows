#!/usr/bin/env python3
"""Focus Guardian for Windows - 집중력 향상 데스크톱 애플리케이션"""
import sys
import os
import json
from pathlib import Path

# Windows 환경 확인
if sys.platform != 'win32':
    print("이 애플리케이션은 Windows 전용입니다.")
    print("This application is for Windows only.")
    sys.exit(1)

# 모듈 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from models.database import Database
from services.window_monitor import WindowMonitor, AppClassifier
from services.notification import NotificationService
from services.session_manager import SessionManager
from ui.main_window import MainWindow


def get_app_data_dir() -> Path:
    """Windows AppData 디렉토리 경로 반환"""
    # APPDATA 환경 변수 사용 (일반적으로 C:\Users\<user>\AppData\Roaming)
    appdata = os.environ.get('APPDATA')
    if appdata:
        app_dir = Path(appdata) / "FocusGuardian"
    else:
        # 대체 경로
        app_dir = Path.home() / "AppData" / "Roaming" / "FocusGuardian"

    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def load_config() -> dict:
    """설정 파일 로드"""
    app_dir = get_app_data_dir()

    # 사용자 설정 경로
    user_config = app_dir / "settings.json"

    # 기본 설정 경로
    default_config = Path(__file__).parent.parent / "config" / "default_settings.json"

    config = {}

    # 기본 설정 로드
    if default_config.exists():
        with open(default_config, 'r', encoding='utf-8') as f:
            config = json.load(f)

    # 사용자 설정으로 덮어쓰기
    if user_config.exists():
        with open(user_config, 'r', encoding='utf-8') as f:
            user_settings = json.load(f)
            config.update(user_settings)

    return config


def save_config(config: dict):
    """설정 파일 저장"""
    app_dir = get_app_data_dir()
    user_config = app_dir / "settings.json"

    with open(user_config, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def main():
    # 고DPI 지원
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Focus Guardian")
    app.setApplicationDisplayName("Focus Guardian")
    app.setQuitOnLastWindowClosed(False)  # 트레이로 최소화 허용

    # 설정 로드
    config = load_config()

    # 데이터베이스 초기화 (Windows AppData 경로 사용)
    app_dir = get_app_data_dir()
    db = Database(str(app_dir / "data.db"))

    # 서비스 초기화
    window_monitor = WindowMonitor(poll_interval=500)

    app_classifier = AppClassifier(
        categories=config.get('categories', [])
    )

    notification_config = config.get('notification', {})
    notification_service = NotificationService(
        position=notification_config.get('position', 'top-right'),
        messages=notification_config.get('messages'),
        sound_enabled=notification_config.get('sound', True)
    )

    session_manager = SessionManager(
        db=db,
        window_monitor=window_monitor,
        app_classifier=app_classifier,
        notification_service=notification_service
    )

    # 창 모니터링 시작
    window_monitor.start()

    # 메인 윈도우 생성
    main_window = MainWindow(session_manager=session_manager)
    main_window.show()

    # 앱 실행
    exit_code = app.exec()

    # 정리
    window_monitor.stop()
    db.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
