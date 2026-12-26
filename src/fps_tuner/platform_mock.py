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
        gpu_names: list[str] | None = None,
        chassis_types: list[int] | None = None,
        has_battery: bool | None = False,
    ):
        self._refresh = (refresh_current, refresh_max)
        self._cpu_name, self._cores, self._threads = cpu_name, cpu_cores, cpu_threads
        self._ram = ram_gb
        self._gpus = ["NVIDIA GeForce RTX 2080 Ti"] if gpu_names is None else gpu_names
        self._chassis = [3] if chassis_types is None else chassis_types
        self._battery = has_battery

    def refresh_rate(self): return self._refresh
    def cpu_name(self): return self._cpu_name
    def cpu_cores(self): return self._cores
    def cpu_threads(self): return self._threads
    def ram_gb(self): return self._ram
    def gpu_names(self): return list(self._gpus)
    def chassis_types(self): return list(self._chassis)
    def has_battery(self): return self._battery
