"""창 모니터링 서비스 - Windows 환경"""
import re
import ctypes
from ctypes import wintypes
from dataclasses import dataclass
from typing import Optional, List
from PySide6.QtCore import QObject, QTimer, Signal

# Windows API 상수
EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

# Windows API 타입 정의
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi


@dataclass
class WindowInfo:
    """활성 창 정보"""
    window_id: str  # HWND를 문자열로 저장
    title: str
    app_name: str
    process_name: str
    exe_path: str = ""


class WindowMonitor(QObject):
    """활성 창 모니터링 서비스 (Windows)"""

    # 시그널: 창이 변경되었을 때 발생
    window_changed = Signal(WindowInfo, WindowInfo)  # (이전 창, 새 창)

    def __init__(self, poll_interval: int = 500):
        """
        Args:
            poll_interval: 폴링 간격 (밀리초)
        """
        super().__init__()
        self.poll_interval = poll_interval
        self._timer = QTimer()
        self._timer.timeout.connect(self._check_active_window)
        self._current_window: Optional[WindowInfo] = None
        self._running = False

    def start(self):
        """모니터링 시작"""
        if self._running:
            return
        self._running = True
        self._current_window = self._get_active_window()
        self._timer.start(self.poll_interval)

    def stop(self):
        """모니터링 중지"""
        self._running = False
        self._timer.stop()

    def _check_active_window(self):
        """활성 창 확인 및 변경 감지"""
        new_window = self._get_active_window()

        if new_window is None:
            return

        if self._current_window is None:
            self._current_window = new_window
            return

        # 창이 변경되었는지 확인 (window_id 또는 title 기반)
        if (new_window.window_id != self._current_window.window_id or
            new_window.title != self._current_window.title):
            old_window = self._current_window
            self._current_window = new_window
            self.window_changed.emit(old_window, new_window)

    def _get_active_window(self) -> Optional[WindowInfo]:
        """현재 활성 창 정보 가져오기 (Windows API 사용)"""
        try:
            # 활성 창 핸들 가져오기
            hwnd = user32.GetForegroundWindow()
            if not hwnd:
                return None

            # 창 제목 가져오기
            title_length = user32.GetWindowTextLengthW(hwnd) + 1
            title_buffer = ctypes.create_unicode_buffer(title_length)
            user32.GetWindowTextW(hwnd, title_buffer, title_length)
            title = title_buffer.value

            # 프로세스 ID 가져오기
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

            # 프로세스 핸들 열기
            process_handle = kernel32.OpenProcess(
                PROCESS_QUERY_LIMITED_INFORMATION,
                False,
                pid.value
            )

            process_name = ""
            exe_path = ""
            app_name = ""

            if process_handle:
                try:
                    # 실행 파일 경로 가져오기
                    exe_buffer = ctypes.create_unicode_buffer(260)
                    size = wintypes.DWORD(260)
                    if kernel32.QueryFullProcessImageNameW(
                        process_handle, 0, exe_buffer, ctypes.byref(size)
                    ):
                        exe_path = exe_buffer.value
                        # 파일명만 추출
                        process_name = exe_path.split("\\")[-1] if exe_path else ""
                        # 확장자 제거한 앱 이름
                        app_name = process_name.rsplit(".", 1)[0] if process_name else ""
                finally:
                    kernel32.CloseHandle(process_handle)

            return WindowInfo(
                window_id=str(hwnd),
                title=title,
                app_name=app_name,
                process_name=process_name,
                exe_path=exe_path
            )

        except Exception as e:
            print(f"창 정보 가져오기 실패: {e}")
            return None

    def get_current_window(self) -> Optional[WindowInfo]:
        """현재 활성 창 정보 반환"""
        return self._current_window

    @staticmethod
    def activate_window(window_id: str) -> bool:
        """특정 창을 활성화 (포커스 이동)"""
        try:
            hwnd = int(window_id)
            # 창이 최소화되어 있으면 복원
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            # 창 활성화
            user32.SetForegroundWindow(hwnd)
            return True
        except Exception as e:
            print(f"창 활성화 실패: {e}")
            return False

    @staticmethod
    def close_tab(window_id: str) -> bool:
        """현재 탭 닫기 (Ctrl+W 전송)"""
        try:
            hwnd = int(window_id)

            # 먼저 해당 창 활성화
            user32.SetForegroundWindow(hwnd)

            # Ctrl+W 키 입력 시뮬레이션
            VK_CONTROL = 0x11
            VK_W = 0x57
            KEYEVENTF_KEYUP = 0x0002

            # Ctrl 키 누르기
            user32.keybd_event(VK_CONTROL, 0, 0, 0)
            # W 키 누르기
            user32.keybd_event(VK_W, 0, 0, 0)
            # W 키 떼기
            user32.keybd_event(VK_W, 0, KEYEVENTF_KEYUP, 0)
            # Ctrl 키 떼기
            user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

            return True
        except Exception as e:
            print(f"탭 닫기 실패: {e}")
            return False

    @staticmethod
    def get_all_windows() -> List[WindowInfo]:
        """모든 열린 창 목록 가져오기"""
        windows = []

        def enum_callback(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                # 창 제목 가져오기
                title_length = user32.GetWindowTextLengthW(hwnd) + 1
                if title_length > 1:
                    title_buffer = ctypes.create_unicode_buffer(title_length)
                    user32.GetWindowTextW(hwnd, title_buffer, title_length)
                    title = title_buffer.value

                    if title:  # 제목이 있는 창만
                        # 프로세스 정보 가져오기
                        pid = wintypes.DWORD()
                        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

                        process_handle = kernel32.OpenProcess(
                            PROCESS_QUERY_LIMITED_INFORMATION,
                            False,
                            pid.value
                        )

                        process_name = ""
                        exe_path = ""
                        app_name = ""

                        if process_handle:
                            try:
                                exe_buffer = ctypes.create_unicode_buffer(260)
                                size = wintypes.DWORD(260)
                                if kernel32.QueryFullProcessImageNameW(
                                    process_handle, 0, exe_buffer, ctypes.byref(size)
                                ):
                                    exe_path = exe_buffer.value
                                    process_name = exe_path.split("\\")[-1] if exe_path else ""
                                    app_name = process_name.rsplit(".", 1)[0] if process_name else ""
                            finally:
                                kernel32.CloseHandle(process_handle)

                        windows.append(WindowInfo(
                            window_id=str(hwnd),
                            title=title,
                            app_name=app_name,
                            process_name=process_name,
                            exe_path=exe_path
                        ))
            return True

        # EnumWindows 콜백 타입 정의
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(enum_callback), 0)

        return windows


