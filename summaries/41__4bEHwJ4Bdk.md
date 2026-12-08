---
index: 41
id: _4bEHwJ4Bdk
title: "Native Interoperability with JDK 25 and the FFM API"
title_ko: "JDK 25와 FFM API로 하는 네이티브 상호운용"
speakers: ["Per-Ake Minborg (Oracle)"]
type: talk
category: runtime
tags: ["FFM API", "Project Panama", "JEP 454", "MemorySegment", "Arena", "VarHandle", "jextract", "ONNX Runtime"]
tldr: "Per Minborg가 라이브 코딩으로 ByteBuffer와 JNI의 한계를 짚은 뒤 FFM API의 MemorySegment·Arena·MemoryLayout·VarHandle·Linker를 하나씩 시연하고, interface/record 매퍼로 Java다운 접근을 만드는 법과 jextract로 ONNX Runtime을 호출하는 데모까지 보여 준다."
---

## 개요

발표자 Per Minborg는 Oracle에서 Java Core Library Low-Level 팀을 이끈다. 비교적 새로 생긴 팀으로 `java.lang.invoke`, method handle, var handle, Panama FFM, Babylon 같은 저수준 영역을 맡는다. 슬라이드의 원래 제목은 "Native and AI Interoperability with JDK 25 and the FFM API"인데, 본인은 모두가 AI 이야기만 하는 날이라 제목에 AI를 넣은 것을 후회한다며 "AI보다 Panama 이야기가 더 많을 것"이라고 기대치를 맞춘다. 같은 날 Project Detroit(외부 언어 런타임)와 Project Babylon(외부 프로그래밍 모델) 이야기가 많았는데, 이들이 모두 Panama(외부 라이브러리)에 기대고 있으면서도 정작 Panama가 어떻게 동작하는지는 다루지 않았다는 것이 이 발표의 출발점이다.

![Project Panama는 외부 라이브러리, Detroit는 외부 언어 런타임, Babylon은 외부 프로그래밍 모델을 위한 프로젝트라는 비유 슬라이드](../slides/41__4bEHwJ4Bdk/00m35s.jpg)

구성은 Foreign Memory API(선형 메모리 다루기), Foreign Function API(Java에서 네이티브 함수 직접 호출), jextract(C 헤더를 분석해 바인딩 자동 생성), 요약 순이다. 청중 투표로 "슬라이드웨어" 대신 "소프트웨어"를 골라 거의 전부 IntelliJ IDEA에서 라이브 코딩으로 진행했고, 예제 코드는 모두 `github.com/minborg/java-one-2026` 저장소에 있다.

결론은 FFM API가 안전하고 효율적인 평면 메모리(네이티브와 힙) 접근, 결정적 해제, 레이아웃 기반 구조적 접근, 100% Java로 하는 네이티브 함수 호출을 제공한다는 것이다. 이제 shim 라이브러리를 만들어 배포하는 JNI의 수고를 피할 수 있고, jextract가 그 위에서 바인딩 작성을 자동화한다. 발표자가 꼭 가져가라고 강조한 한 가지는 "downcall method handle은 반드시 `static final`로 선언하라"였다.

## FFM API가 왜 필요한가 [01:03]

![JEP 454: Foreign Function & Memory API. Release 22, Owner Maurizio Cimadamore, Component core-libs/java.lang.foreign](../slides/41__4bEHwJ4Bdk/01m30s.jpg)

FFM API는 JEP 454로 JDK 22에서 정식 기능이 되었다. 오너는 Maurizio Cimadamore이고 컴포넌트는 `core-libs/java.lang.foreign`이며, JEP 472(Prepare to Restrict the Use of JNI), JEP 442(세 번째 프리뷰)와 연관된다. JEP 요약에 따르면 이 API는 외부 함수(JVM 밖의 코드)를 효율적으로 호출하고 외부 메모리(JVM이 관리하지 않는 메모리)에 안전하게 접근해, Java 프로그램이 JNI의 취약함과 위험 없이 네이티브 라이브러리를 호출하고 네이티브 데이터를 처리하게 한다. 발표자 말로는 자신이 합류하기 전부터 여러 사람이 거의 10년 동안 작업해 온 결과물이다.

Effective Java(3판) Item 66은 "Use native methods judiciously", 즉 네이티브 메서드를 신중하게 쓰라고 말한다. 그러면서도 세상에는 Java로 옮길 일도 없고 옮겨서도 안 되는 네이티브 라이브러리가 많다. 문제는 이것들과 어떻게 잘 상호작용하느냐다.

![Why Does Java need the FFM API? 성능이 중요한 워크로드, 플랫폼 통합, 성숙한 C/C++ 생태계 재사용](../slides/41__4bEHwJ4Bdk/02m05s.jpg)

Java가 여전히 네이티브 라이브러리(C/C++/OS API)와 통합해야 하는 이유는 세 가지다.

- 성능이 중요한 워크로드: Machine Learning / AI, Crypto, Compression
- 플랫폼 통합: `io_uring`, `epoll`, Windows API
- 성숙한 C/C++ 생태계 재사용: OpenSSL, ONNX Runtime, SQLite

## 기존 방식의 문제 1: ByteBuffer로 메모리 다루기 [03:08]

모든 예제는 같은 C 구조체에서 출발한다.

```c
struct Point2d {
    double x;
    double y;
} point = {3.0, 4.0};
```

FFM 이전에 메모리를 다루는 가장 "공인된" 방법은 `ByteBuffer`였다. 16바이트를 할당하고, `double`이 8바이트라는 것을 알고 있으니 인덱스 0과 8에 절대 주소로 값을 쓴다.

```java
// Heap buffer backed by a byte array on heap
// The address can't be retained by native code
ByteBuffer heapPoint = ByteBuffer.allocate(2 * 8);
heapPoint.putDouble(0, 3.0);
heapPoint.putDouble(8, 4.0);

IO.println(Util.toPoint2dString(heapPoint));

// Native buffer backed by malloc:ed memory
ByteBuffer nativePoint = ByteBuffer.allocateDirect(2 * 8);
nativePoint.putDouble(0, 3.0);
nativePoint.putDouble(8, 4.0);

IO.println(Util.toPoint2dString(nativePoint));

// Unsafe ...
```

`allocateDirect`로 네이티브 메모리도 같은 방식으로 할당할 수 있다. 버퍼 내용을 덤프하는 유틸리티로 출력하면 두 결과 모두 `[3.0, 4.0]`이고 바이트 내용도 같다. 다만 하나는 힙(H), 하나는 네이티브(N) 메모리에 있다.

```text
[3.0, 4.0] - 40 08 00 00 00 00 00 00 40 10 00 00 00 00 00 00 (H)
[3.0, 4.0] - 40 08 00 00 00 00 00 00 40 10 00 00 00 00 00 00 (N)
```

