---
index: 56
id: 38LLdQtxdhI
title: "How to (Re)start Your Java Journey in 2026"
title_ko: "2026년, Java 여정을 (다시) 시작하는 법"
speakers: ["Richard Fichtner (XDEV Software GmbH)"]
type: talk
category: tools
tags: ["Java Ecosystem", "Virtual Threads", "OpenRewrite", "GraalVM Native Image", "JDK Distributions", "Spring AI", "LangChain4j", "Java User Groups"]
tldr: "Java를 처음 배우거나 오랜만에 돌아온 개발자를 위해 2026년 생태계의 선택지(빌드 도구, 프레임워크, JDK 배포판), 최신 언어 기능, OpenRewrite 기반 마이그레이션, AI 연동, 개발자 경험을 훑고, 결국 기술보다 사람과 커뮤니티가 먼저라는 메시지로 마무리한 입문 가이드."
---

## 개요

Richard Fichtner는 20년 넘게 풀스택 Java를 해 온 개발자로, 독일에서 Java 전문 컨설팅 회사 XDEV Software를 운영한다. Java Champion, IBM Champion, Oracle ACE Pro, Jakarta EE Ambassador이며, JUG Oberpfalz를 이끌고 JCON 컨퍼런스를 공동 주최한다. 발표는 청중 확인으로 시작했다. Java가 처음인 사람은 없었고, 다른 일을 하다 Java로 돌아온 사람과 상사나 동료에게 Java를 더 쓰자고 설득하고 싶은 사람, 그리고 교육자들이 자리를 채웠다.

이 발표는 Adam Bien과 함께 연 "Java Hater's Meetup"에서 출발했다. PHP, C#, Go, Python, Rust 등 다른 커뮤니티 개발자들을 불러 Java에서 싫은 점을 마음껏 불평하게 하고, 몇 주 뒤 그 문제들을 요즘 Java로 어떻게 푸는지 보여줬다. 결과적으로 "종교적인" 이유를 뺀 실제 문제는 대부분 현대 Java로 해결할 수 있었다. 불만을 가진 사람들은 대개 Java 8 혹은 그 이전 세계에 머물러 있었다. 그래서 이 발표는 "새로운 Java 세계"를 짧은 시간에 최대한 많이 보여주는 것을 목표로 한다.

구성은 Java의 강점과 선택의 고통(빌드 도구, 프레임워크, Jakarta EE, JDK 배포판), GraalVM Native Image, Java의 진화와 학습 자료, 가상 스레드, OpenRewrite 마이그레이션, Java와 AI, 개발자 경험, 그리고 사람과 커뮤니티 순이다. 결론은 "People first, technology second"다.

## 발표자와 XDEV의 도구 [02:06]

Fichtner의 20년 미션은 Java를 더 쉽게 쓰도록 도구를 만드는 것이었다. 대표적인 결과물이 XDEV Swing Builder 6 "Oak"다. Access, FoxPro, VB, Delphi 같은 4GL 도구처럼 편하게 Java 데스크톱 데이터베이스 애플리케이션을 만들 수 있는 WYSIWYG UI 빌더이며, 버전 6부터 무료로 상업적 사용이 가능하다. Swing용으로 시작해 JavaFX용, 이후 Vaadin용 도구로 이어졌다.

## Java의 강점과 선택의 고통 [03:05]

슬라이드는 Java의 장점을 다섯 가지로 정리했다.

- Static types
- Ecosystem
- Standards
- Maven Central
- Releases on the clock

특히 Maven Central을 강조했다. 아티팩트를 요청하면 언제나 같은 아티팩트를 결정적으로 받을 수 있는 중앙 저장소가 있고, 그 덕에 재현 가능한 빌드가 가능하다. 모든 생태계가 이런 걸 갖고 있지는 않으니 감사해야 한다고 했다. 또 6개월마다 정확히 릴리스가 나오며, 발표 당일이 바로 Java 26 출시일이었다.

반면 Java Hater's Meetup에서 확인한 문제는 "선택의 고통(agony of choice)"이다. Java에는 무엇이든 하나만 있지 않다.

