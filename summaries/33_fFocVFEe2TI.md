---
index: 33
id: fFocVFEe2TI
title: "#JavaNext Language Features"
title_ko: "#JavaNext: 새로 들어온, 그리고 들어올 Java 언어 기능"
speakers: ["Dan Smith (Oracle)"]
type: talk
category: language
tags: ["Amber", "Valhalla", "Records", "Pattern Matching", "Value Classes", "JDK 25", "Compact Source Files"]
tldr: "Java 17·21·25에 들어온 언어 기능(텍스트 블록, switch, sealed, record, 패턴, Markdown 주석, unnamed 변수, flexible constructor, module import, compact source file)을 빠르게 훑고, derived record creation, abstract record, deconstructor, value class, witness, null-checked 필드, final 배열 같은 차기 기능의 방향을 다섯 가지 설계 원칙에 비추어 정리한다."
---

## 개요

Oracle Java Platform Group에서 언어 기능을 담당하는 Dan Smith의 발표다. 슬라이드 제목은 "New and Upcoming Java Language Features"이고, 지난 약 8년 동안 Java 언어에 들어온 기능을 한 번에 훑은 뒤 앞으로 8년 동안 들어올 것들을 내다본다. 발표자는 하나의 기능을 맡아 일할 때는 진행이 느리게 느껴진다고 말한다. 아이디어가 언어의 나머지와 맞물리는 구체적 제안이 되고, 리뷰와 JEP와 명세를 거쳐 preview가 되고, preview가 몇 차례 반복된다. 그런데 최근 몇 릴리스를 모아서 보면 "압도적일 만큼" 많은 것이 들어왔다. 그래서 각 기능을 깊게 다루기보다 잊었거나 몰랐던 기능을 상기시키고 직접 찾아보게 만드는 것이 목표라고 밝혔다.

구성은 세 부분이다. 먼저 Java 17·21의 큰 기능 다섯 개(text blocks, switch 개선, sealed classes, records, patterns), 이어서 Java 25의 기능 여섯 개(Markdown 주석, unnamed 변수, flexible constructor bodies, module import, instance main, compact source files), 마지막으로 개발 중인 기능(더 나은 record, 클래스, primitive, 배열)이다. 모든 기능은 처음에 제시한 다섯 가지 설계 원칙으로 다시 묶어서 마무리한다.

미래 기능에 대해서는 "아직 설계 중이고 준비되면 나오며, 세부 사항은 바뀔 수 있고 어떤 기능은 아예 나오지 않을 수도 있다"는 단서를 강하게 달았다. 특히 슬라이드의 문법은 최종 기능이 되기 전에 거의 확실히 바뀐다고 했다.

## 청중 조사와 설계 원칙 [01:02]

시작하며 청중에게 손을 들게 해 사용 중인 Java 버전을 조사했다. 정기적으로 Java를 쓰는 사람이 대부분이었고, 17 기능을 쓸 수 없는 사람이 약 4분의 1 정도 빠졌다. 21에서는 대부분이 남았고 25 기능을 쓰는 사람은 많지 않았다. 다수가 17이나 21 위에서 코딩하고 있다는 뜻이다.

![새 Java 언어 기능의 다섯 가지 테마](../slides/33_fFocVFEe2TI/03m15s.jpg)

새 기능을 설계할 때 따르는 원칙은 다음 다섯 가지다.

- **Java다운 느낌을 지키고 혼란을 최소화한다.** 언어를 흔들거나 원래 모습이 아닌 무언가로 만들지 않는 것이 "prime directive"다.
- **불변 데이터를 다루기 쉽게 한다.** 초기 Java에는 primitive와 String만 불변이었고 나머지는 primitive와 String을 변경하며 다루는 객체였다. 더 풍부한 불변 데이터를 쉽게 만들고 싶다.
- **명령형보다 선언형.** 어떻게 계산할지보다 무엇을 원하는지를 말하게 한다.
- **기능 사이의 이음매를 줄인다.** primitive와 reference, 배열과 클래스처럼 서로 다른 규칙이 적용되는 경계를 가능한 한 매끈하게 만든다.
- **"activation energy"를 낮춘다.** 간단한 일은 간단하게, 시작하거나 간단한 것을 말하는 데 부가 비용이 들지 않게 한다.

## 슬라이드 읽는 법과 JEP 권장 [04:10]

이후 모든 기능 슬라이드는 같은 형식이다. 왼쪽에 예제 코드, 오른쪽에 기능 설명과 주의점, 사용 조언이 있고, 제목 아래에 JEP 링크가 있다. 새로 쓸 수 있게 된 문법은 파란색으로 강조했고, 오른쪽 위에 11·17·21·25·26+ 버전 표시가 있어 회색이면 해당 버전에서 쓸 수 없다는 뜻이다.

발표자는 관심 있는 기능이 있으면 JEP 번호로 검색해 JEP 문서부터 읽으라고 거듭 권했다. 최근 몇 년간 JEP 문서를 일반 Java 개발자도 읽기 쉽고 유용하게 다듬는 데 공을 많이 들였고, 기능을 설계하고 구현한 엔지니어가 직접 쓴 문서라는 이유다.

## Java 17·21: 다섯 가지 큰 기능 [05:14]

![Java 17 & 21의 새 언어 기능](../slides/33_fFocVFEe2TI/05m10s.jpg)

각각 15분씩 이야기할 수 있는 기능이지만 2분 정도씩만 다룬다고 했다.

### Text Blocks (JEP 378) [05:30]

Text block은 여러 줄에 걸칠 수 있고 안에 따옴표를 그대로 넣을 수 있는 문자열 리터럴이다. 구분자는 따옴표 세 개(`"""`)다. HTML, SQL처럼 큰 텍스트 덩어리를 코드에 넣을 때 쓴다.

