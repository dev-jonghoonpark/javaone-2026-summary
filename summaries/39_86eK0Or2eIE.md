---
index: 39
id: 86eK0Or2eIE
title: "Java 26: Better Language, Better APIs, Better Runtime"
title_ko: "Java 26: 더 나은 언어, 더 나은 API, 더 나은 런타임"
speakers: ["Nicolai Parlog (Oracle)"]
type: talk
category: language
tags: ["JDK 26", "JDK 25", "Primitive Patterns", "Lazy Constants", "HTTP/3", "Structured Concurrency", "AOT Cache", "JEP 500"]
tldr: "Java 22~25에서 추가된 언어·API·런타임·도구 변화를 빠르게 훑은 뒤, JDK 26 출시 당일에 primitive patterns, lazy constants, HTTP/3, structured concurrency를 자세히 설명하고 final 필드 리플렉션 변경 제한(JEP 500)에 대비하라고 당부한다."
---

## 개요

Oracle의 Java 개발자 애드버킷 Nicolai Parlog(nipafx)가 JDK 26이 공개된 바로 그날, 출시 몇 시간 뒤에 진행한 발표다. 목표는 두 가지다. 하나는 Java 21과 25 사이, 즉 Java 22~25에 들어온 기능을 Java 21 사용자나 업그레이드를 고민하는 사람에게 빠르게 보여 주는 것이고, 다른 하나는 JDK 26의 주요 기능을 조금 더 시간을 들여 설명하는 것이다. 발표자 스스로 "준비를 너무 많이 해서 말이 빠를 것"이라고 예고했고, 기능 하나하나를 당장 실무에 적용할 수 있을 만큼 깊게 파기보다는 "무엇이 있는지 보여 주고 나머지는 각자 찾아보게" 하는 데 초점을 둔다. 거의 모든 주제에 대해 컨퍼런스 내 다른 심화 세션과 Java YouTube 채널 영상이 따로 있다는 점도 여러 번 강조한다.

발표 순서는 슬라이드 목차 그대로다. Java 22~25 부분은 언어 기능, 새 API, 런타임 개선, 도구 개선의 네 갈래로 나뉘고, Java 26 부분은 primitive patterns, lazy constants, HTTP/3, structured concurrency, PEM encoding을 다룬 뒤 deprecation과 제거 항목으로 끝난다. 다만 시간이 부족해 PEM encoding은 건너뛰었고, 마지막의 deprecation 부분도 final 필드 변경 제한(JEP 500) 하나에 집중해 급하게 마무리했다.

![발표 목차: Java 22 to 25와 Java 26](../slides/39_86eK0Or2eIE/05m30s.jpg)

## LTS라는 말과 업그레이드 조언 [01:02]

본론에 앞서 발표자는 두 가지를 "생략하겠다"고 말하면서도 핵심만 짚는다. 첫째, "Java 25는 LTS 버전"이라는 표현은 틀렸다는 것이다. LTS(장기 지원)는 언어나 플랫폼의 속성이 아니라 벤더가 제공하는 것이다. Oracle JDK 25가 LTS이고, 다른 회사의 JDK 25도 각자 LTS일 수 있다. 바뀐 것은 없고 순전히 명명의 문제라며, 이유는 별도 영상("Java 25 is ALSO no LTS Version")에서 자세히 설명했다고 소개한다.

둘째, 21에서 25로 올릴 때 업그레이드를 복잡하게 만들 수 있는 세부 변경 사항이다. 그 수가 많지 않고 대부분 아주 특수한 경우에만 해당하며, 가장 흔히 걸리는 것이 Unicode 업데이트 정도라고 한다. 관련 내용은 "How to Upgrade to Java 25" 영상에 정리돼 있다. 결론은 단순하다. 신뢰할 수 있는 테스트 스위트가 있다면 Java 버전을 25로 올리고 테스트를 돌려 보고, 초록불이면 거의 확실히 문제없다는 것이다.

## Java 22~25: 언어 기능 [02:04]

**Flexible constructor bodies.** 이제 `super(...)`나 `this(...)` 호출 전에 문장을 둘 수 있다. 필드를 할당하거나 계산을 수행한 다음 상위 생성자 또는 다른 생성자로 넘길 수 있고, 발표자는 상속 계층에서는 앞으로 이 방식이 기본이 되어야 한다고 말한다.

```java
class ThreePartName extends Name {
    private final String middle;

    ThreePartName(String full) {
        // split "first middle last" on space
        var names = full.split(" ");
        // assign fields before `super`
        this.middle = names[1];
        // call `Name(String first, String last)`
        super(names[0], names[2]);
    }
}
```

**Unnamed variables and patterns.** 밑줄(`_`)로 쓰지 않는 변수나 패턴을 표시할 수 있다. 예를 들어 Stream API가 `BiConsumer`를 요구하는데 두 인자 중 하나만 필요하다면 나머지를 `_`로 비우면 된다. 함수를 넘겨야 하지만 입력값이 필요 없을 때도 마찬가지다. 패턴 매칭에서 특히 중요한데, "이 인스턴스 자체는 관심 없고 타입만 알고 싶다"는 의도를 표현할 수 있다.

```java
BiConsumer<String, Double> = (s, _) -> // use `s`

Object obj = // ...
if (obj instanceof User(var name, _))
    // use `name`

switch (obj) {
    case User _ -> userCount++;
    case Admin _ -> adminCount++;
}
```

**Module imports.** 한 모듈의 API를 많이 쓸 때 클래스를 하나씩 import하거나 와일드카드 import를 쓰는 대신, 모듈 전체의 공개 API를 한 번에 import한다. 발표자는 이를 "더 나은 와일드카드 import"라고 부른다. 중요한 점은 내 코드가 모듈일 필요가 없다는 것이다. 의존성이든 JDK든 대상 모듈만 있으면 되고, 예를 들어 `import module java.sql;`이라고 쓰면 `java.sql` API 전체를 가져온다.

```java
import module $mod;
// - imports public API of $mod
// - your code does not need to be in a module
```

