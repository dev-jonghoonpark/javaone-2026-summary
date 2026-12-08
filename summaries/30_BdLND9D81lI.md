---
index: 30
id: BdLND9D81lI
title: "Better Tools for Immutable Data"
title_ko: "불변 데이터를 위한 더 나은 도구들"
speakers: ["Dan Smith (Oracle)"]
type: talk
category: language
tags: ["Records", "Value Classes", "Derived Record Creation", "Flexible Constructor Bodies", "Lazy Constants", "Final Arrays", "Valhalla", "Amber"]
tldr: "불변 데이터는 언어 기능이 아니라 '무엇을 모델링하는가'의 문제라는 관점에서 출발해, Java 11까지의 고전적 베스트 프랙티스를 records·sealed·patterns·early construction(Java 26 기준)과 value class, derived record creation, abstract record, deconstructor, lazy constants, final arrays 같은 향후 기능으로 단계적으로 갱신한 세션."
---

## 개요

Dan Smith는 Oracle Java Platform 팀의 Senior Developer로, 주로 Java 언어 기능을 담당한다. 전날에는 최근·향후 언어 기능을 훑는 발표를 했고, 이 세션에서는 그중 일부와 라이브러리·VM 기능을 묶어 "불변 데이터(immutable data)를 다루는 데 이 기능들이 어떻게 도움이 되는가"라는 한 가지 렌즈로 다시 살펴본다.

발표의 출발점은 정의다. 불변 데이터는 `final` 필드 같은 특정 언어 기능이 아니라 **객체가 무엇을 표현하느냐에 대한 모델링 속성**이다. 그렇다고 언어 기능이 무의미한 것은 아니고, 편의성과 무결성 보장, 성능을 높여 준다. 이 전제 위에서 발표는 세 단계로 진행된다. 먼저 Java 11까지의 "Classic Java" 베스트 프랙티스 목록을 만들고, Java 17~26에 들어온 기능(switch 개선, sealed class, record, pattern, flexible constructor bodies)으로 목록을 보강한 다음, Amber·Valhalla에서 진행 중인 기능(derived record creation, abstract record, value record/class, deconstructor, 안전한 역직렬화, final 필드의 반사적 변경 금지, lazy constants, final arrays)을 반영한 "미래의 베스트 프랙티스"로 마무리한다.

결론은 단순하다. 가능하면 value record를 쓰고, record가 맞지 않으면 deconstructor와 value class로 최대한 비슷한 이점을 얻고, 생성은 early construction 단계에서 끝내고, 지연 초기화는 `LazyConstant`, 배열은 `final` 배열과 선언적 초기화를 쓰라는 것이다. 다만 향후 기능은 모두 아직 유동적이라는 단서가 붙는다.

## 객체지향의 큰 아이디어와 "모든 것은 객체다" [01:03]

1996년 무렵 Java가 등장했을 때 개발자들이 받아들인 객체지향의 핵심 아이디어는 다음과 같다(슬라이드 "Big Ideas of Object-Oriented Programming, c. 1996").

- 변수들을 관련 함수와 함께 묶는다.
- 그 묶음을 공유 가능한 메모리 위치에 두고 객체라고 부른다. 여러 컴포넌트가 같은 참조로 같은 객체를 가리킨다.
- 생성자로 새 객체를 만들고 적절한 초기 상태로 구성한다.
- 객체와의 상호작용을 공개된 인터페이스로 제한하고, 이를 클래스라고 부른다.
- 인터페이스를 확장할 수 있게 하고, 한 객체가 여러 인터페이스를 지원하게 한다.
- 애플리케이션은 객체들의 묶음이다.

"모든 것이 객체"라는 말은 곧 객체의 우주 안에 성격이 전혀 다른 것들이 섞여 있다는 뜻이다. 프로세스와 상태 머신을 표현하는 객체, 데이터(대개 불변)를 표현하는 객체, 그리고 함수·알고리즘처럼 변수 없이 행위만 가진 객체가 있다. 객체가 이 모두를 담을 만큼 강력하다는 점은 큰 장점이다. 하지만 "전형적인 객체"를 떠올릴 때는 그중 하나를 염두에 두게 되고, Java 설계자들은 프로세스·상태 머신 쪽을 기준으로 삼았다. 그래서 Java에서는 모든 필드가 기본적으로 가변이고, 바꾸지 않으려면 `final`로 명시적으로 opt-in해야 한다.

![모든 것은 객체: 프로세스·상태 머신, 함수·알고리즘, 불변 데이터](../slides/30_BdLND9D81lI/03m15s.jpg)

## 불변 데이터란 무엇인가 [03:50]

모든 객체에는 **내부 상태(internal state, 필드에 저장된 값)**와 **외부 상태(external state, 객체가 모델링하는 것)**가 있다. 둘은 같지 않다. 필드 값이 곧 표현하는 대상은 아니며, 표현 대상은 더 높은 추상 수준에 있고 필드는 그에 관한 정보를 저장하는 수단일 뿐이다.

객체가 불변 데이터를 모델링한다면 다음 성질을 갖는다.

