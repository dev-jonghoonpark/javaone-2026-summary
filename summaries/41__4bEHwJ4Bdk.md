---
index: 41
id: _4bEHwJ4Bdk
title: "Native Interoperability with JDK 25 and the FFM API"
title_ko: "JDK 25와 FFM API로 하는 네이티브 상호운용"
speakers: ["Per-Ake Minborg (Oracle)"]
type: talk
category: tools
tags: ["FFM API", "Project Panama", "JEP 454", "MemorySegment", "Arena", "VarHandle", "jextract", "ONNX Runtime"]
tldr: "Per Minborg가 라이브 코딩으로 ByteBuffer와 JNI의 한계를 짚고, FFM API의 MemorySegment·Arena·MemoryLayout·VarHandle·Linker를 시연하며 jextract로 ONNX Runtime을 Java에서 바로 호출하는 방법까지 보여 준다."
---

## 한눈에 보기
Oracle 코어 라이브러리 low-level 팀 리드 Per Minborg의 세션으로, 슬라이드 없이 거의 전부 라이브 코딩으로 진행된다. Project Detroit와 Babylon의 기반인 Panama가 실제로 어떻게 동작하는지 보여 주는 것이 목표다. JDK 22에서 정식 기능이 되고 JDK 25 LTS에 포함된 FFM(Foreign Function & Memory) API는 ByteBuffer의 2GB 인덱스 한계, 비결정적 해제, 원자 연산 부재 같은 문제와 JNI의 shim 라이브러리 부담을 없앤다. 안전하고 결정적인 네이티브 메모리 관리와 100% Java로 하는 네이티브 함수 호출을 제공한다. 마지막으로 jextract로 바인딩을 자동 생성해 ONNX 모델로 감정 분석을 하는 데모를 보여 준다.

## 주요 내용
### 기존 방식의 문제: ByteBuffer와 JNI [03:08]
- C 구조체 `Point2D { double x; double y; }`를 예제로 쓴다. ByteBuffer로 다루면 relative(cursor)와 absolute 주소 지정이 섞인 가변 객체라 VM 최적화가 어렵다.
- `allocateDirect`로 잡은 네이티브 메모리는 GC가 해제 시점을 정하므로 결정적으로 해제할 수 없다. 인덱스가 int라 큰 데이터를 다루지 못하고, 오프셋을 하드코딩하기 때문에 레이아웃이 바뀌면 깨진다. 원자 연산도 없다.
- JNI로 `getpid` 하나를 부르려 해도 native 메서드 선언, 생성된 헤더 구현, 이름 mangling, 플랫폼 분기, 컴파일이 필요하고 shim 라이브러리를 함께 배포해야 한다. Per는 이를 "hell"이라고 부른다.

### MemorySegment와 Arena [09:27]
- MemorySegment는 연속된 64비트 메모리 영역을 모델링한다. heap, off-heap, mapped 메모리를 같은 추상화로 다루고 경계 검사를 기본 제공한다. 배열의 view도 만들 수 있다.
- `Arena.ofAuto()`는 GC가 정리하는 호환용 수명이다. `Arena.ofConfined()`는 try 블록을 벗어나면 할당된 모든 segment를 원자적으로 무효화하고 결정적으로 free한다. 닫힌 뒤 접근하면 "already closed" 예외가 난다.
- confined arena는 만든 스레드만 접근할 수 있다. 스레드 간 가시성 문제를 예외로 드러내고, 동시 close를 신경 쓸 필요가 없어 liveness 검사를 생략할 수 있다.

### MemoryLayout과 VarHandle [14:44]
- `structLayout(JAVA_DOUBLE.withName("x"), JAVA_DOUBLE.withName("y"))`처럼 C 구조체와 비슷하게 선언한다. value(carrier, endianness, alignment, name), sequence(배열), group(struct/union), padding, address 레이아웃이 있다.
- 레이아웃으로 할당하면 정렬이 자동으로 맞춰진다. `varHandle(PathElement.groupElement("x"))`로 받은 accessor는 오프셋을 알아서 계산하므로 필드 순서가 바뀌어도 안전하다.
- `MethodHandles.insertCoordinates` 같은 combinator로 base offset 0을 고정할 수 있다. VarHandle은 원자 연산, 메모리 배리어, 다양한 접근 모드를 제공한다.
- 정렬되지 않은 원자 연산은 항상 예외를 던진다. x86에서는 대개 운 좋게 동작하지만 캐시 라인에 걸치거나 Mac 같은 약한 메모리 모델 플랫폼에서는 깨진다. "fail early"가 낫다.