- **빌드 시스템**: Maven, Gradle, Bazel, Apache Ant 등. 어느 쪽이 낫다고 싸울 생각은 없다고 했다. 오히려 Maven과 Gradle이 서로에게서 배우며 혁신을 이끈다. 도구가 하나뿐이면 혁신은 느려진다.
- **클라우드 네이티브 프레임워크** [04:10]: Helidon, Micronaut(둘 다 Oracle), Spring Boot, Quarkus, Open Liberty. 선택지가 많다는 건 좋으면서 동시에 나쁘다.
- **Jakarta EE**: 표준 자체는 좋다. 그런데 구현체 벤더가 너무 많다. 슬라이드에는 Oracle WebLogic Server, Red Hat JBoss EAP, WildFly, Payara, Apache TomEE, Open Liberty, Primeton AppServer, TongWeb, Apusic, Tmax JEUS, WebOTX, RockyAS, xigemaAS 등 수많은 로고가 담겼다. 처음 시작하는 사람은 어디서부터 손대야 할지 당황한다. 이 역시 혁신의 원동력이지만, 입문자에게는 해결해야 할 과제다.

![Jakarta EE 구현체 벤더 로고들](../slides/56_38LLdQtxdhI/05m00s.jpg)

"어떤 걸 추천하냐면, 항상 Oracle 제품을 쓰세요"라는 농담으로 청중을 웃긴 뒤 OpenJDK로 넘어갔다.

## OpenJDK 배포판 [05:40]

OpenJDK도 같은 구조다. JEP라는 표준화 프로세스로 새 기능과 동작을 정의하고, 누구나 구현할 수 있다. 실제로 여러 회사가 OpenJDK 빌드를 내놓고 있으며 기본적으로 서로 호환된다. 슬라이드(출처 whichjdk.com)에는 Azul, Temurin(Adoptium), Liberica JDK, Oracle Java, IBM, Red Hat, AWS, Microsoft, SapMachine, GraalVM 등이 나왔다.

![OpenJDK 배포판들](../slides/56_38LLdQtxdhI/06m05s.jpg)

"자기가 어떤 JDK 배포판을 쓰는지 아는 사람?" 하고 물었을 때 손을 든 사람은 몇 명뿐이었다. 발표자는 이를 좋은 신호로 봤다. 대부분의 경우 상관이 없고, 모두 잘 동작하기 때문이다. 다만 특별한 요구가 있으면 골라야 한다.

- 실시간 처리나 아주 큰 힙이 필요하면 특수 GC를 가진 Azul
- Azure에서 돌린다면 Microsoft 빌드, AWS라면 AWS 빌드
- 완전히 다른 런타임 특성을 원하면 IBM OpenJ9. 다른 배포판은 대부분 HotSpot을 쓰지만 OpenJ9은 별개의 JVM 구현이다. 좋을 수도 나쁠 수도 있다.

배포판 교체는 두 시간이면 시험해 볼 수 있다. 다른 JDK로 애플리케이션을 돌려 보고 메트릭을 비교하면 된다.

투자 안정성 측면에서도 장점이 있다. 모든 디지털 자산을 한 회사에 걸면 벤더 락인이 생기지만, Java에는 Oracle, IBM, 독일의 SAP, Microsoft, 중국의 Alibaba까지 있다. Java의 미래가 어떻게 흘러가든 괜찮을 것이라는 점이 발표자에게는 큰 안도감이다.

## GraalVM Native Image [08:10]

GraalVM에는 여러 기능이 있지만 그중 Native Image 하나만 소개했다. Native Image는 Java 코드를 빌드 시점에 AOT(ahead-of-time)로 컴파일해 네이티브 실행 파일을 만드는 기술이다. 사실상 C 프로그램 같은 결과물이 나온다.

![GraalVM Native Image 개념](../slides/56_38LLdQtxdhI/09m00s.jpg)

일반적인 Java 실행 환경에는 JVM, 항상 돌면서 상황을 관찰하고 네이티브 코드로 컴파일하는 JIT 컴파일러, 모니터링·조작용 에이전트, 리플렉션이 있다. 훌륭한 기술이지만 "괴물(beast)"이기도 하다. 함수(FaaS)나 커맨드라인 프로그램처럼 작고 빨리 뜨며 RAM을 적게 쓰는 것이 필요할 때는 Native Image로 같은 코드를 컴파일 방식만 바꿔 네이티브 코드로 만들 수 있다. Oracle이 만들었고 무료이며, 원하면 지원 계약도 맺을 수 있다.

## AI 이야기 한 컷: MCP 서버 벤치마크 [09:24]

AI 이야기는 짧게 하겠다며 한 가지 연구를 소개했다. 여러 언어로 구현한 MCP 서버의 평균 지연 시간을 비교한 벤치마크다(출처: tmdevlab.com의 mcp-server-performance-benchmark, 발표자는 저자를 Tiago Mendes로 언급).

![Multi-Language MCP Server Performance Benchmark](../slides/56_38LLdQtxdhI/09m45s.jpg)

