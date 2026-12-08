---
index: 17
id: xr73mR7ii9M
title: "Principles of Memory Management in Java"
title_ko: "Java 메모리 관리의 원리"
speakers: ["Ron Pressler (Oracle)"]
type: talk
category: runtime
tags: ["GC", "Memory Management", "Generational GC", "ZGC", "Heap Sizing", "Xmx", "RAM/CPU Tradeoff"]
tldr: "JDK의 모든 GC가 공유하는 이동식(moving-tracing)·세대별 설계는 heap headroom을 늘려 메모리 관리 CPU 비용을 낮추는 방식이다. 하드웨어는 RAM과 CPU를 코어당 1GB 이상 묶음으로 팔기 때문에, RAM으로 CPU를 아끼는 Java는 낭비가 아니라 오히려 효율적이다."
---

## 개요

Oracle Java Platform Group의 아키텍트 Ron Pressler는 특정 GC의 튜닝 세부가 아니라, JDK에 들어 있는 모든 가비지 컬렉터가 공유하는 설계 동기와 그것이 Java 개발자에게 주는 의미를 다룬다. 발표는 동료 Erik Österlund가 ISMM'25(International Symposium on Memory Management)에서 한 키노트 "Industry GC Insights from OpenJDK"에서 상당 부분을 가져왔고, 메모리 관리 전문가가 아닌 청중에게 그 통찰을 전달하는 것이 목적이다. 핵심 질문은 하나다. "Java는 메모리를 너무 많이 쓰는가?"

구성은 세 부분이다. I. Memory Management(계산에서 메모리의 위치, 기본 용어, 수동 관리와 참조 카운팅), II. Moving-Tracing Collectors(malloc/free 오버헤드 없는 메모리 관리와 세대별 수집), III. The CPU/RAM Tradeoff(하드웨어 가격 구조, 벤치마크 해석의 함정, 실무 조언).

결론은 이렇다. 참조 카운팅과 malloc/free는 footprint를 live set 수준으로 최소화하는 대신 할당률에 비례하는 CPU를 쓴다. Java의 이동식 세대별 컬렉터는 heap headroom을 늘려 그 CPU 비용을 상쇄할 수 있다. 그리고 실제 하드웨어는 코어당 최소 1GB의 RAM을 함께 팔기 때문에, RAM을 써서 CPU를 아끼는 쪽이 비용상 합리적이다. 실무적으로는 Xmx를 반드시 설정하고, 곧 들어올 ZGC의 자동·동적 heap sizing이 이 부담을 덜어 줄 것이다.

## 메모리는 계산의 절반이다 [01:05]

메모리를 파일 디스크립터 같은 여러 자원 중 하나로 보는 시각이 있지만 Pressler는 이를 부정한다. 순수한 계산은 처리(instruction, TIME)와 메모리(SPACE)로 이루어지며 둘은 똑같이 중요하다. 둘이 합쳐 "계산의 시공간(spacetime)"을 이룬다. 오토마타 이론에서 계산 능력의 위계가 메모리를 어떻게 쓸 수 있느냐로만 결정된다는 점, 그리고 슬라이드의 `SPACE ≤ TIME ≤ 2^SPACE` 관계가 이를 보여 준다.

메모리에 데이터를 쓰는 행위는 두 가지 의미를 가진다.

- 그 자체로 처리를 소비한다.
- 가까운 미래에 그 데이터를 다시 읽어 처리하겠다는 기대를 표현한다.

스토리지나 소켓에 쓰는 데이터는 다른 프로그램이 먼 미래에, 혹은 다른 기계에서 읽을 수도 있다. 하지만 메모리에 쓰는 데이터는 곧 우리 프로그램이 처리하려는 것이다. 이 관찰이 뒤에서 RAM과 CPU를 함께 봐야 한다는 주장의 출발점이 된다.

## 처리와 메모리의 추상화 [02:35]

현실의 컴퓨터는 이론 모델과 다르다. CPU는 다른 프로세스와 장치 제어(키보드, 마우스, 화면, 스토리지, 네트워크)에도 쓰이고, 메모리는 유한하며 여러 프로세스와 OS가 나눠 쓴다. 그래서 OS와 언어는 이론에 가까운 추상화를 제공한다.

처리 쪽 추상화는 프로세스·스레드다. OS나 언어 런타임의 스케줄러가 구현하며, 다음처럼 I/O가 섞인 단일 명령어 흐름을 마치 전용 컴퓨터에서 돌리는 것처럼 작성하게 해 준다. 슬라이드는 스케줄러를 "경쟁하는 여러 용도에 제한된 자원을 배분하는 메커니즘"으로 정의한다.

```java
doSomething();
var input = waitForInput();
doSomethingWith(input);
```

메모리 쪽 추상화는 가상 메모리다. 격리된 64비트 주소 공간은 무한하지는 않지만 "초당 5GB를 100년 넘게 할당할 수 있을" 만큼 크다. 주소 매핑은 하드웨어가, 스토리지로의 page in/out은 OS가 담당한다. 그러나 이 추상화는 프로세스 추상화보다 훨씬 많이 샌다 [03:45].

- OS는 보통 전체 주소 공간이 아니라 그보다 낮은 commit limit에서 할당을 막는다.
- 전체 주소 공간을 담을 스토리지(16,000PB)도 없다.
- 설령 있더라도 객체가 주소 공간 전체에 흩어지면 page-in이 너무 느리다.

