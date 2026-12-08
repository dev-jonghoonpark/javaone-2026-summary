---
index: 22
id: LN0XKkjugIk
title: "Paths to New Numeric Types On the Java Platform"
title_ko: "Java 플랫폼에 새로운 숫자 타입을 들이는 길"
speakers: ["Joe Darcy (Oracle)"]
type: talk
category: language
tags: ["Valhalla", "Value Classes", "Type Classes", "Operator Overloading", "Float16", "Numerics", "Complex Numbers"]
tldr: "새 숫자 타입마다 primitive처럼 JLS·JVMS·라이브러리를 고칠 수는 없으므로(남은 opcode 51개, 타입당 약 20개 필요), Valhalla의 value class와 type class 기반 연산자 오버로딩으로 플랫폼과 서드파티가 Float16, unsigned int, 복소수 같은 타입을 라이브러리로 정의하게 하는 방향을 탐구 중이다."
---

## 개요

발표자는 Oracle Java Platform Group의 Joseph D. Darcy다. 그는 JavaOne 발표를 두 종류로 나눈다. 이미 출시되어 바로 쓸 수 있는 기능을 다루는 발표, 그리고 개발 중이라 출시될 수도 안 될 수도 있는 기능을 다루는 발표다. 이 발표는 분명히 후자다. 출시되더라도 피드백과 개선을 거쳐 지금 보여주는 것과 다른 모습일 가능성이 크다. 발표 중간중간 Oracle의 safe harbor 문구를 떠올리라는 뜻으로 베이 에어리어의 실제 "safe harbor"(항구) 사진을 슬라이드 구석에 넣었다.

문제의식은 이렇다. Java의 숫자 타입은 1995년부터 있던 `float`·`double` 같은 primitive와 JDK 1.1의 `BigDecimal`·`BigInteger` 이후 오랫동안 거의 그대로였다. 그런데 과학·공학 계산은 복소수와 선형대수를, 머신러닝은 16비트나 8비트 부동소수점 같은 작은 타입을 원한다. 이 타입들을 기존 primitive처럼 하나씩 추가하는 방식은 확장되지 않는다. 대안은 Project Valhalla의 value class와, 지금 검토 중인 type class 기반 연산자 오버로딩으로 언어를 확장 가능하게 만드는 것이다.

발표 순서는 동기, "타입이란 무엇인가", "숫자란 무엇인가", 많은 숫자 타입을 지원하는 방법, type class와 연산자 오버로딩, Float16 회고와 전망, 숫자 모델링에 대한 현재 생각, 설계 고려사항, 요약과 Q&A다.

## 동기와 출발점 [01:03]

숫자 타입은 여러 분야에서 쓸모가 있다.

- 전통적인 과학·공학 계산
- 교육. 다음 세대 Java 개발자를 끌어들이는 on-ramp 역할
- 머신러닝과 AI. 지금 플랫폼에 있는 것보다 작은 타입이 유리하다.

플랫폼 차원의 지원에는 여러 측면이 있다. 어떤 타입을 플랫폼에 넣을지 정해야 하고, 넣는다면 언어 기능, VM 기능, 코어 라이브러리 중 무엇으로, 어떤 조합으로 지원할지 정해야 한다. JDK에 타입을 추가하는 것과 별개로, 서드파티 개발자도 자기 애플리케이션용 숫자 타입을 만들고 쓸 수 있어야 한다. 이 책임을 어디에 나눌지 찾는 것이 이번 작업이다.

지금 이 작업을 하는 이유는 Valhalla가 플랫폼 통합에 가까워졌기 때문이다. 슬라이드 "Starting Context"의 정리는 다음과 같다.

- Project Valhalla의 **value class**(JEP 401: Value Classes and Objects (Preview))와 현재 검토 중인 언어 기능 **type class**를 염두에 두고 새 숫자 타입 추가를 탐구한다.
- 실제로 써보면서 이 언어 기능들의 설계에 피드백을 준다.
- 이 발표는 지금까지 정리한 내용의 샘플이며, 이후 작업에 따라 바뀔 수 있고 더 많은 탐구가 이어진다. 모든 것을 망라하지는 않고 고려사항을 대표적으로 보여준다.

## 타입이란 무엇인가: reference와 primitive의 분리 [04:12]

타입은 컴퓨터 과학에서 깊고 복잡한 주제다. 현대 교과서로는 Benjamin C. Pierce의 *Types and Programming Languages*가 있다("타입 시스템은 계산하는 값의 종류에 따라 구문을 분류함으로써 특정 프로그램 동작이 없음을 증명하는 다룰 수 있는 구문적 방법이다"). 발표에서는 Wikipedia의 더 오래된 정의를 쓴다. 타입은 가능한 값의 집합, 그 값에 허용되는 연산의 집합, 그리고/또는 값을 기계 타입으로 표현하는 방식이다.

Java에는 근본적으로 다른 두 종류의 타입이 역사적으로 나뉘어 있다.

**Reference 타입** (예: `java.lang.String`)
- 플랫폼에 포함되어 있고 사용자도 선언할 수 있다.
- 값의 집합은 문자(code point)의 시퀀스이고, `"Hello, world."` 같은 리터럴로 표현한다.
- 연산은 `+` 문자열 연결, `String`의 static·instance 메서드, 그리고 생태계 곳곳의 String을 받거나 돌려주는 API다.
- 객체에 identity가 있다. 배열은 reference의 배열이라 포인터를 따라가야 한다.

**Primitive 타입** (예: `int`)
- 플랫폼에 고정된 집합만 있다.
- 값은 수학적 정수의 부분집합으로 -2^31부터 2^31-1까지이고, 리터럴로 표현한다.
- 산술, 비교 등 익숙한 연산이 있다.
- identity가 없고 값만 있다. 정수 3에 lock을 걸 수 없다.
- 배열이 dense해서 포인터를 따라갈 필요가 없고, 배열 크기나 annotation처럼 상수가 필요한 곳에 쓸 수 있다.

