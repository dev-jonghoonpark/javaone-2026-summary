---
index: 27
id: Of0fvtIRwzY
title: "ZGC: A Decade of Redefining Java Performance"
title_ko: "ZGC: Java 성능을 다시 정의한 10년"
speakers: ["Stefan Johansson (Oracle)"]
type: talk
category: runtime
tags: ["ZGC", "G1", "Generational ZGC", "Garbage Collection", "Colored Pointers", "Automatic Heap Sizing", "SPECjbb2015", "JDK 26"]
tldr: "JDK 11의 실험 기능이던 ZGC가 동시 클래스 언로딩, 동시 스택 스캔, 세대별 수집을 거쳐 1ms 미만 pause의 프로덕션 GC가 된 과정과 G1 대비 SPECjbb2015 점수, 그리고 -XX:+UseZGC 하나만 켜면 되도록 하는 automatic heap sizing 계획을 소개한다."
---

## 개요

발표자 Stefan Johansson은 Oracle Java Platform Group의 Principal Member of Technical Staff로, 13년째 GC를 다루고 있다. 주된 담당은 G1과 ZGC지만 성능 전반에 관심이 많다고 스스로를 소개한다. 발표의 출발점은 단순하다. 10년 전 Java 성능의 대표적인 골칫거리는 GC pause였는데, 오늘날 ZGC의 pause는 너무 짧아서 더는 체감되지 않는다. 이 세션은 그 사이에 무슨 일이 있었는지를 되짚는 "추억 여행"이다.

구성은 네 부분이다. 먼저 "좋은 GC 성능"을 throughput, latency, footprint 세 축으로 정의한다. 이어서 ZGC의 역사를 JDK 11(실험 기능), JDK 17(프로덕션), JDK 21(세대별 ZGC), JDK 26(미래 대비) 네 단계의 타임라인으로 정리한다. 세 번째로 SPECjbb2015를 이용해 ZGC의 pause 추이와 G1 대비 throughput·latency 점수를 비교하고, 마지막으로 개발 중인 automatic heap sizing을 시뮬레이션 데모로 보여 준다.

결론은 세 줄로 요약된다. Java는 low latency 워크로드에 적합하고, 응답 시간이 중요하면 ZGC를 쓰고, 가능한 최신 JDK로 업그레이드하라는 것이다. 업그레이드만으로도 GC와 JIT 등 플랫폼 전반의 개선을 공짜로 얻을 수 있다.

## 좋은 성능이란 무엇인가 [01:05]

"좋은 성능이 뭐냐"는 질문은 "밧줄은 얼마나 길어야 하냐"고 묻는 것과 같다. 무엇을 중요하게 여기는지, 어느 관점에서 보는지에 따라 답이 달라진다. Java 플랫폼은 여러 각도에서 성능을 다룬다. JIT 컴파일 성능은 다음 날 아침 Roberto의 발표에서, 시작 속도와 warm-up은 Project Leyden을 다루는 Dan의 발표에서 이어진다. Johansson 자신은 GC 엔지니어이므로 질문을 "좋은 GC 성능이란?"으로 좁힌다. 여전히 "상황에 따라 다르다"가 답이지만, 보통 세 가지 측면으로 나눠 이야기한다.

**Throughput** — 정해진 시간 안에 완료하는 트랜잭션 수다. GC 관점에서 throughput에 영향을 주는 요소는 다음과 같다.
- 애플리케이션과 동시에 실행되는 concurrent GC 작업
- 잦거나 긴 GC pause
- read/write barrier: 힙의 무언가에 접근할 때마다 실행되는, GC가 일을 하기 위해 필요한 매우 효율적이고 특화된 코드

**Latency** — 트랜잭션 하나에 걸리는 시간이다. 영향 요소는 다음과 같다.
- 긴 GC pause (가장 큰 요인)
- 애플리케이션 스레드가 GC 작업을 거드는 경우. concurrent GC에서 발생할 수 있다.
- Allocation stall. OpenJDK에서 allocation stall이 생길 수 있는 GC는 ZGC뿐이다. 애플리케이션이 GC가 메모리를 회수하는 속도보다 빠르게 할당해서 생기는 현상이므로, 보인다면 힙 크기를 늘려야 한다.
- 큰 할당(large allocation). 짧고 결정적인 응답 시간이 중요하다면 critical path에서 큰 할당을 피해야 한다.

**Footprint** — GC 때문에 트랜잭션마다 생기는 오버헤드를 메모리와 CPU 자원으로 본 것이다. GC가 liveness 정보 같은 자료구조를 유지하려고 쓰는 추가 네이티브 메모리, 그리고 GC 작업 자체가 쓰는 CPU가 여기에 해당한다.

이 세 축을 정의해 두면 여전히 "사용 사례에 따라 다르다"는 답은 같지만, GC 성능을 추론하고 이야기하기가 훨씬 쉬워진다.