- 시간이 지나도 같은 사실·개념·정보를 나타낸다.
- 메서드 결과가 항상 같다. 이전 질의에 대한 관찰 가능한 "기억"이 없다. getter를 다섯 번 호출하면 다섯 번 같은 결과가 나온다.
- 제대로 초기화된 뒤에는 대개 여러 스레드 사이에서 자유롭게 공유할 수 있다.
- 다른 값으로 매핑하는 연산은 기존 객체를 파괴하지 않고 새 객체를 만든다. 두 수를 더하면 원래 수를 바꾸지 않고 세 번째 수를 만든다.
- 동등한 두 객체(`x.equals(y)`)는 서로 바꿔 써도 된다. `equals`가 "같다"의 기준이다.

반대로 가변 객체는 시간에 따라 변하는 속성을 표현하고, 메서드 호출은 속성을 바꾸는 자극이며 객체는 그 자극을 "기억"한다. 따라서 타이밍과 동시성을 신중히 관리해야 한다.

Smith는 대학 시절 스무고개를 하면서, 자기가 생각하는 대상이 상대가 직전 질문에 쓴 단어 수에 따라 바뀌도록 했던 일화를 꺼낸다. 질문이 대상 자체를 바꾸는 것, 즉 기억이 있는 것이 불변 데이터가 아닌 것의 전형이다(친구들은 별로 좋아하지 않았다고 한다).

이 부분의 핵심 문장은 슬라이드에 따로 강조되어 있다.

> "Immutable data" describes the entity being modeled, not the language features being used

숫자는 어떤 언어로 어떤 도구를 써서 모델링하든 불변 데이터다. 언어 기능은 그것을 더 쉽게 만들고, 무결성을 보장하고, 특정 패턴을 장려할 수 있을 뿐이다.

## 불변성, 초기화, 그리고 final 필드 [07:20]

Java에서 새 객체를 초기화하는 유일한 방법은 변경(mutation)이다. 필드가 이후에 절대 바뀌지 않더라도 생성 시점에 최소 한 번은 값을 써 넣는다. 그래서 모든 객체는 한동안 가변이고, 어느 시점에 "초기화 완료"로 간주되어 불변으로 취급된다. 이 전환은 비공식적일 수 있다. 보통은 생성자 끝이지만 더 늦을 수도 있다. 리스트를 할당해 몇 개 넣은 뒤 "이제 불변으로 취급하겠다"고 하는 컬렉션 API 사용 패턴, for 루프로 배열을 채운 뒤 손대지 않는 배열 패턴이 그 예다.

![가변 구간과 불변 구간: 생성자 끝에서 바뀌거나 그보다 늦게 바뀐다](../slides/30_BdLND9D81lI/07m40s.jpg)

`final` 필드는 가변성 관리에 도움이 되지만 불변 데이터와 같은 개념은 아니다.

- `final`이 (대체로) 보장하는 것은 "생성자가 끝난 뒤 그 변수가 더 이상 가변이 아니다"뿐이다.
- 배열처럼 생성이 끝난 뒤에야 "초기화"되는 객체가 있다.
- 일부 불변 데이터 객체는 캐시처럼 가변 내부 상태를 갖는다. 다음 호출을 최적화할 뿐 결과를 바꾸지는 않는다.
- `final` 필드가 불변 데이터가 아닌 객체를 참조할 수도 있다. 그러면 필드가 `final`이라는 사실만으로는 아무것도 보장되지 않는다.

결국 불변 데이터는 비공식적인 데이터 모델링 속성이며, `final` 같은 도구는 "이것이 무엇을 표현하는가"를 고민하는 일을 대신하지 못한다.

## 불변 데이터 모델링의 위험 요소 [10:20]

슬라이드에 정리된 위험은 네 가지다.

- **우발적(또는 악의적) 변경**: "만든 뒤 아무도 안 바꾸길 바라는" 리스트를 누군가 실수로 바꾸면 일관된 결과라는 가정이 무너진다. HashMap의 키로 넣은 객체에 원소를 추가해 hashCode가 바뀌면 맵에서 찾을 수 없게 된다.
- **초기화 완료 전 공개**: 가변 구간에 있는 객체를 완전히 만들어졌다고 믿는 쪽(다른 스레드 포함)에 넘기면, 상대는 아직 불변이 아닌 것을 불변으로 취급한다.
- **부수적 내부 상태에 대한 의존(`==`, `synchronized`)**: 모든 Java 객체에는 동기화 모니터가 있다. 단순한 숫자를 표현하려는 객체라도 누구나 그 객체로 `synchronized`할 수 있고, 잠금·해제는 일종의 상태 변경이며 다른 쪽에서 관찰할 수 있다. 사용자가 이런 기능에 의존하지 못하게 막을 방법이 없다.
- **객체 할당의 불편함과 오버헤드**: 필드 다섯 개짜리 record에서 하나만 바꾸려 해도 나머지 넷을 모두 꺼내 생성자로 다시 넘겨야 한다. 가변 데이터라면 필드 하나만 바꾸면 된다. 초기 Java에서 불변성을 피했던 이유 중 하나다. 새 객체를 계속 만들면 메모리 관리 부담이 커진다는 인식도 있었지만, Smith는 이 통념을 좋은 가정으로 보지 않는다. VM은 이런 비용을 상당히 잘 제거한다.

## Classic Java(~11)의 베스트 프랙티스 [13:36]

Java 11까지를 기준으로 한 Smith의 목록은 다음과 같다.