| 언어 | 평균 지연 시간 |
|---|---|
| Java | 0.84ms |
| Go | 0.86ms |
| Node.js | 10.66ms |
| Python | 26.45ms |

MCP 서버는 결국 REST 서버와 비슷하고, Java는 그런 비즈니스 애플리케이션을 오래 잘해 왔으니 좋은 결과가 나온 것이 놀랍지 않다는 해석이다.

## Java의 진화와 실행 방식의 변화 [09:45]

예전에는 Java 개발이 느긋했다. 4~5년마다 새 릴리스가 나오면 배우고 다시 쉬면 됐다. 이제는 2년마다 LTS가, 6개월마다 새 기능이 나온다. 슬라이드의 차트(출처 Oracle 블로그 "The Arrival of Java 25")는 버전별로 포함된 JEP 수를 보여준다.

| JDK | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| JEP 수 | 56 | 91 | 12 | 17 | 8 | 5 | 16 | 14 | 17 | 14 | 9 | 7 | 6 | 15 | 12 | 12 | 24 | 18 |

![JDK 버전별 JEP 수와 릴리스 주기](../slides/56_38LLdQtxdhI/11m35s.jpg)

JDK 8(2014년 3월)과 9(2017년 9월) 사이에는 3년 넘는 간격이 있었지만, 이후 3월·9월마다 규칙적으로 릴리스가 나왔고 LTS(상용 지원) 간격은 3년에서 2년으로 줄었다.

프리뷰 기능도 강조했다. 6개월마다 새 버전이 나오면 직접 써 보고 피드백할 수 있다. 직함이나 프로그램 가입 없이 메일링 리스트에만 가입하면 된다. 다른 어디에서도 이런 기회는 없다며, 운영 중인 애플리케이션으로 Java 26을 시험해 보고 필요한 것을 알려 달라고 했다. 다만 좋은 지원 계약이 없다면 Java 26을 운영 환경에 쓰지는 말라고 덧붙였다. "컨퍼런스에서 어떤 사람이 Java 26 당장 쓰라고 했다"고 하지 말라는 것이다.

### 간소화된 Hello World [11:32]

교육자 서밋에서 Java를 더 쉽게 접근하게 만드는 방법을 논의했다고 한다. 기존 Hello World는 이렇다.

```java
public class Hello{
    public static void main(final String[] args){
        System.out.println("Hello World");
    }
}
```

슬라이드는 그 아래에 새 방식(인스턴스 main 메서드와 `IO` 클래스)을 나란히 놓는다. 클래스 선언, `public static`, `String[] args`가 모두 사라졌다.

```java
void main() {
    IO.println("Hello World");
}
```

비즈니스 소프트웨어 개발자는 "어차피 프레임워크가 만들어 준다"고 하겠지만, 입문자에게 static, final, String 배열이 무엇인지부터 설명하지 않아도 된다는 점이 중요하다. 발표자 개인에게는 스크립트 작성에 특히 반가운 변화다. bash 스크립트 대신 Java로 스크립트를 짜면 Windows용과 POSIX(Mac, Linux)용을 따로 만들 필요 없이 한 파일로 모든 머신에서 돌릴 수 있다. Cay Horstmann이 이 주제로 핸즈온 세션을 진행한다고 안내했다.

### 데모: 컴파일 없이 실행 [12:34]

PowerShell에서 Java 25.0.2로 짧은 데모를 보였다.

```text
> cat Hello25.java
void main() {
        IO.println("Hello World - Java 25");
}

> java Hello25.java
Hello World - Java 25
```

청중에게 "무엇을 빼먹었는지 봤냐"고 묻고는, 컴파일을 하지 않았다고 짚었다. 소스 파일을 바로 실행하면 컴파일이 뒤에서 처리된다. 접근성 면에서도, 스크립트 용도로도 아주 좋다는 평가다.

## 가상 스레드: 게임 체인저 [13:40]

Java 21 이상을 쓰는 사람은 청중의 3분의 1 정도였다. 나머지에게 업그레이드할 이유로 가상 스레드를 제시했다. 슬라이드 문구는 "Virtual Threads make it easy to write high-performance apps"다.

발표자는 리액티브 프로그래밍을 싫어한다고 고백했다. 디버깅도 어렵고 이해하기도 어렵다. 청중 중에도 리액티브를 좋아한다는 사람은 없었다. 가상 스레드를 쓰면 1995년처럼 평범하게 코드를 쓰면서도 고성능 애플리케이션을 만들 수 있다.

