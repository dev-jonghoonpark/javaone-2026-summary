---
index: 62
id: 3fLCOqpIfI0
title: "Java for an AI World - JavaOne 2026 Keynote"
title_ko: "AI 시대를 위한 Java - JavaOne 2026 키노트"
speakers: ["Nicolai Parlog (Oracle)", "Mikael Vidstedt (Oracle)", "Chad Arimura (Oracle)", "Georges Saab (Oracle)", "Ana-Maria Mihalceanu (Oracle)", "Lize Raes (Oracle)", "Zhitao Li (Uber)", "Ikroop Dhillon (NVIDIA)", "Josh Long (Broadcom)", "Paul Sandoz (Oracle)", "Patrick Chanezon (Microsoft)", "Brian Benz (Microsoft)", "Billy Korando (Oracle)"]
type: keynote
category: keynote
tags: ["JDK 26", "AI", "Project Babylon", "Project Detroit", "Helidon", "Oracle Java Verified Portfolio", "Spring AI", "NVIDIA"]
tldr: "Java 26 출시일에 열린 JavaOne 2026 개막 라이브 스트림이다. JDK 26의 JEP를 하나씩 짚은 뒤, 키노트에서 Oracle Java Verified Portfolio, Helidon의 JDK 주기 정렬, Project Detroit 재개를 발표하고 Uber, NVIDIA, Spring, Microsoft 사례와 Babylon을 통해 'Java는 AI가 필요한 거의 모든 곳에 있고, 이제 모델 자체에도 가까워지려 한다'는 메시지를 전한다."
---

## 개요

2026년 3월 17일, JavaOne 2026 첫날이자 Java 26 정식 출시일에 진행된 약 2시간 20분짜리 라이브 스트림이다. 세 부분으로 나뉜다. 처음 30분은 Java 개발자 관계팀의 Nicolai Parlog와 JVM 개발 조직을 이끄는 Mikael Vidstedt(Senior Director, Java Virtual Machine)가 스튜디오에서 JDK 26의 JEP를 하나씩 설명한다. 이어서 무대 키노트 "Java for an AI World"가 약 90분 동안 이어진다. Chad Arimura가 문을 열고, Georges Saab가 Oracle의 발표(Oracle Java Verified Portfolio, Helidon, Project Detroit)를 전한다. Ana-Maria Mihalceanu와 Lize Raes가 진행을 맡아 Uber, NVIDIA, Spring(Josh Long), Oracle Java 아키텍트 Paul Sandoz, Microsoft를 차례로 무대에 올린다. 마지막으로 다시 스튜디오로 돌아와 Nicolai와 Billy Korando가 채팅 질문(parallelism과 concurrency, 릴리스 주기)을 다루고, Chad Arimura가 NVIDIA의 Ikroop Dhillon을 인터뷰한다.

키노트의 문제의식은 분명하다. Java는 이미 AI 시스템의 "연결부"를 대부분 차지하고 있다. 모델을 데이터베이스, 도구, 다른 모델과 이어 주고, 그것을 대규모로 안정적으로 오래 운영하는 일은 Java가 잘하는 영역이다. 그런데 모델 자체는 대부분 C/C++ 위에 Python을 씌운 형태로 만들어진다. Oracle은 Babylon(code reflection, HAT), Panama(FFM API), Detroit(JavaScript·Python 런타임 연동)를 묶어 Java를 모델 쪽으로 더 끌고 가겠다는 로드맵을 제시한다.

결론은 "Java is almost everywhere AI needs to be"라는 주장에서 "almost"를 떼어 내겠다는 것이다. 동시에 실무 관점에서는 기존 Java 프레임워크(Spring AI, LangChain4j, Embabel, Helidon, Quarkus)와 엔터프라이즈 패턴(타입 계약, resilience, 감사, 사람의 최종 승인)을 그대로 AI에 적용하면 된다는 메시지를 여러 데모로 보여 준다.

## JDK 26 기능 정리: Nicolai Parlog, Mikael Vidstedt [00:00]

![스튜디오에서 JDK 26을 정리하는 Nicolai Parlog와 Mikael Vidstedt](../slides/62_3fLCOqpIfI0/03m30s.jpg)

라이브 스트림 일정부터 소개한다. 3일 동안 매일 오전 8시(현지 시각)에 스트림을 하고, 둘째 날에는 GC와 AOT를 더 깊이 다루며 Brian Goetz와 carrier classes 제안을 이야기한다. 셋째 날에는 커뮤니티 키노트가 있다. 컨퍼런스 세션 영상은 이후 몇 주에서 몇 달에 걸쳐 Java YouTube 채널에 올라온다. Mikael Vidstedt는 평생 JVM을 다뤄 왔고 지금은 JVM 개발팀을 이끈다고 자신을 소개한다.

### Prepare to Make Final Mean Final [02:03]

Mikael은 JVM 일을 처음 시작했을 때 `final`이 붙은 필드는 당연히 바뀌지 않으니 JVM이 그걸 근거로 최적화할 수 있으리라 생각했다고 한다. 실제로는 그렇지 않다. 리플렉션으로 필드를 얻고 `setAccessible(true)`를 호출하면 final 필드도 바꿀 수 있다. 그래서 JVM은 final을 믿고 최적화할 수 없고, 개발자가 `final`을 붙여도 최상의 코드를 얻지 못한다.

Nicolai는 성능만의 문제가 아니라고 덧붙인다. 언어가 약속을 하면서 그 약속을 깨는 도구도 함께 제공하면, 이상한 버그를 추적할 때 "final이 정말 final이 아닐 수도 있다"는 가능성까지 고려해야 한다. 정확성과 보안에도 영향이 있다. 이 JEP는 integrity by default라는 큰 흐름의 일부다. 리플렉션 API를 없애는 것이 아니라, 기본값으로 이런 변경을 막고 명령줄 플래그로 허용하는 구조다.

- 장기적인 목표: 기본적으로 리플렉션으로 final 필드를 바꿀 수 없다.
- `--enable-final-field-mutation`: 의도적으로 final 필드를 바꿔야 하는 특정 코드만 허용한다.
- `--illegal-final-field-mutation`: 그 밖의 모든 코드에 대한 동작을 정한다. 경고(warn) 또는 거부(deny)를 고를 수 있다.
- JDK 26에서 아무것도 설정하지 않으면 사실상 warn이 켜진 상태라 경고가 출력된다.

Nicolai의 권장은 "의도한 것은 enable하고 나머지는 deny"다. 적어도 테스트 단계에서는 deny로 올려서 어디에서 이런 변경이 일어나는지 파악해 두라고 한다.

### Applet API 제거 [04:30]

두 사람 모두 처음 작성한 Java 프로그램이 applet이었다(1990년대 말, 2000년 무렵). applet은 제 역할을 다했지만 이제는 쓰이지 않는다. 제거에 오래 걸린 이유는 JDK 자체가 applet API를 엉뚱한 용도의 도구로 쓰고 있었기 때문이다. 그 부분을 모두 다른 것으로 바꿔야 했다. 오래 deprecated 상태였던 API라 데모 정도를 제외하면 실제로 영향을 받는 곳은 거의 없다.

### Ahead-of-Time Object Caching with Any GC [06:10]

먼저 AOT를 정리한다. 애플리케이션을 한 번 training 모드로 실행해 JVM 상태(애플리케이션 상태가 아니라 로드된 클래스 같은 것)를 파일로 저장하고, 이후 실행에서 그 파일을 지정하면 시작 시간과 warm-up이 빨라진다.

Nicolai는 GC 이야기가 나온다고 해서 애플리케이션 데이터가 캐시에 들어가는 것은 아니라는 점을 강조한다. training run에서 만든 인스턴스 같은 것은 들어가지 않는다. 다만 캐시에는 두 종류의 데이터가 있다.

- native memory 쪽 데이터: 클래스 관련 메타데이터 등 Java heap 밖에 있는 것.
- Java heap에 올라가야 하는 객체: 애플리케이션 객체가 아니라 클래스 이름, 각 애플리케이션 클래스에 대한 `Class` 인스턴스 같은 것.

문제는 GC가 heap 위 객체의 레이아웃에 대해 매우 까다롭다는 점이다. 객체 헤더의 비트 형식, 객체가 메모리 어디에 놓이는지가 GC마다 다르다. 지금까지는 아카이브를 GC별 형식으로 저장했기 때문에 GC마다 다른 아카이브가 필요했다. 이번 JEP는 GC 중립 형식을 추가해서 아카이브 하나로 어떤 GC든 지원하고, 로딩할 때 JVM이 실행 중인 GC에 맞게 변환한다.

트레이드오프도 있다. 기존 형식은 그대로 memory map할 수 있었지만 새 형식은 streaming 방식으로 읽어야 해서 CPU를 쓴다. cold start인지 hot start인지에 따라 득실이 달라지므로 기존 방식은 옵션으로 남는다. 자세한 비교는 JEP에 나와 있다.

Nicolai는 JavaOne에서 Netflix의 Martin Chalupa, Leyden 팀의 John Rose와 팟캐스트를 녹음할 예정이라고 소개한다. Netflix 쪽 발표 제목은 "Drawing the Rest of the Owl"로, JEP로 정리된 기능을 실제 서비스에 적용하는 나머지 작업을 다룬다. Mikael은 Leyden을 몇 년째 작업해 왔고 이제 효과가 실제로 나타나고 있으며 최근 릴리스마다 의미 있는 개선이 들어갔다고 말한다.

### HTTP Client의 HTTP/3 지원 [09:55]

겉으로 보면 HTTP Client API에서 버전을 지정할 때 쓰는 enum에 `HTTP_3` 값이 하나 추가된 것이 전부다. Nicolai는 처음엔 별 이야깃거리가 없다고 생각했지만 실제로는 훨씬 큰 작업이었다고 한다. HTTP/3은 TCP가 아니라 UDP 기반의 QUIC를 쓰므로 구현해야 할 RFC가 매우 많았고, 네트워킹 팀이 엄청난 양의 일을 했다(이 주제로 Daniel Fuchs와 팟캐스트도 했다).

중요한 점은 HTTP/2 연결을 HTTP/3으로 업그레이드할 수 없다는 것이다. 프로토콜 자체가 다르기 때문이다. 서버가 HTTP/3을 지원하는지는 사전 정보가 없으면 알 수 없다. 그래서 연결 방식이 네 가지 정도 있고, JEP가 어떤 조건에서 어떤 방식이 선택되는지 설명한다. DNS에 HTTP/3 지원 여부를 알려 주는 레코드가 있지만, Java의 DNS 조회는 `InetAddress` 계열 클래스를 거치는데 이 API는 그런 부가 레코드를 노출하지 못한다. 상당한 확장이나 재설계가 필요해서 언제 될지는 알 수 없다. 또 이 JEP는 클라이언트용이다. JDK에 HTTP/3 서버 구현은 없다.