## OpenJDK의 GC 지형과 ZGC의 초기 목표 [04:40]

OpenJDK에는 모든 것을 완벽하게 해결하는 GC가 없다. 대신 여러 GC가 있다. 기본 GC인 G1은 세 측면 사이에서 좋은 균형을 노린다. 뛰어난 throughput, 제어 가능한 latency, 낮은 오버헤드를 제공한다. 그 밖에 특정 사용 사례에서 더 높은 최고 성능을 노리는 니치한 컬렉터들이 있다.

10년 전 GC pause가 길었던 주된 이유는 대부분의 작업을 pause 안에서 했기 때문이다. G1과 CMS 같은 "mostly concurrent" 컬렉터도 여전히 pause 안에서 많은 일을 했다. 그래서 새로운 무언가가 필요했고, 그것이 ZGC다.

ZGC의 초기 목표는 세 가지였다.
- **Low latency**: 최고의 low latency 대안이 되는 것. pause time 10ms 미만
- **Scalability**: 테라바이트 크기의 힙 처리
- **사용 편의성**: 사용자가 제공해야 할 설정을 최소화. 과거에는 특정 애플리케이션에서 좋은 성능을 내려면 플래그를 10개쯤 지정해야 하는 GC가 많았다.

![ZGC의 초기 목표: low latency(10ms 미만), scalability(TB 힙)](../slides/27_Of0fvtIRwzY/06m25s.jpg)

## 기반 다지기: JDK 11의 실험 기능 [06:55]

목표를 달성하기 위한 ZGC의 지도 원칙은 **동시성(concurrency)** 이다. ZGC는 pause를 극도로 짧게 만들어 low latency 워크로드에, 나아가 Java 자체를 low latency 워크로드에 적합하게 만들려 한다. 슬라이드의 "The foundation" 항목은 세 가지다.

- Concurrent garbage collector
- 힙 크기에 비례해 늘어나지 않는 pause. 매우 큰 힙을 지원하면서 pause 목표를 지키려면 pause가 힙 크기에 따라 커져서는 안 된다. 프로젝트 초기부터 중요하게 여긴 부분이다.
- 대부분의 GC 작업을 Java 실행 중에 수행. 어떤 객체를 살려 둘지 파악하는 liveness 분석, 메모리를 비우기 위해 객체를 새 위치로 옮기는 작업(relocation), 메모리 해제까지 모두 애플리케이션이 실행되는 동안 처리한다.

몇 년의 작업 끝에 기반의 상당 부분이 완성되었고, ZGC는 JDK 11에서 실험 기능으로 출시되었다. 이 시기에는 ZGC 자체뿐 아니라 JVM이 concurrent GC를 다룰 수 있도록 만드는 데에도 많은 시간을 썼다. 대표적인 빌딩 블록이 **handshake**다. 동기화는 여전히 필요하지만 모든 스레드를 한꺼번에 멈추고 싶지는 않기 때문에, GC pause 없이 Java 스레드들과 동기화할 수 있는 메커니즘을 구현한 것이다. JDK 11 시점의 ZGC는 Linux x86_64에서만 사용할 수 있었지만 성능은 매우 유망했다.

### SPECjbb2015와 JDK 11의 pause [08:55]

발표 전체에서 쓰는 벤치마크는 SPEC이 개발한 업계 표준 벤치마크 SPECjbb2015다. 웹 스토어를 시뮬레이션하므로 실제 애플리케이션은 아니지만 현실 세계와 비슷한 부하를 흉내 낸다. 두 가지 방식으로 구성할 수 있다.
- **Compliant mode**: JDK 릴리스, GC, 시스템 간 비교에 쓸 수 있는 벤치마크 점수를 낸다.
- **Fixed load**: 미리 정한 트랜잭션 수를 시스템에 밀어 넣는다. GC pause time 같은 지표를 볼 때 유용하다.

Fixed load로 측정한 JDK 11 ZGC의 pause는 평균 약 1ms, 최대값은 5ms를 약간 밑돌았다(P90 약 1.4ms, P99 약 1.5ms, P999 약 2.2ms). 같은 시기 G1과 비교하면 스케일 자체가 다르다. G1의 최장 pause는 250ms를 넘는다(평균 약 70ms, P99 약 100ms, P999 약 150ms).

![JDK 11 기준 ZGC(최대 5ms)와 G1(최대 250ms 이상) pause 비교](../slides/27_Of0fvtIRwzY/10m25s.jpg)

이 그림은 G1을 나쁘게 보이게 하지만, Johansson은 G1이 사실 잘하고 있다고 강조한다. G1의 기본 pause time 목표는 200ms이고, 거의 모든 pause가 그 아래에 있다. JDK 25의 G1이라면 모든 pause가 200ms 미만이어서 최악의 outlier까지 깎아냈다. 그럼에도 low latency 관점에서는 pause가 짧은 ZGC가 훌륭한 대안이다.

