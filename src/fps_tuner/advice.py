"""사양별 조언 (2026-12-26 본인이 추천안대로 정함).

직접 잰 결과가 아니라 일반적으로 알려진 조언이다. 화면에 그렇게 밝히고,
효과는 3단계에서 직접 재서 확인한다. 개발자 PC에서 잰 결과를 다른 PC에 일반화하지 않는다.
"""
from dataclasses import dataclass

# 8GB 램은 Windows에 7.4~7.9GB로 잡힌다 (일부를 장치·내장 그래픽이 예약). 16GB는 15GB 이상.
RAM_LOW_GB = 8.5
CPU_LOW_THREADS = 4


@dataclass
class Advice:
    level: str  # "warn" | "tip"
    text: str
    reason: str


def advise(specs, ram_slots: int | None, power_plugged: bool | None) -> list[Advice]:
    out: list[Advice] = []

    if specs.form_factor == "laptop" and power_plugged is False:
        out.append(Advice("warn", "충전기를 연결하세요",
                          "노트북은 배터리로 돌 때 성능을 일부러 낮춥니다"))

    if specs.gpu_setup == "integrated":
        out.append(Advice("tip", "해상도와 그래픽 설정을 낮추는 것이 가장 효과가 큽니다",
                          "내장 그래픽은 대부분 그래픽 쪽이 병목입니다"))
        if ram_slots == 1:  # 두 개여도 칸을 잘못 꽂으면 듀얼 채널이 아닐 수 있어, 확실한 경우만 말한다
            out.append(Advice("tip", "램을 두 개로 나눠 꽂으면(듀얼 채널) 내장 그래픽 성능이 크게 오를 수 있습니다",
                              "내장 그래픽은 램을 그래픽 메모리로 같이 써서 램 속도에 민감합니다. 지금 램이 한 개만 꽂혀 있습니다"))

    if specs.ram_gb is not None and specs.ram_gb <= RAM_LOW_GB:
        out.append(Advice("tip", "게임 전에 브라우저, 디스코드 같은 프로그램을 닫으세요",
                          f"램이 {specs.ram_gb:g}GB라 게임과 다른 프로그램이 나눠 쓰면 부족해지기 쉽습니다"))

    if specs.cpu_threads is not None and specs.cpu_threads <= CPU_LOW_THREADS:
        out.append(Advice("tip", "백그라운드 프로그램 정리가 효과가 큽니다",
                          f"CPU가 {specs.cpu_threads}스레드라 다른 프로그램이 끼어들면 게임이 바로 영향을 받습니다"))

    if specs.gpu_setup == "discrete" and not out:
        out.append(Advice("tip", "지금 사양에서 미리 드릴 조언은 없습니다",
                          "외장 그래픽은 그래픽과 CPU 중 어디가 병목인지 PC마다 달라서, 2단계 측정으로 확인합니다"))
    return out