- `final` 필드를 선호하고 생성자에서 초기화한다.
- `toString`/`equals`/`hashCode`를 항상 오버라이드해 객체 identity가 이 메서드들로 노출되지 않게 한다.
- 객체가 커서 한 번에 생성하기 불편하면 builder API나 컴포넌트 갱신용 편의 메서드("withers")를 제공한다.
- 새 객체를 할당해도 대개 괜찮다. VM은 escape analysis와 generational GC에 능하다.
- 복제(`Object[].clone()`)나 래핑(`Collections.unmodifiableList`)으로 데이터를 보호한다. 배열은 들어올 때나 나갈 때 복제한다.
- 불변성을 염두에 두고 설계된 API를 선호한다. JDK 예: `String`, `java.io.File`, `java.net.URL`, `java.nio.file`, `java.time`, `List.of`, `java.util.Optional`.
- 선언적·함수형 스타일을 선호한다.

`String`이 처음부터 불변이었던 것은 C의 문자열과 비교해 큰 차이를 만들었다. 반면 `java.util.Date`처럼 가변으로 설계된 API도 있어서 모든 설계가 좋았던 것은 아니라고 평가한다.

## 현대 Java 기능: switch, sealed, record, pattern [16:47]

이 섹션은 짧게 지나간다고 예고했지만, Java 17·21·25에 들어온 기능을 하나씩 짚는다.

### Switch 개선 (JEP 361)

```java
switch (day) {
    case MONDAY, FRIDAY -> logger.log(1);
    case TUESDAY -> logger.log(2);
    case THURSDAY -> logger.log(3);
    case WEDNESDAY -> throw new RuntimeException();
}

int i = switch (day) {
    case MONDAY, FRIDAY -> 1;
    case TUESDAY -> { yield 2; }
    case THURSDAY -> 3;
    case SATURDAY, SUNDAY -> day.ordinal() + 7;
    case WEDNESDAY -> throw new RuntimeException();
};
```

- 화살표(`->`) 형식의 case는 표현식·블록·`throw` 본문을 가지며 fall-through가 없고, `FOO, BAR`처럼 여러 case를 나열할 수 있다.
- switch를 표현식으로 쓸 수 있다. 각 case가 `cond ? exp1 : exp2`처럼 결과를 만들고, 블록에서는 `yield`로 결과를 낸다.
- 표현식 switch는 `default`나 enum 전체 열거로 exhaustive해야 한다. 런타임에 새 case가 생기면 암묵적으로 `MatchException`을 던진다.

불변 데이터 관점에서 중요한 점은, case마다 필드나 지역 변수를 변경하는 대신 결과를 바로 만들어 대입할 수 있다는 것이다.

### Sealed Classes (JEP 409)

```java
public sealed interface Shape
    permits Circle, Rectangle, WeirdShape { ... }
public final class Circle
    implements Shape { ... }
public abstract sealed class Rectangle
    implements Shape
    permits TransparentRectangle, FilledRectangle { ... }
public final class TransparentRectangle
    extends Rectangle { ... }
public final class FilledRectangle
    extends Rectangle { ... }
public non-sealed class WeirdShape
    implements Shape { ... }
```

- `final`이 아닌 클래스·인터페이스를 공개적으로 접근 가능하게 하면서도 공개적으로 확장 가능하지는 않게 만든다.
- `sealed` 수식어와 `permits` 절로 표현한다. 허용된 하위 클래스는 같은 패키지나 named module에 있어야 하고, 모두 같은 파일에 있으면 `permits`를 생략할 수 있다.
- 각 하위 클래스는 명시적으로 `final`, `sealed`, `non-sealed` 중 하나여야 한다.
- 무결성 보장: 허용되지 않은 하위 클래스는 로드할 수 없다. 허용 목록은 API의 일부로 javadoc에 문서화되고, 컴파일러는 불가능한 캐스트를 판별할 수 있다.

데이터 모델링 측면에서 sealed는 "여러분이 마주칠 경우는 이 세 가지뿐"이라는 정보를 사용자에게 전달한다. 단일 클래스로 표현되는 데이터도 있지만 이질적인 경우들이 섞인 데이터도 있고, sealed는 여러 경우를 허용하면서 그 집합을 닫아 준다.

### Record Classes (JEP 395)

```java
record Name(String first, String last) {}

record Range(int lo, int hi) {
    public Range {
        if (lo > hi) {
            var s = "(%d,%d)".formatted(lo, hi);
            throw new IllegalArgumentException(s);
        }
    }
}

record Vector(int[] vals) {
    public Vector { vals = vals.clone(); }
    Vector(List<Integer> l) { this(l.toArray(new int[0])); }
    @Override public int[] vals() { return vals.clone(); }
    // also needs to override toString, equals, hashCode...
}
```

- 불변 데이터 운반체("nominal tuple")를 정의하는 간단한 방법이다. 일반 클래스보다 쓰기도 읽기도 쉽고 버그 위험이 적다.
- 본문의 private 필드 대신 헤더에 public 컴포넌트를 선언한다. 외부 상태가 곧 내부 상태다.
- 암묵적 멤버: 컴포넌트마다 private final 필드와 public getter, 매칭되는 파라미터를 가진 canonical constructor, 컴포넌트 기반 `toString`/`equals`/`hashCode`.
- 생성자를 커스터마이즈할 수 있고, compact 형식은 파라미터 선언과 필드 대입을 암묵적으로 처리한다. 메서드도 커스터마이즈할 수 있지만 객체의 "본질"은 유지해야 한다.
- 항상 암묵적으로 `final`이고 `static`이다(로컬로 선언할 수는 있다). 직렬화·역직렬화는 getter와 canonical constructor를 통한다.

