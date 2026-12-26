"""가짜 플랫폼 — 리눅스 서버와 테스트에서 Windows 대신 대답한다.

정해 둔 값을 그대로 돌려준다. None은 "못 읽음"을 뜻한다.
기본값은 개발자 PC(2080 Ti / 3700X / 64GB / 240Hz)를 흉내 낸다.
"""


class MockPlatform:
    def __init__(
        self,
        refresh_current: float | None = 240.0,
        refresh_max: float | None = 240.0,
        cpu_name: str | None = "AMD Ryzen 7 3700X 8-Core Processor",
        cpu_cores: int | None = 8,
        cpu_threads: int | None = 16,
        ram_gb: float | None = 64.0,
        gpus: list[tuple[str, int | None]] | None = None,
        chassis_types: list[int] | None = None,
        has_battery: bool | None = False,
        power_scheme: tuple[str | None, str | None] = ("381b4222-f694-41f0-9685-ff5bb260df2e", "균형 조정"),
        game_mode: bool | None = True,
        hags: bool | None = True,
        gpu_temps: list[tuple[str, float | None]] | None = None,
        cpu_temp_raw: float | None = None,
        ram_slots: int | None = 2,
        power_plugged: bool | None = None,
    ):
        self._refresh = (refresh_current, refresh_max)
        self._cpu_name, self._cores, self._threads = cpu_name, cpu_cores, cpu_threads
        self._ram = ram_gb
        # (이름, 전용 메모리 바이트) — 2080 Ti는 11GB
        self._gpus = [("NVIDIA GeForce RTX 2080 Ti", 11 * 1024**3)] if gpus is None else gpus
        self._chassis = [3] if chassis_types is None else chassis_types
        self._battery = has_battery
        self._power, self._game_mode, self._hags = power_scheme, game_mode, hags
        self._gpu_temps = [("NVIDIA GeForce RTX 2080 Ti", 41.0)] if gpu_temps is None else gpu_temps
        self._cpu_temp = cpu_temp_raw
        self._ram_slots, self._plugged = ram_slots, power_plugged

    def refresh_rate(self): return self._refresh
    def cpu_name(self): return self._cpu_name
    def cpu_cores(self): return self._cores
    def cpu_threads(self): return self._threads
    def ram_gb(self): return self._ram
    def gpus(self): return list(self._gpus)
    def chassis_types(self): return list(self._chassis)
    def has_battery(self): return self._battery
    def power_scheme(self): return self._power
    def game_mode(self): return self._game_mode
    def hags(self): return self._hags
    def gpu_temps(self): return list(self._gpu_temps)
    def cpu_temp_raw(self): return self._cpu_temp
    def ram_slots(self): return self._ram_slots
    def power_plugged(self): return self._plugged