양쪽 모두 장점이 있다. 숫자 타입은 사용자가 선언할 수 있으면 좋겠지만, primitive가 주는 성능과 연산자 사용성도 포기하기 어렵다. 둘 다 가지자는 것이 Valhalla의 목표이고, 그 표어가 "codes like a class, works like an int"다. Valhalla에 관해서는 이번 주 Brian Goetz의 키노트와 작년 여름 JVM Language Summit 발표(*Growing the Java Language*, JVMLS 2025)를 참고하라고 했다.

## 숫자란 무엇인가: 컬렉션 프레임워크에 빗댄 추상대수 [07:21]

숫자도 타입만큼 풍부한 주제다. 수학자들은 수천 년 동안 여러 종류의 숫자를 만들어 왔다. 발표자가 대학 전에 배운 것만 해도 여러 정수, 분수(유리수), 실수, 그리고 물리 전기 단원에서 나온 복소수가 있다.

발표자는 여기서 비유를 하나 든다. 학회에 대수학자가 와 있고, Java 개발자인 우리가 컬렉션 프레임워크를 설명한다고 해보자.

![컬렉션 관련 타입들의 단순화한 관계도](../slides/22_LN0XKkjugIk/09m25s.jpg)

루트 인터페이스 `Collection`과 `List`·`Set`이 있고, for-each 루프와 함께 쓰려고 나중에 추가한 상위 인터페이스 `Iterable`이 있다. 구현을 돕는 `AbstractCollection`, `AbstractList`, `AbstractSet` 같은 추상 클래스가 있고, JDK 21에 들어온 `SequencedCollection`(reversed 연산과 정해진 순서)처럼 특화된 인터페이스도 있다. `RandomAccess` 같은 marker 인터페이스, `ArrayList`·`HashSet` 같은 구체 클래스, `TreeSet`·`LinkedHashSet`처럼 특화 인터페이스를 구현한 클래스도 있다. 모두 generic이고, 서드파티 구현과 확장도 많다.

우리에게는 익숙하지만 처음 보는 사람에게는 압도적인 그림이다. 30년 가까운 역사를 모르는 사람에게는 "우선 `ArrayList`와 `HashMap`부터 써보라"고 말하는 편이 낫다. 이 두 클래스에는 `RandomAccess` 같은 부가 성질까지 많이 담겨 있다.

이번에는 대수학자가 숫자를 설명한다.

![숫자의 종류: N ⊂ Z ⊂ D ⊂ Q ⊂ R ⊂ C와 대수적 수](../slides/22_LN0XKkjugIk/11m35s.jpg)

- 고등학교에서 배우는 정수, 유리수, 실수, 복소수는 시작일 뿐이다.
- 유리수와 실수 사이에 **대수적 수(algebraic number)**가 있다. 정수 계수 다항식의 해가 되는 수로, √2는 대수적 수지만 π와 e는 초월수다.
- 19세기 수학자들은 복소수를 quaternion 등으로 확장했고, 이것은 hypercomplex 수 계열의 시작이었다.
- 실수가 엄밀하게 정식화된 것도 19세기로, 생각보다 최근이다. 실수에 무한대를 붙이는 방법(extended real)도 적어도 두 가지가 있다.
- 20세기 비표준 해석학에서는 super-real, hyperreal, 그리고 surreal number까지 나왔다. Donald Knuth는 surreal number를 소재로 소설까지 썼다.

![대수 구조: group, ring, field의 공리 계층](../slides/22_LN0XKkjugIk/13m15s.jpg)

숫자 자체보다 숫자가 갖는 구조가 중요하다. 슬라이드는 William Stallings의 *Cryptography and Network Security* 6판에서 가져온 공리 계층 그림을 보여준다(Group → Abelian Group → Ring → Commutative Ring → Integral Domain → Field 순으로 공리 A1~A5, M1~M7이 추가된다). 대략적으로는 다음과 같다.

- **Group**: 덧셈과 역원(뺄셈)
- **Ring**: 덧셈과 곱셈. field가 아닌 ring에도 나눗셈 연산자는 정의할 수 있지만 field처럼 곱셈 역원을 갖지는 않는다.
- **Field**: 덧셈, 뺄셈, 곱셈, 나눗셈

더 잘게 나누면 abelian group, commutative ring 등이 있고, 반대쪽 끝에는 덧셈 연산과 항등원만 있는 monoid 같은 단순한 구조도 있다. 숫자로 숫자 비슷한 것을 만들 수도 있다. field 원소로 vector space(행렬, 텐서, 선형대수)를 만들고, 다항식은 ring을 이룬다.

이 역시 컬렉션 설명만큼 압도적이다. 대수학자의 "ArrayList와 HashMap"에 해당하는 것은 **정수(ring)와 실수(field)**다. 둘 다 여러 부가 성질을 갖고, 다른 많은 숫자와 마찬가지로 더하고 빼고 곱하고 나눌 수 있다.

두 분야의 공통점은 다음과 같다. 둘 다 역사가 길고 세부가 많으며, 낯선 전문 용어가 많고, 근본적으로 추상화, 즉 작은 공통점을 떼어내는 작업이다. Java도 그렇게 한다. JDK 7의 `AutoCloseable`은 `close` 메서드 하나뿐이지만 그 덕분에 try-with-resources를 원칙 있게 쓸 수 있었다. 그리고 두 분야 모두 용어와 구현을 다 몰라도 생산적으로 쓸 수 있다. 실수의 형식적 구성을 몰라도 미적분 수업은 충분히 따라간다.

그래서 Java 숫자 타입은 수학 구조의 풍부함을 전부 복제하려 하지 않고, 그 풍부함을 참고해 의미 있는 만큼 담으려 한다. 고려 축은 셋이다. 플랫폼의 현재·미래 언어 기능, 수학, 그리고 수학과 별개인 계산적 성질(부동소수점이 대표적)이다. 한 축만 최대화하지 않고 셋을 함께 만족하는 해를 찾는다. James Gosling의 말("Java is a blue collar language. It's not PhD thesis material but a language for a job." — *The Feel of Java*, Computer, 1997년 6월)처럼 Java는 학술용 언어가 아니라 일을 해내는 언어이고, 다양한 숫자 타입은 다양한 일을 해내는 데 필수다.

