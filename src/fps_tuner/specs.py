"""PC 구성(사양) — 읽어 온 값을 담는 그릇과, 노트북/데스크톱 판단."""
from dataclasses import dataclass, field

from .gpu import Gpu, classify_all, setup

# 섀시 종류: 제조사가 넣어 두는 '본체 모양' 값. 정해진 번호표(SMBIOS)를 그대로 쓴다.
LAPTOP_CHASSIS = {8, 9, 10, 14, 30, 31, 32}  # 휴대용, 랩톱, 노트북, 서브노트북, 태블릿, 컨버터블, 분리형
DESKTOP_CHASSIS = {3, 4, 5, 6, 7, 13, 15, 16, 35, 36}  # 데스크톱, 슬림, 미니타워, 타워, 일체형, 미니PC 등


@dataclass
class Specs:
    cpu_name: str | None = None
    cpu_cores: int | None = None
    cpu_threads: int | None = None
    ram_gb: float | None = None
    gpus: list[Gpu] = field(default_factory=list)
    gpu_setup: str = "unknown"  # "integrated" | "discrete" | "hybrid" | "unknown"
    form_factor: str = "unknown"  # "laptop" | "desktop" | "unknown"


def chassis_kind(chassis_types: list[int] | None) -> str | None:
    """섀시 번호 → "laptop" / "desktop" / None(비어 있거나 알 수 없는 번호)."""
    if not chassis_types:
        return None
    if any(t in LAPTOP_CHASSIS for t in chassis_types):
        return "laptop"
    if any(t in DESKTOP_CHASSIS for t in chassis_types):
        return "desktop"
    return None


def decide_form_factor(chassis: str | None, has_battery: bool | None) -> str:
    """노트북/데스크톱 판단 (2026-12-26 본인이 정한 표).

    섀시 노트북            → 노트북 (배터리를 뺐을 수도 있으니 배터리는 보지 않음)
    섀시 데스크톱 + 배터리 없음 → 데스크톱
    나머지                  → 모름   (데스크톱인데 배터리 있음 = UPS일 수 있음 / 섀시 비어 있음)
    """
    if chassis == "laptop":
        return "laptop"
    if chassis == "desktop" and has_battery is False:
        return "desktop"
    return "unknown"


def read_specs(platform) -> Specs:
    p = platform
    gpus = classify_all(p.gpus())
    return Specs(
        cpu_name=p.cpu_name(),
        cpu_cores=p.cpu_cores(),
        cpu_threads=p.cpu_threads(),
        ram_gb=p.ram_gb(),
        gpus=gpus,
        gpu_setup=setup(gpus),
        form_factor=decide_form_factor(chassis_kind(p.chassis_types()), p.has_battery()),
    )