`Unsafe`나 배열로도 할 수 있지만 발표자는 "더 이상 Unsafe는 언급하고 싶지도 않다"며 넘어간다. 코드 주석으로 정리한 ByteBuffer의 문제는 다음과 같다 [04:11].

- relative(cursor) 주소 지정과 absolute 주소 지정이 섞여 있다. 그래서 버퍼는 불변 객체가 아니고, 이것이 VM의 최적화를 막는다.
- 네이티브 메모리를 결정적으로 해제할 수 없다. `allocateDirect`는 네이티브 메모리를 품은 `ByteBuffer` 객체를 주는데, 언제 `free`가 호출될지는 GC가 정하며 개발자는 통제하지 못한다.
- 점이 수십억 개라면? 인덱스가 `int`다. 90년대에는 괜찮았지만 지금은 아니다.
- 점의 레이아웃이 바뀌면? 크기 16, x는 오프셋 0, y는 오프셋 8이라고 하드코딩했다. 색상이나 세 번째 좌표를 추가하면 이 상수를 가정한 수천 줄의 코드가 엉망이 된다.
- CAS 같은 원자 연산을 어떻게 하나? 버퍼에는 원자 연산이 없다.
- 네이티브 메모리가 다른 네이티브 메모리와 관련되어 있다면(use-after-free, 누수)? 예를 들어 연결 리스트라면 모든 노드가 동시에 살아 있고 동시에 스코프를 벗어난다는 것을 어떻게 보장할까. 결정적 해제를 원한다면 매우 까다롭다.
- 운영체제 같은 무언가가 우리 네이티브 메모리에 대한 참조를 들고 있다면(liveness)?

## 기존 방식의 문제 2: JNI로 함수 호출하기 [07:22]

FFM 이전에는 JNI와, JNI 위에 만든 도구들, 몇몇 서드파티 도구밖에 없었다. 예제는 자기 PID를 출력하고 끝나는 C 프로그램(`piddemo.c`)이다. 이것을 Java에서 부르려면 할 일이 많다. `native` 메서드를 선언하면 뼈대 `.h` 파일이 생기고, 그것을 구현해야 한다. 구현 코드는 이름이 mangling되고, 추가 파라미터가 붙고, 어느 플랫폼인지 검사해 분기해야 하는 등 복잡하다. 그다음 컴파일해야 하는데, 발표자는 "다시는 할 일이 없기를 바라서" 자세히 설명하지 않는다. 화면에 보인 코드는 다음과 같다.

```java
// FunctionLimitations.java
private static native long getPid();
// A .h file is generated
// Java_org_minborg_java_one_2026_problem_getPid()

/*
gcc -fPIC -I"$JAVA_HOME/include" -I"$JAVA_HOME/include/darwin" \
    -shared -o libpiddemo.dylib piddemo.c
*/

static {
    // Loads libpiddemo.so (Linux) or piddemo.dll (Windows). Mac differs depending on platform
    System.loadLibrary("piddemo");
}

void main() {
    long pid = getPid();
    IO.println("Current Process ID from JNI: " + pid);
    IO.println("Current Process ID from Java (ProcessHandle): " + ProcessHandle.current().pid());

    // The C function name must match the JNI-mangled name
    // The shim lib has to be shipped along with your application
    // Ensure your native library is found via -Djava.library.path=. or placed in a standard libr...
    // Imagine having 1,000 native methods in 100 classes ...
}
```

```c
// piddemo.c
#include <jni.h>
#if defined(_WIN32)
  #include <windows.h>
#else
  #include <unistd.h>
#endif

// Signature must match: (no args) -> long
JNIEXPORT jlong JNICALL Java_org_minborg_java_one_2026_problem_getPid(JNIEnv *env, jclass clazz) {
#if defined(_WIN32)
    return (jlong) GetCurrentProcessId();
#else
    return (jlong) getpid();
#endif
}
```

가장 나쁜 부분은 따로 있다. 이렇게 만든 shim 라이브러리를 애플리케이션과 함께 배포해야 한다. 발표자 노트북에는 툴체인이 없어서 실행조차 못 했다. AI 라이브러리를 유지보수하며 수천 개의 메서드를 불러야 하는 상황이라면 시간이 갈수록 발목을 잡힌다. 발표자는 여기까지를 "hell"이라 부르고, 이제 "heaven"으로 넘어간다.

## MemorySegment: 64비트 연속 메모리의 단일 추상화 [09:27]

MemorySegment는 64비트 크기의 연속 메모리 영역을 모델링한다. 힙 메모리와 off-heap 메모리를 같은 추상화로 다루고, 파일을 매핑한 메모리도 모델링할 수 있다. 배열에서 시작해 그 배열의 view인 segment를 만들 수도 있다.

```java
// A MemorySegment models a 64-bit continuous region of memory (heap or native): "flat memory"
// View, automatic scope, backing array kept alive
MemorySegment heapPoint = MemorySegment.ofArray(new double[]{3.0d, 4.0d});
IO.println("heapPoint = " + heapPoint);
IO.println(Util.toPoint2dString(heapPoint));

MemorySegment nativePoint = Arena.ofAuto().allocate(8L * 2L);
// No liveness check needed
nativePoint.set(JAVA_DOUBLE, 0L, 3.0d);
nativePoint.set(JAVA_DOUBLE, 8L, 4.0d);
IO.println("nativePoint = " + nativePoint);
IO.println(Util.toPoint2dString(nativePoint));

// No out-of-bounds access !
nativePoint.set(JAVA_DOUBLE, 16L, 5.0d);
```

![MemorySegment 실행 결과: heap segment(heapBase는 배열 참조, address 0x0, byteSize 16)와 native segment(실제 프로세스 주소), 경계 밖 접근 시 IndexOutOfBoundsException](../slides/41__4bEHwJ4Bdk/10m45s.jpg)

실행 결과를 보면 힙 segment는 `MemorySegment{ kind: heap, heapBase: [D@404b9385, address: 0x0, byteSize: 16 }`이다. 모든 힙 segment는 바탕이 되는 객체를 가지므로 `heapBase`는 그 배열에 대한 참조이고, `address: 0x0`은 배열 안에서의 상대 위치가 0이라는 뜻이다. 네이티브 segment는 `kind: native, address: 0x88d409430, byteSize: 16`처럼 실제 프로세스 주소를 가진다. 두 segment는 거의 같은 방식으로 다룬다. 경계 검사도 기본으로 따라오므로, 모델링한 영역 밖인 오프셋 16에 쓰려 하자 `IndexOutOfBoundsException: Out of bound access on segment ...`이 났다. `Unsafe`보다 확실히 낫다.

## Arena: 수명과 결정적 해제 [11:35]