```java
String html = """
              <html>
                  <body>
                      <p>Hello, world</p>
                  </body>
              </html>
              """;

String query = """
               SELECT "EMP_ID", "LAST_NAME" \
               FROM "EMPLOYEE_TB"\s
               WHERE "FIRST_NAME" = 'De\\'Wayne'
               AND "LAST_NAME" = "$last"
               ORDER BY "EMP_ID", "LAST_NAME";
             """.replace("$last", getLast());
```

text block은 프로그램 안 임의의 위치, 보통 들여쓰기된 곳에 놓이므로 공백을 정리해 "본질"만 남긴다. 슬라이드에 정리된 규칙은 다음과 같다(`String.stripIndent` 참고).

- 줄 단위로 나누고 줄바꿈을 `\n`으로 정규화
- 첫 줄은 버림(공백만 있어야 함)
- 모든 줄에 공통인 n개의 앞 공백 제거
- 줄 끝 공백 제거
- 닫는 `"""`의 위치로 들여쓰기를 조정할 수 있음

escape는 공백 정리 *이후에* 해석된다(`String.translateEscapes` 참고). 따옴표는 escape할 필요가 없지만 `\\`는 여전히 필요하다. 새 escape가 두 개 생겼다. 줄 끝의 `\`는 셸 스크립트처럼 다음 줄바꿈을 무시하라는 뜻이고, `\s`는 공백 한 칸이다. `\s`는 공백 정리 대상이 아니므로 꼭 남겨야 하는 공백을 표현할 때 쓴다.

두 text block을 `+`로 이어 붙이는 것은 어색하므로 값을 끼워 넣을 때는 `String.replace`, `format`, `formatted`가 잘 맞는다. 다만 실행될 코드에 문자열을 주입할 때의 일반적인 주의는 여전히 유효하다.

### Switch Enhancements (JEP 361) [07:50]

switch는 값에 대해 경우를 나누는 기본 개념인데, C에서 물려받은 Java의 switch는 goto 지향적인 저수준 구조였다. 문장 블록의 특정 위치로 점프해 계속 실행하고, `break`로만 빠져나올 수 있다.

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

- **화살표 형식(`->`)**: 람다 문법에서 영감을 받았다. 화살표 오른쪽을 실행하고 끝난다. fall-through가 없다. 오른쪽은 표현식, 블록, `throw` 문이 될 수 있다. 쉼표로 여러 case를 나열할 수 있다.
- **switch 표현식**: switch가 하는 일은 대개 입력을 출력으로 매핑하는 것이다. 변수 대입으로 이를 처리하면 잘못 대입하거나 변경할 여지가 많다. switch 표현식은 각 case가 `cond ? exp1 : exp2`처럼 값을 만든다.
- **`yield`**: 블록 안에서는 값을 만들어야 하는데, 제어가 어딘가로 돌아가는 것이 아니므로 `return`이 아니라 `yield`를 쓴다.
- **exhaustive 필수**: 표현식은 반드시 값으로 평가되어야 하므로 모든 경우를 다뤄야 한다. `default` case를 두거나 enum의 모든 상수를 나열한다. 실행 시점에 새 상수가 생기면 암묵적으로 `MatchException`이 던져진다. 그래서 위 예제의 표현식 버전에는 문장 버전에서 빠졌던 `SATURDAY, SUNDAY`를 추가했다.

### Sealed Classes and Interfaces (JEP 409) [09:55]

전통적으로 Java에서 확장에 대한 선택지는 둘뿐이었다. `final`로 아무도 확장하지 못하게 하거나, `final`을 붙이지 않아 클래스를 볼 수 있는 누구나 확장할 수 있게 하는 것이다. sealed 클래스는 그 사이를 제공한다. 슬라이드 표현으로는 final이 아닌 클래스·인터페이스를 공개적으로 *접근 가능*하게 하되 공개적으로 *확장 가능*하게 하지는 않는다. 타입은 사용자와 공유하되 확장할 권한은 공유하지 않는다는 뜻이다.

```java
public sealed interface Shape
    permits Circle, Rectangle, CustomShape { ... }

public final class Circle
    implements Shape { ... }

public abstract sealed class Rectangle
    implements Shape
    permits TransparentRectangle, FilledRectangle { ... }
public final class TransparentRectangle
    extends Rectangle { ... }
public final class FilledRectangle
    extends Rectangle { ... }

public non-sealed class CustomShape
    implements Shape { ... }
