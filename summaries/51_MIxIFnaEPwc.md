---
index: 51
id: MIxIFnaEPwc
title: "How JDK 26 Improves G1's Throughput [AtA] Inside Java Podcast 54"
title_ko: "JDK 26은 G1의 처리량을 어떻게 개선했나 (Inside Java Podcast 54)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Stefan Johansson (Oracle, HotSpot GC 엔지니어)"]
type: podcast
category: runtime
tags: ["G1", "GC", "JDK 26", "JEP 522", "JEP 523", "Write Barrier", "Card Table", "Concurrent Refinement"]
tldr: "JDK 26의 JEP 522는 G1 write barrier에 들어 있던 쓰기마다의 세밀한 동기화를, 카드 테이블 두 개를 번갈아 쓰고 교체 시점에만 handshake로 동기화하는 방식으로 바꿔 처리량을 높였다. 이는 G1을 모든 환경의 기본 GC로 만드는 JEP 523의 기반이 된다."
---

## 개요

JavaOne 2026 기간 "Java Next" 라이브 스트림의 한 꼭지로 녹화된 Inside Java Podcast "Ask the Architect" 에피소드다. 진행자 Nicolai Parlog가 Oracle의 HotSpot GC 엔지니어 Stefan Johansson에게 G1 GC의 처리량 문제와 JDK 26에서의 개선을 묻는다. 17분 남짓한 짧은 대담이지만 region, write barrier, concurrent marking, card table, concurrent refinement 같은 G1 내부 구조를 차례로 짚은 뒤에야 JDK 26의 변경점(JEP 522)에 도달하는, 밀도 높은 구성이다.

출발점은 "G1은 Parallel GC보다 처리량이 낮다"는 오래된 비판이다. Stefan은 그 원인을 G1의 write barrier가 Parallel·Serial보다 무겁다는 데서 찾는다. G1은 latency를 통제하려고 concurrent marking과 concurrent refinement를 하는데, 이 때문에 barrier가 더 많은 일을 하고 애플리케이션 스레드와 GC 스레드 사이에 세밀한 메모리 동기화가 필요했다. JDK 26은 card table을 두 개로 늘려 이 동기화를 거의 없앴다. 대담은 G1을 1 CPU·소형 heap 환경까지 포함한 "진정한 기본 GC"로 만들려는 JEP 523 계획으로 마무리된다.

![JavaOne 2026 스튜디오에서 진행된 Nicolai Parlog와 Stefan Johansson의 대담](../slides/51_MIxIFnaEPwc/00m55s.jpg)

## G1이 기본 GC가 된 배경 [00:45]

G1이 기본 GC가 된 것은 JDK 9, 대략 8~9년 전이다. 당시에는 "G1이 정말 기본 GC가 될 만큼 준비됐나"라는 의문이 많았지만, 팀은 G1에 많은 시간을 투자했고 전환이 맞다고 판단했다. 이유는 latency다. G1은 Parallel GC가 피하지 못하는 긴 worst-case pause를 피할 수 있어서, 기본 GC를 G1으로 바꾸면 Java 전체가 latency를 더 의식하는 방향으로 움직인다.

당시 가장 많이 나온 불만은 "G1의 처리량이 Parallel만 못하다"였다. Stefan의 답은 "처리량이 전부는 아니다, latency도 중요하다"였다. GC에는 여러 trade-off가 있지만 가장 큰 축은 throughput 대 latency이고, 대부분의 웹 애플리케이션은 사용자가 5초씩 기다리게 만드는 큰 pause가 없는 쪽에서 더 이득을 본다. 그 뒤로 latency에 대한 관심은 더 커졌고 ZGC 개발로 이어졌다.

Parallel GC가 없어지는 것은 아니다. 처리량이 중요하면 그냥 켜면 된다. 쟁점은 아무 설정도 하지 않았을 때 JVM이 어떻게 동작하느냐다. 그래서 이번 대화의 주제가 "G1 자체의 처리량을 끌어올리는 일"이다. G1 처리량이 낮은 주된 이유는 G1의 write barrier가 Parallel·Serial보다 더 많은 일을 하기 때문이다.

