# fps-tuner

**English** · [한국어](#한국어)

> ⚠️ **Early development.** Nothing here is ready to use yet.

A Windows tool that helps people play competitive FPS games (Valorant, Rainbow Six Siege) as smoothly as their PC allows.

## Who it's for

Gaming hardware is expensive. fps-tuner is for people playing on **lower-end PCs** who want to get the most out of what they already have.

## How it works

```
Measure  →  Diagnose  →  Tune  →  Measure again
```

No blind tweaks. Every change is measured before and after under the same conditions, and every change can be undone.

## Principles

1. **Anti-cheat safe.** No kernel drivers, memory injection, hooking or overlays. Only official Windows features.
2. **Honest.** It fixes what a program can fix, and tells you plainly about what it can't (your router, your hardware).
3. **Measured.** Before/after numbers, recorded with the test conditions (frame cap, map, settings).
4. **Reversible.** The original settings are backed up before any change.
5. **Only claims what was tested.** Untested hardware is marked as untested.

## Roadmap

| Stage | What | Status |
|---|---|---|
| 0 | Research: can frame times be measured safely with anti-cheat running? | ✅ Done for Valorant (see note below) · Siege later |
| 1 | **Diagnose current state:** refresh rate, PC specs, Windows settings, temperatures | 🚧 In progress — refresh rate ✅ |
| 2 | **Record during play:** frame times (PresentMon) + which programs used the CPU when a stutter happened | Planned |
| 3 | **Tune and compare:** change settings (power plan, Game Mode) and measure the difference | Planned |
| 4 | **Input latency and network:** presentation mode, V-Sync, wired vs Wi-Fi | Planned |
| 5 | **Windows app (.exe)** with a graphical interface | Planned |

Stages 1–4 are built as a command-line tool first. Stage 5 wraps them in a desktop app.

### About measuring with anti-cheat

Frame times are recorded with [Intel PresentMon](https://github.com/GameTechDev/PresentMon) (console version), which reads Windows event tracing (ETW) from outside the game. In one short test in the Valorant practice range with Vanguard running, there were no warnings. **This is not official approval from Riot Games**, and one test is not proof. Use at your own risk.

## Tested on

| GPU | CPU | RAM | Display | Result |
|---|---|---|---|---|
| RTX 2080 Ti | Ryzen 7 3700X | 64 GB | 240 Hz | Refresh-rate check ✅ |

Other setups (integrated graphics, AMD GPUs, laptops) are **not tested yet**.

## Development

Developed on Linux, run on Windows. Windows-only parts sit behind a platform adapter, so the logic can be tested on Linux with fake values.

```bash
pip install -e ".[dev]"
pytest
```

More detail (Korean): [docs/기획.md](docs/기획.md) · [docs/계획.md](docs/계획.md)

---

## 한국어

> ⚠️ **개발 초기 단계입니다.** 아직 사용할 수 있는 상태가 아닙니다.

경쟁 FPS 게임(발로란트, 레인보우 식스 시즈)을 **내 PC가 낼 수 있는 가장 좋은 환경**으로 맞춰 주는 Windows 프로그램입니다.

## 누구를 위한 것인가

게임 장비는 비쌉니다. fps-tuner는 **낮은 사양의 PC로 게임하는 사람들**이 가진 PC로 최대한의 환경을 맞출 수 있게 돕습니다.

## 방식

```
측정  →  진단  →  튜닝  →  다시 측정
```

감으로 바꾸지 않습니다. 바꾸기 전과 후를 같은 조건에서 재고, 바꾼 것은 언제든 되돌릴 수 있습니다.

## 원칙

1. **안티치트 안전:** 커널 드라이버, 메모리 인젝션, 후킹, 오버레이를 쓰지 않습니다. Windows 공식 기능만 씁니다.
2. **정직함:** 프로그램이 고칠 수 있는 것만 고치고, 못 고치는 것(공유기, 하드웨어)은 그대로 알려 줍니다.
3. **숫자로 확인:** 전후를 비교하고, 측정 조건(프레임 제한, 맵, 설정)도 같이 기록합니다.
4. **되돌리기:** 바꾸기 전에 원래 설정을 반드시 백업합니다.
5. **확인한 것만 "된다"고 씁니다:** 시험하지 않은 환경은 "확인 전"으로 표시합니다.

## 앞으로의 계획

| 단계 | 내용 | 상태 |
|---|---|---|
| 0 | 조사: 안티치트가 켜진 상태에서 프레임 타임을 안전하게 잴 수 있나 | ✅ 발로란트 완료 (아래 참고) · 시즈는 나중 |
| 1 | **지금 상태 진단:** 화면 주사율, PC 구성, Windows 설정, 온도 | 🚧 진행 중 — 주사율 ✅ |
| 2 | **게임 중 기록:** 프레임 타임(PresentMon) + 끊긴 순간 CPU를 쓴 프로그램 | 예정 |
| 3 | **튜닝과 비교:** 설정(전원 옵션, 게임 모드)을 바꾸고 차이를 잼 | 예정 |
| 4 | **입력 지연과 네트워크:** 화면 출력 방식, V-Sync, 유선/와이파이 | 예정 |
| 5 | 화면이 있는 **Windows 프로그램(.exe)** | 예정 |

1~4단계는 먼저 명령줄 도구로 만들고, 5단계에서 데스크톱 프로그램으로 만듭니다.

### 안티치트와 측정에 대해

프레임 타임은 [Intel PresentMon](https://github.com/GameTechDev/PresentMon)(콘솔판)으로 기록합니다. Windows 이벤트 기록(ETW)을 게임 밖에서 읽는 방식입니다. Vanguard가 켜진 상태로 발로란트 사격장에서 짧게 한 번 시험했을 때 경고는 없었습니다. **라이엇 게임즈의 공식 허용이 아니며**, 한 번의 시험으로 안전이 증명되지도 않습니다. 사용에 따른 책임은 사용자에게 있습니다.

## 확인된 환경

| GPU | CPU | 램 | 모니터 | 결과 |
|---|---|---|---|---|
| RTX 2080 Ti | Ryzen 7 3700X | 64GB | 240Hz | 주사율 진단 ✅ |

다른 환경(내장 그래픽, AMD 그래픽카드, 노트북)은 **아직 확인 전**입니다.

## 개발

리눅스에서 개발하고 Windows에서 실행합니다. Windows 전용 부분은 플랫폼 어댑터 뒤에 두어서, 판단 로직은 리눅스에서 가짜 값으로 시험합니다.

```bash
pip install -e ".[dev]"
pytest
```

자세한 내용: [docs/기획.md](docs/기획.md) · [docs/계획.md](docs/계획.md)