`Name` 한 줄로 앞의 classic 베스트 프랙티스 상당수를 공짜로 얻는다. `Vector` 예처럼 접근자를 오버라이드해 내부 배열을 복제해서 돌려줄 수는 있지만, 반환 타입은 같아야 한다.

### Patterns (JEP 394 & 440 & 441)

```java
if (obj instanceof String s) { // this form allowed in 17
    ... s.substring(1, 5) ...
}

public boolean equals(Object o) {
    if (!(o instanceof ThisRecord(String s2, int i2)))
        return false;
    return s.equals(s2) && i == i2;
}

return switch (getShape()) {
    case Circle c -> ...;
    case TransparentRectangle r -> ...;
    case FilledRectangle r -> ...;
    case WeirdShapeRecord(Point(int x, int y), var foo)
        when x > y -> ...;
    case WeirdShape w -> ...;
};
```

- pattern은 테스트와, 테스트가 성공했을 때의 변수 선언을 함께 표현한다.
- type pattern은 타입을 검사하고 값을 새 지역 변수에 바인딩한다. record pattern은 record 타입을 검사하면서 컴포넌트가 중첩 pattern과 일치하는지도 확인한다.
- `instanceof`는 pattern 테스트를 수행하고, 테스트가 참인 범위에 변수를 둔다.
- `switch`는 case마다 pattern 테스트를 한다. 입력은 어떤 참조 타입이든 되고, 위에서 아래로 테스트하며, `when`으로 부가 조건을 붙일 수 있고, sealed class 정보를 활용해 exhaustive해야 한다.
- `null`은 명시적인 `case null`이나 unconditional record pattern에만 매칭된다.

중첩 pattern으로 데이터 깊숙이 들어가 필요한 조각을 꺼낼 수 있어서, if-else나 중첩 루프 없이 핵심 로직이 드러난다.

### Record로 불변 데이터를 모델링하는 이점 [22:50]

- 내부 상태가 곧 외부 상태이고, 암묵적이며 `final`이다.
- 정의·생성·질의·해석이 모두 쉽다. 이름과 두 컴포넌트만 보면 무엇을 표현하는지 알 수 있다.
- record pattern 덕분에 "어떻게 찾을지"에 매달리지 않고 "무엇을 원하는지"만 말하면 된다.

## Flexible Constructor Bodies와 early construction (JEP 513) [23:25]

Flexible constructor bodies에는 두 측면이 있다. `super(...)`나 `this(...)` 호출을 생성자 본문 아래쪽으로 내릴 수 있고, 그 호출 전에 필드를 대입할 수 있다.

```java
class Person {
    String name;
    int age;
    Person(String name, int age) {
        // implicit super();
        if (name.isEmpty())
            throw Validate.badName(name, this); // danger!
        this.name = name; this.age = age;
    }
}

class Employee extends Person {
    String officeID;
    Employee(String name, int age, String officeID) {
        if (age < 18) throw Validate.badAge(age);
        this.officeID = officeID;
        super(name, age);
    }
}
```

- 생성자 호출 이전 코드가 prologue, 이후가 epilogue다.
- early construction 코드(prologue와 호출 인자 표현식)는 제약이 많다. 필드 대입 외에는 `this`를 쓸 수 없고, 한정되지 않은 인스턴스 메서드를 호출할 수 없고, 람다·로컬 클래스로 `this`를 캡처할 수 없고, `return`할 수 없고, 필드 initializer도 아직 실행되지 않았다.
- late construction 코드(initializer와 epilogue)는 `this`를 신중하게 다뤄야 한다.
- 무결성 보장: early construction 중에 대입된 필드는 기본값 상태로 관찰되는 일이 결코 없다(동시성 경쟁을 통한 경우는 예외).

`Employee` 예에서 `officeID`는 `super` 호출 전에 이미 설정된다. 상위 생성자가 `this`를 검증 도구에 넘겨 `toString`을 부르는 식의 위험한 일을 해도 필드는 이미 채워져 있다. `final` 필드와 함께 쓰면 특히 유용하다.

![Early & Late Construction: 하위 클래스에서 Object까지 올라가는 early 단계, 내려오는 late 단계](../slides/30_BdLND9D81lI/25m00s.jpg)

다이어그램은 생성 과정 전체를 보여 준다. 왼쪽 Early C → Early B → Early A로 올라가 `Object`에 도달한 뒤, Late A → Late B → Late C로 내려온다. early 단계는 제약이 크지만, 그 단계에서 최대한 객체를 구성해 두면 late 단계에서 일어나는 일은 필드가 설정되기 전에 관찰되는 위험으로부터 보호된다.

## Modern Java(26) 기준의 베스트 프랙티스 [25:11]

Classic 목록에 다음 네 항목이 추가된다.

- record class를 선호한다.
- 이질적인 데이터는 sealed 계층으로 모델링한다.
- 데이터 질의와 처리는 pattern과 switch 표현식으로 한다. 모든 경우를 나열한 visitor 인터페이스를 정의하고 사용자가 구현해 넘기면 올바른 메서드로 콜백하는 복잡한 구조가 필요 없다.
- early construction 중에 필드를 대입하고, 생성자에서 `this`에 의존하지 않는다.