## 목표 다듬기: JDK 17까지 [11:05]

기반이 갖춰지자 목표를 다듬기 시작했다. 슬라이드의 "Refining the goals"는 세 항목이다.

- **더 많은 작업을 동시에(Even more concurrent)**
  - 실험 버전에는 클래스 언로딩이 빠져 있었다. JDK 12에서 concurrent phase 안의 클래스 언로딩을 구현해 애플리케이션 실행 중에 클래스를 내릴 수 있게 되었다.
  - JDK 16에서 **concurrent thread stack scanning**을 구현했다. liveness 분석의 일부로, Java 스레드 스택에 있는 객체 중 무엇이 살아 있어야 할 객체를 가리키는 root인지 애플리케이션 실행 중에 알아내는 작업이다.
- **넓은 플랫폼 지원**: 완전히 지원되는 GC라면 모든 플랫폼을 지원해야 한다. Linux, Windows, macOS의 x86과 AArch64에서 동작하게 했다. 이보다 많은 플랫폼에서도 쓸 수 있지만, Oracle이 지원하는 플랫폼은 이 범위다.
- **기본 동작 개선(out-of-the-box behavior)**: 초기에는 설정이 불편한 부분이 있었다. 휴리스틱을 개선해 예를 들어 사용자가 GC 스레드 수를 직접 지정할 필요가 없도록 했다.

이 조각들이 모여 ZGC는 프로덕션 레디가 되었다. 발표자는 말로는 JDK 15에서 프로덕션 레디가 되었다고 하고, 타임라인 슬라이드에는 "JDK 17 Production ready"로 표기되어 있다. JDK 17 시점에는 GC pause가 오직 동기화 목적으로만 쓰였고, 무거운 GC 작업은 더 이상 pause 안에서 수행되지 않았다. pause time 관점에서 low latency 목표는 사실상 달성된 셈이다.

## 확장하기: 세대별 ZGC (JDK 21) [13:10]

다음 큰 과제는 scalability였다. 당시 ZGC는 매 GC 사이클마다 힙 전체를 수집했고, 많은 사용 사례에서 충분히 효율적이지 않았다. 해법은 세대별(generational) GC다.

세대별 GC는 **generational hypothesis**, 즉 대부분의 객체는 짧은 기간만 쓰인다는 가설에 기댄다.
- 객체를 수명에 따라 분리한다. 새로 할당된 객체는 young generation에, 여러 번의 young collection을 살아남아 오래 머무를 것 같은 객체는 old generation에 둔다.
- 가설이 맞다면 young generation에서 실제로 살아 있어 옮겨야 하는 객체는 아주 적다. 옮기는 객체 수를 줄여 GC 비용을 낮춘다.
- young generation은 자주 수집하고, old generation이 차면 가끔 old collection을 한다. old collection은 조금 더 비싸지만 드물게 일어나므로 전체 GC 비용은 줄어든다.

ZGC를 확장시키는 데 가장 중요한 일이 세대별 수집 구현이었고, 팀은 약 2년을 이 작업에만 집중했다. 슬라이드 "Making it scale"의 내용은 다음과 같다.

- Generational collections
  - 더 높은 allocation rate 처리
  - 작은 힙에서도 allocation stall 회피
- 더 많은 워크로드에 적합
  - 필요한 힙 여유 공간(headroom) 감소
  - CPU 사용량 감소
- 새 옵션으로 도입
  - 사용자가 시간을 두고 마이그레이션할 수 있도록 하고, 세대별 수집에서 문제가 있으면 피드백을 받기 위함
  - 활성화: `-XX:+ZGenerational`

JDK 21을 쓴다면 이 플래그로 세대별 수집을 반드시 켜라고 권한다. 완전히 지원되는 기능이고, 앞으로 갈 방향이기 때문이다.

## 미래 대비: JDK 26 [16:20]

JDK 21 이후로는 ZGC를 더 쓰기 쉽게 만들고, 새 기능을 구현할 수 있는 토대를 마련하는 데 집중했다. 핵심은 ZGC를 **항상 세대별**로 만드는 것이다. 이제 플래그가 필요 없고 non-generational 모드는 제거되었다. 한 컬렉터에 두 가지 버전이 있으면 새 기능을 두 모드 모두에 구현해야 한다. non-generational 모드가 꼭 필요하다는 사람도 없었기 때문에, 처음부터 최종 목표는 단일 버전의 ZGC였다.

내부 개선도 이어졌다.
- 빈 메모리 관리 방식을 훨씬 효율적으로 바꿨다. 과거 특정 워크로드에서 보이던 단편화(fragmentation) 문제는 이제 ZGC에서 더 이상 문제가 아니다.
- **AOT object caching 지원**을 구현해 Project Leyden과 더 잘 어울리게 했다.