앞 예제의 `Arena.ofAuto()`는 호환성을 위한 수명이다. 신경 쓸 필요 없이 GC가 정리해 주지만, 그만큼 결정적 해제 측면에서는 원점으로 돌아간다. 본론은 arena다. arena는 수명(lifecycle)을 모델링한다. 한 arena에서 할당한 모든 segment는 그 블록 안에서만 존재하고, 블록을 벗어나면 할당된 모든 segment가 원자적으로 무효화된다.

```java
// Arena -> Memory Segment Lifecycles
try (var arena = Arena.ofConfined()) {
    MemorySegment point = arena.allocateFrom(JAVA_DOUBLE, 3.0d, 4.0d);
    IO.println(Util.toPoint2dString(point));
} // The arena is atomically closed (AutoClosable) and native memory is freed
```

이것이 결정적 free를 준다. 블록을 빠져나가면 `malloc`한 모든 것이 `free`된다. 예외가 나도 마찬가지다. 물론 프로세스가 크래시하면 아무도 모른다.

### Use-after-free 방지 [12:37]

이번에는 point를 블록 밖으로 유출해 본다.

```java
MemorySegment point;
try (var arena = Arena.ofConfined()) {
    point = arena.allocateFrom(JAVA_DOUBLE, 3.0d, 4.0d);
    IO.println(Util.toPoint2dString(point));
} // The arena is implicitly closed

// No use-after-free access
point.get(JAVA_DOUBLE, 0L);
```

실행하면 `java.lang.IllegalStateException: Already closed`가 난다. 닫힌 뒤에는 segment에 접근할 수 없으며, 이는 무결성 측면에서 중요하다.

### 스레드 confinement [13:39]

`Arena.ofConfined()`로 만든 confined arena는 그 arena를 만든 스레드만 쓸 수 있다. 다른 스레드에서 segment를 다루려 하면 오류가 난다.

```java
try (var arena = Arena.ofConfined()) {
    MemorySegment point = arena.allocateFrom(JAVA_DOUBLE, 3.0d, 4.0d);
    IO.println(Util.toPoint2dString(point));

    // Thread confinement (Optional)
    // Protects against subtle ordering and visibility bugs
    CompletableFuture.runAsync(() -> IO.println(Util.toPoint2dString(point)))
            .join();
}
```

이것이 왜 중요한지 발표자는 두 가지 이유를 든다. 첫째, 스레드 사이에서 메모리 업데이트를 주고받을 때는 순서와 가시성 문제를 조심해야 한다. confined arena에서는 그런 코너 케이스가 생기면 잠재적 오류를 조용히 받아들이는 대신 예외가 던져진다. 둘째, 수명 강제가 단순해진다. arena를 공유하면 다른 스레드가 어떤 이유로 arena를 닫을 수 있으니 매번 liveness 검사를 해야 한다. confined arena에서는 같은 스레드가 사용과 닫기를 동시에 할 수 없으므로 그런 검사가 필요 없다. 최적화와 무결성 양쪽의 문제인 셈이다. 실행 결과는 `java.lang.WrongThreadException: Attempted access outside owning thread`였다. 발표자는 앞으로 이 메시지에 어떤 스레드가 소유자인지도 표시하도록 개선하고 싶다고 덧붙였다.

## MemoryLayout: C 구조체 선언과 닮은 레이아웃 [14:44]

레이아웃은 C의 struct 선언과 아주 비슷하다.

```java
static final MemoryLayout POINT = MemoryLayout.structLayout(
        JAVA_DOUBLE.withName("x"),
        JAVA_DOUBLE.withName("y")
);
```

C 구조체와 대응 관계가 높지만, 이것이 C 구조체 자체는 아니다. C와 우연히 매우 비슷할 뿐 다른 언어의 구조체도 기술할 수 있고 C에 묶여 있지 않다.

`JAVA_DOUBLE`은 value layout이다. value layout에는 carrier(여기서는 `double`), endianness, alignment, 선택적인 이름이 있다. 기본 Java double은 발표자 머신에서 little endian인데, 네트워크로 보낼 때는 보통 network order인 big endian을 쓴다. 정렬 요구가 있는 이유는 뒤에서 다룬다. 레이아웃 종류는 다음과 같다.

- `SequenceLayout`: 배열을 모델링
- `GroupLayout`: `StructLayout` 또는 `UnionLayout`
- `PaddingLayout`
- `ValueLayout`: `OfBoolean`, `OfByte`, `OfChar`, `OfShort`, `OfInt`, `OfLong`, `OfFloat`, `OfDouble`, 그리고 `AddressLayout`(추가 target layout을 가질 수 있다)

`AddressLayout`은 포인터를 모델링한다. 연결 리스트처럼 포인터의 포인터의 포인터가 있는 구조에서 주소가 가리키는 대상은 또 다른 memory segment다.

```java
IO.println("POINT = " + POINT);

try (var arena = Arena.ofConfined()) {
    // Layout size and layout alignment are considered
    MemorySegment point = arena.allocate(POINT);
    IO.println(Util.toPoint2dString(point));
}
```

레이아웃으로 할당하면 크기뿐 아니라 정렬도 레이아웃을 따른다. 구조체의 정렬은 첫 번째 구성 요소에서 물려받는다. double이 8바이트 경계에 정렬되어야 하므로 point 레이아웃 자체도 정렬되어야 요소의 요구를 만족한다. 이 모든 것이 자동으로 처리되므로 할당이 반환되면 정렬 제약이 지켜졌다고 믿으면 된다. 출력은 `POINT = [d8(x)d8(y)]`다. 대괄호는 struct 또는 union, `d`는 double, `8`은 정렬, 괄호 안은 이름이다. 즉 little endian이며 8바이트 정렬된 x와, 자연 정렬 8로 정렬된 y다. 아무것도 쓰지 않았으니 값은 `[0.0, 0.0]`이다.

## VarHandle: 레이아웃을 아는 접근자 [18:57]

var handle은 접근자(accessor)로 생각하면 된다. 다룰 memory segment와 오프셋을 인자로 받아 값을 읽고 쓴다. segment를 첫 번째 인자로 "옆에서" 넘겨주는 getter/setter라고 보면 된다.

```java
// VarHandle[varType=double, coord=[MemorySegment, long]]
// Need to be static final in order to be performant
static final VarHandle X_HANDLE = POINT.varHandle(PathElement.groupElement("x"));
static final VarHandle Y_HANDLE = POINT.varHandle(PathElement.groupElement("y"));
...
try (var arena = Arena.ofConfined()) {
    MemorySegment point = arena.allocate(POINT);
    X_HANDLE.set(point, 0L, 3.0d);
    Y_HANDLE.set(point, 0L, 4.0d); // No index/position for Y !!!
    IO.println(Util.toPoint2dString(point));

    // Var handle under the hood
    point.get(JAVA_DOUBLE, 0);

    // Method and VarHandle combinators
    VarHandle specializedXHandle = MethodHandles.insertCoordinates(X_HANDLE, 1, 0L);
    IO.println("specializedXHandle = " + specializedXHandle);
    specializedXHandle.set(point, 6.0);
    IO.println(Util.toPoint2dString(point));   // [6.0, 4.0]

    // No non-aligned access !
    JAVA_DOUBLE.varHandle().compareAndSet(point, /* offset */ 1L, 0.0d, 3.0d);
}
```