class AppClassifier:
    """애플리케이션 분류기"""

    def __init__(self, categories: List[dict]):
        """
        Args:
            categories: 카테고리 설정 리스트
                [{"id": "coding", "name": "코딩", "type": "work",
                  "apps": ["Code", "devenv"], "title_patterns": ["Visual Studio"]}]
        """
        self.categories = categories

    def classify(self, window: WindowInfo) -> dict:
        """
        창 정보를 기반으로 카테고리 분류

        Returns:
            {"id": str, "name": str, "type": "work"|"entertainment"|"neutral"}
        """
        # 1단계: 창 제목 패턴으로 먼저 매칭 (브라우저 탭 감지용)
        # entertainment를 먼저 체크해서 YouTube 등을 우선 감지
        for category in self.categories:
            if category.get('type') == 'entertainment':
                for pattern in category.get('title_patterns', []):
                    if re.search(pattern, window.title, re.IGNORECASE):
                        return {
                            "id": category['id'],
                            "name": category['name'],
                            "type": category['type']
                        }

        # 2단계: 나머지 카테고리의 창 제목 패턴 매칭
        for category in self.categories:
            if category.get('type') != 'entertainment':
                for pattern in category.get('title_patterns', []):
                    if re.search(pattern, window.title, re.IGNORECASE):
                        return {
                            "id": category['id'],
                            "name": category['name'],
                            "type": category['type']
                        }

        # 3단계: 앱 이름으로 매칭
        app_name_lower = window.app_name.lower()
        process_lower = window.process_name.lower()

        for category in self.categories:
            for app in category.get('apps', []):
                if app.lower() in app_name_lower or app.lower() in process_lower:
                    return {
                        "id": category['id'],
                        "name": category['name'],
                        "type": category['type']
                    }

        # 매칭되지 않으면 neutral 반환
        return {
            "id": "neutral",
            "name": "기타",
            "type": "neutral"
        }
