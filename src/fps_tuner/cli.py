"""터미널 화면. 판단 결과를 받아서 보여 주기만 한다 (5단계에서 GUI로 바뀌는 부분)."""
import typer

from .advice import advise
from .checks import check_gpu_setup, check_refresh_rate
from .platform import get_platform
from .specs import read_specs
from .temps import check_cpu_temp, check_gpu_temps
from .winsettings import check_game_mode, check_hags, check_power_plan

app = typer.Typer(add_completion=False, help="fps-tuner — 저사양 PC 게임 환경 진단")

FORM = {"laptop": "노트북", "desktop": "데스크톱", "unknown": "모름"}
MARK = {"ok": "[정상]", "warn": "[경고]", "info": "[안내]", "unknown": "[확인 불가]"}
KIND = {"integrated": "내장", "discrete": "외장", "unknown": "모름"}
BASIS = {"name": " · 이름으로 추정", "vram": " · 메모리 크기로 추정"}


@app.callback()
def main():
    """명령이 하나뿐이어도 `fps-tuner diagnose` 형태로 쓰게 한다."""


def _v(x, unit=""):
    return "확인 불가" if x is None else f"{x}{unit}"


@app.command()
def diagnose(
    mock: bool = typer.Option(False, "--mock", help="가짜 값으로 실행 (Windows가 아닐 때 자동)"),
    unverified: bool = typer.Option(False, "--unverified", help="아직 확인 전인 값(CPU 온도)도 보여 준다 — 개발 확인용"),
):
    """지금 PC 상태를 진단한다."""
    p = get_platform(mock)
    s = read_specs(p)
    typer.echo("== PC 구성 ==")
    typer.echo(f"CPU   {_v(s.cpu_name)} ({_v(s.cpu_cores)}코어 / {_v(s.cpu_threads)}스레드)")
    typer.echo(f"램    {_v(s.ram_gb, 'GB')}")
    if not s.gpus:
        typer.echo("GPU   확인 불가")
    for g in s.gpus:
        typer.echo(f"GPU   {g.name} ({KIND[g.kind]}{BASIS.get(g.basis, '')}, 전용 메모리 {_v(g.vram_gb, 'GB')})")
    typer.echo(f"형태  {FORM[s.form_factor]}")
    typer.echo("")
    typer.echo("== 진단 ==")
    results = [
        check_refresh_rate(p),
        check_gpu_setup(s.gpus, s.gpu_setup),
        check_power_plan(*p.power_scheme(), s.form_factor),
        check_game_mode(p.game_mode()),
        check_hags(p.hags()),
        check_gpu_temps(p.gpu_temps()),
        check_cpu_temp(p.cpu_temp_raw(), show_unverified=unverified),
    ]
    for r in results:
        typer.echo(f"{MARK[r.status]} {r.name}: {r.message}")

    typer.echo("")
    typer.echo("== 조언 (일반적인 조언입니다 — 효과는 3단계에서 직접 재서 확인합니다) ==")
    tips = advise(s, p.ram_slots(), p.power_plugged())
    if not tips:
        typer.echo("특별한 조언이 없습니다")
    for a in tips:
        typer.echo(f"{'[경고]' if a.level == 'warn' else '[조언]'} {a.text}")
        typer.echo(f"        이유: {a.reason}")


if __name__ == "__main__":
    app()
