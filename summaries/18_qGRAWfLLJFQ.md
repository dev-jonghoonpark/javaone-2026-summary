---
index: 18
id: qGRAWfLLJFQ
title: "Operator Overloading with Type Classes [AtA] Inside Java Podcast 68"
title_ko: "Type Class를 통한 연산자 오버로딩 [Ask the Architects] Inside Java Podcast 68"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Joe Darcy (Oracle, Project Valhalla committer)"]
type: podcast
category: language
tags: ["Project Valhalla", "Type Classes", "Operator Overloading", "Value Classes", "Numerics", "Floating Point"]
tldr: "Valhalla의 type class 탐색은 value class 기반 숫자 타입이 witness를 선언해 산술·비교 연산자를 묶음 단위로 쓰게 하는 제한적 연산자 오버로딩을 목표로 하며, 다음 과제는 자동 변환이다."
---

## 한눈에 보기
Inside Java Podcast "Ask the Architects" 편으로, Nicolai Parlog가 Valhalla committer이자 OpenJDK 호환성·스펙 리뷰 그룹 리드인 Joe Darcy와 숫자 타입 지원 확장을 이야기한다. 진행자는 value type 프리뷰가 JDK 메인라인에 병합되어 JDK 28 EA 빌드에서 쓸 수 있다고 소개한다. 핵심 주제는 Haskell에서 유래한 type class로, 임의 연산자 정의가 아니라 숫자 또는 숫자 같은 value class만 witness를 통해 연산자 묶음을 opt-in하는 "disciplined operator overloading"이다. 대화는 수학적 구조(group/ring/field), 부동소수점의 특성, witness 메커니즘과 성능, lumper vs splitter API 설계, 항등원 문제, 바이트코드 공간 한계까지 이어진다. 모든 내용은 탐색 단계이며 문법은 정해지지 않았다는 점이 반복해서 강조된다.

## 주요 내용
### 숫자란 무엇이고 primitive는 왜 특별한가 [01:04]
- 일상적으로는 더하고 빼고 곱하고 나눌 수 있는 것. 현재는 int, long, float, double과 BigInteger, BigDecimal(사용자 공간의 reference type, 일부 intrinsic 존재)
- 확장 목적: AI용 작은 숫자 타입과 과학 계산용 더 큰 타입 등. Valhalla의 목표인 primitive와 reference type 간 격차 해소를 활용
- primitive만의 능력: 리터럴, 연산자, 컴파일러 지원 변환, 상수 폴딩. type class는 우선 연산자와 변환을 지원하고 나머지는 이후 과제
- `a.add(b)` 방식은 장황할 뿐 아니라 int에서 BigInteger로 코드를 옮기거나 교과서 수식을 옮기기 어렵게 만듦

### Type class와 제한적 연산자 오버로딩 [05:10]
- `Numerical` 같은 인터페이스에 대해 클래스가 witness를 가지면 컴파일러가 해당 클래스에 연산자 사용을 허용
- `plus` 메서드 이름만으로 연산자를 연결하거나 임의 기호를 연산자로 정의하는 방식은 남용(사용자 두 명을 더하기 등) 위험이 커서 배제
- 정수형은 shift·bitwise 등 더 많은 연산자를 가지므로 "integer-like" 타입임을 표시하는 방법도 설계에 포함
- Brian Goetz가 언급한 미래처럼 JLS의 primitive 특수 규정을 라이브러리로 옮길 만큼 강력하게 만드는 것이 의도이나, 실제 int는 여전히 전용 VM 명령어로 컴파일되어야 함

### 수학적 구조와 부동소수점 [09:37]
- group, ring, field는 연산 성질에 따른 추상대수 개념. 교환법칙·분배법칙 같은 직관은 실수가 field이기 때문
- 설계는 이런 구조에서 영감을 받되 모두 재현하지는 않음. 행렬 곱셈처럼 교환법칙이 성립하지 않는 경우를 막지 않기 위해 연산자에 교환법칙을 강제하지 않음
- 부동소수점은 이산적이라 두 수 사이에 수가 없는 구간이 있고, 실수 연산 성질 대부분이 깨짐. 인접 수 간격이 ulp이며, 정확히 반올림되면 correctly rounded. `java.lang.Math`는 좀 더 느슨한 기준 허용
- strictfp는 JEP 306으로 항상 strict 의미론이 복원되어 이제 신경 쓸 필요 없음(Joe의 JVMLS 발표 참고)

