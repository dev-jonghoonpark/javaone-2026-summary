---
index: 22
id: LN0XKkjugIk
title: "Paths to New Numeric Types On the Java Platform"
title_ko: "Java 플랫폼에 새로운 숫자 타입을 들이는 길"
speakers: ["Joe Darcy (Oracle)"]
type: talk
category: language
tags: ["Valhalla", "Value Classes", "Type Classes", "Operator Overloading", "Float16", "Numerics"]
tldr: "새 숫자 타입마다 primitive처럼 언어·VM·라이브러리 명세를 고칠 수는 없으므로, Valhalla의 value class와 type class 기반 연산자 오버로딩으로 플랫폼과 서드파티가 Float16, 복소수, unsigned int 같은 타입을 라이브러리로 정의할 수 있게 하는 방향을 탐구 중이다."
---

## 한눈에 보기
Java의 숫자 타입은 float·double 같은 primitive와 BigDecimal·BigInteger 정도로 오래 고정되어 있었지만, 과학 계산(복소수·선형대수), 교육, 그리고 더 작은 포맷(FP16, BF16, FP8)을 쓰는 머신러닝에서 새 타입 수요가 크다. Joe Darcy는 아직 개발 중이고 바뀔 수 있는 기능이라는 전제로, 새 primitive를 추가하는 방식은 명세 변경 범위와 bytecode 여유분 때문에 확장되지 않는다고 설명한다. 대안은 Guy Steele의 "Growing a Language"가 말한 generics, 경량 클래스(value class, JEP 401), 연산자 오버로딩의 조합이고, 연산자 오버로딩 수단으로 Haskell에서 온 type class를 검토하고 있다. Float16 incubating 타입 경험과 복소수 설계에서 생기는 수치적 고민까지 다룬다.

## 주요 내용
### 동기와 "타입이란, 숫자란" [00:00]
- 숫자 타입은 과학·공학 계산, 교육, ML/AI(더 작은 타입 선호)에 모두 중요
- 언어·VM·코어 라이브러리 중 어디서 지원할지 정하고, 서드파티도 자체 숫자 타입을 만들 수 있게 하는 것이 목표
- 타입은 값 집합과 연산 집합. reference 타입(String: identity 있음, 배열은 포인터 추적)과 primitive(int: identity 없음, dense 배열, 상수로 사용 가능)의 분리를 Valhalla의 "codes like a class, works like an int"로 메우려 함
- 컬렉션 프레임워크를 처음 보는 사람에게 ArrayList·HashMap부터 권하듯, 추상대수의 방대한 체계(군·환·체, 대수적 수, quaternion, surreal 등)도 정수(ring)와 실수(field)로 시작하면 된다는 비유. 전부 복제하지는 않되 그 풍부함을 참고

### 필요한 숫자 타입들 [16:46]
- primitive가 주는 것: 연산자, 리터럴, 컴파일 시 constant folding, auto-vectorization, dense 배열
- 후보: 복소수·허수, 벡터·행렬, quad 정밀도, 데이터베이스·금융용 decimal, ML용 Float16·BFloat16·19비트 포맷, IEEE가 표준화 중인 8비트 부동소수점(초안에 10개 이상), unsigned int, 유리수, quaternion
- Valhalla 저장소 `type-classes` 브랜치에 Float16 계열, unsigned int, overflow 시 예외를 던지는 exact int, 교재 수준 complex, 다항식 프로토타입이 있고 decimal·rational 등이 예정

### primitive 방식의 한계 [19:55]
- float/double처럼 지원하려면 JLS(리터럴, 변환, 타입 수에 따라 제곱으로 커지는 변환 표, 연산자), JVMS(class file, constant pool, verification), 라이브러리, 리플렉션, JNI, FFM, 직렬화까지 고쳐야 함
- javac는 `a + b`를 컴파일 에러, 타입별 add 명령, 또는 string concatenation(현재는 invokedynamic)으로 처리
- bytecode는 1바이트라 최대 256개 중 약 200개가 이미 쓰였고 여유는 약 50개. double 한 타입에만 명령이 약 20개 필요해 타입을 몇 개 이상 추가할 수 없음
- 그래서 명세를 한 번 고쳐서 플랫폼과 서드파티 모두에 새 숫자 타입을 열어주는 방식을 추구