### Java다운 접근: interface mapper와 record mapper [23:10]
- segment를 감싸는 interface와 record 구현으로 getter/setter를 VarHandle에 위임하면 일반 Java 객체처럼 쓸 수 있다. arena가 닫히면 해당 객체 접근도 예외가 난다.
- record를 쓰는 이유: 현재 VM은 record와 hidden class의 final 필드만 신뢰한다(직렬화 때문에 일반 final은 아직 진짜 final이 아니다, "final means final" 작업 중). static final 루트부터 constant folding이 가능해진다.
- record mapper는 segment 내용을 record로 스냅샷해 읽고 쓴다. Per는 primitive 컴포넌트를 가진 임의의 record에 대해 이름·타입 매칭 mapper를 AI로 생성하는 "skill" 레시피를 저장소에 공개했다. JDK 내부에서도 프로토타입을 만들고 있다.

### 그 밖의 메모리 기능 [31:34]
- ByteBuffer view, 배열 변환, endianness 변환, `FileChannel.map`을 이용한 64비트 memory mapping(노트북에서 64TB sparse 파일까지 매핑)을 지원한다. mapped 메모리에서도 원자 연산이 된다.
- shared arena: 접근할 때마다 liveness를 검사하는 대신, close 시 handshake로 스레드를 멈추고 critical region에 있는 스레드에 비동기 예외를 던진다. 실행 중 비용은 없지만 스레드가 1만 개쯤이면 close 비용이 눈에 띈다. 개선 작업 중이다.
- 중첩 sequence layout으로 NumPy식 다차원 배열과 텐서를 다룬다. 인덱스를 지정하지 않은 VarHandle은 row·column 좌표를 추가로 받고, 차원별로 경계를 검사한다.
- slice, read-only view, 정렬과 mapped 여부 조회, `elements()` 스트림, copy/fill을 지원한다. `MemorySegment.NULL`은 크기가 0이라 주소 0을 역참조하는 실수를 막는다.

### Linker로 네이티브 함수 호출 [39:57]
- `Linker.nativeLinker()` → `defaultLookup().find("getpid")` → `FunctionDescriptor` → `downcallHandle`. ABI에 맞춘 레지스터와 스택 처리는 자동으로 된다. `canonicalLayouts()`로 `size_t` 같은 타입 크기도 조회할 수 있다.
- 가장 중요한 당부: MethodHandle은 반드시 `static final`로 선언해야 VM 최적화를 받는다. 수백만 번 호출하면 차이가 크다.
- 함수형 인터페이스와 method handle을 묶는 `link` 헬퍼를 만들고, 추상 메서드 시그니처를 리플렉션으로 분석해 descriptor를 자동으로 만들 수 있다(`IntSupplier`로 getpid, `strlen` 예제).

### jextract와 ONNX 데모, Q&A [45:21]
- jextract는 C 헤더를 분석해 위의 바인딩 코드를 자동 생성한다. jextract 저장소의 ONNX 예제는 약 200줄짜리 클래스 하나로 ONNX Runtime 추론을 수행한다. 작은 모델로 감정 분석 데모를 보였다.
- Q&A: Java Stream과 연동된다. upcall은 JNI보다 훨씬 빠르고 downcall은 비슷하거나 약간 빠르다(짧은 함수용 최적화 옵션, 재사용 allocator 지원). 자동 mapper 도구는 JDK에 들어갈지 서드파티가 될지 미정이다.

## 인상적인 포인트
- "Please declare your method handles static final": Per가 청중에게 꼭 가져가라고 한 한 가지다.
- 정렬되지 않은 원자 연산을 FFM은 항상 예외로 막는다. 99.5% 경우에만 우연히 동작하는 코드를 없애려는 설계다.
- 노트북에서 64TB sparse 파일을 64비트 연속 메모리로 매핑해 보였다.
- 슬라이드 대신 라이브 코딩을 청중 투표로 정했고, 세션 전체가 코드 데모로 진행되었다.

## 실무 적용 포인트
- 새 네이티브 연동은 JNI 대신 FFM API(JDK 22 정식, JDK 25 LTS)로 작성하고, jextract로 C 헤더 바인딩을 자동 생성한다.
- 네이티브 메모리는 `Arena.ofConfined()`와 try-with-resources로 수명을 명시해 결정적으로 해제한다. 여러 스레드에서 써야 할 때만 shared arena를 쓴다.
- 오프셋을 하드코딩하지 말고 MemoryLayout과 이름 기반 VarHandle로 접근한다. 래퍼는 record로 만들어 VM 신뢰 최적화를 받는다.
- downcall MethodHandle은 `static final` 상수로 두고, ONNX Runtime 같은 네이티브 AI 라이브러리를 Java에서 직접 호출하는 방안을 검토한다.