![Modern Java 베스트 프랙티스: 기존 목록 + 4개 항목](../slides/30_BdLND9D81lI/26m40s.jpg)

## 향후 기능 1: Derived Record Creation (JEP 468) [26:45]

이후 기능에는 슬라이드에 "27+?"라는 표시가 붙어 있고, 발표 말미에 Smith는 이 섹션의 내용은 모두 바뀔 수 있으며 일부는 더 성숙했고 일부는 덜 성숙했다고 덧붙인다.

record에서 컴포넌트 하나만 바꾼 사본을 만드는 번거로움을 해결하는 것이 derived record creation이다.

```java
record Point(double x, double y) {
    Point yReflect() {
        return this with { x = -x; };
    }
    Point xReflect() {
        return this with { y = -y; };
    }
}

Point transform(Point p) {
    return p with { x = x*10; y = y*10; }
             with { x = x-100; y = y+80; };
}
```

- `with { ... }`로 다른 record 객체에서 새 record 객체를 파생한다. 번거로운 생성자 호출의 대안이다.
- 의미: record pattern처럼 record를 분해하고, 컴포넌트 이름으로 새 지역 변수를 바인딩하고, 블록을 실행해 지역 변수를 바꾸고, 바뀐 값으로 새 인스턴스를 만든다.
- 입력은 어떤 표현식이든 되고, `with`를 연쇄할 수 있다.

## 향후 기능 2: Abstract Records [28:20]

현재 모든 record는 `java.lang.Record`를 상속하고 `final`이다. abstract record는 인스턴스화할 수 없지만 하위 record들과 컴포넌트를 공유하는 record를 선언할 수 있게 한다.

```java
sealed abstract record Expression(Position loc) {}

record Literal(Position loc, double val)
        extends Expression {
    // implicit constructor:
    // Literal(Position loc, double val) {
    //     super(loc); this.val = val;
    // }
}
record Variable(Position loc, Id name)
        extends Expression {}
record Unary(Position loc, Id op, Expression expr)
        extends Expression {}
record Binary(Position loc, Id op,
              Expression expr1, Expression expr2)
        extends Expression {}
```

- abstract record도 getter와 record pattern을 지원한다.
- 다른 record만 확장할 수 있고, sealed로 만들 수 있다.
- 암묵적 `super` 호출을 쓰면 하위 클래스는 같은 이름의 컴포넌트를 선언해야 하고, 언어가 매칭되는 컴포넌트를 상위 생성자에 자동으로 넘긴다.
- 명시적 `super` 호출을 쓰면 하위 클래스가 자기 컴포넌트에서 상위 컴포넌트를 유도할 수 있다.

표현식 AST처럼 모든 변형이 위치(`loc`)를 공유하는 경우, sealed와 결합해 변형별로는 switch로 모든 경우를 다루고, 위치만 필요할 때는 상위 타입으로 추상적으로 다룰 수 있다.

## 향후 기능 3: Records의 early construction [30:27]

```java
sealed abstract record Expression(Position loc) {}

record Literal(Position loc, double val)
        extends Expression {
    Literal {
        validate(val); // early construction!
        // implicit super(loc);
    }
}
```

- 앞으로는 모든 record가 canonical constructor 본문의 **끝**에서 암묵적으로 `super(...)`를 호출하도록 컴파일하는 방향을 검토 중이다.
- 생성자 본문 전체가 early construction 코드가 되므로 `this`를 쓸 수 없다. 명시적 `super(...)`를 쓴다면 그 전에 모든 record 필드를 설정해야 한다.
- record 생성자는 대개 직접 작성하지 않거나 작은 검증 정도만 넣기 때문에, 컴파일 전략만 바꿔도 큰 무리가 없다.
- VM이 early 초기화된 record 필드 읽기를 더 최적화할 수 있다. 필드를 한 번 읽은 결과가 이후 모든 읽기 결과와 같다는 새 무결성 보장을 VM이 신뢰할 수 있기 때문이다.

## 향후 기능 4: Value Records (JEP 401) [31:32]

```java
value record Point(double x, double y) {}

value record Color(byte r, byte g, byte b) {
    Color(int r, int g, int b) {
        this((byte) r, (byte) g, (byte) b);
    }
}
```

- record에 `value` 수식어를 붙여 identity에 의존하지 않음을 나타낸다.
- 인스턴스는 value object가 된다. 같은 클래스에 같은 필드를 가진 다른 인스턴스와 구별할 수 없고, `==`는 필드 값끼리 재귀적으로 `==`를 비교하며, 모니터가 없어 `synchronized`할 수 없다.
- "The JVM loves value objects!" identity가 없다는 것을 알면 VM은 객체를 필드 값으로 분해하고 원하는 대로 재배치할 수 있다.
- 대부분의 record는 identity가 필요 없으므로 value class로 선언하기에 적합하다.

### VM이 할 수 있는 일: flattening [32:36]

`Color[]` 배열을 예로 든다. 일반 객체라면 배열은 메모리 주소의 목록(`87fb4ad2`, `62f3c2a0`, ...)이고, 각 주소는 `class=3e6`, `monitor=0` 헤더와 `r`, `g`, `b` 필드를 가진 `Color` 객체를 가리킨다. 각 `Color` 객체는 다시 클래스(`value record Color`)를 가리킨다.

![Arrays of pointer-encoded references](../slides/30_BdLND9D81lI/32m35s.jpg)