```

- `sealed` 수식어와 새 `permits` 절로 표현한다. 허용된 클래스는 같은 패키지나 같은 named module 안에 있어야 한다. 모든 하위 클래스가 같은 파일에 있으면 `permits`를 생략해도 추론된다.
- 목록에 있는 클래스만 확장·구현할 수 있다. 이는 컴파일 타임뿐 아니라 **런타임의 강한 보장**이다. 클래스가 로드될 때 목록을 확인하고, 목록에 없으면 해당 타입을 확장·구현하는 클래스를 로드할 수 없다.
- 목록 자체가 API의 일부이고 (접근 가능하다면) javadoc에도 문서화된다. 예를 들어 `Shape`를 다루는 사람은 세 가지 경우만 처리하면 된다는 것을 알게 된다. 강력한 추상화 수단이다.
- sealed 클래스의 하위 클래스는 자신이 어떻게 확장될 수 있는지 `final`, `sealed`, `non-sealed` 중 하나로 명시해야 한다. 대개 `final`이고, 다시 `sealed`로 하위 계층을 둘 수도 있으며(예제의 `Rectangle`), 그 지점에서 봉인을 풀고 싶으면(예제의 `CustomShape`) 새 키워드 `non-sealed`를 쓴다.
- 컴파일러가 특정 캐스트가 불가능하다는 것을 판단할 수 있다.

### Record Classes (JEP 395) [12:34]

발표자는 "17을 쓸 수 없는 상황이라면 record 때문에 17로 옮기고 싶을 것"이라고 말했다.

![Record Classes 슬라이드](../slides/33_fFocVFEe2TI/12m35s.jpg)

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

`record Name(String first, String last) {}` 한 줄이 선언 전체다. 일반 클래스로 쓰려면 필드, 그 필드를 받는 생성자, accessor, 그리고 이름이 같은지는 first와 last가 같은지로 결정되므로 `toString`/`equals`/`hashCode`까지 써야 한다. 이 코드가 모두 사라진다.

boilerplate를 줄이는 기능이지만 개념적인 기능이기도 하다. 코드를 읽는 사람이 "이건 Name record구나" 하고 의미를 바로 안다. record를 선언하면 자신의 필드, 즉 내부 상태를 직접 제어할 권한을 포기하고 대신 헤더에 component를 선언한다. 언어가 필드를 관리한다. 슬라이드 표현으로는 "외부 상태가 곧 내부 상태"다.

- 불변 데이터 운반체("nominal tuple")를 정의하는 간단한 방법. 일반 클래스보다 쓰기도 읽기도 쉽고 버그 위험이 줄어든다.
- 암묵적 멤버: component마다 private final 필드와 public getter, 같은 파라미터의 *canonical constructor*, component를 고려하는 `toString`/`equals`/`hashCode`.
- 생성자 커스터마이즈 가능. compact 형식(`Range`처럼 괄호 없는 생성자)은 파라미터와 필드 대입을 암묵적으로 처리하므로 검증만 쓰면 된다.
- 메서드도 재정의할 수 있지만 객체의 "본질"을 유지해야 한다. `Vector`는 배열을 그대로 노출하지 않으려고 getter를 재정의해 복제본을 돌려준다.
- 항상 암묵적으로 `final`이고 `static`이다(지역 record도 가능).
- 직렬화·역직렬화는 getter와 canonical constructor를 통해 이루어진다.

### Patterns (JEP 394 & 440 & 441) [14:41]

JEP 세 개를 한 슬라이드에 압축했다. 패턴의 핵심은 **테스트와 변수 바인딩의 결합**이다. 모든 패턴은 참/거짓이 되는 테스트를 표현하고, 성공하면 패턴 안에서 선언한 변수가 바인딩된다.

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
    case CustomShapeRecord(Point(int x, int y), var foo)
        when x > y -> ...;
    case CustomShape s -> ...;
};
```

- **type pattern**: 타입과 이름. 값이 그 타입이면 매치되고 새 지역 변수가 생긴다. "instanceof Foo로 검사한 뒤 Foo로 캐스트"하는, 늘 쓰던 코드를 한 번에 처리한다.
- **record pattern**: record는 component를 가지므로 record 패턴은 component에 접근하는 법을 안다. 값이 해당 record 타입인지, 각 component가 중첩 패턴(String인가, int인가)에 매치되는지 검사하고, 모두 참이면 변수 여러 개를 한 번에 바인딩한다.
- `instanceof`는 패턴 테스트를 수행하고, 테스트가 참인 곳에 변수를 스코프에 둔다.
- `switch`는 각 case마다 패턴 테스트를 수행한다. 입력은 어떤 reference 타입이든 될 수 있고, 위에서 아래로 검사해 처음 매치되는 case가 실행된다. `when`으로 부가 조건을 달 수 있다.
- switch 패턴도 exhaustive해야 하며, 이때 **sealed 계층을 고려**한다. 앞의 sealed `Shape` 계층에 대해 컴파일러가 모든 경우를 다뤘는지 검사하고, 빠진 경우가 있으면 알려준다.
- `null`은 명시적인 `case null`이나 *unconditional* record 패턴에만 매치된다.

발표자는 record와 패턴이 앞으로 하려는 일의 근본 구성 요소이고, 뒤에서 계속 등장한다고 짚었다.

## Java 25: 여섯 가지 기능 [17:00]

![Java 25의 새 언어 기능](../slides/33_fFocVFEe2TI/17m40s.jpg)

17·21보다 규모는 작지만 각각 유용하고 강력한 기능들이다.

### Markdown Comments (JEP 467) [17:52]

언어 기능으로 쳐야 할지 애매하지만 코드를 쓸 때 알아야 하므로 포함했다. `/** */` 대신 `///`로 시작하는 주석은 javadoc이 HTML이 아니라 Markdown으로 해석한다.

```java
/// Returns a hash code value for the object. This method is
/// supported for the benefit of hash tables such as those provided by
/// [java.util.HashMap].
///
/// The general contract of `hashCode` is:
///
///  - Whenever it is invoked on the same object more than once during
///    an execution of a Java application, the `hashCode` method ...
///  - If two objects are equal according to the
///    [equals][#equals(Object)] method, then ...
///  - It is _not_ required that if two objects are unequal
///    according to the [equals][#equals(Object)] method, then ...
///
/// @implSpec
/// As far as is reasonably practical, the `hashCode` method ...
///
/// @return  a hash code value for this object.
/// @see     java.lang.Object#equals(java.lang.Object)
/// @see     java.lang.System#identityHashCode
public int hashCode() {
```