레이아웃에 이름이 `x`인 group element의 var handle과 이름이 `y`인 것을 각각 요청한다. y 핸들은 y가 x보다 8바이트 뒤에 있다는 것을 이미 안다. 그래서 두 핸들 모두 base offset으로 `0L`을 넘긴다. 내부 오프셋은 x가 0, y가 8이지만 신경 쓸 필요가 없다. 필드 순서를 바꾸거나 필드를 추가해도 자동으로 처리된다. 사실 segment의 `get` 연산도 내부적으로 var handle로 구현되어 있다. var handle은 매우 효율적이고 VM이 최적화할 수 있기 때문이다.

var handle에는 combinator도 있다. 첫 좌표(오프셋)에 항상 0을 넣는다면 위 코드의 `MethodHandles.insertCoordinates(X_HANDLE, 1, 0L)`처럼 그것을 한 번에 고정해 좌표가 하나 적은 핸들을 만들 수 있다. 이 핸들로 x에 6.0을 쓰자 점은 `[6.0, 4.0]`이 되었다.

원자 연산과 메모리 배리어도 여기서 해결된다. var handle의 접근자는 get/set보다 훨씬 풍부하다. IDE 자동 완성 목록을 열어 보면 서로 다른 메모리 의미로 접근하는 메서드와 원자적 비트 연산 같은 수많은 연산이 있어, 이를 골라 성능을 최적화할 수 있다. 실행 결과에서 X/Y 핸들은 `VarHandle[varType=double, coord=[interface java.lang.foreign.MemorySegment, long]]`처럼 segment와 long(base offset) 두 좌표를 받고, 특수화한 핸들은 `coord=[interface java.lang.foreign.MemorySegment]` 하나만 받는다.

### 정렬되지 않은 원자 연산은 항상 실패한다 [22:06]

마지막 예제는 일부러 오프셋 1로 원자 연산을 시도한다. 결과는 `IllegalArgumentException: Target offset 1 is incompatible with alignment constraint 8 (of d8) for segment ...`(`compareAndSet` 경로)이다. 정렬되지 않은 상태에서 원자 연산을 하면 결과가 명세되지 않는다. x86에서는 대체로 운이 좋지만, 접근이 두 캐시 라인에 걸치면 운이 다한다. Mac 같은 약한 메모리 모델 플랫폼에서는 실패하는 경우가 더 많다. 99.5%의 경우에는 그럭저럭 돌다가 갑자기 안 되는 것보다 일찍 실패하는 편이 낫다. FFM API에서는 정렬되지 않은 원자 연산을 하면 항상 오류가 난다.

## Interface mapper: segment 위에 Java 인터페이스 입히기 [23:10]

var handle 대신 객체와 인터페이스 같은 평범한 Java 구조로 다루고 싶다면 어떻게 할까. 생각보다 간단하다. segment를 품고 그 위의 연산을 인터페이스로 매끄럽게 제공하는 "interface mapper"를 만든다.

```java
interface HasSegment { MemorySegment segment(); }

interface Point extends HasSegment {
    MemoryLayout LAYOUT = MemoryLayout.structLayout(
            JAVA_DOUBLE.withName("x"),
            JAVA_DOUBLE.withName("y")
    );

    double x();
    double y();
    void x(double x);
    void y(double y);

    static Point of(MemorySegment segment) { return new PointImpl(segment); }
    static Point of(Arena arena) {
        return of(arena.allocate(LAYOUT));
    }
}

// Can be automatically generated via classfile or method combinators
record PointImpl(@Override MemorySegment segment) implements Point {

    static final VarHandle X = LAYOUT.varHandle(PathElement.groupElement("x"));
    static final VarHandle Y = LAYOUT.varHandle(PathElement.groupElement("y"));

    @Override public double x() { return (double) X.get(segment, 0L); }
    @Override public double y() { return (double) Y.get(segment, 0L); }
    @Override public void x(double x) { X.set(segment, 0L, x); }
    @Override public void y(double y) { Y.set(segment, 0L, y); }

    @Override public String toString() { return "[" + x() + ", " + y() + "]"; }
    @Override public int hashCode() { return Objects.hash(x(), y()); }
    @Override public boolean equals(Object o) {
        return o instanceof Point other && x() == other.x() && y() == other.y();
    }
}
```

`of(MemorySegment)`는 기존 segment에 이 클래스를 "외투"처럼 입히고, `of(Arena)`는 arena만 있을 때 point 크기에 딱 맞는 메모리를 할당해 주는 편의 메서드다. 구현에는 두 가지 요령이 있다.

- record를 쓴다. record는 VM에서 몇 가지 최적화를 열어 준다. 곧 모든 클래스에서 가능해질 예정이지만 현재는 hidden class와 record만 VM의 이런 "신뢰"를 받는다(이유는 Q&A에서 설명).
- record 컴포넌트 이름을 `HasSegment`가 요구하는 getter 이름인 `segment`로 짓고 `@Override`를 붙인다. 그러면 인터페이스 구현이 공짜로 생긴다.

나머지는 접근자에 위임하는 거의 기계적인 코드와 표준적인 `toString`/`hashCode`/`equals`다. 사용은 다음과 같다.

```java
try (var arena = Arena.ofConfined()) {
    Point point = Point.of(arena);
    point.x(3.0d);
    point.y(4.0d);
    IO.println(point.toString()); // [3.0, 4.0]
    IO.println(Util.toPoint2dString(point.segment()));
}

Point point;
try (var arena = Arena.ofConfined()) {
    point = Point.of(arena);
}
// `point` is closed!
IO.println(Util.toPoint2dString(point.segment()));
```

이제 var handle은 보이지 않는다. point는 바탕에 segment를 가지므로 arena가 닫힌 뒤 접근하면 앞에서와 같이 `IllegalStateException: Already closed`가 난다.

## Record mapper: 메모리의 스냅샷 읽기와 쓰기 [27:23]

interface mapper는 segment를 계속 쥐고 있어야 한다. segment에서 값만 꺼내고 그 뒤로는 segment를 신경 쓰고 싶지 않을 수도 있다. 그럴 때 record mapper를 쓴다. int나 double을 읽는 것과 같지만 자기만의 타입으로 읽는다는 차이가 있다.

