---
index: 30
id: BdLND9D81lI
title: "Better Tools for Immutable Data"
title_ko: "불변 데이터를 위한 더 나은 도구들"
speakers: ["Dan Smith (Oracle)"]
type: talk
category: language
tags: ["Records", "Value Classes", "Derived Record Creation", "Flexible Constructor Bodies", "Lazy Constants", "Valhalla", "Amber"]
tldr: "불변 데이터는 언어 기능이 아니라 모델링 대상이라는 관점에서, records·sealed·patterns·flexible constructor bodies 같은 현재 기능과 value class, derived record creation, deconstructor, lazy constants, final arrays 등 향후 기능을 묶어 베스트 프랙티스를 갱신한 세션."
---

## 한눈에 보기
Dan Smith는 객체를 프로세스·상태 머신, 데이터, 함수로 나누고, 그중 불변 데이터를 표현하는 객체에 초점을 맞춘다. 불변 데이터란 시간이 지나도 같은 것을 나타내는 모델링 속성이며 final 필드 같은 언어 기능과 동일하지 않다. 그래도 언어·라이브러리·VM 기능은 편의성, 무결성 보장, 성능을 높여 줄 수 있다. 발표는 Java 11까지의 고전적 베스트 프랙티스에서 출발해 Java 26 기준(records, sealed classes, patterns, early field 초기화)과 Amber·Valhalla의 향후 기능(value records/classes, abstract records, deconstructor, 새 직렬화 프로토콜, final field 반사적 변경 금지, lazy constants, final arrays)까지 베스트 프랙티스 목록을 단계적으로 확장한다. 향후 기능은 모두 변할 수 있다는 단서가 붙는다.

## 주요 내용
### 객체와 불변 데이터의 정의 [00:00]
- 90년대 OOP의 핵심: 변수와 함수를 묶고, 참조로 공유하고, 생성자로 초기화하고, 인터페이스로 보호. Java는 프로세스·상태 머신 객체를 염두에 두어 필드가 기본적으로 mutable
- 내부 상태(필드 값)와 외부 상태(표현하는 것)는 다름. 불변 데이터는 같은 것을 계속 표현하고, 같은 메서드 호출은 항상 같은 결과, 스레드 간 자유롭게 공유 가능, 연산은 새 객체를 만듦, `equals`가 "같음"의 기준
- "immutable data is the entity being modeled, not the language feature being used"
- 객체는 생성 중 반드시 한 번은 변경되고, 리스트나 배열처럼 생성 후 어느 시점부터 불변으로 취급되기도 함. final 필드는 도움이 되지만 불변 데이터와 같은 개념은 아님(캐시, 가변 객체 참조 등)

### 불변 데이터의 함정과 고전적 베스트 프랙티스 [10:28]
- 실수로 인한 변경(HashMap 키의 hashCode 변화), 초기화 중 미완성 객체 노출, 모든 객체가 가진 동기화 모니터(일종의 변경 가능 상태)
- 일부 필드만 바꾸려면 모든 필드를 꺼내 새로 생성해야 하는 불편함, 객체 생성이 느리다는 오해(VM은 이를 잘 제거함)
- Java 11까지의 권장: final 필드, 생성자에서 초기화, toString/equals/hashCode 재정의, 큰 객체엔 builder, 할당을 두려워하지 말 것, 배열 clone·`Collections.unmodifiableList` 같은 방어적 복사/래핑
- JDK의 좋은 예: String, File, URL, java.nio.file, java.time, `List.of`, Optional(반면 java.util.Date는 mutable)

### Java 17~26에서 쓸 수 있는 도구 [16:47]
- switch 화살표 형식과 switch expression: 변수를 변경하지 않고 결과를 바로 생성
- sealed classes: 하위 타입을 제한해 무결성 확보와 "케이스는 이 세 가지뿐"이라는 데이터 모델링 전달
- records: 외부 상태가 곧 내부 상태. 생성자, final 필드, accessor, toString/equals/hashCode 자동 제공. compact constructor 검증, accessor에서 배열 clone 가능
- patterns: 타입 검사와 record 분해, 중첩 패턴으로 데이터를 깊이 추출해 if-else와 visitor 패턴 대체
- flexible constructor bodies: `super()`/`this()` 호출 전에 문장 실행과 필드 대입 가능. 슈퍼 생성자가 필드를 관찰해도 이미 설정되어 있음(early/late construction 단계 구분)
- 갱신된 권장: records 우선, 이질적 데이터는 sealed 계층, patterns와 switch expression으로 처리, 필드는 early construction에서 대입

