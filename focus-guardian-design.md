# Focus Guardian for Windows - 집중력 향상 프로젝트 설계서

## 1. 프로젝트 개요

### 1.1 프로젝트 목표
사용자가 특정 작업 창에서 다른 창으로 전환하려 할 때 토스트 팝업을 통해 인지적 개입을 제공하여, 무의식적인 컨텍스트 스위칭을 방지하고 집중력을 향상시키는 **Windows 전용** 데스크톱 애플리케이션

### 1.2 대상 플랫폼
- **Windows 10** (버전 1903 이상)
- **Windows 11**

### 1.3 핵심 가치 제안
- 무의식적인 창 전환 행동에 대한 인지적 개입
- 사용자 맞춤형 집중 시간 설정
- 작업/엔터테인먼트 애플리케이션 분류
- 집중 패턴에 대한 피드백 제공

## 2. 시스템 아키텍처

### 2.1 기술 스택 (Windows 전용)

#### 권장 옵션: Electron + Windows Native Modules
```
- Frontend: React + TypeScript
- Backend: Node.js
- UI Framework: Tailwind CSS + shadcn/ui
- 상태 관리: Zustand
- 데이터 저장: SQLite (better-sqlite3)
- 창 모니터링:
  - node-ffi-napi (Windows API 직접 호출)
  - windows-foreground-love (활성 창 감지)
  - @aspect/process-list (프로세스 목록)
- 토스트 알림: electron-windows-notifications (Windows 네이티브 알림)
- 시스템 트레이: Electron 내장 Tray API
- 자동 시작: electron-squirrel-startup
- 설치 프로그램: electron-builder (NSIS 인스톨러)
```

#### 대안 옵션: .NET (C# / WPF)
```
- Framework: .NET 6.0+ / WPF
- UI: WPF + Material Design In XAML
- 창 모니터링: Windows API (user32.dll, SetWinEventHook)
- 데이터 저장: SQLite (Microsoft.Data.Sqlite)
- 토스트 알림: Microsoft.Toolkit.Uwp.Notifications
- 설치 프로그램: WiX Toolset / Inno Setup
```

#### 대안 옵션: Python + Windows API
```
- GUI: PyQt6 / customtkinter
- 창 모니터링: pywin32, pygetwindow, pywinauto
- 데이터 저장: SQLite
- 토스트 알림: win10toast-click / plyer
- 설치 프로그램: PyInstaller + Inno Setup
```

### 2.2 시스템 구성 요소

```
┌─────────────────────────────────────────┐
│         Focus Guardian App              │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   Window Monitor Service         │  │
│  │   - 활성 창 감지                   │  │
│  │   - 창 전환 이벤트 추적             │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   Focus Session Manager          │  │
│  │   - 집중 세션 시작/종료            │  │
│  │   - 타이머 관리                    │  │
│  │   - 컨텍스트 스위칭 카운트          │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   Notification Service           │  │
│  │   - 토스트 팝업 표시               │  │
│  │   - 메시지 커스터마이징             │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   App Classifier                 │  │
│  │   - 사용자 정의 앱 분류             │  │
│  │   - 작업/엔터테인먼트 구분          │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   Analytics & Feedback           │  │
│  │   - 집중 패턴 분석                 │  │
│  │   - 통계 및 시각화                 │  │
│  └──────────────────────────────────┘  │
│                                         │
│  ┌──────────────────────────────────┐  │
│  │   Settings Manager               │  │
│  │   - 사용자 설정 저장/로드           │  │
│  └──────────────────────────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

## 3. 핵심 기능 명세

### 3.1 창 모니터링 및 개입

#### 동작 흐름
1. 백그라운드에서 활성 창 모니터링
2. 창 전환 이벤트 감지
3. 전환 조건 평가:
   - 현재 창이 "작업" 카테고리인가?
   - 집중 세션이 활성화되어 있는가?
   - 목표 시간에 도달하지 않았는가?
4. 조건 충족 시 토스트 팝업 표시
5. 사용자 반응 기록

#### 토스트 팝업 메시지 예시
```
- "n분만 더 집중해볼까요? 🎯"
- "거의 다 왔어요! n분만 더 화이팅! 💪"
- "지금 전환하시겠어요? 목표까지 n분 남았습니다"
- "집중 중입니다. 정말 창을 전환하시겠습니까?"
```

#### 팝업 옵션
```
- [계속 집중하기] - 현재 창 유지
- [5분만 더] - 타이머 5분 연장
- [전환하기] - 창 전환 허용 (집중 세션 일시정지)
```

### 3.2 사용자 설정

#### 집중 시간 설정
```typescript
interface FocusSettings {
  defaultDuration: number; // 기본 집중 시간 (분)
  breakInterval: number; // 휴식 간격 (분)
  pomodoroMode: boolean; // 뽀모도로 모드 활성화
  strictMode: boolean; // 엄격 모드 (창 전환 차단)
}
```

#### 앱 분류 설정
```typescript
interface AppCategory {
  id: string;
  name: string;
  type: 'work' | 'entertainment' | 'neutral';
  apps: string[]; // 애플리케이션 이름 또는 프로세스명
  customRules?: {
    urlPatterns?: string[]; // 브라우저용
    titlePatterns?: string[]; // 창 제목 패턴
  };
}

