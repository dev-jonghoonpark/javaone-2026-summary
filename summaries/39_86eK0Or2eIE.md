---
index: 39
id: 86eK0Or2eIE
title: "Java 26: Better Language, Better APIs, Better Runtime"
title_ko: "Java 26: 더 나은 언어, API, 런타임"
speakers: ["Nicolai Parlog (Oracle)"]
type: talk
category: language
tags: ["JDK 26", "JDK 25", "Primitive Patterns", "Lazy Constants", "HTTP/3", "Structured Concurrency", "Scoped Values", "JEP 500"]
tldr: "Java 22~25에서 추가된 언어·API·런타임 기능을 빠르게 훑은 뒤, JDK 26의 primitive patterns, lazy constants, HTTP/3, structured concurrency, final 필드 리플렉션 변경 제한(JEP 500)을 자세히 설명한다."
---

## 한눈에 보기
Oracle의 Java 개발자 애드버킷 Nicolai Parlog가 JDK 26 출시 당일에 진행한 발표다. 전반부는 Java 21에서 25로 올라가는 사람들을 위해 flexible constructor bodies, module import, compact source file, stream gatherers, FFM API, AOT 캐시, generational ZGC 등 Java 22~25의 변화를 빠르게 정리한다. 후반부는 JDK 26의 primitive patterns, lazy constants, HTTP Client의 HTTP/3 지원, structured concurrency를 자세히 다루고, 마지막에 final 필드 리플렉션 변경을 막는 JEP 500에 대비하라고 당부한다. 기능을 바로 실전에 쓰게 하기보다 무엇이 있는지 보여 주고 관련 발표와 영상으로 안내하는 데 목적이 있다.

## 주요 내용
### Java 22~25 언어 기능 [01:02]
- "Java 25는 LTS"라는 표현은 정확하지 않다. LTS는 벤더가 주는 것이므로 "Oracle JDK 25가 LTS"라고 해야 한다
- 21에서 25로의 업그레이드 걸림돌은 적고 대부분 니치하다(Unicode 업데이트 정도). 신뢰할 수 있는 테스트가 있다면 버전을 올리고 테스트가 통과하면 거의 문제없다
- Flexible constructor bodies: `super()` 호출 전에 문장 실행과 필드 할당 가능
- `_`로 쓰지 않는 변수나 패턴 표시(예: BiConsumer의 한쪽 인자)
- Module import: `import module java.sql;`처럼 모듈 API 전체를 가져온다. 내 코드가 모듈일 필요는 없다
- 간결한 main: `void main()`만으로 소스 파일 완성, `java Main.java`로 바로 실행. 새 `IO` 클래스로 입출력이 쉬워지고 compact source file은 `java.base` 모듈을 자동 import

### Java 22~25 API와 런타임 [05:11]
- Stream gatherers: `gather()`로 직접 만든 중간 연산을 스트림에 끼워 넣을 수 있다
- Scoped values: ThreadLocal과 비슷하지만 단방향이고 virtual thread에서 더 잘 확장된다
- FFM API: off-heap 메모리 관리와 네이티브 함수 호출. JNI를 대체
- Class-File API: ASM 등 바이트코드 라이브러리가 Java 버전에 묶이는 문제를 JDK 내장 API로 완화
- 여러 소스 파일과 JAR를 컴파일 없이 `java`로 바로 실행 가능
- AOT 캐시(Project Leyden): 트레이닝 런으로 시작 작업을 빌드 단계로 옮겨 Helidon, Micronaut 등에서 시작 시간이 약 50~65% 개선
- Compact object headers: 헤더 오버헤드가 약 1/3 줄지만 계산 비용이 늘 수 있어 명시적으로 켜야 한다. 경험을 OpenJDK에 공유 요청
- Generational ZGC: Netflix 블로그 사례처럼 pause가 크게 줄었고 25에서는 유일한 모드. G1 대신 ZGC도 고려할 만하다
- Virtual thread pinning: 25에서 `synchronized`(object monitor) 문제 해소, 26에서 class initialization pinning도 크게 감소
- 21에서 25로 SPECjbb 5~10%, Helidon 벤치마크는 초당 요청 70~75% 향상
- JFR에 cooperative sampling, method timing/tracing, CPU time profiling(실험적) 추가. Javadoc에 Markdown 지원
- 참고: dev.java, inside.java, openjdk.org/jeps/0, Java YouTube "Road to 25" 시리즈

### Primitive Patterns [17:46]
- 패턴 매칭 기본: 타입 패턴, record 해체, 중첩, `_`, guarded pattern, sealed 타입
- `instanceof`의 의미가 "Y의 인스턴스인가"에서 "이 패턴에 맞는가"로 바뀌면서 primitive에도 적용 가능
- `int x = 0; x instanceof byte b`는 값이 -128~127이면 true. 단순 범위 검사 대체
- 더 유용한 예: 16,777,217(float로 정확히 표현할 수 없는 가장 작은 int)처럼 정보 손실 없이 float로 변환할 수 있는지 검사
- `Boolean`을 switch로 null, true, false 세 경우로 처리
- 혁신적인 기능이라기보다 참조 타입에만 되던 것을 primitive에도 허용해 언어의 균형을 맞추는 작업