OS가 더 잘할 수도 없다. 프로그래밍 언어가 메모리를 어떻게 쓰는지, 특히 포인터가 어디 있는지 모르기 때문이다. 그래서 모든 언어의 모든 프로그램은 각자 메모리 관리를 한다.

### 여담: 스택 [05:00]

스택은 스레드당 약 2MB 용량에 live 데이터는 평균 1MB 정도이며 heap에 비해 훨씬 작다(≪ heap). 노트북의 아무 프로그램이나 메모리 사용량과 스레드 수를 비교해 보면 스택의 비중이 작다는 것을 알 수 있다. 그래서 이 발표는 heap만 다룬다. 다만 스택은 나중에 다룰 중요한 간접 효과가 있고, virtual thread는 수가 매우 많을 수 있으므로 이 계산을 바꿀 가능성이 있지만 범위 밖이다.

## 메모리 관리의 기본 용어와 관찰 [06:30]

메모리 관리란 "프로그램이 더 이상 필요로 하지 않는 객체가 차지한 메모리를 회수해 새 객체에 쓰도록, 주소 공간의 작은 일부를 반복해서 재사용하는 것"이다. 이론 모델처럼 단순히 쓰고 읽는 것보다 CPU가 더 든다.

용어는 셋이다.

| 용어 | 정의 |
|---|---|
| Heap Capacity | 프로그램이 RAM에 저장할 수 있는 총 바이트 수. 물리 RAM, OS 설정, Java의 `-Xmx` 같은 프로그램 설정에 좌우된다 |
| Live Set (resident set, residency) | 프로그램이 현재 사용하는, 즉 앞으로 읽을 것으로 기대하는 데이터의 바이트 수 |
| Allocation Rate | 프로그램이 단위 시간당 새 객체에 할당하는 바이트 수 |

live set이 heap capacity보다 크면 out of memory로 프로그램이 멈춘다.

관찰 세 가지가 이어진다 [07:40].

1. 특정 프로그램이 특정 부하에 있을 때 live set과 할당률은 대체로 일정하다. 초당 500 요청을 받는 웹 서버는 늘 비슷한 live set과 할당률을 보인다. 부하를 1,000이나 10 요청으로 바꾸거나 동영상 플레이어 같은 다른 프로그램이면 수치가 완전히 달라진다.
2. CPU를 덜 쓰는 프로그램은 할당에도 CPU가 들기 때문에 할당률이 낮고, 데이터를 더 읽으려면 처리가 더 필요하므로 보통 live set도 작다. 예외는 in-memory cache다. 캐시는 계산적으로 거의 움직이지 않고 I/O를 줄이기 위해 대기할 뿐이다. 이 사례는 뒤에서 다시 다룬다.
3. 어떤 방식으로 관리하든 메모리 관리에 드는 처리량은 할당률에 비례한다. 할당률이 두 배면 heap capacity에 두 배 빨리 다가가므로 회수도 두 배 빨리 해야 한다(2x allocation rate ⇒ 2x memory management work).

## 수동 메모리 관리 [09:05]

C나 Zig 같은 언어의 방식이다. `malloc`은 free list라 불리는 메모리 풀 자료구조에서 적절한 크기의 블록을 찾아 돌려주고, `free`는 블록을 free list로 돌려보낸다. 현대 할당기는 수만 줄에 달하는 정교한 코드로 효율적이지만 공짜는 아니다.

수동 관리는 유연하다(뒤에서 볼 arena가 예다). 하지만 까다롭다. 메모리 스케줄링을 직접 하는 셈이라, 저수준 프로그래밍에서 하드웨어를 직접 통제하고 싶을 때는 유용하지만 무한한 메모리라는 환상을 잃는다. 그 결과 추상화 능력을 잃는다. 한 서브루틴이 메모리를 쓰는 방식을 바꾸면 메모리 관리 세부가 지역적으로 갇히지 않기 때문에 호출자까지 바꿔야 할 수 있다. 또 수동 관리가 곧 효율적 관리라는 뜻도 아니다. 앞의 관찰은 그대로 적용되어 할당률이 두 배가 되면 관리 작업도 두 배가 된다.

## 자동 메모리 관리와 참조 카운팅 [10:50]

자동 메모리 관리의 목표는 "무한한 메모리라는 환상"을 제공하는 것이다. 위키피디아의 메모리 관리 항목과 GC 항목은 용어부터 서로 모순되지만, 1970~80년대 학계는 다음 정의로 정리했다. 객체에 대한 모든 참조(포인터)의 위치를 알고, 어떤 객체에 도달할 참조 경로가 더 이상 없음(unreachable, "dead")을 자동으로 판단할 수 있다면, 그 객체는 다시 읽힐 수 없으므로 live set에 속하지 않고 메모리를 회수해도 된다. 이 판단은 컴파일러가 정적으로 할 수도, 런타임에 동적으로 할 수도 있다. 이 도달 가능성 원리를 따르는 자동 메모리 관리를 모두 GC라 부른다. 컬렉터들 사이의 큰 차이는 언제, 어떻게 도달 불가능을 발견하고 회수하는가에 있다.

참조 카운팅은 이를 가장 직접적으로 한다 [12:10].

- 새 객체를 만들 때 `malloc`하고 카운터를 1로 둔다.
- 같은 객체에 새 참조를 만들면 카운터를 올린다.
- 참조를 버리면 카운터를 내린다.
- 카운터가 0이 되면 `free`한다.