## Barrier란 무엇인가 [02:45]

barrier는 GC가 제대로 동작하도록 heap에 접근할 때마다 GC가 주입하는 효율적인 코드 조각이다.

- heap에서 무언가를 읽으면 load(read) barrier가 실행된다. 특히 concurrent collector에서 쓰인다.
- heap에 무언가를 쓰면 write barrier가 실행된다.

write barrier의 주된 목적은 **old generation에서 young generation으로 가는 참조를 추적해 객체를 잃지 않는 것**이다. 정도의 차이는 있어도 모든 generational GC에 필요하지만, GC마다 하는 일이 다르다.

G1이 worst-case latency를 피할 수 있는 이유는 old generation을 **concurrent marking**하기 때문이다. 이를 올바르게 수행하려면 write barrier에 추가 코드가 필요한데, 이것이 **pre-barrier**다. Parallel과 Serial에는 pre-barrier가 아예 없고 post write barrier만 있다. 대담에서는 시간 관계상 pre-barrier(concurrent marking 쪽) 이야기는 다루지 않는다.

## 왜 card marking이 필요한가 [04:10]

Nicolai가 구체적인 예를 요청하자 Stefan은 이렇게 설명한다. old generation에 있는 객체의 필드를 갱신하면, 새로 쓴 값이 young generation의 객체를 가리킬 수 있다. 그리고 그 참조가 young 객체를 살려 두는 유일한 참조일 수 있다. 즉 이 old 객체의 필드가 사실상 GC root 역할을 한다. 따라서 GC pause 동안 "이 메모리가 young generation을 가리키는지 보고, 가리키면 그 객체를 살려 두라"고 GC에 알려야 한다.

이를 위해 **card marking**을 한다.

- **card table**은 heap의 일정 크기(보통 512바이트, 설정에 따라 다를 수 있음)당 1바이트를 대응시킨 자료구조다. heap을 512바이트 단위 "card"로 나눈 오버레이라고 보면 된다. region은 여러 card로 구성되고, 그래서 이름이 card table이다.
- 필드에 참조를 쓰면 해당 512바이트 card를 표시(mark)한다. "이 구간에서 객체 참조가 갱신됐으니 young generation을 가리키는 참조가 있는지 살펴보라"는 뜻이다.
- GC 시점에는 card table에서 표시된 곳만 골라 heap의 그 부분만 스캔한다. card table이 없으면 old generation 전체를 훑어야 하고, 그러면 GC pause가 너무 길어진다.

non-generational GC라면 매번 heap 전체를 수집하므로 card marking이 필요 없다. 그때는 thread stack, static field, 클래스 같은 일반적인 root만 보면 된다. generational 수집을 하기 때문에 세대 간 참조를 정확히 다뤄야 하고, 이 card table을 동시성 상황에서도 항상 최신으로 유지하는 것이 write barrier(G1에서는 post-barrier)의 일이다. Parallel·Serial에서는 이것이 write barrier의 전부다.

## G1 barrier가 더 무거운 이유: region 필터와 concurrent refinement [07:15]

card marking만 놓고 봐도 G1과 Parallel은 다르다.

- **region 필터**: Parallel은 card marking만 한다. G1은 region 기반이라 "이 참조가 다른 region을 가리키는가, 같은 region 안인가"를 확인한다. 같은 region 안의 참조라면 그 region은 어차피 수집 시 통째로 스캔하므로 아무것도 할 필요가 없다. 이런 필터들이 barrier를 조금 더 무겁게 만든다.
- **concurrent refinement**: 더 큰 차이는 concurrent refinement다. 표시된 card가 많으면 pause 중에 스캔할 양이 늘어 pause가 길어진다. 이론적으로는 모든 card가 표시될 수도 있다. G1은 latency를 통제하기 위해 애플리케이션과 나란히 도는 concurrent GC 스레드가 card table을 미리 스캔한다.

concurrent refinement의 흐름은 이렇다.