```java
record Point(double x, double y) { }

// Can be automatically generated given a record class and a memory layout
static final class PointMapper implements Function<MemorySegment, Point> {

    static final VarHandle X = POINT.varHandle(PathElement.groupElement("x"));
    static final VarHandle Y = POINT.varHandle(PathElement.groupElement("y"));

    @Override
    public Point apply(MemorySegment segment) {
        return new Point((double) X.get(segment, 0), (double) Y.get(segment, 0));
    }
}

private static final BiConsumer<MemorySegment, Point> POINT_REVERSED_MAPPER = new ReversedP...;
```

mapper는 segment에서 스냅샷을 떠 새 record를 만들고 그 뒤로는 segment를 건드리지 않는다. 반대 방향의 `BiConsumer<MemorySegment, Point>`는 사실상 setter다. 이렇게 하면 기본 제공되는 primitive 타입 접근보다 강력한 getter/setter를 만들 수 있다. 발표자에 따르면 내부적으로 이 기능의 프로토타입을 만들고 있으며 향후 JDK에 들어갈지 지켜볼 일이다.

```java
try (var arena = Arena.ofConfined()) {
    MemorySegment segment = arena.allocateFrom(JAVA_DOUBLE, 3.0d, 4.0d);
    IO.println(Util.toPoint2dString(segment));

    // Getter: Detached immutable Snapshot
    Point point = POINT_MAPPER.apply(segment);
    IO.println("point = " + point);

    Point newPoint = new Point(point.x() + 1, point.y() + 1);
    IO.println("newPoint = " + newPoint);
    ...
}
```

실행 결과는 `point = Point[x=3.0, y=4.0]`, `newPoint = Point[x=4.0, y=5.0]`이고, 새 point를 segment에 쓰자 내용이 `[4.0, 5.0]`으로 바뀌었다. 원래 점이 대각선으로 한 칸 옮겨진 것이다.

### AI로 범용 record mapper 만들기 [28:26]

발표자는 이런 래퍼가 작성하기 쉽다고 주장하며, 그 증거로 AI에게 맡겨도 만들 수 있다는 점을 든다. 다만 point 하나가 아니라 primitive 컴포넌트를 가진 임의의 record 타입에 대한 mapper를 요구했다. 저장소의 `skills/SIMPLE-RECORD-MAPPER.MD`에 요구 사항을 적어 두었고, 이것을 잘라 원하는 채팅 도구에 붙여 넣으면 해당 클래스들이 생성될 것이라고 한다. 화면에 보인 요구 사항의 요지는 다음과 같다.

- JDK 22 이상과 FFM API(`java.lang.foreign`)를 쓰는 Java 코드다. 사용자 정의 `record` 클래스(`R extends java.lang.Record`)가 있고, 그 컴포넌트는 primitive 타입만 가진다. `java.lang.foreign.StructLayout`이 있고, 레이아웃은 `ValueLayout` 멤버로만 구성된다.
- 목표는 record 클래스와 레이아웃을 받아 `MemorySegment`에서 record를 구체화하는 record mapper(record getter)를 만드는 것이다. 생성 메서드는 record 클래스 파라미터가 실제로 `Record`를 상속하며 `Record` 자체가 아닌지 검사한다.
- mapper는 `MemorySegment segment`와 `long offset`을 입력 파라미터로 받는다. 오프셋은 segment에서 매핑을 시작할 위치(대개 0)다. mapper는 `R`의 새 record 인스턴스를 반환한다.
- record 컴포넌트와 레이아웃의 이름·타입이 일치해야 하며 아니면 `IllegalArgumentException`을 던진다. record 자체는 건드리지 않고, null 검사와 범위 검사 같은 입력 검증을 하며, 구현 클래스는 성능을 위해 `record` 클래스로 만든다.
- 짝이 되는 "record setter"도 만든다. `MemorySegment segment`, `long offset`, `R` 인스턴스를 받아 segment에 값을 설정하며 반환값은 없다(`void`).
- getter와 setter 메서드는 JavaDoc으로 문서화한다.

```java
public interface RecordSetter<R extends Record> {
    void set(MemorySegment segment, long offset, R value);
}

public record Point(double x, double y) {}

public static final StructLayout LAYOUT = MemoryLayout.structLayout(
        JAVA_DOUBLE.withName("x"),
        JAVA_DOUBLE.withName("y")
);

public static final RecordGetter<Point> POINT_GETTER = createGetter(Point.class, LAYOUT);
public static final RecordSetter<Point> POINT_SETTER = createSetter(Point.class, LAYOUT);
```

record 클래스와 레이아웃만 주면 이름으로 짝을 맞춘다. 레이아웃의 이름 `x`와 record 컴포넌트 `x`, 타입 `double`이 일치한다. 그래서 record나 레이아웃 쪽에서 순서를 바꿔도 여전히 동작한다. 레이아웃 순서를 바꾸면 segment 안에 놓이는 순서만 달라진다. 실행 결과는 `before setter: [0.0, 0.0]`, `after setters: [3.0, 4.0]`, `readPoint = Point[x=3.0, y=4.0]`였다.

## 기존 코드와의 상호운용과 memory mapping [30:33]

레거시 라이브러리와 함께 쓰기 위한 변환도 있다.

```java
try (var arena = Arena.ofConfined()) {
    MemorySegment point = arena.allocateFrom(JAVA_DOUBLE, 3.0, 4.0);
    IO.println(Util.toPoint2dString(point));

    // Interop with old constructs
    var asBuffer = point.asByteBuffer();
    IO.println(Util.toPoint2dString(asBuffer));

    byte[] toByteArray = point.toArray(JAVA_BYTE);
    var fromBuffer = MemorySegment.ofBuffer(asBuffer);

    IO.println(JAVA_DOUBLE);
    IO.println(JAVA_DOUBLE.withOrder(ByteOrder.BIG_ENDIAN));
}
```

`asByteBuffer()`는 segment의 view를 만들어 기존 라이브러리에 그대로 넘길 수 있게 한다. 배열과 오가는 변환도 가능하다. endianness를 바꾸고 싶으면 `withOrder`로 완전히 자동 처리된다.

memory mapping 예제 [31:34]는 로컬 `data/file.txt`(내용 `ABCDEFGH`)를 매핑한다.

```java
// Contents of the file: "ABCDEFGH"
Path path = Path.of("data", "file.txt");
IO.println("path = " + path.toAbsolutePath());

try (FileChannel fileChannel = FileChannel.open(path, StandardOpenOption.READ);
     var arena = Arena.ofConfined()) {
    // Map the file into a memory segment
    MemorySegment mappedSegment = fileChannel.map(FileChannel.MapMode.READ_O...
            fileChannel.size(), arena);

    // Read data directly from memory
    byte firstByte = mappedSegment.get(ValueLayout.JAVA_BYTE, 0L);
    IO.println("firstByte = " + (char) firstByte);

} // Segment automatically unmapped here
```

