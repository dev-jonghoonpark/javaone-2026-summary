---
index: 51
id: MIxIFnaEPwc
title: "How JDK 26 Improves G1's Throughput [AtA] Inside Java Podcast 54"
title_ko: "JDK 26은 G1의 처리량을 어떻게 개선했나 (Inside Java Podcast 54)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Stefan Johansson (Oracle)"]
type: podcast
category: runtime
tags: ["G1", "GC", "JDK 26", "JEP 522", "JEP 523", "Write Barrier", "Card Table"]
tldr: "JDK 26의 JEP 522는 G1 write barrier의 세밀한 동기화를 카드 테이블 두 개와 handshake 기반 교체로 바꿔 처리량을 높였고, 이는 G1을 모든 환경의 기본 GC로 만드는(JEP 523) 기반이 된다."
---

## 한눈에 보기
JavaOne 2026 라이브 스트림 중 녹화된 "Ask the Architect" 에피소드로, Nicolai Parlog가 HotSpot GC 엔지니어 Stefan Johansson과 G1의 처리량 개선을 이야기한다. G1은 JDK 9부터 기본 GC가 되어 Java를 latency 중심으로 바꿨지만, Parallel GC보다 무거운 write barrier 때문에 처리량이 낮다는 비판을 받아 왔다. 대화는 write barrier, card table, concurrent refinement가 왜 필요한지 설명한 뒤, JDK 26이 애플리케이션 스레드와 refinement 스레드 사이의 세밀한 동기화를 어떻게 제거했는지 다룬다. 마지막으로 소형 환경에서도 Serial 대신 G1을 기본으로 쓰려는 계획을 소개한다.

## 주요 내용
### G1이 기본 GC가 된 배경 [01:04]
- JDK 9에서 G1을 기본으로 바꾼 이유는 Parallel이 피하지 못하는 긴 worst-case pause를 줄여 Java를 latency 친화적으로 만들기 위해서였다. 이후 ZGC로 이어졌다
- 처리량만 원하면 Parallel GC를 여전히 쓸 수 있다. 쟁점은 "설정 없이 기본으로 어떻게 동작하는가"다
- G1의 처리량이 낮은 주된 이유는 더 많은 일을 하는 write barrier다

### Write barrier와 card table [02:05]
- barrier는 heap 접근 시 GC가 주입하는 코드다. write barrier의 주 목적은 old에서 young으로 가는 참조를 추적해 young 객체를 잃지 않는 것이다
- G1은 old 세대 concurrent marking을 위한 pre-barrier가 추가로 있다. Parallel과 Serial에는 post barrier만 있다
- card table은 heap 512바이트(보통)당 1바이트를 쓴다. 참조가 갱신된 카드만 표시해 두고 GC pause 때 표시된 영역만 스캔하므로 old 세대 전체를 볼 필요가 없다
- G1은 region 기반이라 같은 region 내부 참조는 걸러내는 필터가 있어 barrier가 더 무겁다

### Concurrent refinement와 동기화 비용 [07:19]
- 표시된 카드가 많으면 pause가 길어지므로 G1은 concurrent refinement 스레드가 애플리케이션과 동시에 카드를 스캔해 remembered set으로 정리한다
- 애플리케이션 스레드는 카드를 쓰고 GC 스레드는 읽기 때문에 카드 하나라도 놓치면 객체를 잃고 크래시가 난다. 그래서 barrier마다 세밀한 메모리 동기화가 필요했고, 이것이 처리량 저하와 barrier 코드 크기 증가의 원인이었다

### JDK 26: JEP 522의 이중 카드 테이블 [10:25]
- 카드 테이블을 두 개 둔다. 애플리케이션 스레드는 한쪽에만 표시하고, 차오르면 포인터를 바꿔 refinement 스레드가 이전 테이블을 처리한다
- 두 쪽이 서로 다른 테이블을 쓰므로 쓰기마다 하던 동기화가 필요 없다. 동기화는 테이블을 교체할 때 handshake(GC pause 없이 모든 Java 스레드가 교체를 보도록 보장) 한 번으로 끝난다
- 추가 메모리는 약 0.2%로, 약 2.5% 수준인 marking bitmap보다 훨씬 작다. 카드 알림용 큐 구조를 없앨 수 있어 경우에 따라 native memory가 오히려 줄어든다
- 설정 없이 바로 처리량이 개선된다. 약간의 footprint를 처리량과 바꾸는 trade-off다

### G1을 진정한 기본으로: JEP 523 [13:34]
- 지금은 CPU 1개이거나 heap이 아주 작은 환경에서 Serial이 기본이다. JDK 9 당시 G1의 native memory와 처리량 부담이 컸기 때문이다
- 이후 marking bitmap 제거, remembered set 오버헤드 감소 등으로 메모리 문제는 해소됐다. 남은 처리량 문제를 JEP 522가 다룬다
- 일정은 미정이다. 광범위한 벤치마크로 회귀가 없는지 확인 중이다. Serial과 Parallel은 당분간 유지되고 제거 결정은 없다(CMS는 이미 제거됨)

## 인상적인 포인트
- "Throughput isn't everything. We care about latency as well." G1 기본화의 철학
- 쓰기마다 하던 동기화를 테이블 교체 시 handshake 한 번으로 바꿨다는 것이 개선의 핵심이다
- 카드 테이블 하나를 더 두는 비용은 heap의 약 0.2%이고, 그만큼 메모리로 처리량을 사는 셈이다

## 실무 적용 포인트
- JDK 26으로 올리기만 하면 설정 변경 없이 G1 처리량 개선을 얻는다. Parallel을 쓰던 처리량 중심 워크로드도 G1을 다시 측정해 볼 만하다
- 1 CPU나 작은 heap 컨테이너에서는 현재 Serial이 기본으로 선택될 수 있으니, 어떤 GC가 쓰이는지 확인하고 JEP 523의 진행을 지켜본다
- GC 비용을 평가할 때 pause뿐 아니라 barrier 오버헤드와 native memory(card table, bitmap, remembered set)도 함께 고려한다
