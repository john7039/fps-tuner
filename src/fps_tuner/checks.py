"""진단 판단 로직. 누가 대답하는지(진짜/가짜) 모른 채 '물어보고 판단'만 한다."""
from dataclasses import dataclass

# 239.76Hz처럼 소수점으로 잡히는 경우를 정상으로 보기 위한 허용 범위
REFRESH_TOLERANCE_HZ = 1.0


@dataclass
class CheckResult:
    name: str
    status: str  # "ok" | "warn" | "unknown"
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