value record라면 VM은 참조를 포인터 대신 색상 데이터 자체로 인코딩할 수 있다. 배열 원소는 `[1|ff|30|00]`, `[1|ff|30|8d]`, `[0|00|00|00]`처럼 null 여부 플래그와 r, g, b 바이트로 구성되고, 클래스 정보는 배열 쪽이 갖고 있으므로 원소를 읽을 때 어떻게 해석할지 알 수 있다. 포인터를 따라가는 메모리 접근과 객체 헤더 오버헤드가 모두 사라진다.

![Arrays of flattened references](../slides/30_BdLND9D81lI/33m05s.jpg)

이 밖에도 메모리 내 데이터 인코딩을 개선하는 여러 기법이 있으며, 이것은 그중 한 예다.

## 향후 기능 5: Record Pattern 개선 [33:39]

```java
record Point(double x, double y) {}
record Circle(Point center, double radius) {}

void draw(Circle c) {
    Circle(Point(var x, var y), var r) = c;
    canvas.drawCircle(x, y, r);
}

int quadrant(Point p) {
    return switch (p) {
        case Point(0.0, 0.0) -> 0;
        case Point(var x, 0.0) -> x>0.0 ? -1 : -3;
        case Point(0.0, var y) -> y>0.0 ? -2 : -4;
        case Point(var x, var y) when x>0.0 && y>0.0 -> 1;
        case Point(var x, var y) when x<0.0 && y>0.0 -> 2;
        ...
    };
}
```

- record pattern을 지역 변수 선언에 쓸 수 있다. 한 객체에서 여러 변수를 한 번에 설정하며, 여러 메서드 호출로 컴포넌트를 파고들 필요가 없다. 이때 pattern은 입력 타입에 대해 exhaustive해야 하고, `null` 같은 런타임 불일치는 예외를 던진다.
- record pattern의 컴포넌트에 상수를 쓸 수 있다(`instanceof`와 switch 모두). 숫자 리터럴, 문자열, enum 상수가 대상이다. 타입이 아니라 특정 값을 기대하는 경우를 직접 표현한다.

여기까지 반영하면 베스트 프랙티스는 "**value** record class를 선호한다", "이질적 데이터는 **abstract record**와 sealed 계층으로 모델링한다"로 갱신된다.

## Record로 모델링할 수 없는 데이터 [35:40]

모든 불변 데이터가 record라는 좁은 틀에 맞는 것은 아니다. 슬라이드가 꼽은 경우는 다음과 같다.

- 내부 상태 ≠ 외부 상태: 지연 계산되는 캐시가 있거나, 인코딩된 데이터가 record 컴포넌트와 다른 타입인 경우
- record가 아닌 클래스를 상속해야 하거나, 자신이 확장 가능해야 하는 경우
- 호환성 제약
- 배열로 표현해야 하는 경우

목표는 record의 이점을 이런 클래스에도 최대한 적용하는 것이다. record와 똑같은 혜택을 얻지는 못하고 코드도 더 써야 하지만, 일부 기능에라도 연결할 수 있으면 큰 힘이 된다.

## 향후 기능 6: Value Classes (JEP 401) [36:46]

```java
value class EURCurrency {
    private int cs;  // implicitly final
    private EURCurrency(int cs) { this.cs = cs; }

    public EURCurrency(int euros, int cents) {
        this(euros * 100 +
             (euros < 0 ? -cents : cents));
    }

    public int euros() { return cs/100; }
    public int cents() { return Math.abs(cs%100); }

    public String toString() {
        return "€%d,%d".formatted(euros(), cents());
    }
}
```

- 모든 필드가 암묵적으로 `final`이다(변경 불가).
- record처럼 모든 필드를 early construction 중에 설정해야 하며, 암묵적 `super()`가 생성자 끝에 배치되어 이 요구를 쉽게 만족시킨다.
- `abstract` value class나 `Object`만 확장할 수 있지만, 인터페이스는 무엇이든 구현할 수 있고 메서드도 자유롭다.
- 인스턴스는 value object이므로 앞서 value record에 대해 말한 성질과 VM 최적화가 모두 적용된다.
- 대부분의 불변 데이터 클래스는 identity가 필요 없으므로 value class에 적합하다.

Smith는 이 기능을 성능을 짜낼 때 쓰는 최적화로 보는 시각을 경계한다. identity가 필요 없고, 오히려 identity 때문에 사용자가 인스턴스를 오용할 수 있다면 identity를 포기하는 편이 설계상 더 낫다는 것이 의도다.

## 향후 기능 7: Class와 Interface의 Deconstructor [37:50]

```java
interface Color(byte r, byte g, byte b) {
    byte r(); byte g(); byte b();
}

value class ColorImpl(byte r, byte g, byte b)
        implements Color {
    int bits;
    ColorImpl(byte r, byte g, byte b) {
        bits = (r << 16) | (g << 8) | b;
    }
    public byte r() { return (byte) (bits >> 16); }
    public byte g() { return (byte) (bits >> 8); }
    public byte b() { return (byte) bits; }
    public int bits() { return bits; }
}

Color c = ...;
Color(var r, var g, var b) = c;
```