동작 원리는 이렇다. 파일, 로그, 화면, 네트워크 호출, 데이터베이스, ChatGPT 같은 AI 호출까지 모든 블로킹 I/O에서 가상 스레드는 언마운트되어 다른 일을 할 수 있고, 이를 개발자가 직접 관리할 필요 없이 JVM이 처리한다. 만능은 아니다. CPU를 계속 쓰는 게임 같은 워크로드에는 적합하지 않다. 하지만 사용자 입력을 받아 웹 서비스를 호출하고 DB에 가는 비즈니스 애플리케이션에는 딱 맞는다. 슬라이드도 "Virtual Threads are best suited for code that involves blocking. That's most business apps."라고 정리한다.

장점은 다음과 같다. 슬라이드 "Benefits of Virtual Threads"의 첫 항목은 "Keep using the Imperative Programming Model"이고, 그 아래로 "Easier to write / understand / debug code"가 이어진다.

- 예전처럼 코드를 쓸 수 있어 작성, 이해, 디버깅이 쉽다.
- 기술적 관심사와 도메인 로직을 분리할 수 있다. 도메인 모델에 Mono, Flux 같은 타입이 섞여 오염되지 않는다.
- 순수 Java만 쓰므로 의존성이 줄고 공격 표면도 줄어든다.
- 기존 Thread API와 호환된다.

마지막이 핵심이다. Java는 하위 호환성에 큰 자부심을 갖고 있고, 기존 코드와 새 코드의 차이는 호출하는 메서드 하나뿐이다.

```java
// 기존 코드
ExecutorService pool = Executors.newFixedThreadPool(10);

// 새 코드
ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();
```

Spring이나 Quarkus 같은 프레임워크를 쓴다면 설정 한 줄로 켤 수 있다. JDK 교체처럼 두 시간이면 시험할 수 있고, 그것만으로 20~30% 빨라질 수도 있다. 같은 머신에서 더 많은 것을 돌릴 수 있으니 비용이 줄고, "지구를 구했다"고 말할 수도 있다. 단, Java 21이 필요하다.

그 외 중요한 기능들은 슬라이드로 정리했다.

| 기능 | JEP |
|---|---|
| Virtual Threads | JEP 444 |
| Records | JEP 359 |
| Sealed Classes | JEP 409 |
| Stream Gatherers | JEP 485 |
| Text Blocks | JEP 378 |
| Pattern Matching | JEP 394, 433 |
| Switch Expressions | JEP 361 |

## 최신 Java를 따라가는 자료 [17:15]

- **책**: Venkat Subramaniam의 *Cruising Along with Java: Modernize and Modularize with the Latest Features* (Pragmatic Programmers).
- **Java Version Almanac** (javaalmanac.io): 각 Java 버전과 상태(LTS, EOL, DEV)를 표로 보여주고, "Compare API to" 열에서 출발 버전을 고르면 두 버전 사이의 모든 변경 사항을 볼 수 있다. 예를 들어 Java 21에서 25로 가려면 Java 25 행에서 21을 클릭한다. 발표자는 Swing을 검색해 보며 Swing에도 여전히 새 변경이 들어가고 있음을 보였다. 덧붙여 IntelliJ 같은 JetBrains 제품도 Swing 애플리케이션이라 모르는 사이에 Swing을 쓰고 있는 셈이라고 했다.
- **java.evolved** (javaevolved.github.io): Bruno Borges가 만든 사이트로, Java 8부터 Java 25까지 112개의 모던 패턴을 옛 코드와 새 코드로 나란히 보여준다. 예를 들어 생성자, getter, equals/hashCode/toString을 손으로 쓴 `Point` 클래스가 `public record Point(int x, int y) {}` 한 줄이 된다. 동료를 설득할 때 보여주기 좋다며 "개발자를 위한 ASMR"이라고 표현했다.
- **JAVAPRO** (javapro.io): 커뮤니티 필진의 경험과 생태계 소식을 담은 매거진.
- **dev.java**: Oracle Java DevRel 팀의 공식 자료. Getting Started, Collections, Stream API, Gatherer API, Virtual Threads 같은 튜토리얼과 뉴스, 이벤트 정보가 있다.

## OpenRewrite로 업그레이드 비용 낮추기 [20:00]

자료를 알아도 대부분은 아직 Java 21에 있지 않다. 상사에게 "비싸다"는 말을 듣지 않고 업그레이드할 방법으로 OpenRewrite를 소개했다. OpenRewrite는 대량의 코드를 결정적으로(deterministic) 변경하는 도구다.

### 예시: JUnit 4에서 5로 [21:00]