### 향후 기능: record 개선 [26:13]
- Derived record creation(JEP 468): `p with { x = -x; }`처럼 컴포넌트를 지역 변수로 풀어 수정한 뒤 새 인스턴스 생성
- Abstract records: 인스턴스화할 수 없지만 공통 컴포넌트(예: 표현식의 position)를 하위 record와 공유. sealed와 결합하고 슈퍼 생성자 연결은 자동
- 모든 record를 early construction 방식으로 컴파일(super 호출을 끝에): VM이 필드 값이 변하지 않는다는 무결성 보장을 활용해 최적화 가능
- Value records: `value` 수식어로 identity·모니터를 제거하고 `==`는 필드 값 비교. 색상 배열에서 참조 대신 데이터 자체를 인코딩해 포인터와 헤더 오버헤드 제거(flattening). 대부분의 record는 identity가 필요 없음
- record pattern 확장: 변수 선언에서 패턴으로 바로 분해, 숫자·문자열·enum 상수 같은 리터럴을 패턴에 사용

### 향후 기능: record 밖으로 확장 [35:44]
- Value classes: record가 아닌 클래스에도 `value` 적용. 필드는 암묵적 final이고 super 호출 전에 설정, abstract value class나 Object만 상속 가능하지만 인터페이스 구현과 메서드는 자유. 성능 해킹이 아니라 identity가 필요 없으면 opt-out하라는 관점
- 클래스·인터페이스 deconstructor: record 헤더 문법으로 컴포넌트를 선언하고 같은 이름의 접근 메서드와 대응 생성자를 두면 deconstruction pattern, derived creation(with) 적용 가능

### 직렬화, 반사적 변경, lazy constants, final arrays [40:00]
- 기존 직렬화는 생성자를 거치지 않고 미초기화 객체를 만들어 캐시에 노출한 뒤 필드를 주입. records는 컴포넌트를 역직렬화해 생성자에 전달하는 단순한 프로토콜이며 이를 다른 클래스로 확장하려 함. 직렬화를 대체할 Marshalling API도 같은 방식
- `Field.setAccessible(true)` 후 final 필드를 `set`하는 반사적 변경은 경고 → 오류로 단계적 금지(명령줄 플래그로 레거시 허용). value class는 처음부터 불가하며 레거시 역직렬화도 지원 안 됨
- Lazy constants(preview API): 람다로 계산 방법을 주고 `get()`으로 접근. 동시성 처리가 보장되어 람다는 한 번만 실행되고, VM이 불변성을 활용해 최적화
- Final arrays: 배열 생성식에 `final`을 붙여 쓰기를 막음(타입은 일반 배열). 람다나 복사 등 선언적 방식으로 내용 지정
- 최종 권장 목록: value record 우선, 불가하면 deconstructor 선언, value class 활용, abstract records, patterns/switch, early 필드 대입, lazy constants, final arrays와 선언적 배열 생성

### Q&A [48:21]
- 일반 배열로부터 final array를 복사 생성하는 것도 고려 대상
- value record도 record처럼 얕은(shallow) 불변성만 보장. 깊은 불변이 필요하면 참조하는 객체도 모두 불변 데이터여야 함

## 인상적인 포인트
- "Immutable data is the entity being modeled. It's not the language feature being used." — 불변성은 모델링 속성이라는 발표의 핵심 관점
- 20 questions 게임에서 질문 단어 수에 따라 답을 바꿨던 대학 시절 일화로 "기억을 가진 객체"와 불변 데이터의 차이를 설명
- value class를 성능 해킹이 아니라 "identity가 필요 없다면 opt-out"하는 설계 선택으로 봐 달라는 당부
- 발표 진행에 따라 베스트 프랙티스 목록이 Java 11 → Java 26 → 미래 순으로 업데이트되는 구성

## 실무 적용 포인트
- 단순 데이터 운반 클래스는 record로 바꾸고, 여러 변형이 있는 데이터는 sealed interface와 record 조합에 switch pattern matching으로 처리한다
- 생성자에서 필드를 `super()` 호출 전에 대입하는 flexible constructor bodies를 활용해 초기화 중 미완성 객체 노출을 막는다
- 직접 구현한 null 체크 기반 지연 초기화는 Lazy Constants API(preview)로 대체를 검토한다
- `setAccessible`로 final 필드를 바꾸는 코드나 라이브러리를 미리 찾아 두고, identity가 필요 없는 타입은 향후 value class 전환 후보로 정리한다