## 필요한 숫자 타입들 [16:46]

JDK 26 기준으로 플랫폼에는 primitive 타입과 `BigInteger`, `BigDecimal`이 있다. primitive가 되면 얻는 것은 연산자, 리터럴, 컴파일러의 constant folding, 모든 VM에서 동작한다는 보장, HotSpot 등의 auto-vectorization, dense 배열이다. 앞으로의 숫자 타입에도 이런 성질이 가능하면 있어야 한다.

![계산 목적별로 관심 있는 숫자 타입 목록](../slides/22_LN0XKkjugIk/17m25s.jpg)

- **복소수와 허수, 벡터와 행렬**: 과거 Java Grande 그룹도 같은 권고를 했다.
- **Quad(128비트 binary)**: 더 높은 정밀도의 부동소수점
- **Decimal 타입**: IEEE 754 {32, 64, 128}비트, SQL 스타일, 금융 계산. 데이터베이스와 연동하거나 화폐 계산을 할 때 필요하다.
- **머신러닝**: Float16, bfloat16, IEEE 3109 등에서 나올 8비트 부동소수점. ML에서는 작은 값을 많이 다루는 게 유리하다. `float16`의 가수 크기와 `bfloat16`의 지수 크기를 조합한 19비트 포맷인 Nvidia TensorFloat-32도 있다. IEEE의 8비트 부동소수점 프로젝트 최근 초안에는 적어도 열두 가지가 정의되어 있었다.
- **unsigned 정수**(unsigned byte 포함), **유리수/분수**, Lisp 스타일 numerical tower의 항목들
- **틈새 응용**: quaternion(i² = j² = k² = ijk = -1, 3D 그래픽의 회전 계산), unum/posit, interval arithmetic, doubled-double, 80비트 binary 부동소수점(ABI 용도) 등

![Valhalla type-classes 브랜치의 프로토타입 현황](../slides/22_LN0XKkjugIk/19m30s.jpg)

https://github.com/openjdk/valhalla/tree/type-classes/ 브랜치에 이미 프로토타입이 있다.

| 사용 가능한 프로토타입 | 계획 |
|---|---|
| Float16 (연산자 지원 포함) | Decimal 타입 |
| Bfloat16 | Rational |
| Unsigned 32비트 정수 | 다른 크기의 unsigned 정수 |
| Exact 정수 (overflow 시 예외) | ... |
| 교과서식 complex, 직교 좌표 | |
| 교과서식 complex, 극좌표 | |
| double 기반 다항식 | |

complex 프로토타입 두 가지는 교과서 수준이라 프로덕션 용도에는 맞지 않는다.

## primitive 방식으로 추가한다면: 명세 변경의 범위 [19:55]

이 타입들을 `float`·`double`처럼 primitive로 지원한다면 무엇이 필요할지 사고 실험을 해본다. 추상적으로 숫자 타입 지원에는 세 가지가 필요하다.

- **값 생성**: 문자열에서 변환, 다른 타입의 숫자에서 변환, 바이너리 데이터에서 변환
- **값 연산**: 타입에 맞는 연산(+, -, *, / 등), 라이브러리 지원(sqrt, sin, cos, tan 등)
- **값 출력**: 텍스트 출력, 바이너리 출력

`float`·`double` 지원이 명세된 곳은 Java Language Specification(JLS), Java Virtual Machine Specification(JVMS), 클래스 라이브러리(값을 직접 쓰는 곳과 리플렉션), JNI와 FFM API, 직렬화/마샬링 등이다. JLS에는 앞으로 pattern matching 관련 변경도 생길 수 있다.

JLS만 해도 리터럴, 변환, 연산자 절이 영향을 받는다. 특히 어떤 타입이 어떤 타입으로 변환되는지 정리한 표는 primitive 타입 수의 제곱으로 커진다. 이 명세 덕분에 javac는 `a + b`를 피연산자 타입에 따라 다음 중 하나로 컴파일한다.

- 컴파일 에러("실패도 선택지다")
- double, int, float, long 중 어느 타입의 add 명령을 쓸지 고르기
- 문자열 연결. 해당 VM 명령이 없어서 javac가 그 의미를 갖는 명령 시퀀스를 생성한다. 예전에는 `StringBuffer`/`StringBuilder` 호출이었고, JDK 9부터는 JEP 280(Indify String Concatenation)에 따라 VM이 최적화하기 쉬운 `invokedynamic`(`StringConcatFactory`) 기반 방식을 쓴다.

JVMS에도 데이터 타입, class file 형식, constant pool 구조(annotation 포함), verification, runtime constant pool 등 고칠 곳이 많다. double 관련 명령만 봐도 비교, 산술, 다른 primitive로의 여러 변환, load와 store가 있다.

### opcode 예산 계산 [23:06]

![이미 사용 중인 opcode 수와 남은 여유](../slides/22_LN0XKkjugIk/23m30s.jpg)

JVM 명령은 바이트코드라 최대 256개다.

- 예약된 opcode 3개(254, 255, 그리고 breakpoint용 202(0xca))
- 이미 할당된 opcode 약 202개(0~201)
- 따라서 256 − (202 + 3) = **51개**가 남는다.
- `float`나 `double`처럼 지원하면 타입당 약 **20개**가 필요하다. 이 방식으로는 몇 개 못 넣는다.