// 예시
const categories: AppCategory[] = [
  {
    id: 'coding',
    name: '코딩',
    type: 'work',
    apps: ['VSCode', 'IntelliJ IDEA', 'PyCharm', 'Visual Studio'],
  },
  {
    id: 'entertainment',
    name: '엔터테인먼트',
    type: 'entertainment',
    apps: ['YouTube', 'Netflix', 'Steam', 'Discord'],
    customRules: {
      urlPatterns: ['youtube.com', 'netflix.com', 'twitch.tv']
    }
  },
  {
    id: 'research',
    name: '조사/학습',
    type: 'work',
    apps: ['Chrome', 'Firefox'],
    customRules: {
      urlPatterns: ['stackoverflow.com', 'github.com', 'documentation.*']
    }
  }
];
```

#### 알림 설정
```typescript
interface NotificationSettings {
  enabled: boolean;
  position: 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';
  duration: number; // 팝업 표시 시간 (초)
  sound: boolean;
  customMessages: string[];
}
```

### 3.3 피드백 및 분석

#### 수집 데이터
```typescript
interface FocusSession {
  id: string;
  startTime: Date;
  endTime?: Date;
  targetDuration: number; // 목표 시간 (분)
  actualDuration: number; // 실제 집중 시간 (분)
  appName: string;
  category: 'work' | 'entertainment' | 'neutral';
  switchAttempts: number; // 창 전환 시도 횟수
  switchesBlocked: number; // 차단된 전환 수
  switchesAllowed: number; // 허용된 전환 수
  completed: boolean; // 목표 달성 여부
}

interface DailyStats {
  date: Date;
  totalFocusTime: number; // 분
  sessionsCompleted: number;
  sessionsAbandoned: number;
  topFocusApps: { app: string; duration: number }[];
  distractionScore: number; // 0-100
}
```

#### 피드백 제공 방식

##### 1. 실시간 피드백
- 세션 종료 시 간단한 요약
- 목표 달성 시 칭찬 메시지
- 연속 달성 기록 (streak)

##### 2. 일일 리포트
```
📊 오늘의 집중 리포트

총 집중 시간: 3시간 25분
완료한 세션: 5개
평균 집중 지속 시간: 41분

🏆 최고 기록
- 최장 집중: VSCode에서 1시간 15분
- 방해 저항: 창 전환 시도 12회 중 9회 방어

💡 인사이트
- 오후 2-4시에 가장 집중력이 높았습니다
- YouTube 전환 시도가 가장 많았습니다 (5회)
```

##### 3. 주간/월간 통계
- 집중 시간 트렌드 그래프
- 가장 집중이 잘 되는 시간대
- 주요 방해 요소 분석
- 카테고리별 시간 분포

##### 4. 시각화 예시
```
집중 시간 트렌드 (주간)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
월 ████████░░ 4h 20m
화 ██████████ 5h 15m
수 ██████░░░░ 3h 45m
목 ████████░░ 4h 30m
금 ██████████ 5h 00m
토 ████░░░░░░ 2h 10m
일 ██░░░░░░░░ 1h 05m

