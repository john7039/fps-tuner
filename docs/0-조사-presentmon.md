# 0단계 조사: 프레임 타임 측정 방법 (2026-12-21)

## 질문
게임 중 프레임 타임을 재는 도구(PresentMon)를 발로란트(Vanguard)·시즈(BattlEye)와 안전하게 같이 쓸 수 있나?

## 확인된 것
- PresentMon은 인텔이 공개한 오픈소스. 게임 밖에서 Windows의 이벤트 추적(ETW)을 읽는 방식. 게임에 끼어들지 않는다는 서술이 있음(GitHub 문서의 "out-of-process" 설명 기준. "인젝션 없음"을 직접 적은 공식 문장은 못 찾음).
- ETW 기록을 시작하려면 관리자 권한 또는 "Performance Log Users" 그룹 필요. 권한이 없으면 "access denied"로 실패.
- Vanguard가 막아 왔던 것은 주로 커널 드라이버를 쓰는 도구(MSI Afterburner, CoreTemp, OpenHardwareMonitor 등). → 우리 원칙(드라이버 금지)이 맞다는 근거.
- Riot 입장(PC Gamer 보도): 같이 돌리기 위험한 프로그램이 있으면 그 프로그램을 막기보다 발로란트 실행을 막겠다.

## 확인 못 한 것
- Riot·Ubisoft(BattlEye)가 PresentMon을 허용/금지한다는 공식 문장 — 없음.
- 리뷰 사이트가 발로란트에서 PresentMon으로 측정한 방법 기록 — 못 찾음.

## 결론 (잠정)
문서만으로는 "안전하다"고 단정할 수 없음. 드라이버를 쓰지 않는 방식이라 위험은 낮아 보이지만, 직접 시험으로 확인해야 함.

## 다음 확인 순서(제안)
1. 안티치트 없는 게임에서 PresentMon 단독 실행 → 프레임 타임이 기록되는지
2. 발로란트 연습장(사격장)에서 짧게 → Vanguard 경고·실행 차단이 있는지
3. 시즈도 같은 방식

## 출처
- https://github.com/GameTechDev/PresentMon
- https://learn.microsoft.com/en-us/windows/desktop/ETW/about-event-tracing
- https://learn.microsoft.com/pl-pl/archive/blogs/dcook/etw-overview
- https://www.pcgamer.com/the-controversy-over-riots-vanguard-anti-cheat-software-explained
- https://afkgaming.com/esports/originals/3862-valorant-anti-cheat-vanguard-blocks-other-computer-hardware-and-software-even-after-update
- https://support-valorant.riotgames.com/hc/en-us/articles/360046160933-What-is-Vanguard

## 추가 조사 (같은 날): "Vanguard에서 PresentMon 써도 안 걸린다"는 기록
- **사용 기록 1건 있음:** XDA Developers 기사 — 필자가 "Vanguard가 이제 RTSS를 막아서" 대신 Intel PresentMon으로 발로란트 프레임 타임을 그렸다고 씀. 실행이 막혔다거나 제재받았다는 언급은 없음.
  https://www.xda-developers.com/compared-games-running-same-fps-frame-time-graphs-told-different-stories/
- **Vanguard가 막는 것:** RTSS(게임 화면 위에 그리는 오버레이, 게임에 끼어드는 방식). → "오버레이 금지" 원칙의 근거 하나 더.
- **Riot 제재 기준(공식):** 오토클릭, 에임봇 등 "부당한 이득을 주는" 프로그램·하드웨어. 기록만 하는 도구가 여기에 해당한다는 말은 없음(해당하지 않는다는 공식 문장도 없음).
  https://support.riotgames.com/en-us/valorant/support-tools/addressing-cheating-in-valorant
- 그 밖: 저품질 가이드 사이트 1곳이 PresentMon·CapFrameX를 권장(Riot 인용 없음, 근거 약함).
- **여전히 없음:** Riot의 PresentMon 공식 허용 문장. 제재 사례도 찾지 못함.
- 주의: XDA 기사의 PresentMon은 오버레이가 있는 **Intel PresentMon 앱**일 수 있음. 우리가 쓸 콘솔판과 같은지는 기사만으로 확인 안 됨.