발표 당일 출시된 JDK 26에 대해 Johansson은 "미래를 위해 만들어진 훌륭한 컬렉터"라고 평가한다. 앞으로 다룰 아이디어도 여럿 줄 서 있다.

![ZGC 타임라인: JDK 11 실험 기능, JDK 17 프로덕션, JDK 21 세대별 ZGC, JDK 26 미래 대비](../slides/27_Of0fvtIRwzY/17m40s.jpg)

## 현재의 목표와 성능 개요 [18:05]

현재 ZGC의 목표는 초기 목표를 다듬은 것이다.

- **Low latency**: pause time 1ms 미만
- **Scalability**: TB 크기 힙 처리
- **Auto-tuning**: 최소한의 설정

![ZGC의 현재 목표: 1ms 미만 pause, TB 힙, 최소 설정의 auto-tuning](../slides/27_Of0fvtIRwzY/18m05s.jpg)

low latency는 모든 항목을 충족했다고 본다. pause는 애플리케이션 스레드와 GC 스레드가 현재 단계(liveness 정보를 모으는 중인지, 객체를 옮기는 중인지)에 합의하기 위한 동기화 목적으로만 존재한다. scalability도 세대별 ZGC 덕분에 테라바이트 힙부터 수백 MB 힙까지 잘 동작한다. auto-tuning은 대부분 충족했지만, 아직 사용자에게 힙 크기를 지정하라고 한다. 이게 쉬워 보이지만 최적의 힙 크기를 정하는 일은 생각보다 어렵고 많은 정보가 필요하다. 이 문제는 발표 후반에 다시 다룬다.

### 낮은 동시성 오버헤드와 colored pointers [19:30]

ZGC가 좋은 성능을 내느냐는 질문에 대한 발표자의 답은 "그렇다"이다. 특히 low latency 워크로드와 짧은 응답 시간이 중요한 애플리케이션에 탁월하다. G1과 달리 ZGC의 pause는 더 이상 체감되지 않고, liveness 판단, 객체 이동, 메모리 해제 등 GC와 관련된 모든 작업을 애플리케이션과 동시에 수행한다.

앞서 concurrent GC 작업이 throughput을 떨어뜨릴 수 있다고 했는데, 그건 사실이다. 그래서 동시성 오버헤드를 낮추려고 많이 노력한다. 다만 실제로는 시스템 CPU를 100% 쓰지 않는 경우가 많다. CPU 사용률이 아주 높으면 latency가 예측 불가능해지기 때문이다. 이런 환경에서는 concurrent 작업에 CPU를 조금 더 쓰는 것이 throughput에 큰 영향을 주지 않을 수 있다. 슬라이드 "Low concurrency overhead"의 항목은 다음과 같다.

- 메모리를 가능한 한 빨리 반환한다: allocation stall 회피, 힙 오버헤드 감소
- CPU 오버헤드를 최소화한다: 효율적인 barrier, 효율적인 알고리즘
- **Colored pointers**: 객체 포인터 안의 메타데이터 비트

colored pointers는 이 목표들을 달성하는 핵심 기능이다. 예를 들어 ZGC는 객체가 새 위치로 복사되는 즉시 원래 메모리를 재사용할 수 있다. 옛 위치를 가리키는 모든 포인터에는 "이 객체는 이동했으니 포인터를 갱신해야 한다"는 메타데이터 비트가 붙어 있기 때문이다. OpenJDK에서 이는 ZGC만의 특성이다. 다른 GC는 옛 객체를 가리키는 모든 포인터를 먼저 갱신해야 그 메모리를 재사용할 수 있다. 세부 사항은 동료 Erik Österlund의 발표(Java YouTube 채널)를 참고하라고 안내한다.

### Pause time의 변화 [22:25]

JDK 11의 pause를 기준으로 JDK 17, 21, 25를 같은 스케일로 놓으면 막대가 거의 보이지 않는다. 확대해 보면 JDK 17과 21(둘 다 non-generational 모드)도 수백 마이크로초 수준의 인상적인 pause를 보이고, JDK 25의 세대별 ZGC는 최악의 latency가 더 짧다.

![ZGC pause time 개선: JDK 11 대비 JDK 17/21/25는 1ms 축에서 바닥 수준](../slides/27_Of0fvtIRwzY/22m45s.jpg)

다만 pause가 이 정도로 짧아지면 더 줄이는 것은 그다지 중요하지 않다. 비율로 보면 최악의 pause가 꽤 줄었지만, 이미 애플리케이션 응답 시간에 영향을 주지 않을 만큼 짧기 때문이다.

## G1과의 비교: SPECjbb2015 compliant mode [23:30]

GC 비교는 방법에 따라 한쪽에 유리해지기 쉬워서 늘 까다롭다. 여기서는 SPECjbb2015 compliant mode를 쓰며, 두 가지 점수를 본다.