슬라이드에 적힌 과제는 순환 참조로 인한 메모리 누수, 그리고 lock-free 자료구조(ABA 문제)다. Swift, CPython, C++, Rust가 이 방식을 쓴다. 참조가 최대 1개인 경우를 위한 별도 구성 요소가 있는 언어도 있다. C++의 `unique_ptr` 대 `shared_ptr`, Rust의 `Box`/`String`/`Vec`/`HashMap` 등 대 `Rc`/`Arc`가 그 예이고, 다른 언어에서는 컴파일러가 사용 패턴을 추론해 카운터를 생략하기도 한다.

### 참조 카운팅의 자원 사용 [13:15]

카운터 갱신 비용(여러 스레드가 참조하면 더 비싸다)은 흥미로운 부분이 아니라 제쳐 둔다. 핵심은 객체가 도달 불가능해지는 즉시 `free`한다는 점이다. 그러면 영구적이지 않은 모든 객체에 대해 malloc과 free를 한 번씩 치른다. 슬라이드의 기호로 쓰면 다음과 같다.

- H: heap 크기(capacity, bytes), L: live set(bytes), A: 할당률(bytes/s), k: 할당+해제의 평균 비용(s/byte)
- 메모리 관리에 쓰는 시간 비율 = kA (+ 카운터 갱신)
- Footprint = L (+ 할당기 오버헤드)

초당 50MB를 할당하면 평균적으로 초당 50MB를 해제해야 한다. footprint는 항상 live set과 같고 이것이 가능한 최저치다. 실제 할당기는 해제한 메모리를 바로 OS에 돌려주지 않을 수 있어 정확하지는 않지만, 이 방식은 무엇보다 footprint에 최적화되어 있다("Optimized for footprint!"). 그 대가로 이 언어들의 메모리 관리 CPU 오버헤드는 꽤 높다. 이 비용은 런타임에 참조를 세느냐 아니냐 때문이 아니라, 죽는 즉시 회수해서 메모리를 최적화하려는 선택 때문이다.

## 이동식(Moving-Tracing) 컬렉터: malloc/free 없는 메모리 관리 [15:10]

할당률이 오르면 CPU 오버헤드도 오른다. 더 잘할 수 있을까? JDK의 모든 GC가 쓰는 다른 접근이 있다. 기본 이동식 GC 알고리즘은 1969년에 발명되었지만, 그 런타임 특성은 1980년대 Princeton의 Andrew Appel이 논문 "Garbage Collection Can Be Faster Than Stack Allocation"(1986, 1987 개정)에서 분석했다. 초록의 요지는 물리 메모리가 도달 가능한 셀 수보다 훨씬 크면 아주 오래되고 단순한 알고리즘이 매우 좋은 결과를 내며, 물리 메모리를 늘리면 셀당 할당·회수 오버헤드를 1 명령어 미만으로 줄일 수 있다는 것이다. Appel은 이렇게 썼다. "프로그래밍 편의를 위해 효율에서 대가를 치러야 하고, 명시적 해제는 고통스럽지만 더 빠른 프로그램을 낳는다고 믿기 쉽다. 하지만 이는 전혀 사실이 아니다."

Pressler는 여기서 "추상화 비용"에 대한 오해도 짚는다 [15:53]. 더 일반적인 메커니즘이 더 특수한 메커니즘보다 비싸다는 말은 한 언어 안에서만 성립한다. C++에서 dynamic dispatch는 static dispatch보다 비싸지만, Java의 dynamic dispatch는 C++의 static dispatch보다 빠른 경우가 많다. 공짜는 아니고 트레이드오프가 다른 곳(Java는 warm-up이 필요함)에 있다. 이동식 GC의 트레이드오프도 속도가 아닌 다른 곳에 있다.

### 알고리즘의 논리적 동작 [16:55]

free list는 없다. 할당은 포인터를 하나 증가(bump)시키는 것뿐이다(여러 스레드의 동기화 같은 구현 세부는 생략한 추상적 설명이다). heap이 차서 소진되기 전에 GC는 수집 사이클을 시작한다.

1. Mark: 스택의 로컬 변수, static field 같은 root에서 출발해 참조를 따라가며 살아 있는 객체를 표시한다.
2. Compact: 살아 있는 객체를 모두 heap 아래쪽으로 옮기고, 그 뒤부터 다시 포인터 증가로 할당을 이어 간다.

![Root(스택, static field)에서 출발해 live 객체를 표시하는 Mark 단계](../slides/17_xr73mR7ii9M/17m40s.jpg)

여기서 바로 알 수 있는 점은 이동식 컬렉터가 "garbage collector라기보다 live set compactor"라는 것이다. free 연산이 아예 없다. GC는 죽은 객체를 해제하지 않는다. compaction하면서 그냥 보지 않을 뿐이다. 이것만으로도 Java의 할당을 다른 언어의 할당처럼 생각하지 말아야 할 이유가 충분하다.

### 비용 모델 [18:30]

슬라이드의 모델은 다음과 같다.

- h: heap headroom, 즉 ≤ H − L (bytes)
- c: 스캔+복사의 평균 비용 (s/byte)
- 한 번의 수집 CPU 비용 = cL (s) (+ 무시할 상수)
- 수집 간격 = h/A (s)
- 메모리 관리에 쓰는 시간 비율 = cL / (h/A) = **cLA / h**
- Footprint = L + h

