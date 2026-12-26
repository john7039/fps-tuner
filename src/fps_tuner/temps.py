"""온도 (2026-12-26 본인이 추천안대로 정함).

- 1단계에서는 '읽을 수 있는지'와 지금 값만 보여 준다. 판단은 하지 않는다.
  온도가 문제 되는 건 게임 도중이라, 판단은 2단계(게임 중 기록)에서 한다.
- GPU: Windows 그래픽 정보(D3DKMT, 작업 관리자 방식)를 먼저, 안 되면 NVIDIA 공식 라이브러리(NVML).
- CPU: Windows 기본 정보(WMI)로 시도하지만, 데스크톱에서는 틀린 값이 나오는 경우가 많다.
  틀린 값은 '모름'보다 나쁘므로, 개발자 PC에서 실제 온도와 비교해 보기 전까지는 '확인 전'으로 표시한다.
"""
from .checks import CheckResult

CPU_TEMP_VERIFIED = False  # 개발자 PC에서 실제 값과 비교해 맞으면 True로 바꾼다


def decikelvin_to_c(v: float | None) -> float | None:
    """WMI 온도는 0.1켈빈 단위."""
    if v is None or v <= 0:
        return None
    return round(v / 10 - 273.15, 1)


def decicelsius_to_c(v: int | None) -> float | None:
    """D3DKMT 온도는 0.1도 단위. 0은 '지원 안 함'으로 본다."""
    if not v or v <= 0:
        return None
    return round(v / 10, 1)


def check_gpu_temps(temps: list[tuple[str, float | None]]) -> CheckResult:
    title = "GPU 온도"
    known = [(n, t) for n, t in temps if t is not None]
    if not known:
        return CheckResult(title, "unknown", "읽지 못했습니다 (확인 불가)")
    text = ", ".join(f"{n} {t:g}°C" for n, t in known)
    return CheckResult(title, "info", f"{text} — 지금 값입니다. 게임 중 온도는 2단계 기록에서 봅니다")


def check_cpu_temp(raw_c: float | None, show_unverified: bool = False) -> CheckResult:
    title = "CPU 온도"
    if raw_c is None:
        return CheckResult(title, "unknown", "읽지 못했습니다 (확인 불가)")
    if not CPU_TEMP_VERIFIED and not show_unverified:
        return CheckResult(title, "unknown", "확인 전 — 이 방법으로 읽은 값이 맞는지 아직 확인하지 않았습니다")
    note = "" if CPU_TEMP_VERIFIED else " (확인 전 값 — 메인보드 센서라 실제 CPU 온도와 다를 수 있습니다)"
    return CheckResult(title, "info", f"{raw_c:g}°C{note}")