- CommonMark 명세를 따른다. 빈 줄로 문단 구분, `-`나 `*` 목록, `*foo*`·`_foo_` 강조, `` `foo` `` 코드, 들여쓰기나 ```` ``` ````·`~~~` 코드 블록, `|`와 `-`로 된 파이프 테이블.
- API 링크를 `[String]`, `[java.sql/]`, `[text][String#method()]`처럼 클래스·모듈·`#메서드`·`#필드` 이름으로 바로 걸 수 있어 각주식 링크 목록이 필요 없다.
- `doc-files` 안의 `*.md` 파일도 처리된다.
- 문법적으로는 그냥 `//` 주석이라 중첩 주석도 허용된다.

### Unnamed Variables (JEP 456) [18:56]

변수 이름을 `_`로 지으면 "절대 쓰지 않을 이름"이라는 뜻이다. 스코프가 없어 참조하는 것 자체가 불가능하다.

```java
static int count(Iterable<Order> orders) {
    int total = 0;
    for (Order _ : orders) total++;
    return total;
}

try { ... }
catch (Exception _) { ... }
catch (Throwable _) { ... }

switch (box) {
    case Box(RedBall _), Box(BlueBall _) ->
        processBox(box);
    case Box(GreenBall _) -> stopProcessing();
    case Box(_) -> pickAnotherBox();
}
```

- 허용 위치: 지역 변수, `for` 루프, try-with-resources, catch한 예외, 람다 파라미터, 패턴 변수. 대입 과정의 부수 효과만 필요하고 변수 자체는 관심 없을 때 쓴다.
- 필드나 메서드 파라미터 같은 API에는 쓸 수 없다.
- `var`와 결합하면 타입도 무시할 수 있다.
- 패턴이 새 이름 있는 변수를 하나도 만들지 않으면 switch case에 쉼표로 여러 패턴을 나열할 수 있다.
- *unnamed pattern* `_`는 record component 하나를 통째로 무시한다. component가 다섯 개인데 하나만 관심 있다면 나머지는 모두 `_`로 쓰면 된다.

### Flexible Constructor Bodies (JEP 513) [20:00]

![Flexible Constructor Bodies 슬라이드](../slides/33_fFocVFEe2TI/20m00s.jpg)

생성자 문법의 개선이자 생성 초기 단계에서 할 수 있는 일의 확장이다. 원래 명시적 `super(...)`나 `this(...)` 호출은 생성자 첫 줄이어야 했다. 그래서 위임할 생성자에 더미 파라미터를 넘기면서 그 인자 표현식 안에서 부수 효과를 일으키는 어색한 우회 코드가 생기곤 했다. 이제는 블록 최상위에만 있으면 원하는 만큼 아래로 내릴 수 있고, 그 앞에 아무 문장이나 실행할 수 있다.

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

생성자 호출 앞의 코드를 *prologue*, 뒤를 *epilogue*라 부른다. 발표자는 생성 과정을 다르게 볼 것을 권했다. 보통 Object 생성자가 먼저 돌고 하위 클래스로 내려오며 초기화된다고 생각하지만, 실제로 `new Foo`를 하면 Foo 생성자에서 시작해 Object까지 올라갔다가 다시 내려온다. 올라가는 쪽이 early, 내려오는 쪽이 late다. 슬라이드에서는 파란색이 super 호출 전 early 단계, 주황색이 그 후 두 번째로 실행되는 부분이다.

early 단계(prologue와 생성자 호출 인자 표현식)에서는 `this`가 거의 존재하지 않는 상태라 제약이 있다.

- 필드 대입 외에는 `this`를 쓸 수 없다
- (한정자 없는) 인스턴스 메서드를 호출할 수 없다
- 람다나 로컬 클래스로 `this`를 캡처할 수 없다
- `return`할 수 없다
- 필드 초기화식은 아직 실행되지 않았다

이 JEP가 허용하는 유일한 일은 **필드 대입**이다. 필드를 먼저 설정하고 `super`를 호출하면 상위 생성자가 `this`로 무엇을 하든(데이터베이스에 넣든, hashCode나 toString을 계산하든) 필드가 이미 설정되어 있다. 슬라이드의 무결성 보장 문구는 "early construction 중에 대입된 필드는 기본값으로 관찰될 수 없다(동시성 경쟁을 통한 경우 제외)"이다. 그래서 무결성을 위한 모범 사례로 필드 대입을 late 단계가 아니라 early 단계에서 시작하라고 권장한다. late 코드(초기화식과 epilogue)는 `this`를 조심해서 다뤄야 한다. 발표자는 다음 날 불변 데이터에 관한 발표에서 이 내용을 더 다룬다고 했다.

### Module Import (JEP 511) [23:09]

```java
import module java.base;
import module java.sql;

record FruitList(String[] fruits) {

    Map<String,String> byFirstLetter() {
        return Stream.of(fruits)
            .collect(Collectors.toMap(
                s -> s.toUpperCase().substring(0,1),
                Function.identity()));
    }

    ResultSet searchDatabase(DataSource db) {
        ...
    }
}
```

- `import module`은 모듈이 export하는 모든 패키지의 클래스를 가져온다.
- `import module java.base`는 패키지 import 54개에 해당한다.
- `import module java.sql`은 패키지 import 2개와, `requires transitive` 때문에 모듈 import 3개를 함의한다.
- 이름이 모호하면 패키지 import나 타입 import로 해결한다.
- `jshell`은 이제 기본으로 `import module java.base`를 한다.

import를 세세하게 관리하는 데 관심이 없는 사람을 위한 편의 기능이다. 슬라이드에는 "IDE가 클래스를 하나씩 import하는 것을 선호하는 코딩 컨벤션도 유효하다. We see you."라는 문구가 있고, 발표자도 그 방식이 괜찮다고 확인해 주었다.

### Instance Main Methods (JEP 512) [24:11]

`public static void main(String[] args)`는 한 줄이지만 처음 Java를 배우는 사람에게는 이해해야 할 것이 여섯 가지쯤 되는 "주문"이다. 이제 `void main()`만으로 프로그램 진입점을 선언할 수 있다.

```java
import module java.base;
import module jdk.httpserver;

class HelloServer {
    HttpServer server;

    void main() throws IOException {
        HttpHandler handler = exchange -> {
            String result = process(exchange.getRequestURI());
            exchange.sendResponseHeaders(200, 0);
            exchange.getResponseBody().write(result.getBytes());
        };
        var port = new INetSocketAddress(8000);
        server = HttpServer.create(port, 0, "/hello/", handler);
        server.start();
    }

    String process(URI uri) { return "Hello world!" }
}
```

- 인자가 필요하면 `String[]` 파라미터를 추가하면 된다. 두 형태를 모두 선언하거나 상속했다면 `main(String[])`이 우선한다.
- 접근 제어자는 `main` 메서드와 그 생성자 모두 private만 아니면 무엇이든 된다.
- static이어도 되고 인스턴스 메서드여도 된다.
- 인스턴스 메서드라면 인스턴스는 launcher가 만든다. 클래스를 로드·초기화한 뒤 인자 없는 생성자로 인스턴스를 만들고, 그 인스턴스로 `main`을 호출하는 단계가 추가된 것이다.

### Compact Source Files (JEP 512) [26:18]

발표자가 "테스트해 봤고 동작한다"고 한 간단한 HTTP 서버 예제다. 제대로 하려면 응답 메타데이터 몇 줄이 더 필요하겠지만 hello world 수준의 짧은 프로그램이다.

```java
// start of HelloServer.java
import module jdk.httpserver;

HttpServer server;

void main() throws IOException {
    HttpHandler handler = exchange -> {
        String result = process(exchange.getRequestURI());
        exchange.sendResponseHeaders(200, 0);
        exchange.getResponseBody().write(result.getBytes());
    };
    var port = new INetSocketAddress(8000);
    server = HttpServer.create(port, 0, "/hello/", handler);
    server.start();
}

String process(URI uri) { return "Hello world!" }
// end of HelloServer.java
```

instance main 예제에서 클래스 선언 몇 줄을 지운 것이 compact source file이다. 최상위에 메서드 선언이 있는 소스 파일은 모든 것이 암묵적 클래스 안에 중첩된 것처럼 취급된다(멤버 순서는 상관없다).

- 암묵적 클래스는 반드시 `main` 메서드를 가져야 한다.
- 이름 없는 패키지에 속하고 `Object`를 상속하며 기본 생성자를 가진다.
- Java 코드에서 보이는 이름이 없어서 생성자를 선언하거나 인스턴스를 만들거나 한정된 static 접근을 할 수 없고, `extends`를 쓸 곳도 없다. 사실상 launcher 용도로만 쓸 수 있다.
- 인스턴스 `main`을 선언하면 launcher가 인스턴스를 하나 만들고 `this`로 참조할 수 있다. 그 외에 인스턴스를 더 만들 편리한 방법은 없다.
- 암묵적으로 `import module java.base`가 적용된다.
- 새 API `java.lang.IO`가 초보자용 간단한 콘솔 입출력을 제공한다. `System.out.println`이나, 더 나쁜 경우 `System.in`을 감싸서 readLine을 하는 번거로움을 덜어준다.
- `java HelloServer`처럼 파일 이름으로 실행하고, `#!`(shebang) 스크립트도 지원한다(JEP 330).

키노트에서도 이 기능을 쓴 한 줄짜리 스크립트 데모가 있었다고 덧붙였다.

## 앞으로 나올 기능 [28:22]

![Looking Ahead: Upcoming Java Language Features](../slides/33_fFocVFEe2TI/28m30s.jpg)

지금까지의 기능은 더 선언적이고 읽기 쉽게, 복잡함과 산만함을 줄여 프로그래머의 삶을 편하게 하는 데 초점이 있었다. 이제부터는 개발 중인 기능이다. 릴리스가 지정되지 않은 기능은 아직 진행 중이거나 아이디어 단계이고, preview 기능조차 바뀌거나 사라질 수 있다. 큰 방향은 "더 나은 record, 더 나은 클래스, 더 나은 primitive, 더 나은 배열"이다. 이후 슬라이드의 버전 표시는 "27+?"다.

### Derived Record Creation (JEP 468) [29:23]

record는 component가 곧 객체의 본질이고, component 목록이 곧 생성자 시그니처다. 그래서 언어가 component를 자동으로 꺼내고, 프로그래머가 이를 조작한 뒤 새 인스턴스를 만들 수 있다.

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

`with { ... }` 표현식의 의미는 다음과 같다.

1. record 패턴처럼 record를 분해한다.
2. component 이름으로 새 지역 변수를 바인딩한다.
3. 블록을 실행한다. 블록 안에서 지역 변수를 변경할 수 있다.
4. 변경된 지역 변수 값으로 새 인스턴스를 생성한다.

입력은 어떤 표현식이든 되고 `with`를 연쇄할 수 있다. 이 기능이 없으면 세 번째 component 하나를 올리려 해도 세 component를 모두 꺼내 `new Foo(...)`에 다시 넘기는 지루한 코드를 써야 한다. 또한 클래스 작성자가 "사용자가 어떤 식으로 변환하고 싶어 할까"를 미리 고민할 부담을 없애 준다. 변환은 사용하는 쪽에서 결정한다.

### Other Record Enhancements: abstract record와 생성 순서 [31:30]

```java
sealed abstract record Expression(Position loc) {}

record Literal(Position loc, double val)
        extends Expression {
    Literal {
        validate(val); // early construction!
        // implicit super(loc);
    }
}

record Variable(Position loc, Id name)
        extends Expression {}
record Unary(Position loc, Id op, Expression expr)
        extends Expression {}
record Binary(Position loc, Id op,
              Expression expr1, Expression expr2)
        extends Expression {}
```

record가 abstract 상위 클래스를 가질 수 있게 하고, 그 상위 클래스도 record일 수 있게 하려는 계획이다. 세 record가 일부 component를 공유한다면 공유 component를 상위로 올리고, 상위 수준의 추상화에서 코드를 쓰다가 필요할 때만 각 경우를 다룰 수 있다.

- abstract record도 getter를 가지고 record 패턴을 지원한다.
- 다른 record만 확장할 수 있고, sealed일 수 있다.
- 암묵적 `super` 호출: 하위 클래스는 이름과 타입이 일치하는 component를 선언해야 하고, 컴파일러가 이를 맞춰 상위로 넘긴다.
- 명시적 `super` 호출: 하위 클래스가 자신의 component에서 상위 component를 유도할 수도 있다.

두 번째 변화는 생성 순서다. 앞서 말했듯 super 호출 전에 필드를 설정하는 것이 무결성과 안전성에 좋으므로, **앞으로 모든 record는 canonical constructor 본문의 끝에서 암묵적으로 `super(...)`를 호출**하게 하려 한다. 대부분의 record 생성자는 아예 없거나(암묵적) 끝에 일어나는 대입 로직을 직접 쓰지 않으므로, 모든 대입을 수행한 뒤 마지막에 super를 호출하는 것이다.

- 생성자 본문이 early construction 코드가 되므로 `this`를 쓸 수 없다.
- 명시적 `super(...)` 호출 전에 모든 record 필드가 설정되어야 한다.
- VM이 record 필드 읽기를 최적화할 수 있다.

이는 새로운 종류의 컴파일 오류를 도입하지만 거의 모든 record에서 `this`를 쓸 이유가 없으므로 대부분 오류가 나지 않고, 런타임에 더 강한 무결성 보장을 얻는다.

### Record Pattern Enhancements [33:35]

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
        case Point(var x, var y) where x>0.0 && y>0.0 -> 1;
        case Point(var x, var y) where x<0.0 && y>0.0 -> 2;
        ...
    };
}
```

- **패턴 대입**: 테스트할 것이 없을 때, 즉 이미 그 타입임을 알고 타입으로 증명할 수 있을 때 record 패턴을 지역 변수 선언으로 쓴다. 선언문 왼쪽이 패턴이고 오른쪽은 하나의 표현식이다. 변수 하나가 아니라 여러 개가 한 번에 설정된다. 패턴은 입력 타입에 대해 exhaustive해야 하고, `null` 같은 런타임 불일치는 예외를 던진다.
- **상수 패턴**: component가 특정 값인지 검사하는 경우를 위해, `instanceof`와 switch의 record 패턴 component 자리에 숫자 리터럴, 문자열, enum 상수를 쓸 수 있게 한다. 예제처럼 `Point(0.0, 0.0)`을 정확히 매치할 수 있다.

### Value Records와 Value Classes (JEP 401) [34:37]

한 시간짜리 주제지만 몇 분만 다뤘다. 새 키워드 `value`는 그 record나 클래스가 identity를 필요로 하지 않는다는 뜻이다. 대부분의 record가 그렇고, 불변 데이터를 표현하는 많은 클래스도 그렇다. 해당되면 `value`를 붙이라고 권했다.

```java
value record Point(double x, double y) {}