### Lazy Constants [25:03]
- 지연 초기화는 흔하지만 필드에 적용하면 구현이 어렵고, `final`을 쓸 수 없으며, JIT가 constant folding을 못 한다
- double-checked locking은 지역 변수 트릭 등 올바르게 쓰기 어렵고 항상 getter를 거쳐야 한다
- `private final LazyConstant<LoginService> login = LazyConstant.of(this::initialize)` 후 `login.get()`. JVM 내부 기능이라 재할당되지 않음을 보장해 constant folding 가능
- 동작: 초기화는 성공 기준 최대 1회, `equals`는 identity 비교, null 반환 시 예외, 순환 시 `IllegalStateException`, 실패 시 다음 `get()`에서 재시도, 취소·timeout 메커니즘 없음(무한 대기하면 모든 호출 스레드가 블록)
- `List.ofLazy(size, fn)`, `Map.ofLazy(keySet, fn)`, JDK 27에는 `Set.ofLazy` 예정. 불변이며, Collection 계약 때문에 `equals`는 값을 평가한다
- JDK 26에서 second preview

### HTTP Client의 HTTP/3 [35:21]
- JDK 11부터 있는 `HttpClient`에서 version을 `HTTP_3`로 지정 가능. enum 값 하나처럼 보이지만 QUIC 프로토콜 RFC 구현 등이 필요한 대규모 작업이었다
- HTTP/2는 TCP, HTTP/3는 UDP 위의 QUIC이라 기존 연결을 업그레이드할 수 없어 버전 선택 전략이 중요해진다
- 네 가지 전략: HTTP/2로 시작해 다음 요청부터 3, 2와 3 동시 시도 후 먼저 온 것 사용, 3으로 시작해 timeout 후 2로 하향, 3만 사용
- DNS 레코드로 지원 여부를 알 수 있지만 `InetAddress` API 확장이 필요해 아직 미지원. 필요하면 메일링 리스트에 사용 사례를 공유하라고 권장

### Structured Concurrency와 Scoped Values [38:30]
- executor와 future 기반의 비구조적 동시성은 코드 전반에 흩어져 스레드 관계, 오류 처리, 제어 흐름, thread dump 분석이 어렵다. goto와 구조적 프로그래밍의 관계에 비유(Martin Sústrik, Nathaniel J. Smith의 글)
- `try (var scope = StructuredTaskScope.open())`에서 `fork()`로 virtual thread 서브태스크 생성, `join()`으로 대기(실패 시 예외), 이후 `get()`은 블록하지 않음(join 전에 부르면 `IllegalStateException`)
- 부모-자식, 형제 관계가 명확해지고 thread dump에서 자식 스레드가 owner를 표시한다. 디버거 지원은 아직
- Java 25부터 결과·오류 정책을 `Joiner`로 지정(기본 제공 4종, 직접 구현 가능. JDK 26에 새 메서드 추가), 설정으로 scope 전체 timeout 지정 가능
- Scoped values는 scope 안의 모든 자식 스레드에서 자동으로 보인다. structured concurrency를 쓰면 ThreadLocal 대신 scoped values를 기본으로

### 제거된 기능과 JEP 500 [48:55]
- 제거된 기능 목록은 슬라이드로 대체
- final 필드를 리플렉션으로 변경하는 것은 성능과 정합성(integrity) 문제 때문에 제한된다. 계속 가능하지만 `--enable-final-field-mutation`으로 특정 모듈에 명시적으로 허용해야 한다(JEP 500)
- Java 25 사용자가 다음 LTS 버전을 기다리는 동안 이 부분이 바뀌므로 미리 대비할 것

## 인상적인 포인트
- "If you have a good test suite and you trust it, just bump your Java version" - 21에서 25로의 업그레이드는 생각보다 쉽다는 메시지
- 21에서 25로 올리기만 해도 Helidon 벤치마크에서 초당 요청이 70~75% 늘었다는 수치
- HTTP/3 지원은 enum 값 하나로 보이지만 JDK 역사상 손꼽히는 대형 PR이었다는 뒷이야기
- Lazy collection의 `equals` 사례로, 좋은 설계 원칙끼리도 서로 충돌할 수 있다는 설명

## 실무 적용 포인트
- 리플렉션으로 final 필드를 바꾸는 라이브러리를 쓰는지 점검하고, JEP 500에 맞춰 `--enable-final-field-mutation` 설정을 준비한다
- 지연 초기화를 double-checked locking으로 구현했다면 lazy constants(preview)로 대체를 검토한다. 실패하거나 멈출 수 있는 초기화 함수는 피한다
- 동시 하위 작업은 `StructuredTaskScope`로 묶고, 컨텍스트 전달은 ThreadLocal 대신 scoped values를 쓴다
- AOT 캐시, generational ZGC, compact object headers를 자신의 워크로드에서 측정해 본다