여러 우회책이 가능하다. 기존 opcode에 modifier를 붙여 `NARROW` 접두로 `float` 명령이 `Float16`에 작동하게 할 수도 있고, `Float16`을 float로 변환해 `float` 명령으로 계산한 뒤 다시 변환하는 식으로 할당량을 줄일 수도 있다. 하지만 `Decimal64`나 `Decimal128`을 primitive로 직접 지원하려면 더 많은 opcode가 필요하다. 어떻게 하든 바이트코드 예산은 JDK와 커뮤니티가 원하는 숫자 타입 수보다 훨씬 작다. 리플렉션 지원까지 생각하면 primitive 지원은 플랫폼 전체에 넓게 퍼져 있다.

![JVM 중심 접근의 한계 정리](../slides/22_LN0XKkjugIk/24m35s.jpg)

정리하면 다음과 같다.

- 남은 바이트코드 공간은 관심 있는 타입 수를 자연스럽게 수용하기에 너무 작다.
- 이 방식으로 추가하는 타입은 JDK에 중앙집중된다. javac, HotSpot, 코어 라이브러리 간 협업이 크게 필요하고, JLS 변환처럼 일부 작업은 O(n)이 아니라 O(n²)에 가깝다.
- 타입 N개를 추가할 때 JLS·JVMS를 N번 고치기보다 한 번만 고치는 편이 낫다.
- Java SE가 새 숫자 타입을 얻으면서 서드파티도 자기 숫자 타입을 추가할 수 있다면 더 좋다.

## Growing a Language: 언어를 확장 가능하게 [24:10]

영감은 Guy Steele의 1998년 OOPSLA 키노트 "Growing a Language"에서 왔다. 발표자는 녹취록도 있지만 영상을 꼭 보라고 권한다. 자신이 아는 프로그래밍 언어 "퍼포먼스 아트"의 최고 사례라는 것이다. Steele도 자기만의 숫자 타입 목록을 들고 이렇게 말했다.

> "I might say yes to [adding] each one of these [kinds of numbers to the Java programming language], but it is clear I must say no to all of them. [...] To add them all to the Java programing language would be just too much." — Guy Steele

대신 Steele은 언어를 확장 가능하게 만들자고 했고, 그러려면 세 가지가 필요하다고 했다.

- **Generics**: Java SE 5.0에서 JSR 14로 추가(2004년 GA)
- **경량 클래스 / value class**: Valhalla로 오는 중(JEP 401)
- **연산자 오버로딩**

## Type class와 연산자 오버로딩 [25:13]

연산자 오버로딩을 가능하게 하려고 검토 중인 메커니즘이 **type class**다. 함수형 언어, 처음에는 Haskell에서 개발된 기능이다. 연산자를 클래스의 메서드에 opt-in 방식으로 매핑하는 수단을 제공하고, 이를 통해 primitive를 라이브러리로 정의하고 서로 다른 타입끼리 상호운용하게 하는 것이 목표다. 세부는 바뀔 수 있다.

앞에서 숫자 타입 지원 영역을 리터럴, 타입 간 변환, 연산자, constant folding으로 나눴다. type class는 일단 **변환과 연산자만** 다룬다. 리터럴과 constant folding은 이후 과제다. 리터럴은 컴파일러의 아주 빡빡한 루프에 관여하는 등 어려운 점이 있다.

![type class로 연산자와 변환만 지원해도 적어도 80%](../slides/22_LN0XKkjugIk/27m10s.jpg)

발표자 생각에는 연산자와 변환만으로도 잔이 "적어도 80%는 찬" 상태이고, 목마른 사람에게는 충분하다.

### 연산자를 묶음 인터페이스로 [27:18]

Java에는 연산자가 많다. JLS §15 Expressions는 구문적 성질에 따라 연산자를 묶는다. postfix 증감(`++`, `--`), unary(`+`, `-`, `++`, `--`, `~`, `!`, cast), multiplicative(`*`, `/`, `%`), additive(`+`, `-`), 관계, 등치, shift, 비트·논리 연산자, 그리고 여러 대입 연산자가 있다.

숫자 타입에서는 연산자를 하나씩 오버로딩하게 하지 않고, 관련된 연산을 묶은 인터페이스로 다룬다. 현재 구상은 이렇다.

- **`java.lang.Numerical`**: 산술 연산자 `{+, -, *, /, %, -(unary), +(unary)}`
- **`java.lang.Orderable`**: 순서 비교 연산자 `{<, <=, >, >=}`와 min/max
- **`java.lang.OrderedNumerical`**: 산술과 비교 연산자를 모두 쓸 수 있다. 둘 다 원하는 타입이 구현한다.
- **`java.lang.Integral`** (`OrderedNumerical` 확장): 정수 전용 연산자와 shift 등 `{&, |, ^, ~, <<, >>, >>>}`를 더한다.
- **`java.lang.StandardFloatingPoint`** (`OrderedNumerical` 확장): IEEE 스타일 부동소수점에 맞는 여러 메서드를 더한다.

산술과 비교를 하나로 합치지 않은 이유는 수학적으로 순서가 없는 숫자가 있기 때문이다. 복소수는 ordered field가 아니다.

인터페이스 모양은 단순하다. `+`에 대응하는 `add`, `-`에 대응하는 `subtract`가 문서화된 메서드로 있다.

```java
public interface Numerical<NT> {
    /**
     * Addition operation, binary operator "{@code +}".
     * …
     */
    NT add(NT addend, NT augend);

    /**
     * Subtraction operation, binary operator "{@code -}".
     *
     * @implSpec
     * The default implementation returns the sum of the first
     * operand with the negation of the second operand.
     * …
     */
    default NT subtract(NT minuend, NT subtrahend) {
        return this.add(minuend, this.negate(subtrahend));
    }
...
```

### Witness [28:22]

이 인터페이스를 구현한 객체를 **witness**라고 부른다. `UnsignedInteger` 프로토타입에서는 `Integral` 인터페이스를 구현한 객체를 만들고, 각 메서드가 `UnsignedInt`의 static 메서드로 위임한다. 그리고 언어 기능용 문법(바뀔 수 있음)으로 컴파일러에 witness를 등록해서, `UnsignedInt`에 연산자가 쓰이면 컴파일러가 어디를 봐야 하는지 알게 한다.