value record Color(byte r, byte g, byte b) {
    Color(int r, int g, int b) {
        this((byte) r, (byte) g, (byte) b);
    }
}

value class EURCurrency {
    private int cs;  // implicitly final
    private EURCurrency(int cs) { this.cs = cs; }

    public EURCurrency(int euros, int cents) {
        this(euros * 100 +
             (euros < 0 ? -cents : cents));
    }
}
```

- 인스턴스는 *value object*다. identity에 의존하지 않는다는 것은, 다른 곳에서 다른 시점에 만들어졌지만 같은 클래스이고 필드 값이 모두 같은 인스턴스와 구별할 수 없다는 뜻이다. 필드 값이 곧 본질이다.
- `==`는 필드 값들을 재귀적으로 `==` 비교한다. 그래서 같은 int 값을 담았는데 `==`가 거짓인 두 Integer 같은 상황이 생기지 않는다.
- identity가 없으니 monitor를 저장할 메모리 위치도 없다. 즉 monitor가 없고 `synchronized`할 수 없다. 슬라이드에는 "The JVM loves value objects!"라고 적혀 있다.
- value class의 필드는 암묵적으로 final이라 변경이 없다(`EURCurrency`의 `cs`).
- record처럼 모든 필드를 early construction 단계에서 설정해야 하며, 암묵적 `super()`가 마지막에 실행된다.
- abstract value class나 `Object`만 확장할 수 있다(인터페이스는 무엇이든 구현 가능).
- 데이터를 모델링할 때는 보통 필요 없는 것들을 포기하는 대신, JVM이 다양한 최적화를 할 수 있어 성능이 좋아진다. 또 필요 없는 자유도를 없애 API 오용으로 인한 혼란 위험도 줄인다.

### Class and Interface Deconstructors [36:41]

![Class and Interface Deconstructors 슬라이드](../slides/33_fFocVFEe2TI/37m10s.jpg)

기능마다 능력이 다르고, 한 기능에서 다른 기능으로 넘어가면 그 능력이 한꺼번에 사라지는 "절벽"이 있다. record와 record 패턴의 능력이 늘어날수록 record가 아닌 클래스와의 격차는 더 커진다. 목표는 클래스가 record가 될 수 없을 때 생기는 기능 절벽을 없애는 것이다.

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

클래스나 인터페이스 이름 바로 뒤에 record처럼 component 목록을 둔다. 이는 "이것이 이 타입의 본질"이라는 선언이자 그 이름과 타입의 accessor 메서드를 선언하겠다는 약속이다.

- 클래스나 인터페이스는 일치하는 getter를 선언해야 한다.
- 생성에 대해서는 아무것도 말하지 않는다. record처럼 accessor나 `toString`/`equals`/`hashCode`를 공짜로 주지도 않는다. 데이터가 무엇으로 구성되는지에 대한 진술일 뿐이다.
- 이 진술 덕분에 record 패턴이 하는 모든 것이 열린다. *deconstruction pattern*으로 모든 getter를 한 번에 호출할 수 있다.
- 일치하는 시그니처의 생성자가 있으면 derived creation(`expr with { ... }`)도 지원한다. 객체를 분해했다가 끝에서 다시 생성한다.
- 패턴 대입도 쓸 수 있다.
- 클래스 선언은 record보다 손이 많이 가지만, 위 `ColorImpl`처럼 *내부 상태*(int 하나에 비트로 저장)가 *외부 상태*(r, g, b)와 다를 때 적절하다.

### Other Class Enhancements: witness와 null-checked 필드 [38:47]

이 둘은 아직 덜 확정된 기능이라 다음에 보면 모습이 달라져 있을 것이라고 했다.

```java
value record Point(double x, double y) {
    public static witness Comparator<Point> COMP =
        Comparator.comparingDouble(Point::x)
                  .thenComparingDouble(Point::y);
}