- **Throughput score**: 주어진 GC로 시스템에 밀어 넣을 수 있는 최대 트랜잭션 수
- **Latency score**: 엄밀히는 throughput이지만 latency 제약이 붙는다. 여러 SLA에 대해 P99 응답 시간을 유지하면서 얼마나 처리할 수 있는지를 본다. GC pause가 이 점수에 큰 영향을 주므로 GC 관점에서 가장 흥미로운 지표다.

throughput 점수는 GC 개선뿐 아니라 Java 플랫폼 전체의 개선을 반영한다. 또한 한쪽에 유리하지 않도록 여러 힙 크기로 측정한다. 작은 힙은 G1에, 큰 힙은 ZGC에 유리할 가능성이 높다.

### Throughput 점수 [25:20]

먼저 ZGC만 놓고 JDK 11(실험 버전)을 100%로 잡았다(차트 판독치).
- JDK 17: 약 145%. throughput이 크게 향상
- JDK 21(기본 설정, 즉 non-generational): 약 145%. 큰 변화 없음
- JDK 25: 약 190%. 가장 큰 향상. JIT 등 플랫폼 전반의 개선도 반영된 결과다.
- JDK 21에서 `-XX:+ZGenerational`을 켜면 GC만의 개선 효과로 점수가 오르는 것도 확인할 수 있다.

대부분의 경우 최고 성능은 가능한 최신 릴리스에서 나온다.

다음은 JDK 25에서 G1 8GB 힙을 기준(100%)으로 한 비교다. 차트에서 읽은 대략적인 값은 아래와 같다.

| 힙 크기 | G1 | ZGC |
|---|---|---|
| 8 GB | 100% | 약 57% |
| 16 GB | 약 113% | 약 85% |
| 31 GB | 약 119% | 약 102% |
| 64 GB | 약 120% | 약 106% |

![JDK 25 SPECjbb2015 throughput 점수 비교: 힙 크기별 G1과 ZGC](../slides/27_Of0fvtIRwzY/28m10s.jpg)

- **G1**: 16GB에서 약간 개선, 31GB에서 더 개선, 64GB에서는 거의 개선 없음
- **ZGC**: 8GB에서는 인상적이지 않다. ZGC는 최고 throughput을 노린 컬렉터가 아니고, 8GB 힙의 이 벤치마크는 concurrent GC에게 꽤 가혹한 조건이다. 16GB에서 크게 오르고, 31GB에서는 꽤 좋은 성능을 내며, 64GB에서도 소폭 상승한다.

31GB라는 숫자에는 이유가 있다. G1은 **compressed object pointers(compressed oops)** 를 사용해 객체를 더 작게 만들고, 한 번의 GC에 더 많은 객체를 담을 수 있다. G1 같은 stop-the-world 컬렉터에게는 GC 횟수를 줄이고 각 GC를 짧게 하는 것이 매우 중요하다. 단점은 32GB 바로 아래까지만 쓸 수 있다는 것이다(슬라이드 각주: "Using 31 GB instead of 32 GB to allow G1 to use compressed object pointers"). 그래서 64GB로 가도 G1 점수는 별로 오르지 않는다. ZGC는 compressed oops를 쓰지 않고 colored pointers를 쓰기 때문에 64GB에서도 소폭 개선된다. 그 이상은 시스템의 다른 요소가 점수를 제한한다. 결론적으로 큰 힙에서 throughput 측면의 G1과 ZGC 격차는 크지 않다.

### Latency 점수 [28:30]

ZGC의 latency 점수 추이(JDK 11 = 100%)도 비슷한 패턴이다. 슬라이드 막대로 보면 JDK 17은 약 150%, JDK 21은 약 155%, JDK 25는 약 185%다. JDK 17에서 21 사이에는 큰 변화가 없고 JDK 25에서 크게 오른다. latency 점수에서도 세대별 모드를 켜면 향상이 있다.

![ZGC latency 점수 추이: JDK 11 100% 기준, JDK 25 약 185%](../slides/27_Of0fvtIRwzY/28m55s.jpg)

G1(8GB = 100%)과 비교하면 차이가 뚜렷하다. 차트 판독치로 G1은 8GB 100%, 16GB 약 100%, 31GB 약 105%, 64GB 약 110%이고, ZGC는 8GB 약 97%, 16GB 약 131%다(31GB·64GB의 ZGC 막대가 표시된 화면은 프레임에 없다).
- **G1**: 8GB에서 16GB로 가도 개선이 전혀 없고, 31GB와 64GB에서 조금씩 오를 뿐이다. 힙을 키워도 G1의 pause는 짧아지지 않는데, 이 벤치마크에서는 GC pause가 P99 응답 시간에 큰 영향을 준다. 31GB와 64GB에서 점수가 오르는 이유는 pause 사이 간격이 넓어져 pause에 걸리지 않고 처리되는 트랜잭션이 늘기 때문이다.
- **ZGC**: 사실상 pause가 없어서 8GB 힙에서도 G1과 거의 같은 수의 트랜잭션을 좋은 응답 시간으로 처리한다. 16GB부터 ZGC의 진가가 나오고, 힙이 커질수록 격차가 벌어진다. GC 간격을 넓혀 더 많은 CPU를 트랜잭션 처리에 쓸 수 있기 때문이다.