```java
private static final Integral<UnsignedInt> INT = new Integral<UnsignedInt>() {
      public UnsignedInt add(UnsignedInt addend, UnsignedInt augend) {
          return UnsignedInt.add(addend, augend);
      }

      @Override
      public UnsignedInt subtract(UnsignedInt minuend, UnsignedInt subtrahend) {
          return UnsignedInt.subtract(minuend, subtrahend);
      }

      public UnsignedInt multiply(UnsignedInt multiplier, UnsignedInt multiplicand) {
          return UnsignedInt.multiply(multiplier, multiplicand);
      }
…
   /**
    * Witness for the {@code Numerical} interface.
    */
   public __witness Numerical<UnsignedInt> NUM = INT;
…
}
```

아직 작성 전인 언어 규칙에 따라 javac는 witness를 어디서 찾을지, 찾은 뒤 어떤 메서드를 호출할지 알게 된다. 코드 생성은 HotSpot이 소화하기 쉽고 inlining과 intrinsic에 친화적인 관용구를 쓴다. 최근 문자열 연결의 새 코드 생성 관용구와 비슷한 발상이다.

기존 incubating `Float16`을 연산자 지원으로 바꾸는 패치는 두 단계다. 먼저 class를 Valhalla의 새로운 클래스 범주인 **value class**로 바꾸고, 그다음 witness 객체를 만들어 등록한다. witness의 instance 메서드는 숫자 타입의 static 메서드를 호출하는 형태가 되고, 메서드가 많은 인터페이스라면 witness도 그만큼 길어진다.

```diff
-public final class Float16
+public final value class Float16
     extends Number
     implements Comparable<Float16> {

+    private static final StandardFloatingPoint<Float16> SFP = new
StandardFloatingPoint<Float16>() {
+        public Float16 add(Float16 addend, Float16 augend) {
+            return Float16.add(addend, augend);
+        }
…
+    /**
+     * Witness for the {@code Numerical} interface.
+     */
+    public __witness Numerical<Float16> NUM = SFP;
```

사용하는 쪽에서는 `Float16` 값 `a`, `b`를 그냥 `a + b`로 더한다. javap로 디컴파일하면 `ldc`로 witness 객체(dynamic constant)를 로드하고 인자를 올린 뒤, 그 witness에 대해 `Numerical` 인터페이스의 `add` 메서드를 호출한다(type class 프로토타입은 Maurizio Cimadamore가 만들었다).

```
// 소스
Float16 a = Float16.valueOf("1.0");
Float16 b = 2.0f // future type class conversion
Float16 sum = a + b;

// + 연산에 대해 생성된 class file 명령
11: ldc           #18      // Dynamic #0:__witness:Ljava/lang/Numerical;
13: aload_1
14: aload_2
15: invokeinterface #22, 3
// InterfaceMethod java/lang/Numerical.add:(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
```

indy/condy 이전이었다면 다른 번역 방식을 썼겠지만, 지금은 VM이 좋아하는 이 관용구를 쓸 수 있다.

프로토타입별 witness는 다음과 같다.

- `Float16`, `Bfloat16`: `StandardFloatingPoint` witness
- `UnsignedInt`, exact 정수: `Integral` witness
- 교과서식 복소수(직교·극좌표): 순서가 없으므로 `Numerical` witness
- double 기반 다항식: 역시 순서가 없으므로 `Numerical`만
- 계획된 타입: decimal은 `Numerical` 또는 `StandardFloatingPoint`, rational은 `Numerical`, 다른 크기의 unsigned 정수는 `Integral`

### 1차 설계 가정과 그 함의 [31:31]

![type class와 연산자 오버로딩의 작업 가정](../slides/22_LN0XKkjugIk/32m05s.jpg)

- **동종 타입(homogeneous typing)**: `α op α → α`만으로 연산자 오버로딩에 충분하다고 가정한다. 처음에는 피연산자 타입이 다른 연산을 지원하지 않는다. 혼합 타입 연산의 효과 일부는 변환으로 구현할 수 있다.
- identity가 없는 클래스, 즉 value class만 연산자 오버로딩 대상이 된다.
- 모든 연산자가 오버로딩 대상은 아니다. 일부 복합 연산자는 기껏해야 간접적으로, 예를 들어 `+=`를 `+`로 컴파일러가 합성하는 식으로 오버로딩된다.

동종 타입 가정이 이상적이지 않은 경우도 알려져 있다.

- **복소수**: `double op complex`, `imaginary op complex`를 직접 지원하면 좋고, `imaginary * imaginary → double`, `imaginary + double → complex` 같은 규칙이 이상적이다. 비용이 들지만 complex 타입 안에서 이런 정밀한 검사를 구현할 수는 있다.
- **행렬**: 행렬끼리도 곱하고 행렬 원소 타입의 스칼라와도 곱한다. `Matrix * Matrix`만 지원하면 1×1 행렬과 스칼라가 다른 개념이 되지만, 시스템이 그 사이 변환/강제를 처리할 수는 있다. 이상적으로는 타입 시스템이 해결해 주면 좋다.

## Float16 회고와 전망 [32:34]

`Float16`은 JDK 24에서 Vector API incubator(`jdk.incubator.vector.Float16`)에 들어갔다. IEEE 754 표준에서 "binary16"이라 부르는 16비트 포맷이다(Google의 bfloat16은 표준 기구가 정한 포맷이 아니다). incubator의 `Float16`은 완전히 동작하는 소프트웨어 구현이고, 지나치게 느리지 않은 선에서 단순하고 이해하기 쉬운 코드를 택했다. mainline JDK 25부터 x64, aarch64, RISC-V에서 HotSpot intrinsic을 지원하며, 특히 Intel 등 OpenJDK 협력자들 덕분이다. 최신 JDK와 충분히 새 노트북이라면 이미 Float16 하드웨어 지원 혜택을 받고 있을 수 있다.

### 데모: JShell에서 Float16 연산자 [33:37]