카테고리별 분포
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
코딩        65% ████████████████
문서 작업   20% ██████
조사/학습   15% ████
```

## 4. UI/UX 설계

### 4.1 메인 대시보드

```
┌────────────────────────────────────────────┐
│  Focus Guardian              ⚙️ 설정  ━ ✕  │
├────────────────────────────────────────────┤
│                                            │
│  현재 상태: 집중 중 🎯                       │
│  남은 시간: 23:45                           │
│  ┌──────────────────────────────────────┐ │
│  │ ████████████████░░░░░░░░░░░░░░░░░░  │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  📊 오늘의 통계                             │
│  ┌──────────────────────────────────────┐ │
│  │ 총 집중 시간    3시간 25분             │ │
│  │ 완료 세션       5개                    │ │
│  │ 방어 성공       9/12                   │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  [새 세션 시작]  [휴식 모드]  [통계 보기]   │
│                                            │
└────────────────────────────────────────────┘
```

### 4.2 설정 화면

```
┌────────────────────────────────────────────┐
│  설정                            ← 뒤로가기  │
├────────────────────────────────────────────┤
│                                            │
│  ⏱️ 집중 시간                              │
│  기본 집중 시간    [45] 분                  │
│  휴식 간격        [15] 분                   │
│  □ 뽀모도로 모드                            │
│  □ 엄격 모드 (창 전환 차단)                 │
│                                            │
│  📱 앱 분류                                │
│  ┌──────────────────────────────────────┐ │
│  │ 작업 앱                               │ │
│  │ • VSCode                              │ │
│  │ • IntelliJ IDEA                       │ │
│  │ • Chrome (github.com, stackoverflow)  │ │
│  │ [+ 앱 추가]                            │ │
│  │                                       │ │
│  │ 엔터테인먼트 앱                        │ │
│  │ • YouTube                             │ │
│  │ • Netflix                             │ │
│  │ • Discord                             │ │
│  │ [+ 앱 추가]                            │ │
│  └──────────────────────────────────────┘ │
│                                            │
│  🔔 알림                                   │
│  ☑ 알림 활성화                             │
│  위치: [우측 상단 ▼]                        │
│  표시 시간: [5] 초                          │
│  ☑ 사운드                                  │
│                                            │
│  [저장]                    [기본값으로 복원] │
│                                            │
└────────────────────────────────────────────┘
```

### 4.3 토스트 팝업

```
┌─────────────────────────────────────┐
│  🎯 Focus Guardian                  │
│                                     │
│  23분만 더 집중해볼까요?             │
│  목표까지 거의 다 왔어요!            │
│                                     │
│  [계속 집중]  [전환하기]            │
└─────────────────────────────────────┘
```

## 5. 데이터베이스 스키마

### 5.1 SQLite 스키마

```sql
-- 사용자 설정
CREATE TABLE settings (
    id INTEGER PRIMARY KEY,
    default_duration INTEGER DEFAULT 45,
    break_interval INTEGER DEFAULT 15,
    pomodoro_mode BOOLEAN DEFAULT 0,
    strict_mode BOOLEAN DEFAULT 0,
    notification_enabled BOOLEAN DEFAULT 1,
    notification_position TEXT DEFAULT 'top-right',
    notification_duration INTEGER DEFAULT 5,
    notification_sound BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 앱 카테고리
CREATE TABLE app_categories (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT CHECK(type IN ('work', 'entertainment', 'neutral')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 앱 정의
CREATE TABLE apps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id TEXT,
    app_name TEXT NOT NULL,
    process_name TEXT,
    url_pattern TEXT,
    title_pattern TEXT,
    FOREIGN KEY (category_id) REFERENCES app_categories(id)
);

-- 집중 세션
CREATE TABLE focus_sessions (
    id TEXT PRIMARY KEY,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    target_duration INTEGER NOT NULL,
    actual_duration INTEGER,
    app_name TEXT,
    category_id TEXT,
    switch_attempts INTEGER DEFAULT 0,
    switches_blocked INTEGER DEFAULT 0,
    switches_allowed INTEGER DEFAULT 0,
    completed BOOLEAN DEFAULT 0,
    FOREIGN KEY (category_id) REFERENCES app_categories(id)
);

-- 창 전환 이벤트
CREATE TABLE switch_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    from_app TEXT,
    to_app TEXT,
    blocked BOOLEAN,
    user_choice TEXT CHECK(user_choice IN ('continue', 'extend', 'switch')),
    FOREIGN KEY (session_id) REFERENCES focus_sessions(id)
);

-- 일일 통계 (집계 테이블)
CREATE TABLE daily_stats (
    date DATE PRIMARY KEY,
    total_focus_time INTEGER,
    sessions_completed INTEGER,
    sessions_abandoned INTEGER,
    distraction_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 인덱스
CREATE INDEX idx_sessions_start_time ON focus_sessions(start_time);
CREATE INDEX idx_switch_events_session ON switch_events(session_id);
CREATE INDEX idx_switch_events_timestamp ON switch_events(timestamp);
```

## 6. 구현 단계

### Phase 1: MVP (최소 기능 제품)
- [ ] 창 모니터링 기본 기능
- [ ] 간단한 토스트 팝업
- [ ] 타이머 기능
- [ ] 기본 설정 (집중 시간)
- [ ] 앱 분류 (수동 입력)

### Phase 2: 핵심 기능
- [ ] 완전한 설정 UI
- [ ] 앱 자동 감지 및 분류
- [ ] 브라우저 URL 기반 분류
- [ ] 기본 통계 수집
- [ ] 일일 리포트

### Phase 3: 고급 기능
- [ ] 뽀모도로 모드
- [ ] 엄격 모드 (강제 차단)
- [ ] 상세 분석 대시보드
- [ ] 주간/월간 통계
- [ ] 커스텀 메시지 설정
- [ ] 시각화 차트

### Phase 4: 개선 및 최적화
- [ ] 머신러닝 기반 앱 자동 분류
- [ ] 패턴 인식 (집중 시간대 추천)
- [ ] 목표 설정 및 추적
- [ ] 데이터 내보내기
- [ ] 다크 모드

## 7. 기술적 고려사항

### 7.1 Windows 창 모니터링

#### 방법 1: Node.js + Windows API (FFI)
```javascript
// Node.js + node-ffi-napi를 사용한 Windows API 호출
const ffi = require('ffi-napi');
const ref = require('ref-napi');

const user32 = ffi.Library('user32', {
  'GetForegroundWindow': ['pointer', []],
  'GetWindowTextW': ['int', ['pointer', 'pointer', 'int']],
  'GetWindowThreadProcessId': ['uint32', ['pointer', 'pointer']],
});

const kernel32 = ffi.Library('kernel32', {
  'OpenProcess': ['pointer', ['uint32', 'bool', 'uint32']],
  'QueryFullProcessImageNameW': ['bool', ['pointer', 'uint32', 'pointer', 'pointer']],
  'CloseHandle': ['bool', ['pointer']],
});

function getActiveWindow() {
  const hwnd = user32.GetForegroundWindow();

  // 창 제목 가져오기
  const titleBuffer = Buffer.alloc(512);
  user32.GetWindowTextW(hwnd, titleBuffer, 256);
  const title = titleBuffer.toString('ucs2').replace(/\0/g, '');

  // 프로세스 ID 가져오기
  const pidBuffer = ref.alloc('uint32');
  user32.GetWindowThreadProcessId(hwnd, pidBuffer);
  const pid = pidBuffer.deref();

  return { hwnd, title, pid };
}
```

#### 방법 2: SetWinEventHook을 사용한 이벤트 기반 모니터링
```javascript
// 이벤트 기반 창 전환 감지 (더 효율적)
const ffi = require('ffi-napi');
const ref = require('ref-napi');

const EVENT_SYSTEM_FOREGROUND = 0x0003;
const WINEVENT_OUTOFCONTEXT = 0x0000;

const user32 = ffi.Library('user32', {
  'SetWinEventHook': ['pointer', ['uint32', 'uint32', 'pointer', 'pointer', 'uint32', 'uint32', 'uint32']],
  'UnhookWinEvent': ['bool', ['pointer']],
  'GetMessageW': ['int', ['pointer', 'pointer', 'uint32', 'uint32']],
});

// WinEventProc 콜백 정의
const WinEventProc = ffi.Callback('void',
  ['pointer', 'uint32', 'pointer', 'long', 'long', 'uint32', 'uint32'],
  function(hWinEventHook, event, hwnd, idObject, idChild, idEventThread, dwmsEventTime) {
    if (event === EVENT_SYSTEM_FOREGROUND) {
      console.log('창 전환 감지:', hwnd);
      // 여기서 창 전환 처리 로직 실행
    }
  }
);

// 이벤트 훅 설정
const hook = user32.SetWinEventHook(
  EVENT_SYSTEM_FOREGROUND,
  EVENT_SYSTEM_FOREGROUND,
  null,
  WinEventProc,
  0,
  0,
  WINEVENT_OUTOFCONTEXT
);
```

#### 방법 3: C# / .NET 사용 (가장 안정적)
```csharp
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Diagnostics;

public class WindowMonitor
{
    // Windows API 선언
    [DllImport("user32.dll")]
    static extern IntPtr GetForegroundWindow();

    [DllImport("user32.dll")]
    static extern int GetWindowText(IntPtr hWnd, StringBuilder text, int count);

    [DllImport("user32.dll")]
    static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint processId);

    delegate void WinEventDelegate(IntPtr hWinEventHook, uint eventType,
        IntPtr hwnd, int idObject, int idChild, uint dwEventThread, uint dwmsEventTime);

    [DllImport("user32.dll")]
    static extern IntPtr SetWinEventHook(uint eventMin, uint eventMax,
        IntPtr hmodWinEventProc, WinEventDelegate lpfnWinEventProc,
        uint idProcess, uint idThread, uint dwFlags);

    [DllImport("user32.dll")]
    static extern bool UnhookWinEvent(IntPtr hWinEventHook);

    const uint EVENT_SYSTEM_FOREGROUND = 0x0003;
    const uint WINEVENT_OUTOFCONTEXT = 0x0000;

    private WinEventDelegate _winEventDelegate;
    private IntPtr _hook;

    public event EventHandler<WindowChangedEventArgs> WindowChanged;

    public void StartMonitoring()
    {
        _winEventDelegate = new WinEventDelegate(WinEventProc);
        _hook = SetWinEventHook(
            EVENT_SYSTEM_FOREGROUND,
            EVENT_SYSTEM_FOREGROUND,
            IntPtr.Zero,
            _winEventDelegate,
            0, 0,
            WINEVENT_OUTOFCONTEXT
        );
    }

    public void StopMonitoring()
    {
        if (_hook != IntPtr.Zero)
        {
            UnhookWinEvent(_hook);
            _hook = IntPtr.Zero;
        }
    }

    private void WinEventProc(IntPtr hWinEventHook, uint eventType,
        IntPtr hwnd, int idObject, int idChild, uint dwEventThread, uint dwmsEventTime)
    {
        var title = GetWindowTitle(hwnd);
        var processName = GetProcessName(hwnd);

        WindowChanged?.Invoke(this, new WindowChangedEventArgs
        {
            WindowHandle = hwnd,
            WindowTitle = title,
            ProcessName = processName,
            Timestamp = DateTime.Now
        });
    }

    private string GetWindowTitle(IntPtr hwnd)
    {
        StringBuilder sb = new StringBuilder(256);
        GetWindowText(hwnd, sb, 256);
        return sb.ToString();
    }

    private string GetProcessName(IntPtr hwnd)
    {
        GetWindowThreadProcessId(hwnd, out uint pid);
        try
        {
            var process = Process.GetProcessById((int)pid);
            return process.ProcessName;
        }
        catch
        {
            return "Unknown";
        }
    }
}

public class WindowChangedEventArgs : EventArgs
{
    public IntPtr WindowHandle { get; set; }
    public string WindowTitle { get; set; }
    public string ProcessName { get; set; }
    public DateTime Timestamp { get; set; }
}
```

#### 방법 4: Python + pywin32
```python
import win32gui
import win32process
import win32api
import win32con
import psutil
import ctypes
from ctypes import wintypes

# 상수 정의
EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000

# Windows API 타입 정의
WinEventProcType = ctypes.WINFUNCTYPE(
    None,
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.HWND,
    wintypes.LONG,
    wintypes.LONG,
    wintypes.DWORD,
    wintypes.DWORD
)

user32 = ctypes.windll.user32

def get_active_window_info():
    """현재 활성 창 정보 가져오기"""
    hwnd = win32gui.GetForegroundWindow()

    # 창 제목
    title = win32gui.GetWindowText(hwnd)

    # 프로세스 정보
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    try:
        process = psutil.Process(pid)
        process_name = process.name()
        exe_path = process.exe()
    except:
        process_name = "Unknown"
        exe_path = ""

    return {
        'hwnd': hwnd,
        'title': title,
        'pid': pid,
        'process_name': process_name,
        'exe_path': exe_path
    }

class WindowMonitor:
    def __init__(self, callback):
        self.callback = callback
        self.hook = None

    def _win_event_callback(self, hWinEventHook, event, hwnd,
                            idObject, idChild, dwEventThread, dwmsEventTime):
        if event == EVENT_SYSTEM_FOREGROUND:
            info = get_active_window_info()
            self.callback(info)

    def start(self):
        self._callback = WinEventProcType(self._win_event_callback)
        self.hook = user32.SetWinEventHook(
            EVENT_SYSTEM_FOREGROUND,
            EVENT_SYSTEM_FOREGROUND,
            0,
            self._callback,
            0, 0,
            WINEVENT_OUTOFCONTEXT
        )

        # 메시지 루프 실행
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) != 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def stop(self):
        if self.hook:
            user32.UnhookWinEvent(self.hook)
            self.hook = None

