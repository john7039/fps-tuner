"""진단 판단 로직. 누가 대답하는지(진짜/가짜) 모른 채 '물어보고 판단'만 한다."""
from dataclasses import dataclass

# 239.76Hz처럼 소수점으로 잡히는 경우를 정상으로 보기 위한 허용 범위
REFRESH_TOLERANCE_HZ = 1.0


@dataclass
class CheckResult:
    name: str
    status: str  # "ok" | "warn" | "info" | "unknown"
    message: str


def check_refresh_rate(platform) -> CheckResult:
    current, maximum = platform.refresh_rate()

    if current is None or maximum is None:
        return CheckResult("화면 주사율", "unknown", "주사율을 읽지 못했습니다 (확인 불가)")

    if current >= maximum - REFRESH_TOLERANCE_HZ:
        return CheckResult("화면 주사율", "ok", f"{current:g}Hz (최대 {maximum:g}Hz)")

    return CheckResult(
        "화면 주사율",
        "warn",
        f"{current:g}Hz로 설정됨 — 모니터는 최대 {maximum:g}Hz까지 지원합니다. "
        "Windows 설정 > 디스플레이 > 고급 디스플레이에서 바꿀 수 있습니다",
    )


def check_gpu_setup(gpus, gpu_setup: str) -> CheckResult:
    """그래픽이 내장·외장 둘 다 있으면 게임이 외장으로 도는지 확인하라고 안내한다."""
    if gpu_setup == "hybrid":
        dgpu = next(g.name for g in gpus if g.kind == "discrete")
        return CheckResult(
            "그래픽 구성",
            "info",
            f"내장과 외장 그래픽이 둘 다 있습니다. 게임이 외장({dgpu})으로 실행되는지 확인하세요 — "
            "Windows 설정 > 시스템 > 디스플레이 > 그래픽에서 게임을 골라 '고성능'으로 지정할 수 있습니다",
        )
    if gpu_setup == "unknown":
        return CheckResult("그래픽 구성", "unknown", "내장/외장을 구분하지 못했습니다 (확인 불가)")
    label = "외장" if gpu_setup == "discrete" else "내장"
    return CheckResult("그래픽 구성", "ok", f"{label} 그래픽")
