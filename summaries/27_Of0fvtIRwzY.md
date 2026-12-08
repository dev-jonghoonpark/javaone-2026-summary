---
index: 27
id: Of0fvtIRwzY
title: "ZGC: A Decade of Redefining Java Performance"
title_ko: "ZGC: Java 성능을 다시 정의한 10년"
speakers: ["Stefan Johansson (Oracle)"]
type: talk
category: runtime
tags: ["ZGC", "G1", "Generational ZGC", "Garbage Collection", "Colored Pointers", "Automatic Heap Sizing", "SPECjbb2015", "JDK 26"]
tldr: "JDK 11의 실험 기능이던 ZGC가 동시 클래스 언로딩, 동시 스택 스캔, 세대별 수집을 거쳐 1ms 미만 pause의 프로덕션 GC가 된 과정과 G1과의 성능 비교, 그리고 힙 크기 설정조차 필요 없게 할 automatic heap sizing 계획을 소개한다."
---

## 한눈에 보기
10년 전 Java 성능의 큰 문제는 GC pause였지만, 오늘날 ZGC의 pause는 더 이상 체감되지 않을 만큼 짧다. Oracle의 GC 엔지니어 Stefan Johansson은 GC 성능을 throughput, latency, footprint의 세 축으로 정의한 뒤, ZGC가 JDK 11 실험 기능에서 JDK 15 프로덕션, JDK 21 세대별 모드, 그리고 세대별 전용이 된 현재까지 어떻게 발전했는지 설명한다. SPECjbb2015 결과로 ZGC의 pause 감소와 G1 대비 throughput·latency 점수를 보여 주고, 마지막으로 힙 크기 지정 없이 ZGC를 켜기만 하면 되도록 하는 automatic heap sizing 시뮬레이션을 시연한다. 핵심 메시지는 짧은 응답 시간이 중요하면 ZGC를 쓰고, 최신 JDK로 업그레이드해 공짜 성능 향상을 누리라는 것이다.

## 주요 내용
### GC 성능의 세 가지 축 [01:05]
- Throughput: 정해진 시간 동안 처리하는 트랜잭션 수. 동시 GC 작업, 잦고 긴 pause, read/write barrier가 영향을 준다
- Latency: 트랜잭션 처리 시간. 긴 pause, 애플리케이션 스레드의 GC 작업 보조, allocation stall(OpenJDK에서는 ZGC에만 존재, 보이면 힙을 늘릴 것), 큰 객체 할당이 영향을 준다
- Footprint: GC가 쓰는 추가 네이티브 메모리(liveness 정보 등 자료구조)와 CPU 오버헤드
- 완벽한 GC는 없어서 OpenJDK는 균형형 기본 GC인 G1과 특정 용도의 GC들을 함께 제공한다

### ZGC의 탄생과 초기 목표 [05:19]
- 10년 전 G1과 CMS 같은 mostly concurrent GC도 많은 작업을 pause 중에 해서 pause가 길었다
- 초기 목표: pause 10ms 미만, 테라바이트급 힙 지원, 최소한의 설정
- 지도 원칙은 동시성(concurrency). pause가 힙 크기에 비례하지 않게 하고, liveness 분석, 객체 이동(relocation), 메모리 해제를 모두 애플리케이션과 동시에 수행
- JVM 측 기반 작업으로 전체 스레드를 멈추지 않고 동기화하는 handshake 도입
- JDK 11에서 Linux x86_64 전용 실험 기능으로 출시. SPECjbb2015 fixed load에서 평균 pause 약 1ms, 최대 5ms 미만(당시 G1 최대 약 250ms, 기본 목표 200ms)

### 프로덕션 준비까지 [10:35]
- JDK 12: 동시 클래스 언로딩, JDK 16: 동시 thread stack scanning
- Linux, Windows, macOS의 x86_64와 AArch64 지원
- GC 스레드 수 등을 사용자가 지정하지 않도록 heuristics와 기본 동작 개선
- JDK 15에서 production ready, JDK 17부터 pause는 동기화 목적으로만 존재

### 세대별 ZGC [13:43]
- 이전에는 매 사이클마다 힙 전체를 수집해 확장성에 한계가 있었다
- 약한 세대 가설에 따라 young/old 세대를 나누어 적게 옮기고 young을 자주 수집. 약 2년간 집중 개발
- 더 높은 할당률을 감당하고 작은 힙에서도 allocation stall을 피하며 CPU 사용도 줄어든다
- JDK 21에서는 `-XX:+ZGenerational` 플래그로 활성화. 이후 비세대 모드는 제거되어 항상 세대별로 동작(두 모드를 유지하면 신기능을 두 번 구현해야 하기 때문)
- 이후 free memory 처리 개선으로 단편화 문제 해소, Project Leyden과 맞물리는 AOT object caching 지원 추가

