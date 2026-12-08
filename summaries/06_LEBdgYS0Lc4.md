---
index: 6
id: LEBdgYS0Lc4
title: "Immutable Data Beyond Value Classes [AtA] Inside Java Podcast 73"
title_ko: "값 클래스 너머의 불변 데이터 [Ask the Architects] Inside Java 팟캐스트 73"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Dan Smith (Oracle)"]
type: podcast
category: language
tags: ["Immutability", "Flexible Constructor Bodies", "Records", "Value Classes", "Valhalla", "Withers", "Lazy Constants", "Amber"]
tldr: "Dan Smith가 flexible constructor bodies, record, value class, wither, lazy constant 등 개별 기능들이 '불변 데이터를 더 쉽고 안전하게 다루기'라는 공통 방향으로 수렴하고 있으며, 관례가 보장으로 바뀌고 있다고 설명한다."
---

## 한눈에 보기
JavaOne 2026 현장에서 녹음된 Inside Java 팟캐스트 "Ask the Architects" 에피소드로, Nicolai Parlog가 Amber·Valhalla 기여자 Dan Smith와 불변 데이터를 주제로 대화한다. Java는 90년대에 필드가 기본적으로 mutable인 범용 OOP에 맞춰 설계됐지만, 상당수 클래스는 그저 "데이터"이며 그런 클래스를 정의하는 데 드는 오버헤드(final 필드, 생성자, equals/hashCode)가 지나치게 크다는 것이 출발점이다. 최근 15년간 등장한 기능들, 즉 flexible constructor bodies, record와 record pattern, value class, derived record creation(wither), 강화된 final, lazy constant는 각각 독립적인 기능이지만 불변 데이터를 정의·생성·복사·접근하는 일을 더 쉽게 만든다는 공통점이 있다. 결론은 이 흐름이 "best practice"를 "언어/VM이 보장하는 불변식"으로 옮기고 있다는 것이다.

## 주요 내용
### 불변성이 필요한 이유 [01:17]
- 어떤 클래스는 상태 머신처럼 변화하는 대상을, 어떤 클래스는 순수 함수를, 어떤 클래스는 단순 데이터를 모델링한다. 데이터 클래스에는 mutation이나 synchronization 같은 능력이 필요 없다.
- lambda 도입 이후 함수형 스타일이 늘면서, 함수가 다루는 입력/출력이 중간에 변경되지 않는 단순 데이터이길 바라는 요구가 커졌다.
- record는 한 줄로 선언 가능해 작성자와 독자 모두의 부담을 줄인다. Nicolai는 record가 null을 허용하므로 compact constructor에서 null 체크를 한다고 언급했고, Dan은 Valhalla에서 null을 배제하는 기능을 탐색 중이나 아직 전체 그림은 없다고 답했다.

### 규율 있는 초기화와 Flexible Constructor Bodies (JEP 513) [05:46]
- null은 대개 mutable 클래스에서 필드가 기본값 null로 시작해 "언젠가 설정되기를" 기대하는 느슨한 초기화 과정에서 생긴다.
- flexible constructor bodies는 원래 "super() 호출 전에 statement를 쓰게 하자"는 소박한 기능이었으나, 두세 번째 preview에서 super 호출 전 필드 대입을 허용하도록 바뀌었다. VM은 오래전부터 가능했지만 언어가 지원하지 않던 동작이다.
- Valhalla의 value object는 누구도 접근하기 전에 모든 필드가 설정되어야 한다는 불변식이 필요했고, early construction context가 그 자리가 됐다.
- 생성은 위에서 아래로 진행된다고 생각하기 쉽지만 실제로는 하위 생성자에서 위로 올라갔다가 내려오는 과정이며, "올라가는 단계"에서 필드를 대입하면 아무도 미초기화 상태를 볼 수 없다. 단, 이 단계에서는 this로 메서드 호출이나 외부 공유를 할 수 없다.
- record의 compact constructor에서는 암묵적 super 호출을 끝으로 옮기는 방안을 검토 중이다. 오픈소스 조사에서 새 컴파일 에러가 나는 클래스는 소수였고, 그중 절반 이상은 필드가 아직 null인 상태로 this를 검증 메서드에 넘겨 toString이 null을 찍는 실제 버그였다.
- 하위 클래스 필드(예: middle name)가 설정되기 전에 상위 생성자가 this를 캐시/HashMap에 넣으면 hashCode가 바뀌는 버그가 생긴다. static initializer 순환도 비슷하게 진단하기 어려운 문제다.

### 데이터 접근: Record Pattern [19:56]
- record pattern으로 getter 호출이나 visitor 대신 switch에서 중첩 구조를 바로 분해할 수 있다(예: customer -> address -> zip code).
- switch의 왼쪽은 "무엇을 꺼내는가", 오른쪽은 "무엇을 하는가"로 분리된다.
- 변수 선언 왼쪽에 record pattern을 쓰는 JEP draft도 있다(point를 x, y로 바로 분해).