**Simplified main (compact source files).** Java를 처음 배우는 사람을 돕거나, 짧은 스크립트나 데모, 슬라이드용 코드를 쓸 때 이제 `void main()`만으로 충분하다. 아래가 소스 파일 전체이며 클래스 선언은 없다. `java Main.java`로 실행하는데, 이것은 이미 이전부터 가능했던 기능으로 별도 컴파일 없이 메모리에서 컴파일하고 실행한다. 새로 추가된 `IO` 클래스는 터미널 출력뿐 아니라 입력도 쉽게 만들어, 사용자 입력 하나를 읽으려고 스트림을 몇 겹씩 여는 일을 없앤다. compact source file에는 `import module java.base`가 암묵적으로 적용되므로 컬렉션, 스트림, 다수의 동시성 도구, 날짜·시간 API, 파일 I/O를 import 없이 쓸 수 있다.

```java
// entire source file
// implicit `import module java.base`
void main() {
    var name = IO.readln("Please enter your name: ");
    IO.println("Nice to meet you, " + name);
}
// (Execute with: java Main.java)
```

언어 기능 전체는 동료 José Paumard의 영상 "Write Better Code with Java 25 (All New Java Language Features Since Java 21)"에 자세히 정리돼 있다.

## Java 22~25: 새 API [05:30]

**Stream gatherers.** `gather`라는 중간 연산 메서드가 추가됐다. 예제의 `groups(2)`는 `Collectors`처럼 헬퍼 클래스 `Gatherers`에서 오는 메서드지만, 핵심은 그 자리에 직접 만든 gatherer를 넣을 수 있다는 것이다. 스트림을 쓰다가 "이런 연산이 있으면 좋겠는데 없다"고 느낄 때 직접 만들어 끼워 넣을 수 있다.

```java
Stream.of("A", "C", "F", "B", "S")
    .gather(groups(2))
    .forEach(IO::println);

// [A, C]
// [F, B]
// [S]
```

**Scoped values.** 조금 더 특수한 API로, `ThreadLocal`과 같은 역할을 다른 방식으로 한다. 정보가 한 방향으로만 흐르고, 안전하게 쓸 수 있으며, virtual thread 환경에서 확장성이 더 좋다. 이 두 가지가 도입 이유였다. 슬라이드는 이를 "ThreadLocal의 더 단순하고 확장성 높은 단방향 대안"이라고 소개한다.

```java
static final ScopedValue<Integer> ANSWER =
    ScopedValue.newInstance();

void main() {
    ScopedValue //        <- VALUE
        .where(ANSWER, 42)
        //  |<---------- SCOPE ----------->|
        .run(() -> IO.println(ANSWER.get())); // "42"

    // OUT OF SCOPE
    ANSWER.get(); // NoSuchElementException
}
```

**Foreign Function & Memory API.** 한 장에 담을 수 없어 두 장으로 나눴는데도 여전히 많이 생략했다고 한다. Foreign-Memory API는 GC가 관리하는 on-heap 메모리 대신 off-heap 메모리를 직접 관리하게 해 준다. 특수한 사용 사례에서 직접 더 잘 관리할 수 있을 때, 또는 더 흔하게는 네이티브 코드가 접근해야 하는 메모리를 GC가 옮기면 안 될 때 쓴다.

```java
// create `Arena` to manage off-heap memory lifetime
try (Arena offHeap = Arena.ofConfined()) {
    // [allocate off-heap memory to store pointers]
    // [do something with off-heap data]
    // [copy data back to heap]
} // off-heap memory is deallocated here
```

Foreign-Function API는 그 짝으로, JNI를 대체한다. 발표자의 한 줄 요약은 "JNI와 같은 일을 더 잘한다"다.

```java
// find foreign function on the C library path
Linker linker = Linker.nativeLinker();
SymbolLookup stdlib = linker.defaultLookup();
MethodHandle radixSort = linker
    .downcallHandle(stdlib.find("radixsort"), ...);
```

**Class-File API.** 개발자가 직접 쓰기보다는 의존성이 쓰게 될 API라서 코드 예제는 보여 주지 않았다. 테스트 프레임워크, Hibernate, Spring 같은 라이브러리는 바이트코드 조작을 하고, 이를 위해 흔히 ASM 같은 라이브러리를 쓴다. ASM은 자신이 다루는 Java 버전을 알아야 하므로, JDK만 올리고 오래된 ASM을 쓰면 동작하지 않는다. "JDK를 올리기 전에 의존성부터 전부 올려라"라는 조언이 생긴 이유가 바로 이 사슬이다. Class-File API는 JDK에 내장된(on-board) 최신 바이트코드 조작 API라서, JDK를 올리면 함께 최신이 된다. 프레임워크와 라이브러리가 ASM 등에 대한 의존을 끊을 수 있게 되면 이 문제가 완전히 사라지지는 않아도 필요성이 크게 줄어든다.

**작은 API 추가들.** 새 API라 부를 정도는 아니지만 곳곳에 메서드가 추가됐다. 발표자는 "자주 쓰는 클래스에 원하는 메서드가 없다고 기억하고 있다면, 업그레이드할 때 그 기억을 초기화하고 가끔 다시 들여다보라"고 권한다. 슬라이드 목록은 다음과 같다.

- `Console`: `format`, `printf`, `readLine`, `readPassword`의 `Locale` 오버로드, `isTerminal`
- `Reader`: `readLines`, `readAllAsString`
- `Math`, `StrictMath`: 더 많은 exact 오버로드, 예: `unsignedMultiplyExact(int, int)`
- `Instant`: `until(Instant)`
- `ForkJoinPool`: `schedule...` 외
- `BodyHandlers`, `BodySubscribers`: `limiting`

## Java 22~25: 런타임 개선 [08:30]

**Multi-file execution.** 이전에는 `java Main.java`처럼 단일 소스 파일만 바로 실행할 수 있었지만, Java 22부터는 여러 소스 파일과 JAR까지 함께 실행할 수 있다. `Main.java`를 쓰다가 재사용할 코드를 `Helper.java`로 분리하고, 라이브러리 JAR를 받아 `Lib` 폴더에 넣은 뒤, 컴파일 없이 바로 실행하는 식이다. 큰 소프트웨어 프로젝트에서는 쓸 일이 드물지만, 무언가를 탐색하거나 자기 시스템에서 자동화를 하거나 사내 도구를 만들 때처럼 산출물이나 빌드 도구 설정이 필요 없는 경우를 크게 단순화한다.