### G1 처리량 개선: 동기화 감소 [11:40]

G1은 대부분의 구성에서 기본 GC이고, 모든 구성에서 기본이 되도록 작업 중이다. G1은 처음부터 throughput과 pause time의 균형을 목표로 설계됐다. 몇 년 전부터 throughput이 원하는 수준에 못 미친다는 이야기가 나왔고, 별도 플래그로 켜는 "throughput 모드"까지 검토했다. 결론은 별도 모드를 두지 않는 것이었다. 사용자는 모드를 골라야 하고 개발팀은 두 모드를 테스트하고 유지해야 하니 복잡도만 늘어난다.

대신 비교적 단순한 방법으로, 약간의 추가 메모리를 써서 throughput을 크게 높였다. 추가 메모리는 heap의 약 0.2% 수준이다. JIT가 애플리케이션 코드에 끼워 넣는 barrier 코드가 G1이 heap 변화를 추적하도록 돕는데, 이때 쓰는 card table을 이중화해서 백그라운드 처리와 동기화를 줄였다. 다음 날 스트림에서 이 작업에 참여한 G1 엔지니어와 write barrier, card table, 동기화를 더 깊이 다룰 예정이다.

Nicolai는 이런 JEP가 조정할 knob이 전혀 없는, 몰라도 되는 배경 정보라는 점을 강조한다. 그래도 JEP는 잘 쓰인 일종의 architecture decision record라서 Java 내부를 배울 좋은 기회가 된다고 말한다.

### PEM Encodings of Cryptographic Objects (2차 프리뷰) [15:30]

GitHub에 SSH 키를 올릴 때 붙여 넣는 텍스트 블록이 PEM 형식이다. 암호 객체의 바이너리 표현을 Base64로 바꾸고 `-----BEGIN ...-----`와 `-----END ...-----` 헤더와 푸터를 붙인 것이다. 사람이 키나 인증서를 다른 도구로 옮길 때 쓰는 형식이다.

Java에도 구성 요소는 다 있었지만 쓰기가 번거로웠다. 인코딩은 그나마 괜찮다. 객체를 바이트로 바꾸고 Base64로 인코딩한 뒤 헤더와 푸터를 붙이면 된다. 디코딩은 더 번거롭다. 어떤 종류인지 판별한 뒤 맞는 파싱을 호출해야 하고, 표현 안에 파라미터가 들어 있을 수도 있다. PEM API는 이 과정을 하나로 묶는다. Nicolai는 JEP 본문에 예시로 든 PEM 문자열이 무엇인지 직접 `PEMDecoder`로 디코딩해 보라고 권한다.

### Structured Concurrency (6차 프리뷰) [18:38]

왜 프리뷰가 여섯 번이나 되느냐는 질문에 Mikael은 Java 명세에 들어간 기능은 수십 년 동안 남기 때문에 확실히 맞게 만들어야 한다고 답한다. Nicolai는 피드백의 양도 프리뷰 횟수에 영향을 준다고 덧붙인다.

Mikael은 structured concurrency가 thread 동기화처럼 저수준 도구라 모든 사람이 쓰지는 않을 거라고 보았다. Nicolai는 생각이 조금 다르다. 처음에는 thread pool과 비슷한 정도로 쓰일 것이다. 매일 쓰는 코드는 아니지만 드물지도 않다. 지금 `ExecutorService`에 작업을 제출하는 자리에 앞으로는 structured concurrency 블록이 들어갈 수 있다. virtual thread가 아주 싸니 "두 가지를 동시에 하고 싶다"는 순간마다 task scope를 열고 fork하고 결과를 모으는 식으로 더 자주 쓰게 될 수도 있다.

Nicolai는 Ron Pressler나 Alan Bateman에게서 들은 비유를 인용한다. "thread를 몇 개 만들 수 있나"라는 질문은 이제 "String을 몇 개 만들 수 있나"만큼이나 의미가 없어진다. 필요한 만큼 만들면 되고, 정말 바닥나면 그때 신경 쓰면 된다. 무한히 확장되지는 않지만, 동시성을 시도한다는 사실만으로 시스템이 과부하될까 걱정할 필요는 없다.

API 변화를 보면 virtual thread 기반의 실제 기능(전체의 90~95%)은 안정적이고 몇 년간 바뀌지 않았다. 바뀐 것은 표면의 API다. JDK 25에서 설정 가능한 부분을 `Joiner` 인터페이스로 모으는 큰 재작업이 있었고, JDK 26에서는 `Joiner`에 `onTimeout`이 추가됐다. structured task가 timeout되면 joiner가 이를 알고 정리 작업 등을 할 수 있다. 25에서 26으로의 변화는 작아서 7차 프리뷰는 없기를 기대한다.

이 대목에서 릴리스 일정 이야기도 나온다. JDK 26은 이 방송 약 두 시간 전에 출시됐다. 6개월 릴리스 중 마지막 3개월은 안정화(rampdown) 기간이라 26은 3개월 전에 fork됐고, 그 뒤로 mainline은 27이었다. Nicolai는 처음 3개월 동안은 JEP가 많이 제출되지 않는다고 관찰한다. Mikael은 사람들이 아직 26의 안정화에 일부 묶여 있어서 생기는 자연스러운 지연이라고 설명한다.

### Lazy Constants (프리뷰) [23:50]

Lazy constants는 값을 나중에, 처음 접근할 때 계산하거나 필드를 초기화할 수 있는 사용자 수준 API다. 핵심은 JVM이 이 구조를 꿰뚫어 볼 수 있다는 점이다. 일단 초기화되면 JVM은 값이 다시 바뀌지 않는다는 것을 알고, 그 값을 constant folding 등에 활용할 수 있다.

Nicolai는 같은 API를 가진 lazy 클래스는 직접 만들 수 있다고 말한다. 동시성 처리가 까다롭지만 가능하다. 그러나 "초기화 후에는 절대 바뀌지 않는다"고 JVM에 약속해서 최적화를 받는 부분은 사용자가 할 수 없다. JDK 내부의 `@Stable` 어노테이션이 공개되지 않았기 때문이다. Mikael은 `@Stable`이 일반 개발용으로 좋은 API가 아니고 더 명시적인 것이 필요하다고 답한다.

Nicolai는 결국 `@Stable`이 필요 없어질 것이라고 본다. record 필드는 이미 재할당할 수 없고 리플렉션으로도 바꿀 수 없다. Valhalla의 value class 필드도 마찬가지이고, static final도 리플렉션으로 바꿀 수 없다. 일반 클래스의 인스턴스 final 필드까지 리플렉션으로 바꿀 수 없게 되면, 세부 사항을 빼면 모든 final이 stable해진다. 안정성과 불변성에 대한 이야기가 하나로 정리되는 셈이다.

### Vector API (incubator) [26:00]

Vector API는 여전히 incubator다. 프리뷰가 아니라 incubator라는 점이 중요하다. 패키지 이름이 다르고 바뀔 가능성이 훨씬 크다. 원하는 성능을 내려면 identity 없는 클래스(Valhalla)가 필요하다. 지금은 특수 처리로 프로토타입을 돌리고 있지만, 그 상태로 병합하기보다 Valhalla 기능이 들어오기를 기다린다. Nicolai는 개인적으로 value type 프리뷰가 JDK 28쯤 들어오기를 바라지만, Valhalla 작업량이 많아 Vector API는 그보다 늦게, 2027년쯤 이후에 따라올 수도 있다고 말한다. Mikael은 예측을 피한다.

### Primitive Types in Patterns, instanceof, and switch (4차 프리뷰) [27:00]

현재 진행 중인 유일한 언어 기능이다. Nicolai가 드는 쓸모 있는 예는 null일 수 있는 `Boolean`을 돌려주는 API다. 이제 switch로 쉽게 처리할 수 있다.

```java
switch (flag) {          // Boolean flag, null일 수 있음
    case null  -> ...
    case true  -> ...
    case false -> ...
}
```

세 상태 boolean은 "악마의 작품"이지만 마주쳤을 때는 이게 편하다. Nicolai는 이 기능을 언어의 균형을 맞추는 일로 본다. 참조 타입에는 강력한 패턴 매칭이 있는데 primitive에서는 Java 4 시절로 돌아간 느낌이면 어색하다. Mikael은 이것이 John Rose와 Brian Goetz가 10년 전쯤 Santa Clara의 회의실에서 그린 긴 로드맵의 한 단계이고, 그 뒤로 거의 매 릴리스마다 점진적 개선이 이어지고 있다고 말한다.

### 성능에 대한 마무리 [29:05]

Mikael은 구체적인 수치는 들고 오지 않았다고 하면서도, 6개월 주기에서는 두 릴리스 사이에 극적인 도약이 드물다고 설명한다. 대신 JDK 25, 21, 심지어 8과 비교하면 성능이 크게 좋아졌으니 직접 시험해 보라고 한다. Nicolai의 표현으로는 "쌓인다(it piles up)".

## 키노트 개막: Chad Arimura [32:01]

Oracle Java Developer Relations VP인 Chad Arimura가 무대에 오른다. 날씨와 공항 문제로 오지 못한 사람들에게 인사하고, Idaho에서 10시간을 쉬지 않고 운전해 온 학생을 소개한다.

그는 "개발자들의 마음을 사로잡고 미디어가 끊임없이 이야기하는 것, 세상을 바꾼다는 말부터 세상을 끝낸다는 말까지 핫테이크가 넘쳐나는 것"이라고 운을 띄운 뒤 그게 "Java 25"라고 농담한다. 6개월 전 나온 Java 25가 "Java가 Oracle을 다시 쿨하게 만든다" 같은 헤드라인을 만들었다는 것이다.

- Java 26은 6개월 주기의 17번째 릴리스다. 2018년부터 6개월마다 시계처럼 새 버전이 나왔다.
- 영화 제작자 Colt Repo(자막 표기 기준)가 Java 다큐멘터리를 만들고 있고, 이날 예고편을 처음 공개했다. "Java가 죽었다는 말을 셀 수 없이 들었다", "Java의 두 번째 막은 세계 정복 단계" 같은 인터뷰가 담겼다. 전체 다큐멘터리는 여름에 공개된다.
- Java 26은 이전 릴리스처럼 프로덕션에 바로 쓸 수 있다. 각 기능은 개발 생산성이나 프로그램 성능, 또는 둘 다를 높이며, 여러 릴리스에 걸친 "feature arc"의 일부다.

Chad가 정리한 다섯 갈래의 feature arc는 다음과 같다.

