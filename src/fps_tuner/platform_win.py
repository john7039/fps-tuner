"""진짜 Windows 플랫폼 — Windows 공식 API(user32)만 쓴다. 드라이버·후킹 없음.

ctypes.windll 은 Windows에만 있으므로, 이 파일은 Windows에서만 불러온다.
"""
import ctypes
import json
import re
import subprocess
import winreg
from ctypes import wintypes

import psutil

ENUM_CURRENT_SETTINGS = -1


class _DEVMODEW(ctypes.Structure):
    # EnumDisplaySettingsW가 채워 주는 화면 설정 구조체 (필요한 필드까지 정확한 순서로)
    _fields_ = [
        ("dmDeviceName", wintypes.WCHAR * 32),
        ("dmSpecVersion", wintypes.WORD),
        ("dmDriverVersion", wintypes.WORD),
        ("dmSize", wintypes.WORD),
        ("dmDriverExtra", wintypes.WORD),
        ("dmFields", wintypes.DWORD),
        ("dmPositionX", wintypes.LONG),
        ("dmPositionY", wintypes.LONG),
        ("dmDisplayOrientation", wintypes.DWORD),
        ("dmDisplayFixedOutput", wintypes.DWORD),
        ("dmColor", wintypes.SHORT),
        ("dmDuplex", wintypes.SHORT),
        ("dmYResolution", wintypes.SHORT),
        ("dmTTOption", wintypes.SHORT),
        ("dmCollate", wintypes.SHORT),
        ("dmFormName", wintypes.WCHAR * 32),
        ("dmLogPixels", wintypes.WORD),
        ("dmBitsPerPel", wintypes.DWORD),
        ("dmPelsWidth", wintypes.DWORD),
        ("dmPelsHeight", wintypes.DWORD),
        ("dmDisplayFlags", wintypes.DWORD),
        ("dmDisplayFrequency", wintypes.DWORD),
        ("dmICMMethod", wintypes.DWORD),
        ("dmICMIntent", wintypes.DWORD),
        ("dmMediaType", wintypes.DWORD),
        ("dmDitherType", wintypes.DWORD),
        ("dmReserved1", wintypes.DWORD),
        ("dmReserved2", wintypes.DWORD),
        ("dmPanningWidth", wintypes.DWORD),
        ("dmPanningHeight", wintypes.DWORD),
    ]


def _mode(index: int) -> _DEVMODEW | None:
    dm = _DEVMODEW()
    dm.dmSize = ctypes.sizeof(_DEVMODEW)
    ok = ctypes.windll.user32.EnumDisplaySettingsW(None, index, ctypes.byref(dm))
    return dm if ok else None


class WindowsPlatform:
    def refresh_rate(self) -> tuple[float | None, float | None]:
        """주 모니터의 (현재 주사율, 현재 해상도에서 고를 수 있는 최대 주사율)."""
        current = _mode(ENUM_CURRENT_SETTINGS)
        if current is None or current.dmDisplayFrequency <= 1:
            return None, None  # 0이나 1은 "하드웨어 기본값"이라는 뜻이라 못 읽은 것으로 본다

        best = 0
        i = 0
        while (m := _mode(i)) is not None:
            same_size = (m.dmPelsWidth, m.dmPelsHeight) == (current.dmPelsWidth, current.dmPelsHeight)
            if same_size:
                best = max(best, m.dmDisplayFrequency)
            i += 1

        return float(current.dmDisplayFrequency), (float(best) if best > 1 else None)

    # ---- PC 구성 ----
    # 모두 Windows 기본 기능: psutil, 레지스트리, PowerShell의 CIM(WMI) 조회. 드라이버 없음.

    def cpu_name(self) -> str | None:
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            return None

    def cpu_cores(self) -> int | None:
        return psutil.cpu_count(logical=False)

    def cpu_threads(self) -> int | None:
        return psutil.cpu_count(logical=True)

    def ram_gb(self) -> float | None:
        return round(psutil.virtual_memory().total / 1024**3, 1)

    def gpus(self) -> list[tuple[str, int | None]]:
        """(이름, 전용 메모리 바이트). 메모리는 레지스트리의 드라이버 정보에서 읽는다."""
        vram = _vram_by_name()
        return [(str(n), vram.get(str(n))) for n in _cim("Win32_VideoController", "Name")]

    def chassis_types(self) -> list[int]:
        return [int(x) for x in _cim("Win32_SystemEnclosure", "ChassisTypes")]

    def has_battery(self) -> bool | None:
        try:
            return psutil.sensors_battery() is not None
        except Exception:
            return None

    # ---- Windows 설정 (읽기만) ----

    def power_scheme(self) -> tuple[str | None, str | None]:
        """(GUID, 이름). powercfg 출력 예: 전원 구성표 GUID: 381b...  (균형 조정)"""
        try:
            out = subprocess.run(["powercfg", "/getactivescheme"], capture_output=True, text=True,
                                 errors="replace", timeout=10,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        except (OSError, subprocess.SubprocessError):
            return None, None
        m = re.search(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\s*\((.*)\)", out)
        return (m.group(1).lower(), m.group(2).strip()) if m else (None, None)

    def game_mode(self) -> bool | None:
        """값이 없으면 Windows 기본값(켜짐)."""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\GameBar")
            return bool(winreg.QueryValueEx(key, "AutoGameModeEnabled")[0])
        except FileNotFoundError:
            return True
        except OSError:
            return None

    def hags(self) -> bool | None:
        """HwSchMode: 2 = 켜짐, 1 = 꺼짐, 없으면 지원 안 함/모름."""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers")
            v = winreg.QueryValueEx(key, "HwSchMode")[0]
        except OSError:
            return None
        return {2: True, 1: False}.get(v)


def _cim(cls: str, prop: str) -> list:
    """PowerShell로 CIM(WMI) 값을 읽는다. 실패하면 빈 목록."""
    cmd = f"Get-CimInstance {cls} | Select-Object -ExpandProperty {prop} | ConvertTo-Json -Compress"
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, timeout=15,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout.strip()
        if not out:
            return []
        data = json.loads(out)
        return data if isinstance(data, list) else [data]
    except (OSError, subprocess.SubprocessError, ValueError):
        return []


_DISPLAY_CLASS = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"


def _vram_by_name() -> dict[str, int]:
    """디스플레이 장치 드라이버 정보에서 '이름 → 전용 메모리(바이트)'를 모은다.

    Win32_VideoController.AdapterRAM 은 4GB에서 잘리므로 쓰지 않는다.
    """
    result: dict[str, int] = {}
    try:
        root = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _DISPLAY_CLASS)
    except OSError:
        return result
    i = 0
    while True:
        try:
            sub = winreg.EnumKey(root, i)
        except OSError:
            break
        i += 1
        try:
            key = winreg.OpenKey(root, sub)
            name = winreg.QueryValueEx(key, "DriverDesc")[0]
        except OSError:
            continue
        size = None
        for value in ("HardwareInformation.qwMemorySize", "HardwareInformation.MemorySize"):
            try:
                raw = winreg.QueryValueEx(key, value)[0]
                size = int.from_bytes(raw, "little") if isinstance(raw, bytes) else int(raw)
                break
            except (OSError, ValueError):
                continue
        if size:
            result[str(name)] = size
    return result