```
MyFirstJava
├── Main.java
├── Helper.java
└── Lib
    └── library.jar

java -cp 'Lib/*' Main.java
```

**AOT computation.** 이번 22~25 요약에서 유일하게 두 장을 받은 주제다. Java는 피크 성능은 뛰어나지만 시작 속도는 그렇지 않다. 이제 실행 시점에 하던 일을 더 많이 빌드 단계로 끌어올 수 있다. 학습 실행(training run)으로 AOT 캐시를 만들고, 운영 실행에서 그 캐시를 사용해 시작과 워밍업 시간을 줄인다.

```bash
# training run (→ AOTCache)
$ java -XX:AOTCacheOutput=app.aot \
       -cp app.jar com.example.App ...
# production run (AOTCache → performance)
$ java -XX:AOTCache=app.aot \
       -cp app.jar com.example.App ...
```

아래 그래프는 각 프레임워크의 hello world 기동 시간을 1000으로 정규화한 것이다. 프레임워크끼리 비교하려는 것이 아니라, AOT 캐시를 쓸 때 각각 얼마나 빨라지는지를 보여 준다. JDK 25 AOTCache만으로도 대략 45~67% 줄고(Spring-boot PetClinic이 가장 적게 줄어 약 45%), Project Leyden이 프로토타입으로 개발 중인 추가 작업(Leyden EA2)을 적용하면 더 줄어든다.

| 프레임워크 | JDK 25 Mainline | JDK 25 AOTCache | Leyden EA2 AOTCache |
|---|---|---|---|
| Helidon | 1000 | 335 | 278 |
| Micronaut | 1000 | 398 | 351 |
| Quarkus | 1000 | 412 | 367 |
| Spring-boot | 1000 | 334 | 253 |
| Spring-boot PetClinic | 1000 | 554 | 308 |

![AOT 캐시 적용 시 프레임워크별 정규화 기동 시간 (출처: openjdk/leyden premain README)](../slides/39_86eK0Or2eIE/10m40s.jpg)

**Compact object headers.** 메모리를 아끼고 싶을 때 쓸 수 있는 옵션이지만 트레이드오프가 있어 기본값은 아니다. 힙에는 데이터 자체와 함께 런타임이 그 데이터를 관리하기 위한 헤더가 있는데, 이 오버헤드가 (보통) 12바이트에서 8바이트로, 즉 약 3분의 1이 줄어든다. `-XX:+UseCompactObjectHeaders`로 명시적으로 켜야 한다.

- 힙 크기 5~30% 감소
- 캐시 지역성이 좋아지고 메모리 상호작용이 줄어 GC 횟수가 감소할 수 있고, 그 결과 실행 시간이 줄 수 있다
- 반면 연산이 늘어나므로 전체 성능이 좋아질 수도, 나빠질 수도 있다

애플리케이션에 따라 차이가 크므로 직접 시험해 보고 결과를 hotspot-dev 메일링 리스트에 보고해 달라고 요청한다. 이것이 나중에 기본값이 될지, 혹은 유일한 옵션이 될지 판단하는 데 그런 경험담이 쓰인다.

**Generational ZGC.** JDK 21과 25 사이에 ZGC가 세대별(generational)이 됐고, 메모리를 회수하려고 시스템을 멈추는 일을 훨씬 잘 피한다. 발표자는 Netflix 블로그 글에서 가져온 Max GC pause 그래프를 보여 주며 "그래프가 끝난 게 아니라 수치가 너무 낮아져 읽을 수 없게 된 것"이라고 설명한다. 같은 개선을 약속하는 것이 아니라 상당한 개선이 가능하다는 점을 보여 주려는 것이다. 25에서는 세대별 모드가 유일한 모드여서 ZGC를 쓰고 있다면 기본으로 이 효과를 얻는다. 아직 G1을 쓰고 있다면 G1이 더 맞을 수도 있지만, ZGC가 다양한 워크로드에서 잘 동작하며 G1의 영역을 잠식하고 있으니 시험해 보라고 권한다.

![Netflix에서 Generational ZGC 전환 후 Max GC pause 변화 그래프](../slides/39_86eK0Or2eIE/12m45s.jpg)

**Virtual thread pinning 감소.** virtual thread는 platform thread 위에서 실행되며 대기할 때 보통 platform thread에서 내려온다(unmount). pinning은 이를 막는 현상으로 네이티브 호출, 클래스 초기화, object monitor(예: `synchronized`)가 원인이다. Java 25에서는 object monitor가 재구현되어 `synchronized`로 인한 pinning이 사라졌다. JDK 26에서는 또 하나의 원인인 클래스 초기화로 인한 pinning도 크게 줄었다. pinning 때문에 virtual thread 도입을 미뤘다면 다시 검토할 만하다.

![Less Virtual Thread Pinning 슬라이드](../slides/39_86eK0Or2eIE/13m45s.jpg)

**일반 성능 개선.** 모든 릴리스는 성능을 개선한다. JDK 25 대 21 기준으로 발표자가 고른 두 예는 다음과 같다.

- SPECjbb 2015에서 critical jOPS +10%, max jOPS +5%
- Helidon에서 초당 요청 수 +70~75%

SPECjbb는 인공적인 벤치마크지만 Helidon 쪽은 실제 시스템에 가까운 수치이고, 아무것도 바꾸지 않고 21에서 25로 올리기만 해도 이런 개선을 기대할 수 있다. 실제 효과는 애플리케이션에 따라 다르다.

**보안 강화.** 여기서 말하는 보안 강화는 새 기능이나 알고리즘 기본값 변경을 뜻하며, 지원 중인 이전 버전이 보안 패치를 받지 못한다는 의미가 아니라는 점을 분명히 한다. 21~25 사이 변화는 다음과 같다.