1. Java를 더 데이터 지향적이고 함수형으로 만든다.
2. 배우기, 가르치기, 작은 스크립트와 프로그램 작성을 더 쉽게 한다.
3. 런타임의 throughput, 규모, 성능을 계속 높인다.
4. 플랫폼의 무결성(integrity)을 계속 강화한다.
5. Java를 AI와 agentic 워크로드에 가장 좋은 플랫폼으로 만든다.

AI에 대해서는 "우리에게 수정 구슬은 없다"고 인정한다. 전날 스피커 디너에서도 의견이 제각각이었다고 한다. 그래도 모두가 동의하는 것은 Java가 세상을 움직인다는 사실이다. Java는 700억 대 이상의 기기에서 돌아가고, 매일 수조 달러 규모의 거래를 처리하며, 세계 최대 기업 거의 전부와 최대 클라우드 사업자 모두, 많은 국가 기관이 쓴다.

Chad는 이 컨퍼런스가 기술만큼 사람에 관한 것이라고 말한다. 무엇이 진짜이고 무엇이 사람이 만든 것인지 구별하기 어려워지는 시대일수록 서로 문을 열어 주고, JUG 리더와 Java Champion으로서 다른 사람을 멘토링하는 일이 중요하다는 것이다. 셋째 날에는 사람에 초점을 맞춘 커뮤니티 키노트가 있다.

### "Never give up": Arsiini [38:10]

우크라이나 최전선 도시에 사는 13세 개발자 Arsiini의 영상 메시지가 이어진다. 유럽에서 가장 어린 인증 Java 개발자 중 한 명이다. 초등학교 2학년 때 Scratch와 Python으로 시작했고, 웹, 모바일, 엔터프라이즈 시스템에 두루 쓰이는 강력한 언어라서 Java를 택했다. Java를 배우며 체계적으로 생각하고 클래스를 설계하고 객체지향 원칙을 적용하는 법을 익혔다. JVM 수준까지 이해하도록 도와준 선생님과, Spring 생태계를 익히게 해 준 멘토에게 감사를 전한다. 다른 어린 개발자들에게 주는 조언은 이것이다. "어려울 때도, 전쟁 중에도 포기하지 말라. 계속 배우고, 만들고, 실험하라. 도전하게 만드는 멘토를 찾아라."

## Oracle 발표: Georges Saab [40:12]

Java Platform Group SVP이자 OpenJDK Governing Board 의장인 Georges Saab은 어린 시절 코드가 처음 작동했을 때의 흥분을 떠올리며, 지금의 젊은 개발자도 Java에서 같은 경험을 하길 바란다고 말한다.

### Java 26과 학습 도구

Java 26에는 언어부터 VM까지 걸친 JEP 10개가 들어 있다. 성능, 보안, 그리고 앞으로를 위한 정리 작업이다. Georges는 JEP 말고도 수백 개의 작은 기능, 버그 수정, 개선이 있으니 그것도 살펴보라고 권한다. Oracle 팀과 생태계 기여자들에게 감사를 전하면서, 그중 NVIDIA와 Microsoft가 이날 키노트에 나온다고 소개한다.

학습자, 학생, 교사를 위한 도구도 소개한다.

- Java Playground가 JDK 26으로 업데이트됐다. 아무것도 설치하지 않고 브라우저에서 바로 Java를 시험할 수 있다.
- VS Code를 쓴다면 Oracle의 Java 확장(Java Platform Extension for VS Code)을 권한다. javac와 같은 코드 경로를 사용해 정확한 코딩 지원을 제공한다.
- 짧은 코드 스니펫을 공유하는 기능이 추가됐다. 교사가 예제를 공유하면 학생이 완성해서 돌려보내는 식으로 쓸 수 있다.
- 이 환경에서 Java notebook도 지원한다.

### Oracle Java Verified Portfolio [43:35]

![Oracle Java Verified Portfolio의 첫 패키지: JavaFX, VS Code 확장, Helidon](../slides/62_3fLCOqpIfI0/43m45s.jpg)

Oracle의 Java 팀은 JDK뿐 아니라 여러 라이브러리, 프레임워크, 도구를 무료 오픈소스로 지원해 왔다. 사용자들은 이것들을 좋아하지만 "공식 지원도 받고 싶다"고 요청해 왔다. 그래서 Oracle Java Verified Portfolio(JVP)를 출시한다. Oracle Java SE 구독자이거나 OCI에서 실행하는 사용자는 공개 버그를 올리고 고쳐지길 기다리는 대신, 전문 팀이 비공개로 이슈를 처리해 주는 지원을 받는다. 포트폴리오는 앞으로 늘어날 예정이고, 첫 패키지는 다음 세 가지다.

- JavaFX: 지금까지는 Java 8 버전만 Oracle 상용 지원이 있었다. 앞으로는 JDK와 같은 tip-and-tail 방식을 따르고, Oracle이 장기 지원하는 모든 릴리스에 대해 상용 지원을 제공한다.
- Java Platform Extension for VS Code: 상용 지원을 제공한다.
- Helidon: 지금까지는 WebLogic 고객만 상용 지원을 받을 수 있었다. 앞으로는 Helidon만 써도 지원을 받는다.

### Helidon의 JDK 정렬과 OpenJDK 프로젝트화 [45:42]

Georges는 Helidon을 새 Java 기능을 가장 먼저 받아들이는 마이크로서비스 프레임워크로 소개한다. virtual thread가 추가됐을 때 가장 먼저 이를 전면 채택한 프레임워크가 Helidon이었다.

- 릴리스 주기와 버전을 JDK에 맞춘다. Java 27이 나오면 Helidon 27, 28과 29가 나오면 Helidon 28과 29가 나온다. 진정한 tip-and-tail 개발이다.
- JDK의 LTS 릴리스마다 Helidon도 LTS 라인을 제공한다. 최신을 원하면 최신 Helidon과 최신 JDK를 쓰고, 장기 지원이 필요하면 맞는 버전의 Helidon을 고르면 된다.
- Helidon의 향후 발전을 위한 프로젝트를 OpenJDK에 제안할 예정이다. Java의 새 기능이 나오는 대로 마이크로서비스 수준에서 어떻게 쓸지를 미리 함께 고민하겠다는 뜻이다.
- Helidon도 JVP를 통해 상용 지원을 받는다.

### Project Detroit 재개 [47:49]

최근 승인된 OpenJDK 프로젝트가 Detroit다. Java에 JavaScript나 Python 코드 조각을 결합하려는 사람들을 위한 프로젝트다. Python의 AI 라이브러리를 쓰거나 JavaScript 스니펫을 함께 쓰고 싶다는 요청이 많았다. Detroit는 몇 년 전에 시작됐다가 보류됐는데, Panama의 Foreign Function & Memory API를 쓰는 편이 낫겠다는 판단 때문이었다. 이제 FFM API가 완성됐으니 다시 꺼냈다. 이상한 별도 구현이 아니라 실제로 많이 쓰는 JavaScript와 Python 런타임을 Java와 함께 쓸 수 있게 하는 것이 목표다.

Georges는 Java가 AI 워크로드에 가장 좋은 플랫폼이라고 주장하며 근거로 두 가지를 든다. 첫째, Java의 관리 원칙인 가독성과 호환성 덕분에 업계 최고 수준의 명세, 문서, API, 기능 제안이 쌓였고, 이것이 AI가 좋은 결과를 내는 데 필요한 구조를 준다. 둘째, JVM은 규모와 다양한 워크로드를 감당하도록 검증된 소프트웨어이고, 이는 "AI swarm"의 시대에 중요하다.

## AI 세션 도입: Ana-Maria Mihalceanu, Lize Raes [51:15]

![Ana-Maria Mihalceanu와 Lize Raes의 AI 파트 진행](../slides/62_3fLCOqpIfI0/51m25s.jpg)

Ana-Maria와 Lize가 진행을 맡는다. AI라는 말은 여러 의미를 가진다. 코드를 배우고 작성하고 테스트하도록 돕는 코딩 어시스턴트도 AI이고, 제품에 통합해 비즈니스 프로세스나 사용자 경험을 개선하는 LLM과 에이전트도 AI이며, 특정 도메인에 맞춘 예측을 위해 학습하는 머신러닝 모델도 AI다. 코딩 어시스턴트는 목요일 커뮤니티 키노트에서 다루고, 이번 키노트는 모델 학습(training), 모델 실행(inference), 그리고 이를 더 큰 시스템에 엮는 일을 다룬다. 모두 Java로, 스택을 떠나지 않고서다.

## Uber Michelangelo: Zhitao Li [52:40]

Zhitao Li는 Uber의 AI & Agentic Infrastructure 엔지니어링 디렉터로, Uber의 엔드투엔드 머신러닝·AI 개발을 맡는 Michelangelo 조직 소속이다.

Uber는 10년 가까이 머신러닝을 해 왔고, 모델 서빙에 Java를 써 왔다. 이유는 신뢰성(여러 개의 9), 전 세계 시장을 감당하는 확장성, 그리고 교통·음식 배달 같은 서비스의 24시간 가용성이다. 사람들의 일상과 일자리가 여기에 달려 있다.

- 매달 2만 개 이상의 모델을 학습한다.
- 5천 개 이상의 모델을 서빙한다.
- 피크 때 초당 4천만 건 이상의 예측을 처리한다.
- 이 모든 것을 10명 미만의 엔지니어 팀이 중앙에서 관리한다.

Java의 신뢰성, 예측 가능성, 효율성 덕분에 중앙에서 업그레이드하고 보안과 효율을 유지할 수 있다. JDK 버전 업그레이드도 매끄럽게 진행됐고, 그 과정에서 비용 효율이 좋아져 ML 비용 증가 속도가 비즈니스 가치 증가 속도보다 느리게 유지됐다.

그런데 생성형 AI가 오면서 모델 규모가 커져야 했다. 한 고객은 12개월 안에 모델을 300배 키워야 한다고 했다. 300%가 아니라 300배다. 답은 NVIDIA GPU를 Java 중심 플랫폼에 넣는 것이었다.

- Triton Inference Server: 대규모 모델을 GPU에서 서빙하는 최고 수준의 모델 서버.
- TensorRT: GPU 서빙을 최고 수준으로 최적화해서 지연을 줄이고 throughput을 높인다.
- MIG(Multi-Instance GPU): GPU를 가상 조각으로 나눠 크기가 다른 여러 모델을 효율적으로 올린다.

![Uber의 GPU Squeeze on JVM Squeeze 구조: 같은 Kubernetes Pod 안의 Java 서버와 Triton 서버](../slides/62_3fLCOqpIfI0/54m55s.jpg)