Valhalla 브랜치로 빌드한 JDK로 JShell을 띄운다.

```
c:\Data\JavaOne2026>jdk-27\bin\jshell.exe --add-modules jdk.incubator.vector
|  Welcome to JShell -- Version 27-jep401ea2
|  For an introduction type: /help intro

jshell> import jdk.incubator.vector.Float16;

jshell> var f1 = Float16.valueOf("1.0")
f1 ==> 1.0

jshell> var f2 = Float16.valueOf(3)
f2 ==> 3.0

jshell> Float16.divide(f1, f2)
$4 ==> 0.3333

jshell> f1 / f2
$5 ==> 0.3333

jshell> f1.floatValue() / f2.valu...
```

1. `Float16` 타입을 import한다.
2. 여러 factory로 값을 만든다. 문자열(`"1.0"`)에서도, 정수 값(`3`)에서도 변환할 수 있다.
3. `Float16`의 static `divide` 메서드로 1/3을 계산하면 `0.3333`처럼 자릿수가 적은 결과가 나온다.
4. `/` 연산자로 나눠도 같은 결과가 나온다.
5. 같은 값을 `float`로 변환해 나누면 훨씬 긴 소수부가 나와, `Float16`의 정밀도가 `float`보다 낮다는 것을 보여준다.

### 숫자로 본 Float16 [34:42]

원래 Valhalla 브랜치의 base 모듈에서 작업했고, JDK 24에서 `jdk.incubator.vector`로 옮겼다. 초기 push 규모는 다음과 같다.

- `Float16` 약 2,500줄(주석과 명세 포함)
- 보조 클래스 `Float16Consts` 약 100줄
- 회귀 테스트 약 1,000줄

구현하지 않은 것도 많다. 포맷 전용 sin, cos, tan은 없다. C 수학 라이브러리와 달리 `float`용도 없다.

### 예상대로 쉬웠던 것: 2p + 2 성질 [35:45]

좁은 부동소수점 포맷의 결과를 넓은 포맷으로 쉽게 흉내 낼 수 있을까? "때로는 그렇다." 넓은 포맷의 정밀도가 좁은 포맷의 2배에 2자리를 더한 것 이상(**2p + 2**)이면 {+, -, *, /}와 sqrt에서 double rounding 위험이 없다. 좁은 포맷 값을 넓은 포맷으로 바꿔 계산하고 다시 좁은 포맷으로 반올림하면, 좁은 포맷에서 직접 계산한 것과 정확히 같은 결과가 나온다. IEEE 754 스타일 타입은 binary와 decimal 모두 이 성질이 성립하도록 설계되어 있고, `Float16.java` 주석에 출처를 달아두었다. 그래서 덧셈 구현은 한 줄이다.

```java
public static Float16 add(Float16 addend, Float16 augend) {
    return valueOf(addend.floatValue() + augend.floatValue());
}
```

### 생각보다 오래 걸린 작은 것: fma 이야기 [36:49]

2p + 2를 쓸 수 없는 경우도 있다. 대표적인 것이 fused multiply-add(`a * b + c`를 반올림 한 번으로 계산)다. 슬라이드에 `Float16.fma` 소스가 한 화면 가득 나오는데, 실제 구현은 두 줄이고 나머지는 그 두 줄이 왜 맞는지 설명하는 주석이다. 발표자 표현으로는 "코드 1온스에 주석 몇 파운드"이고, 숫자 코드는 종종 그렇다.

덜 고민하고 구현하는 방법도 있었다. NaN, 무한대, 부호 있는 0을 먼저 걸러낸 뒤 대부분의 값에 대해 다음처럼 하는 것이다.

```java
Float16.valueOf(new BigDecimal(a.floatValue() * b.floatValue())).add(c.floatValue())
```

`BigDecimal`로 정확히 계산하고 한 번만 반올림하는 방식이다. 다만 `BigDecimal` → `Float16` 변환에서는 2p + 2가 성립하지 않아서, `BigDecimal → float → Float16` 변환 체인은 `BigDecimal → Float16` 직접 변환과 같지 않다. fma를 구현할 때는 아직 `BigDecimal` → `Float16` 변환을 만들지 않았기 때문에 이 방법을 임시 구현으로도 쓰지 않았다. 직접 타입을 만든다면, 더 넓은 타입이 있을 경우 그 타입으로 변환해 계산하고 되돌리는 방식이 좋은 출발점이다.

### 꽤 공이 든 것: 변환 [37:51]

- **`BigDecimal` ↔ `Float16` 변환**: 많은 연산은 "정확한" 타입에서 계산하고 최종 정밀도로 한 번 반올림하는, 느리지만 맞는 구현을 가질 수 있다.
- **올바르게 반올림하는 진법 변환**: 2진 → 10진 최단 문자열 변환은 숫자 값뿐 아니라 포맷의 정밀도에도 의존한다. 1/3을 `Float16`으로 나눴을 때 자릿수가 적게 나온 이유가 이것이다. 값을 복원하는 데 필요한 만큼의 자릿수만 출력해서, 실제보다 정밀도가 높은 것처럼 보이는 긴 문자열을 주지 않는다. 10진 → 2진 변환도 정밀도에 의존하고, 진법 변환에서는 2p + 2가 항상 통하지 않는다.

앞서 본 19비트 포맷을 구현한다면 기본 연산은 쉽지만 FMA나 올바른 진법 변환은 까다롭다. 그래서 서드파티가 다른 정밀도의 binary 포맷을 만들 수 있도록 플랫폼 인프라를 검토 중이다. 최종 사용자가 아니라 라이브러리 개발자용이다. 슬라이드 "Possible platform infrastructure for adding numerical types"의 후보는 다음과 같다.