- 목표는 클래스가 record가 될 수 없을 때 기능이 갑자기 끊기는 "functionality cliff"를 피하는 것이다.
- 클래스와 인터페이스도 record처럼 컴포넌트 목록을 선언할 수 있다. 그러면 클래스·인터페이스는 이름과 타입이 일치하는 getter를 선언해야 하고, deconstruction pattern으로 이 getter들을 한꺼번에 호출할 수 있다.
- 클래스에 시그니처가 일치하는 생성자가 있으면 derived creation(`expr with { ... }`)도 지원된다. 분해해서 블록에 넘기고 끝에서 다시 생성하는 데 필요한 정보가 모두 갖춰지기 때문이다.
- 클래스 선언은 record보다 손이 많이 가지만, 내부 상태가 외부 상태와 다를 때 적합하다. 위 예에서 `ColorImpl`은 세 바이트를 `int bits` 하나로 인코딩한다.

## 향후 기능 8: 안전한 역직렬화와 marshalling API [39:54]

불변 데이터는 어떤 형태로든 직렬화해야 하는 경우가 많은데, 전통적인 Java 직렬화 방식은 불편하다.

```java
value class Box(Object o)
        implements Serializable {
    private Object o;
    public Box(Object o) { this.o = o; }
    public o() { return o; }
}

ObjectInputStream in = ...;
Box b = (Box) in.readObject();
        // what happens here?
```

기존 방식(value class에서는 지원되지 않음):

1. 생성자를 실행하지 않고 새 `Box`를 할당한다(VM이 초기화되지 않은 객체 생성을 허용하는 "마법").
2. `Box`를 직렬화 캐시에 저장한다.
3. `o`를 역직렬화한다. 이 과정에서 임의의 사용자 코드가 실행되고, 그 코드가 캐시에서 초기화되지 않은 `Box`를 꺼내 메서드를 호출할 수 있다.
4. `Box`의 (final) 필드를 직접 수정한다.

생성자가 있어도 쓰이지 않고 눈에 보이지 않는 "추가 생성자"가 있는 셈이라 놓치기 쉽다.

record 방식의 안전한 역직렬화(value class에서도 동작):

1. `o`를 역직렬화한다(임의의 사용자 코드 실행).
2. `new Box(o)`를 호출한다.
3. `Box`를 직렬화 캐시에 저장한다.

이 프로토콜을 다른 클래스에도 확장하는 것이 목표다. 완전히 생성된 뒤에만 객체가 공개되므로, 클래스 작성자는 모든 인스턴스가 자기 생성자와 검증을 거쳤다고 확신할 수 있다. 대부분의 사용 사례에서 전통적 직렬화를 대체할 예정인 **marshalling API**도 비슷한 프로토콜을 쓸 것이다.

## 향후 기능 9: final 필드의 반사적 변경 금지 [43:08]

불변 데이터 클래스의 인스턴스를 간접적으로 만들려고 reflection으로 final 필드를 건드리는 코드도 있다.

```java
class C {
    private final String s;
    public C() { s = null; }
    public String toString() { return "C("+s+")"; }
}

<T> T makeNew(Class<T> c, String s)
        throws ReflectiveOperationException {
    T obj = c.getConstructor().newInstance();
    Field f = c.getDeclaredField("s");
    f.setAccessible(true);
    f.set(obj, s); // IllegalAccessException
    return obj;
}
```

- Java 5부터 reflection으로 final 필드를 수정할 수 있었다. 의도는 생성을 흉내 내는 것이지만 무결성 제약이 없다.
- 위험: 불변 데이터의 형태가 바뀌어 불변식이 깨지고, reflective "생성" 중에 초기화되지 않은 필드에 우발적으로 의존할 수 있으며, JVM은 모든 final 필드가 바뀔 수 있다고 가정해 접근을 최적화하지 못한다.
- 해결: Java 26에서 JEP 500으로 경고가 도입되었고, 향후 에러가 된다(`f.set`이 `IllegalAccessException`을 던진다).
- 대신 `sun.reflect.ReflectionFactory` 같은 API를 쓰는 것이 권장된다.
- 특정 코드에 대해서는 명령줄 옵션으로 기존 동작을 다시 켤 수 있다.

```
java --enable-final-field-mutation=module
```

오래된 동작이라 한 번에 끊지 않고 경고 단계를 거치므로 대부분의 경우 하드 브레이크는 없다. 다만 value class는 예외다. 필드가 early에 초기화되고 이후 바뀌지 않는다는 것이 강한 요구 사항이라, reflection으로 final 필드를 바꾸는 것도, 기존 방식의 역직렬화도 value class에서는 동작하지 않는다. 이런 동작은 모두 deconstructor와 재생성 기반 기능으로 옮겨 가야 한다.

## 향후 기능 10: Lazy Constants (JEP 531) [45:12]

```java
class OrderController {

    // OLD:
    // private Logger logger = null;

    // NEW:
    private final LazyConstant<Logger> logger =
        LazyConstant.of(() ->
            Logger.create(OrderController.class));

    void submitOrder(User user, List<Product> products) {
        logger.get().info("order started");
        ...
        logger.get().info("order submitted");
    }

}
```

- 어떤 필드는 초기화 비용이 커서 값이 실제로 필요할 때까지(필요 없다면 영원히) 미루는 편이 낫다.
- `LazyConstant`는 람다 표현식으로 객체를 지연 계산하고 이후 재사용하도록 캐시한다.
- `LazyConstant.get`은 단 한 번 계산된 같은 값을 항상 반환한다.
- final 필드와 달리 생성이 끝난 한참 뒤에 계산될 수 있다.
- 리스트, 셋, 맵의 지연 계산도 지원한다.
- "The JVM loves LazyConstants!"