슬라이드 "GPU Squeeze on JVM Squeeze"는 이 구조를 보여 준다. 하나의 Kubernetes Pod 안에 Java Server(ML Features, Business Logic, Alerting/Logging)와 Triton Inference Server(C++, Tensor Execution, GPU Compute)가 있고 둘은 gRPC로 통신한다. 슬라이드 하단에는 "10-100x Traffic Amplification -> Serialization Bottleneck"이라고 적혀 있다.

GPU를 넣자 JVM 인스턴스 하나가 받는 RPS가 10~100배 늘었다. 이를 감당하려고 CPU 쪽(JVM) 서빙과 GPU 쪽(NVIDIA 스택) 서빙을 분리하는 설계 패턴을 도입했고, JVM도 깊게 튜닝했다. 스레드 수를 CPU 코어 수에 맞추고 GC를 최적화해서 지연과 가용성 목표를 지켰다. 그 결과 대규모 모델을 많이 올리고도 전 세계 여러 데이터센터에서 기존 SLA와 지연 목표를 유지하고 있다. 자세한 내용은 다음 날 오전 9시 30분 동료의 세션에서 다룬다. Zhitao의 결론은 이렇다. "세계적 수준의, 신뢰할 수 있고 지연이 낮으며 손이 덜 가는 AI 시스템을 원한다면 Java를 계속 쓰고, 확장이 필요하면 NVIDIA를 보라."

## NVIDIA와 Java: Ikroop Dhillon [57:42]

Ikroop Dhillon(NVIDIA, Gen AI 전략 엔터프라이즈 파트너 디렉터)은 18년 전 Sun Microsystems에 입사해 2주 만에 수백 명의 Java 개발자 앞에서 JNI 애플리케이션 프로파일링과 디버깅을 발표했던 일을 떠올린다. 그래서 Project Panama가 고맙다고 말한다. 지금 그의 임무는 Oracle과 협력해 NVIDIA 스택의 가치를 Oracle 애플리케이션에 가져오는 것이고, Oracle의 Java 아키텍트들과 수년간 Panama를 두고 협력해 왔다.

마침 같은 시기 San Jose에서 NVIDIA GTC가 열리고 있었고, 전날 Jensen Huang이 키노트에서 데이터 처리 가속, Nemotron 모델, OpenClaw를 엔터프라이즈에서 안전하게 쓰기 위한 협력, 컴퓨팅 인프라를 발표했다. Ikroop은 "Java가 세상을 움직인다면, 세상의 AI는 NVIDIA에서 돈다"고 말한다.

- NVIDIA 인력의 80%가 소프트웨어 개발에 집중하고, 소프트웨어 엔지니어가 하드웨어 엔지니어보다 두 배 많다. 수백 개의 라이브러리와 SDK가 있다. NVIDIA 스택 다섯 층 중 하드웨어는 아래 두 층뿐이고 위 세 층이 소프트웨어이며, Java에 가치를 주는 곳은 그 소프트웨어 층이다.
- Java는 전통적으로 CPU 중심이었지만, 현대 HPC 아키텍처에는 활용할 수 있는 가속이 많고 기존 Java 자산에서 끌어낼 가치가 크다.

### 데이터와 cuVS [60:34]

AI가 어디로 가는지 보려면 데이터를 봐야 한다. 정형 데이터(데이터베이스)는 AI의 ground truth이고, 비정형 데이터(이메일, 영상, 문서)는 언어, 감정, 뉘앙스 같은 "무엇 뒤의 왜"를 담은 맥락이다. 엔터프라이즈 데이터의 90%가 비정형이다.

NVIDIA cuVS는 이 비정형 데이터를 쓸모 있게 만드는 라이브러리로, 세계 최대 규모 벡터 저장소의 인덱싱과 검색을 가속한다. 벡터 검색은 데이터를 수치 표현으로 바꿔 인덱스에 저장하고 근접도 계산으로 비슷한 항목을 찾는다. 정확한 키워드 일치가 아니라 유사도로 찾는 방식이고, RAG, 챗봇, 추천 시스템, 시맨틱 검색의 핵심 기술이다. 예를 들어 미디어 업계에서 수백만 시간 분량의 영상을 임베딩해 두고 동물이 나오는 프레임을 모두 찾는 작업이 몇 시간에서 몇 분으로 줄어든다.

- Java용으로 cuVS Java, cuVS Lucene이라는 오픈소스 래퍼와 플러그인을 만들었다.
- 엔드투엔드 인덱싱이 약 6배, 검색이 약 12배 빨라졌다.
- 수십억 개 벡터까지 확장할 수 있고, 수백만 개 벡터를 몇 분 안에 처리한다.
- 수백 개의 에이전트 요청이 동시에 벡터 DB를 때리는 agentic RAG에 필요한 수준의 성능이다.

### Nemotron, NIM, 그리고 Java 프레임워크 [62:43]

데이터를 다음 행동으로 옮기기 위한 빌딩 블록으로 NVIDIA NeMo 서비스와 Nemotron 모델이 있다. Nemotron은 단순한 모델 모음이 아니라 open weight, 공개 학습 데이터, 학습 레시피까지 모두 공개하는 오픈소스 AI 기술 묶음이다.

- Nemotron 3 Super: 발표 전주에 공개된 1,200억 파라미터 모델. agentic AI와 추론에 초점을 맞췄다.
- Nemotron VL: 엔터프라이즈 문서 이해에 많이 쓰이는 비전-언어 모델.
- Nemotron voice chat: 사람 대화의 뉘앙스를 이해하는 speech-to-speech 모델. 언제 멈추고 언제 다시 말할지 안다.
- NIM: 최적화된 컨테이너 모델. Nemotron뿐 아니라 인기 있는 오픈소스 모델도 NIM으로 쓸 수 있다.

Java 개발자에게 중요한 점은 이 모델과 마이크로서비스가 Spring AI, LangChain4j, Embabel과 바로 연동된다는 것이다. TensorRT가 모델을 최적화하고, Triton이 서빙과 확장을 맡고, NIM이 안전한 배포를 맡는 고성능 추론 스택이 된다. cuVS 팀이 Panama 위에 cuVS Java를 만들었듯이, NVIDIA는 Panama와 Babylon을 통해 Java 코드를 가속하는 방법을 더 탐색하고 있다. 목표는 "Java 개발자가 있는 곳으로 찾아가는 것"이다.

## Spring AI와 Embabel: Josh Long [1:07:01]

Ana-Maria는 AI 스택 한 층 위, LLM과 에이전트로 올라간다. Spring 생태계에는 LLM 연결용 Spring AI와 agentic 프레임워크 Embabel이 있고, 프레임워크와 무관하게는 LangChain4j가 있어 순수 Java, Quarkus, Spring, Helidon 등과 함께 쓸 수 있다. Spring 창시자이자 Embabel을 만든 Rod Johnson이 아파서 오지 못해, Broadcom의 Spring Developer Advocate Josh Long이 그 몫까지 맡는다.

### Spring AI 데모

Josh는 "JVM 개발자가 되기에 지금보다 좋은 때는 없었다"며 데모를 시작한다.

1. start.spring.io에서 Spring Security, Spring AI(OpenAI 모델), observability, 데이터 접근을 넣고 Java 25로 프로젝트를 생성한다(녹화 당시 최신. 지금이라면 Java 26).
2. 먼저 컴파일 없이 소스 파일을 `java` 명령에 바로 넘겨 스크립트처럼 실행하는 기능을 보여 준다. "역사상 첫 번째 좋은 Java 스크립트"라는 농담을 곁들인다.
3. 데이터베이스 연결 설정, virtual threads 활성화, observability 샘플링 비율을 설정한다.
4. `ChatClient`를 주입하고 다른 Spring 클라이언트처럼 builder로 구성한다. HTTP 컨트롤러 엔드포인트에서 prompt를 만들어 호출하고 응답을 문자열로 받아 반환한다. 질문은 『은하수를 여행하는 히치하이커를 위한 안내서』의 "삶, 우주, 그리고 모든 것의 의미"다.
5. virtual thread로 확장성은 확보했으니 Spring Security로 보안을 붙인다. passkey를 설정하는데, passkey는 WebAuthn이라는 개방형 프로토콜의 제품명이고 Linux, macOS, Windows와 모든 브라우저에서 동작한다. 허용 origin, 호스트, 이름을 지정하고 사용자 정보는 SQL 데이터베이스에서 가져온다.
6. 실행 전에 Project Leyden으로 training run을 돌려 AOT 캐시를 만들고, 애플리케이션을 약 0.5초 만에 띄운다.
7. passkey를 등록한다. 공개키 암호 기반이고 OS의 암호 앱이 관리하며 지문으로 인증한다. 로그아웃 후 보안된 엔드포인트로 질문하자 "42"가 돌아오고, Grafana 대시보드로 observability 데이터가 흘러간다.

기다리는 동안 Josh는 약 한 달 전에 나온 벤치마크를 언급한다. Spring AI와 Spring Boot on Java를 다른 생태계의 MCP 구현과 비교했는데 JVM이 Node, Python, Go를 큰 차이로 앞섰고 자원 효율도 좋았다고 한다. 결과적으로 확장 가능하고, 안전하고, 관측 가능한 agentic AI 서비스를 금방 만들었다.

### Embabel [1:11:08]

Rod Johnson의 순서를 대신해 Embabel을 소개한다. 더 고급스러운 agentic 시스템을 만들려면 Python으로 가야 한다고 생각할 수 있지만 오히려 반대라는 것이 Josh의 주장이다. 여러 LLM을 오케스트레이션하는 일은 통합(integration) 문제이고, 통합은 JVM이 가장 잘하는 일이다.

- GOAP(Goal-Oriented Action Planning): LangGraph 같은 프레임워크는 상태 머신으로 이 문제를 풀어서 유연성이 떨어진다. Embabel은 LLM을 쓰지 않고 결정적인 방식으로 계획을 세우고, 강한 타입으로 그 계획에 도달한다.
- Unfolding tools(동적 도구): LLM에 도구를 너무 많이 주면 토큰을 많이 쓰고 모델이 혼란스러워져 응답 정확도가 떨어진다. Embabel은 필요할 때 도구를 동적으로 발견하게 한다. 도구 하나를 호출하면 그 아래 도구 트리가 펼쳐지고 LLM이 그중에서 고른다. 정확도 손실이나 컨텍스트 비용 없이 원하는 만큼 많은 도구를 쓸 수 있다.

Josh는 "우리는 따라잡는 중이 아니라 훨씬 앞서 있다"며, agentic 지원과 unfolding tools는 JVM이 아닌 다른 프레임워크에서 찾기 어려운 기능이라고 마무리한다.

## 엔터프라이즈 AI 패턴 데모: Ana-Maria Mihalceanu, Lize Raes [1:13:09]

