"""진짜 Windows 플랫폼 — Windows 공식 API(user32)만 쓴다. 드라이버·후킹 없음.

ctypes.windll 은 Windows에만 있으므로, 이 파일은 Windows에서만 불러온다.
"""
import ctypes
import json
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

    def gpu_names(self) -> list[str]:
        return [str(x) for x in _cim("Win32_VideoController", "Name")]

    def chassis_types(self) -> list[int]:
        return [int(x) for x in _cim("Win32_SystemEnclosure", "ChassisTypes")]

    def has_battery(self) -> bool | None:
        try:
            return psutil.sensors_battery() is not None
        except Exception:
            return None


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
