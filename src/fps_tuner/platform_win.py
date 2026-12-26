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

    def ram_slots(self) -> int | None:
        """꽂혀 있는 램 개수."""
        n = len(_cim("Win32_PhysicalMemory", "Capacity"))
        return n or None

    def power_plugged(self) -> bool | None:
        """충전기 연결 여부. 배터리가 없으면 None."""
        try:
            b = psutil.sensors_battery()
        except Exception:
            return None
        return None if b is None else bool(b.power_plugged)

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

    # ---- 온도 ----

    def gpu_temps(self) -> list[tuple[str, float | None]]:
        """① Windows 그래픽 정보(D3DKMT) → 안 되면 ② NVIDIA 공식 라이브러리(NVML)."""
        temps = _d3dkmt_gpu_temps()
        if any(t is not None for _, t in temps):
            return temps
        return _nvml_gpu_temps()

    def cpu_temp_raw(self) -> float | None:
        from .temps import decikelvin_to_c
        values = _cim("MSAcpi_ThermalZoneTemperature", "CurrentTemperature", namespace="root/wmi")
        temps = [decikelvin_to_c(float(v)) for v in values if v]
        temps = [t for t in temps if t is not None]
        return max(temps) if temps else None


def _cim(cls: str, prop: str, namespace: str = "root/cimv2") -> list:
    """PowerShell로 CIM(WMI) 값을 읽는다. 실패하면 빈 목록."""
    cmd = (f"Get-CimInstance -Namespace {namespace} -ClassName {cls} -ErrorAction SilentlyContinue "
           f"| Select-Object -ExpandProperty {prop} | ConvertTo-Json -Compress")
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


# ---- GPU 온도: Windows 그래픽 정보 (D3DKMT) ----
# 작업 관리자가 GPU 온도를 보여 줄 때 쓰는 Windows 기본 기능 (gdi32.dll). 드라이버 설치 없음.
# Windows 10 2004 이후, 외장 그래픽에서 동작. 구조체는 Windows SDK의 d3dkmthk.h 를 따른다.

_KMTQAITYPE_ADAPTERREGISTRYINFO = 8
_KMTQAITYPE_ADAPTERPERFDATA = 62


class _LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]


class _ADAPTERINFO(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint), ("AdapterLuid", _LUID),
                ("NumOfSources", wintypes.ULONG), ("bPrecisePresentRegionsPreferred", wintypes.BOOL)]


class _ENUMADAPTERS2(ctypes.Structure):
    _fields_ = [("NumAdapters", wintypes.ULONG), ("pAdapters", ctypes.POINTER(_ADAPTERINFO))]


class _QUERYADAPTERINFO(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint), ("Type", ctypes.c_int),
                ("pPrivateDriverData", ctypes.c_void_p), ("PrivateDriverDataSize", ctypes.c_uint)]


class _ADAPTER_PERFDATA(ctypes.Structure):
    _fields_ = [("PhysicalAdapterIndex", ctypes.c_uint32), ("MemoryFrequency", ctypes.c_uint64),
                ("MaxMemoryFrequency", ctypes.c_uint64), ("MaxMemoryFrequencyOC", ctypes.c_uint64),
                ("MemoryBandwidth", ctypes.c_uint64), ("PCIEBandwidth", ctypes.c_uint64),
                ("FanRPM", wintypes.ULONG), ("Power", wintypes.ULONG),
                ("Temperature", wintypes.ULONG), ("PowerStateOverride", ctypes.c_ubyte)]


class _ADAPTERREGISTRYINFO(ctypes.Structure):
    _fields_ = [("AdapterString", wintypes.WCHAR * 260), ("BiosString", wintypes.WCHAR * 260),
                ("DacType", wintypes.WCHAR * 260), ("ChipType", wintypes.WCHAR * 260)]


class _CLOSEADAPTER(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint)]


def _d3dkmt_query(gdi, handle: int, kind: int, out) -> bool:
    q = _QUERYADAPTERINFO(handle, kind, ctypes.cast(ctypes.byref(out), ctypes.c_void_p), ctypes.sizeof(out))
    return gdi.D3DKMTQueryAdapterInfo(ctypes.byref(q)) == 0  # 0 = STATUS_SUCCESS


def _d3dkmt_gpu_temps() -> list[tuple[str, float | None]]:
    from .gpu import is_virtual
    from .temps import decicelsius_to_c
    try:
        gdi = ctypes.WinDLL("gdi32")
        enum = _ENUMADAPTERS2()
        if gdi.D3DKMTEnumAdapters2(ctypes.byref(enum)) != 0 or enum.NumAdapters == 0:
            return []
        buf = (_ADAPTERINFO * enum.NumAdapters)()
        enum.pAdapters = buf
        if gdi.D3DKMTEnumAdapters2(ctypes.byref(enum)) != 0:
            return []
    except (OSError, AttributeError):
        return []

    result = []
    for a in buf[: enum.NumAdapters]:
        reg = _ADAPTERREGISTRYINFO()
        name = reg.AdapterString if _d3dkmt_query(gdi, a.hAdapter, _KMTQAITYPE_ADAPTERREGISTRYINFO, reg) else ""
        perf = _ADAPTER_PERFDATA()
        temp = decicelsius_to_c(perf.Temperature) if _d3dkmt_query(gdi, a.hAdapter, _KMTQAITYPE_ADAPTERPERFDATA, perf) else None
        gdi.D3DKMTCloseAdapter(ctypes.byref(_CLOSEADAPTER(a.hAdapter)))
        if name and not is_virtual(name):
            result.append((name, temp))
    return result


# ---- GPU 온도: NVIDIA 공식 라이브러리 (NVML) — 선택 설치: pip install "fps-tuner[nvidia]" ----

def _nvml_gpu_temps() -> list[tuple[str, float | None]]:
    try:
        import pynvml
        pynvml.nvmlInit()
    except Exception:
        return []
    result = []
    try:
        for i in range(pynvml.nvmlDeviceGetCount()):
            h = pynvml.nvmlDeviceGetHandleByIndex(i)
            name = pynvml.nvmlDeviceGetName(h)
            name = name.decode() if isinstance(name, bytes) else name
            try:
                t = float(pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU))
            except Exception:
                t = None
            result.append((name, t))
    finally:
        pynvml.nvmlShutdown()
    return result