기존 매핑과 매우 비슷하지만 64비트 연속 메모리를 매핑할 수 있다는 점이 다르다. 발표자는 노트북에서 sparse 파일을 만들어 64TB까지 매핑해 봤다. 물론 채울 수는 없었지만 작은 기기에서 그만큼을 다룰 수 있다는 점이 흥미롭다. 매핑된 메모리는 일반 메모리처럼 다루면 되고, 같은 머신 안에서는 실제 메모리에 매핑되므로 원자 연산도 동작한다. 실행 결과는 `firstByte = A`였다.

## Shared arena와 비동기 예외를 이용한 닫기 [32:37]

shared arena는 다른 스레드가 언제든 들어와 segment를 닫을 수 있어서 더 복잡하다. 성능을 망치지 않고 어떻게 처리할까. 접근할 때마다 segment가 살아 있는지 확인하는 방법은 접근마다 또 하나의 접근을 하는 셈이라 엄청나게 비싸서 쓸 수 없다.

그래서 쓴 요령은 이렇다. arena가 닫히면 close를 checkpoint까지 잠시 미룬다. checkpoint에서 임박한 close가 있으면 모든 스레드를 멈추고 각 스레드가 critical region에 있는지 확인한다. 그렇다면 그 스레드에 비동기 예외를 던진다. 이렇게 하면 실행 중 성능 비용 없이 닫힌 segment 접근을 막을 수 있다. 대신 close가 다소 비싸다. 모든 스택을 훑어야 하기 때문에 스레드가 1만 개쯤이면 체감된다. 이 문제를 완화할 방법을 작업 중이다.

```java
try (var arena = Arena.ofShared()) {
    var segment = arena.allocate(16L);
    CompletableFuture.runAsync(() -> IO.println(segment.get(JAVA_BYTE, 0L)))
            .join();
} // Performs a local handshake
```

앞의 confined 예제와 달리 이번에는 다른 스레드에서의 접근이 정상 동작한다.

## NumPy 스타일 다차원 배열 [34:43]

FFM API를 소개할 때 자주 받는 질문이 "NumPy처럼 배열과 텐서를 다룰 수 있느냐"다. 답은 "그렇다"이고, 배열을 모델링하는 sequence layout을 쓴다. 3개의 float로 된 sequence layout 2개로 이루어진 sequence layout, 즉 2행 3열 float 행렬을 만든다.

```java
private static final MemoryLayout MATRIX = sequenceLayout(2,
        MemoryLayout.sequenceLayout(3, JAVA_FLOAT));

private static final VarHandle MATRIX_HANDLE = MATRIX.varHandle(
        MemoryLayout.PathElement.sequenceElement(),
        MemoryLayout.PathElement.sequenceElement()
);
```

var handle을 요청할 때 인덱스를 지정하지 않는다는 점이 흥미롭다. "인덱스 1을 원한다"고 할 수도 있지만, "어떤 인덱스인지 모르니 좌표를 하나 넣어 달라"고 요청하는 것이다. 두 차원 모두 그렇게 하면 이 var handle은 좌표가 더 많아진다.

```java
var segment = arena.allocateFrom(JAVA_FLOAT, 1f, 2f, 3f, 4f, 5f, 6f);
IO.println(segment);
// Either `int` or `long` variable _and_ predicate. No mix.
for (long r = 0; r < 2L; r++) {
    for (long c = 0; c < 3L; c++) {
        IO.println("(" + r + "," + c + ") = " + (double) MATRIX_HANDLE.get(segment, 0L, r, c));
    }
}
// Checks indices individually
float _ = (float) MATRIX_HANDLE.get(segment, 0L, 3L, 0L);
```

```text
MATRIX = [2:[3:f4]]
MATRIX_HANDLE = VarHandle[varType=float, coord=[interface java.lang.foreign.MemorySegment, long, long, long]]
MemorySegment{ kind: native, address: 0x842ffd160, byteSize: 24 }
(0,0) = 1.0
(0,1) = 2.0
(0,2) = 3.0
...
```

레이아웃 출력 `[2:[3:f4]]`는 "2개의 무언가가 있고, 그 무언가는 3개의 little endian float로 된 배열이며, float는 자연 정렬인 4바이트 경계에 정렬되어 있다"는 뜻이다. 행렬 핸들의 좌표는 memory segment, 항상 0인 초기 오프셋 `long`, 그리고 새로 생긴 행과 열 두 개다. 출력 `(0,2) = 3.0`, `(1,0) = 4.0`, `(1,1) = 5.0`, `(1,2) = 6.0` 뒤에 행 인덱스 3을 넣자 `IndexOutOfBoundsException: Index 3 out of bounds for length 2`가 났다. 인덱스는 차원별로 따로 검사된다. 행은 2개, 열은 3개까지만 허용된다. 차원 수와 관계없이 같은 getter/setter로 일반적으로 다룰 수 있다는 것이 장점이다.

## 그 밖의 메모리 기능과 MemorySegment.NULL [37:51]

```java
try (var arena = Arena.ofConfined()) {
    var points = arena.allocateFrom(JAVA_DOUBLE, 3, 4, 6, 8);
    IO.println("points=" + points);

    var secondPoint = points.asSlice(POINT.byteSize(), POINT);
    IO.println("secondPoint=" + secondPoint);

    IO.println("address = 0x" + Long.toHexString(points.address()));
    IO.println("byteSize = 0x" + Long.toHexString(points.byteSize()));
    IO.println("maxByteAlignment = 0x" + Long.toHexString(points.maxByteAlignment()));

    IO.println("isNative = " + points.isNative());
    IO.println("isMapped = " + points.isMapped());
    IO.println("isAccessibleBy = " + points.isAccessibleBy(Thread.currentThread()));
    IO.println("isReadOnly = " + points.isReadOnly());

    IO.println("A stream of slices:");
    points.elements(POINT)
            .forEachOrdered(IO::println);

    IO.println("double[3] = " + points.getAtIndex(JAVA_DOUBLE, 3));

    points.fill((byte) 0);

    IO.println("NULL = " + MemorySegment.NULL);
    ...
}
```

출력 일부는 `secondPoint=MemorySegment{ kind: native, address: 0xbc8d1b7f0, byteSize: 16 }`, `address = 0xbc8d1b7e0`, `byteSize = 0x20`, `maxByteAlignment = 0x20`, `isNative = true`, `double[3] = 8.0`, `asReadOnly().isReadOnly() = true`였다. 두 번째 점 slice의 주소는 원래 segment보다 정확히 16(0x10)바이트 뒤다.