- 더 높은 정밀도의 값을 담거나 분석을 돕는 **`BigBinary`** 클래스. 초기 구현이나 bootstrapping만 지원해도 의미가 있으니 아주 빠를 필요는 없다.
- `BigDecimal`과 `BigBinary` 연산이 정밀도뿐 아니라 **지수(exponent) 경계에서도** 반올림하도록 한다. `BigDecimal`의 `MathContext`는 정밀도만 반올림하는데, 까다로운 반올림 사례 상당수가 가용 자릿수가 줄어드는 subnormal 범위에서 생기기 때문이다.
- 여러 정밀도에서 10진 ↔ 2진 변환을 해주는 `java.lang.runtime` 스타일 지원. 사용자가 "최단 문자열" 의미론을 직접 구현하게 하지 않는다.

새 타입 작성자에게는 우선 Big{$BASE}(`BigDecimal`/`BigBinary`)로 변환해 계산하고 되돌리는 방식으로 시작하라고 권한다. 성능은 느릴 수 있지만 많은 기능을 빨리 얻을 수 있어, HotSpot의 Zero 인터프리터와 비슷한 역할을 한다.

## 숫자 모델링에 대한 현재 생각 [38:53]

### java.lang.Number는 기반이 될 수 없다 [39:56]

"숫자 타입 발표라면 `java.lang.Number`는?"이라는 질문을 예상하고 답한다. `java.lang.Number`에는 숫자다운 것이 거의 없다.

- 운영상 의미는 "primitive 타입으로 변환할 수 있다"뿐이고, 숫자 자체에 대한 연산은 정의하지 않는다.
- 명세상 여러 `primitiveValue()` 변환 메서드의 결과가 일관될 필요도 없다. 예를 들어 `myNumber.intValue()`가 `(int)(myNumber.doubleValue())`와 같을 필요가 없다.
- abstract class보다 interface였으면 나았을 것이다(초기 JVM의 느린 interface dispatch 때문이었을까).

그래서 앞으로의 작업에 단단한 기반이 되지 못한다.

### Lumper와 splitter: unsigned의 negate [39:56]

지금의 인터페이스 구성은 꽤 탄탄하지만 그 안에도 설계 지점이 많다. 예를 들어 negate는 현재 `Numerical`에 있다. unsigned 정수의 negate는 어떻게 정의해야 할까?

- JLS가 일부 경우에 하듯 0에서 빼는 것으로 정의한다.
- unsigned에 부호 반전은 프로그래밍 오류이니 무조건 예외를 던진다.
- `Integral` 대신 negate가 없는 `UnsignedIntegral` 같은 인터페이스를 따로 둬서, 메서드 자체가 없게 한다.

이것은 동물 종을 몇 개로 나눌지 다투던 시절부터 있던 **lumper vs splitter** 긴장의 작은 예다. splitter 해법은 `UnsignedIntegral`을 두는 것이고, lumper 해법은 negate에 정책을 정해 두는 것이다. 어느 쪽이 꼭 옳은 것은 아니며, 현재는 lumper 쪽으로 가고 있다.

### 복소수가 던지는 질문들 [42:04]

복소수 지원 검토는 JDK-8328365로 열려 있다. 복소수를 보는 이유는 다음과 같다.

- 전기 등 공학 계산에 유용하다.
- 수학적으로 근본적이다. 유리수 계수 다항식의 모든 해를 표현하려면 복소수가 필요하다(대수학의 기본정리: n차 다항식은 중복을 포함해 n개의 근을 갖는다).
- 추상 데이터 타입의 입문 예제로 흔히 쓰이지만, 고급 용도로 가면 언어와 라이브러리 지원을 강하게 요구한다.

CS 101식 설계 논의는 Josh Bloch의 *Effective Java*에 좋은 예가 있다. class인가, record인가, Valhalla 이후라면 value class인가? 어떤 메서드를 final로, 어떤 접근 수준으로, static으로 할지 instance로 할지? 직교 좌표(실수부·허수부)로 표현할지 극좌표(크기·위상각)로 표현할지도 상황마다 장단이 있다.

![복소수 설계 이슈의 범주](../slides/22_LN0XKkjugIk/43m35s.jpg)

언어·플랫폼 측면의 질문은 이렇다.

- **연산자 오버로딩**: 수학적으로 순서가 없는데 비교 연산자를 쓰게 하려고 순서를 부여할 것인가? 순서가 없으면 정렬할 수 없다. 켤레(conjugation) 연산자를 정의할 것인가? 켤레는 허수부만 부호를 바꾸는 연산으로, 복소수 교과서에는 켤레 기호가 곳곳에 나온다. 예를 들어 `~` 연산자를 둘 수 있다. 복소수를 최고로 만드는 게 우선이면 넣을 만하지만, 넓게 보면 숫자 한 종류를 위해 `java.lang`에 새 인터페이스를 정의할지 고민된다. 복잡한 계산의 편의·효용과 플랫폼 복잡도 사이의 저울질이다.
- **변환**: 별도의 imaginary 타입이 있어야 하나?
- **리터럴, constant folding, pattern matching**
- **다른 플랫폼과의 관계**: C, C#, Swift 등의 복소수 지원과 비교

수치적 설계 측면의 질문도 있다. 무한대와 NaN은 실수에서도 복잡하지만 복소수에서는 더 복잡하다. 단일 complex 타입으로 할지, float·double 등 여러 정밀도를 다루는 generic complex로 할지도 정해야 한다. 복소 수학 라이브러리를 정의할 때는 branch cut 문제가 있고, 기본 산술 연산에도 오차 한계 문제가 따른다.

### 예: 복소수 곱셈 [45:16]

최소한의 javadoc 명세는 "복소수 인자들의 곱을 반환한다"일 것이다. 교과서 공식은 (a + b·i)(c + d·i) = (ac − bd) + (ad + bc)·i이고, 각 성분을 부동소수점 연산 세 번(곱셈 둘, 덧셈 또는 뺄셈 하나)으로 계산한다. 그런데 이렇게 단순한 연산에도 "수치적인 용(dragons)"이 산다.