- 보안 설정 개선 (JDK-8051959, JDK-8281658, JDK-8311596, file inclusion)
- 양자 내성 암호 (JEP 486, JEP 496, JEP 497, JEP 510)
- 여러 암호 알고리즘 개선

자세한 내용은 동료 Ana의 영상 "How to Handle Security Changes in Java 25"를 추천한다.

## Java 22~25: 도구 개선 [15:39]

**JFR 개선.** JDK Flight Recorder에 cooperative sampling(JEP 518), method timing & tracing(JEP 520), CPU-time profiling(JEP 509, 실험적)이 추가됐다. JFR은 아주 적은 오버헤드로 JVM이 하는 일을 관찰하는 도구라서, 디버깅하기 어려운 문제를 겪고 있다면 특히 도움이 된다.

**Markdown Javadoc.** Javadoc을 쓰지 않은 이유가 HTML 비슷한 그 이상한 문법 때문이었다면, 이제는 Markdown을 쓸 수 있다. `<p>` 태그도, `{@code ...}`도, `<ul>`·`<li>`도 필요 없다. `[#length()]`처럼 대괄호로 같은 클래스의 다른 멤버에 링크한다. 발표자는 슬라이드에 닫는 대괄호가 하나 빠졌다고 직접 지적했다.

```java
/// Returns `true` if, and only if,
/// [#length() is `0`.
///
/// @return `true` if [#length() is `0`,
//          otherwse `false`
/// @since 1.6
@Override
public boolean isEmpty() { /* ... */ }
```

더 알아보려면 "Road to 25" 영상 시리즈, 새 기능 정의는 dev.java, 기능이 개발되는 과정은 inside.java(더 이르지만 더 내부 사정에 가까운 소식), 전체 JEP 목록은 openjdk.org/jeps/0, 그리고 youtube.com/java를 보라고 안내한다.

## Java 26: Primitive patterns [17:46]

여기서부터 JDK 26으로 넘어가 조금 더 시간을 들인다. 먼저 현재 패턴 매칭의 기초를 정리한다. 패턴은 `instanceof`와 `switch`에서 쓸 수 있고 다음을 할 수 있다.

- 타입 매칭: `Object`로 선언된 값이 실제로 특정 타입인지 확인하고 곧바로 새 변수에 할당
- record 분해(deconstruction), 그리고 중첩 패턴으로 여러 단계 분해
- `_`로 패턴의 일부 무시
- `switch`에서 guarded pattern: 예를 들어 "이 인스턴스가 `User` record이고, 이름으로 분해했을 때 이름이 세 글자 이상이면"을 case 라벨 쪽에 모두 쓰고 화살표 오른쪽에서 데이터를 처리

이것과 sealed type이 패턴 매칭의 기본기이고, Project Amber의 과제는 이 기반 위에 기능을 더 쌓는 동시에 언어 전체가 이 능력을 고르게 반영하도록 만드는 것이다. primitive patterns는 후자에 해당한다.

핵심은 `x instanceof Y`의 의미 변화다. 예전에는 "x가 Y 타입인가?"였지만 지금은 "x가 패턴 Y에 매칭되는가?"다. 참조 타입을 오른쪽에 쓰면 결과는 같지만, record 패턴을 쓰면 "이렇게 분해할 수 있는 record인가?"를 묻게 된다. 이 관점을 원시 타입에 적용하면 이야기가 달라진다. 옛 의미로 "이 int가 long의 인스턴스인가?"는 말이 되지 않는다(애초에 int는 인스턴스가 아니다). 그래서 `x instanceof $primitive`는 허용되지 않았다. 하지만 "이 int를 long으로 다룰 수 있는가?"라고 물으면 모든 int는 long으로 표현 가능하므로 답은 "예"다. 반대로 손에 든 long 값이 0이라면 그것은 int가 될 수 있다. 새 의미에서는 원시 타입에 대한 질문도 의미가 있다.

**Bound checks.** `int number = 0;`이 있을 때 "number가 문자 그대로 byte의 인스턴스인가?"라고 물으면 답은 "아니오"다. 하지만 "그 값이 byte로 표현될 수 있는가?"라고 물으면 0은 유효한 byte 값이므로 "예"다. -128부터 127 사이의 값은 매칭되고 나머지는 매칭되지 않는다. 이 예제에서는 사실상 범위 검사를 대신하는 정도다.

```java
int x = 0;
if (x instanceof byte b)
    IO.println(b + " in [-128, 127]");
else
    IO.println(x + " not in [-128, 127]");
```

**Precision checks.** 더 흥미로운 사례로 16,777,217이라는 수를 제시한다. 발표자도 찾아봐야 했다는 이 수는 float로 표현할 수 없는 가장 작은 양의 int다(발표자는 2의 24제곱 근처라고 덧붙였다). int와 float는 둘 다 32비트지만 수를 표현하는 방식이 달라서, float는 범위가 훨씬 넓은 대신 비트 패턴 수는 같다. 따라서 어딘가에 float로 정확히 표현할 수 없는 int가 반드시 존재한다. 모든 int는 가장 가까운 float로 반올림할 수 있지만, 정보 손실 없이 정확히 그 float가 될 수 있을 때만 float로 다루고 싶다면 아래처럼 쓴다. 이 예에서 `x`는 손실 없이 변환할 수 없으므로 매칭되지 않는다.

```java
int x = 16_777_217;
if (x instanceof float f)
    // use `f`
```

**Tri-state Boolean.** 누군가 대문자 `Boolean`으로 `null`을 넘겨준다면, (그 사람에게 충분히 화를 낸 다음) `switch`로 `null`, `true`, `false` 세 경우를 간단히 구분할 수 있다. 슬라이드에서는 각 경우에 빈 문자열, 체크 표시 이모지, X 표시 이모지를 반환한다.

```java
Boolean bool = // ...
var emoji = switch (bool) {
    case null -> "";
    case true -> "(체크 표시)";
    case false -> "(X 표시)";
}
```