두 사람은 과장된 AI 이야기 대신, 풍부한 Java 생태계로 실질적인 가치를 만드는 출발점을 보여 주겠다고 한다. 실제 업무에서 가져온 의료 예약 애플리케이션의 헬프데스크 흐름이 소재다.

원래 흐름은 이렇다. 환자가 웹 앱으로 도움 요청을 보내면 헬프데스크 운영자가 손으로 분류하고 긴급도를 표시한다. 시간이 많이 들고, 티켓이 많아지면 응답 공백이 생긴다.

먼저 AI와 사람이 각각 어디에 기여할지를 나눴다. AI는 티켓 분류의 90% 이상을 맡을 수 있고, 회사 곳곳의 관련 정보로 티켓을 보강하고, 특정 이슈에 대한 작은 코드 수정을 만들고, 긴급도를 표시할 수 있다. 사람은 책임, 판단, 변경 관리가 필요한 곳에서 여전히 중요하다. AI 출력은 틀리거나 모호할 수 있고, 엔터프라이즈 시스템에 큰 영향을 줄 수 있기 때문이다.

확장된 시스템은 다음과 같다.

- 헬프데스크가 AI triage 서비스를 호출해 티켓을 분류하고 라우팅하며 AI confidence 점수를 받는다.
- confidence가 임계값보다 낮으면 사람 검토 큐(human review queue)로 보낸다.
- AI triage는 urgency 서비스를 불러 도메인 학습 ML 모델로 우선순위 점수를 받는다.
- similar ticket 서비스로 시맨틱 검색을 해서 비슷한 과거 티켓을 찾는다.
- company document 서비스로 요청한 역할에 맞는 정책과 지식 베이스의 인용을 가져온다.
- 분류 결과(유형, 긴급도, confidence)를 헬프데스크가 받아 담당 팀으로 보낸다.
- 버그로 분류되면 코딩 어시스턴트에 넘겨 수정 제안을 받는다.

### 데모 1: 결제 실패 티켓 [1:16:20]

![사용자 앱에서 "5개의 카드로 결제를 시도했는데 모두 실패했다"는 요청을 보내는 장면](../slides/62_3fLCOqpIfI0/76m30s.jpg)

Lize가 사용자 앱에서 "I tried paying 5 times with different cards, all failed!"라는 요청을 보낸다.

- 헬프데스크 티켓 시스템은 Quarkus와 MySQL로 만들었다. 로그로 티켓이 AI triage로 넘어가는 것을 보여 준다.
- AI triage는 LangChain4j로 OpenAI GPT-4o에 연결한 Quarkus 서비스다. 로컬 모델이나 NVIDIA NIM으로 바꾸는 데는 설정 두 줄이면 된다.
- 결과: billing 팀과 카테고리에 배정됐고, urgency는 critical이다.
- urgency 서비스는 Java 라이브러리 Deep Netts로 직접 학습한 모델이다. LLM에 물어보지 않고 별도 모델을 학습한 이유가 있다. 이 회사에서 critical은 비즈니스상 치명적이라는 뜻이다. 여러 번 결제가 실패했다면 결제 시스템이 다운됐을 수 있고 큰 손실로 이어진다. LLM은 다른 점수를 줄 수도 있다. 그래서 사람이 평가한 과거 티켓, 즉 도메인 지식으로 학습했다.
- 유사 티켓: Helidon과 Oracle AI Database 26ai로 만든 similarity RAG 서비스가 찾는다. 이 DB는 대량의 벡터 임베딩을 다루고 검색하는 데 적합하다. 헬프데스크 직원은 비슷한 불만이 과거에 어떻게 처리됐는지 볼 수 있다.
- 관련 회사 문서와 정책: Quarkus와 Docling으로 만든 서비스가 찾는다. Docling은 IBM의 문서 전처리기로, 표와 그래프가 들어간 PDF 같은 복잡한 문서에서도 표와 그래프의 정보까지 RAG 시스템에 넣을 수 있다.
- 꾸며낸 요약이 아니라 실제 인용을 돌려준다. 직원이 실제 정보를 근거로 행동해야 한다는 엔터프라이즈 패턴이다. 원문 문서를 열면 인용 부분이 하이라이트돼 있다.
- 이 모든 보강을 포함한 triage가 2초 안에 끝났다.

### 데모 2: 버그 티켓과 코딩 에이전트 [1:18:33]

![헬프데스크 화면에 들어온 요청 목록](../slides/62_3fLCOqpIfI0/82m10s.jpg)

두 번째로 "Confirm appointment를 누르면 이상한 404 에러 페이지가 나온다"는 버그를 신고한다. 2초 안에 bug로 분류되고, 코딩 에이전트가 호출된다.

- 코딩 에이전트는 OpenAI Codex를 감싼 Quarkus 래퍼다.
- 저장소를 checkout하고 먼저 가장 가능성 높은 버그 원인을 찾는다. 이런 에이전트는 몇 초에서 몇 분까지 걸리는데, 이 부분에서 Java의 동시성 기능이 유용하다.
- 원인과 함께 confidence 점수를 낸다. 확신이 낮으면 아무것도 하지 않는다. 충분히 확신하면 수정을 만들고 pull request를 생성한다. git checkout을 포함한 모든 과정이 Java에서 일어난다.
- 티켓에 PR이 붙는다. PR에는 원래 불만, 추정 원인, 수정 요약, 실제 수정이 들어 있다.

Lize는 두 가지 원칙을 강조한다.

- PR을 검토하고 merge하는 것 같은 최종적이고 중요한 행동은 사람이 한다. AI가 만든 티켓도 사람이 수락해야 워크플로에 들어간다. AI 결과는 유용한 제안일 뿐이고, 받아들일 책임은 사람에게 있다.
- AI 결과가 마음에 들지 않으면 쉽게 되돌릴 수 있어야 한다. 데모에서는 버튼 하나로 티켓을 다시 사람 검토 큐로 돌려보낸다. "AI slop"을 손으로 치우지 않아도 된다.

코드는 공개돼 있고 QR 코드로 접근할 수 있다.

### 정리: Java와 Agentic AI는 완벽한 짝 [1:21:47]

![Java and Agentic AI: The Perfect Pair 요약 슬라이드와 데모 코드 QR](../slides/62_3fLCOqpIfI0/82m20s.jpg)

Ana-Maria가 패턴을 네 가지로 정리한다.

1. Typed contracts control AI output: 구조화 응답을 Java 타입에 바로 매핑해서, 텍스트를 파싱하는 대신 타입으로 AI 출력을 통제한다.
2. retry, circuit breaker, tracing, 비동기 워크플로: Java 개발자가 이미 알고 시스템에 쓰고 있는 패턴이 지연이 큰 AI 호출을 안정적으로 만든다.
3. 기존 보안 라이브러리, 감사 로깅, 컴플라이언스 인프라가 AI 상호작용에도 그대로 적용된다.
4. 학습(Deep Netts), 추론(DJL), 에이전트 프레임워크(LangChain4j, Spring AI)까지 Java로 AI 생애주기 전체를 다룰 수 있다.

## Java를 ML 모델 가까이로: Paul Sandoz [1:23:42]

Oracle의 Java 라이브러리 아키텍트 Paul Sandoz는 "다크 테마보다 라이트 테마가 좋다"는 농담으로 시작한다.

### Java는 AI가 필요한 "거의" 모든 곳에 있다

"Java는 AI가 필요한 곳에 자주 있다"는 말은 논란거리가 아니다. Paul은 더 강하게 "Java는 AI가 필요한 거의 모든 곳에 있다"고 주장한다. ML 컨퍼런스에서 이 말을 하면 눈을 굴리는 사람도 있겠지만 Java의 위치는 생각보다 강하다.

머신러닝 모델은 ML 시스템의 핵심 소프트웨어 단위지만 혼자서는 작동하지 않는다. 텍스트를 토큰으로 바꾸는 코드처럼 주변 코드가 필요하다. 시스템이 커지면 모델도 여러 개가 된다. 애플리케이션 가까이에서 도는 작고 특화된 모델도 있고, 대규모 특수 실행 환경이 필요한 크고 범용적인 모델이 서비스로 운영되기도 한다. 이 주변 소프트웨어 곳곳에 Java가 있다. Java는 모델을 관계형 DB, 벡터 DB 같은 정보원에 연결해 재학습 없이도 더 정확한 응답을 하게 하고, 모델과 도구와 정보원 사이의 상호작용을 오케스트레이션해 목표를 자율적으로 달성하게 한다. 모델은 필요한 전체 소프트웨어의 아주 작은 부분이다. 나머지 대부분은 프로덕션에서 대규모로, 수년 동안 유지 가능한 비용으로 안정적으로 연결하는 소프트웨어이고, Java는 바로 이 일을 잘한다.

### Java 26의 보이지 않는 개선 [1:25:58]

새 릴리스가 나올 때마다 Java가 좋아지면 Helidon, LangChain4j, Spring, Embabel 같은 라이브러리와 애플리케이션도 함께 좋아진다. Java 26(성 패트릭의 날에 출시됐다)에서는 Leyden의 AOT 캐시가 어떤 GC와도 동작하고, G1 개선으로 코드가 더 효율적으로 돌고, 새 패턴 매칭으로 작성한 코드는 사람과 기계 모두 읽기 쉬워졌다.

Paul은 HotSpot 컴파일러 엔지니어에게 26에서 가장 중요한 기여가 뭐였는지 물었다. 답은 JIT가 런타임에 배열 aliasing을 검사하도록 개선해서 auto-vectorization을 더 많이 적용하게 한 것이었다. 배열을 도는 루프가 훨씬 빨라진다. 이 작업을 한 Emanuel Peter가 블로그 글도 썼다. 겉으로 잘 보이지 않지만 모여서 생산성과 성능을 높이는 개선의 한 예다.

### 모델 자체는 Java가 아니다 [1:27:04]

Paul은 "거의"에 만족하지 않는다. 모델 자체가 Java로 작성되지 않기 때문이다. 요즘 모델은 대부분 C/C++ 코드를 Python으로 감싼 것이다. Java를 모델에 더 가깝게 연결하거나 모델 자체를 Java로 작성할 수 있을까. Paul은 가능하다고 본다.

작년 JavaOne 키노트에서 Mark Reinhold는 Java가 30년이 지나도 "세계에서 가장 인기 있는 프로그래밍 플랫폼 중 하나"인 이유로 끊임없이 변하는 요구 속에서도 개발 생산성과 프로그램 성능에 집요하게 집중해 온 점을 들었다. AI는 Java 코드를 표현하는 새로운 방법, 대량 데이터 처리, 네이티브 ML 라이브러리 활용, 다양한 하드웨어에서의 실행을 요구한다.