class PointAnimation {
    private non-null Point p;
    PointAnimation(Point start) { p = start; super(); }

    public void step(UnaryOperator<Point> stepper) {
        p = stepper.apply(p);
    }
}
```

**Interface witnesses**(발표자 표현으로는 "더 나은 이름이 필요한" 기능): `Comparator`를 생각해 보면, 이는 객체가 "나는 다른 것과 비교될 수 있다"고 구현하는 인터페이스(그건 `Comparable`)가 아니라, 두 대상을 어떻게 비교하는지를 표현하는 behavior 타입이다. `witness` 키워드로 클래스가 "이 클래스를 다룰 때 권장하는 표준 comparator는 이것"이라고 선언할 수 있다.

- 클래스가 자기 인스턴스를 다루는 어떤 제네릭 인터페이스에 대해 witness를 선언할 수 있다.
- 그것이 이 타입에 대한 해당 연산의 잘 알려진, 선호되는 방법이 된다.
- comparator 자체는 `Comparable`이 있어 큰 쓸모가 없지만, 진짜 응용은 연산자(덧셈, 뺄셈, 곱셈, 나눗셈), 변환, 컬렉션 리터럴 같은 언어 기능이다. 이런 기능을 적절한 타입의 witness로 정의할 수 있다.

발표자는 그동안 이런 표면 기능들을 각각 임시방편으로 넣는 아이디어가 많았지만 늘 만족스럽지 않았는데, 이 기능이 그 모든 것을 가능하게 하는 "building block", 즉 primitive라는 것을 깨달았다고 설명했다. 클래스가 "나를 이렇게 다뤄라"를 공표할 수 있으면 나머지 기능을 그 위에 쌓을 수 있다.

**Null-checked 필드**: `non-null`로 표시한 필드는 절대 `null`을 저장할 수 없다.

- 기본값이 없으므로 무언가로 초기화되어야 하고, 무결성을 위해 early 단계에서 초기화해야 한다(위 예제에서 `p = start;`가 `super()` 앞에 있다).
- 메모리 모델 측면에서 특별한 취급을 받을 수도 있다.
- `null`을 쓰려고 하면 예외가 발생한다.
- null을 넣을 능력을 포기하는 대신, JVM이 이 필드에 저장된 value 객체의 레이아웃을 nullable일 때보다 훨씬 잘 최적화할 수 있다.

### Primitive Type Enhancements (JEP 402 & 530) [41:53]

```java
interface Point<T> { T x(); T y(); }