할당률이 두 배가 되면 CPU 소비도 두 배가 되는 것은 다른 방식과 같지만, 이제 분모가 있다. headroom을 두 배로 늘리면 그 효과를 상쇄할 수 있다. 대신 footprint는 다른 방식보다 상당히 크다. h가 0에 가까우면 진행이 불가능한데, 이 특이점은 할당률을 상수로 둔 단순 모델의 산물이다. 실제로는 메모리 관리에 시간을 많이 쓰면 할당할 시간이 줄어 할당률이 떨어진다.

불만스러운 점은 CPU 비용이 할당률뿐 아니라 live set 크기에도 비례한다는 것이다. 캐시에는 나쁜 소식이다. 객체가 가만히 있기만 해도 메모리 관리 비용이 늘어나기 때문이다.

## 세대별(Generational) 수집 [20:30]

해결책은 세대별 GC다. 1983년 MIT AI Lab에서 처음 기술된 것으로 보이며(슬라이드는 CACM 논문 "A Real-Time Garbage Collector Based on the ..."의 한 단락을 인용한다: "전통적 GC 알고리즘은 수명이 짧은 객체의 저장 비용이 긴 객체만큼 비싸다는 결함이 있다… 짧게 사는 객체의 회수라는 특수한 경우를 최적화하면 얻을 것이 많다"), JDK의 모든 GC는 세대별이다.

heap을 두 개의 heap, 즉 young generation과 old generation으로 본다. young을 몇 번 수집하다 보면 여러 사이클을 살아남은 객체가 보인다. 이들을 또 compaction하는 대신 old generation으로 옮긴다(promote). 이는 old generation에서의 할당과 같다. 아주 큰 객체를 빼면 할당은 늘 young에서 하고, 각 세대는 차기 직전에 수집한다.

![Young generation에서 살아남은 객체(주황)를 Old generation으로 promote한 뒤의 모습](../slides/17_xr73mR7ii9M/20m35s.jpg)

함정이 있다. 프로그램이 old 객체를 수정해 young 객체를 가리키게 할 수 있다. 그러면 young을 수집할 때마다 old 전체를 스캔해야 하므로 얻는 게 없다. 그래서 young 수집 시 old generation을 스택이나 static field처럼 root 집합으로 취급하고 싶고, 이를 위해 old 객체의 참조를 수정할 때 무엇을 가리키는지 기록한다. 이것이 barrier다 [21:25]. 참조 카운팅의 bookkeeping과 비슷하지만 old 객체에만 한다. 그래서 GC는 새 객체를 할당할 때보다 old 객체를 수정할 때 더 많은 일을 할 수도 있다.

![Old generation에서 Young generation을 가리키는 참조를 barrier로 기록하는 세대별 이동식 컬렉터](../slides/17_xr73mR7ii9M/22m15s.jpg)

### Weak generational hypothesis [22:35]

세대별 수집이 도움이 되는 이유는 "대부분의 객체는 일찍 죽는다"는 weak generational hypothesis 때문이다. 경험적 관찰이지만 거의 모든 프로그램에서 성립한다고 확인되었다. (참고로 "strong generational hypothesis"는 객체가 오래될수록 계속 살 가능성이 높다는 것이다.)

| | Young | Old |
|---|---|---|
| Allocation Rate (A) | High | Low |
| Live set (L) | Low | High |

young의 live set은 작다. 대부분 객체가 young에서 시작하고 살아남은 것은 old로 빠지기 때문이다. old의 할당률은 낮다. old의 할당률은 곧 promotion rate인데, 대부분 객체가 promote되기 전에 죽기 때문이다.

### 세대별 컬렉터의 CPU 비용 [23:25]

비용을 두 heap(young 첨자 y, old 첨자 o)으로 나눠 다시 계산한다.

```text
CPU 중 메모리 관리 비율 = (c_y·L_y·A_y)/h_y + (c_o·L_o·A_o)/h_o   (+ barriers)
                       = (ε_y·A)/h_y + (ε_o·L)/h_o              (+ barriers)

L_y — promotion rate에 의존, LOW   →  ε_y = c_y·L_y
L_o — 곧 live set
A_o — promotion rate에 의존, LOW   →  ε_o = c_o·A_o
```

작은 항을 ε로 치환하면 live set과 할당률의 기여가 곱셈이 아니라 덧셈으로 바뀐다. 다른 언어의 메모리 관리 오버헤드를 줄이는 데 필요한 것이 바로 이것이다.

![세대별 이동식 컬렉터의 CPU 비용 식과 headroom 해석](../slides/17_xr73mR7ii9M/23m50s.jpg)

- h_y는 할당률에 의존하고 크다(LARGE).
- h_o는 promotion rate와 live set에 의존하고 작다(SMALL).
- h = h_y + h_o

즉 필요한 headroom은 live set과 대체로 무관하고 주로 할당률에 달려 있다. 할당률이 두 배가 되면 CPU 오버헤드도 두 배가 되지만 headroom을 두 배로 해서 상쇄할 수 있다. 반면 캐시를 늘리려고 live set을 두 배로 할 때는 headroom을 두 배로 할 필요 없이 실제 증가분보다 조금만 더 늘리면 된다. footprint를 줄이고 싶으면 h를 낮추고 CPU를 더 쓰며, CPU를 덜 쓰고 빨리 달리고 싶으면 h를 높인다.

### JDK 컬렉터들의 차이 [24:50]

모든 JDK 컬렉터가 이 이동식·세대별 알고리즘을 구현하지만 세부는 크게 다르다.

| 컬렉터 | Mark | Compact |
|---|---|---|
| Serial / Parallel | STW | STW |
| G1 | Concurrent | STW |
| ZGC / Shenandoah | Concurrent | Concurrent |