### 현재 목표와 colored pointers [17:56]
- 현재 목표는 pause 항상 1ms 미만, 수백 MB에서 TB급 힙까지 지원. 남은 과제는 힙 크기 설정
- 동시 작업 오버헤드를 줄이기 위해 메모리를 빨리 돌려주고, 효율적인 barrier와 알고리즘을 갖춘다
- Colored pointers: 객체 포인터의 메타데이터 비트로 포인터가 유효한지 알 수 있어, 객체를 복사하자마자 옛 메모리를 재사용할 수 있다(OpenJDK에서 ZGC만 가능). 자세한 내용은 Erik Österlund의 발표 참조
- JDK 17/21(비세대)에서도 pause는 수백 마이크로초 수준이고 JDK 25 세대별에서 최악값이 더 줄었다. 이 수준에서는 추가 개선의 의미가 크지 않다

### SPECjbb2015로 본 G1 대비 성능 [23:12]
- compliant mode의 두 점수: 최대 throughput과, P99 응답 시간 SLA를 지키며 처리할 수 있는 양인 latency 점수. 공정성을 위해 여러 힙 크기에서 측정
- ZGC throughput은 JDK 11 대비 17에서 크게, 25에서 다시 크게 향상. JDK 21에서도 `ZGenerational`을 켜면 개선
- G1은 31GB(compressed oops 사용 가능한 32GB 미만 상한)까지 throughput이 오르고 64GB에서는 정체
- ZGC는 8GB에서 throughput이 낮지만(헤드룸 부족으로 계속 GC) 16GB, 31GB로 갈수록 G1과의 차이가 작아진다. compressed oops 대신 colored pointers 사용
- Latency 점수: G1은 힙을 늘려도 pause가 짧아지지 않아 개선이 작지만, ZGC는 8GB에서도 G1과 비슷하고 16GB 이상에서 격차가 크게 벌어진다

### 다음 목표: Automatic Heap Sizing [30:37]
- 최적 힙 크기 설정은 off-heap 메모리, 다른 프로세스, JVM 자체·JIT 메모리 등 고려할 것이 많아 어렵다
- CPU와 메모리 사용의 균형, 환경 전체의 사용량을 heuristics로 판단해 힙 크기를 정한다(Ron Pressler의 발표 참조). 최종 목표는 ZGC를 켜는 것 외에 설정이 필요 없는 상태
- 시뮬레이션: 32GB, 16 vCPU 머신에서 컨테이너 제한 없이 SPECjbb2015(인스턴스당 3,000 req/s) 인스턴스를 1개에서 4개로 늘렸다가 줄임. JFR로 힙 크기와 응답 시간 수집
- 인스턴스가 늘면 기존 인스턴스가 힙을 줄여 새 인스턴스에 양보하고, 줄면 다시 힙을 키운다
- 현재는 4개를 돌리려면 인스턴스당 5.5~6GB로 제한해야 해서 1개만 돌 때 자원을 낭비하고, automatic heap sizing 없는 JDK 26으로 같은 실험을 하면 시스템 메모리가 부족해진다

### Q&A [39:08]
- SoftMaxHeapSize는 도움이 되지만 그 값을 목표로 유지하므로 automatic heap sizing의 대체재는 아니다
- G1에도 automatic heap sizing을 위해 협업 중이나 ZGC가 먼저 나올 것. G1은 힙 크기 변경이 pause에 미치는 영향도 고려해야 한다
- 동시 GC 스레드 수는 메모리 압박에 따라 동적으로 조정
- 모든 OpenJDK GC는 tracing GC. ZGC는 liveness 분석을 항상 동시에, G1은 young은 STW로 old는 동시에 수행
- 비교에서 G1 pause 목표는 설정하지 않은 out-of-the-box 비교였다

## 인상적인 포인트
- JDK 11 당시 ZGC 최대 pause 5ms 미만 대 G1 최대 약 250ms에서, 이제는 ZGC pause가 수백 마이크로초 수준으로 내려왔다
- Colored pointers 덕분에 객체를 복사하자마자 원래 메모리를 재사용할 수 있다는 점은 OpenJDK GC 중 ZGC만의 특징
- automatic heap sizing 시뮬레이션에서 여러 JVM이 서로 힙을 양보하며 수렴하는 모습
- "the only configuration needed for using ZGC should be to enable it"

## 실무 적용 포인트
- 짧고 예측 가능한 응답 시간이 중요하다면 ZGC를 시험해 보고, 여러 GC를 실제 워크로드로 비교한다
- JDK 21에서 ZGC를 쓴다면 `-XX:+ZGenerational`을 반드시 켠다. JDK 25 이후로는 세대별이 기본이자 유일한 모드
- ZGC에서 allocation stall이 보이면 힙을 늘린다. 8GB처럼 헤드룸이 부족한 힙에서는 throughput이 떨어질 수 있다
- 최신 JDK로 업그레이드하는 것만으로도 GC와 JIT 개선에 따른 성능 향상을 얻을 수 있다
