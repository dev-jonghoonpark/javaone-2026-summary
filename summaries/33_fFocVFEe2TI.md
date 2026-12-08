---
index: 33
id: fFocVFEe2TI
title: "#JavaNext Language Features"
title_ko: "#JavaNext 언어 기능"
speakers: ["Dan Smith (Oracle)"]
type: talk
category: language
tags: ["Amber", "Valhalla", "Records", "Pattern Matching", "Value Classes", "JDK 25"]
tldr: "Java 17·21·25에 들어온 언어 기능(텍스트 블록, 레코드, 패턴, 모듈 import, compact source file 등)을 빠르게 복습하고, derived record creation, value class, deconstructor, null-checked 필드, final 배열 같은 차기 기능의 방향을 소개한다."
---

## 한눈에 보기
Oracle의 Dan Smith가 지난 약 8년간 Java 언어에 들어온 기능을 훑고, 앞으로 8년을 내다본 발표다. 개별 기능은 제안, JEP, preview를 거치며 느리게 진행되는 듯 보이지만 모아보면 변화가 크다는 것이 출발점이다. 설계 원칙은 Java다운 느낌 유지, 불변 데이터 지원, 명령형보다 선언형, primitive와 class 같은 경계 완화, 간단한 일을 간단하게 하는 "activation energy" 낮추기다. 미래 기능은 아직 바뀔 수 있고 특히 문법은 달라질 가능성이 크다는 단서를 달았다. 청중 조사에서는 대부분 17 이상, 25를 쓰는 사람은 아직 적었다.

## 주요 내용
### 설계 원칙과 JEP 읽기 권장 [02:05]
- 언어를 흔들지 않으면서 primitive·String 너머의 풍부한 불변 데이터를 쉽게 다루게 하고, 선언적으로, 경계를 완화
- 기능별 JEP 문서가 접근성 좋게 다듬어져 있으니 관심 있는 기능은 JEP부터 읽으라고 권장

### Java 17·21 핵심 기능 [04:10]
- Text blocks: 세 개의 따옴표, 들여쓰기·후행 공백 정리(`String.stripIndent`), 새 escape `\<newline>`(줄바꿈 무시)과 `\s`(공백). 값 삽입은 `formatted`, `replace` 활용
- Switch: `->`로 fall-through 제거, 쉼표로 여러 case, switch expression과 `yield`, 표현식은 exhaustive 필수
- Sealed classes/interfaces: `permits` 목록(같은 파일이면 추론), 컴파일과 런타임 모두 보장, 하위 클래스는 `final`/`sealed`/`non-sealed` 명시
- Records: 한 줄로 필드, 생성자, accessor, `equals`/`hashCode`/`toString` 생성. compact 생성자로 검증, accessor 재정의 가능. 상태를 언어에 맡기는 대신 "구성요소가 곧 의미"
- Patterns: type pattern, 중첩 record pattern, switch 패턴. sealed 계층에 대해 컴파일러가 exhaustiveness 검사

### Java 25 기능 [17:52]
- Markdown 문서 주석(`///`), 클래스·메서드 이름으로 API 링크
- Unnamed variables `_`: 지역 변수, for, try-with-resources, catch, 람다, 패턴. record pattern 안의 `_`로 구성요소 무시
- Flexible constructor bodies: `super()`/`this()` 앞에 문장 작성 가능. early 단계에선 `this` 공유·메서드 호출 불가하지만 필드 대입은 가능. 상위 생성자가 무엇을 하든 필드가 이미 설정되므로 early 대입을 권장
- Module imports: `import module java.base;`로 54개 패키지 전체, transitive 모듈 포함. JShell 기본 동작
- Instance main methods: `void main()`, 인스턴스 메서드면 launcher가 무인자 생성자로 인스턴스 생성
- Compact source files: 클래스 선언 없이 최상위 main. 이름 없는 클래스라 생성자·extends 불가. 새 `IO` API, shebang 스크립트 지원

### 레코드 관련 차기 기능 [28:22]
- Derived record creation: `with { ... }` 블록에서 구성요소를 지역 변수처럼 바꾸고 새 인스턴스 생성. 사용처에서 변환을 결정
- 추상 레코드 상위 클래스: 공유 구성요소를 상위로 올리고 이름·타입 일치로 자동 super 호출
- 레코드 생성자가 필드를 모두 대입한 뒤 마지막에 암묵적 super 호출(무결성 강화, VM 최적화)
- 패턴 대입(선언문 좌변에 패턴), record pattern 안의 상수 패턴(숫자, 문자열, enum)

### Value class와 클래스 확장 [34:37]
- `value` 키워드: identity가 필요 없는 클래스. 필드 값이 같으면 구별 불가, `==`가 값 기준, monitor·동기화·변경 불가. 대신 JVM이 적극 최적화. 대부분의 레코드와 불변 클래스에 붙이길 권장
- 클래스·인터페이스 deconstructor: 이름 뒤에 구성요소 목록을 선언해 accessor를 약속하면 deconstruction 패턴, `with` 표현식, 패턴 대입 사용 가능
- Interface witnesses(이름 미정): Comparator 같은 behavior 타입의 정식 구현을 클래스가 공개. 연산자, 변환, 컬렉션 리터럴의 기반 primitive
- Null-checked 필드: null 저장 불가, 조기 초기화 필요, value 객체의 레이아웃 최적화에 유리. 이전에 논의된 `!` 문법과 같은 개념

### Primitive와 배열 개선 [41:53]
- value class 덕에 boxing 비용이 줄어 int↔Integer 경계를 완화: int 반환 메서드가 Integer 반환 메서드를 override, primitive에 메서드 호출(예: `isNaN`)
- `instanceof`와 패턴의 primitive 지원: 정보 손실 없는 변환이 가능한지 검사. JDK 26에서도 preview
- 선언적 배열 생성(람다로 원소 채우기), final 배열(원소 불변), non-null 배열

### 정리와 Q&A [45:04]
- 다섯 가지 원칙이 각 기능에 어떻게 드러나는지 복습. Valhalla·Amber 프로젝트 페이지 안내
- 하위 호환: 언어 기능은 백포트하지 않음. switch는 새 구문을 만들지 않고 확장했지만, pattern switch는 statement여도 exhaustive를 요구하는 식으로 더 나은 방향으로 유도

## 인상적인 포인트
- "If I were not able to write Java 17 code, record classes would be the thing that would motivate me": 17로 올릴 가장 큰 이유로 레코드를 꼽음
- 생성자를 "early(위로 올라가는) 단계와 late(내려오는) 단계"로 보는 관점: flexible constructor bodies로 필드를 super 전에 대입하는 것이 무결성 모범 사례
- interface witness가 연산자 오버로딩, 변환, 컬렉션 리터럴 같은 여러 기능의 공통 기반이 된다는 설명

## 실무 적용 포인트
- 17 이상이라면 데이터 모델에 record와 sealed 계층을 쓰고, switch 패턴으로 exhaustiveness 검사를 받는다
- 25에서는 생성자에서 필드를 `super()` 호출 전에 대입하는 습관을 들이고, `_`로 쓰지 않는 변수를 명시한다
- 스크립트성 코드나 교육용 코드는 compact source file, `void main`, `import module`, `IO`로 간결하게 쓴다
- 기능을 깊이 알고 싶으면 해당 JEP 문서를 먼저 읽는다
