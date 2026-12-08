---
index: 10
id: EMdxiVYyMtU
title: "OOP vs. Data-Oriented Programming: Which One to Choose?"
title_ko: "OOP와 데이터 지향 프로그래밍, 무엇을 택할까?"
speakers: ["Venkat Subramaniam (Agile Developer, Inc.)"]
type: talk
category: language
tags: ["OOP", "Data-Oriented Programming", "Pattern Matching", "Records", "Sealed Interfaces", "Unnamed Variables", "Design Principles"]
tldr: "서드파티 타입처럼 다형성이 맞지 않는 상황에서는 record, sealed interface, 패턴 매칭 switch를 쓰는 데이터 지향 프로그래밍이 더 단순하고 컴파일 타임 안전성까지 주므로, OOP와 DOP를 맥락에 따라 함께 쓰라는 발표."
---

## 한눈에 보기
Venkat Subramaniam은 OOP의 핵심을 확장성을 주는 다형성으로 보고 그 가치를 인정하면서도, 모든 도구에는 수확 체감 지점이 있다고 말한다. 수정할 수 없는 서드파티 클래스 계층에 감사(audit) 로직을 붙이는 예제에서 OOP 방식은 평행 클래스 계층, 리플렉션 팩토리, 런타임 오류라는 복잡성을 낳는다. 반면 패턴 매칭 switch에 record와 sealed interface를 더한 데이터 지향 프로그래밍(DOP)은 코드가 짧고 의도가 드러나며, 새 타입이 추가되면 컴파일 오류로 알려준다. 결론은 둘 중 하나를 고르는 것이 아니라 상황에 따라 둘 다 쓰고, 논쟁 대신 프로토타입으로 비교하라는 것이다.

## 주요 내용
### OOP의 힘: 다형성과 확장성 [00:00]
- OOP의 네 기둥 중 inheritance는 가장 약한 고리, polymorphism이 가장 중요하다고 강조
- `processOrder(CreditCard)`처럼 구체 타입에 묶인 코드는 OCP 위반이고 테스트도 어렵다
- `PaymentMethod` 인터페이스(`charge(amount)`)를 도입하고 CreditCard, PayPal이 구현하도록 해 DIP를 적용하면 확장 가능해진다. Spring 등의 DI도 같은 원리

### 다형성이 맞지 않는 경우: 서드파티 계층 [06:18]
- 수정 권한이 없는 서드파티 `Trade` 인터페이스와 `Buy`, `Sell` 구현
- 요구사항: Buy 수량이 5,000 초과, Sell 수량이 10,000 초과면 감사해야 한다
- AspectJ로 AOP를 써 봤지만 복잡성만 늘고 이득이 없었다는 경험담
- `TradeAudit` 인터페이스와 `BuyAudit`, `SellAudit`을 만들면 오버라이드 시그니처가 `Trade`여야 해서 결국 `instanceof` 검사와 예외가 필요해지고, 복사·붙여넣기로 DRY도 위반

### 리플렉션 팩토리와 평행 계층의 비용 [14:42]
- if/instanceof 체인 대신 `getClass().getSimpleName() + "Audit"`으로 `Class.forName`과 `getDeclaredConstructor().newInstance()`를 호출하는 팩토리, 그리고 줄줄이 붙는 예외 처리
- 결과적으로 서드파티 계층과 평행한 클래스 계층이 생긴다. Visitor/Command 패턴이라는 이름을 붙이면 나아 보일 뿐이라고 꼬집음
- 장점은 새 타입이 생겨도 기존 코드를 고치지 않는다는 OCP 준수. 단점은 Audit 클래스를 빠뜨리면 컴파일 오류가 아니라 런타임 오류(Jira 티켓)가 난다는 것, 그리고 높은 인지 부하

