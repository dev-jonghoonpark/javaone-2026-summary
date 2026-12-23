---
index: 65
id: bm-x0COi5nc
title: "Training Java: Ahead of Time Updates from Project Leyden"
title_ko: "Java를 훈련시키기: Project Leyden의 Ahead-of-Time 최신 소식"
speakers: ["Dan Heidinga (Oracle)"]
type: talk
category: runtime
tags: ["Project Leyden", "AOT Cache", "Training Run", "JEP 483", "JEP 515", "JEP 514", "AOT Code Compilation", "Class Initialization"]
tldr: "Oracle의 JVM 런타임 아키텍트 Dan Heidinga가 JDK 24의 클래스 로딩·링킹(JEP 483), JDK 25의 method profiling(JEP 515)과 2단계 워크플로(JEP 514)를 정리하고, 다음 목표인 AOT 코드 컴파일이 왜 어려운지를 TrainingData, lukewarm 메서드, AP/A 두 종류의 AOT 코드, 클래스 초기화 문제를 통해 깊이 설명한다. 결론은 분명하다. 복잡성은 JDK 팀이 떠안을 테니, 사용자는 지금 당장 애플리케이션을 training하는 방법에 투자하라는 것이다."
---

## 개요

Oracle Java Platform Group의 JVM 런타임 아키텍트 Dan Heidinga가 Project Leyden의 현재 상태와 내부 동작을 설명한 세션이다. 발표일은 2026년 3월 18일이다. Dan은 JEP 483의 공동 저자이기도 하다. Leyden 소개는 다른 발표에서 여러 번 했으므로 이번에는 짧게 넘기고 "training"이라는 주제로 깊이 들어가겠다고 말하며 시작한다.

흐름은 크게 세 부분이다. 첫째, Leyden이 왜 정적 분석 대신 동적 관찰(training run)을 택했는지, 그리고 JDK 24와 JDK 25에서 실제로 무엇이 들어왔는지를 명령줄과 벤치마크로 정리한다. 둘째, "클래스 로딩도 했고 profile도 했으니 컴파일된 코드만 캐시하면 되지 않느냐"는 질문에 답하기 위해 JIT 컴파일러 내부로 들어간다. profile을 JVM 종료 시점에 긁어 오면 왜 틀린지, JVM이 TrainingData라는 형태로 무엇을 기억하는지, training에서 덜 데워진(lukewarm) 메서드가 프로덕션에서 어떤 문제를 일으키는지, AOT 코드를 왜 AP 코드와 A 코드 두 종류로 나누는지, 클래스 초기화를 그냥 앞당기면 왜 프로그램의 의미가 바뀌는지를 차례로 다룬다. 셋째, 이 복잡성은 JDK 팀의 몫이고 사용자의 몫은 "애플리케이션을 어떻게 training할지"라는 점을 강조한 뒤 Leyden의 다음 과제(AOT 코드 JEP, 캐시 이식성, 사용자 정의 클래스 로더, iterative training)를 소개한다.

핵심 메시지는 마지막 슬라이드 한 장에 담겨 있다. "Invest in training your application today." 지금 training에 투자하면 오늘 바로 startup과 warm-up이 빨라지고, 릴리스마다 Leyden이 개선될 때마다 그 혜택을 공짜로 계속 받는다.

