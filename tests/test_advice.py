"""사양별 조언 — 본인이 정한 규칙표와 기준(램 8GB 이하, CPU 4스레드 이하)."""
from fps_tuner.advice import advise
from fps_tuner.platform_mock import MockPlatform
from fps_tuner.specs import read_specs

GB, MB = 1024**3, 1024**2
IGPU = [("Intel(R) UHD Graphics", 128 * MB)]


def texts(specs, slots=2, plugged=None):
    return [a.text for a in advise(specs, slots, plugged)]


def test_개발자_PC는_미리_드릴_조언_없음():
    t = texts(read_specs(MockPlatform()))
    assert len(t) == 1 and "미리 드릴 조언은 없습니다" in t[0]


def test_내장_그래픽은_설정_낮추기():
    t = texts(read_specs(MockPlatform(gpus=IGPU, ram_gb=16.0)))
    assert any("해상도와 그래픽 설정" in x for x in t)


def test_내장_그래픽_램_한_개면_듀얼_채널():
    t = texts(read_specs(MockPlatform(gpus=IGPU, ram_gb=16.0)), slots=1)
    assert any("듀얼 채널" in x for x in t)


def test_램_두_개거나_모르면_듀얼_채널_말_안_함():
    s = read_specs(MockPlatform(gpus=IGPU, ram_gb=16.0))
    assert not any("듀얼 채널" in x for x in texts(s, slots=2))
    assert not any("듀얼 채널" in x for x in texts(s, slots=None))


def test_외장_그래픽은_듀얼_채널_말_안_함():
    assert not any("듀얼 채널" in x for x in texts(read_specs(MockPlatform()), slots=1))


def test_램_8GB_이하():
    assert any("프로그램을 닫으세요" in x for x in texts(read_specs(MockPlatform(ram_gb=7.8))))
    assert not any("프로그램을 닫으세요" in x for x in texts(read_specs(MockPlatform(ram_gb=15.9))))


def test_CPU_4스레드_이하():
    assert any("백그라운드" in x for x in texts(read_specs(MockPlatform(cpu_threads=4))))
    assert not any("백그라운드" in x for x in texts(read_specs(MockPlatform(cpu_threads=8))))


def test_노트북_배터리로_실행_중이면_경고():
    s = read_specs(MockPlatform(chassis_types=[10], has_battery=True))
    a = advise(s, 2, power_plugged=False)
    assert a[0].level == "warn" and "충전기" in a[0].text


def test_노트북_충전기_연결되면_조언_없음():
    s = read_specs(MockPlatform(chassis_types=[10], has_battery=True))
    assert not any("충전기" in x for x in texts(s, plugged=True))


def test_UPS_데스크톱은_충전기_말_안_함():
    # 형태가 '모름'이면 배터리 상태가 있어도 충전기 경고를 하지 않는다
    s = read_specs(MockPlatform(chassis_types=[3], has_battery=True))
    assert not any("충전기" in x for x in texts(s, plugged=False))


def test_저사양_노트북은_여러_조언():
    s = read_specs(MockPlatform(cpu_threads=4, ram_gb=7.8, gpus=IGPU, chassis_types=[10], has_battery=True))
    t = texts(s, slots=1, plugged=False)
    assert len(t) == 5