## 앞으로: Automatic Heap Sizing [30:30]

미래 계획 중 이번에 소개하는 것은 automatic heap sizing으로, 설정 필요성을 더 줄이는 작업이다. 슬라이드 내용은 다음과 같다.

- 힙 크기를 지정할 필요를 없앤다
  - 생각보다 훨씬 어렵다
  - 고려할 것이 많다: off-heap 메모리, 다른 프로세스
- 최적의 힙 크기를 휴리스틱으로 찾는다
  - CPU와 메모리 사용량 사이의 좋은 균형
  - 환경 전체의 사용량 고려
- 필요한 설정은 `-XX:+UseZGC` 하나

"메모리 한도를 정하면 되는데 뭐가 어렵냐"고 생각하기 쉽지만 고려할 것이 너무 많다. 애플리케이션이 off-heap 메모리를 쓰는지, 시스템이나 컨테이너에 다른 프로세스가 돌고 있는지, JVM 자체가 쓰는 메모리는 얼마인지(GC 오버헤드뿐 아니라 JIT 컴파일러도 메모리를 쓴다) 따져야 한다. 그래서 사람들은 대개 조금 낮게 잡아 보고, 안 되면 올리거나 내리는 식으로 정한다.

계획은 CPU와 메모리 사용의 균형을 맞추는 최적 크기를 휴리스틱으로 찾는 것이다. 이 개념은 같은 날 Ron Pressler의 발표에서 더 자세히 다뤄졌다고 한다. 환경 전체의 사용량도 고려해서, 다른 것이 함께 돌고 있으면 힙을 줄여야 할 수도 있다. 멀티 컨테이너 시스템의 한 컨테이너일 수도 있기 때문이다. 최종 목표는 ZGC를 쓰는 데 필요한 설정이 "ZGC 켜기" 하나뿐이 되는 것이다.

### 시뮬레이션 설정 [32:25]

데모라기보다는 시뮬레이션으로 scale-out 시나리오를 보여 준다.

- **시나리오**: 여러 SPECjbb2015 인스턴스가 각각 초당 3,000 요청의 fixed load를 처리. 인스턴스 수를 1개에서 4개까지 늘렸다가 다시 줄인다.
- **시스템**: 메모리 32GB, 16 vCPU, 아무 제한도 걸지 않은 단순한 cgroups 컨테이너
- **지표**: JFR로 수집. 힙 크기와 애플리케이션 응답 시간(SPECjbb2015의 P99)

컨테이너에 제한을 걸지 않는 구성은 지금 실무와 다를 수 있다. 지금은 그렇게 하면 제대로 동작하지 않기 때문에 limit과 힙 크기를 지정해야 한다. 팀의 생각은 automatic heap sizing이 제대로 된다면 앞으로는 limit을 걸 필요 없이 시스템 자원을 항상 최대한 활용할 수 있다는 것이다.

### 시뮬레이션 결과 [33:55]

기계와 인스턴스가 도는 모습을 보는 것은 "페인트 마르는 걸 보는 것만큼 재미있어서" 미리 실행해 둔 결과를 재생했다. 화면은 두 개의 차트로 구성된다. 아래 차트는 시스템 전체 사용량(빨간 선이 총 메모리, 초록 선이 CPU 사용률)이고, 위 차트는 인스턴스별 힙 크기(선)와 P99 응답 시간(점, 오른쪽 로그 축)이다.

1. **인스턴스 1개**: 매우 작은 힙에서 시작해 응답 시간을 낮게 유지하려고 빠르게 힙을 키운다. 시스템에 다른 것이 없으니 메모리를 원하는 만큼 쓴다(약 11GB까지).
2. **인스턴스 2개**: 두 번째 인스턴스도 같은 식으로 힙을 빠르게 늘린다. 이때 시스템 메모리 사용량이 높아지면서 두 인스턴스 모두 성장이 완만해진다. CPU와 메모리 사용 관계를 보니 GC에 CPU를 많이 쓰고 있지 않으므로, 더 이상 힙을 늘릴 필요가 없다고 판단하는 것이다.
3. **인스턴스 3개**: 시스템 메모리 사용량이 높아서 세 번째 인스턴스는 앞의 둘처럼 빠르게 힙을 키우지 못한다. 앞의 두 인스턴스는 시스템에 메모리가 많이 필요하다는 것을 감지하고 힙을 줄이기 시작한다. 그 덕분에 세 번째 인스턴스가 힙을 늘려 응답 시간이 다시 좋아진다. 초반에는 세 번째 인스턴스에서 outlier가 보인다. 아래 차트를 보면 메모리가 거의 한계에 도달해 있다.
4. **인스턴스 4개**: 발표자도 프로덕션에서는 권하지 않는, 이 시스템에는 너무 무거운 부하다. 그래도 힙 크기들이 비슷한 값으로 수렴하는 모습을 볼 수 있다. 확대한 시점의 값은 인스턴스 1이 5.6GB/P99 3.80ms, 인스턴스 2가 5.6GB/4.10ms, 인스턴스 3이 4.6GB/56.00ms, 인스턴스 4가 4.9GB/5.50ms, 총 메모리 29GB, CPU 78%였다. P99 응답 시간은 더 이상 좋지 않으므로 이만큼 scale-out하면 안 된다.
5. **축소**: 인스턴스 4가 멈추자 나머지 힙이 조금 커지고 응답 시간이 내려간다. 인스턴스 3이 멈추면 두 인스턴스가 힙을 더 키우고, 마지막에 하나만 남으면 다시 적당하다고 보는 만큼 메모리를 쓴다.