# 사용 예시
def on_window_change(info):
    print(f"창 전환: {info['process_name']} - {info['title']}")

monitor = WindowMonitor(on_window_change)
monitor.start()
```

### 7.2 브라우저 URL 감지

```javascript
// Chrome Extension Manifest V3 (선택적)
{
  "manifest_version": 3,
  "name": "Focus Guardian Browser Helper",
  "permissions": ["tabs", "activeTab"],
  "background": {
    "service_worker": "background.js"
  }
}

// background.js
chrome.tabs.onActivated.addListener((activeInfo) => {
  chrome.tabs.get(activeInfo.tabId, (tab) => {
    // URL을 네이티브 앱으로 전송
    sendToNativeApp(tab.url, tab.title);
  });
});
```

### 7.3 Windows 토스트 알림

```typescript
// Windows 네이티브 토스트 알림 (Electron)
import { Notification } from 'electron';

export function showFocusReminder(message: string, remainingMinutes: number) {
  const notification = new Notification({
    title: 'Focus Guardian',
    body: message,
    icon: path.join(__dirname, '../assets/icon.png'),
    silent: false,
    actions: [
      { type: 'button', text: '계속 집중하기' },
      { type: 'button', text: '전환하기' }
    ],
    toastXml: `
      <toast>
        <visual>
          <binding template="ToastGeneric">
            <text>Focus Guardian</text>
            <text>${message}</text>
            <text>목표까지 ${remainingMinutes}분 남았습니다</text>
          </binding>
        </visual>
        <actions>
          <action content="계속 집중" arguments="continue" />
          <action content="5분 연장" arguments="extend" />
          <action content="전환하기" arguments="switch" />
        </actions>
      </toast>
    `
  });

  notification.on('action', (event, index) => {
    // 사용자 선택 처리
  });

  notification.show();
}
```

### 7.4 성능 최적화

- **이벤트 기반 모니터링**: SetWinEventHook 사용으로 폴링 대신 이벤트 수신
- 백그라운드 프로세스 메모리 사용량 최소화 (목표: 50MB 이하)
- 데이터베이스 쿼리 최적화 (인덱스 활용)
- 일일 통계 사전 집계 (실시간 계산 방지)
- **시스템 리소스 모니터링**: 높은 CPU 사용 시 모니터링 간격 조정

### 7.5 보안 및 프라이버시

- 모든 데이터 로컬 저장 (%APPDATA%\FocusGuardian)
- 민감한 창 제목 정보 해시 처리 옵션
- 사용자 동의 없이 데이터 전송 금지
- 데이터 내보내기 시 익명화 옵션
- **Windows Credential Manager** 활용 (민감 데이터 보호)

## 8. 사용자 플로우

### 첫 실행 시
1. 환영 화면 및 앱 소개
2. 권한 요청 (창 접근, 알림)
3. 초기 설정 가이드
   - 목표 집중 시간 설정
   - 주요 작업 앱 선택
   - 방해 요소 앱 선택
4. 튜토리얼 (선택사항)

### 일반 사용 플로우
1. 시스템 시작 시 자동 실행
2. 백그라운드에서 조용히 모니터링
3. 작업 앱에서 집중 시작 감지
4. 자동으로 타이머 시작 (또는 수동 시작 옵션)
5. 창 전환 시도 시 개입
6. 세션 종료 시 간단한 피드백
7. 일일 종료 시 리포트 표시

## 9. 향후 확장 가능성

### Windows 생태계 확장
- **Windows Widgets** 통합 (Windows 11)
- **Focus Assist** 연동 (Windows 집중 지원 기능)
- **Microsoft To Do** 연동
- **Windows Timeline** 통합 (활동 기록)
- **Windows Notification Center** 심층 통합

### 기능 확장
- 팀/그룹 챌린지 (친구들과 집중 시간 경쟁)
- 목표 설정 및 보상 시스템
- Notion, Todoist 등 생산성 도구 연동
- 캘린더 연동 (Outlook, Google Calendar)
- Slack/Discord/Teams 상태 자동 업데이트

### AI/ML 기능
- 집중 패턴 학습 및 예측
- 최적 집중 시간 추천
- 방해 요소 자동 감지 및 차단
- 피로도 감지 및 휴식 권장

### 브라우저 확장
- Chrome/Edge 브라우저 확장 프로그램 (URL 기반 정밀 분류)
- 웹사이트 차단 기능 통합

## 10. 성공 지표 (KPI)

### 사용자 행동 지표
- 일일 활성 사용자 (DAU)
- 평균 세션 지속 시간
- 세션 완료율
- 창 전환 차단 성공률

### 효과 지표
- 사용 전/후 집중 시간 비교
- 컨텍스트 스위칭 감소율
- 사용자 만족도 (NPS)
- 지속 사용률 (7일, 30일 retention)

## 11. 참고 자료 및 영감

### 유사 제품
- RescueTime
- Freedom
- Forest
- Cold Turkey
- Focus@Will

### HCI 연구
- Flow State 연구
- Interruption Science
- Digital Wellbeing
- Attention Restoration Theory

## 12. Windows 배포 및 설치

### 12.1 라이선스 옵션
- MIT License (오픈소스)
- 개인용 무료 / 상업용 유료

### 12.2 배포 채널
- **GitHub Releases** (주요 배포 채널)
- **Microsoft Store** (MSIX 패키지)
- **winget** (Windows Package Manager)
- **Chocolatey** (커뮤니티 패키지 매니저)

### 12.3 설치 프로그램 옵션

#### 옵션 1: electron-builder (Electron 앱용)
```javascript
// package.json
{
  "build": {
    "appId": "com.focusguardian.app",
    "productName": "Focus Guardian",
    "win": {
      "target": [
        {
          "target": "nsis",
          "arch": ["x64", "ia32"]
        },
        {
          "target": "portable",
          "arch": ["x64"]
        }
      ],
      "icon": "assets/icon.ico",
      "publisherName": "Focus Guardian Team"
    },
    "nsis": {
      "oneClick": false,
      "perMachine": true,
      "allowToChangeInstallationDirectory": true,
      "installerIcon": "assets/installer-icon.ico",
      "uninstallerIcon": "assets/uninstaller-icon.ico",
      "installerHeaderIcon": "assets/icon.ico",
      "createDesktopShortcut": true,
      "createStartMenuShortcut": true,
      "shortcutName": "Focus Guardian"
    },
    "publish": [
      {
        "provider": "github",
        "owner": "your-org",
        "repo": "focus-guardian"
      }
    ]
  }
}
```

#### 옵션 2: Inno Setup (Python/일반 앱용)
```iss
; Inno Setup Script
[Setup]
AppId={{FOCUS-GUARDIAN-APP}}
AppName=Focus Guardian
AppVersion=1.0.0
AppPublisher=Focus Guardian Team
AppPublisherURL=https://github.com/your-org/focus-guardian
DefaultDirName={autopf}\Focus Guardian
DefaultGroupName=Focus Guardian
AllowNoIcons=yes
OutputBaseFilename=FocusGuardian-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin

[Languages]
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "startupicon"; Description: "Windows 시작 시 자동 실행"; GroupDescription: "추가 옵션:"

[Files]
Source: "dist\FocusGuardian.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\Focus Guardian"; Filename: "{app}\FocusGuardian.exe"
Name: "{autodesktop}\Focus Guardian"; Filename: "{app}\FocusGuardian.exe"; Tasks: desktopicon

[Registry]
; 시작 시 자동 실행
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "FocusGuardian"; ValueData: """{app}\FocusGuardian.exe"" --minimized"; Flags: uninsdeletevalue; Tasks: startupicon

[Run]
Filename: "{app}\FocusGuardian.exe"; Description: "Focus Guardian 실행"; Flags: nowait postinstall skipifsilent
```

#### 옵션 3: MSIX 패키지 (Microsoft Store용)
```xml
<!-- AppxManifest.xml -->
<?xml version="1.0" encoding="utf-8"?>
<Package
  xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities">

  <Identity
    Name="FocusGuardian"
    Publisher="CN=Focus Guardian Team"
    Version="1.0.0.0"
    ProcessorArchitecture="x64" />

  <Properties>
    <DisplayName>Focus Guardian</DisplayName>
    <PublisherDisplayName>Focus Guardian Team</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>

  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.22621.0" />
  </Dependencies>

  <Resources>
    <Resource Language="ko-KR" />
    <Resource Language="en-US" />
  </Resources>

  <Applications>
    <Application Id="App"
      Executable="FocusGuardian.exe"
      EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements
        DisplayName="Focus Guardian"
        Description="집중력 향상을 위한 데스크톱 애플리케이션"
        BackgroundColor="transparent"
        Square150x150Logo="Assets\Square150x150Logo.png"
        Square44x44Logo="Assets\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\Wide310x150Logo.png" />
      </uap:VisualElements>
      <Extensions>
        <uap:Extension Category="windows.startupTask">
          <uap:StartupTask TaskId="FocusGuardianStartup" Enabled="true" DisplayName="Focus Guardian" />
        </uap:Extension>
      </Extensions>
    </Application>
  </Applications>

  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
```

### 12.4 자동 업데이트

#### Electron Auto-Update (electron-updater)
```typescript
// main/updater.ts
import { autoUpdater } from 'electron-updater';
import { app, dialog, BrowserWindow } from 'electron';

export function initAutoUpdater(mainWindow: BrowserWindow) {
  autoUpdater.autoDownload = false;
  autoUpdater.autoInstallOnAppQuit = true;

  autoUpdater.on('update-available', (info) => {
    dialog.showMessageBox(mainWindow, {
      type: 'info',
      title: '업데이트 가능',
      message: `새 버전 ${info.version}이(가) 있습니다. 다운로드하시겠습니까?`,
      buttons: ['다운로드', '나중에']
    }).then((result) => {
      if (result.response === 0) {
        autoUpdater.downloadUpdate();
      }
    });
  });

  autoUpdater.on('update-downloaded', () => {
    dialog.showMessageBox(mainWindow, {
      type: 'info',
      title: '업데이트 준비 완료',
      message: '업데이트가 다운로드되었습니다. 앱을 재시작하여 설치하시겠습니까?',
      buttons: ['재시작', '나중에']
    }).then((result) => {
      if (result.response === 0) {
        autoUpdater.quitAndInstall();
      }
    });
  });

  // 앱 시작 시 업데이트 확인
  autoUpdater.checkForUpdates();
}
```

### 12.5 Windows 시스템 통합

#### 시스템 트레이
```typescript
// main/tray.ts
import { Tray, Menu, nativeImage, app } from 'electron';
import path from 'path';

export function createTray(mainWindow: BrowserWindow): Tray {
  const iconPath = path.join(__dirname, '../assets/tray-icon.ico');
  const tray = new Tray(nativeImage.createFromPath(iconPath));

  const contextMenu = Menu.buildFromTemplate([
    {
      label: '집중 세션 시작',
      click: () => mainWindow.webContents.send('start-session')
    },
    {
      label: '집중 세션 중지',
      click: () => mainWindow.webContents.send('stop-session')
    },
    { type: 'separator' },
    {
      label: '설정',
      click: () => {
        mainWindow.show();
        mainWindow.webContents.send('open-settings');
      }
    },
    { type: 'separator' },
    {
      label: '창 보이기',
      click: () => mainWindow.show()
    },
    {
      label: '종료',
      click: () => {
        app.isQuitting = true;
        app.quit();
      }
    }
  ]);

  tray.setToolTip('Focus Guardian - 집중 모드');
  tray.setContextMenu(contextMenu);

  tray.on('double-click', () => {
    mainWindow.show();
  });

  return tray;
}
```

#### Windows 시작 시 자동 실행
```typescript
// main/startup.ts
import { app } from 'electron';

export function setAutoLaunch(enable: boolean) {
  app.setLoginItemSettings({
    openAtLogin: enable,
    openAsHidden: true,  // 최소화 상태로 시작
    args: ['--minimized']
  });
}

export function getAutoLaunchEnabled(): boolean {
  return app.getLoginItemSettings().openAtLogin;
}
```

### 12.6 Windows 권한 요구사항

#### 필요 권한
- **창 정보 읽기**: 다른 애플리케이션 창 제목 및 프로세스 정보 접근
- **시스템 트레이**: 알림 영역 아이콘 표시
- **알림**: Windows 토스트 알림 표시
- **자동 시작**: 레지스트리 또는 시작 프로그램 폴더 접근 (선택적)
- **파일 시스템**: 앱 데이터 저장 (AppData 폴더)

#### UAC 고려사항
- 일반적으로 관리자 권한 불필요
- 설치 시에만 관리자 권한 필요 (Program Files 설치 시)
- 사용자별 설치 옵션 제공 권장

---

**문서 버전**: 2.0
**최종 수정일**: 2025-12-05
**작성자**: Focus Guardian Team
**대상 플랫폼**: Windows 10/11 전용