G1과 ZGC는 heap을 여러 region으로 나누고 각 region은 young 또는 old가 될 수 있으며, 메모리 회수에 도움이 된다고 판단되는 region을 수집한다. 이런 차이는 footprint, 처리량, 지연 시간 중 무엇을 원하느냐에 따라 매우 중요하지만 이 발표의 초점은 공통 원리다.

### 왜 Java는 세대별 이동식 컬렉터를 쓰는가 [25:20]

슬라이드의 문장 두 개가 요약이다. "쓰레기를 CPU 연료로 바꾼다." "RAM 칩이 하드웨어 가속기가 된다." 즉시 회수하지 않고 heap에 쌓아 두는 죽은 객체가 메모리 관리 CPU 오버헤드를 줄여 준다. Pressler는 "GPU를 써서 빨라진 프로그램은 영리하다는 말을 듣는데, RAM 칩을 써서 빨라진 프로그램은 bloated라는 말을 듣는다"고 꼬집는다.

저수준 언어에서도 쓰레기를 잠시 쌓아 두는 arena라는 효율적 기법으로 오버헤드를 줄일 수 있다. 다만 C++, Rust, 심지어 C도 이를 쉽게 만들어 주지 않고 Zig는 쉽게 해 준다.

정리 슬라이드 [26:15]:

- live set을 키울 때(예: RAM으로 캐시를 키울 때): headroom은 조금만 늘리거나, CPU보다 I/O 감소가 중요하면 아예 늘리지 않아도 된다. 예컨대 live set을 200MB 늘리려면 heap은 210MB, CPU를 조금 더 써도 된다면 200MB만 늘리면 된다.
- 코어를 늘릴 때(처리량 증가 ⇒ 할당률 증가): headroom을 크게 늘려야 한다.

## RAM/CPU 트레이드오프: 기본 직관 [26:50]

"Java는 빠르지만 자원을 많이 먹는다"는 말은 사실상 RAM을 많이 먹는다는 뜻이다. 그러나 메모리와 처리는 맞물려 있고, 이동식 컬렉터는 둘을 서로 바꿀 수 있게 해 준다. 따라서 각 자원을 따로 떼어 생각하면 안 된다.

직관은 극단에서 얻는다.

- CPU를 0% 쓰는 프로그램은 RAM을 얼마나 쓸 수 있나? 0이다. RAM에 쓰고 읽는 데 CPU가 필요하기 때문이다.
- CPU를 100% 쓰는 프로그램은 RAM을 얼마나 써야 하나? 1GB의 여유 RAM이 있고, 둘 다 CPU를 100% 쓰며 같은 시간에 끝나는 프로그램 A(footprint 80MB)와 B(800MB)가 있다. 어느 쪽이 더 효율적(=더 싸다)인가?

답은 "둘 다 같다"이다 [28:40]. 1GB에 돈을 냈고, 한 프로그램이 CPU를 전부 쓰는 동안 다른 어떤 프로그램도 그 RAM을 쓸 수 없다. 80MB를 쓰든 800MB를 쓰든 1GB 전체가 "점유(captured)"된다. RAM은 1%만 쓰고 CPU는 100% 쓴다고 상을 주지 않는다. 그런데 800MB 프로그램이 5% 더 빨리 끝난다면? 1GB를 더 짧게 점유하므로 그쪽이 더 효율적이다. CPU는 5% 덜 쓰고 RAM은 10배 쓰는데도 그렇다. 이동식 컬렉터처럼 RAM으로 CPU를 아낄 수 있을 때 RAM 절약은 오히려 손해가 될 수 있다.

모든 프로그램이 RAM과 CPU를 같은 비율로 써야 한다는 말은 아니다. 비율은 프로그램의 성격에 달렸다. 그러나 한 프로그램에 대해서는, CPU를 덜 쓰면 할당률이 낮아져 이동식 컬렉터가 headroom을 덜 필요로 하고, 부하를 늘리면 CPU가 더 필요하니 RAM을 더 써서 CPU를 아끼는 게 이득이다.

## 하드웨어는 RAM과 CPU를 묶어서 판다 [29:45]

RAM과 CPU의 관계는 프로그램의 수요 측면뿐 아니라 하드웨어의 공급 측면에도 존재한다. 슬라이드에 나열된 사례는 다음과 같다.

| 구분 | 기기·인스턴스 | 코어당 RAM |
|---|---|---|
| Laptop | MacBook Pro / Air 16–24GB | 1.6–2.4 GB/core |
| Smartphone | iPhone 8GB | 1 GB/core |
| Smartphone | Samsung Galaxy S25 12–16GB | 1.5–2 GB/core |
| Minimal device | Raspberry Pi 5 2–16GB | 0.5–4 GB/core |
| Minimal device | Apple Watch S8 1GB | 0.5 GB/core |
| Oracle Cloud | AMD / Intel / Ampere ARM | 최소 1 GB/core |
| Amazon | AMD 최소 1, Intel 최소 2, Graviton 4 ARM 최소 2 | GB/core |
| Google Cloud | AMD 최소 1.5, Intel 최소 2, Axion ARM 최소 1 | GB/core |
| Kubernetes | 최소 Oracle OKE pod: 0.5GB, 0.125 core | 4 GB/core |
| Kubernetes | 최소 AWS Fargate pod: 0.5GB, 0.25 core | 2 GB/core |