- slice: 큰 메모리에서 작은 조각을 잘라 낸다. 격리에 유용하다.
- 주소, 바이트 크기, 실제 정렬(`maxByteAlignment`)을 조회할 수 있다. 4바이트 정렬을 요청해도 우연히 더 크게 정렬될 수 있는데, 실제 값을 확인할 수 있다.
- native 여부, mapped 여부, 현재 스레드나 다른 스레드에서 접근 가능한지, 읽기 전용인지 조회할 수 있다.
- 읽기 전용 view를 만들 수 있다. segment를 다른 곳에 넘기면서 읽기만 허용하고 싶을 때 악의적인 쓰기를 막는다. 실제로 읽기 전용 segment에 쓰려 하자 `IllegalArgumentException: Attempt to write a read-only segment`가 났다.
- segment를 스트림으로 순회할 수 있다. 예를 들어 point로 해석한 모든 요소를 꺼내 처리한다.
- copy와 fill 연산이 있다.

`MemorySegment.NULL`이라는 특별한 segment도 있다. 출력은 `NULL = MemorySegment{ kind: native, address: 0x0, byteSize: 0 }`이다. 주소가 0일 뿐 아니라 크기도 0이다. C나 `Unsafe`로 주소 0을 건드려 본 경험이 있다면 반가울 것이다. 크기가 0이라 이 segment로는 아무것도 할 수 없으니 그 문제가 사라진다. 좋은 안전망이다.

## Linker로 네이티브 함수 호출 [39:57]

이제 함수 쪽이다. Java에서 네이티브 함수로 자동 연결하는 방법은 다음과 같다.

```java
// Get a Linker to link with native functions
Linker linker = Linker.nativeLinker();

// Returns a symbol lookup for symbols in a set of commonly used libraries.
SymbolLookup stdlib = linker.defaultLookup();

MemorySegment getPidSymbol = stdlib.findOrThrow("getpid");

FunctionDescriptor getPidDesc = FunctionDescriptor.of(JAVA_INT);
// The magic stuff ...
MethodHandle getPid = linker.downcallHandle(getPidSymbol, getPidDesc);

int pid = (int) getPid.invokeExact();

IO.println("pid = " + pid);
IO.println("size_t = " + linker.canonicalLayouts().get("size_t"));
IO.println("JAVA_LONG = " + JAVA_LONG);
```

linker를 얻고, lookup으로 심볼을 찾고(lookup 종류는 몇 가지 있지만 여기서는 기본 lookup만 다룬다), 네이티브 함수를 호출할 때 필요한 파라미터와 반환 타입을 `FunctionDescriptor`로 알려 준다. 핵심은 `downcallHandle`이다. 이 핸들이 Java에서 네이티브 함수까지 연결하며, 레지스터 채우기, 스택 spill 등 실행 중인 머신의 ABI에 맞춘 처리를 모두 해 준다. 그다음은 method handle을 호출하기만 하면 된다. 앞에서 본 JNI에 비하면 훨씬 깔끔하다.

`canonicalLayouts()`로 플랫폼의 타입도 알아낼 수 있다. 예컨대 `size_t`가 무엇인지 조회하면 발표자 머신에서는 Java long이고, 대부분의 머신에서도 그럴 것이다.

![Linker 예제 실행 결과: pid = 5322, size_t = j8, JAVA_LONG = j8](../slides/41__4bEHwJ4Bdk/40m15s.jpg)

### method handle은 반드시 static final로 [41:01]

발표자는 이 예제에 "초보적인 실수"가 있다고 짚는다. method handle을 `static final`로 선언하지 않았다는 것이다. 네이티브 함수를 쓴다면 이것 하나만은 꼭 가져가 달라고 강조한다. 그렇게 하지 않으면 VM이 제공하는 성능 최적화를 받지 못한다. 발표자가 쓰는 방식은 핸들을 `static final`로 선언하고, 이를 감싼 static 메서드를 통해 호출하는 것이다. 결과는 같지만 수백만 번 호출하면 차이가 확연하다.

```java
// LINT WARNING ?
private static final MethodHandle PID_MH;

static {
    Linker linker = Linker.nativeLinker();
    MemorySegment getPidSymbol = linker.defaultLookup().findOrThrow("getpid");
    FunctionDescriptor getPidDesc = FunctionDescriptor.of(ValueLayout.JAVA_INT);
    try {
        PID_MH = linker.downcallHandle(getPidSymbol, getPidDesc);
    } catch (NoSuchMethodError e) {
        throw new InternalError(e);
    }
}
```

### 함수형 인터페이스로 감싸기 [42:04]

그래도 method handle을 직접 다루고 싶은 사람은 없다. 발표자는 네이티브 메서드에 대응하는 함수형 인터페이스를 넘기면 구현체를 돌려주는 `link` 메서드를 만들었다. 함수형 인터페이스와 method handle을 짝지어, 내부적으로 그 method handle을 효율적으로 호출하는 구현을 반환한다. 앞의 mapper처럼 다시 Java 세계로 돌아오는 셈이다. 예를 들어 PID는 `IntSupplier`로 표현해 method handle 없이 그냥 호출하며, 실행하자 PID가 출력되었다.

```java
private static final IntSupplier PID = link(IntSupplier.class,
        "getpid",
        FunctionDescriptor.of(ValueLayout.JAVA_INT));

void main() throws Throwable {
    int pid = PID.getAsInt();
    IO.println("pid = " + pid);
}

public static <T> T link(Class<T> type,
                         String name,
                         // Can automatically be derived from the type!
                         FunctionDescriptor fd) {
    Linker linker = Linker.nativeLinker();
    MemorySegment symbol = linker.defaultLookup().findOrThrow(name);
    try {
        var mh = linker.downcallHandle(symbol, fd);
        // Hidden gem!
        return MethodHandleProxies.asInterfaceInstance(type, mh);
    } catch (NoSuchMethodError e) {
        throw new InternalError(e);
    }
}
```

구현의 핵심은 발표자가 "숨은 보석"이라 부른 `MethodHandleProxies.asInterfaceInstance`다. method handle을 주어진 함수형 인터페이스의 인스턴스로 바꿔 준다.

한 걸음 더 나아가, 인터페이스의 유일한 추상 메서드를 리플렉션으로 분석해 descriptor를 자동으로 만들 수 있다.

```java
@FunctionalInterface
public interface StrLen {
    long applyAsLong(MemorySegment charPtr);
}

private static final StrLen STRLEN = link(
        StrLen.class, "strlen");

void main() throws Throwable {
    var text = "JavaOne \0 2026";
    try (var arena = Arena.ofConfined()) {
        MemorySegment charPtr = arena.allocateFrom(text);

        long len = STRLEN.applyAsLong(charPtr);
        IO.println("len from native = " + len);
        IO.println("len from Java   = " + text.length());
    }
}
```