JUnit 4의 `@Test(expected = ...)` 요소는 JUnit 5에 없으므로 `assertThrows` 호출과 람다로 옮겨야 한다. 슬라이드(출처: Tim te Beek, Introduction to Moderne's OpenRewrite)의 예시는 다음과 같다.

```java
// Before
@Test(expected = NoSuchBeanDefinitionException.class)
public void testLocalSchedulerEnabled() {
        assertFalse(context.getEnvironment().containsProperty("kubernetes_service_host"));
        assertFalse(CloudPlatform.CLOUD_FOUNDRY.isActive(context.getEnvironment()));
        context.getBean(Scheduler.class);
}

// After
@Test
public void testLocalSchedulerEnabled() {
        assertThrows(NoSuchBeanDefinitionException.class, () -> {
                assertFalse(context.getEnvironment().containsProperty("kubernetes_service_host"));
                assertFalse(CloudPlatform.CLOUD_FOUNDRY.isActive(context.getEnvironment()));
                context.getBean(Scheduler.class);
        });
}
```

자동 리팩터링이 원래 내용을 `assertThrows`의 람다 인자로 옮기고, 기존 코드 스타일에 맞춰 포맷까지 맞춘다. "JUnit 4 어노테이션을 만나면 이렇게 바꿔라"를 레시피로 만들 수 있고, 테스트를 마친 레시피는 저장소 전체, 나아가 수백만 개 저장소에 똑같이 적용할 수 있다. 결정적이기 때문에 많은 AI 도구도 먼저 OpenRewrite를 돌려 일을 줄인다고 한다.

### LST: AST보다 많은 정보 [22:01]

비결은 마법이 아니라 AST보다 정교한 코드 표현인 LST(Lossless Semantic Tree)다. 20년 전 XDEV IDE의 코드 자동 완성을 만들 때 AST로 변수와 표현식을 식별했는데, LST는 그보다 훨씬 많은 정보를 담는다. 공백까지 보존하므로 레시피를 적용해도 포맷이 그대로 유지된다. 슬라이드의 그래프조차 노드가 다 들어가지 않을 정도로 정보가 많다.

![LST와 다른 코드 표현 비교](../slides/56_38LLdQtxdhI/22m15s.jpg)

### 버전·프레임워크 마이그레이션 [23:04]

Java 17로 가는 레시피의 before/after 예시는 박싱 타입 생성자를 `valueOf`로 바꾸는 것이다.

```java
// Before
Boolean bool = new Boolean(true);
Byte b = new Byte("1");
Character c = new Character('c');
Double d = new Double(1.0);
Float f = new Float(1.1f);
Long l = new Long(1);
Short sh = new Short("12");
short s3 = 3;
Short sh3 = new Short(s3);
Integer i = new Integer(1);

// After
Boolean bool = Boolean.valueOf(true);
Byte b = Byte.valueOf("1");
Character c = Character.valueOf('c');
Double d = Double.valueOf(1.0);
Float f = Float.valueOf(1.1f);
Long l = Long.valueOf(1);
Short sh = Short.valueOf("12");
short s3 = 3;
Short sh3 = Short.valueOf(s3);
Integer i = Integer.valueOf(1);
```

아직 17에 있지 않다면 25로 가기 전에 17부터 하라고 권했다. 컴파일된다고 런타임 특성이 같다는 보장은 없으니 반드시 테스트를 갖추라는 경고도 붙였다. 대부분은 더 좋아지지만 애플리케이션에 따라 다르다. Java 25로 가는 레시피도 있다.

버전만이 아니다. "Framework Migrations" 슬라이드에는 Quarkus, Micronaut, Open Liberty, Spring Boot, Helidon MP, JUnit 5·6 로고가 함께 놓였다. Spring Boot 3에서 4로 가는 흔한 경우 외에도, 프레임워크 자체를 바꾸는 데 쓸 수 있다. 회사가 Spring Boot 기반 회사를 인수했는데 자신들은 Helidon을 쓴다면, 두 스택을 유지하는 대신 Spring Boot 앱을 Helidon으로(혹은 반대로) 옮길 수 있다. 팀 전체가 같은 지식을 공유하게 되니, 휴가 중에 "Spring Boot 서비스 고쳐 달라"는 전화를 받을 일도 없다. 슬라이드에 나온 레시피 예시는 다음과 같다.

- Migrate to JUnit 6
- Migrate to Spring Boot 3.x / Spring Boot 1에서 2로
- Migrate to Quarkus 2, Micronaut 4
- Migrate to SLF4J, Use SLF4J Parameterized Logging
- Automating Maven dependency management
- Hamcrest에서 AssertJ로, JUnit Asserts에서 AssertJ로
- Migrate to Jakarta EE 10.0

비용이 무서워 업그레이드를 미루던 고객에게 쓸 아이디어가 목록만 봐도 넘쳐났다고 한다. 방법은 간단하다. 프로젝트를 체크아웃하고 OpenRewrite를 돌린 뒤 Git으로 변경 사항을 보고, 테스트를 돌리고, "새 버전이 됐다"고 보여준 다음 결정은 다른 사람에게 맡긴다. 한 시간이면 된다.

## Java와 AI [25:35]

AI는 네 가지 용도로 짧게 정리했다.

**1. AI 호출하기.** 주요 프레임워크는 Spring AI와 LangChain4j다. Ollama의 로컬 모델을 쓰는 설정을 나란히 보여주며 "보다시피 완전히 다르죠"라고 농담했다. 실제로는 거의 같다.

```properties
spring.ai.ollama.base-url=http://localhost:11434
spring.ai.ollama.chat.options.model=llama3.2:1b
spring.ai.ollama.chat.options.temperature=0.0
spring.ai.ollama.client.connect-timeout=3600

quarkus.langchain4j.ollama.chat-model.base-url=http://localhost:11434
quarkus.langchain4j.ollama.chat-model.model-name=llama3.2:1b
quarkus.langchain4j.ollama.chat-model.temperature=0
quarkus.langchain4j.ollama.timeout=1m
```

코드도 방식만 조금 다를 뿐 비슷하다.

```java
// Spring AI
public Flux<String> translate(String targetLanguage, String text) {
    String system = "Task: translate the USER text into %s.".formatted(targetLanguage);
    return chatClient.prompt().system(system).user(text).stream().content();
}

// Quarkus LangChain4j
@RegisterAiService
public interface TranslationService {
    @UserMessage("You are a translator: translate the following text to {targetLanguage}: {text}")
    Multi<String> translate(String targetLanguage, String text);
}
```

모델 교체가 쉽다는 점이 중요하다. 테스트용 모델과 로컬 모델을 바꿔 가며 쓸 수 있다. 발표자는 인터넷이 없는 12시간 비행 중에도 로컬 모델로 작업할 수 있었다.

**2. RAG.** Cyrock.AI는 EclipseStore 기반의 임베디드 인메모리 Java 벡터 데이터베이스다. EclipseStore는 임의의 크기·복잡도의 Java 객체 그래프를 바이너리 스토리지에 저장하고 필요할 때 전체 또는 일부를 RAM으로 복원하는 영속성 엔진이다. 엔티티 데이터에 대해 벡터 인덱스와 유사도 검색을 자동화해 준다.

![Cyrock.AI 임베디드 인메모리 벡터 DB 구조](../slides/56_38LLdQtxdhI/26m50s.jpg)

**3. 모델 학습.** Deep Netts로 Python 없이 Java로 모델을 학습할 수 있다. 키노트에서도 소개됐고, Deep Netts의 Zoran이 별도 세션을 진행한다.

**4. 코드 생성.** GitHub Copilot, IBM Bob 같은 도구로 코드를 생성하는 영역이다. Adam Bien의 세션 "How To Write Great Java Apps With LLMs and Agents"를 추천했다. AI는 찾아볼 수 있는 표준과 명세를 좋아하기 때문에, 발표 초반에 말한 Java의 표준이 코드 생성에서 강점이 된다는 내용이다.

## 개발자 경험: Developer Joy [28:15]

슬라이드 제목은 "Developer Joy, aka Developer productivity"다. 2000년대 초 발표자가 Java를 싫어했던 이유가 여기 있었다. 당시 그는 Visual Basic의 WYSIWYG UI 빌더로 매우 생산적이었고(그래서 XDEV IDE 작업에 끌렸다), 웹은 PHP로 했다. PHP는 코드를 쓰고 브라우저를 새로 고치면 끝이었다. 애플리케이션 서버도, 서블릿도, 재시작 대기도 없었다. 이제 Java에서도 이것이 가능해졌고, 발표자는 이를 "Stay in the flow"라고 부른다.

- **Dev mode와 Vaadin**: 순수 Java로 웹 애플리케이션을 만드는 UI 프레임워크로, dev mode에 많은 투자를 했다. UI를 쓰고 저장하면 바로 변경이 보인다(폰에서도).
- **Quarkus, Spring Boot**: 클래스 로더를 버리는 등의 방법으로 앱을 재시작하지 않고 변경을 반영하는 데 많은 노력을 들였다.
- **JetBrains Runtime**: JetBrains 제품에 내장된 런타임이지만 GitHub에서 받아 직접 쓸 수 있다. 슬라이드 문구는 "JetBrains Runtime supports enhanced class redefinition (DCEVM)"이다. 향상된 클래스 재정의를 지원해 일반 hot swap이 허용하지 않는 변경까지 반영한다.
- **Project Leyden AOT 캐시**: Java Luminary Summit에서도 논의된 주제로, 시작 시간을 크게 줄인다. 이상적인 목표는 매번 재시작해도 눈치채지 못할 만큼 빨리 뜨는 것이다.

## People first, technology second [30:20]

마지막이자 가장 중요한 부분이다. 발표자의 친구가 늘 하는 말인 "People first, technology second"를 인용했다. 최고의 기술도 사람이 쓰지 않으면 소용이 없다. Java에는 돕고 나누는 커뮤니티가 있다.

### 현대화가 개발자에게 주는 부담 [31:22]

스택 현대화는 개발자에게 부담이 된다. 슬라이드 "Software (Stack) Modernization"은 개발자에게 이것이 어떻게 느껴질 수 있는지 세 가지로 적었다.

- 자신이 만들고 배워 온 모든 것을 부정당하는 느낌(A dismissal of everything they've built and learned)
- 안전하게 실패할 여지가 없는 새 도구에 대한 불안(Anxiety over new tools, with no space to fail safely)
- 가장 경험 많은 팀원조차 겪는 가면 증후군(Imposter syndrome)

Java 8을 오래 해서 모든 걸 아는 사람에게 누군가 "가상 스레드로 하자"고 하면, 그동안 배운 것이 쓸모없어질까 두려워진다. 다행히 Java에서는 배운 것 대부분이 여전히 유효하고 조금만 더 배우면 된다. 그 두려움을 없애려면 안전한 공간을 줘야 한다. 가상 스레드를 시도했는데 애플리케이션에 맞지 않아 실패해도 괜찮다. 이제 그걸 알게 됐으니까.

가장 신경 써야 할 그룹은 누구일까. 청중의 답대로 시니어다. 1년 차는 "할 수 있어요, 해 봅시다"라고 하지만, 10년 차는 일이 잘못되는 걸 봤고, 금요일에 출근해 주말 내내 일해 본 적이 있다. 겉으로 드러내지 않아도 부담을 안고 있으니 잘 챙겨야 한다.

좋아하는 인용구도 소개했다. "No system starts out as a legacy system. It becomes one by surviving." 레거시는 돈을 벌어 주고 회사를 굴러가게 하는 살아남은 시스템이다. 쓸모없는 시스템이라면 30년을 버티지 못했다. 그리고 "새 부엌을 원한다고 집을 태울 필요는 없다". 예를 들어 Swing 애플리케이션은 Vaadin으로 옮기면 거의 같은 방식으로 웹 애플리케이션이 되고, 백엔드와 로직은 그대로 유지할 수 있다.

### 개발 경험부터 업그레이드하라 [34:33]

![Upgrade the Development Experience First](../slides/56_38LLdQtxdhI/35m55s.jpg)

- **더 빠른 빌드** (더 나은 Maven/TC 설정 등): 빌드 시간 불만은 커피를 마시기 싫어서가 아니라 빠른 피드백 루프를 원해서다.
- **로컬 Docker/컨테이너 개발 환경**: 로컬에서 아무것도 못 하는 프로젝트는 싫다. AI가 들어오면서 새 과제가 생겼지만, Spring AI나 LangChain4j로 로컬 모델로 전환할 수 있다.
- **명확한 README.md나 공통 작업용 mvn goal**: 문서를 너무 많이 요구하면 AI로 생성해 버리니, 프로젝트를 빌드하는 방법 정도만 적는다. 이름을 agents.md로 바꾸면 AI도 빌드·실행 방법을 알 수 있다.
- **버디를 두라**: 이상한 일이 생겼을 때 혼자이지 않도록 사내 동료든 외부 컨설턴트든 이야기할 사람이 필요하다.

### 최신 정보를 따라가라 [35:36]

- 컨퍼런스에 가라(JavaOne, JCON Europe 2026 Cologne). 이미 와 있으니 스스로에게 박수를.
- 블로그를 읽어라. Markus Eisele의 Substack, inside.java, dev.java.
- 밋업과 JUG에 가라.

JUG 모임에 가 본 사람은 대여섯 명뿐이었다. dev.java에는 Oracle Java 팀이 관리하는 전 세계 JUG 지도(dev.java/community/jugs/)가 있고, 근처에 없으면 직접 만들면 된다. JUG는 커리어 성장에도 좋지만 회사에도 이득이다. 발표자는 JUG에 다녀올 때마다 고객과 회사의 돈을 크게 아껴 준 인사이트를 얻어 왔다. 같은 회사 동료끼리는 생각이 비슷해지니 밖에서 다른 관점을 얻는 것이 중요하다. 매일 저녁 집에 와서 파트너에게 Java 불평을 늘어놓는 대신 JUG에 가라는 농담도 곁들였다.

![전 세계 JUG 지도](../slides/56_38LLdQtxdhI/36m55s.jpg)

끝으로 오후 4시 핸즈온 세션에 초대했다. JavaScript, CSS, 데이터베이스 없이 순수 Java만으로 브라우저 웹 UI와 영속성을 갖춘 애플리케이션을 만드는 내용이다.

## Q&A [38:46]

**Q. JUG에 교육자와 학생도 환영받나?**
물론이다. 발표자가 아는 모든 JUG는 학생, 젊은 개발자, 교육자의 참석을 권장하며 매우 포용적이다. 와서 무엇을 하는지 말하면 사람들이 다가와 도와준다.

**Q. 빠르게 변하는 요즘, XDEV는 어떤 일을 하나?**
AI가 대화의 중심이지만 코드 생성에 AI를 쓸 수 없는 회사도 많다. 그런 회사도 모델을 호출해 애플리케이션을 강화하는 데는 AI를 쓸 수 있다. "지금 AI를 해야 한다"는 요구에 실제 목적이 없는 경우가 많아 진짜 목적을 찾도록 돕는다. 비용도 고려해야 하고, 고객이 만드는 시스템은 AI 제품의 수명 주기보다 오래가므로 6개월, 1년 뒤 API가 완전히 바뀌는 상황까지 계획해야 한다. 기존의 주력 업무는 고객을 새 Java 버전으로 옮기는 일이었다. 개발자가 컨퍼런스에서 들은 걸 실제로 쓸 수 있어야 좋은 인재를 붙잡을 수 있고, 성능과 기능도 좋아져 결국 비즈니스에 도움이 된다.

**Q. 커뮤니티 칼리지에서 Python을 쓰라는 방침이 있었다.**
이번에 소개한 Java 작성 방식의 변화가 바로 그 이야기다. 10년 전 사람들이 Python을 택한 이유는 AI가 아니라 읽기 쉽고 프로그래밍 개념을 이해시키기 쉬워서였다. 지금은 유행에 가깝다. Python이 "현대적인 언어"라고 하지만 Java보다 1년 정도 오래됐거나 동갑이다. 발표자는 운영 중인 Python 비즈니스 애플리케이션을 본 적이 없다며, 모두가 데이터 과학자가 될 수는 없으니 애플리케이션 개발자로 커리어를 쌓으려면 Java가 더 큰 시장을 가진 좋은 선택이라고 봤다.

**Q. Python은 Jupyter Notebook과의 관계가 좋다.**
키노트에서 그쪽에도 변화가 있다는 발표가 있었다. 객석의 다른 교육자들이 Java의 Jupyter Notebook 지원에 기대하고 있다고 답했다.

## 정리

- Java를 싫어하는 이유의 상당수는 Java 8 이전 경험에서 나온다. 간소화된 main, 소스 직접 실행, record, 가상 스레드 등 현대 Java는 그 불만 대부분을 해소한다.
- 빌드 도구, 프레임워크, Jakarta EE 구현체, JDK 배포판의 선택지가 많은 건 혼란스럽지만 혁신과 벤더 독립성의 원천이다. JDK 배포판이나 가상 스레드 같은 변경은 두 시간 정도면 시험해 볼 수 있다.
- 업그레이드 비용이 걱정이면 OpenRewrite 레시피로 Java 17, 25 및 프레임워크 마이그레이션을 결정적으로 자동화하고, Git diff와 테스트로 검증한다.
- AI 연동은 Spring AI, LangChain4j로 간단하며, 로컬 모델로 바꿔 쓸 수 있게 설계하는 것이 좋다.
- 기술보다 사람이 먼저다. 실패해도 되는 안전한 공간을 주고, 시니어의 부담을 살피며, 빠른 빌드·로컬 환경·간단한 README(agents.md)로 개발 경험부터 개선한다.
- 컨퍼런스, 블로그, 특히 지역 JUG에 참여해 밖에서 다른 관점을 얻는다.