OpenJDK의 방식은 pain point를 찾는 것이다. pain point에서 해결책이 나오고, 해결책은 JEP가 된다. 어떤 pain point는 너무 심각하고 해결책이 너무 커서 프로젝트를 따로 만든다. AI와 관련해 Paul이 꼽는 pain point는 두 가지다.

- GPU를 쓰기가 너무 어렵다.
- 머신러닝 모델을 개발하기가 어렵다.

지금도 가능은 하지만 너무 어렵다. OpenCL C나 CUDA C 같은 저수준 언어로 코드를 써서 Java 문자열이나 text block에 넣거나, 읽기도 유지보수하기도 어려운 부자연스러운 Java 코드를 써야 한다.

### 기반, 라이브러리, 애플리케이션의 탑 [1:29:10]

해결 방식은 JDK에서 기반 빌딩 블록을 찾고, 그 위에 GPU 등을 활용하는 라이브러리를 만들고, 그 라이브러리로 GPU에서 도는 Java 코드를 작성하는 것이다.

이 기반은 보호된다. integrity by default 작업 덕분에 JDK는 라이브러리와 애플리케이션을 깨뜨리지 않고 내부를 자유롭게 바꿀 수 있다. Java 26에서 final 필드 변경을 제한하는 것도 그 일부이고, Paul은 "드디어 final이 final을 뜻한다"며 환호한다. 프로그램이 더 안전해지고 잠재적으로 더 빨라진다. 라이브러리 개발자가 "전동 공구를 들고 지하실로 내려가" 기반의 무결성을 해칠 수 없게 된다. 같은 보호를 라이브러리도 원하면 누릴 수 있어서, 애플리케이션이 라이브러리 내부를 망가뜨리지 못한다. 내부 API를 공개 API처럼 유지하고 싶은 사람은 없다. 그 결과가 Java로 쓰인 아름답고 안정적인 소프트웨어의 탑이다.

### Project Babylon: code reflection [1:31:16]

두 pain point가 심각해서 만든 프로젝트가 Babylon이다. 두 문제에 공통으로 필요한 것은 Java 코드를 다른 언어, 즉 Java가 아닌 외부 프로그래밍 모델의 코드로 번역하는 일이다. Java 코드를 GPU 코드로, 또는 Java 코드를 ML 모델로 바꾸는 것이다.

첫 번째 pain point부터 본다. 정수 배열의 원소를 제곱하는 평범한 Java 코드가 GPU 프로그램, 즉 kernel 역할을 한다. Java 개발자에게도 GPU 프로그래머에게도 자연스러운 코드다. 이를 NVIDIA 하드웨어용 C 방언인 CUDA C 프로그램으로 바꾸고 싶다. CUDA C를 직접 써서 text block에 넣는 방식은 피하고 싶다.

번역은 두 단계로 이뤄진다.

1. 프로그램을 reflect한다. 오늘날 리플렉션으로 볼 수 있는 메서드의 표면 정보뿐 아니라 메서드 본문의 Java 코드까지 깊게 들어간다. 그 결과 AST와 비슷한 in-memory 표현인 code model이 나온다.
2. code model을 동등한 CUDA C 프로그램으로 번역한다.

이것이 Babylon의 첫 번째 기능인 code reflection이다. 더 추상적으로 보면, 왼쪽 Java 코드는 Java 언어, VM, API가 정의하는 Java 프로그래밍 모델로 기술되고, 오른쪽 코드는 Java 플랫폼이 모르는 외부 프로그래밍 모델(여기서는 NVIDIA가 정의한 CUDA 프로그래밍 모델)로 기술된다. JDK는 CUDA를 알지 못하고, 알아서도 안 된다. CUDA를 아는 것은 탑의 중간층인 GPU 지원 Java 라이브러리다.

### Babylon과 Panama, 그리고 HAT [1:33:22]

code reflection만으로는 부족하다. 만든 CUDA C 코드로 뭔가를 해야 한다. 이미 JDK에 기능이 들어와 있는 Panama가 그 파트너다. Paul은 두 프로젝트의 관계를 이렇게 표현한다.

> Project Panama is to foreign libraries as Project Babylon is to foreign programming models.

예제로 돌아가면, code reflection으로 만든 CUDA C 코드를 Panama의 FFM API로 외부 CUDA C 컴파일러를 호출해 컴파일하고, 다시 FFM API로 CUDA 런타임을 호출해 GPU에서 실행한다. 이것이 Babylon의 두 번째 기능인 라이브러리 HAT(Heterogeneous Accelerator Toolkit)다. HAT으로 Java 코드를 작성하고 JVM에서 디버그와 테스트를 한 뒤, 성능이 필요하면 GPU에서 실행한다.

재미있는 예로 ShaderToy가 나온다. 개발자들이 화려한 시각 효과를 만드는 셰이더(OpenGL Shading Language로 쓴 특수한 kernel)를 공유하는 사이트다. HAT 아키텍트 Gary Frost는 ShaderToy에서 영감을 받아 HAT의 프로그래밍 모델을 다듬었고, 셰이더를 Java로 작성할 수 있게 했다. 데모는 "weird truchet" 효과 셰이더를 Java와 HAT으로 작성한 것이다.

- 노트북 GPU에서 실행: 초당 200프레임 이상.
- 같은 코드를 노트북 CPU에서 parallel stream으로 실행: 초당 약 25프레임으로 끊기고, 노트북이 뜨거워진다.

AI와 직접 관련은 없지만(AI에게 셰이더를 만들어 달라고 하지 않는 한), Java로 GPU를 쉽게 쓸 수 있다는 강한 시각적 증거다.

### 모델 개발: Java ONNX Script [1:36:29]

두 번째 pain point는 모델 개발이 어렵다는 것이다. 작년 JavaOne에서 Mark와 Paul은 "기어가기"를 이야기했다. Java와 Babylon으로 이미지 속 숫자를 예측하는 모델을 만들고, 상호운용 가능한 모델 형식이자 런타임인 ONNX로 실행했다. 1년 동안 단순한 CNN에서 LLM으로 첫걸음을 뗐고, 지금은 stable diffusion 모델과 함께 "아장아장 걷는" 단계라고 한다.

데모에는 세 주체가 나온다.

- 직접 만든 Java 에이전트.
- Java로 작성하고 ONNX 런타임에서 Llama 3.2 1B 가중치로 실행하는 LLM.
- Java로 작성하고 ONNX 런타임에서 Stability AI의 SD-Turbo 가중치로 실행하는 stable diffusion 모델.

에이전트가 LLM에 "사진 찍기 좋은 장소 다섯 곳"을 묻고, LLM이 목록을 돌려주면 첫 항목(Grand Canyon)을 stable diffusion 모델에 보내 이미지를 받아 화면에 표시한다. 이를 반복한다. 데모는 동료 Adam Sotona가 Babylon과 ONNX로 만들어 녹화했다. 이미지에 갑자기 펭귄이 나타나는데, 사실 stable diffusion에 보내는 메시지 끝에 "with penguins"를 붙여 놓았다. 이 모델은 Duke를 잘 그리지 못하고, Duke와 가장 닮은 동물이 펭귄이라는 농담이다. 판다를 원하면 판다로 바꿀 수도 있다.

이 프로토타입의 이름은 Java ONNX Script다. 모델을 Java로 간결하게 표현하고 ONNX 모델로 내보내 ONNX 런타임에서 실행한다. 언젠가는 Java로 모델을 작성하고 학습까지 하기를 바라지만, 지금은 학습은 대개 Python에서 한다.

### Project Detroit: 세 번째 pain point [1:38:36]

그래서 세 번째 pain point가 나온다. Java에서 Python 라이브러리를 쓰기가 너무 고되다. 이것 때문에 Detroit를 다시 만든다.

- Detroit는 2018년에 V8 기반 JavaScript 스크립팅 API 구현을 목표로 시작됐다. JavaScript를 Java 애플리케이션의 확장 언어로 쓰고, JavaScript 애플리케이션에서 Java 라이브러리를 쓰게 하려 했지만 본격적으로 진행되지 못했다.
- Java와 JavaScript를 함께 쓰려는 수요는 여전하고, AI 때문에 Java와 Python을 함께 쓰려는 수요도 크다.
- 새 Detroit는 범위를 넓혀 V8 기반 JavaScript 엔진과 CPython 기반 Python 스크립트 엔진을 포함한다. 언어를 처음부터 다시 구현하지 않고 널리 쓰이는 구현을 사용하므로 유지보수 비용이 낮고 기존 JavaScript·Python 코드와의 호환성이 좋다.
- 여기에도 Panama가 필요하다. "Panama가 외부 라이브러리를 위한 것이라면 Detroit는 외부 언어 런타임을 위한 것"이다.

Paul은 Babylon, Detroit, Panama 세 프로젝트를 두고 De La Soul의 "The Magic Number"(3)를 인용하고, OpenJDK에 프로젝트가 계속 늘어나니 오히려 Wu-Tang Clan에 가깝다는 농담을 덧붙인다. Detroit는 HAT처럼 Java 라이브러리로 개발되고, 둘 다 FFM API의 한계를 밀어붙일 것으로 예상한다. Python 스크립트 엔진과 JavaScript 엔진의 OpenJDK 저장소는 이미 GitHub에 공개돼 있다.

Paul의 결론은 이렇다. 이런 빌딩 블록과 라이브러리로 Java를 핵심 소프트웨어 단위인 ML 모델에 더 가깝게, 혹은 그 일부로 만들 수 있다. 그러면 얼굴 붉히지 않고 "Java는 AI가 필요한 모든 곳에 있다"고 말할 수 있다.

## Microsoft: AI 규모의 Java, Patrick Chanezon과 Brian Benz [1:41:53]

Microsoft Developer Relations VP Patrick Chanezon은 21년 전 Sun에 있을 때 생애 첫 발표를 한 곳이 JavaOne이었다고 회상한다.

AI는 Microsoft를 포함한 업계 전반에서 생산성과 품질을 위해 비즈니스를 바꾸고 있다. AI는 빠르고 안전하며 시간이 지나도 진화하는 분산 시스템을 잘 만드는 것, 즉 Java가 잘하는 것을 보상한다. 개발자와 AI를 둘러싼 불안도 있지만 Patrick은 Tim O'Reilly처럼 낙관적인 편이다. AI를 새로운 초능력으로 보고, 개발자의 일이 더 높은 추상화 수준으로 올라가 "에이전트의 매니저"가 되는 기회로 본다.

개발자의 AI 활용은 이렇게 진화했다.