발표자는 이것이 오늘 본 가장 혁명적인 기능은 아니라고 인정한다. 그러나 참조 타입에서 가능한 능력을 원시 타입에도 열어 언어의 균형을 맞추고, "이건 되는데 저건 안 된다"는 식의 어색한 비대칭을 없애 언어를 배우는 사람이 덜 혼란스럽게 만든다는 의미가 있다. 관련 자료는 JEP 530(Primitive Types in Patterns)과 영상 "Restoring the Balance with Primitive Patterns"다.

중간에 청중이 `16_777_217`의 밑줄이 무엇이냐고 물었고, 발표자는 숫자 리터럴에 밑줄을 넣어 천 단위 구분자처럼 읽기 쉽게 쓰는 오래된(적어도 Java 8 이전부터 있던) 문법이며 컴파일러는 무시한다고 답했다 [24:01].

## Java 26: Lazy constants [25:03]

![Java 26 파트 목차](../slides/39_86eK0Or2eIE/25m25s.jpg)

**왜 지연시키는가.** 계산을 미루고 싶은 이유는 대체로 세 가지다. 계산이 오래 걸리거나, 나중에 하면 더 좋은 정보로 더 나은 결과를 낼 수 있거나, 아예 안 하고 넘어갈 수 있을지도 모르기 때문이다. 대가도 있다. 지연은 대개 더 복잡하고, tail latency를 늘릴 수 있다. 어떤 서브시스템이 처음 필요할 때 초기화된다면, 그 기능이 필요한 첫 요청이나 UI 클릭이 서브시스템 초기화를 통째로 기다리게 된다.

그럼에도 지연은 매우 흔하다. 프로그램을 시작하면서 DB 전체를 메모리로 올리는 사람은 없고, 필요할 때 읽는 것도 일종의 지연이다. 런타임도 마찬가지다. GC는 메모리를 비워야 할 때가 되어서야 본격적으로 일하고, 클래스는 클래스패스에 있다는 이유만으로 로드되지 않고 실제로 참조될 때 로드된다.

**필드를 지연 초기화하기 어려운 이유.** 프로그램의 뼈대는 필드로 서로 참조하는 객체들의 네트워크이므로, 지연을 하려면 필드를 지연 초기화해야 한다. 그런데 Java에서는 이것이 간단하지 않다.

- 올바르게 구현하기 어렵다
- 생성자에서 할당하지 않으니 `final`을 쓸 수 없고, 정확히 한 번만 할당되는지 보장되지 않아 유지보수와 디버깅이 어려워진다
- JIT 컴파일러가 constant folding을 할 수 없어 성능 비용도 치른다

발표자는 `LoginService`를 지연 초기화하는 double-checked locking의 "최적" 구현을 보여 주며 문제를 짚는다. 필드를 직접 참조하면 NPE 위험이 있으므로 항상 `getLogin()` 같은 메서드를 거쳐야 하는데 언어가 이를 강제해 주지 않는다(린터 정도가 있을 뿐). 여러 스레드가 동시에 호출해도 `initialize`는 정확히 한 번 실행돼야 하고, 성능 때문에 메서드 전체에 `synchronized`를 걸 수도 없다. 게다가 이유를 설명하기 어려운 지역 변수 트릭까지 필요하다. 이렇게 공들여 써도 여전히 `final`이 아니어서 성능 비용이 남는다.

```java
private volatile LoginService login;

private LoginService getLogin() {
    var login = this.login;
    if (login == null) {
        synchronized (this) {
            login = this.login;
            if (login == null)
                this.login = login =
                    LoginService.initialize();
        }
    }
    return login;
}
```

**LazyConstant API.** 새 API로는 훨씬 간단하다. 필드는 `private final`이고, 타입이 `LoginService` 대신 `LazyConstant<LoginService>`가 된다. 초기화 함수(computing function, 발표자는 짧게 initializer라고 부른다)를 넘겨 생성하고, 필요할 때 `get()`을 호출하면 그때 계산된다.

```java
public class UserController {

    private final LazyConstant<LoginService> login;

    public UserController() {
        this.login = LazyConstant
            .of(LoginService::initialize);
        // using `login` later...
        IO.println(login.get());
    }

}
```

지연 타입 자체를 직접 만드는 일은 어렵지 않다. 결국 앞의 double-checked locking을 보기 좋게 감싼 것이다. 하지만 개발자는 JVM에 "이 필드는 나중에 다시 할당되지 않는다"고 약속할 수 없고, JVM 내부 기능인 이 API는 그것을 약속할 수 있다. 그래서 lazy constant는 쓰기 쉬우면서도 진짜 final이어서 constant folding이 가능하다. 발표자는 이를 "두 세계의 장점"이라고 표현한다.

**동작 세부.** 

![LazyConstant의 동작과 오류 사례](../slides/39_86eK0Or2eIE/31m00s.jpg)

- initializer는 (성공 기준으로) 최대 한 번 실행되며, 멀티스레드 상황에서도 마찬가지다
- 의외로 `equals`는 값을 계산해 비교하지 않고 `LazyConstant`의 identity를 비교한다. 최대한 게으르게 동작하려는 것이고, 값 계산은 비쌀 수 있기 때문이다
- `null`을 거부한다. computing function이 `null`을 반환하면 예외가 발생하며, 발표자는 이 결정을 반긴다
- 초기화가 돌고 돌아 자기 자신을 다시 호출하는 순환이 생기면 버그이며 `IllegalStateException`이 발생한다
- initializer가 실패하면 `get`이 그 예외를 던지고, 다음 `get`에서 다시 시도한다. "최대 한 번"은 성공했을 때 이야기다. 발표자는 어느 쪽 결정도 완벽하지 않다며, 실패할 수 있는 함수는 넘기지 말라고 조언한다
- 취소나 타임아웃 메커니즘이 없다. `initialize`가 영원히 돌아오지 않으면 `get`을 호출한 모든 스레드가 영원히 블록된다

**Lazy collections.** 여러 대상을 지연 참조해야 한다면 `LazyConstant<List<...>>`보다 지연 컬렉션이 낫다. `List.ofLazy`는 전체 원소 수와 인덱스별 값 계산 함수를 받고, `Map.ofLazy`는 키 집합과 키별 값 계산 함수를 받는다. 아래 예는 0과 1을 문자열로 담은 리스트, 그리고 0과 1을 각각의 문자열로 매핑한 맵이다. JDK 27에서는 `Set::ofLazy`도 추가될 예정이다.