### 변경 비용이 달라진 시대의 설계 원칙 [24:12]
- 35년 전 C++로 3,000개 클래스(헤더 포함 6,000 파일)를 IDE 없이 vi/Emacs와 grep으로 고치던 시절에는 변경 비용이 컸다
- 지금은 IDE 리팩터링이 수천 파일을 순식간에 바꾸므로, 싼 변경을 피하려고 과도하게 설계하는 것은 재고해야 한다
- 원칙은 쓸모없지 않지만 맥락에 따라 적용해야 하며, 원칙을 따르다 괴물 같은 코드를 만든다면 가치가 없다

### 패턴 매칭 switch로 다시 쓰기 [28:30]
- 감사 클래스들을 모두 지우고 `switch (trade)`의 `case Buy buy when buy.quantity() > 5000` 같은 guarded pattern으로 작성
- 코드가 단순하고 눈앞에 드러나 설명이 필요 없다. 새 타입이 추가되면 이 코드를 고쳐야 하므로 OCP는 위반하지만 그 비용은 사소하다
- 핵심 질문은 "DRY를 어기고 OCP를 지킬 것인가, OCP를 어기고 DRY를 지킬 것인가"에 대한 비용 대비 효과

### record, 언네임드 변수, sealed로 개선 [35:53]
- 서드파티가 `Buy`, `Sell`을 `record(String ticker, ... quantity)`로 바꾸면 `case Buy(var ticker, var quantity)` 형태의 record 해체 패턴 사용 가능
- 쓰지 않는 컴포넌트는 `_`(unnamed variable)로 무시. 여러 번 반복해 쓸 수 있다
- `Trade`를 `sealed interface ... permits Buy, Sell`로 바꾸면 switch의 exhaustiveness가 보장되어 default가 불필요해진다
- default를 쓰지 말아야 하는 이유: 새 타입이 추가될 때 컴파일 오류가 나야 비즈니스에 요구사항을 물어볼 수 있다
- 중간 코드만 재컴파일되지 않은 경우를 위해 컴파일러가 바이트코드에 `MatchException`을 던지는 default를 자동으로 넣어 준다

### 결론: 둘 다 쓰되 지나치지 말 것 [44:20]
- OOP는 클래스 계층·추상화·다형성에, DOP는 받은 데이터의 특성에 따라 동작을 정하는 데 초점
- DOP 코드는 비즈니스와 소통하기 쉽고 변경 지점이 컴파일 오류로 드러난다
- "polymorphism is to OOP as pattern matching is to DOP". 상황별로 둘 다 쓰고 어느 쪽도 과하게 쓰지 말 것
- "best practice"라는 말을 싫어하며 맥락, 비용, 편의, 단순성이 중요하다고 강조

## 인상적인 포인트
- "I would rather get a compilation error than a Jira ticket" - 런타임 실패 대신 컴파일 타임 피드백을 얻는 것이 DOP의 핵심 이점
- 35년 경력 동안 Visitor 패턴을 의미 있게 쓰는 경우를 거의 보지 못했고, 대부분 단순한 코드로 리팩터링했다는 경험담
- sealed 계층에 대한 switch에서 default를 생략해도 컴파일러가 `MatchException`을 던지는 default를 바이트코드에 넣어 준다는 설명
- "A prototype is worth a million arguments" - 설계 논쟁 대신 두 방식을 나란히 프로토타이핑해 보라는 조언

## 실무 적용 포인트
- 수정할 수 없는 외부 타입에 동작을 추가해야 한다면 평행 계층이나 리플렉션 팩토리 대신 패턴 매칭 switch를 먼저 검토한다
- 직접 관리하는 데이터 타입은 record와 sealed interface로 정의해 exhaustive switch를 쓰고, 불필요한 default는 넣지 않는다
- 쓰지 않는 record 컴포넌트나 파라미터는 `ignore1`, `ignore2` 대신 `_`로 표시한다
- 설계 원칙을 적용할 때 오늘날 IDE 환경에서의 실제 변경 비용과 추가되는 복잡성을 비교해 판단한다