### Type class와 연산자 오버로딩 [25:13]
- Guy Steele: 숫자 타입을 하나씩 다 넣을 수는 없으니 언어를 확장 가능하게 만들자. 필요한 것은 generics(JDK 5), value class(JEP 401), 연산자 오버로딩
- type class로 연산자를 클래스 메서드에 opt-in 매핑. 1차로 연산자와 타입 변환만 지원하고 리터럴과 constant folding은 이후 과제("glass 80% full")
- 연산자를 개별 오버로딩하지 않고 묶음 인터페이스로: `Numerical`(산술), `Orderable`(비교), `Integral`(정수 연산 포함), IEEE 스타일 부동소수점 인터페이스. 복소수는 순서가 없으므로 Numerical만
- witness 객체가 인터페이스를 구현하고 정적 메서드로 위임, 컴파일러에 witness를 등록. javap로 보면 `ldc`로 witness를 로드하고 `Numerical.add`를 호출하는 형태로 HotSpot이 최적화하기 쉬운 코드 생성
- 1차 설계는 동종 타입 연산(Foo op Foo → Foo)만 가정. 허수×허수가 실수가 되는 경우나 스칼라×행렬은 아직 이상적으로 표현 못 함

### Float16 경험 [32:34]
- JDK 24에서 Vector API incubator에 Float16 추가, JDK 25에서 여러 플랫폼 intrinsic 지원(Intel 협력)
- 데모: Valhalla 브랜치 JShell에서 Float16 값을 만들고 `/` 연산자와 정적 `divide`가 같은 결과를 내며, float보다 정밀도가 낮음을 확인
- 구현은 수천 줄 코드와 약 천 줄 테스트. "2p+2" 성질 덕분에 float로 변환해 계산 후 반올림하면 정확한 Float16 결과
- FMA는 이 성질이 통하지 않아 두 줄 코드에 긴 주석이 필요("a couple pounds of comments for an ounce of code"). 최단 문자열 출력을 지키는 binary-decimal 변환도 까다로움
- 라이브러리 개발자용으로 지수 범위까지 반올림하는 MathContext를 가진 BigBinary 같은 클래스 검토

### 설계 고민: Number, 부정 연산, 복소수 [39:56]
- `java.lang.Number`는 primitive 변환 메서드뿐이라 기반이 되기 어려움
- unsigned 타입의 negate를 0에서 빼기로 정의할지, 예외를 던질지, 별도 `UnsignedIntegral` 인터페이스로 뺄지: lumper vs splitter. 현재는 lumper 쪽
- 복소수: 직교/극좌표 표현, 정렬 순서를 부여할지, 켤레 연산자(`~`)를 둘지, 정밀도별 generic으로 할지, 무한대·NaN, branch cut
- 교재식 곱셈은 실수·허수부 각각 연산 3번이지만 소거·overflow 문제가 있음. FMA로 `a*d`의 반올림 오차를 복원하는 교환법칙 성립·고정밀 구현은 연산이 7~9번 필요해 정확도와 속도의 트레이드오프

### 요약과 Q&A [48:25]
- 다음 단계는 프로토타입 간 변환과 추가 프로토타입 작성
- value 타입이라 암묵적으로 final이며, 의미론은 기본적으로 플랫폼 독립(Math처럼 예외적으로 플랫폼별 결과 허용 가능)

## 인상적인 포인트
- bytecode 여유분이 약 50개인데 double 하나에 명령 20개가 든다는 계산: 새 primitive 추가 방식이 불가능한 이유를 수치로 보여줌
- "I must say no to all of them... make the language extensible"이라는 Guy Steele의 1998년 발언이 현재 Valhalla 방향의 영감
- Float16의 FMA 구현은 코드 두 줄에 주석이 대부분. 숫자 타입 구현의 어려움은 코드량이 아니라 수치 해석에 있다

## 실무 적용 포인트
- 현재 Float16은 JDK 24+ Vector API incubator 모듈로 써볼 수 있고, JDK 25부터는 하드웨어 intrinsic 지원
- 좁은 포맷을 직접 구현할 땐 정밀도가 2p+2 이상인 넓은 타입으로 변환해 계산 후 반올림하는 방식으로 시작하되, FMA와 문자열 변환은 별도로 검증한다
- 복소수 곱셈처럼 단순해 보이는 연산도 소거와 overflow를 고려해 정확도·성능 요구를 먼저 정한다
- Valhalla `type-classes` 브랜치 프로토타입을 시험해 피드백을 줄 수 있다
