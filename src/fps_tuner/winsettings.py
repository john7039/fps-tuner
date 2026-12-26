"""Windows 설정 진단 — 전원 옵션, 게임 모드, HAGS (2026-12-26 본인이 추천안대로 정함).

이 단계에서는 읽기만 한다. 바꾸기는 3단계에서 설정 하나씩 명령으로.
"""
from .checks import CheckResult

# 전원 옵션 고유 번호(GUID) — 이름은 언어마다 달라서 번호로 구분한다
POWER_SAVER = "a1841308-3541-4fab-bc81-f71556f20b4a"
BALANCED = "381b4222-f694-41f0-9685-ff5bb260df2e"
HIGH_PERFORMANCE = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
ULTIMATE = "e9a42b02-d5df-448d-aa00-03f14749eb61"

PLAN_LABEL = {POWER_SAVER: "절전", BALANCED: "균형", HIGH_PERFORMANCE: "고성능", ULTIMATE: "궁극의 성능"}


def check_power_plan(guid: str | None, name: str | None, form_factor: str) -> CheckResult:
    title = "전원 옵션"
    if guid is None:
        return CheckResult(title, "unknown", "전원 옵션을 읽지 못했습니다 (확인 불가)")
    guid = guid.lower()
    if guid == POWER_SAVER:
        return CheckResult(title, "warn", "절전 — CPU 성능을 일부러 낮추는 설정입니다. 게임할 때는 '균형' 이상을 권장합니다")
    if guid in (BALANCED, HIGH_PERFORMANCE):
        return CheckResult(title, "ok", PLAN_LABEL[guid])
    if guid == ULTIMATE:
        if form_factor == "laptop":
            return CheckResult(title, "info", "궁극의 성능 — 노트북에서는 발열과 배터리 소모가 큽니다")
        return CheckResult(title, "ok", "궁극의 성능")
    # 사용자가 만든 설정, 복제한 설정(복제하면 번호가 새로 생김) 등
    return CheckResult(title, "unknown", f"처음 보는 설정입니다: {name or '이름 없음'} (확인 불가)")


def check_game_mode(enabled: bool | None) -> CheckResult:
    title = "게임 모드"
    if enabled is None:
        return CheckResult(title, "unknown", "게임 모드를 읽지 못했습니다 (확인 불가)")
    if enabled:
        return CheckResult(title, "ok", "켜짐")
    return CheckResult(title, "info", "꺼짐 — 켜는 것을 권장합니다 (Windows 설정 > 게임 > 게임 모드)")


def check_hags(enabled: bool | None) -> CheckResult:
    """판단하지 않고 상태만 알려 준다 — 게임·그래픽카드에 따라 효과가 달라서. 효과는 3단계에서 직접 잰다."""
    title = "하드웨어 가속 GPU 예약(HAGS)"
    if enabled is None:
        return CheckResult(title, "unknown", "지원하지 않거나 읽지 못했습니다 (확인 불가)")
    state = "켜짐" if enabled else "꺼짐"
    return CheckResult(title, "info", f"{state} — 효과는 게임과 그래픽카드에 따라 다릅니다. 바꾸려면 재부팅이 필요합니다")
