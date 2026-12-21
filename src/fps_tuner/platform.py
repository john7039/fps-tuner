"""어느 플랫폼이 대답할지 고른다."""
import sys


def get_platform(mock: bool = False):
    if mock or sys.platform != "win32":
        from .platform_mock import MockPlatform
        return MockPlatform()
    from .platform_win import WindowsPlatform  # Windows에서만 불러온다
    return WindowsPlatform()