코어당 1GB 미만은 아주 작은 기기뿐이고, 그런 기기에서는 계산이 달라질 수 있다. 가장 작은 Kubernetes pod도 코어 비율로 보면 코어당 1GB 이상을 준다(코어 일부를 주면 RAM도 그 비율만큼 준다). 클라우드의 micro·nano 인스턴스는 코어당 1GB 미만이지만 burstable이거나 저처리량용이라 실제로 무엇을 받는지 불분명하다. 위 수치는 메모리가 가장 적은 compute intensive 셰이프 기준이며, general purpose는 최소 2GB/core, memory intensive는 최소 4GB/core다.

왜 이렇게 코어당 메모리가 많을까? 하드웨어 비용이 그렇게 나뉘기 때문이다 [31:25]. OCI 표준 compute의 최소 메모리 셰이프(1GB/core)에서 비용을 보면, 1코어 가격이 대부분이고 1GB 메모리 가격은 작은 비중이다.

![OCI 표준 compute에서 1코어 대 1GB 메모리 비용 비율](../slides/17_xr73mR7ii9M/31m25s.jpg)

RAM을 50% 줄여도 돈은 별로 아끼지 못한다. 반대로 요즘 RAM 가격으로도, RAM을 더 써서 CPU를 조금이라도 줄일 수 있다면 그럴 가치가 있다. 베어메탈이든 VM이든 컨테이너든 "컴퓨터라고 부를 만한" 기계는 코어당 최소 1GB를 준다. 슬라이드는 이를 "1 GB/core: 합리적인 컴퓨터의 최소 메모리 스케일링"으로 정리한다.

## 벤치마크가 보여 주는 착시 [31:55]

이 지점에서 자원 소비 비교가 실제 비용과 동떨어진다. CPU를 100% 가까이 쓰는 벤치마크가 있고 live set이 149MB라고 하자. C++ 같은 언어는 RAM 사용이 live set과 같다. Java와 비교하려고 heap을 2배로 시작했더니 느려서 4배, 6배로 늘려 보고, 6배쯤에서 괜찮은 성능이 나오면 "세상에, RAM을 이렇게 많이 먹네"라고 말하고 heap 늘리기를 멈춘다.

![벤치마크 관점: live set 149MB에 heap을 2x, 4x, 6x로 늘리면 쓰레기(주황)가 커 보인다](../slides/17_xr73mR7ii9M/32m15s.jpg)

그러나 실제로 산 것(16코어, 16GB RAM)의 관점에서 다시 그리면 그림이 바뀐다.

![배포 관점: 16코어·16GB 머신에서 사용된 메모리 비율은 6x Min Heap에서도 수 퍼센트](../slides/17_xr73mR7ii9M/33m10s.jpg)

C++ 프로그램은 RAM의 약 1%를 쓰면서 기계 거의 전체를 점유하고, "끔찍하게 낭비하는" Java 프로그램은 산 RAM의 5% 정도만 쓴다. heap을 더 주면 얼마나 빨라질지는 아무도 확인하지 않는다. CPU를 그렇게 많이 쓰는 프로그램에 5%는 매우 작은 양이다.

### 코어를 늘리면 GC가 폭발한다? [33:50]

또 흔한 벤치마크 패턴이 있다. 사고 실험으로 live set 149MB, heap 298MB, 코어당 초당 256MB 할당을 두고 스레드와 코어를 1개에서 256개로 늘리면, GC 빈도(초당 GC 횟수)가 거의 0에서 220 이상으로 폭증한다. 그리고 "참조 카운팅이나 malloc/free에서는 이런 일이 없다"고 말한다.

![코어 수를 늘리면서 heap을 고정했을 때의 GC 빈도 증가](../slides/17_xr73mR7ii9M/33m50s.jpg)

하지만 이 벤치마크는 설정을 그대로 둔 채 부하만 늘린 게 아니다. 스스로 부하를 생성하는 벤치마크가 스레드를 늘려 더 많은 코어를 쓰게 했으니, 다른 방식들이 필요로 하는 유일한 연료인 CPU도 함께 추가한 셈이다. 이동식 컬렉터는 RAM 연료도 필요하다. 코어 하나를 추가할 때마다 heap을 100MB씩만 늘려도(그 코어와 함께 오는 RAM의 10% 미만) GC 빈도는 초당 약 2.5회 근처에서 완전히 평탄해진다 [34:45]. 메모리 관리 측면에서 다른 방식과 같은 그림이 되면서, CPU 소비는 더 낮출 수 있다.

![코어당 100MB씩 heap을 늘렸을 때 GC 빈도가 평탄해진다](../slides/17_xr73mR7ii9M/34m45s.jpg)

## 벤치마크의 저주 [35:10]

성능 이야기를 하면서 지난 수십 년간 커진 문제 하나를 짚는다. 원인은 소프트웨어에만 있는 게 아니다.

- 사람들은 필요한 숫자가 아니라 가진 숫자를 쓴다.
- 숫자가 견고하더라도 그로부터의 외삽·일반화는 쉽고, 그래서 위험하다.

벤치마크는 실제 애플리케이션보다 CPU를 더 많이, RAM을 더 적게 쓰고, I/O와 처리의 조합도 특이하다. 직접 작성한 메커니즘을 벤치마크하는 게 아니라면 벤치마크의 효용은 "완전히 무의미한" 수준까지 떨어졌다는 것이 Pressler의 평가다 [35:50]. 벤치마크는 벤치마크라는 특정 프로그램의 숫자를 줄 뿐인데 우리는 우리 애플리케이션을 빠르게 할 방법을 알고 싶어 하고, 외삽은 더 이상 통하지 않는다. 연산 하나에 비용을 매기던 시절은 지났다. 성능은 계속 커지는 맥락에 좌우된다.