1. 코드 완성(2023년 무렵 GitHub Copilot, Tab을 누르면 자동 완성)
2. 채팅
3. agent mode(원하는 것을 말하면 백그라운드에서 작업)
4. 코딩 에이전트(GitHub Agent HQ처럼 이슈를 에이전트에 할당하면 백그라운드에서 작업)

AI 에이전트의 정의는 단순하다. 가운데에 LLM이 있고 도구를 가지고 반자율적으로 일하며 세상에 작용하는 루프다. 이런 에이전트를 만들려면 다음이 필요하다.

- 모델: Microsoft Foundry에 1만 1천 개 이상의 모델이 있다. OpenAI, Anthropic, Mistral 등의 폐쇄형 모델과 open weight 모델을 고를 수 있다.
- 프레임워크: Spring AI, Embabel, LangChain4j(Microsoft 팀도 기여한다).
- 개발 도구: Eclipse, IntelliJ, VS Code 등 모든 도구에 GitHub Copilot을 넣고 있다.
- 실행 환경: 완전 관리형 Azure Container Apps나 Functions, 직접 관리하는 AKS.
- 데이터 계층: SQL, Cosmos DB, Oracle, 그리고 새 시맨틱 계층인 Microsoft IQ(Office 데이터용 Work IQ, 분석 데이터용 Fabric IQ, Foundry에 넣은 데이터의 색인과 검색).

GitHub에는 1억 8천만 명의 개발자가 있고, Azure에서 1,800만 개 앱이 돌며, Foundry는 분기마다 수백 조 개의 토큰을 처리한다. 전날에는 GitHub Copilot Java SDK가 공개됐다. 에이전트를 만드는 데 쓸 수 있고, Ed Burns가 전날 밤 키노트에서 소개해 달라고 메일을 보냈다고 한다.

### Brian Benz 데모: Duke's Ski Chalet [1:47:14]

Brian Benz(Principal AI Advocate)의 데모는 세 부분이다. 오래된 애플리케이션 현대화, 지능 기능 추가, 클라우드 배포다.

완성된 앱은 Java 25와 Spring Boot 3.5로 만든 웹 앱 "Duke's Ski Chalet"다. "ski trip advisor"에 목적지, 스키 종류, 예산, 실력을 입력하면 실시간 날씨 사이트에서 날씨를 가져와 현지 상황을 예측하고, 매장 상품을 추천하고, 추천 이유(reasoning)와 팁을 보여 준다. Azure Kubernetes Service와 Azure Database for PostgreSQL Flexible Server에서 컨테이너로 돈다.

원래 앱은 Java Champion Yoshio Terada가 만든 것으로, 의도적으로 현대화가 필요한 레거시로 만들었다. Java 5와 Struts 기반이고 지능 기능이 없다.

1. GitHub Copilot의 모델 선택: Brian은 Claude, OpenAI, Gemini 모델을 매일 오가며 쓰고, 모두 Copilot 구독 하나에 포함돼 있다. 로컬, 백그라운드 클라우드 에이전트, 백그라운드 로컬 에이전트, Claude Code SDK 에이전트를 현재 워크스페이스 컨텍스트로 쓸 수 있고, 각각 다른 모델을 지정해 여러 작업을 동시에 돌릴 수 있다. 모드는 ask, agent, 그리고 개발자가 중간에 개입하는 plan이 있다. MCP 도구는 292개가 연결돼 있다. 조금 느려지지만 컨텍스트가 풍부해진다.
2. GitHub Copilot app modernization 확장으로 assessment를 만든다. 클라우드 준비도, Java 업그레이드, 보안 이슈가 나온다. Java 5에서 25로의 업그레이드 같은 작업은 클릭 한 번으로 끝까지 자동 실행된다. 다른 작업은 Copilot과 더 상호작용해야 한다. plan 기능으로 업그레이드 계획을 만들고 검토하고 다듬은 뒤, 그 계획(약 2,000줄)을 프롬프트로 써서 코드를 생성한다.
3. Microsoft Foundry에서 모델을 고른다. 1만 1천 개 넘는 모델을 "agent supported", "reasoning" 능력과 OpenAI 출처로 좁힌다. compare 기능으로 GPT-5를 GPT-4, Claude Sonnet과 비교하니 품질, 안전성, 예상 비용, throughput에서 GPT-5가 앞섰다. chat completions와 responses 엔드포인트를 지원하고, 무엇보다 reasoning summary를 제공한다. 모든 모델이 제공하는 것은 아니고, GPT-5의 요약은 크지도 작지도 않아 스키 여행 추천에 딱 맞았다.
4. 배포된 모델을 채팅으로 시험할 수도 있지만 바로 코드로 간다. Java, OpenAI SDK, completions API를 고른 샘플 코드를 Copilot에 넣어 프롬프트를 만들게 했다. 프롬프트 작성에는 GPT-5.3 Codex가 낫고, 코드 생성에는 MCP 도구를 더 잘 다루는 Claude Sonnet이나 Opus가 낫다고 한다. 210줄 프롬프트가 나왔고, 몇 번의 반복 끝에 웹 UI, OpenAI 연동, PostgreSQL까지 갖춘 코드가 생성됐다. Duke 이미지를 주고 색 구성에 쓰라고 하자 그 이미지를 앱에도 넣었다.
5. AKS 배포도 같은 방식이다. plan 기능으로 배포 프롬프트를 만들면서 Azure Command Launcher for Java를 쓰라고 지정했다. 이 런처는 drop-in 대체품이라기보다 `java`를 감싸는 래퍼로, 컨테이너 환경에 맞는 JVM 플래그와 설정을 자동으로 적용한다. 컨테이너 entrypoint에서 `java`를 `jaz`로 바꾸기만 하면 된다. Copilot이 Dockerfile, YAML 파일, 셸 스크립트와 실행 명령을 만들었고, 배포가 처음부터 한 번에 성공했다.
6. 코드 안전성: 생성된 변경은 바로 코드베이스에 들어가지 않는다. IDE에서 변경 하나하나를 keep 또는 undo로 검토한 뒤 버전 관리되는 저장소에 push한다. IDE 안의 버전 관리와 GitHub의 git이라는 두 겹의 안전장치가 있다.

Patrick이 덧붙인다. 에이전트는 개발뿐 아니라 배포와 운영 등 소프트웨어 생애주기 전반에 쓰이고, Microsoft 여러 팀이 SRE agent를 쓴다. Microsoft는 agentic DevOps 전환 중이다.

- 글로벌 엔지니어링 조직의 93%가 GitHub Copilot을 쓴다.
- 지난 18개월 동안 GitHub에서 가장 많이 기여한 주체가 GitHub Copilot이다.
- Microsoft는 프로덕션에서 JVM 250만 개를 운영하는 대형 Java 조직이다. Starbucks, Daimler, Adobe 같은 고객도 Azure에서 Java를 쓴다.

Patrick은 `jaz`가 특히 마음에 든다고 한다. Sun 시절에는 JVM 플래그를 물어보려면 특정 동료에게 전화해야 했는데, 이제는 `jaz`가 알아서 해 준다.

## 키노트 마무리: Chad Arimura [2:00:08]

Chad가 다시 올라와 Microsoft에 감사를 전하고, 키노트에서 셀카를 깜빡한 Josh Long의 요청을 들어준다. 연사들이 무대에 모여 "Say Java"를 외치며 사진을 찍는다. Josh는 딸에게 "봐, 사람들이 내 말을 들어 줘"라고 보여 주려고 셀카를 찍는다고 말한다.

후원사는 Microsoft, JetBrains, NVIDIA, Azul, Heroku, webforJ 등이다. 행사 안내도 이어진다.

- 모바일 앱으로 세션을 확인한다.
- Hack Haus: 화요일 오후 2시부터 Duke's Meals & More 텐트에서 열린다. 노트북을 가져와 즉석 그룹을 만들고 실제 문제를 풀며 서로 배운다.
- JavaOne Run: 다음 날 오전 7시.
- Mentor Hub: Java 경력 구축을 돕는 전문가와 만난다.
- dev.java에서 세션 그리드를 본다.
- 화요일과 수요일에는 파빌리온에서 저자 사인회가 있다.
- 다음 날 저녁 San Carlos의 Devil's Canyon Brewing에서 파티가 열린다.

## 라이브 스트림 후속: parallelism과 concurrency, 릴리스 주기 [2:02:38]

스튜디오로 돌아와 Nicolai Parlog와 Billy Korando가 채팅 질문을 다룬다.

### Parallel stream은 platform thread를 쓴다

질문은 parallel stream이 platform thread를 쓰는지 virtual thread를 쓰는지였다. 답은 platform thread다. "virtual thread가 그렇게 좋은데 왜?"라는 후속 질문에 답하려면 parallelism과 concurrency를 구분해야 한다.

- Parallelism: 특정 문제를 여러 하위 작업으로 나눠 각자 일부를 풀고 다시 합친다. 목적은 wall-clock 시간을 줄이는 것이고, 보통 CPU를 계속 바쁘게 만든다.
- Concurrency: 서로 다른 일이 거의 무작위로 동시에 일어난다. 예를 들어 요청이 도착하는 시점은 통제할 수 없다. 백엔드 요청은 DB나 다른 서비스를 기다리며 자주 멈춘다.

virtual thread는 주로 concurrency를 위한 것이다. 자주 멈추는 작업에서만 빛나고, 아무도 기다리지 않는 CPU 집약 작업에서는 이점이 없다. parallel stream은 병렬 계산을 위한 것이라 platform thread를 계속 쓴다. 같은 이유로 모든 thread pool이 virtual thread나 structured concurrency로 바뀌지는 않는다.

stream 안에서 멈추는 작업을 하거나 다른 이유로 virtual thread를 쓰고 싶다면 Stream Gatherers를 쓰면 된다. `Gatherers` 클래스에는 미리 만든 gatherer가 여럿 있고, 그중 `mapConcurrent`가 virtual thread를 띄운다. 작업 단위 하나마다 thread 하나를 쓰는 게 알고리즘상 가장 단순한데 작업 단위가 10만 개라면, platform thread 10만 개는 곤란해도 virtual thread 10만 개는 괜찮다.

Billy는 경험칙을 정리한다. CPU 집약 작업이면 platform thread, 다른 서비스 호출처럼 대기가 있으면 virtual thread다. Nicolai는 이 기준이 엄격하지는 않다고 덧붙인다. 대기가 전혀 없는 CPU 집약 작업을 virtual thread에서 돌려도 큰일은 나지 않는다(극단적인 경우 thrashing 정도). 반대로 platform thread에서 블로킹하는 thread가 점점 늘어나는 쪽이 더 아프다. 드문 경우라면 어느 쪽이든 괜찮으니 자연스러운 쪽을 고르면 된다.

### JDK 26의 virtual thread pinning 개선

