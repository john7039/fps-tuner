"""온도 — 단위 변환, '판단하지 않고 보여 주기', CPU는 확인 전 표시 (본인이 정함)."""
from fps_tuner.temps import check_cpu_temp, check_gpu_temps, decicelsius_to_c, decikelvin_to_c


def test_WMI_0_1켈빈_변환():
    assert decikelvin_to_c(3131.5) == 40.0  # 313.15K = 40°C
    assert decikelvin_to_c(0) is None and decikelvin_to_c(None) is None


def test_D3DKMT_0_1도_변환():
    assert decicelsius_to_c(415) == 41.5
    assert decicelsius_to_c(0) is None      # 0은 지원 안 함


def test_GPU_온도는_판단하지_않고_보여줌():
    r = check_gpu_temps([("NVIDIA GeForce RTX 2080 Ti", 41.0)])
    assert r.status == "info" and "41°C" in r.message


def test_GPU_온도_못_읽으면_확인_불가():
    assert check_gpu_temps([]).status == "unknown"
    assert check_gpu_temps([("AMD Radeon RX 6600", None)]).status == "unknown"


def test_GPU_여러_개면_읽은_것만():
    r = check_gpu_temps([("Intel(R) UHD Graphics", None), ("NVIDIA GeForce RTX 3050 Laptop GPU", 52.0)])
    assert "RTX 3050" in r.message and "UHD" not in r.message


def test_CPU_온도는_읽어도_확인_전():
    r = check_cpu_temp(27.8)
    assert r.status == "unknown" and "확인 전" in r.message and "27.8" not in r.message


def test_CPU_온도_개발_확인용으로는_값을_보여줌():
    r = check_cpu_temp(27.8, show_unverified=True)
    assert "27.8°C" in r.message and "확인 전" in r.message


def test_CPU_온도_못_읽으면_확인_불가():
    assert check_cpu_temp(None).status == "unknown"