1. write barrier가 card를 표시하면서 refinement 스레드에 "새로 표시된 card가 있다, 확인하라"고 알린다.
2. refinement 스레드가 해당 card를 스캔해 실제로 young generation을 가리키는 참조가 있는지 확인한다.
3. 있으면 나중에 더 효율적으로 스캔할 수 있는 **remembered set**에 넣는다.

이렇게 정보를 단계적으로 모으고 정제하는 작업을 애플리케이션과 동시에 해 두면, 실제 GC pause 때는 출발선이 앞당겨져 할 일이 줄어든다.

## 문제의 핵심: 쓰기마다의 메모리 동기화 [08:20]

문제는 애플리케이션 스레드가 card를 표시하고 GC 스레드가 card를 읽는다는 데 있다. 둘 사이에 동기화가 필요하다. card 하나라도 놓치면 안 된다. GC 스레드가 card를 읽었다고 생각했지만 애플리케이션 스레드의 갱신이 아직 GC 스레드에 보이지 않았다면, 그 참조를 놓치고 객체를 잃어 JVM이 크래시한다.

그래서 지금까지는 write barrier 안에 매우 세밀한(fine-grained) 메모리 동기화가 들어 있었다. Nicolai가 "필드에 쓸 때마다 synchronized 블록이 있는 셈이냐"고 비유하자, Stefan은 synchronized 블록보다는 훨씬 싼 memory barrier 수준이지만 비용이 0은 결코 아니라고 답한다. 이것이 G1 처리량이 낮은 큰 이유이고, G1 barrier의 코드 크기가 커진 이유이기도 하다. JEP 522와 JDK 26 구현의 목표는 이 동기화를 줄여 G1 처리량을 높이는 것이다.

## JDK 26 (JEP 522): 두 개의 card table과 handshake [10:25]

핵심 아이디어는 쓰기마다 하던 세밀한 동기화를 버리고 **더 굵은 단위(coarse-grained)로 동기화**하는 것이다. 이를 위해 card table을 두 개 둔다.

1. 애플리케이션 스레드는 write barrier에서 card를 표시할 때 한쪽 card table에만 쓴다.
2. 어느 시점에 "이 card table이 꽤 찼다, 나중 GC pause에서 시간을 너무 쓰지 않으려면 지금 concurrent refinement를 해야겠다"고 판단하면 두 card table을 **교체(switch)**한다. 비어 있는 다른 테이블과 자리를 바꾸는 것으로, 실제로는 포인터만 갱신한다.
3. concurrent refinement 스레드는 이제 더 이상 비어 있지 않은 이전 테이블을 스캔한다.
4. 애플리케이션 스레드는 그동안 쓰이지 않던 테이블에 새 card를 표시한다.

두 쪽이 서로 다른 card table을 다루므로 쓰기마다의 세밀한 동기화가 필요 없다. 동기화는 테이블을 교체할 때만 하면 되고, 이를 **handshake** 메커니즘으로 처리한다. handshake는 GC pause 없이도 모든 Java 스레드가 계속 진행하기 전에 테이블 교체를 확실히 보게 만드는 방법이다. 이로써 GC 스레드와 애플리케이션 스레드가 일관된 시각을 공유한다.

중간에 Nicolai가 "결국 두 테이블의 비트를 OR 하면 되는 것 아니냐, 어느 쪽에 dirty 표시가 있든 상관없지 않냐"고 묻자, Stefan은 "그렇게 단순하지는 않지만 설명할 시간이 없다"며 넘어간다. 중요한 점은 어느 테이블이든 표시된 card는 반드시 처리돼야 한다는 것이다.

## 메모리 오버헤드 [11:55]

추가 card table은 전형적인 GC native memory 오버헤드다. 그래도 부담은 작다.

| 자료구조 | heap 대비 대략적 크기 |
|---|---|
| card table 1개 (512바이트당 1바이트) | 약 0.2% |
| marking bitmap (비교용) | 약 2.5% (Stefan의 기억 기준 수치) |