![Automatic heap sizing 시뮬레이션 전체 흐름: 1개에서 4개로 scale-out 후 다시 1개로](../slides/27_Of0fvtIRwzY/37m55s.jpg)

과거에도 이 시스템에서 인스턴스 4개를 돌릴 수는 있었다. 하지만 그러려면 인스턴스마다 힙을 약 5.5~6GB로 지정해야 했다. 4개가 함께 돌 때 쓸 수 있는 크기가 그 정도이기 때문이다. 실제로 automatic heap sizing 없이(아직 릴리스에 포함되지 않았으므로) JDK 26으로 같은 실험을 돌려 보니 시스템 메모리가 부족해졌다. 오늘날에는 limit을 걸어야 하고, 그러면 인스턴스가 하나만 돌 때도 32GB 호스트에서 6GB만 쓰게 되어 비용을 낸 자원을 제대로 쓰지 못한다. automatic heap sizing은 ZGC를 더 쓰기 쉽게 만들고, 비용을 지불한 자원을 더 잘 활용하게 해 줄 것이라고 발표자는 기대한다.

## 핵심 정리 [39:00]

![The key takeaways: Java는 low latency에 적합, 응답 시간이 중요하면 ZGC, 최신 JDK로 업그레이드](../slides/27_Of0fvtIRwzY/39m25s.jpg)

- Java는 low latency 워크로드에 훌륭하다.
- 짧고 결정적인 응답 시간이 중요하다면 ZGC를 써야 한다.
- 애플리케이션에 맞는 가능한 최신 JDK로 업그레이드하라. 최신 릴리스로 올리는 것만으로 많은 성능 향상을 공짜로 얻는다.

## Q&A [39:55]

**Q. SoftMaxHeapSize로 실험해 봤는데 여전히 값을 지정해야 한다. 이것으로 비슷한 효과를 낼 수 있지 않나?**
현재 JDK에도 이 실험을 더 낫게 만들 수 있는 옵션이 있고, SoftMaxHeapSize도 그중 하나다. 다만 발표자는 실험할 때 기본 동작을 보고 싶어서 추가 설정을 하지 않는다. SoftMaxHeapSize는 아무것도 없을 때 더 큰 힙을 쓰게 하는 데 도움이 될 수 있지만, GC는 그 값을 목표로 하고 꼭 필요할 때만 넘는다. 즉 필요하면 넘어서지만 "여유가 있다는 이유만으로" 넘지는 않는다. 부하가 커서 힙이 더 필요한 경우에는 도움이 되지만 메모리를 그만큼 활용하지는 못한다. 그래서 automatic heap sizing의 대체재는 아니라고 답했다.

**Q. G1에도 automatic heap sizing을 만들고 있나? 함께 진행하나?**
협업하고 있다. ZGC가 먼저 출시될 가능성이 높고, 거기서 배운 것을 G1에 적용할 것이다. 차이도 있다. ZGC는 사실상 pause가 없어 힙을 늘리거나 줄일 때 pause에 미치는 영향을 신경 쓸 필요가 없지만, G1은 이를 고려해야 한다. 시스템을 모니터링하는 방식 등은 최대한 공유하고, automatic heap sizing을 켠 G1과 ZGC가 한 시스템에서 함께 잘 돌도록 만들 계획이다.

**Q. concurrent GC 스레드 수도 줄이나?**
시스템의 현재 상태에서 적절하다고 판단하는 만큼의 GC 스레드를 쓴다. concurrent GC 스레드 하나로 충분하면 하나만 쓰고, 메모리 압박이 커서 더 빨리 메모리를 비워야 하면 스레드 수를 늘린다.

