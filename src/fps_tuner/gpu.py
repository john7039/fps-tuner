"""그래픽 구분 — 내장/외장 판단 (2026-12-26 본인이 정한 기준).

방법 ① 이름 규칙, ② 전용 메모리 크기를 둘 다 본다.
  둘이 같은 답 → 그 답 / 둘이 다른 답 → 모름 / 한쪽만 답 → 그 답
"""
import re
from dataclasses import dataclass

# 내장 그래픽은 전용 메모리가 보통 1GB 미만 (BIOS에서 더 줄 수는 있음 → 그땐 이름과 엇갈려 '모름')
INTEGRATED_VRAM_LIMIT = 1024**3

# 실제 그래픽이 아닌 가상 장치 — 목록에서 뺀다
VIRTUAL_WORDS = ("basic display", "basic render", "remote display", "virtual", "parsec",
                 "vmware", "virtualbox", "hyper-v", "citrix", "spacedesk")


@dataclass
class Gpu:
    name: str
    kind: str  # "integrated" | "discrete" | "unknown"
    vram_gb: float | None
    basis: str | None = None  # "both" | "name" | "vram" | None — 판단 근거. 한쪽만이면 화면에 '추정'으로 표시


def _clean(name: str) -> str:
    return re.sub(r"\((r|tm)\)", "", name.lower()).replace("  ", " ").strip()


def is_virtual(name: str) -> bool:
    n = _clean(name)
    return any(w in n for w in VIRTUAL_WORDS)


def kind_by_name(name: str) -> str | None:
    n = _clean(name)
    # NVIDIA: 소비자용 PC에선 전부 외장
    if any(w in n for w in ("nvidia", "geforce", "quadro", "rtx", "gtx")):
        return "discrete"
    # Intel: Arc A770·B580처럼 모델 번호가 있으면 외장, 'Arc Graphics'·UHD·Iris·HD는 내장
    if "intel" in n or "arc" in n:
        if re.search(r"\barc [ab]\d{3}", n):
            return "discrete"
        if any(w in n for w in ("uhd", "iris", "hd graphics", "arc graphics")):
            return "integrated"
        return None
    # AMD: RX 6600 같은 'RX + 숫자'는 외장, 'Radeon Graphics'·Vega·780M 같은 건 내장
    if "radeon" in n or "amd" in n:
        if re.search(r"\brx ?\d", n) or "radeon pro" in n:
            return "discrete"
        if re.search(r"radeon graphics|vega \d|radeon \d{3}m\b", n):
            return "integrated"
        return None
    return None


def kind_by_vram(vram_bytes: int | None) -> str | None:
    if vram_bytes is None or vram_bytes <= 0:
        return None
    return "integrated" if vram_bytes < INTEGRATED_VRAM_LIMIT else "discrete"


def combine(by_name: str | None, by_vram: str | None) -> str:
    if by_name and by_vram:
        return by_name if by_name == by_vram else "unknown"
    return by_name or by_vram or "unknown"


def basis_of(by_name: str | None, by_vram: str | None, kind: str) -> str | None:
    if kind == "unknown":
        return None
    if by_name and by_vram:
        return "both"
    return "name" if by_name else "vram"


def classify(name: str, vram_bytes: int | None) -> Gpu:
    vram_gb = round(vram_bytes / 1024**3, 1) if vram_bytes else None
    by_name, by_vram = kind_by_name(name), kind_by_vram(vram_bytes)
    kind = combine(by_name, by_vram)
    return Gpu(name, kind, vram_gb, basis_of(by_name, by_vram, kind))


def classify_all(gpus: list[tuple[str, int | None]]) -> list[Gpu]:
    return [classify(n, v) for n, v in gpus if not is_virtual(n)]


def setup(gpus: list[Gpu]) -> str:
    """전체 구성: "integrated" | "discrete" | "hybrid"(둘 다) | "unknown"."""
    kinds = {g.kind for g in gpus}
    if "integrated" in kinds and "discrete" in kinds:
        return "hybrid"
    if kinds == {"integrated"}:
        return "integrated"
    if kinds == {"discrete"}:
        return "discrete"
    return "unknown"
