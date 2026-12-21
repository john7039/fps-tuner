"""화면 주사율 판단 테스트 — 가짜 플랫폼으로 상황을 만들어 본다."""
from fps_tuner.checks import check_refresh_rate
from fps_tuner.platform_mock import MockPlatform


def test_1_최대_240인데_60이면_경고():
    r = check_refresh_rate(MockPlatform(refresh_current=60, refresh_max=240))
    assert r.status == "warn"


def test_2_최대_240이고_240이면_정상():
    r = check_refresh_rate(MockPlatform(refresh_current=240, refresh_max=240))
    assert r.status == "ok"


def test_3_239_76은_정상():
    r = check_refresh_rate(MockPlatform(refresh_current=239.76, refresh_max=240))
    assert r.status == "ok"


def test_4_못_읽으면_확인_불가():
    r = check_refresh_rate(MockPlatform(refresh_current=None, refresh_max=None))
    assert r.status == "unknown"
