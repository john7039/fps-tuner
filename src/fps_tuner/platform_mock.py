"""가짜 플랫폼 — 리눅스 서버와 테스트에서 Windows 대신 대답한다.

정해 둔 값을 그대로 돌려준다. None은 "못 읽음"을 뜻한다.
"""


class MockPlatform:
    def __init__(self, refresh_current: float | None = 240.0, refresh_max: float | None = 240.0):
        self._refresh_current = refresh_current
        self._refresh_max = refresh_max

    def refresh_rate(self) -> tuple[float | None, float | None]:
        """(현재 주사율, 모니터가 지원하는 최대 주사율)을 돌려준다."""
        return self._refresh_current, self._refresh_max