record IPoint(int x, int y) implements Point<Integer> {
    // implicit: int x() overrides Integer x()
}

record DPoint(double x, double y) implements Point<Double> {
    // implicit: double x() overrides Double x()
    DPoint {
        if (x.isNaN() || y.isNaN())
            throw new IllegalArgumentException();
    }
    IPoint asIPoint() {
        if (this instanceof DPoint(int x, int y))
            return new IPoint(x, y);
        else throw new IllegalArgumentException();
    }
}
```

주제는 primitive가 객체처럼 행동하게 하는 것이다. `Integer`, `Double` 등이 value class가 되면 boxing 비용이 크게 줄고 int와 Integer의 차이가 작아진다. 그러면 언어가 성능 걱정 없이 필요한 곳에서 더 자유롭게 boxing을 할 수 있다.

- primitive 타입이 boxed 타입을 override: `int`를 반환하는 메서드가 `Integer`를 반환하는 메서드를 override하는 것으로 인정된다.
- primitive 타입에 대한 메서드 호출: 예제처럼 primitive `double`에 `Double`의 `isNaN` 메서드를 호출할 수 있다.
- primitive 타입 인자(슬라이드에는 물음표가 붙어 있다).

다른 축은 `instanceof`와 패턴을 primitive로 확장하는 것이다. primitive 사이의 캐스트 중 일부는 정보를 잃는 파괴적 변환이고 일부는 그렇지 않다. `instanceof int`는 "정보 손실 없이 int로 캐스트될 수 있는가"라는 뜻이 된다. primitive 타입 패턴은 명시적 primitive 캐스트의 안전한 대안이다. 예제의 `this instanceof DPoint(int x, int y)`는 두 double이 손실 없이 int가 될 때만 매치된다. 이 기능은 26에서 preview이며 몇 릴리스째 preview 중이다.

### Array Enhancements [43:55]

![Array Enhancements 슬라이드](../slides/33_fFocVFEe2TI/43m55s.jpg)

"명령형보다 선언형" 원칙으로 돌아가는 기능이다.

```java
int[] evens = new int[500](i -> i*2);
double[] pows = new final double[500]
                    (i -> Math.pow(2, evens[i]));

Point[] points = new non-null Point[500]
                     (new Point(0.0,0.0));