**Q. allocation stall은 어떻게 줄이나? 메모리를 애플리케이션에 돌려주는 건가, OS에 돌려주는 건가?**
세대별 수집처럼 GC를 더 효율적으로 해서 메모리를 빨리 비우고 애플리케이션이 쓸 수 있게 돌려주는 것이 allocation stall을 줄이는 방법이다. 여기서 "메모리 반환"은 애플리케이션이 다시 할당할 수 있게 하는 것이지 uncommit이 아니다. automatic heap sizing에서 힙을 줄이는 경우에는 메모리를 uncommit해서 시스템의 다른 프로세스가 물리 메모리를 쓸 수 있게 한다.

**Q. 데모의 CPU 사용률이 75%를 넘지 않는 것처럼 보이는데?**
발표자는 실제로는 75%를 넘었다고 본다. JFR로 측정한 값이라 실시간이 아니라 시점별 샘플이고, 그 시점들의 CPU 사용률은 매우 높았으며 피크는 확실히 75%보다 높았다.

**Q. compressed object pointers와 compressed class pointers는 같은 것인가?**
다른 것이다. 하나는 객체를, 다른 하나는 클래스를 가리키는 포인터를 다룬다. 둘 다 포인터를 32비트에 담는다는 아이디어는 같다.

**Q. latency 비교에서 G1에 pause time 목표를 설정했나?**
설정하지 않았다. pause 목표를 낮췄다면 G1의 latency 점수가 올라갔겠지만 throughput 점수는 아마 떨어졌을 것이다. 완전히 공정한 비교는 어렵고, 이 비교는 기본 설정(out-of-the-box) 비교다.

**Q. 8GB 힙에서 ZGC throughput이 낮은 이유는?**
8GB 힙에서는 ZGC에게 충분한 headroom이 없어서 거의 쉬지 않고 GC를 한다. concurrent GC가 계속 돌면 애플리케이션에 남는 CPU가 줄어 처리할 수 있는 트랜잭션이 줄어든다. 힙이 커지면 GC 빈도가 낮아지고 더 많은 CPU를 애플리케이션이 쓸 수 있어 throughput이 오른다.

**Q. G1과 ZGC는 liveness 분석을 같은 방식으로 하나?**
OpenJDK의 모든 GC는 tracing GC다. 잘 알려진 root 집합에서 출발해 추적하면서 살려 둘 객체를 찾는다. 차이는 ZGC가 이 추적을 항상 concurrent하게 한다는 점이다. G1은 young generation의 추적은 stop-the-world pause 안에서, old generation은 concurrent하게 한다. 이것이 G1이 "mostly concurrent"인 이유다.

**Q. ZGC를 쓰려면 힙이 최소 얼마나 필요한가?**
간단히 답할 수 없다. 사용 사례, 환경, 목표에 따라 다르다. 짧은 응답 시간이 중요한 마이크로서비스라면 보통 CPU를 100%까지 쓰지 않으므로, JDK 25의 세대별 모드라면 수백 MB 힙으로도 ZGC를 돌릴 수 있다. 결국 여러 GC를 직접 시험해 보라는 것이 핵심 답이다.

**Q. 결국 전체 크기보다 headroom의 문제인가?**
ZGC에 대해서는 그렇다. concurrent GC를 제때 끝낼 만큼 힙 여유가 있다면 ZGC는 사실상 모든 워크로드에 쓸 수 있다.

## 정리

- ZGC는 JDK 11 실험 기능에서 출발해 concurrent 클래스 언로딩(JDK 12), concurrent 스레드 스택 스캔(JDK 16), 세대별 수집(JDK 21, `-XX:+ZGenerational`), 세대별 전용화와 AOT object caching 지원(JDK 26)을 거쳐 pause가 동기화 용도로만 남은 1ms 미만 GC가 되었다.
- pause가 수백 마이크로초 수준이 되면 더 줄이는 것보다 throughput과 footprint 같은 동시성 오버헤드가 더 중요해진다. colored pointers 덕분에 객체 복사 직후 메모리를 재사용할 수 있다는 점이 ZGC의 고유한 강점이다.
- SPECjbb2015 기본 설정 비교에서 큰 힙의 throughput은 G1과 큰 차이가 없고, latency 점수는 16GB 이상에서 ZGC가 확실히 앞선다. 8GB처럼 headroom이 부족하면 ZGC의 throughput이 떨어지므로 힙 여유가 관건이다.
- allocation stall이 보이면 힙을 늘리고, 짧은 응답 시간이 중요하면 critical path에서 큰 할당을 피한다.
- 개발 중인 automatic heap sizing은 `-XX:+UseZGC` 하나로 CPU와 메모리의 균형, 시스템 전체 사용량에 맞춰 힙을 자동 조절하는 것이 목표다. 컨테이너 limit 없이도 자원을 최대한 활용하는 방향이다.
- JDK 21을 쓴다면 세대별 모드를 켜고, 가능하면 최신 JDK로 올려 GC와 JIT 개선을 공짜로 얻는다.