```java
var list = List.ofLazy(2, index -> "" + index);
var map = Map.ofLazy(Set.of(0, 1), key -> "" + key);
```

- initializer는 원소별로 (성공 기준) 최대 한 번 실행된다
- `List.of`, `Map.of`처럼 수정 불가능하다. 추가, 삭제, 매핑 변경이 모두 안 된다
- `equals`는 모든 원소를 평가한다. `Collection` 인터페이스가 그렇게 요구하기 때문이다
- 오류 사례는 lazy constant와 같다

발표자는 이 `equals` 차이를 Java 개발을 지켜보는 재미로 꼽는다. 컬렉션의 `equals` 규약은 모든 구현이 서로 비교 가능하게 해 주는 좋은 결정이고, 최대한 게으르게 동작하려는 lazy 설계도 좋은 결정이다. 그런데 "지연 컬렉션"이라는 지점에서 두 좋은 결정이 충돌하고, 여기에는 완벽한 답이 없다. "이건 일관성이 없다"는 비판은 맞을 수 있지만, 반대 선택 역시 다른 방식으로 일관성이 없거나 다른 면에서 더 나쁠 수 있다는 것이다.

lazy constants는 JDK 26에서 두 번째 preview이므로 앞으로 바뀔 수 있다. 관련 자료는 JEP 526(Lazy Constants)과 영상 "LazyConstants in JDK 26"이다.

## Java 26: HTTP/3 [35:21]

JDK 11부터 있던 HTTP Client API는 `URL`과 connection을 쓰는 것보다 몇 줄 길지만 훨씬 명확하고 쓰기 좋다. 예를 들어 `HttpClient`와 `HttpRequest`는 불변이고 재사용 가능해서, 요청 하나를 만들어 여러 스레드에서 같은 클라이언트로 보낼 수 있다. JDK 26에서는 버전 설정 자리에 `HTTP_3`를 넣을 수 있다. 클라이언트 단위와 요청 단위 모두에서 지정할 수 있다.

```java
HttpClient client = HttpClient.newBuilder()
    .version(HTTP_3)
    .build();

HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("https://dev.java"))
    .version(HTTP_3)
    .build();
```

발표자는 처음에 이것이 "enum 값 하나 추가한 작은 기능"이라고 생각했다고 고백한다. 실제로 API 표면에서는 enum 값 하나지만 뒤에 있는 작업량은 짐작하지 못했다고 한다. HTTP/1.1과 HTTP/2는 TCP 위에서 동작하고, HTTP/3는 UDP 위의 QUIC 프로토콜을 쓴다. 네트워크 스택이 다르므로 기존 연결을 HTTP/3로 업그레이드할 수 없다. HTTP/2는 보통 HTTP/1로 시작했다가 서버가 "나는 HTTP/2도 한다"고 알려 주면 연결을 업그레이드하는 식으로 쓰이지만, HTTP/3에서는 그렇게 할 수 없다. 따라서 버전 선택을 따로 고민해야 하며 네 가지 방식이 있다.

![HTTP/3 버전 선택의 네 가지 방식](../slides/39_86eK0Or2eIE/38m05s.jpg)

1. HTTP/2로 시작하고, 응답에서 HTTP/3를 지원한다고 하면 다음 요청부터 HTTP/3 사용
2. HTTP/2와 HTTP/3로 동시에 시작해 먼저 응답한 쪽을 계속 사용
3. HTTP/3로 시작하고, 서버가 지원하지 않아 타임아웃이 나면 HTTP/2로 재요청 (타임아웃을 기다리는 비용이 크다)
4. HTTP/3만 고집하고 안 되면 실패

각 방식을 선택하는 방법은 JEP와 문서에 나와 있다. DNS에는 이런 정보를 조회할 수 있는 레코드가 있지만, Java에서 DNS를 다루는 `InetAddress` API를 상당히 손봐야 그 정보를 노출할 수 있어 아직 하지 않았다. 불가능한 일은 아니지만 이런 API 변경은 깊은 작업이라 즉흥적으로 하지 않는다. 이 사용 사례가 있다면 메일링 리스트에 "HTTP/3를 이렇게 쓰는데 이런 문제가 있다"고 알려 달라고 한다. 실제 사용 사례에 대한 피드백은 OpenJDK 개발에 항상 중요하다.

HTTP/3 지원은 JDK 26에서 정식(final) 기능이다(JEP 517: HTTP/3 for the HTTP Client API). 발표자는 이 기능을 개발한 Daniel Jeliński와 Daniel Fuchs가 출연한 Inside Java Podcast 48편을 추천한다. 여러 RFC와 이미 여러 버전이 있는 QUIC 프로토콜을 구현해야 했고, 최근 JDK에서 가장 큰 pull request 중 하나였다고 한다.

## Java 26: Structured concurrency [38:30]

여기서 설명하는 내용 대부분은 JDK 21부터 26까지 공통이며, 달라진 부분은 따로 짚는다.

**비구조적 동시성의 문제.** 오늘날 동시성은 대개 오래 사는 `ExecutorService`가 어딘가에 있고, 필요한 곳 어디서든 작업을 제출하고, 편한 곳 어디서든 후속 계산을 이어 붙이고(`CompletableFuture`의 `then...`), 필요한 곳 어디서든 `get`으로 기다리는 식으로 조직된다(reactive streams를 쓰지 않는다면). 동시성이 코드베이스 전체에 흩어져 있는 것이다. 그 결과 다음이 어려워진다.

- 스레드 간 관계 파악: 스레드는 문제 해결의 일부 조각만 실행하므로 나머지 맥락이 보이지 않는다
- 여러 스레드에 걸친 오류·결과 처리
- 제어 흐름 분석
- 스레드 덤프 해석: 추가 도구나 tracing 없이는 무슨 일이 있었는지 이어 붙이기 어렵다