### Value Classes (JEP 401) [22:54]
- java.util.Date가 mutable인 이유는 객체 할당 비용에 대한 우려였을 것이다. Valhalla의 목표는 "이런 객체를 마구 할당해도 괜찮다"고 말할 수 있게 하는 것이다.
- escape analysis(예: 단명 Optional 제거)나 young generation GC 같은 기존 최적화로는 처리할 수 없는 경우가 많다. identity를 포기하면 mutation, synchronization(monitor), 메모리 위치에 묶인 == 의미를 버리게 되고, VM에 큰 자유를 준다.
- 성능 이득의 상당 부분은 이미 존재하는 JIT scalarization 기계 장치에서 나온다. value class는 분석할 필요 자체를 없앤다.
- 같은 값을 하나로 합쳐 메모리를 아끼는 것이 아니라 오히려 반대다. 한 객체가 필드 저장용 축소 표현, 메서드 전달용 힙 할당 표현 등 여러 encoding으로 복사될 수 있다.
- identity가 없으면서 mutable한 것은 성립하지 않는다. C struct는 메모리 위치라는 identity가 있으며, 복사 시점을 명세해야 한다. Valhalla는 VM이 언제든 복사할 자유를 원했다.

### Withers: Derived Record Creation (JEP 468) [32:08]
- 표현식 뒤에 `with { ... }` 블록을 쓰면 블록 안에서 컴포넌트에 해당하는 지역 변수를 조작할 수 있고, 닫는 중괄호에서 생성자가 호출된다. 패턴으로 분해하고 생성자로 재구성하는 기존 기능의 조합이라 "마법"이 없다.
- 공개 JEP이고 성숙했지만 아직 릴리스 타깃이 없다. record가 아닌 일반 클래스도 참여할 방법을 먼저 정하려 하기 때문이다(Brian Goetz의 1월, 2월 메일).
- 현재 방향은 record 헤더의 컴포넌트 목록을 클래스나 인터페이스에도 붙여 accessor를 약속하게 하고, 같은 시그니처의 생성자를 선택적으로 제공하면 reconstruction에 참여하는 방식이다.
- setter와 달리 여러 필드를 함께 바꾼 뒤 생성자에서 검증할 수 있다(예: 두 좌표가 같은 부호여야 하는 point).
- method reference(`::with`) 같은 축약 문법에 대해 Dan은 문법보다 기능의 본질이 중요하며, 새 기능이 원래 있던 것처럼 녹아드는 것(lambda와 functional interface처럼)이 목표라고 답했다.

### 진짜 final과 리플렉션 [43:04]
- record와 value class의 필드는 super 호출 전에 대입되므로 VM이 "진짜 final"로 신뢰할 수 있다. `Field.setAccessible`로 final을 끄는 능력에서 제외되며, 직렬화에도 영향이 있다.
- 일반 클래스에 대해서는 final 필드 변경에 대해 현재 경고를 내고, 향후 명시적으로 허용하지 않으면 에러로 만드는 방향이다.
- Java Beans식 "깨진 객체 생성 후 validate" 패턴, field injection, 역직렬화 모두 미완성 객체를 노출한다. 프레임워크는 대부분 constructor injection으로 옮겨갔다.

### Lazy Constants (JEP 547) [48:29]
- 이른 초기화와 반대로 가능한 한 늦게 초기화하고 싶을 때 `LazyConstant<T>`에 lambda를 넘긴다.
- 멀티스레드 환경에서 한 번만 초기화를 보장하면서 이후 동시 접근 성능까지 챙기는 일은 직접 구현하기 어렵다. 표준 API는 이를 해결하고 JDK 내부 `@Stable` 메커니즘을 통해 VM이 "설정 후에는 사실상 final"로 최적화할 수 있다.

## 인상적인 포인트
- 오픈소스 record 생성자 중 this를 잘못 참조한 사례는 "more than half of them are actually bugs". 규칙을 강화해도 깨지는 코드는 대부분 원래 버그였다.
- value object는 같은 값을 한곳으로 모으는 것이 아니라 "a single object can get copied multiple places, multiple encodings"라는 설명.
- "The problem is not the null pointer exception. That's the good part." NPE 자체보다 null이 어디서 왔는지 추적하는 일이 고통이라는 지적.
- 언어 기능의 방향은 "moving from best practices to guarantees".

## 실무 적용 포인트
- 생성자에서 super()/this() 호출 전에 필드를 대입하는 습관을 들이면 미초기화 필드 노출을 원천 차단할 수 있다(JEP 513).
- record compact constructor에서 this를 외부 메서드에 넘기지 말자. 아직 필드가 대입되지 않은 상태다.
- `validate()` 메서드나 field injection은 code smell일 수 있다. 생성자에서 검증과 주입을 끝내자.
- 스레드 안전한 지연 초기화가 필요하면 직접 구현 대신 Lazy Constants API 도입을 검토하자.
