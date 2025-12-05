# Focus Guardian for Windows

집중력 향상을 위한 **Windows 전용** 데스크톱 애플리케이션

## 시스템 요구사항

- **Windows 10** (버전 1903 이상) 또는 **Windows 11**
- **Python 3.10** 이상

## 설치

### 1. Python 설치
[Python 공식 사이트](https://www.python.org/downloads/)에서 Python 3.10 이상 버전 설치
(설치 시 "Add Python to PATH" 체크)

### 2. 의존성 설치

```powershell
cd focus-guardian-for-windows
pip install -r requirements.txt
```

### 3. 실행

```powershell
python src/main.py
```

## 실행 파일 빌드 (선택사항)

Python 없이 실행 가능한 `.exe` 파일을 생성하려면:

```powershell
# PyInstaller 설치
pip install pyinstaller

# 빌드 실행
python build_windows.py
```

빌드 완료 후 `dist/FocusGuardian.exe` 파일 생성

## 기능

- **창 모니터링**: Windows API를 사용하여 활성 창 감지 및 추적
- **집중 세션**: 목표 시간을 설정하고 집중 세션 관리
- **토스트 알림**: 작업 앱에서 엔터테인먼트로 전환 시 알림 표시
- **통계**: 일일 집중 시간, 완료 세션, 방어 성공률 추적
- **시스템 트레이**: 백그라운드 실행 지원

## 앱 분류

기본적으로 다음과 같이 앱을 분류합니다:

### 작업 앱 (전환 허용)
- **코딩**: Visual Studio Code, Visual Studio, JetBrains IDEs, Notepad++ 등
- **브라우저 (작업)**: GitHub, Stack Overflow, 문서 페이지 등
- **오피스**: Word, Excel, PowerPoint, Teams, Notion 등

### 엔터테인먼트 앱 (알림 표시)
- YouTube, Netflix, Twitch, Twitter, Facebook, Instagram 등
- Discord, Slack, Telegram, KakaoTalk 등
- Steam, 게임 등

사용자 정의 설정은 `%APPDATA%\FocusGuardian\settings.json`에서 수정 가능

## 프로젝트 구조

```
focus-guardian-for-windows/
├── src/
│   ├── main.py                 # 앱 진입점
│   ├── models/
│   │   └── database.py         # SQLite 데이터베이스
│   ├── services/
│   │   ├── window_monitor.py   # Windows API 창 모니터링
│   │   ├── session_manager.py  # 세션 관리
│   │   └── notification.py     # 토스트 알림
│   └── ui/
│       └── main_window.py      # 메인 UI
├── config/
│   └── default_settings.json   # 기본 설정
├── build_windows.py            # 빌드 스크립트
├── requirements.txt            # Python 의존성
└── focus-guardian-design.md    # 설계 문서
```

## 데이터 저장 위치

- **설정 파일**: `%APPDATA%\FocusGuardian\settings.json`
- **데이터베이스**: `%APPDATA%\FocusGuardian\data.db`

## 문제 해결

### "이 애플리케이션은 Windows 전용입니다" 메시지
이 앱은 Windows에서만 동작합니다. Linux나 macOS에서는 실행할 수 없습니다.

### 창 정보를 가져오지 못하는 경우
일부 관리자 권한으로 실행된 앱은 정보 접근이 제한될 수 있습니다.
Focus Guardian을 관리자 권한으로 실행해 보세요.

### 토스트 알림이 표시되지 않는 경우
Windows 설정에서 Focus Guardian의 알림이 허용되어 있는지 확인하세요.
설정 > 시스템 > 알림

## 라이선스

MIT License