for (int i = 0; i < 500; i++) {
    if (test(pows[i]))
        points[i] = new Point(evens[i], pows[i]);
}

IO.println("sum(evens): " + sum(evens));
IO.println("sum(powers)" " + sum(powers));

double sum(Number[] nums) { ... nums[i].doubleValue() ... }
```

- **선언적 배열 생성 표현식**: 보통 배열을 할당하고 for 루프로 하나씩 대입하는데, 이는 지루하고 안전하지도 않다. 초기화 도중 배열이 다른 코드에 노출되면 의도와 다른 미초기화 데이터를 보게 된다. 대신 람다로 초기값을 계산하거나, 단일 값으로 채우거나, 다른 배열을 복사해 초기화한다.
- **final 배열**: 원소를 변경할 수 없다. 반드시 선언적으로 초기화해야 하며, 이것이 선언적 생성 표현식이 필요한 이유다. 새 타입이 아니라 동적 속성이다.
- **non-null 배열**: 원소가 `null`일 수 없다. 역시 선언적으로 초기화해야 하고 동적 속성이다.
- **공변 primitive 배열**: `int[]`를 `non-null Integer[]`처럼 다룰 수 있고, 필요할 때 box한다. 예제의 `sum(Number[])`에 `int[]`를 넘길 수 있다.

## 정리: 다섯 가지 테마로 돌아보기 [45:04]

마지막으로 처음의 원칙 목록으로 돌아가 각 기능이 어디에 해당하는지 짚었다.

- **Java다운 느낌 유지**: 다른 언어에서 본 기능이 Java에서 다르게 생겼을 수 있다. 일부러 다르게 만든 것이 아니라 기존 Java에 맞도록 선택한 결과다.
- **불변 데이터**: record와 패턴에 관한 모든 것이 불변 데이터에 초점이 있다.
- **선언형**: switch 표현식, derived creation, 선언적 배열 생성 등.
- **이음매 줄이기**: primitive를 클래스처럼, 클래스를 primitive처럼(value class), 배열에 클래스의 기능을.
- **activation energy 낮추기**: module import, instance main, compact source file처럼 부수적인 세부 사항 없이 하고 싶은 말을 할 수 있게 하는 기능들.

새로운 개발을 따라가려면 Valhalla 프로젝트(https://openjdk.org/projects/valhalla/)와 Amber 프로젝트(https://openjdk.org/projects/amber/), 그리고 슬라이드에 소개한 JEP를 보라고 안내하며 마쳤다.

## Q&A [47:11]

**Q. 그 non-null 수식어는 느낌표(bang) 문자를 대체하는 것인가?**
같은 개념이다. 예전에 논의되던 `!` 문법을 알고 있는 것 같은데, 같은 개념을 표현하는 여러 문법을 시험하고 있을 뿐이다. 다음에 보면 또 다르게 생겼을 것이다.

**Q. 이 모든 작업에서 하위 호환성은 끝까지 유지되는가? 그것이 성능 등에서 어려움을 주지 않았나? 그리고 슬라이드를 받을 수 있나?**
슬라이드는 주최 측에 공유하겠고, 적어도 영상은 공개된다. (영상 설명에 슬라이드 PDF 링크가 있다.)

호환성에 대해서는, 기본적으로 언어 기능은 항상 앞으로만 추가하고 이전 버전에 백포트하지 않는다는 원칙을 지킨다. 언어의 최신 버전만 진화시킨다. switch를 예로 들면, 새 구문을 따로 만들지 기존 switch를 재사용할지, 재사용한다면 마음에 들지 않는 switch의 유산을 어떻게 처리할지 논의가 있었다. 대체로 switch를 유지하고 기능을 덧붙여 개발자가 옛 방식과 새 방식 중 고르게 했다. 옛 switch는 언제든 쓸 수 있다. 다만 패턴 switch처럼 새 능력을 추가할 때는 미묘한 변화를 주었다. 예를 들어 **패턴 switch는 switch 문이라도 exhaustive해야 한다**고 정했다. 일관성 있는 호환 선택을 일부러 깨고 언어를 더 나은 방향으로 이끈 결정이다.

## 정리

- Java 17·21의 text block, switch 표현식, sealed, record, 패턴은 서로 맞물려 동작한다. 특히 sealed 계층과 패턴 switch의 exhaustiveness 검사 조합이 핵심이다. 17 이상을 쓸 수 있다면 record부터 적극 도입할 만하다.
- Java 25의 flexible constructor bodies는 문법 편의 이상이다. 필드를 `super()` 전에 대입하면 상위 생성자가 무엇을 하든 기본값이 관찰되지 않으므로 모범 사례로 권장된다. 앞으로 record는 모든 생성자가 이 방식으로 동작하도록 바뀔 예정이다.
- module import, instance main, compact source file, `IO` API는 입문과 스크립트 작성의 진입 장벽을 낮춘다. `java HelloServer.java`와 shebang 스크립트로 바로 활용할 수 있다.
- 차기 기능의 축은 "component"라는 개념의 일반화다. derived record creation(`with`), abstract record, 클래스·인터페이스 deconstructor, 패턴 대입이 모두 "이 타입은 이 component들로 이루어진다"는 선언 위에 쌓인다.
- Valhalla 쪽(value class, null-checked 필드·배열, primitive의 객체화)은 identity와 nullability를 포기하는 대가로 JVM 최적화를 얻는 구조다. 불변 데이터 클래스라면 나중에 `value`를 붙일 수 있도록 identity에 의존하지 않게 설계해 두는 것이 좋다.
- 미래 기능의 문법(`with`, `witness`, `non-null` 등)은 거의 확실히 바뀐다. 세부 사항은 각 JEP와 Amber·Valhalla 프로젝트 페이지에서 최신 상태를 확인해야 한다.
