"""그래픽 구분 — 이름 규칙, 메모리 크기, 둘을 합치는 규칙(본인이 정함), 두 개 있을 때 안내."""
import pytest

from fps_tuner.checks import check_gpu_setup
from fps_tuner.gpu import classify, classify_all, combine, is_virtual, kind_by_name, kind_by_vram, setup
from fps_tuner.platform_mock import MockPlatform
from fps_tuner.specs import read_specs

GB = 1024**3
MB = 1024**2


@pytest.mark.parametrize("이름, 기대", [
    ("NVIDIA GeForce RTX 2080 Ti", "discrete"),
    ("NVIDIA GeForce GTX 1650", "discrete"),
    ("AMD Radeon RX 6600", "discrete"),
    ("Intel(R) Arc(TM) A770 Graphics", "discrete"),
    ("Intel(R) UHD Graphics 620", "integrated"),
    ("Intel(R) Iris(R) Xe Graphics", "integrated"),
    ("Intel(R) Arc(TM) Graphics", "integrated"),       # 최신 노트북 내장 — 헷갈리는 이름
    ("AMD Radeon(TM) Graphics", "integrated"),
    ("AMD Radeon(TM) Vega 8 Graphics", "integrated"),
    ("AMD Radeon 780M Graphics", "integrated"),
    ("Some Unknown Adapter", None),
])
def test_이름_규칙(이름, 기대):
    assert kind_by_name(이름) == 기대


def test_메모리_크기():
    assert kind_by_vram(128 * MB) == "integrated"
    assert kind_by_vram(4 * GB) == "discrete"
    assert kind_by_vram(None) is None


@pytest.mark.parametrize("이름쪽, 메모리쪽, 기대", [
    ("integrated", "integrated", "integrated"),   # 같으면 그 답
    ("discrete", "discrete", "discrete"),
    ("integrated", "discrete", "unknown"),        # 다르면 모름 (예: BIOS에서 내장에 2GB 준 경우)
    ("discrete", None, "discrete"),               # 한쪽만 답하면 그 답
    (None, "integrated", "integrated"),
    (None, None, "unknown"),
])
def test_합치는_규칙(이름쪽, 메모리쪽, 기대):
    assert combine(이름쪽, 메모리쪽) == 기대


def test_내장에_2GB_준_경우는_모름():
    assert classify("AMD Radeon(TM) Graphics", 2 * GB).kind == "unknown"


def test_가상_장치는_뺀다():
    assert is_virtual("Microsoft Basic Display Adapter")
    assert is_virtual("Parsec Virtual Display Adapter")
    gpus = classify_all([("Microsoft Basic Display Adapter", None), ("NVIDIA GeForce RTX 3060", 12 * GB)])
    assert [g.name for g in gpus] == ["NVIDIA GeForce RTX 3060"]


def test_두_개_있으면_안내():
    s = read_specs(MockPlatform(gpus=[("Intel(R) UHD Graphics", 128 * MB),
                                      ("NVIDIA GeForce RTX 3050 Laptop GPU", 4 * GB)]))
    assert s.gpu_setup == "hybrid"
    r = check_gpu_setup(s.gpus, s.gpu_setup)
    assert r.status == "info" and "RTX 3050" in r.message


def test_개발자_PC는_외장_정상():
    s = read_specs(MockPlatform())
    assert s.gpu_setup == "discrete"
    assert check_gpu_setup(s.gpus, s.gpu_setup).status == "ok"


def test_구분_못하면_확인_불가():
    assert setup(classify_all([("Some Unknown Adapter", None)])) == "unknown"


@pytest.mark.parametrize("이름, 메모리, 근거", [
    ("NVIDIA GeForce RTX 3060", 12 * GB, "both"),     # 둘 다 같은 답
    ("NVIDIA GeForce RTX 3060", None, "name"),        # 메모리를 못 읽음 → 이름으로 추정
    ("Some Unknown Adapter", 8 * GB, "vram"),         # 처음 보는 이름 → 메모리 크기로 추정
    ("AMD Radeon(TM) Graphics", 2 * GB, None),        # 서로 다름 → 모름, 근거 없음
])
def test_판단_근거(이름, 메모리, 근거):
    assert classify(이름, 메모리).basis == 근거
