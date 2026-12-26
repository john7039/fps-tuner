"""Windows 설정 진단 — 본인이 정한 기준(추천안)."""
import pytest

from fps_tuner.winsettings import (BALANCED, HIGH_PERFORMANCE, POWER_SAVER, ULTIMATE,
                                   check_game_mode, check_hags, check_power_plan)


@pytest.mark.parametrize("guid, 형태, 기대", [
    (POWER_SAVER, "desktop", "warn"),
    (BALANCED, "desktop", "ok"),
    (HIGH_PERFORMANCE, "laptop", "ok"),
    (ULTIMATE, "desktop", "ok"),
    (ULTIMATE, "laptop", "info"),            # 노트북은 발열·배터리 안내
    (ULTIMATE, "unknown", "ok"),
    ("11111111-2222-3333-4444-555555555555", "desktop", "unknown"),  # 처음 보는 설정
    (None, "desktop", "unknown"),
])
def test_전원_옵션(guid, 형태, 기대):
    assert check_power_plan(guid, "이름", 형태).status == 기대


def test_전원_옵션_대문자_GUID도_같게():
    assert check_power_plan(BALANCED.upper(), "Balanced", "desktop").status == "ok"


def test_처음_보는_설정은_이름을_보여줌():
    assert "내 게임용" in check_power_plan("11111111-2222-3333-4444-555555555555", "내 게임용", "desktop").message


@pytest.mark.parametrize("값, 기대", [(True, "ok"), (False, "info"), (None, "unknown")])
def test_게임_모드(값, 기대):
    assert check_game_mode(값).status == 기대


@pytest.mark.parametrize("값, 기대", [(True, "info"), (False, "info"), (None, "unknown")])
def test_HAGS는_판단하지_않음(값, 기대):
    assert check_hags(값).status == 기대