게다가 card table을 여러 개 쓰는 구조로 바꾸면서 다른 작은 자료구조를 없앨 수 있었다. 기존에는 write barrier가 refinement 스레드에 새 card를 알릴 때 큐 시스템을 썼는데, 이 큐도 메모리를 차지했다. 그래서 경우에 따라서는 native memory 관점에서 오히려 더 싸다. 정리하면 약간의 footprint를 더 나은 처리량과 맞바꾸는 trade-off이고, 팀은 기꺼이 이 선택을 했다. 사용자는 JDK 26에서 아무 설정 없이 G1 처리량 개선을 얻는다.

## G1을 "진정한 기본"으로: JEP 523 [13:40]

G1은 기본 GC라고 하지만 모든 환경에서 그런 것은 아니다. CPU가 하나뿐이거나 heap이 아주 작은 환경에서는 여전히 Serial GC가 기본으로 선택된다. JDK 9에서 G1으로 전환할 때 이런 소형 구성에서는 G1이 Serial보다 처리량과 native memory 양쪽에서 훨씬 무거웠기 때문이다.

Nicolai가 "Serial도 G1처럼 pause 시간을 줄이려는 GC냐"고 묻자 Stefan은 아니라고 답한다. Serial은 항상 스레드 하나만 쓰고, CPU가 하나뿐인 아주 작은 구성에서는 그게 합리적이다. 이는 오래된 이야기로, Parallel이 기본이던 시절에도 아주 작은 시스템에서는 Serial을 썼다. JDK 9 때 이 규칙을 바꾸지 않은 이유는 소형 시스템에서 G1의 native memory 오버헤드가 컸기 때문이다.

그 뒤 G1의 footprint는 크게 개선됐다. Stefan은 marking bitmap 제거, remembered set 오버헤드 감소 등을 예로 든다. 이제 메모리 쪽은 문제가 아니고, 남은 것은 처리량뿐이었는데 JEP 522가 이를 해결했다. 그래서 **JEP 523**으로 G1을 항상 기본 GC로 만드는 작업을 하고 있다.

- 언제 들어갈지는 아직 정해지지 않았다.
- 전환이 매끄럽도록 G1에 추가 개선이 들어갈 수 있다.
- 소형 환경 같은 틈새에서도 회귀가 없는지 다양한 애플리케이션으로 테스트와 벤치마크를 하고 있다.

## Serial과 Parallel의 미래 [15:40]

Serial과 Parallel은 계속 남는다. 필요하면 언제든 다시 선택할 수 있다. 여러 GC를 유지하는 데는 유지보수 부담이 있어서, 언젠가 이들을 둘 이유가 없다고 판단되면 달라질 수는 있지만 아직 결정된 것은 없다. 다만 이미 선례는 있다. G1과 비슷한 목표(concurrent marking)를 가졌던 CMS(Concurrent Mark Sweep)는 몇 년 전 제거됐다.

## 정리

- G1 처리량이 Parallel보다 낮았던 근본 원인은 write barrier다. G1 barrier에는 concurrent marking용 pre-barrier, region 필터, 그리고 concurrent refinement를 위한 쓰기마다의 메모리 동기화가 들어 있었다.
- JDK 26(JEP 522)은 card table을 두 개 두고 애플리케이션 스레드와 refinement 스레드가 서로 다른 테이블을 쓰게 해, 동기화를 테이블 교체 시점의 handshake 한 번으로 줄였다.
- 추가 비용은 heap의 약 0.2%이고, 알림용 큐가 사라져 경우에 따라 native memory가 오히려 줄어든다. JDK 26으로 올리기만 하면 설정 변경 없이 개선을 얻는다.
- 처리량 때문에 Parallel GC를 쓰고 있다면 JDK 26에서 G1을 다시 측정해 볼 만하다.
- 1 CPU나 작은 heap 컨테이너에서는 지금도 Serial이 기본으로 선택될 수 있다. 실제로 어떤 GC가 쓰이는지 확인하고, G1을 모든 환경의 기본으로 만드는 JEP 523의 진행을 지켜보자.