### Type class 메커니즘과 성능 [16:35]
- 연산자를 쓰려면 value class여야 함(JEP 401의 identity 없는 값, scalarization). BigInteger는 final이 아니고 서브클래싱 가능해 참여 불가 → 별도의 임의 정밀도 정수 타입 필요
- 라이브러리 작성자 할 일: 연산을 static 메서드로 구현, witness 필드 선언. witness 객체가 `+` 등 연산자에 대응하는 메서드와 클래스 구현을 연결하는 어댑터 역할
- 단순 인터페이스 구현 대신 type class를 쓰는 이유: 변환(conversion)까지 같은 메커니즘으로 다룰 수 있음. 혼합 타입 오버로드를 잔뜩 만드는 대신, 연산자는 `foo op foo → foo`로 동종 타입만 허용하고 int/long에서의 무손실 변환을 witness로 자동 적용
- 프로토타입은 invokedynamic으로 코드를 생성해 HotSpot 최적화에 유리. 워밍업 후 연산자 오버헤드는 무시할 수준이고, 대부분 타입은 결국 int/long/float/double로 귀결

### 연산자 묶음, lumper와 splitter [26:07]
- 덧셈과 뺄셈이 역관계인지 언어가 강제할 방법은 사실상 없음(프로그램 증명 영역). 향후 group/ring/field 성질을 선언하는 marker interface 같은 아이디어만 있음
- 연산자는 묶음 단위: 산술(+, -, *, /, negate) 묶음, 순서 비교(<, <=, >, >=) 묶음. 일부만 지원하는 것은 불가
- 0으로 나누기의 ArithmeticException처럼 문서화된 예외는 허용해야 함
- unsigned 정수의 negate 문제: 별도 unsigned 인터페이스로 쪼갤지(splitter), negate가 UnsupportedOperationException을 던지게 할지(lumper). Collections 프레임워크의 가변/불변 논쟁과 유사
- monoid처럼 더 단순한 구조는 현재 범위 밖

### 항등원(neutral element) [33:28]
- 현재 설계는 "witness가 있으면 연산자 사용 가능"까지. 향후 의미론 제약을 opt-in하면 additive/multiplicative identity를 제공하는 메서드가 필요할 것
- 병렬 stream `reduce`에서 초기값이 항등원이 아니면 스레드 수만큼 중복 적용되는 문제를 예로, 사용자 정의 타입은 항등원을 알려 줄 수단이 필요

### 해결하려는 문제와 다음 단계 [35:54]
- 과학·공학 계산, 학생 교육(on-ramp), 더 작은 숫자 타입이 유리한 AI/ML 지원
- 바이트코드는 256개 중 약 200개가 이미 할당되었고 float·double이 각각 약 20개를 사용 → 새 primitive를 계속 추가하는 방식은 불가능. JLS 변환표 폭증 문제도 있음
- Valhalla 저장소의 별도 type classes 브랜치에서 숫자 타입 프로토타입과 연산자 기반 프로그래밍이 동작 중. 다음 주요 과제는 숫자 타입 간 변환

## 인상적인 포인트
- 부동소수점은 소셜 미디어 투표에서 거미보다 더 두렵고 싫은 대상으로 꼽혔다는 Joe Darcy의 일화
- BigInteger가 final이 아니라서 연산자 지원 대상이 될 수 없다는 점("Java's wrong default striking again")
- 바이트코드가 약 200/256 소진되어 half float 같은 새 primitive 추가조차 부담이라는 구체적 제약
- 임의 연산자 정의는 "언어 설계 공간에서 명백히 실패한 방식"이라는 진단과, 연산자를 숫자 타입 묶음으로 제한하려는 방향

## 실무 적용 포인트
- JDK 28 EA 빌드로 value class 프리뷰를 직접 시험해 보고, 향후 숫자 타입을 value class로 설계할 수 있는지 검토한다
- 직접 만드는 숫자형 클래스는 final(향후 value class)로 두어야 언어 기능 확장의 혜택을 받을 수 있다
- 병렬 stream `reduce`의 초기값은 반드시 해당 연산의 항등원으로 지정한다
- 부동소수점 연산은 순서에 따라 결과가 달라질 수 있음을 전제로 정확도 요구를 ulp 기준으로 검토한다