현재 preview API이며 가까운 시일 내에 정식이 될 것으로 본다고 한다. 필드를 null로 두었다가 필요할 때 채우는 직접 구현과 비교한 장점은 두 가지다. 동시성 문제를 신중하게 처리해 람다가 정확히 한 번만 호출되도록 설계되었고, VM이 "한 번 설정되면 바뀌지 않는다"는 불변식을 알기 때문에 사용자 코드로는 불가능한 최적화를 할 수 있다.

## 향후 기능 11: Final Arrays [46:14]

배열은 언제나 가변이었다. 그래서 데이터를 배열로 표현해야 하면 클래스의 필드처럼 불변이라고 선언할 수 없었다.

```java
String[] grades = new final String[]
                  { "A", "B", "C", "D", "F" };
int[] evens = new final int[500]
              (i -> i*2);
double[] pows = new final double[500]
                (i -> Math.pow(2, evens[i]));
```

- 배열 생성 표현식에 `final` 수식어를 붙인다. 원소를 변경할 수 없고, 반드시 선언적으로 초기화해야 한다.
- 새 타입이 생기는 것이 아니라 동적 속성이다. 타입은 그대로 일반 배열이지만, 내부 표현이 쓰기 시도는 실패한다는 것을 안다. 지금도 배열에 쓸 때 array store check가 있는데, final 배열은 쓰기 자체를 금지하는 검사가 추가된다.
- "처음엔 가변이다가 나중에 불변이 된다"는 문제를 배열에서 해결하려면 내용을 선언적으로 기술할 방법이 필요하다. 선언적 배열 생성 표현식은 초기값 나열(기존과 같음), 초기값을 계산하는 람다, 기본값으로 쓸 단일 값, 복사해 올 다른 배열을 지원한다.
- "The JVM loves final arrays!"

## 정리된 미래의 베스트 프랙티스 [47:17]

마지막으로 목록 전체가 다음과 같이 갱신된다(굵은 부분이 향후 기능에 따른 변경).

- `final` 필드를 선호하고 생성자에서 초기화한다.
- `toString`/`equals`/`hashCode`를 항상 오버라이드한다.
- 필요하면 builder API나 "withers"를 제공한다.
- 새 객체 할당은 대개 괜찮다.
- 복제나 래핑으로 데이터를 보호한다.
- 불변성을 위해 설계된 API를 선호한다.
- 선언적·함수형 스타일을 선호한다.
- **value** record class를 선호하고, **record가 안 되면 deconstructor를 선언하거나 value class를 선호한다.**
- 이질적 데이터는 **abstract record와** sealed 계층으로 모델링한다.
- 데이터 질의·처리는 pattern과 switch 표현식으로 한다.
- early construction 중에 필드를 대입하고 생성자에서 `this`에 의존하지 않는다.
- **지연 계산 필드에는 `LazyConstant` API를 쓴다.**
- **`final` 배열과 선언적 배열 초기화를 선호한다.**

![Future Best Practices for Immutable Data in Modern Java](../slides/30_BdLND9D81lI/48m10s.jpg)

향후 기능의 진행 상황은 Project Valhalla와 Project Amber에서 확인할 수 있다.

## Q&A [49:23]

**Q. 일반 배열로부터 final 배열을 만들 수 있나?**
가능하다. 다른 배열에서 복사해 채우는 방식이 선언적 배열 생성 전략 중 하나로 슬라이드 오른쪽 목록에 있다. 왼쪽 코드 예에는 넣지 않았을 뿐이다.

**Q. record는 얕은(shallow) 불변인데, value record도 같은가?**
그렇다. value record도 참조하는 대상에 대해서는 아무것도 보장하지 않는다. 불변 데이터를 모델링하려면 끝까지 불변 데이터를 표현하는 객체들로 구성되어 있는지 직접 확인해야 한다.

## 정리

- 불변 데이터는 언어 기능이 아니라 모델링 대상이다. `final`, record, value 같은 도구는 편의성과 무결성, 성능을 보태 줄 뿐이며, 객체가 무엇을 표현하는지 먼저 판단해야 한다. value record도 얕은 불변이라는 점을 잊지 말아야 한다.
- 지금(Java 26) 당장 할 수 있는 것: record를 기본으로 쓰고, 이질적 데이터는 sealed 계층으로, 질의는 pattern과 switch 표현식으로 처리하고, 필드는 `super()` 호출 전에 대입한다.
- Valhalla의 value record/class는 성능 해킹용이 아니라 identity가 필요 없는 타입을 정직하게 선언하는 수단이다. 그 결과로 배열 flattening 같은 VM 최적화가 따라온다.
- record가 맞지 않는 클래스도 deconstructor, derived creation, 안전한 역직렬화 프로토콜로 record와 비슷한 이점을 얻는 방향으로 언어가 움직이고 있다.
- reflection으로 final 필드를 바꾸는 코드는 Java 26(JEP 500)부터 경고가 나오고 향후 에러가 된다. 이런 코드가 있다면 `--enable-final-field-mutation`에 기대기 전에 대체 방법을 준비해 두는 것이 좋다.
- 지연 초기화는 직접 구현하지 말고 `LazyConstant`를 쓰면 스레드 안전성과 JVM 최적화를 함께 얻는다.