- 최적화 컴파일러: 서브루틴이 어떻게 컴파일되는지가 주변 프로그램에 달려 있다.
- CPU: 캐시, branch predictor가 프로그램의 다른 동작에 영향받는다.
- 메모리 할당기·GC도 마찬가지다.

"벤치마크와 당신의 앱은 둘 다 눈송이다." 예로, 할당이 많은 Java 프로그램의 성능을 C++에서 훨씬 작은 footprint와 같은 CPU로 맞췄다고 보여 준 사람이 있었다. 그 마이크로벤치마크는 모두 같은 크기의 객체를 매우 규칙적인 패턴으로, 같은 스레드에서 할당·해제하고 있었다. 그러면 할당기가 같은 메모리를 효율적으로 재사용할 수 있다. 하지만 할당기와 GC의 동작을 알면 이 결과를 실제 프로그램에 외삽할 수 없음을 알 수 있다. 결론은 "외삽하지 말라. 한 프로그램(또는 벤치마크)에서 다른 프로그램으로도, 한 언어에서 다른 언어로도." 성능이 중요하면 자기 프로그램을 프로파일링하라.

## 실제 애플리케이션의 모습 [37:30]

실제로는 두 유형이 있다.

- Low residency 애플리케이션: 기계 크기에 따라 residency가 늘지 않는다(큰 자료구조, 캐시, DB가 없음). 높은 할당률에서 효율적이려면 young generation에 많은 headroom(young bloat)이 필요하고, 그렇게 하면 매우 효율적일 수 있다. 이미 돈을 낸 RAM이라면 더 줘도 된다. 쓰레기를 조금 더 CPU 이득으로 바꾼다고 손해 볼 것은 없다.
- High residency 애플리케이션: 기계 크기에 따라 residency가 커진다(수 GB짜리 자료구조, 캐시, DB). 높은 residency는 대부분 old 객체이고 여기서 세대별 GC가 크게 돕는다. old generation의 할당률이 낮아서 old bloat의 비율(bloat factor)이 낮게 유지된다. 개선 여지는 있지만 오늘날에도 그 세금은 감당할 만하다.

![High residency 애플리케이션: young bloat는 작고, old 영역의 bloat factor는 낮은 할당률 덕에 낮다](../slides/17_xr73mR7ii9M/38m15s.jpg)

"캐시가 정말 유용해서 그 작은 bloat조차 아까울 만큼 메모리를 캐시로 가득 채우고 싶다면?"이라는 질문을 받은 적도 있다. 그 경우 RAM을 CPU 사이클로 바꾸는 메커니즘이 있으니, RAM을 더 사는 것이 어떤 대안보다 싸다는 것이 답이다.

## 그렇게 좋다면 왜 모두가 쓰지 않나 [38:55]

이동식 컬렉터가 대부분의 저수준 언어도 겪는 메모리 관리 오버헤드를 줄여 준다면 왜 모두가 쓰지 않을까. 이유는 여럿이다.

- footprint를 무엇보다 중시한다면 참조 카운팅·수동 관리를 이기기 어렵다.
- FFI 설계에 영향을 준다. 가리키는 객체가 움직일 수 있으면 C 코드에 포인터를 쉽게 넘길 수 없다. FFI를 아주 단순하게 유지하려는 언어도 있다. 어떤 언어에서 무언가가 덜 효율적인 이유가 FFI 제약 때문일 수 있으니, 이 또한 언어 간 외삽이 위험한 예다.
- 구현이 복잡하다. 좋은 이동식 컬렉터를 만드는 데 10년이 걸릴 수 있어 가장 자원이 많은 언어·런타임(JDK, .NET, V8)만 쓴다. 작은 팀에게도 방법은 있다. 스택에 더 많은 객체를 할당해 할당률을 줄이면 덜 효율적인 메모리 관리로도 버틸 수 있고, 이것이 처음에 말한 스택의 간접 효과이자 Go가 하는 일이다 [40:20]. 다만 그 효과는 생각만큼 크지 않다. Java가 value class를 도입하는 이유도 스택 할당 때문이 아니라 heap에서의 레이아웃 때문이며, 주된 동기는 메모리 관리가 아니다. Go 프로그램은 Java가 10년 전에 겪던 GC 문제를 지금 겪고 있지만, 새 JDK와 새 GC의 Java는 더 이상 그렇지 않다.
- 지연 시간: stop-the-world 정지 없이 높은 처리량을 내는 "pauseless" 이동식 컬렉터는 아주 새롭다. 상용 하드웨어에서 돈 최초의 것은 2010년 Azul의 C4였지만 독점 제품이라 경험한 사람이 적다. 최초의 오픈소스 컬렉터인 Generational ZGC는 2023년 9월 JDK 21에서 나왔다. "ChatGPT보다 어린" 최첨단 기술이다.

## Java 메모리 관리: 실무 조언 [41:50]

정리하면 다음과 같다.