반환 타입이 `long`이면 네이티브 메서드도 long을 반환해야 하고, 파라미터가 `MemorySegment`면 주소를 넘겨야 한다는 것을 알아낸다. 그래서 매핑할 인터페이스와 네이티브 함수 이름만 주면 된다. 텍스트 `"JavaOne"`, null 종결자, `2026`으로 이루어진 문자열로 실행하면 결과가 다르다. Java의 `String.length()`는 null 문자를 포함한 전체 길이를 돌려주지만 네이티브 `strlen`은 첫 null을 만나면 멈춘다.

```text
len from native = 8
len from Java   = 14
```

## jextract와 ONNX Runtime [45:21]

지금까지 손으로 쓴 모든 것, 즉 레이아웃, static 초기화, method handle 선언은 jextract가 자동으로 만들어 준다. jextract 저장소에는 ONNX 예제("Java FFM — ONNX Prompt Starter (Using a Single Small Class)", `github.com/openjdk/jextract/tree/master/samples/onnx`)가 있다. ONNX 네이티브 라이브러리와 상호작용하며 프롬프트 형태로 추론하는 예제를 약 200줄짜리 클래스 하나로 구현했고, 더 줄일 수도 있다고 한다. jextract를 배우고 ONNX와 Java로 추론을 시작하기에 좋은 출발점이다.

![FFM API 요약: 평면 메모리에 대한 안전하고 효율적인 접근, 네이티브 함수에 대한 직접 접근, Panama 상호운용의 토대](../slides/41__4bEHwJ4Bdk/46m05s.jpg)

요약 슬라이드의 내용은 다음과 같다.

- FFM API는 평면 메모리(네이티브와 힙)에 대한 안전하고 효율적인 접근을 제공한다. 결정적 해제와 구조적 접근을 위한 Layout API가 있다.
- FFM API는 네이티브 함수에 대한 범용적이고 직접적이며 효율적인 접근을 제공한다. 100% Java이며 네이티브 코드를 작성하고 유지보수할 필요가 없다. 직접 만든 shim DLL이나 라이브러리를 배포할 필요도 없다.
- FFM API는 Panama 상호운용 이야기의 토대다. jextract 같은 도구가 레이아웃, var/method handle, 바인딩을 생성한다. 몇 분 만에 시작할 수 있다.
- 앞으로 더 나올 것이 있다.

### ONNX 감정 분석 데모 [46:24]

남은 1분 동안 발표자는 jextract와 ONNX 모델로 만든 데모를 보여 줬다. 이미지 6개(웃는 얼굴 그림, 시무룩한 얼굴 그림, Duke, 발표자의 사진 3장)를 골라 감정을 분석한다.

![ONNX 모델로 감정 분석할 이미지 6개를 고른 화면: 그림 두 장, Duke, 발표자 사진 세 장](../slides/41__4bEHwJ4Bdk/47m05s.jpg)

ONNX 모델 호출은 잘 동작했다. 다만 아주 작은 모델이라 성능은 그다지 좋지 않았다. 그림에 대해서는 그럭저럭 맞혔지만, 가운데 사진을 "행복해 보인다"고 판정한 것은 맞지 않는 것 같다며 발표자는 "그래도 AI니까 다들 알지 않느냐"는 농담으로 마무리했다.

## Q&A [47:26]

**Q. Java Stream과 연결되나?**
된다. 예를 들어 요소 레이아웃을 지정하면 segment를 자동으로 잘라 스트림에 흘려보낸다. 앞에서 만든 mapper를 각 segment에 적용하면 그 뒤로는 스트림 파이프라인에서 평범한 Java 객체로 처리할 수 있다.

**Q. JNI와 성능을 비교해 봤나?**
비교해 봤다. upcall(네이티브 코드에서 Java로 호출하는 것, 예를 들어 정렬 알고리즘에 Java 람다를 비교 함수로 넘기는 경우)은 FFM이 훨씬 빠르다. downcall은 대체로 비슷하지만 더 나을 수도 있다. 실시간 시계를 읽는 것처럼 아주 짧은 함수라면 지름길을 택하는 옵션이 있어 조금 더 빠르다. 네이티브 메서드가 자체적으로 메모리를 할당해야 하는 경우에는 재사용 가능한 allocator를 넘겨 호출을 빠르게 할 수 있다. 그 외에는 대략 비슷하다.

**Q. mapper를 만들어 주는 자동 도구가 있나?**
실험 중이며, 보여 준 AI 레시피를 써도 된다. JDK에 들어갈지, 서드파티 라이브러리가 될지, 다른 형태가 될지는 모르지만 어떤 형태로든 나올 것으로 본다.

**Q. 왜 record를 썼나?**
"final means final" 작업과 관련이 있다. 현재 final은 진짜 final이 아니다. 모든 것을 망치는 직렬화 때문에 VM은 final 인스턴스 필드가 정말 final이라고 신뢰할 수 없다. 반면 record는 컴포넌트를 바꾸기 매우 어렵게 만드는 장치가 있고, 리플렉션조차 할 수 없는 hidden class도 마찬가지라 VM이 final을 final로 신뢰할 수 있다. `static final` 상수 루트에서 시작해 인스턴스까지 전이적으로 모두 신뢰할 수 있으면 VM이 그 값을 constant folding할 수 있다. 그래서 record를 썼다.

## 정리

- FFM API(JEP 454)는 JDK 22에서 정식 기능이 되었고 JDK 25 LTS에 포함된다. 새 네이티브 연동은 JNI와 shim 라이브러리 대신 FFM으로 작성하고, C 헤더 바인딩은 jextract로 생성하는 것을 기본으로 삼을 만하다.
- 네이티브 메모리는 `Arena.ofConfined()`와 try-with-resources로 수명을 명시해 결정적으로 해제한다. use-after-free는 `Already closed`, 다른 스레드 접근은 `WrongThreadException`으로 드러난다. 여러 스레드가 써야 할 때만 `Arena.ofShared()`를 쓰고, 스레드가 매우 많으면 close 비용이 있다는 점을 기억한다.
- 오프셋을 하드코딩하지 말고 `MemoryLayout`과 이름 기반 `VarHandle`(`PathElement.groupElement`)로 접근한다. 레이아웃이 바뀌어도 코드가 깨지지 않고, 정렬이 자동으로 맞춰지며, 정렬되지 않은 원자 연산은 항상 예외로 걸러진다.
- 애플리케이션 코드에는 var handle 대신 interface mapper나 record mapper를 노출한다. 구현은 record로 해서 VM의 final 신뢰 최적화를 받는다.
- downcall `MethodHandle`은 반드시 `static final`로 선언한다. 함수형 인터페이스로 감싸면 호출 코드에서 method handle을 숨길 수 있다.
- ONNX Runtime 같은 네이티브 AI 라이브러리도 jextract 샘플을 출발점으로 삼아 Java에서 직접 호출할 수 있다.