**구조적 프로그래밍과의 유비.** 발표자는 GOTO 시절에도 비슷한 일이 있었다고 말한다. 로직이 여기저기 있고 그 사이를 점프하던 시절, 해결책은 구조적 프로그래밍이었다. 단일 진입점과 명확히 정의된 탈출점을 규정해 의도적으로 자유를 제한했지만, 그 제한은 걸림돌이 아니었고 오히려 코드를 분석하기 쉽게 만들었다. 지금은 Java 메서드 중간으로 점프할 수 없고 `return` 같은 명확한 지점으로만 빠져나올 수 있을 만큼, 구조적 프로그래밍은 언어와 런타임에 깊이 스며들었다.

structured concurrency라는 용어는 OpenJDK 커뮤니티가 아니라 Martin Sustrik("Structured Concurrency")과 Nathaniel J. Smith("Notes on structured concurrency [...]")가 블로그 글에서 만들고 다듬었다. 정의는 이렇다. "실행 흐름이 여러 동시 흐름으로 갈라지면, 그 흐름들은 같은 코드 블록에서 다시 합쳐진다."

**코드 예제.** 이번에는 슬라이드를 건너뛰지 않고 단계별로 설명했다.

```java
// implicitly short-circuits on error
try (var scope = StructuredTaskScope.open()) {
    // spawns new (virtual) threads
    Subtask<String> a = scope.fork(this::taskA);
    Subtask<String> b = scope.fork(this::taskB);

    // waits explicitly for success
    // (throws error if there was one)
    scope.join();

    return a.get() + b.get();
} catch (FailedException ex) {
    // TODO: handle task errors
} // waits until all tasks/threads complete
```

1. `StructuredTaskScope.open()`은 정적 팩토리 메서드이고, 결과를 try-with-resources로 감싼다. 블록이 끝나면 scope가 닫히고 모든 스레드가 정리된 뒤에 다음으로 넘어간다.
2. `fork`로 하위 작업을 띄운다. 새 virtual thread를 만들며, virtual thread는 매우 저렴해서 개수를 셀 필요가 없다. `taskA`가 `String`을 반환하므로 `Subtask<String>`을 받는다.
3. `scope.join()`으로 모든 작업이 끝날 때까지 명시적으로 기다린다. 하나라도 실패하면 `join`이 예외를 던지므로, `join` 다음 줄에 도달했다면 모든 작업이 끝났고 성공한 것이다.
4. `Subtask.get()`으로 결과를 꺼낸다. `CompletableFuture.get()`처럼 블록하는 것이 아니라, 이미 결과가 준비돼 있어야 한다. `join` 전에 호출하면 `IllegalStateException`이 발생한다. 의미상 `Supplier.get()`에 가깝다.

**성질과 이점.** 이렇게 하면 스레드의 수명이 짧아진다. 작업 시간이 짧다는 뜻이 아니라(하위 작업이 10분 걸리면 스레드도 10분 산다), 작업이 시작될 때 시작하고 완료되면 끝나며 그 범위가 코드에서 눈앞에 보인다는 뜻이다. try 블록을 연 스레드, 즉 `join`에서 기다리는 스레드는 다른 스레드들보다 먼저 생기고 나중까지 살아 있다. 그래서 명확한 부모-자식, 형제 관계와 논리적 작업 그룹이 생기고, 오류 처리나 결과 수집 정책을 정의하기 훨씬 쉬워진다.

- 동시성의 범위(scope)를 정의한다
- 제어 흐름을 단순화한다
- 그룹 단위 결과·오류 처리를 단순화한다
- 스레드 관계를 보이게 만든다 (스레드 덤프에서, 그리고 곧 디버거에서)

`join`에서 대기 중일 때 스레드 덤프를 뜨면, 하위 작업을 실행하는 스레드에 "나는 소유자(부모)가 있다"는 정보가 나오고, 찾아보면 그 부모가 `join`에서 기다리는 스레드다. 아직 디버거에는 반영되지 않았지만, 디버깅할 때 스택을 거슬러 올라가다 "어떤 스레드 풀이 이걸 호출했다"에서 막히는 대신, 부모 스레드로 넘어가 그 맥락과 형제 스레드가 무엇을 하는지 탐색할 수 있게 된다. 드롭다운에서 아무 스레드나 고르는 것이 아니라 부모와 형제 관계를 따라가는 것이다.

**Joiner [45:44].** Java 25에서 이전 preview와 크게 달라진 부분이 결과와 오류를 어떻게 모으고 처리할지에 대한 정책이며, 이를 joiner라고 부른다. joiner를 `open` 메서드에 넘기면 결과·오류 정책이 된다. 기본 제공 joiner는 네 가지이고 직접 구현할 수도 있다. 발표자는 시간 관계상 빠르게 넘겼지만 슬라이드에 나온 예는 다음과 같다.

모든 작업을 기다리되 `join`이 예외를 던지지 않는 `awaitAll`:

```java
try (var scope = StructuredTaskScope.open(
        Joiner.awaitAll())) {
    var subtask = scope.fork(this::task);
    // never throws:
    scope.join();
    switch (subtask.state()) {
        case SUCCESS -> // ...
        case FAILED -> // ...
        case UNAVAILABLE -> // ...
    }
} catch (FailedException ex) {
    // TODO: handle task errors
}
```

가장 먼저 성공한 결과를 반환하는 `anySuccessfulOrThrow`:

```java
try (var scope = StructuredTaskScope.open(
        Joiner.<String> anySuccessfulOrThrow())) {
    // no need to grab the `Subtask` instances
    scope.fork(this::taskA);
    scope.fork(this::taskB);

    // returns the first successful result
    return scope.join();
} catch (FailedException ex) {
    // TODO: handle task errors
}
```

직접 구현하려면 `Joiner<T, R>` 인터페이스의 네 메서드를 구현해 `StructuredTaskScope::open`에 넘긴다. 슬라이드에 보이는 메서드는 `boolean onFork(Subtask<? extends T> subtask)`, `boolean onComplete(Subtask<? extends T> subtask)`, `void onTimeout()`, `R result() throws Throwable`이며, 발표자는 이 중 하나가 JDK 26에서 새로 추가됐다고 짚었다. scope가 작업을 fork하면 joiner의 `onFork`가 호출되고, 작업이 끝나면 `onComplete`가 호출되어 "이 작업은 실패하면 안 됐으니 예외를 던지자" 같은 판단을 내린다. 결과·오류 정책 전체가 joiner 안에 들어가는 구조다.