- 할당률이 높으면 heap(`-Xmx`)을 크게 한다. 큰 heap은 사실상 공짜다. 할당률이 높으면 CPU 사용이 늘고, CPU 사용이 늘면 쓰든 안 쓰든 더 많은 RAM이 "점유"되기 때문이다. 다른 방식에서는 이런 보상을 할 수 없다.
- RAM과 CPU는 패키지로 산다. 코어를 늘릴 때 heap도 늘리고, 둘을 따로 생각하지 말고 코어당 RAM으로 생각하라.
- Java의 할당은 다르다. Java에는 malloc/free가 없고, 적어도 JDK에는 객체를 해제한다는 개념 자체가 없다.
- Java가 메모리 관리 엔진의 연료로 RAM을 더 쓰는 것은 CPU와 RAM의 경제학 때문에 오히려 더 효율적이다.
- 실제로 돈 내는 구성에 맞는 heap 크기를 시험하라. 1GB, 2GB, 4GB 같은, 살 수 있는 셰이프로.

### 측정 방법 [43:25]

```java
// Memory management CPU
OperatingSystemMXBean.getProcessCpuTime()
MemoryMXBean.getTotalGcCpuTime()   // JDK 26

// Allocation rate
ThreadMXBean.getThreadAllocatedBytes()
```

JDK 26부터 처음으로 메모리 관리에 쓴 CPU를 JMX로 직접 볼 수 있다. 전체 CPU 사용량과 스레드별 할당량은 예전부터 JMX로 볼 수 있었다. 프로그램 어디서 할당하는지는 JFR로 본다. 슬라이드는 H2 MVStore를 대상으로 한 예시를 보여 준다.

```text
$ jfr view allocation-by-site recording.jfr

                         Allocation by Site
Method                                                        Allocation Pressure
------------------------------------------------------------- -------------------
org.h2.mvstore.Page$NonLeaf.setChild(int, Page)                            22.29%
org.h2.mvstore.CursorPos.traverseDown(Page, Object)                         8.59%
org.h2.mvstore.tx.TransactionMap.<init>(Transaction, MVMap)                 7.55%
org.h2.mvstore.Page.clone()                                                 6.60%
org.h2.mvstore.Page$Leaf.setValue(int, Object)                              5.27%
java.util.HashMap.resize()                                                  3.18%
org.h2.mvstore.RootReference.updateRootPage(Page, long)                     2.80%
java.util.HashMap.newNode(int, Object, Object, HashMap$Node)                2.76%
...
```

### Automatic Dynamic Heap Sizing [44:05]

RAM/CPU 트레이드오프를 정하는 것은 "모든 설정의 어머니"인 `-Xmx`다. heap capacity, 따라서 headroom을 결정한다. 그런데 설정하지 않으면 기계 RAM의 25%가 기본값이 되고, 이는 너무 낮거나 너무 높은 경우가 많아 거의 원하는 값이 아니다. "항상 Xmx를 설정하라."

문제는 이 트레이드오프를 이해하고 heap을 수동으로 정해야 한다는 부담, 그리고 부하가 오르내리면서 할당률이 동적으로 바뀐다는 점이다. 이를 위해 곧 ZGC에 자동·동적 heap sizing을 추가하고 다른 컬렉터에도 뒤이어 넣을 예정이다(슬라이드에는 "JEP ??? - Automatic Heap Sizing for ZGC"로 번호 미정).

- heap 크기를 자동으로 동적 조정한다.
- 할당률, 메모리 관리에 쓴 CPU, 기계의 전체 여유 RAM을 관찰해 애플리케이션의 CPU 사용과 다른 프로세스의 RAM 사용에 반응한다. 같은 기계의 다른 프로그램에도 더 친화적이 된다.
- CPU를 더 쓰고 RAM을 덜 쓸지, 그 반대일지를 직접 밝힐 수 있는 추가 knob을 제공한다.

이것이 들어오면 Xmx를 더 이상 지정하지 않아도 된다.

## 정리

- JDK의 모든 GC는 이동식·세대별이다. 할당은 포인터 증가이고 free는 없다. GC는 쓰레기 수집기라기보다 live set compactor이므로 Java의 할당 비용을 malloc/free 언어의 감각으로 판단하면 안 된다.
- 메모리 관리 CPU 비용은 어떤 방식이든 할당률에 비례한다. 다만 이동식 컬렉터는 headroom을 늘려 이를 상쇄할 수 있고, 세대별 구조 덕분에 필요한 headroom은 live set이 아니라 주로 할당률에 좌우된다. 캐시를 키울 때는 heap을 조금만, 처리량을 키울 때는 크게 늘린다.
- RAM과 CPU는 코어당 최소 1GB로 묶여 팔리며 비용 대부분은 코어다. CPU를 많이 쓰는 프로그램은 쓰든 안 쓰든 RAM을 점유하므로, RAM을 써서 CPU를 아끼는 쪽이 경제적이다.
- 벤치마크의 "Java는 메모리 낭비" 그림은 산 기계 전체를 기준으로 다시 보면 수 퍼센트에 불과하다. 코어를 늘릴 때 heap도 함께 늘려야 공정한 비교다. 벤치마크에서 외삽하지 말고 자기 애플리케이션을 프로파일링하라.
- 항상 `-Xmx`를 설정하고 1GB·2GB·4GB처럼 실제로 사는 셰이프로 시험한다. JDK 26의 `MemoryMXBean.getTotalGcCpuTime()`과 JFR `allocation-by-site`로 GC CPU와 할당률을 측정한다.
- 앞으로 ZGC의 Automatic Heap Sizing이 할당률·GC CPU·여유 RAM을 보고 heap을 동적으로 조절하게 되어 Xmx 수동 설정 부담이 줄어들 예정이다.