같은 행사에서 Netflix가 canary 배포를 training run으로 쓰는 실제 사례를 발표했고([#38](../talks/38-4kEh8hxAP4U.html)), Inside Java Podcast에서는 John Rose와 Netflix의 Martin Chalupa가 같은 주제를 대담 형식으로 다뤘다([#15](../talks/15-U2j4bKgKr-s.html)). 이 발표는 그 둘 사이에서 "JVM 안쪽에서는 무슨 일이 일어나는가"를 채워 주는 역할을 한다. JIT 컴파일러 자체에 대한 배경은 Roberto Castañeda Lozano의 발표([#14](../talks/14-h45cGYc6xP8.html))가 좋은 짝이다. Dan도 발표 중 여러 번 "앞 세션에서 Roberto가 설명했듯이"라고 언급한다.

## Project Leyden이란: 계산을 critical path 밖으로 [00:06]

Project Leyden의 목표는 슬라이드 한 줄로 요약된다. "Improve the startup time and warmup time of Java applications by shifting computation earlier or later in time." 계산을 더 이른 시점이나 더 늦은 시점으로 옮겨서, 좋은 성능에 도달하기까지의 critical path에서 빼내는 것이다.

왜 Java에서 startup과 warm-up이 문제인가. Dan의 답은 Java가 매우 동적이기 때문이다. 훌륭한 런타임, 생태계, 라이브러리, 기능이 있고 그것들이 모두 동적이다. 동적이라는 것은 그 기능을 쓰는 데 비용이 따른다는 뜻이다. 클래스는 실행 중에 로딩되고 링크되며, 메서드는 인터프리터에서 시작해 profile을 쌓은 뒤에야 JIT 컴파일된다.

### 정적 분석 대신 동적 관찰 [01:13]

startup과 warm-up을 개선하는 방법은 두 가지로 생각해 볼 수 있다. 슬라이드에는 "Static Analysis"와 "Dynamic Observation" 두 단어가 나란히 놓였다.

첫 번째는 정적 분석이다. 실행할 클래스 파일 전체에 비싼 정적 분석을 돌려서 어떤 것들이 서로 대화할지, 어떤 메서드가 어떤 메서드를 호출할지를 정적으로 꽤 신뢰할 만하게 알아내는 방식이다. 문제는 한계가 있다는 점이다. 충분히 복잡한 프로그램은 어떤 정적 분석이든 무력화할 수 있다. Dan은 이것을 Rice의 정리로 설명한다.

두 번째가 Leyden이 택한 길이다. Java는 이미 동적 시스템이고, 그 동적 시스템을 최적화하는 성능 도구에 오랫동안 막대한 투자를 해 왔다. 메서드와 애플리케이션의 뜨거운 부분을 최적화하는 기존 도구를 그대로 활용해서, 같은 분석 도구로 ahead-of-time 최적화를 이끌면 된다. 애플리케이션을 실제로 실행해 보면서 어떤 클래스를 로딩하는지, 어떤 메서드가 컴파일할 가치가 있는지를 발견하고, 그것으로 무엇을 미리 로딩할지 결정한다.

## Training run [02:17]

이 발견 과정을 Leyden에서는 training run이라고 부른다. 애플리케이션의 startup과 warm-up을 관찰 시스템 아래에서 실행해 보고, 실제로 어떤 동작을 하는지를 본다. 그렇게 해서 원래는 런타임에서야 알 수 있었던 것들을 ahead of time에 알아낸다.

![Training Runs 슬라이드: 목적, 무엇이 training인가, 왜 효과가 있나](../slides/65_bm-x0COi5nc/02m40s.jpg)

슬라이드는 세 열로 정리되어 있다.

**Purpose(목적).** startup과 warm-up 코드 경로를 관찰 아래에서 실행한다. 원래라면 런타임 초기에 알게 될 것을 ahead-of-time에 발견한다.

**What Constitutes a Training?(무엇이 training인가).** 가장 좋은 training run은 프로덕션에서 애플리케이션을 관찰하는 것이다. 보통은 통합 테스트 같은 작은 driver 프로그램을 작성해야 하고, 그것을 빌드 시점에 실행한다.

**Why They Work?(왜 효과가 있나).** 동적 컴파일이 효과적인 것과 같은 이유다. 분석이 프로그램이 실제로 하는 일에 의해 구동된다.

Dan의 표현으로는 "애플리케이션의 가장 좋은 대리인은 애플리케이션 자신"이다. 애플리케이션이 무엇을 할지 알고 싶으면 애플리케이션을 실행해서 프로덕션에서 관찰하는 것이 최선이다. 워크플로나 환경 때문에 그게 어렵다면 괜찮다. 차선책은 통합 테스트 같은 작은 driver 프로그램으로 공통 startup·warm-up 경로를 실행하는 것이다. 빌드 중에 돌려도 되고 다른 시점에 돌려도 된다. 중요한 것은 관찰할 수 있도록 그 코드 경로를 실제로 실행하는 것이다.

Dan은 이 방식이 "비합리적일 만큼 효과적(unreasonably effective)"이라고 말한다. HotSpot 자체가 비합리적일 만큼 효과적인 것과 같다. 앞 세션에서 JIT 컴파일러가 가져오는 놀라운 성능 향상을 봤다면 알 것이다. 프로그램이 하는 일을 관찰하고 그에 기반해 최적화하는 것은 Java의 초능력 중 하나다.

## startup과 warm-up의 정의 [03:57]

Dan은 익숙한 성능 그래프를 하나 띄운다. x축은 task 반복 횟수, y축은 task당 시간이다. 처음에는 task 하나에 오래 걸리다가 반복할수록 시간이 줄어 결국 평평한 steady state에 닿는다. 슬라이드에는 곡선의 앞부분, 즉 시간이 급격히 떨어지는 구간에 동그라미가 쳐져 있다. Leyden이 공략하는 영역이다.

정의는 느슨하게 둔다. startup은 첫 번째 유용한 작업 단위를 하는 데까지 걸리는 시간이다. 서버 애플리케이션이라면 첫 요청에 응답할 때까지를 startup으로 볼 수 있다. warm-up은 대략 startup이 끝난 시점부터 steady state 성능에 도달할 때까지다. Dan은 엄밀한 정의는 별로 중요하지 않고, 개선할 때 겨냥할 무언가가 있으면 된다고 말한다.

## JDK 24: JEP 483과 3단계 워크플로 [04:29]

슬라이드에는 JDK 18부터 JDK 29까지 버전이 세로로 나열되고, JDK 24에서 화살표가 JEP 483 카드로 이어진다. Leyden의 첫 ahead-of-time 기능이 JDK 24에 들어왔다.

**JEP 483: Ahead-of-Time Class Loading & Linking.** 저자는 Ioi Lam, Dan Heidinga, John Rose이고, owner는 Ioi Lam, 컴포넌트는 hotspot/runtime, 릴리스는 24다. 리뷰어로 Alex Buckley, Brian Goetz, Mark Reinhold, Vladimir Kozlov가, endorser로 Vladimir Kozlov가 올라 있다. 아이디어는 애플리케이션이 로딩해야 하는 클래스 집합을 미리 로딩하고, 서로 링크해 두고, 그것으로 첫 번째 혜택을 얻는 것이다.

이를 위해 JDK 24는 training run을 관리하는 3단계 워크플로를 도입했다.

```
$ # Training Run
$ java -XX:AOTMode=record -XX:AOTConfiguration=app.aotconf \
       -cp app.jar com.example.App ...

$ # Assembly Phase
$ java -XX:AOTMode=create -XX:AOTConfiguration=app.aotconf \
       -XX:AOTCache=app.aot -cp app.jar

$ # Deployment Run
$ java -XX:AOTCache=app.aot -cp app.jar com.example.App ...
```

**1단계: Training Run.** `-XX:AOTMode=record`로 기록 모드임을 알리고, `-XX:AOTConfiguration`으로 training 중에 관찰한 내용을 어디에 저장할지 지정한다. 이 단계는 애플리케이션을 실제로 실행한다.

**2단계: Assembly Phase.** 애플리케이션을 실행하지 않는다. AOT 캐시를 만들 수 있을 만큼만 JVM을 띄운다. 옵션은 세 개다. `-XX:AOTMode=create`, 앞 단계와 같은 `-XX:AOTConfiguration` 파일, 그리고 써 넣을 AOT 캐시 이름 `-XX:AOTCache=app.aot`다.

**3단계: Deployment Run.** 프로덕션 실행이다. `-XX:AOTCache=app.aot`로 캐시를 지정하면 더 빠른 startup과 warm-up을 얻는다.

성능 그래프에서는 클래스 로딩·링킹을 뜻하는 아이콘(K)이 곡선의 맨 앞에 붙고, 첫 구간이 아래로 눌린다.

### JDK 24 결과 [06:07]

![JDK 24 결과: Helidon, Micronaut, Quarkus, Spring Boot, PetClinic의 정규화 경과 시간](../slides/65_bm-x0COi5nc/06m25s.jpg)

측정은 JDK 24 기준이다. 대표적인 마이크로서비스 프레임워크들의 "getting started" 수준 애플리케이션을 각각 실행하고, AOT 캐시를 쓴 경우를 쓰지 않은 경우에 대해 정규화했다. Dan은 이 그래프가 프레임워크끼리 비교하려는 것이 아니라 AOT 캐시가 주는 개선 폭을 보려는 것이라고 분명히 한다. 수치는 JDK 24 Mainline을 1000으로 놓은 정규화 경과 시간이고 작을수록 좋다. 출처는 openjdk/leyden 저장소의 README다.

| 애플리케이션 | JDK 24 Mainline | JDK 24 AOTCache | Leyden EA AOTCache |
|---|---|---|---|
| Helidon | 1000 | 347 | 255 |
| Micronaut | 1000 | 366 | 321 |
| Quarkus | 1000 | 380 | 284 |
| Spring Boot | 1000 | 382 | 287 |
| Spring Boot PetClinic | 1000 | 586 | 376 |

작은 애플리케이션에서는 개선 폭이 상당하다. 이런 애플리케이션은 startup의 많은 부분이 클래스 로딩과 링킹이기 때문이다. 조금 더 큰 Spring Boot PetClinic에서는 여전히 이득이 있지만 폭이 줄어든다. startup과 warm-up 중 클래스 로딩·링킹이 차지하는 비중이 작기 때문이다. 초록 막대는 Leyden early access 빌드의 결과로, JDK 24 시점의 EA에는 method profile과 컴파일된 코드까지 포함되어 있었다. 앞으로 메인라인에 무엇이 더 들어올 수 있는지를 보여 주는 막대다.

## JDK 25: JEP 515, JEP 514와 2단계 워크플로 [07:14]

![JDK 24와 JDK 25에 들어온 Leyden JEP: 483, 515, 514](../slides/65_bm-x0COi5nc/07m40s.jpg)

JDK 24가 첫 조각을 줬다면 JDK 25는 다음 두 조각을 줬다.

**JEP 515: Ahead-of-Time Method Profiling.** 저자는 Igor Veresov와 John Rose, owner는 John Rose, 컴포넌트는 hotspot/compiler, 릴리스는 25다. (슬라이드의 스냅샷에는 Status가 "Proposed to Target"으로 찍혀 있다.)

**JEP 514: Ahead-of-Time Command-Line Ergonomics.** owner는 John Rose, 컴포넌트는 hotspot/runtime, 릴리스는 25다. 명령줄을 간소화해서 3단계 워크플로를 2단계로 줄였다.

Dan은 JDK 25의 2단계 워크플로가 JDK 24의 3단계 워크플로를 대체하는 것이 아니라고 분명히 한다. 두 워크플로 모두 계속 지원된다. 사람들이 기술을 더 쉽게 쓸 수 있는 방법을 찾으려는 것일 뿐이다. 배포 방식에 따라 3단계가 더 편한 사람도 있고 2단계가 더 편한 사람도 있다.

```
$ # Training Run + Assembly Phase
$ java -XX:AOTCacheOutput=app.aot \
       -cp app.jar com.example.App ...

$ # Deployment Run
$ java -XX:AOTCache=app.aot -cp app.jar com.example.App ...
```

`AOTMode=record`와 `create`를 따로 말하는 대신, JDK에 출력 캐시를 만들고 싶다고만 알리면 된다. `-XX:AOTCacheOutput=app.aot`다. 배포 실행에서는 똑같이 `-XX:AOTCache`를 쓴다.

여기서 Dan은 청중이 떠올릴 법한 생각을 짚는다. "assembly 단계를 없앴구나." 답은 아니다. 없앤 것이 아니라 암묵적으로 만들었다. training run이 끝나고 training을 멈추는 시점에 JVM이 assembly 단계를 수행할 두 번째 JDK 프로세스를 띄운다. 그래서 training과 assembly 사이의 깔끔한 분리는 그대로 유지된다. (Netflix 발표에서 이 "단일 명령이 사실은 JVM 두 개"라는 점이 운영상 함정이 된 이야기가 나온다. [#38](../talks/38-4kEh8hxAP4U.html) 참고.)

JDK 25에서 영속화되는 method profile은 성능 곡선을 더 아래로 누른다. 그래프에서는 profile 아이콘이 4번째 반복 근처에 붙어 두 번째 구간을 낮춘다. 그러나 Dan은 아직 끝나지 않았다고 말한다. ahead-of-time 클래스 로딩은 작업 대상 클래스들의 정체성(identity)이라는 기반을 줬다. 그 위에 profile을 쌓았고, 클래스가 같다는 것을 알기 때문에 그 profile이 유효하다는 것도 안다. 정말 도달하고 싶은 곳은 컴파일된 코드다.

### JDK 25 결과 [09:31]

![JDK 25 결과: 같은 벤치마크를 JDK 25 빌드로 다시 측정](../slides/65_bm-x0COi5nc/09m35s.jpg)

JDK 24 그래프와 같은 구성으로, 이번에는 JDK 25 빌드와 JDK 25의 개선을 적용해 측정했다. 출처는 openjdk/leyden 저장소 premain 브랜치의 README다.

| 애플리케이션 | JDK 25 Mainline | JDK 25 AOTCache | Leyden EA2 AOTCache |
|---|---|---|---|
| Helidon | 1000 | 335 | 278 |
| Micronaut | 1000 | 398 | 351 |
| Quarkus | 1000 | 412 | 367 |
| Spring Boot | 1000 | 334 | 253 |
| Spring Boot PetClinic | 1000 | 554 | 308 |

Dan은 전반적으로 JDK 25 AOT 캐시가 단순한 경우와 조금 더 큰 경우 모두에서 startup과 warm-up을 더 개선했다고 설명한다. Spring Boot는 382에서 334로, PetClinic은 586에서 554로 내려갔다. 다만 표를 나란히 놓고 보면 Micronaut(366→398)와 Quarkus(380→412)는 JDK 24 표보다 숫자가 높다. 각 표는 해당 JDK의 메인라인을 기준으로 정규화한 것이라 두 표의 숫자를 그대로 비교하기는 어렵고, 발표에서도 이 차이를 따로 설명하지는 않았다. Leyden EA2 빌드는 여전히 좋은 결과를 보이고, 메인라인에 더 넣을 것이 남아 있음을 보여 준다.

### Spring Boot에서 본 warm-up 개선 [10:06]

![Spring Boot 4.0.0-M3, Java 25에서 1 CPU 기준 초당 요청 수: Plain vs AOT Cache](../slides/65_bm-x0COi5nc/10m15s.jpg)

JDK 25의 진짜 효과를 보려면 조금 다른 시각이 필요하다. Dan은 동료 Ana-Maria Mihalceanu와 Spring의 Moritz Halbritter가 Jfokus에서 발표한 "Supercharge your JVM performance with Project Leyden and Spring Boot"의 슬라이드를 빌려 왔다. JDK 25에 Spring Boot 4.0.0-M3 빌드를 올린 측정이다. 당시에는 4.0이 정식 출시 전이었다.

그래프는 1 CPU 환경에서 시간에 따른 초당 요청 수다. 파란 선은 평범한 JDK 25로 Spring Boot를 실행한 것이고, 초록 선은 같은 빌드, 같은 테스트에 AOT 캐시를 쓴 것이다. 둘 다 처음에는 약 1000 req/s 근처에서 머물다가 어느 순간 약 3200 req/s로 뛰어오른다. 초록 선은 약간 더 빨리 시작하고, 무엇보다 훨씬 일찍 peak로 올라간다. 그래프상 AOT 캐시는 x축 약 14000 지점에서, plain은 약 19000~20000 지점에서 도약한다.

Dan은 특히 제약된 환경에서 이 차이가 크다고 강조한다. 원래 startup과 warm-up 중에 해야 하는 profiling 작업을 ahead of time으로 옮겨 놨기 때문에, 좋은 컴파일 코드에 더 일찍 들어갈 수 있다. CPU가 하나뿐이면 profiling과 JIT 컴파일이 애플리케이션 작업과 같은 코어를 놓고 경쟁하므로, 그 작업을 덜어 주는 효과가 더 두드러진다.

남은 다음 조각은 코드 자체를 ahead of time에 생성하는 것이다. 성능 곡선 슬라이드에는 세 번째 아이콘, 바이너리 코드 모양이 8번째 반복 근처에 추가되어 곡선을 한 번 더 누른다.

## 간단해 보이는데 왜 아직 안 끝났나 [11:22]

![That seems simple, why aren't you done yet? 클래스, profile, 컴파일 코드 각각의 복잡성](../slides/65_bm-x0COi5nc/11m40s.jpg)

슬라이드 위에서는 간단해 보인다. 클래스를 했고, profile을 했다. 이제 컴파일된 코드만 하면 된다. 왜 아직 끝나지 않았을까. Dan은 각 조각에 상당한 복잡성이 숨어 있다고 답한다. 슬라이드는 세 열이다.

**Preloaded and Prelinked Classes.** 미리 로딩하고 미리 링크한 클래스를 쓰려면 신뢰할 수 있고 결정적인 클래스 로더가 필요하다. 일관된 클래스패스, 즉 같은 jar가 필요하다. 실행마다 사용하는 jar가 바뀌지 않았다는 것을 알아야 올바른 클래스를 줄 수 있다. 또 이 클래스들은 서로 교차 링크되어 있기 때문에 하나의 그룹으로 로딩되어야 한다. 일부만 로딩하고 나머지는 빼는 것은 안 된다. 그 대가로 지금까지의 최적화가 가능해졌다. 링킹, 로딩, constant pool 인덱스 사전 해석, 그리고 어려워 보이는 lambda 표현식의 invokedynamic 사전 해석까지 된다.

**Cached Profile Information.** JDK 25에서 들어온 캐시된 profile은 애플리케이션의 동작을 기록한다. 메서드 호출 횟수, 분기 빈도, 특정 호출 지점에서 만난 클래스 같은 것들이다. 하지만 JVM 종료 직전에 profile을 한 번 긁어 오면 되는 것이 아니다. 컴파일마다 환경과 profile에 대해 서로 다른 시각을 갖고 있기 때문이다. 그러니 profile은 생각보다 더 복잡하다.

**Precompiled code.** 메서드를 미리 컴파일해서 이후 실행에서 생성된 코드를 재사용한다는 아이디어다. 그런데 어떤 컴파일 코드를 쓸 것인가. 앞 세션에서 Roberto가 설명한 tiered compilation을 떠올리면, C1 컴파일을 쓸지 C2 컴파일을 쓸지, C1이라면 어떤 C1 컴파일을 쓸지부터 정해야 한다. profile이 종료 시점에 한 번 긁어 오는 것보다 복잡하다면, 컴파일된 메서드는 더 복잡할 것이다.

## JEP 515 깊이 보기: MDO와 환경에 숨은 정보 [13:33]

컴파일 코드가 어디로 가는지 이해하려면 지금까지 한 것을 조금 더 이해해야 한다. Dan은 JEP 515로 돌아간다.

![Ahead-of-Time Method Profiling Deep Dive: MDO에 담기는 정보와 환경에 암묵적인 정보](../slides/65_bm-x0COi5nc/13m45s.jpg)

JEP 515는 training run의 profile 데이터를 사용해 프로덕션 실행에서 JIT 컴파일을 더 이르게 당긴다. profiling 작업을 프로덕션 실행에서 training run으로 옮겨서, 프로덕션에서는 profile 수집 모드를 빨리 벗어나 고도로 최적화된 JIT 컴파일 코드로 더 일찍 들어간다.

profile은 실행 중에 MethodData Object, 줄여서 MDO에 수집되고 AOT 용도로 영속화할 수 있다. 슬라이드에 나열된 MDO의 내용은 다음과 같다.

- 메서드 호출 횟수
- 루프 횟수
- 호출 지점 타입 profile(receiver 타입 분포). 이 호출 지점에서 receiver 타입을 하나만 봤는지, 여러 개를 봤는지
- 분기 taken/not taken 횟수
- megamorphic dispatch 지점

그런데 JIT가 메서드를 컴파일할 때 쓰는 정보 중에는 MDO에 없고 환경에 암묵적으로 들어 있는 것이 있다. 메서드를 컴파일할 때 질의되는 정보들이다.

**어떤 클래스가 로딩되어 있는가.** 어떤 경로에 필요한 클래스가 하나도 로딩되지 않았다면 그 경로는 꽤 차가운 경로다. 컴파일에 시간을 낭비할 필요가 없다.

**어떤 클래스가 초기화되어 있는가.** 클래스는 로딩됐지만 컴파일 시점까지 아무도 그 클래스와 상호작용하지 않았다면, 그 경로도 컴파일하지 않는 편이 나을 수 있다. 컴파일한다면 상호작용하기 전에 클래스를 초기화해야 한다는 사실을 처리할 보상 코드(compensation code)가 필요하다.

**어떤 메서드가 이미 컴파일되어 있는가.** inline할지 call할지를 결정하는 데 쓰인다. 호출하려는 메서드가 이미 컴파일되어 있다면 다시 컴파일하는 데 시간을 쓰지 않고 그 컴파일된 본문으로 점프하고 싶을 수 있다. 아니라면 inline하고 싶을 수 있다. 시스템 상태에 따라 다른 결정이 내려진다.

**메서드가 어느 tier로 컴파일되었는가(C1/C2).** 컴파일하려는 메서드, 또는 호출하려는 메서드가 C1 컴파일인지 C2 컴파일인지도 결정에 영향을 준다.

## 올바른 profile을 올바른 시점에: TrainingData [15:46]

![Collecting the right profiles at the right time: JIT 컴파일 메서드는 profile과 JVM 상태의 곱](../slides/65_bm-x0COi5nc/15m45s.jpg)

슬라이드의 그림은 profile 아이콘과 JVM 상태 아이콘을 더하면 카메라(스냅샷)를 거쳐 컴파일된 코드가 나온다는 구도다. 핵심 문장은 이것이다. "A JIT compiled method is the product of the current profiles and the state of the JVM." JIT 컴파일된 메서드는 그 시점의 profile과 JVM 상태의 곱이다.

profile 데이터를 JVM 종료 시점까지 모으지 않는다면, 그 데이터는 startup 중이 아니라 종료 시점의 상태를 나타낸다. 어떤 profile이 정확했고 어떤 컴파일을 이끌어야 했는지 알 수 없다. 슬라이드 표현대로 "This is only part of the picture!"다.

종료 시점 profile은 startup 중 JVM 상태를 나타내는 profile보다 startup 최적화에 덜 유용하다. 이유는 세 가지다.

- 로딩되고 초기화된 클래스 집합이 다르다
- 해석된 constant pool 항목 집합이 다르다
- 이미 컴파일된 메서드 집합이 계속 바뀐다

JVM 종료 시점에 profile만 긁어 왔다면 startup과 warm-up 단계에서 세상이 어떻게 생겼는지에 대해 매우 틀린 시각을 갖게 된다. 그리고 startup과 warm-up이야말로 Leyden이 집중해서 최적화하려는 구간이다. 서로 다른 시각은 서로 다른 컴파일 결정으로 이어진다. 그래서 종료 시점에 수집하는 대신, 컴파일하는 그 순간에 profile을 수집해야 한다.

![The JVM remembers TrainingData: KlassTrainingData, MethodTrainingData, CompileTrainingData](../slides/65_bm-x0COi5nc/16m55s.jpg)

정확히는 JVM이 JIT 컴파일러가 사용한 정보를 기억해야 한다. 이를 위해 단순한 profile이 아니라 TrainingData라는 것을 기록한다. 슬라이드에 따르면 JVM은 다음 두 가지를 TrainingData로 기억한다.

- 컴파일 시점의 profile 데이터
- 그 컴파일 동안 JIT 컴파일러가 JVM에 던진 질문들

TrainingData에는 여러 종류가 있어서 서로 다른 정보를 엮어 우리가 신경 쓰는 상태를 정확하게 표현한다. 그림 아래에는 KlassTrainingData, MethodTrainingData, CompileTrainingData라는 세 테이블이 그려져 있다. 컴파일을 이끈 profile에 대한 메서드별 데이터가 있고, JIT 컴파일러가 나머지 환경에 던진 질문에 대한 데이터가 있다.

Dan은 여기서 HotSpot 설계의 장점을 하나 소개한다. HotSpot은 JIT 컴파일러를 나머지 시스템에서 추상화해 두었는데, 그 경계가 CI(Compiler Interface)다. JIT 컴파일러가 런타임에 묻는 질문을 가로채기에 딱 좋은 지점이다. 그 질문과 돌아온 답을 기록해서 TrainingData의 일부로 쓴다. C1이든 C2든 각 컴파일은 고유한 TrainingData를 생성하므로, 프로덕션 실행에서 그 TrainingData를 재생(replay)할 수 있다.

일부 TrainingData에는 추가 제약이 있다. 필요한 클래스 집합이 로딩되고 초기화되기 전에는 쓸모가 없다. C1 컴파일에 대한 TrainingData가 있고 나중에 C2 컴파일에 대한 TrainingData도 있다고 하자. 그 C2 컴파일은 특정 클래스들이 이미 초기화되어 있다는 가정을 깔고 있다. 그 C2 TrainingData를 너무 일찍 쓰면 초기화된 클래스 집합이 맞지 않는다. 슬라이드 표현으로는 "Using it too early just leads to bad compiles or deopts"다.

## 너무 이른 시프트의 비용 [18:03]

![Shifting early is good, but too early not so much: 잘못된 profile과 lukewarm 메서드](../slides/65_bm-x0COi5nc/18m35s.jpg)

일을 앞당기는 것은 좋지만, 너무 앞당기면 비용이 생긴다. Dan은 두 가지 "너무 이름"을 설명한다.

### 잘못된 profile을 너무 일찍 쓰는 경우

잘못된 profile을 너무 일찍 쓰면 성능이 오히려 나빠질 수 있다. 여러 클래스가 초기화되어 있다고 가정하는 코드를 컴파일했는데 실제로는 초기화되어 있지 않다면 선택지는 둘이다. 그 코드를 실행하기 전에 deoptimize하고 빠져나오는 것, 즉 쓸 수 없는 것을 컴파일하는 데 시간을 버린 셈이 되는 경우. 아니면 조금 더 나쁜 코드를 컴파일하는 경우다. 슬라이드는 이렇게 정리한다.

- 필요한 클래스가 아직 초기화되지 않아 덜 효율적인 코드가 나온다
- uncommon trap이 더 많이 발생해 deoptimization과 재컴파일로 이어진다

profile 데이터가 "익기(ripened)" 전, 즉 올바른 클래스 집합이 준비되기 전에 쓰는 것이 첫 번째 비용이다.

### lukewarm 메서드 문제

두 번째 "너무 이름"은 더 미묘하다. MDO와 profile 데이터를 수집할 때, 호출 횟수는 계속 올라갔지만 아직 컴파일되지 않은 메서드들이 있다. training run 동안 컴파일할 가치가 있을 만큼 뜨거워지지 못한 메서드들이다. Dan은 이것을 "lukewarm(미지근한)" 메서드라고 부른다.

이 메서드들의 호출 횟수를 그대로 프로덕션에 가져가면 컴파일 임계값을 넘겨 버릴 수 있다. 인터프리터에서 빨리 벗어나니 좋은 것 아니냐고 생각할 수 있지만 실제로는 좋지 않다. 컴파일 큐가 이런 lukewarm 메서드로 채워지는데, 이 메서드들은 startup과 warm-up peak에 도달하는 데 가치가 낮다. 그 사이 정말 JIT해야 할 메서드들이 큐에서 밀린다. 슬라이드는 이렇게 적는다.

- training 중 컴파일되지 않은 메서드도 호출 횟수는 계속 올라간다
- 이 "lukewarm" 메서드는 training에서는 컴파일되지 않지만, training run의 호출 횟수 때문에 프로덕션에서 더 새로운 메서드들보다 앞서 컴파일될 수 있다
- 프로덕션에서 컴파일 큐가 이 메서드들로 과부하되어 올바른 메서드의 JIT가 늦어진다

해법은 이 횟수를 잘 다루는 것이다. 이 메서드들이 영원히 컴파일되지 못하게 막는 것도 아니고, 나중에 시스템이 바뀌어 중요해지면 컴파일될 수 있도록 균형을 잡아야 한다. 원칙은 슬라이드에 이렇게 적혀 있다. "Start optimizing with our regular policy in production runs where we left off in training." training에서 멈춘 지점부터 프로덕션에서 일반 정책으로 최적화를 이어 간다.

구체적인 예를 들면, training에서 100번 호출된 lukewarm 메서드가 있을 때 프로덕션에서 대략 100번의 호출을 더 보기 전까지는 일반적인 tiered compilation 정책을 적용하지 않는다. 슬라이드 표현으로는 lukewarm 메서드가 프로덕션에서 컴파일 대상이 되기 전에 "training run number of invocations"만큼 기다린다.

Dan은 이것이 profile을 training run에서 프로덕션 실행으로 옮길 때 나타나는 복잡성의 한 예일 뿐이라고 말한다.

## AOT 컴파일 코드: 어느 tier를 쓸 것인가 [20:55]

ahead-of-time 캐시된 profile이 복잡하다면, ahead-of-time 캐시된 메서드도 복잡할 것이다. 코드를 미리 컴파일하는 데는 "그냥 미리 컴파일하면 된다" 이상의 무언가가 있다.

### tiered compilation 복습 [21:29]

![How could performance over time look? Tobias Hartmann의 메서드 생명주기 그림](../slides/65_bm-x0COi5nc/21m20s.jpg)

Dan은 Tobias Hartmann의 2020년 발표 "The Java HotSpot VM – Under The Hood"에서 슬라이드를 빌려 왔다. 메서드의 전형적인 생명주기다. startup 중에는 인터프리터로 실행된다. 결국 C1으로 컴파일되어 성능이 조금 좋아지고, 그동안 profile을 수집한다. 메서드가 충분히 뜨거워지면 C2로 재컴파일된다. 애플리케이션에 어떤 단계 변화(phase change)가 생기면 deoptimize되어 다시 인터프리터로 떨어졌다가 다시 컴파일된다. 슬라이드의 부제처럼 그림은 수렴을 암시하지만 항상 그렇지는 않다.

이 슬라이드의 요점은 JIT 컴파일이 이미 엄청나게 복잡하다는 것이다. 컴파일러니까 어느 정도 복잡한 것은 당연하다. 그런데 실제로는 컴파일러가 두 개이고, 단계 사이를 어떻게 전이할지에 대한 규칙, 정책, 휴리스틱이 잔뜩 있다. 무언가 더 이상 유효하지 않을 때 어떻게 물러나 다시 최적화할지도 정해져 있다.

![Compilation tiers: Interpreter(0)부터 C2(4)까지](../slides/65_bm-x0COi5nc/22m30s.jpg)

tier를 숫자로 정리하면 다음과 같다. 슬라이드 부제는 "Introducing numbers on top of acronyms"다.

| Level | 의미 |
|---|---|
| 0 | Interpreter |
| 1 | C1: no profiling |
| 2 | C1: limited profiling |
| 3 | C1: full profiling |
| 4 | C2 |

모든 메서드가 모든 tier를 거치는 것은 아니다. profiling이 도움이 되지 않는 메서드는 C1 컴파일(tier 1)만 받는다. full profiling을 원하는 메서드라도 컴파일 큐가 너무 가득 차 있으면 tier 2로 강등되어 제한된 profiling만 하다가, 자원과 여유가 생기면 tier 3로 올라간다. 이미 단계 사이에 복잡한 넘겨주기가 많다.

### AP 코드와 A 코드 [23:15]

![AOT compiled code is divided into two sets: AOT Preload code(AP)와 Fully optimized AOT code(A)](../slides/65_bm-x0COi5nc/23m30s.jpg)

그렇다면 AOT 코드는 어느 tier를 써야 할까. 슬라이드 제목은 "Some of them... All of them... None of them?"이다. 답은 AOT 코드를 두 집합으로 나누는 것이다. JIT 컴파일 코드를 tier 1~4로 이야기한다면, AOT 코드에는 두 가지 종류가 있다.

**AOT Preload code(AP).** 미리 로딩하고 링크한 클래스들이 로딩되자마자 바로 쓸 수 있는 코드다. 코드 캐시에 설치되는 순간 실행할 준비가 되어 있다. 그 말은 아직 초기화되지 않은 클래스를 다룰 수 있어야 한다는 뜻이다. 필요한 다른 정보들도 스스로 처리해야 한다. 그래서 완전히 최적화된 코드보다는 조금 덜 효율적이다.

**Fully optimized AOT code(A).** AOT profile을 사용해 최상위 tier 컴파일을 하고, 가능한 최고의 코드를 만든다. 필요한 모든 클래스가 초기화되어 있다고 가정한다. 그래서 클래스 초기화 의존성이 충족된 뒤에야 설치될 수 있다.

어떤 메서드가 어떤 코드를 받는지도 슬라이드에 적혀 있다. training run에서 C2로 컴파일된 가장 뜨거운 메서드는 assembly 단계에서 AP 코드와 A 코드를 모두 받는다. 이 둘이 top tier 코드이고, Dan은 이를 AP4, A4라고 부른다. training에서 C1으로 컴파일된 warm 메서드는 보통 AP 코드만 받는다. 이 경우에는 이미 profile이 있으므로 tier 1, tier 2 수준으로 더 많이 컴파일하는 경향이 있다. 더 많은 profiling이 필요하면 JIT 컴파일러로 재컴파일한다.

### AOT 코드가 최고의 JIT 코드보다 느린 이유 [25:46]

흥미로운 점은 최적화된 AOT 코드도 우리가 줄 수 있는 최고의 C2 코드만큼 빠르지 않을 수 있다는 것이다. JIT 코드는 실행되면서 AOT 코드가 할 수 없는 관찰과 추측(speculation)을 할 수 있다.

큰 이유는 여기서도 클래스 초기화다. JIT 컴파일 코드는 이미 초기화된 final 필드를 보고 "이건 꿰뚫어 볼 수 있다, 어떤 경우에는 신뢰할 수 있다"며 그에 기반해 최적화할 수 있다. trusted 필드에 담긴 객체 정체성을 보고 그것을 통해 최적화할 수도 있다. 또 stable value라고 불리는, 런타임과 JIT 컴파일러 사이의 내부 계약이 있다. 이 값은 한 번만 설정된다는 약속이다. JIT 컴파일러는 한 번 설정되면 계속 그대로라고 믿을 수 있다. AOT 컴파일러는 그럴 수 없다.

슬라이드는 이를 "There is speculation AOT code can't do (yet): object identities, trusted final fields, @Stable variables, some machine particulars"라고 정리한다. 무엇을 신뢰할 수 있는지가 다르고, 그 결과 AOT 코드에서는 보통 약간의 성능 저하가 생긴다.

그래서 top tier AOT 코드조차 JIT로 다시 넘어가 peak 성능까지 끌어올릴 수 있는 새로운 종류의 훅이 필요하다. 슬라이드 표현으로는 "A" 코드에는 JIT 대체 컴파일을 트리거하는 재컴파일 훅이 필요하다. 가장 뜨거운 메서드에 대한 최고의 AOT 코드도 결국에는 새 JIT 코드로 대체되어야 한다.

### AOT와 JIT는 양자택일이 아니다 [27:01]

![JVM execution modes and transitions, as extended by Project Leyden](../slides/65_bm-x0COi5nc/27m15s.jpg)

Dan은 이 슬라이드를 "엔지니어만 사랑할 슬라이드"라고 소개하며 웃음을 끌어낸다. 누가 읽을 거라고 기대하지 않는다고 했지만, 구조는 읽어 볼 만하다. 슬라이드 상단에는 "Heavy lines mark new modes & transitions. Rare T1 states are omitted."라고 적혀 있다. 굵은 선이 Leyden이 새로 추가한 모드와 전이다.

- START에서 출발해 training된 warmer 메서드는 **T4 (AOT) init barriers, uses profile**로 간다. 초기화 장벽을 품은 AP4 코드에 해당한다.
- 의존 클래스가 로딩된 뒤에는 **T4 (AOT) init dependencies, re-opt. as needed, uses profile**로 넘어간다. A4 코드에 해당한다.
- training된 cooler 메서드는 **T2 (C1 AOT) handles inits, limited profiling**으로 간다.
- training되지 않은 메서드는 기본 정책대로 **T0 (interpreter) handles inits, full profiling**에서 시작한다.
- AOT T4 상태에서 deoptimization·reprofiling이 일어나면 T0로 돌아가고, background reoptimization으로 **T4 (JIT) compiled after inits, re-opt. as needed, uses profile**로 갈 수 있다.
- T2 (C1 AOT)는 **T3 (C1 JIT) handles inits, full profiling**으로 이어지고, 거기서 T4 (JIT)로 올라간다. 기존 T2 (C1 JIT)도 그대로 있다.

Dan이 이 슬라이드를 좋아하는 이유는 이것이 AOT 쪽과 JIT 쪽이 따로 있는 구조가 아니라는 점을 아주 분명하게 보여 주기 때문이다. 둘 다 고르는 구조(pick both)다. AOT 코드로 시작해서 JIT 코드로 넘어갈 수도 있고, AOT 코드로 시작해 더 나은 AOT 코드로 넘어간 뒤 JIT 코드로 넘어갈 수도 있다. Leyden은 AOT와 JIT 둘 다의 장점을 취하는 해법이다.

## 클래스 초기화를 그냥 앞당기면 안 되는 이유 [28:09]

여기까지 주의 깊게 들었다면 클래스 초기화 비용이 계속 등장했다는 것을 눈치챘을 것이다. 두 종류의 AOT 코드가 필요한 주된 이유가 클래스 초기화이고, profile에도 클래스 초기화 의존성이 있다. 그렇다면 슬라이드 질문대로 "왜 그냥 모든 클래스를 일찍 초기화하지 않는가?"

답은 프로그램의 의미를 바꾸고 문제를 일으키기가 너무 쉽기 때문이다.

### 예제 1: 캐시된 타임스탬프와 thundering herd [28:45]

![Each initialized class must be treated very carefully! Cached state may be invalidated immediately](../slides/65_bm-x0COi5nc/28m30s.jpg)

```java
class Updater {

  static long lastUpdated = getUpdateTime();

  public static void update() {
    long time = System.currentTimeMillis();
    if (time - lastUpdated < valid_period()) {
      do_update();
      lastUpdated = time;
    }
  }
}
```

아주 단순해 보이는 코드다. 어떤 리소스를 마지막으로 갱신한 시간을 추적하는 updater다. 캐시일 수도 있고 데이터베이스나 엔드포인트에서 가져오는 것일 수도 있다. 무엇이든 상관없다. 이 클래스의 역할은 마지막 갱신 시간을 추적하는 것이다. `update()`를 호출할 때마다 마지막 갱신 시간과 현재 시간의 차이를 유효 기간과 비교하고, 조건에 따라 갱신을 수행한다.

이 클래스를 assembly 단계에서 일찍 초기화했다고 하자. 그러면 `lastUpdated` 필드에 저장되는 시간은 실제 배포 시점에 비해 아주 이른 값이 된다. 배포한 애플리케이션이 초기 유효 데이터를 들고 시작하는 상황을 생각해 보자. AOT 캐시를 써서 수평 확장을 하고, 인스턴스 6개, 10개, 혹은 몇 개든 한꺼번에 뜬다. 모두 캐시된 같은 값을 갖고 있으므로, 처음 데이터를 볼 때 하나같이 "잠깐, 이건 유효하지 않네"라고 판단하고 데이터베이스나 엔드포인트를 두드리러 간다.

이것이 thundering herd 문제다. 무해해 보이는 `long` 값 하나를 캐시했을 뿐인데 애플리케이션의 동작이 바뀌었고, 다른 리소스에 추가 비용을 일으킨다.

그렇다면 다른 리소스와 관련된 것만 캐시하지 않으면 될까. Dan은 더 나쁜 예를 보여 준다.

### 예제 2: 깨지는 불변식 [30:25]

![Invariant: Training runs and deployment runs should produce consistent results](../slides/65_bm-x0COi5nc/31m35s.jpg)

Leyden이 아주 중요하게 여기는 불변식이 있다. AOT 캐시를 쓴다고 프로그램의 의미가 바뀌어서는 안 된다. AOT 캐시를 썼다는 이유만으로 training run과 프로덕션 실행에서 프로그램이 다르게 동작하면 안 된다. 더 빨리 시작하고 더 빨리 warm-up하기를 원하지만, 프로그램의 의미가 달라지는 것은 원하지 않는다.

```java
class A {
  static final String myString
         = StringSetter.get();
}

class B {
  static final String myString
         = StringSetter.get();
}

class StringSetter {
    static final int pick = Random.nextInt(4);

    public static String get() {
      return switch(pick) {
        0 -> "T";
        1 -> "B";
        2 -> "X";
        3 -> "W";
      };
    }
}
```

두 클래스가 우연히 세 번째 클래스에게 문자열을 묻는다. 이 코드에는 불변식이 있다. `A.myString`과 `B.myString`은 항상 같다. 어떤 실행에서든 이 클래스들은 모두 같은 실행 안에서 초기화되므로, 한 실행 안에서 두 값은 같다. 두 번 실행하면 실행마다 문자열이 다를 수 있다. 한 번은 "B"가, 다음 번엔 "W"가 나올 수 있고 그건 괜찮다. 하지만 한 실행 안에서는 값이 일관되어야 한다.

그런데 클래스를 일찍 또는 늦게 초기화하기 시작하면 불변식이 깨진다. 슬라이드에서는 A를 둘러싼 타원 아래에 "W"가, B와 StringSetter를 함께 둘러싼 큰 타원 아래에 "T"가 적혀 있다. 클래스 A를 일찍 초기화하면 A는 "W"를 얻는다. 프로덕션 실행에서 클래스 B와 StringSetter를 초기화하면 이번에는 "T"를 얻는다. 불변식이 깨졌고, 이 코드를 아무리 들여다봐도 불변식이 어떻게 깨질 수 있는지 알 수 없다.

Dan은 청중이 "이건 바보 같은 코드다, 누가 이렇게 짜냐"고 생각할 것을 안다. 답은 "우리 모두 이와 비슷한 코드를 썼다"이다. 외부 상태에 우연히 의존하는 코드 말이다. 다시 조회하지 않으려고 환경 변수를 클래스의 final 필드에 캐시한 적이 있다면, 다른 누군가의 리소스를 가져다 로컬에 캐시한 적이 있다면, 예전에는 같았던 것들이 이제 같지 않을 수 있는 상황을 만든 것이다. 값이 다를 수도 있고 표현이 다를 수도 있다. 프로그램이 원래 의미하던 바를 더 이상 의미하지 않게 되고, 곤란해진다.

클래스 초기화는 매우 강력하고 모두가 의존하고 사랑하는 기능이다. 하지만 그것을 시간상 옮기는 것은 열린 문제로 남아 있다. 슬라이드는 이렇게 말한다. "Shifting Class initialization is still an open question. So far, we've gotten great results without needing to go there." 언젠가 훨씬 통제된 형태로 할 수 있으면 좋겠지만, 지금까지는 거기까지 가지 않고도 훌륭한 결과를 얻었다.

## 좋은 소식: 복잡성은 우리 몫, training은 당신 몫 [33:15]

![The good news: Our job과 Your job](../slides/65_bm-x0COi5nc/33m25s.jpg)

지금까지 method profile의 복잡성, 코드 컴파일의 복잡성, 그것을 ahead of time으로 옮기는 복잡성을 숨 가쁘게 둘러봤다. Dan은 좋은 소식이 있다고 말한다. 지금까지 말한 모든 복잡성은 자신의 문제이고, John과 Vladimir의 문제이고, 팀의 문제라는 것이다. (JEP 슬라이드에 이름이 오른 John Rose와 Vladimir Kozlov를 가리킨다.)

슬라이드 왼쪽 "Our job"은 다음과 같다.

- profile을 수집하고 올바른 시점에 사용하는 것
- 메서드를 미리 컴파일하고 AP, A, JIT 컴파일 코드 사이의 전이를 다루는 것
- AOT 캐시가 무효화되었을 때 이를 감지하고 더 안전한 대안으로 물러나는 것
- 애플리케이션의 startup과 warm-up을 더 빠르게 만드는 것

어떤 컴파일 코드를 만들지, 어떻게 컴파일할지, 어떻게 전이할지, 여러 조각을 어떻게 계속 튜닝할지, 가정 중 하나가 무효화되었을 때 어떻게 안전하게 물러날지는 JDK 팀이 풀어야 한다. 지금까지 릴리스마다 좋은 성능을 내놓고 있으니 꽤 괜찮게 해내고 있는 것 같다고 Dan은 말한다. 여기서 청중의 박수가 나온다.

오른쪽 "Your job"은 다음과 같다.

- 애플리케이션을 training하는 방법을 알아내기: canary 배포, 통합 테스트, 혹은 다른 무엇
- 애플리케이션과 함께 AOT 캐시를 배포하는 방법을 알아내기
- AOT 캐시가 개선될 때마다 계속 혜택을 거두기

여기에도 복잡성이 많다. 배포 파이프라인에서 training run을 어떻게 할 것인가. canary 배포로 애플리케이션을 띄워 training하고, 그 AOT 설정이나 AOT 캐시를 복사해 와서 컨테이너를 갱신하고 다시 배포할 것인가. 어떤 형태의 공유 스토리지를 쓸 것인가. 빌드 시점에 통합 테스트로 training할 것인가. 올바른 하드웨어에서 training하고 있다는 것을 어떻게 보장할 것인가. x86에서 training하고 ARM에 배포할 수는 없고, 반대도 마찬가지다. training을 운영 체계에 넣는 방법을 알아내야 한다.

AOT 캐시를 애플리케이션과 함께 배포하는 방법도 정해야 한다. 애플리케이션의 다른 구성 요소와 마찬가지로 접근 관리에 신경 쓰고 올바른 버전과 함께 배포되도록 해야 한다. 이 일은 사용자 몫이지만, 한 번 해 두면 Leyden이 개선될 때마다 혜택을 받는다. 그래서 가장 좋은 것은 오늘부터 그것을 알아내기 시작하는 것이다.

(Netflix는 정확히 이 "Your job"을 canary 배포로 풀었다. 그 설계와 운영 중 겪은 함정은 [#38](../talks/38-4kEh8hxAP4U.html), canary가 왜 좋은 training인지에 대한 John Rose의 시각은 [#15](../talks/15-U2j4bKgKr-s.html)에서 볼 수 있다.)

## Leyden의 다음 단계 [35:26]

![What's next for Leyden? AOT 코드 JEP, 이식성, 사용자 정의 ClassLoader, iterative training](../slides/65_bm-x0COi5nc/35m45s.jpg)

하지만 그게 전부는 아니다. 파이프라인에는 더 많은 작업이 있다. 슬라이드는 네 가지 항목으로 정리된다.

### Ahead-of-time compiled code JEP 출시 [35:26]

다음으로 가장 큰 일은 당연히 ahead-of-time 컴파일 코드 JEP를 넣는 것이다. 그리고 넣은 뒤에도 할 일이 남는다.

- AOT 코드와 JIT 코드 사이 전이에 대한 정책과 휴리스틱을 계속 튜닝한다. 서로 다른 버전의 AOT 코드 사이, AOT 코드와 JIT 코드 사이 모두다.
- AOT 코드와 JIT 코드 사이에 남은 성능 격차를 찾아서 줄인다.

첫 버전은 "바라건대 곧" 나온다. Dan은 공식 표현은 "준비되면(when it's ready)"이라고 덧붙인다.

### AOT 캐시의 이식성 [36:34]

AOT 코드를 넣은 다음 과제는 AOT 캐시의 이식성이다. AOT 코드는 실행 중인 특정 마이크로아키텍처에 매우 민감하다. JIT 컴파일러는 원래 지금 실행 중인 바로 그 머신을 위해 컴파일하는 것이 전부이고, 다양한 마이크로아키텍처에 걸쳐 이식 가능하게 컴파일하지 않는다. 슬라이드 표현으로는 AOT 컴파일 코드는 오늘날 "native" 설정에 해당하는 것을 대상으로 하고, 더 "portable"한 옵션을 개발해야 한다.

AOT 캐시에 넣는 코드를 더 넓은 마이크로아키텍처에 이식 가능하게 만들어야 한다. 컴파일 대상 범위 안이라면 조금 더 새롭거나 조금 더 오래된 CPU에서도 그 코드를 쓸 수 있어야 한다. 이식 가능한 모드는 캐시된 코드를 더 많은 하드웨어 세대에 적용할 수 있게 해 준다.

이것은 명령어만의 문제가 아니다. 캐시 정렬(cache alignment), 서로 다른 지점에서 저장해야 하는 레지스터, 코드 조각 사이를 드나들 때 쓰는 여러 stub도 있다. 항상 현재 머신에 대한 것이라고 암묵적으로 가정되던 정보가 많다. 이것들을 캐시 안에서 더 넓은 범위에 적용 가능한 형태로 명시해야 한다.

이식성은 컴파일 코드만의 문제도 아니다. 슬라이드에 "Portability is not just code. It's also heap sizes, garbage collectors, etc."라고 적혀 있다.

**GC.** 컴파일 코드를 AOT 캐시에 넣으면 GC barrier도 함께 들어간다. 특정 GC를 위해 컴파일해야 한다는 뜻이고, GC를 바꾸면 필요한 barrier가 달라져서 AOT 코드를 쓸 수 없을 수 있다. 이상적으로는 GC를 바꿔도 캐시를 재사용할 수 있으면 좋다. 그것을 가능하게 하는 작업이 필요하다.

**heap 크기.** heap 크기 때문에 compressed reference 사용 여부가 바뀌거나 compressed reference의 shift 값이 달라지면 컴파일 코드에도 영향을 준다.

### 사용자 정의 ClassLoader 지원 [38:48]

JDK 24로 돌아가 보면, 미리 로딩하고 링크한 클래스는 세 개의 내장 클래스 로더, 즉 boot 로더, extension(platform) 로더, app 로더에 대해서만 적용된다. 이 세 로더는 매우 결정적이라고 신뢰할 수 있고, 어떤 클래스패스를 쓰는지 알기 때문이다.

많은 사용자는 자체 클래스 로더를 갖고 있고, 그 로더에도 AOT 캐싱의 혜택을 원한다. 그래서 Leyden은 최적화의 첫 번째 조각만이라도 사용자 정의 클래스 로더로 확장하는 방안을 검토하고 있다. 클래스패스를 미리 완전히 설정하는 잘 동작하는(well-behaved) `URLClassLoader` 하위 클래스를 투명하게 받아서, 그 로더의 클래스 정보 일부를 미리 옮겨 두고 런타임에 그 로더도 최적화하는 것이다.

첫 단계는 예전 CDS가 하던 것에 훨씬 가까울 것이다. 메타데이터는 옮기지만, 세 내장 로더처럼 로딩되고 링크된 상태로 만들지는 않는다. 다음 단계로 가려면 그 클래스 로더에 대해 조금 더 통제력이 필요하기 때문이다.

그래서 이 영역은 Leyden이 실제로 코드 변경을 제안할 수도 있는 곳이다. 클래스 로더 생성을 통제할 수 있게 해서, 특정 클래스패스로 로더를 요청하면 그에 대응하는 올바른 로더를 돌려준다고 보장하는 방식이다. 슬라이드는 "Current approach provides benefits transparently, but more can be done by explicitly opting in (code changes required)"라고 적는다. 지금 방식은 투명하게 혜택을 주지만, 코드 변경을 감수하고 명시적으로 opt-in하면 더 많은 것을 할 수 있다.

### Iterative training [40:25]

또 다른 영역은 iterative training 모드다. 지금까지는 프로덕션에서 애플리케이션을 한 번 training하고 배포한다고 말했다. Leyden은 캐시를 입력이자 출력으로 동시에 쓰는 방식도 검토하고 있다.

특히 프레임워크 작성자들이 이 아이디어를 좋아한다. 프레임워크를 training해서 올바른 클래스 집합을 미리 로딩하고 좋은 profile도 모은 다음, 그 캐시를 사용자에게 배포한다. 사용자는 그 위에서 애플리케이션 고유의 마지막 부분만 training한다. 프레임워크는 애플리케이션 코드보다 덜 자주 바뀌는 경향이 있으므로, 기존 캐시에서 시작하면 training을 빠르게 하거나 training을 덜 해도 될 수 있다. 슬라이드 표현으로는 "Allows frameworks to train what they know best, and users to train on top of that with their application"이다.

다만 이 캐시들도 여전히 jar가 동일해야 한다. 그것이 Leyden의 기초적인 내장 전제다. 그 위에서 training을 여러 방식으로 확장하는 방법을 찾고 있다. (프레임워크가 기본 캐시를 제공하는 단계형 워크플로에 대해서는 [#15](../talks/15-U2j4bKgKr-s.html)에서 John Rose도 같은 방향을 이야기한다.)

## 마무리: 지금 training에 투자하라 [41:35]

마지막 슬라이드는 세 줄이다.

```
Invest in training your application today

    The payoff in faster startup and warmup is good today

    And will just keep getting better release-on-release
```

발표에서 단 하나만 가져간다면 이것이다. 오늘 training에 투자하라. 애플리케이션의 training에 무엇이 필요한지, 어떻게 할지를 알아내고, 그것으로 오늘 더 빠른 startup과 warm-up을 거둬라. JDK 팀은 복잡성을 다루는 자기 몫의 일을 계속하면서 릴리스마다 더 빠른 startup을 내놓겠다고 약속하며 발표를 마친다.

## Q&A [42:07]

**jlink로 만든 커스텀 런타임에 Leyden을 쓸 수 있나.** jlink로 커스텀 런타임을 만들면 Leyden에 어떤 영향이 있느냐는 질문이다. Dan은 커스텀 런타임으로도 문제없이 training하고 AOT 캐시를 생성할 수 있어야 한다고 답한다.

**환경 변수만 다른 환경끼리 AOT 캐시를 공유할 수 있나.** 거의 같지만 환경 변수가 다른 환경이 여러 개 있으면 AOT 캐시를 공유할 수 없느냐는 질문이다. Dan은 차이가 환경 변수라면 공유할 수 있어야 한다고 답한다. Leyden은 클래스 초기화에 매우 신중해서 일찍 초기화하지 않는다. 일찍 초기화했다면 그 환경 변수를 포착해 캐시를 오염시켰을 것이다. 앞서 본 Updater와 StringSetter 예제가 바로 이 이야기다. 어떤 training을 하든 그것이 두 환경을 모두 대표한다면 같은 캐시를 양쪽에서 써도 괜찮다.

**training을 너무 오래 하면 오히려 나빠지나.** startup이 더 중요한 profiling 구간이라고 했는데, training 집합이 너무 커서 steady state의 profile까지 더 많이 수집하면 문제가 되느냐는 질문이다. Dan은 이를 "시스템을 overtrain할 수 있느냐"는 질문으로 정리하고, 지금까지 overtrain한 사례는 보지 못했다고 답한다. steady state까지 더 깊이 training했을 때 일어날 수 있는 최악의 일은 C2 profile이 더 많아져서 steady state에 더 빨리 도달하는 것이다. 더 오래 training했다고 성능이 나빠지는 일은 없어야 한다.

**Java 11 같은 레거시에서 Leyden을 쓸 수 있나.** Leyden 기능을 쓰려면 최소 Java 24가 필요한지, 레거시 프로젝트를 위해 Java 11에서 얻을 수 있는 빠른 이득은 없는지 묻는다. Dan은 Leyden의 첫 JEP가 JDK 24에 들어왔으므로 그 버전이 필요하다고 답한다. 업그레이드해야 한다는 뜻이다. 그러면서 앞서 Roberto의 발표를 봤다면 JIT 컴파일러 쪽에서도, 전날 Stefan의 발표를 봤다면 GC 쪽에서도 업그레이드할 훌륭한 이유가 많다고 덧붙인다. 시스템 전체가 계속 좋아지고 있으니 업그레이드는 언제나 할 만한 가치가 있다. (Roberto의 JIT 발표는 [#14](../talks/14-h45cGYc6xP8.html), Stefan Johansson의 GC 관련 내용은 [#27](../talks/27-Of0fvtIRwzY.html)을 참고하면 된다.)

**AOT 코드 때문에 더 큰 code cache가 필요한가.** AOT 컴파일 메서드를 먼저 로딩하고 나중에 다시 컴파일한다면 전체적으로 더 큰 code cache가 필요하지 않느냐는 질문이다. Dan은 청중석의 Vladimir(Kozlov)를 찾아 답을 넘기고, 녹화를 위해 그 답을 반복한다. 더 큰 code cache는 필요 없다. 앞쪽 tier들을 건너뛰고, 더 이상 필요 없어진 AOT 코드는 나중에 cache에서 축출(evict)될 수 있기 때문이다.

**배포 간 변경이 작은데 캐시 일부만 재사용할 수 없나.** training 단계를 넣으면서 warm-up 시간을 빌드 시간으로 옮기는 셈인데, 두 배포 사이의 차이는 보통 작으니 캐시 대부분을 재사용하고 새로 바뀐 것만 무효화해서 training 시간을 줄일 수 없느냐는 질문이다. Dan의 답은 이렇다. 시스템의 모든 가정은 클래스가 같다는 믿음 위에 세워져 있다. jar 하나나 그 안의 클래스 몇 개를 바꿔서 클래스 일부가 바뀌면, 그 클래스들은 누군가의 하위 클래스이고 다른 누군가의 상위 클래스이며, 누군가에게 호출되었고, 그 동작이 profile되었다. 결국 세계가 더 이상 일관되지 않게 되고, 모든 결정을 어떻게 되돌릴지 알아내야 한다. 가장 그럴듯한 되돌리기는 "이 데이터는 더 이상 캐시하지 않겠다"이고, 그러면 캐시에 큰 구멍이 뚫려 가치가 매우 낮은 캐시가 남는다. 그래서 Leyden의 모델은 jar를 바꿨다면 다시 profile하고 새 캐시를 만드는 것이다.

**staging 환경 training이 프로덕션을 잘 대표하지 못하면 어떻게 되나.** staging 환경에서 통합 테스트 등으로 training했는데 실제 프로덕션 시스템을 기대만큼 반영하지 못한다면, 단지 성능이 덜 좋아지는 것인지 아니면 무언가를 실제로 더 나쁘게 만드는 것인지 묻는다. Dan은 최악의 경우는 캐시가 없는 것처럼 실행되는 것이라고 답한다. 캐시를 안 쓰는 것보다 나빠지지는 않는다. 최선의 경우 캐시를 받아서 최대한의 혜택을 얻는다.

## 정리

Dan Heidinga의 발표는 Leyden을 "플래그 두 개로 켜는 기능"이 아니라, JIT 컴파일러가 실행 중에 하던 관찰을 training run으로 옮기는 정교한 시스템으로 보여 준다. JDK 24의 JEP 483은 클래스 로딩·링킹을 미리 해 두는 3단계 워크플로(`AOTMode=record` → `AOTMode=create` → `AOTCache`)를 도입했고, JDK 25의 JEP 515는 method profile을 캐시에 넣었으며, JEP 514는 이를 `-XX:AOTCacheOutput` 하나로 묶은 2단계 워크플로를 추가했다. 2단계에서도 assembly 단계는 사라진 것이 아니라 두 번째 JVM으로 암묵적으로 실행된다. 벤치마크에서 AOT 캐시는 작은 프레임워크 애플리케이션의 경과 시간을 대략 1/3 수준으로 줄였고, Spring Boot 4 측정에서는 1 CPU 환경에서 peak 처리량에 도달하는 시점을 눈에 띄게 앞당겼다.

다음 목표인 AOT 코드 컴파일이 어려운 이유도 구체적으로 정리된다. JIT 컴파일 결과는 profile과 JVM 상태의 곱이므로, JVM 종료 시점에 profile을 긁어 오는 방식은 틀린다. 그래서 JVM은 컴파일 시점의 profile과 JIT가 CI를 통해 던진 질문을 TrainingData로 기록한다. 너무 이른 시프트에도 비용이 있다. 아직 초기화되지 않은 클래스를 가정한 코드는 deopt를 부르고, lukewarm 메서드의 호출 횟수를 그대로 쓰면 컴파일 큐가 막힌다. 그래서 "training에서 멈춘 곳부터 이어 간다"는 원칙을 세웠다. AOT 코드는 미초기화 클래스를 다룰 수 있는 AP 코드와 초기화 의존성이 충족된 뒤 설치되는 A 코드로 나뉘고, 최고의 A 코드도 결국 JIT 코드로 대체되도록 재컴파일 훅을 둔다. AOT와 JIT는 양자택일이 아니라 둘 다 쓰는 구조다.

클래스 초기화를 일반적으로 앞당기는 일은 열린 문제로 남겨 두었다. 캐시된 타임스탬프가 thundering herd를 일으키는 예와 `A.myString == B.myString` 불변식이 깨지는 예는, 우리가 흔히 쓰는 "환경 변수를 static final에 캐시하기" 같은 코드가 AOT 환경에서 어떻게 프로그램의 의미를 바꿀 수 있는지 보여 준다. Leyden은 이 불변식을 지키기 위해 클래스 초기화에 매우 보수적이고, 그 덕분에 Q&A에서 답했듯이 환경 변수만 다른 환경끼리 캐시를 공유할 수 있다.

앞으로의 과제는 AOT 코드 JEP 출시와 튜닝, 마이크로아키텍처·GC barrier·heap 크기(compressed reference)에 걸친 캐시 이식성, 잘 동작하는 `URLClassLoader` 하위 클래스로의 확장, 프레임워크가 만든 캐시 위에 애플리케이션이 덧쌓는 iterative training이다. 반대로 jar 일부만 바뀌었을 때 캐시를 부분 재사용하는 것은 클래스 동일성이라는 전제 때문에 당분간 어렵다.

결국 발표의 메시지는 역할 분담이다. profile 수집 시점, AP·A·JIT 코드 사이의 전이, 캐시가 무효화됐을 때의 안전한 fallback 같은 복잡성은 JDK 팀이 맡는다. 사용자가 할 일은 canary든 통합 테스트든 자기 애플리케이션에 맞는 training 방법과 캐시 배포 방법을 정하는 것이다. training이 프로덕션을 잘 대표하지 못해도 최악의 경우는 캐시 없이 실행되는 것뿐이니, 오늘 투자하지 않을 이유가 없다는 것이 Dan의 결론이다.