**Timeouts.** 추가 설정도 가능하며 그중 타임아웃이 흥미롭다. scope 수준에서 "이 블록 전체가 3초 안에 끝나야 한다"고 정의한다.

```java
var timeout = Duration.ofSeconds(3);
try (var scope = StructuredTaskScope.open(
        Joiner.<String> anySuccessfulOrThrow(),
        cfg -> cfg.withTimeout(timeout))) {
    // [... forks ...]

    // throws when timeout expires
    return scope.join();
} catch (TimeoutException ex) {
    // TODO: handle timeout
} catch (FailedException ex) {
    // TODO: handle task errors
}
```

**Scoped values와의 결합 [47:52].** 앞서 예고한 대로 structured concurrency는 scoped values와 잘 맞는다. structured task scope도 범위를 만들고, scoped value도 그 값이 보이는 범위를 만든다. structured concurrency 덕분에 어떤 스레드도 scope보다 오래 살지 않으므로, scoped value의 범위 안에서 연 scope의 모든 스레드는 별도 작업 없이 그 값을 그대로 볼 수 있다. 그래서 structured concurrency를 쓰면서 `ThreadLocal` 같은 것이 필요하다면 scoped values를 기본 선택으로 삼으라고 권한다.

슬라이드 예제에서는 `ANSWER`를 42로 묶은 범위 안에서 scope를 열고, 두 하위 작업이 각각 `ANSWER::get`을 실행한다. 두 자식 스레드 모두 42를 보므로 합은 84이고, 모든 자식 스레드가 끝난 뒤에도 바깥 범위에서는 여전히 42가 보인다.

```java
ScopedValue.where(ANSWER, 42).run(() -> { // scope
    try (var scope = StructuredTaskScope
            .open() {
                // child threads' scope
        var subA = scope.fork(ANSWER::get);
        var subB = scope.fork(ANSWER::get);

        scope.join();

        var result = subA.get()+subB.get();
        IO.println(result);  // "84"
    }           // all child threads completed
    IO.println(ANSWER.get()) // "42"
}
```

## Deprecation과 제거: final 필드 변경 제한 [48:55]

시간이 다 되어 PEM encoding은 다루지 못했고, 이미 사라진 기능 목록은 각자 확인하라며 넘어갔다. 발표자가 꼭 짚고 싶었던 것은 리플렉션을 통한 final 필드 변경이다.

- **무엇인가**: 리플렉션 API의 일부(`setAccessible`)로, 대부분의 final 필드 값을 바꿀 수 있다. 리플렉션을 쓰는 라이브러리를 사용한다면 익숙할 것이다
- **알아야 할 것**: 정확성(아무 코드나 아무 필드를 바꿀 수 있음)과 성능(예: constant folding 불가) 문제를 일으킨다. 기능 자체는 남지만 애플리케이션 소유자가 opt-in해야 한다. Java 26은 명시적으로 허용하지 않은 곳에서 final 필드를 변경하면 경고를 내고, 향후 버전에서는 허용하지 않은 곳에서 금지된다
- **해야 할 일**: `--enable-final-field-mutation`으로 특정 모듈에 final 필드 변경을 허용하고, 그 밖의 코드에 대해서는 `--illegal-final-field-mutation`을 사용한다

상위 개념은 integrity(무결성)이고, 이유는 성능과 정확성이다. 관련 흐름은 "Integrity By Default" 슬라이드에 정리돼 있다.

![Integrity By Default: deprecated 및 기본 비활성화 항목](../slides/39_86eK0Or2eIE/50m15s.jpg)

- Deprecated (for removal): `Unsafe`를 통한 메모리 접근 (24, JEP 498)
- 기본 비허용: final 필드 변경 (26, JEP 500), JNI (24, JEP 472), 동적 에이전트 (21, JEP 451)

발표자는 JEP 500(mutating final fields)을 꼭 읽어 보라고 당부한다. 지금 Java 25를 쓰며 26은 건너뛰고 벤더가 LTS를 제공하는 다음 버전을 기다릴 생각이라면, 그 사이에 이 동작이 바뀌므로 미리 준비해야 한다.

## 정리

- Java 21에서 25로의 업그레이드는 생각보다 걸림돌이 적다. 신뢰할 수 있는 테스트 스위트가 있다면 버전을 올리고 테스트가 통과하는지 보는 것으로 대부분 충분하다. "LTS"는 Java가 아니라 벤더 JDK의 속성이다.
- 업그레이드만으로 얻는 것이 많다. AOT 캐시로 기동 시간을 절반 가까이 줄일 수 있고, generational ZGC, `synchronized` pinning 제거, Helidon 기준 초당 요청 수 70~75% 증가 같은 개선이 따라온다. compact object headers는 트레이드오프가 있으니 직접 측정해 보자.
- JDK 26의 lazy constants(2차 preview)는 지연 초기화를 `final` 필드로 쓰게 해 주며 constant folding 혜택까지 준다. 다만 실패할 수 있는 initializer나 끝나지 않는 initializer는 피해야 한다.
- HTTP Client는 JDK 26에서 HTTP/3를 정식 지원한다. TCP와 QUIC/UDP의 차이 때문에 연결 업그레이드가 불가능하므로 네 가지 버전 선택 전략 중 하나를 골라야 한다.
- structured concurrency는 fork-join을 하나의 코드 블록에 가두어 오류 처리, 취소, 관찰성을 단순화한다. joiner로 결과·오류 정책을, 설정으로 타임아웃을 정하고, 스레드 간 값 전달에는 scoped values를 쓴다.
- JEP 500에 대비해 리플렉션으로 final 필드를 바꾸는 라이브러리가 있는지 확인하고, 필요하면 `--enable-final-field-mutation`으로 명시적으로 허용하자. JDK 26부터 경고가 나오고 이후 버전에서는 금지된다.
