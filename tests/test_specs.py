"""PC 구성 — 노트북/데스크톱 판단 표(본인이 정함)와 섀시 번호 해석 테스트."""
import pytest

from fps_tuner.platform_mock import MockPlatform
from fps_tuner.specs import chassis_kind, decide_form_factor, read_specs


@pytest.mark.parametrize(
    "칸, 섀시, 배터리, 기대",
    [
        ("①", "laptop", True, "laptop"),
        ("②", "laptop", False, "laptop"),     # 배터리 뺀 노트북
        ("③", "desktop", True, "unknown"),    # UPS 연결된 데스크톱일 수 있음
        ("④", "desktop", False, "desktop"),
        ("⑤", None, True, "unknown"),         # 섀시 비어 있음 (조립 PC 등)
        ("⑥", None, False, "unknown"),
    ],
)
def test_노트북_판단_표(칸, 섀시, 배터리, 기대):
    assert decide_form_factor(섀시, 배터리) == 기대


def test_배터리를_못_읽으면_데스크톱이라고_하지_않음():
    assert decide_form_factor("desktop", None) == "unknown"


@pytest.mark.parametrize("번호, 기대", [([9], "laptop"), ([10], "laptop"), ([3], "desktop"),
                                      ([7], "desktop"), ([2], None), ([], None), (None, None)])
def test_섀시_번호_해석(번호, 기대):
    assert chassis_kind(번호) == 기대


def test_개발자_PC_흉내():
    s = read_specs(MockPlatform())
    assert s.cpu_threads == 16 and s.ram_gb == 64.0 and s.form_factor == "desktop"


def test_UPS_달린_데스크톱은_모름():
    s = read_specs(MockPlatform(chassis_types=[3], has_battery=True))
    assert s.form_factor == "unknown"


def test_저사양_노트북():
    s = read_specs(MockPlatform(cpu_cores=4, cpu_threads=8, ram_gb=8.0,
                                gpus=[("Intel(R) UHD Graphics", 128 * 1024**2)], chassis_types=[10], has_battery=True))
    assert s.form_factor == "laptop" and s.ram_gb == 8.0
