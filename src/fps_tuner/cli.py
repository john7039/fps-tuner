"""터미널 화면. 판단 결과를 받아서 보여 주기만 한다 (5단계에서 GUI로 바뀌는 부분)."""
import typer

from .checks import check_refresh_rate
from .platform import get_platform
from .specs import read_specs

app = typer.Typer(add_completion=False, help="fps-tuner — 저사양 PC 게임 환경 진단")

FORM = {"laptop": "노트북", "desktop": "데스크톱", "unknown": "모름"}
MARK = {"ok": "[정상]", "warn": "[경고]", "unknown": "[확인 불가]"}


@app.callback()
def main():
    """명령이 하나뿐이어도 `fps-tuner diagnose` 형태로 쓰게 한다."""


def _v(x, unit=""):
    return "확인 불가" if x is None else f"{x}{unit}"


@app.command()
def diagnose(mock: bool = typer.Option(False, "--mock", help="가짜 값으로 실행 (Windows가 아닐 때 자동)")):
    """지금 PC 상태를 진단한다."""
    p = get_platform(mock)
    s = read_specs(p)
    typer.echo("== PC 구성 ==")
    typer.echo(f"CPU   {_v(s.cpu_name)} ({_v(s.cpu_cores)}코어 / {_v(s.cpu_threads)}스레드)")
    typer.echo(f"램    {_v(s.ram_gb, 'GB')}")
    typer.echo(f"GPU   {', '.join(s.gpu_names) if s.gpu_names else '확인 불가'}")
    typer.echo(f"형태  {FORM[s.form_factor]}")
    typer.echo("")
    typer.echo("== 진단 ==")
    r = check_refresh_rate(p)
    typer.echo(f"{MARK[r.status]} {r.name}: {r.message}")


if __name__ == "__main__":
    app()