Billy는 JEP 수준 아래의 JDK 26 변경 하나를 소개한다. 한 virtual thread가 어떤 클래스의 초기화에 의존하고 다른 virtual thread가 그 클래스를 초기화하는 중인데, 서로 의존 관계가 얽히면 deadlock 비슷한 문제가 생길 수 있었다. JDK 26부터는 클래스 초기화를 기다리는 virtual thread가 pinning된 채로 남지 않고 unmount된다. JDK 24에서 synchronized 블록 안의 unmount를 해결한 큰 개선에 이은 작업이다.

Nicolai는 이것이 6개월 주기의 장점이라고 말한다. virtual thread 같은 기능을 "앞으로 개선할 점이 있다"는 단서와 함께 내보내도 개선이 6개월마다 들어온다. 예전처럼 2~3년 동안 차선의 상태로 남지 않는다.

### 1년 주기, 그리고 버전 번호를 연도에 맞추자는 의견 [2:08:11]

채팅에는 6개월 주기를 1년으로 바꾸자는 의견도 있었다. Nicolai는 두 가지로 나눠 답한다.

- 릴리스 간격을 늘리는 것: 좋은 이유가 없다. 6개월이 잘 작동하고, 프리뷰와 피드백, 변경의 순환이 1년 주기에서는 느려진다.
- 버전 번호를 연도에 맞추는 것: 흥미로운 문제다. 2025년(JDK 25)에 한 번, 2026년(JDK 26)에 한 번 기회가 있었다. Nicolai는 개인적으로 가치가 있다고 본다. 기술에 밝지 않은 사람에게 "지금이 2032년인데 아직 Java 27을 쓴다면, 그게 2027년 것이다"라고 설명하기 쉽다.

진짜 문제는 1년에 두 번 나오는 릴리스가 둘 다 같은 무게의 major 릴리스로 보여야 한다는 점이다. Java 언어 명세 변경은 major 릴리스에서만 가능하고, 두 릴리스 모두 major라는 점이 분명해야 한다. 2026.03과 2026.09 같은 방식이면 하나가 다른 것의 minor 업데이트처럼 보인다. Billy는 연도와 월을 쓰는 방식이 처음 6개월 주기를 도입할 때 실제로 제안됐다고 말한다. 그대로 갔다면 9에서 18.3으로 점프했을 것이다. 그는 semantic versioning을 좋아해서 지금 결정에 만족한다.

Nicolai는 이 논의가 이미 한 번 있었고 몇 달 동안은 연도 방식이 의도된 계획이었던 적도 있다고 한다. JCON에서 누군가 이 질문을 했을 때 처음에는 "이미 논의가 끝났다"고 답했다가, 생각해 보니 작지만 많은 사람의 대화에 오래 쌓이는 가치가 있겠다고 느껴 Mark Reinhold에게 물었다. Mark의 답은 "아니다, 이미 논의했고 바뀐 건 없다"였다. Nicolai는 이제 모두 6개월 주기와 프리뷰 기능에 익숙해졌으니 이 작은 변경의 비용은 예전보다 싸졌다고 생각하지만, 결정은 그대로다.

## NVIDIA 인터뷰: Chad Arimura와 Ikroop Dhillon [2:12:11]

![스튜디오에서 Chad Arimura와 대담하는 NVIDIA의 Ikroop Dhillon](../slides/62_3fLCOqpIfI0/132m50s.jpg)

Ikroop은 NVIDIA에서 developer relations를 이끌며 Oracle 애플리케이션 팀과 Java DevRel 팀에 NVIDIA AI 스택의 가치를 전하는 일을 한다.

### 하드웨어 회사가 아니라 소프트웨어 회사

Chad는 GeForce 그래픽 카드로 NVIDIA를 기억하는 사람이 많다며, 소프트웨어 엔지니어가 하드웨어 엔지니어의 두 배라는 이야기에 놀랐다고 말한다. Ikroop은 NVIDIA가 수천 개 기업을 지원하고, 모델을 최적화하는 소프트웨어와 헬스케어, 금융, 미디어·엔터테인먼트 같은 산업별 문제에 집중한다고 설명한다. 어려운 문제를 골라 풀고, 그 해법을 개발자용 라이브러리와 SDK로 만든다. 라이브러리가 수백 개다.

### NIM, Nemotron, open weight

- NIM은 최신 오픈소스 모델과 Nemotron 모델을 컨테이너화하고 최적화한 것이다. Ikroop은 NIM을 "여러분의 R&D 팀"이라고 표현한다. 모델이 특정 하드웨어에서 최고 성능을 내도록 만드는 데 자원을 쓸 필요가 없고, 보안과 엔터프라이즈 준비가 돼 있으며 엔터프라이즈 지원도 있다. 클릭으로 배포할 수 있고 Spring AI, LangChain4j, Embabel과 연동된다.
- Nemotron은 frontier 모델 제품군이다. 1,200억 파라미터의 Nemotron 3 Super가 지난주 공개됐다. 엔터프라이즈 문서 이해용 Nemotron VL, speech-to-speech용 Nemotron voice chat이 있다. voice chat은 사용자가 말 중간에 "멈춰, 다른 얘기 할게"라고 할 때 그 뉘앙스를 이해하고 추론을 적용한다.
- open weight 여부를 묻자 Ikroop은 가중치뿐 아니라 학습 데이터와 레시피까지 공개한다고 답한다. 목표는 모든 것을 커뮤니티와 공유하는 것이다.

### 학습과 추론

Chad는 GPU가 frontier 모델 회사의 학습용이라고 생각하는 개발자가 많지만, 엔터프라이즈 워크로드 대부분은 모델을 호출하거나 비공개 모델을 돌리는 추론이라고 짚는다. Ikroop은 학습도 중요하지만 엔터프라이즈에는 추론이 매우 중요하다고 답한다. 최근 Groq LPU 통합 관련 발표도 있었고, 소프트웨어 스택 전체가 배포된 모델의 추론이 빠르게 scale up과 scale out되도록 최적화하는 데 맞춰져 있다.

### GTC 발표 [2:16:15]

같은 주에 San Jose에서 GTC가 열렸다. Jensen Huang의 키노트에는 Nemotron frontier 모델, OpenClaw를 엔터프라이즈에서 안전하게 쓰기 위한 협력(OpenClaw 사용량과 다운로드가 급증하고 있다), NeMo 서비스, 가속 데이터 처리 스택이 담겼다. Ikroop은 데이터가 AI의 연료라고 다시 강조한다. 정형 데이터는 ground truth이고 비정형 데이터는 맥락이며, 엔터프라이즈 데이터의 90%가 비정형이다. cuVS 같은 라이브러리가 영상, 문서, 이메일 같은 비정형 데이터로 RAG 파이프라인을 가속한다.

Chad가 "OpenClaw가 이메일을 몽땅 지우지 않게 해 줄 수 있느냐"고 농담하자 Ikroop은 작업 중이라며 "NemoClaw"를 언급한다.

### NVIDIA의 문화

Jensen Huang에게 직속 보고자가 수십 명에서 수백 명이라는 이야기, 언제든 이메일이나 전화를 할 수 있다는 이야기가 나온다. Ikroop은 NVIDIA가 큰 회사지만 스타트업처럼 일한다고 말한다. 핵심 원칙은 "mission is the boss"다. 고객이나 파트너가 어려운 문제를 겪고 혁신할 여지가 있으면 조직을 가로질러 자원을 모은다.

### Oracle과의 협력 [2:19:39]

- OCI Generative AI 서비스가 지난주 Nemotron 3 Super를 day-0 런치 파트너로 출시했다.
- Oracle AI Database가 cuVS로 벡터 검색을 가속한다. lighthouse 고객과 작업 중이며 관련 블로그 글도 나왔다.
- Oracle AI Data Platform에 cuDF를 통합해 가속 데이터 파이프라인 전체를 지원한다.
- OCI 콘솔에서 NIM, SDK, 라이브러리를 쓸 수 있다. GPU를 쓴 만큼만 비용을 내며 소프트웨어를 활용할 수 있다.
- 고객 사례로 Sky TV가 경로 최적화 알고리즘 cuOpt를 도입해 차량(EV) 운영 경로를 최적화했고, 천 배 이상의 성능 향상을 보고 있다. 모두 Oracle Cloud와 NVIDIA 기술 위에서 돌고, Chad는 "아마 Java도 어딘가에 있을 것"이라고 덧붙인다.

## 정리

- JDK 26은 변경 폭이 큰 언어 기능보다 플랫폼을 다지는 기능이 중심이다. `--illegal-final-field-mutation=deny`로 테스트해서 리플렉션으로 final 필드를 바꾸는 코드를 미리 찾아 두는 것이 좋다. G1 처리량 개선, GC와 무관한 AOT 캐시, HTTP/3 클라이언트, JIT의 auto-vectorization 확대는 업그레이드만으로 얻는다.
- Java는 이미 AI 시스템의 연결과 운영 계층을 맡고 있다. Uber는 초당 4천만 건 이상의 예측을 10명 미만의 팀이 Java로 운영하고, GPU 도입 후에는 JVM과 Triton 서빙을 분리하고 스레드와 GC를 튜닝해 10~100배 늘어난 트래픽을 감당했다.
- 엔터프라이즈 AI는 Java의 익숙한 패턴으로 설계하면 된다. 구조화 출력을 타입에 매핑하고, confidence 임계값 아래는 사람 검토 큐로 보내고, retry, circuit breaker, tracing, 감사 로그를 그대로 적용한다. AI 결과는 제안으로 다루고 최종 승인은 사람이 하며, 쉽게 되돌릴 수 있어야 한다.
- 도메인 판단이 중요한 점수(예: 긴급도)는 LLM에 묻기보다 사람이 평가한 과거 데이터로 작은 모델을 직접 학습하는 것이 낫다. Deep Netts(학습), DJL(추론), LangChain4j와 Spring AI(에이전트)로 Java 안에서 처리할 수 있다.
- Oracle의 장기 방향은 Babylon(code reflection과 HAT으로 Java 코드를 GPU와 ML 모델로 번역), Panama(외부 라이브러리), Detroit(V8과 CPython 런타임)를 묶어 Java가 모델 자체에 다가가는 것이다. 동시에 Helidon은 JDK 버전과 주기를 맞추고, JavaFX, VS Code 확장, Helidon이 Oracle Java Verified Portfolio로 상용 지원을 받는다.
- 동시성 선택 기준: CPU 집약 병렬 작업은 platform thread(parallel stream), 대기가 잦은 동시 작업은 virtual thread나 `Gatherers.mapConcurrent`를 쓴다. 기준이 엄격하지는 않으니 드문 경우라면 자연스러운 쪽을 고르면 된다.