- 특수 값 처리를 빼도 소거(cancellation), overflow 등이 생긴다.
- norm 기준으로 계산된 곱은 얼마나 정확한가?
- 실수부와 허수부 각각은 정확한 값에 비해 얼마나 정확한가? 한 성분은 정확한데 다른 성분은 사실상 완전히 틀릴 수 있는 공식도 있다. 그래도 되는가는 상황에 따라 다르다.
- `c1*c2`와 `c2*c1`이 같다고 기대할 수 있는가? 같게 나오는 공식도 있지만 계산 비용이 더 크다.

성분별 정확도가 높고 교환법칙이 성립하는 공식이 있다. 대신 fma를 포함해 부동소수점 연산이 더 든다. *Handbook of Floating-Point Arithmetic* 2판(Muller et al.) 11.3절에 나오는 방법이다.

```java
// product's real      component is accurate_ad_bc(a, b, c, d);
// product's imaginary component is accurate_ad_bc(a, d, b, -c);

private static double accurate_ad_bc(double a, double b, double c, double d) {
  p1 = a * d;
  e1 = fma(a, d, -p1); // a*d - p1

  p2 = b * c;
  e2 = fma(b, c, -p2); // b*c - p2

  p = p1 - p2;
  e = e1 - e2;
  return p + e;
}
```

먼저 `a * d`를 평범하게 곱한 뒤, fma로 `a`와 `d`를 다시 곱하면서 앞의 곱을 뺀다. 수학적으로는 `ad − ad`라 0이어야 하지만, 부동소수점에서는 첫 곱셈에서 반올림으로 잘려나간 부분이 복원된다. 이렇게 `ad`의 모든 비트를 확보한다. 두 곱이 크기가 비슷하면 빼는 순간 대부분의 비트가 상쇄되어 결과에 남는 정보가 크게 줄어드는데, 잘려나간 오차 성분을 따로 들고 있다가 마지막에 더하면 완전한 정밀도를 되찾는다. 의미론적으로는 훌륭하지만, 연산이 3번이 아니라 세는 방식에 따라 **7~9번**이다(fma를 연산 두 번으로 세기도 한다). 어떤 맥락에서는 그만한 가치가 있고, 어떤 맥락에서는 최고 속도가 필요하다.

그래도 목표는 분명하다.

> Goal: users of the Java platform should have few occasions to need to understand the error behavior of complex arithmetic operations. 연산은 쓰기 쉽고, 기본적으로 충분히 정확하고 충분히 빨라야 한다.

플랫폼은 정확한 연산을 제공하고, 라이브러리 작성자가 사용자에게 정확한 도구를 만들어 줄 수 있는 수단도 제공해야 한다.

## 요약 [48:25]

- 실용적으로 관심 있는 숫자 타입은 많다.
- 특히 연산자를 위해서는 좋은 통합을 위한 플랫폼 지원이 필요하다.
- Project Valhalla의 기능은 숫자 타입 프로토타입에 유용하다.
- 할 일이 훨씬 더 많다. 다음 작업은 기존 프로토타입 숫자 타입 간의 변환이고, 프로토타입을 더 만들고 다듬을 예정이다.

슬라이드는 https://github.com/jddarcy/SpeakingArchive/blob/master/README.md 에 올라온다.

## Q&A [48:25]

시간이 거의 끝나 질문 몇 개만 짧게 받았다. 질문 내용은 발표자가 되풀이해 말한 것을 기준으로 정리했다.

**Q. 무한 소수(infinite decimal)는?**
A. 비표준 해석학에서 접하는 개념으로, surreal number가 무한 소수 값을 다룬다. 여기 논의와는 크게 관련이 없다.

**Q. 이 타입들은 sealed인가?**
A. 현재 설계에서는 value 타입이어야 하므로 암묵적으로 final이다. 다른 타입의 구성 요소로 쓸 수는 있지만, 코드 재사용에는 다른 수단이 필요하다.

**Q. 의미론이 하드웨어 아키텍처에 따라 달라지나, 아니면 언어·라이브러리 명세가 정하나?**
A. 기본은 크로스 플랫폼이고 어디서나 같은 결과가 정의된다. 일부 경우 라이브러리에 플랫폼별 결과를 허용할 수 있다. `java.lang.Math`가 성능을 위해 그렇게 하지만, Java 플랫폼에서는 예외적인 경우다.

## 정리

- 새 숫자 타입을 primitive처럼 추가하는 길은 막혀 있다. 남은 opcode는 51개인데 `float`/`double` 방식이면 타입당 약 20개가 들고, JLS 변환 표처럼 O(n²)으로 커지는 명세 작업도 있다. 그래서 "명세를 한 번 고쳐 모두에게 여는" 방향을 택했다.
- 그 수단은 Guy Steele이 말한 세 요소, 즉 generics(이미 있음), value class(JEP 401), 연산자 오버로딩이다. 연산자 오버로딩은 Haskell식 type class와 witness 객체로 검토 중이고, 1차 범위는 연산자와 변환, 동종 타입 연산이다.
- 연산자는 개별이 아니라 `Numerical`, `Orderable`, `Integral`, 부동소수점 인터페이스처럼 묶어서 opt-in한다. 순서가 없는 복소수·다항식은 `Numerical`만 구현한다.
- Float16은 지금도 JDK 24+ `jdk.incubator.vector`에서 쓸 수 있고 JDK 25부터 intrinsic이 있다. 연산자 지원은 Valhalla `type-classes` 브랜치에서 시험해 볼 수 있다.
- 좁은 포맷을 직접 구현한다면, 2p + 2 성질을 만족하는 넓은 포맷으로 계산하고 한 번 반올림하는 방식으로 시작하자. fma와 진법 변환은 이 성질이 통하지 않으니 따로 검증해야 한다.
- 복소수 곱셈처럼 단순해 보이는 연산도 정확도, 교환법칙, 연산 횟수(3회 대 7~9회) 사이의 trade-off가 있다. 숫자 라이브러리를 설계할 때는 이 요구사항부터 정해야 한다.
