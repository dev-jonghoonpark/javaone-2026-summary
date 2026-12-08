---
index: 46
id: uX7R_QTHeUI
title: "Reflecting on HAT: A Project Babylon Case Study"
title_ko: "HAT 돌아보기: Project Babylon 사례 연구"
speakers: ["Ruby Chen (Oracle)"]
type: talk
category: runtime
tags: ["Project Babylon", "Code Reflection", "HAT", "GPU", "OpenCL", "CUDA", "Panama FFM", "Code Model"]
tldr: "Project Babylon의 code reflection은 Java 메서드를 SSA 형태의 code model로 노출해 순회·생성·변환할 수 있게 한다. HAT는 이를 이용해 off-heap 버퍼를 일반 배열 문법으로 쓰게 해 주는 array view를 구현하고, 인라이닝 후 버퍼 접근을 분석해 read/write 태그를 자동으로 붙여 Game of Life 데모에서 성능을 약 두 배로 끌어올렸다."
---

## 개요

발표자 Ruby Chen은 Oracle Java Platform Group의 Member of Technical Staff로, Project Babylon과 그 위에서 만들어지는 HAT(Heterogeneous Accelerator Toolkit)를 다룬다. 직전 세션이었던 Paul Sandoz의 Java와 AI 발표에서 소개된 Babylon·code reflection·HAT 내용을 이어받아, 실제 API가 어떻게 쓰이는지 한 단계 더 기술적으로 들어가는 자리다. 직전 발표를 듣지 않은 청중을 위해 개념 소개부터 다시 시작한다.

문제의식은 단순하다. Java는 API와 라이브러리가 풍부하지만, 수천 개의 스레드를 가진 GPU처럼 CPU 바깥의 하드웨어에 직접 닿지 못한다. CUDA 코드를 따로 작성해 JNI로 컴파일·실행하는 방법은 있지만, Java 개발자가 CUDA를 알아야 하고 플랫폼 독립성도 잃는다. 그래서 발표 전체를 관통하는 질문은 "Java 언어 구성 요소를 유지하면서 Java의 영향력을 외부 프로그래밍 모델(non-Java 언어)로 넓힐 수 있는가"이다.

구성은 code reflection 기초, HAT 기초, HAT 내부에서 code model을 활용하는 두 가지 사례(array view, buffer tagging), Game of Life 데모, 향후 계획 순이다. 결론은 code model이 외부 언어로 번역하는 데만 쓰이는 것이 아니라 분석 자체로도 최적화를 끌어낼 수 있다는 것이고, 버퍼 전송 최소화만으로 OpenCL 백엔드 성능이 약 두 배가 되는 것을 데모로 보여 준다.

## 동기: Java와 GPU 사이의 간극 [00:45]

슬라이드의 동기 정리는 세 단계다.

- Java는 강력하다. 예를 들어 parallel stream으로 대량 데이터를 처리할 수 있다.
- 그러나 할 수 없는 일도 많다. 여러 스레드에서 병렬 작업을 실행하는 일은 CPU 아키텍처에 묶여 있고, GPU와 CUDA 같은 GPU 언어처럼 할 수는 없다.
- Java를 외부 프로그래밍 모델에 연결하는 쉬운 방법이 없다. CUDA 코드를 작성하고 JNI로 컴파일·실행하는 방식은 Java 개발자가 CUDA를 알아야 하고 플랫폼 독립적이지 않다.

GPU의 많은 스레드와 특화된 아키텍처를 쓸 수 있다면 데이터 처리 능력이 크게 오르고 오버헤드도 줄지만, GPU는 Java를 이해하지 못한다. 이 간극을 메우는 도구가 code reflection과 HAT다.

## Code Reflection과 code model [02:05]

Code reflection은 Project Babylon이 도입한 Java (core) reflection의 확장이다. 슬라이드에는 incubation 준비 중이며 JEP draft 8361105로 진행되고 있다고 적혀 있다. 핵심은 Java 메서드와 람다의 **code model**에 접근하게 해 준다는 점이다.

- code model은 Java 코드의 기호적(symbolic) 표현이며 불변 트리 구조다.
- 모델은 SSA(Static Single Assignment) 형태다.
- 설계는 MLIR과 LLVM 기반 컴파일러에서 영감을 받았다.
- `@Reflect` 애노테이션이 붙은 메서드와 람다에 대해서만 code model이 생성된다.
- 핵심 기능은 code model의 순회(traversing), 생성(building), 변환(transforming)이다.

### 컴파일 과정에서의 위치 [03:07]

예제로 쓰인 메서드는 다음과 같다.

```java
@Reflect
public static int squareit(int v) {
    return (int) Math.pow(v, 2);
}
```

일반적인 Java 컴파일에서 소스 코드는 AST로 바뀐다. AST는 Java 소스의 구문 정보를 많이 담고 있지만, 바이트코드로 내려가면서 그 정보가 대부분 사라진다. 바이트코드는 AST보다 기계 명령에 가깝고, 예를 들어 `char`와 `short`는 `int`가 되고 `for`·`while` 루프는 goto 분기로 바뀐다. code model은 AST로부터 생성되며, 복잡도로 보면 AST와 바이트코드 사이에 놓인다. 그리고 code model에서 다시 바이트코드를 생성할 수도 있다.

![Java 컴파일러 안에서 AST, code model, 바이트코드의 관계와 code model 트리 구조](../slides/46_uX7R_QTHeUI/04m05s.jpg)

### code model 해부: operation, body, block, parameter, result [04:10]

`squareit`의 code model을 텍스트로 출력하면 다음과 같다. 발표 내내 이 텍스트 표현을 사용하는데, 트리 그림보다 읽기 쉽기 때문이다.

```
func @"squareit"
(%0 : java.type:"int")java.type:"int" -> {
  %1 : Var<java.type:"int"> = var %0 @"v";
  %2 : java.type:"int" = var.load %1;
  %3 : java.type:"double" = conv %2;
  %4 : java.type:"int" = constant @2;
  %5 : java.type:"double" = conv %4;
  %6 : java.type:"double" = invoke %3 %5
       @java.ref:"java.lang.Math::pow(double, double):double";
  %7 : java.type:"int" = conv %6;
  return %7;
};
```

code model의 모든 요소는 body, block, operation(op) 세 범주로 나뉜다.

- **Operation**: 모든 code model의 루트는 operation이고, 이 예에서는 `FuncOp`(function operation)다. 그 아래 operation들이 변수 선언, 산술 연산, 메서드 호출 등 원본 소스의 구조를 모델링한다. 위 예에서는 `VarOp`, `VarLoadOp`, `ConvOp`, `ConstantOp`, `ConvOp`, `InvokeOp`, `ConvOp`, `ReturnOp`가 차례로 나온다.
- **Body**: operation은 body를 여러 개 가질 수 있다. 이 `FuncOp`는 body가 하나다.
- **Block**: body는 하나 이상의 block을 가진다. 텍스트 표현에서는 가독성을 위해 body와 block이 합쳐져 보이지만, 트리로 보면 구분이 분명하다.

![FuncOp - Body - Block - 여러 Op로 이루어진 squareit의 code model 트리](../slides/46_uX7R_QTHeUI/05m40s.jpg)

body와 block의 차이는 `IfOp` 같은 구조에서 더 잘 보인다. `IfOp`의 body 안에는 여러 block이 있고, 각 block은 if가 택할 수 있는 분기이거나 조건식을 평가하는 block이다. 모든 block은 **terminating operation**으로 끝난다. return, goto처럼 제어 흐름을 끊는 operation이 여기에 해당한다. SSA에 익숙한 사람이라면 code model의 block을 basic block과 거의 같다고 보면 된다.

마지막으로 block은 자체 parameter를 가지며, 모든 operation은 결과(result)를 가진다. 결과는 `int`나 `double` 같은 타입을 갖고 `%1`, `%4`, `%6`처럼 `%` 기호로 표시되어 이후 operation의 operand로 참조된다.

### 접근, 순회, 생성, 변환 [06:35]

**접근(Accessing).** code model을 얻으려면 먼저 해당 메서드나 람다의 core reflection 표현을 얻는다. 메서드라면 `Method` 인스턴스다. 이를 code reflection에 넘기면 대응하는 `FuncOp`가 나온다. 슬라이드의 흐름은 `@Reflect myMethod(){...}` → Core Reflection → `Method ...` → `Op.ofMethod(...)` → `FuncOp ...`(code model)이다.

**순회(Traversing).** code model의 요소를 stream으로 훑을 수 있다. `elements()`를 호출하면 body, block, operation을 차례로 방문하고, 텍스트 표현을 출력하는 것도 이 순회로 구현된다. 순회 중 특정 operation 타입만 골라 깊게 분석할 수도 있다.

```java
codeModel.elements().forEach(
    (CodeElement<?, ?> e) -> {
      switch(e) {
        case VarOp varOp -> ...
      }
    }
);
```

**생성(Building).** builder로 code model을 만들 수 있다. 새 `FuncOp`를 만든다면 이름, 파라미터, 내부 요소를 지정한다. 먼저 `FuncOp`의 body를 만들고, block builder에 operation을 추가해 요소를 구성한다. block builder의 `op` 메서드에 operation을 넘기면 결과가 반환되고, 이 결과를 이후 operation의 operand로 쓸 수 있다. 생성된 모델은 구조적으로 올바른지(structural validity) 검사되므로, 모든 block이 return 같은 terminating operation으로 끝나야 한다.

```java
myModel = func(...).body(
    (Block.Builder bb) -> {

    });
```

**변환(Transforming).** 변환은 순회와 생성을 합친 것이다. 기존 code model을 입력으로 받아 순회하면서, 입력과 사용자가 지정한 규칙에 따라 새 code model을 만들고 출력한다. code model 자체는 불변이지만 변환을 통해 code model, 즉 Java 프로그램의 의미를 바꿀 수 있다.

```java
myModel = codeModel.transform(
(blockBuilder, op) -> {
    switch(op) {
      case VarOp varOp -> ...
    }
});
```

### 왜 AST나 바이트코드가 아닌가 [09:24]

Java 코드를 순회·분석하는 것이 목적이라면 왜 굳이 code model이 필요한가. AST는 너무 고수준이다. 구문 잡음이 많고 조작하기 어렵다. 바이트코드는 너무 저수준이다. 소스의 유용한 정보를 번역 과정에서 없애 버리고 JVM에만 최적화되어 있다. code model은 그 사이의 "Goldilocks" 지점으로, AST의 구조를 유지하면서도 바이트코드 쪽으로 최대한 낮춘 표현이다.

![AST, 바이트코드, code model 비교: code model은 변환과 번역에 적합한 goldilocks 지점](../slides/46_uX7R_QTHeUI/09m30s.jpg)

활용 방식은 두 갈래다. 첫째, Java 소스의 code model을 변환하고 변환된 모델에서 생성한 바이트코드를 실행하면 기존 Java 코드에 새로운 의미를 부여할 수 있다. 예를 들어 기존 프로그램에 로깅 문장을 삽입할 수 있다. 둘째, code model을 다른 라이브러리에 넘겨 외부 프로그래밍 모델로 번역할 수 있다. code model은 번역을 쉽게 할 만큼의 의미 정보를 딱 적당히 남기고 있다. 이를 통해 가능해지는 것으로 differentiable programming, LINQ 스타일 쿼리, ONNX 같은 머신러닝 모델, 그리고 GPU 프로그래밍이 꼽혔다.

## HAT 개요 [10:26]

HAT라는 이름을 풀면 목적이 드러난다.

- **Heterogeneous**: 다양한 디바이스와 각 디바이스의 언어
- **Accelerator**: GPU, CPU, FPGA 같은 하드웨어 가속기
- **Toolkit**: 라이브러리 묶음

즉 HAT는 병렬 알고리즘을 Java로 작성해 다양한 디바이스에서 실행하게 해 주는 라이브러리 모음이다. Project Panama와 Project Babylon 덕분에 외부 프로그래밍 모델에 접근할 수 있게 되었다. 특히 code reflection으로 vector array 같은 GPU 구성 요소를 모델링하고, Java 코드를 CUDA, OpenCL 등 디바이스 언어로 변환한 뒤 디바이스에서 실행한다. HAT의 상당 부분이 code reflection이 생성한 code model 위에서 동작한다. HAT의 목표 중 하나는 이런 새 Java 기능으로 Java가 AI와 GPU 컴퓨팅 분야에서 경쟁력을 가질 수 있음을 보이는 것이다.

### Java와의 상호작용 구조 [11:29]

![HAT 계층 구조: Java/HAT 애플리케이션, HAT API(Panama FFM + Code Reflection), JVM과 가속기 런타임, 그리고 CUDA·OpenCL·Java·사용자 백엔드로 이어지는 플러그형 구조](../slides/46_uX7R_QTHeUI/12m10s.jpg)

- 최상위는 Java/HAT 애플리케이션(Application 계층). 일반 Java와 HAT 전용 코드가 섞여 있다.
- 그 아래 HAT API, Panama FFM, code reflection(Library 계층)이 GPU 같은 가속기와의 통신을 돕는다.
- Java 애플리케이션은 JVM에서 실행되고, 가속되는 부분은 HAT 런타임(Accelerator / Panama FFM Native / Vendor's Runtime)을 통해 디스패치된다(JDK 계층).
- 맨 아래에서 JVM은 CPU 위에, 오프로드된 HAT 코드는 GPU 등 가속기 위에서 돈다(GPU Libs & JIT Compilers 계층).

HAT의 강점은 플러그형 백엔드다. CUDA와 OpenCL 런타임으로 디스패치할 수 있고, 사용자가 다른 언어를 위한 백엔드를 직접 만들 수도 있다. 과거에는 PTX, SPIR-V, HIP 등도 지원했다. 또 커널을 Java로도 디스패치할 수 있는데, 이것이 커널 디버깅에 매우 유용하다. 슬라이드의 요약 문구는 "하드웨어 가속기용 백엔드를 개발자가 끼워 넣을 수 있게 돕는 툴킷"이다.

## HAT 프로그래밍 모델: kernel, compute, Java [13:34]

배열의 모든 원소를 제곱하는 단순한 루프로 HAT의 구조를 설명한다.

```java
@Reflect
public static void square(int[] array) {
  for (int i = 0; i < array.length; i++) {
    array[i] = array[i] * array[i];
  }
}

public static void main(int[] args) {
  int[] input = new int[]{...};
  square(input);
}
```

배열의 각 원소에 대한 연산은 서로 독립적이므로 병렬화할 수 있다. 제곱 연산 자체를 별도 메서드로 빼면 이것이 **kernel 메서드**가 된다. 각 스레드는 배열과 인덱스를 받아 그 위치의 값을 제곱한다. 그다음 kernel을 호출(디스패치)하고 어떤 인덱스 범위를 처리할지 계산하는 메서드가 필요하며, 마지막으로 이 계산 메서드를 호출하고 결과를 쓰는 main Java 코드가 있다. 여기서 HAT 프로그래밍 모델의 세 계층, 즉 kernel 계층, compute 계층, 일반 Java 코드가 나온다.

```java
// 병렬화한 kernel (개념)
@Reflect
public static void squareKernel(
int i, int[] array) {
  array[i] = array[i] * array[i];
}

// 실제 HAT kernel
@Reflect
public static void squareKernel(
KernelContext kc,
S32Array s32Array) {
  int value = s32Array.array(kc.gix);
  s32Array.array(kc.gix, value * value);
}
```

슬라이드 "HAT: Code Model"은 세 계층을 한 화면에 나란히 보여 준다.

```java
// Kernel Layer
@Reflect
public static void squareKernel(KernelContext kc, S32Array s32Array) {
  int value = s32Array.array(kc.gix);
  s32Array.array(kc.gix, value * value);
}

// Compute Layer
@Reflect
public static void square(ComputeContext cc, S32Array s32Array) {
  cc.dispatchKernel(NDRange.of1D(s32Array.length()), kc -> squareKernel(kc, s32Array));
}

// Java Code
static void main(String[] args) {
  var accelerator = new Accelerator(MethodHandles.lookup(), Backend.FIRST);
  var arr = S32Array.create(accelerator, 32);
  accelerator.compute((@Reflect Compute) cc -> Main.square(cc, arr));
}
```

**Kernel 메서드**의 특징은 다음과 같다(약간 단순화된 버전이지만 핵심 개념은 같다).

- 가속기 코드를 담고, 디바이스에서 실행되며, 디바이스 언어로 변환된다.
- 배열은 클래스로 모델링된다. 예: `S32Array`(int 배열), `F32Array2D`.
- 각 스레드는 `KernelContext`로 식별되며, 스레드 인덱스 `kc.gix`를 담는다.
- code reflection으로 디바이스 언어로 변환되어야 하므로 `@Reflect`를 붙인다.

**Compute 메서드**는 의미는 같지만 모양이 좀 더 다르다. HAT 자체 API로 주어진 ND range(N차원 범위, 즉 배열 크기만큼의 작업 공간)에 걸쳐 kernel을 디스패치하고, kernel context를 kernel에 넘겨 스레드 ID 등 계산에 필요한 정보를 쓰게 한다. compute 메서드에도 `@Reflect`를 붙이는데, 그래야 kernel 간 최적화 지점(예: 호스트와 GPU 사이 통신 최소화)이 드러나기 때문이다.

```java
// HAT Compute
@Reflect
public static void square(
@RO ComputeContext cc,
@RW S32Array s32Array) {
cc.dispatchKernel(NDRange.of1D(s32Array.length()),
     kc -> squareKernel(kc, s32Array));
}

// Parallelized Compute (개념)
@Reflect
public static void square(int[] array) {
  for (int i = 0; i < array.length; i++) {
    squareKernel(i, array);
  }
}
```

**일반 Java 코드**는 compute 메서드를 람다로 호출한다. 여기서 kernel이 디스패치될 디바이스를 모델링하는 `Accelerator`를 만들고(`Backend.FIRST`), compute·kernel 메서드에 넘길 전역 배열을 만든다(`S32Array.create(accelerator, 32)`). 이 코드는 디바이스 코드로 번역될 필요가 없으므로 `@Reflect`가 필요 없다.

HAT는 kernel과 compute 메서드를 code reflection으로 가져와 변환·분석한다. 이어지는 두 사례는 HAT가 code model로 API의 "Java다움"을 높이는 방법과 실행을 최적화하는 방법을 하나씩 보여 준다.

## 사례 1: Array View, "프로그래머에게 하는 작은 거짓말" [16:42]

### 왜 버퍼를 메서드로 접근하는가 [16:42]

HAT에서는 배열(HAT 용어로 **buffer**)을 일반 배열 접근이 아니라 메서드로 접근한다. 이유는 다음과 같다.

- off-heap 메모리가 필요하다. 디바이스가 자신에게 최적인 공간에 메모리를 할당할 기회를 주고, Java가 이 메모리를 소유하지 않으므로 GC도 피할 수 있다.
- off-heap 메모리를 모델링하기 위해 데이터를 `MemoryLayout`에 묶인 `MemorySegment`에 저장한다. 둘 다 Panama API가 도입한 기능이며, HAT가 디바이스 계층에 그대로 넘기는 구성 요소다.
- `MemorySegment`를 다루는 메서드를 인터페이스가 노출하고, 버퍼는 이런 인터페이스에 묶인다(`S32Array`, `F32Array2D` 등).
- `MemorySegment`를 사용자에게 직접 노출할 수도 있었지만 인터페이스로 다루는 편이 훨씬 쉽다.

```java
// Java 배열
int value = s32Array[idx];
s32Array[idx] = value;

// HAT 배열 (동일한 의미)
int value = s32Array.array(idx); // in HAT
s32Array.array(idx, value);
```

### 문제: 장황한 포인터 연산 [17:45]

간단한 경우에는 큰 차이가 없지만, 복잡한 kernel에서는 코드가 금방 읽기 어려워진다. Game of Life 예제의 일부다.

```java
public static void lifePerIdx(int idx, @RO Control control, @RW CellGrid cellGrid) {
    ...
    int count = (cellGrid.cell(((long) (y - 1) * w) + x - 1 + from) & 1)
              + (cellGrid.cell(((long) (y + 0) * w) + x - 1 + from) & 1)
              + (cellGrid.cell(((long) (y + 1) * w) + x - 1 + from) & 1)
              + (cellGrid.cell(((long) (y - 1) * w) + x + 0 + from) & 1)
              + (cellGrid.cell(((long) (y + 1) * w) + x + 0 + from) & 1)
              + (cellGrid.cell(((long) (y - 1) * w) + x + 1 + from) & 1)
              + (cellGrid.cell(((long) (y + 0) * w) + x + 1 + from) & 1)
              + (cellGrid.cell(((long) (y + 1) * w) + x + 1 + from) & 1);
    ...
}
```

포인터 연산이 섞여 쓰기 어렵고 디버깅은 더 어렵다. 평소 Java처럼 `arr[i][j]` 형태로 쓸 수 있다면 작성과 유지보수가 훨씬 쉬워진다. 하지만 백엔드에서는 인터페이스와 memory segment를 계속 써야 하고, 이 부분은 타협할 수 없다. 목표는 "Java 배열 사용법을 흉내 내면서 백엔드는 그대로 두는 것"이고, 이것을 code model 변환으로 해결한다.

### 생성된 모델과 이상적인 모델 [18:47]

kernel 안의 `... = array[kc.gix];` 한 줄에서 생성되는 code model과, HAT 백엔드가 실제로 소비할 수 있는 모델은 다르다.

```
// 생성된 code model
%13 : java.type:"hat.KernelContext" = var.load %2;
%14 : java.type:"int" = field.load %13
      @java.ref:"hat.KernelContext::gix:int";
%15 : java.type:"int" = array.load %12 %14;

// 이상적인(백엔드가 이해하는) 모델
%10 : java.type:"hat.KernelContext" = var.load %2;
%11 : java.type:"int" = field.load %10
      @java.ref:"hat.KernelContext::gix:int";
%12 : java.type:"long" = conv %11;
%13 : java.type:"int" = invoke %9 %12
      @java.ref:"hat.buffer.S32Array::array(long):int";
```

![생성된 code model을 백엔드가 이해하는 이상적 모델로 바꾸면 HAT 버퍼의 array view가 가능해진다](../slides/46_uX7R_QTHeUI/19m35s.jpg)

생성된 모델을 백엔드가 이해하는 모델로 변환할 수 있다면 프로그래머가 보는 "array view"를 지원할 수 있다. 사용자에게는 버퍼가 일반 배열처럼 보이지만, 백엔드에서는 배열 연산을 메서드 호출로 바꾸는 "작은 거짓말"이다. 필요한 변환은 세 가지다.

- 인덱스를 메서드 시그니처에 맞는 타입으로 캐스팅한다(`convOp`).
- array load를 메서드 호출로 바꾼다(`invokeOp`, getter).
- array store도 메서드 호출로 바꾼다(`invokeOp`, setter).

### 변환 코드와 단계별 진행 [19:49]

HAT의 변환기는 대략 다음 형태다. 입력 모델을 순회하면서 배열 접근 operation을 invoke operation으로 바꾼 새 모델을 만든다. 이 변환에서는 operation을 바꾸더라도 의미를 정확히 유지하는 것이 특히 중요하다.

```java
entry.transform(entry.funcName(), (bb, op) -> {
    switch (op) {
      case InvokeOp iop -> {
        Op.Result res = bb.op(...);
        bb.context().mapValue(iop.result(), res);
        return bb;
      }
      case VarOp vop -> {...}
      case VarLoadOp vlop -> {...}
      case ArrayLoadOp alop -> {...}
      case ArrayStoreOp asop -> {...}
      case ArrayLengthOp alen -> {...}
      default -> {}
    }
    bb.op(op);
    return bb;
});
```

앞의 `array[kc.gix]` 예제를 따라가 보면 다음과 같다 [20:30].

1. 첫 operation은 `var.load`(`%13`)다. switch의 `VarLoadOp` 조건에 걸리는데, 일부 버퍼 load는 array view와 관련되어 교체하거나 제거해야 하기 때문이다. 그러나 이 operation이 로드하는 것은 버퍼가 아니라 kernel context이므로 `isBuffer()` 조건을 통과하지 못하고 default 경로로 빠진다. builder가 동등한 operation을 새 모델에 그대로 추가한다.

   ```java
   case VarLoadOp vlop -> {if (isBuffer(op)) ...}
   ```

2. 다음은 `field.load`(`%14`)다. 필드 접근은 버퍼 접근과 별개라 변환 대상이 아니므로 역시 그대로 복사된다.
3. 마지막으로 `array.load`(`%15`)를 만난다. 이것은 invoke operation으로 바꿔야 한다. invoke를 추가하기 전에 넘길 파라미터 타입이 맞는지 확인하고, 맞지 않으면 캐스팅을 추가한다. 여기서는 `int` 인덱스를 `long`으로 바꾸는 conversion operation을 넣는다.
4. 이어서 array load를 대체할 invoke operation을 만든다. 어떤 getter/setter를 호출할지는 core reflection으로 찾는다.
5. 마지막으로 원래 array load의 결과를 새 invoke의 결과에 매핑한다. 입력 모델에서 이후 operation이 array load 결과를 쓰고 있다면, block builder가 그 값을 invoke 결과로 대체해 준다.

이 단계의 변환 코드와 입출력은 슬라이드에 다음과 같이 나온다.

```java
entry.transform(entry.funcName(), (bb, op) -> {
    switch (op) {
      case JavaOp.ArrayAccessOp.ArrayLoadOp alop -> {
        Op.Result convRes = bb.op(conv(...));
        // retrieve getter method using core reflection
        Op.Result invokeRes = bb.op(invoke(...));
        bb.context.mapValue(alop.result(), invokeRes);
        return bb;
    }}
});
```

```
// Input
%13 : java.type:"hat.KernelContext" = var.load %2;
%14 : java.type:"int" = field.load %13
@java.ref:"hat.KernelContext::gix:int";
%15 : java.type:"int" = array.load %12 %14;

// Output
%13 : java.type:"hat.KernelContext" = var.load %2;
%14 : java.type:"int" = field.load %13
@java.ref:"hat.KernelContext::gix:int";
%15 : java.type:"long" = conv %14;
%16 : java.type:"int" = invoke %9 %15
@java.ref:"hat.buffer.S32Array::array(long):int";
```

이로써 생성된 모델을 원하는 형태로 변환하는 데 성공했다. 하지만 이제 백엔드가 포인터 연산을 처리해야 한다. 작은 배열에서는 문제가 없지만 2D 배열이라면 어떨까.

### 2D 배열과 custom operation [21:56]

`... = 2dArray[kc.gix][kc.giy];`의 code model은 인덱스를 계산하는 여러 줄의 연산을 만든다. 2D 배열에서 먼저 1D 행 배열을 꺼내고, 다시 그 1D 배열에서 원하는 값을 꺼내기 때문이다.

```
%13 : java.type:"int[][]" = var.load %12;
%14 : java.type:"int" = field.load %13
      @java.ref:"hat.KernelContext::gix:int";
%15 : java.type:"int" = array.load %12 %14;
%16 : java.type:"int[]" = var.load %11;
%17 : java.type:"hat.KernelContext" = var.load %2;
%18 : java.type:"int" = field.load %17
      @java.ref:"hat.KernelContext::gix:int";
%19 : java.type:"int" = array.load %16 %18;
```

앞의 변환 논리를 그대로 적용하면 HAT 모델도 비슷하게 커진다. 슬라이드의 변환된 모델은 다음과 같다. 차원이 늘어날수록 더 길어진다.

```
%8 : java.type:"int" = field.load %7
@java.ref:"hat.KernelContext::gix:int";
%9 : java.type:"int" = field.load %7
@java.ref:"hat.KernelContext::giy:int";
%10 : java.type:"hat.buffer.S32Array2D" = var.load %3;
%11 : java.type:"int" = invoke %10
@java.ref:"hat.buffer.S32Array2D::width():int";
%12 : java.type:"long" = mul %9 %11;
%13 : java.type:"long" = add %8 %12;
%14 : java.type:"long" = conv %13;
%15 : java.type:"int" = invoke %7 %14
@java.ref:"hat.buffer.S32Array2D::array(long):int";
```

너비를 읽어 `giy * width + gix`를 계산한 뒤 1D getter를 호출하는, 불필요하게 느껴지고 읽기도 어려운 모델이다. HAT가 실제로 필요한 정보는 "어떤 배열을, 어떤 인덱스로, load인지 store인지"뿐이다. 이 정보를 하나의 operation에 담을 수 있다면 모델을 훨씬 압축할 수 있다.

여기서 code reflection의 **custom operation**이 등장한다. code reflection의 `Op` 클래스를 상속하면 새로운 구조나 외부 구조를 모델링하는 operation을 만들 수 있다. HAT는 array view에서 뽑아낸 정보를 담는 pointer operation을 만들었고, 이 밖에 가속기·GPU 전용 데이터 구조에 접근하게 해 주는 vector op 같은 custom operation도 지원한다. 이런 custom operation을 라이브러리로 모은 것이 code model **dialect**이며, HAT dialect가 그 예다.

![Custom operation: Op 클래스를 확장해 HAT dialect를 만들고, 변환 단계에서 일부 op는 CustomOp로 바꾸고 나머지는 유지한다](../slides/46_uX7R_QTHeUI/23m40s.jpg)

HAT는 여러 변환 phase를 통해 dialect를 지원한다. array view를 처리하는 phase처럼 dialect의 각 부분을 담당하는 phase가 있고, 백엔드는 이렇게 만들어진 custom code model을 소비해 디바이스 코드를 생성한다. custom op를 쓰면 배열 관련 operation 여러 개를 pointer operation 하나로 바꿀 수 있어 변환 단계가 크게 단순해진다. 포인터 연산은 백엔드에서 처리하면 되고, 다차원 배열은 약간의 요령이 필요하지만 다루기는 더 쉬워진다.

![2D 배열 접근의 긴 code model이 HATPtrLoadOp 한 줄로 압축된다](../slides/46_uX7R_QTHeUI/24m40s.jpg)

```
%13 : java.type:"int" = HATPtrLoadOp %10 %11 %12;
```

2D 배열 접근을 pointer operation 하나로 바꾸는 과정은 이렇다 [24:50].

```java
entry.transform(entry.funcName(), (bb, op) -> {
    switch (op) {
      case JavaOp.ArrayAccessOp.ArrayLoadOp alop -> {
        // traverse through array load indices

    }}
});
```

- 먼저 원하는 값을 반환하는 array load가 어느 것인지 찾는다. array load가 두 개 있는데, 첫 번째(`%15`)는 2D 배열에서 1D 배열을 반환하고, 두 번째(`%19`)가 정수를 반환한다. 필요한 것은 두 번째, 즉 이 접근의 "루트"다.
- 배열 접근 인덱스를 알아내야 한다. 이 정보는 operation의 **operand**에 있지만, 전부 그 array load의 operand에 직접 들어 있지는 않다. 상당 부분이 operand를 통해 닿을 수 있는 이전 operation들에 있다.
- 그래서 그래프를 거꾸로 순회한다. array load를 따라 올라가면 먼저 인덱스 하나를 만나고, 더 올라가면 나머지 인덱스가 나온다.
- 마지막으로 버퍼 접근에 필요한 정보를 모두 담은 pointer operation을 만든다. 이 pointer op는 HAT 백엔드에서 다시 풀린다.

### 결과: 같은 디바이스 코드 [25:06]

개념 증명으로, array view를 써서 생성한 코드와 인터페이스 메서드로 버퍼를 다룰 때 생성한 코드가 같은 의미를 갖는다는 것을 OpenCL 출력으로 보여 준다.

```c
// OpenCL Code without Array View
... = s32Array2D->
    array[(long)kc.giy*(long)s32Array2D->width+(long)kc.gix]

// OpenCL Code with Array View (Equivalent)
... = s32Array2D->
    array[(long)((kc.giy)*2dArray->width+(kc.gix))]
```

array view와 pointer operation을 쓰더라도, 애초에 array view를 쓰지 않았을 때와 같은 디바이스 코드가 나온다. code model 변환은 HAT의 Java 프런트엔드를 강화하는 동시에 custom operation을 통해 외부 dialect 지원의 기반이 된다.

## 사례 2: Buffer tagging, code model 분석을 통한 최적화 [26:07]

### 데이터 전송 최소화 [26:07]

가속기에서 계산하려면 로컬 디바이스와 가속기 사이에 데이터를 주고받아야 하는데, 전송 한 번 한 번이 매우 비싸다. 버퍼 전송을 최소화해 데이터를 복사하는 횟수를 줄이면 성능이 좋아진다. 버퍼는 보통 read-only(RO), read-write(RW), write-only(WO)로 태그되며, 접근 유형에 따라 필요한 최소 전송 횟수가 다르다.

![Buffer tagging 개요: read-only는 가속기로 한 번, read-write는 양방향, write-only는 가속기에서 한 번만 전송](../slides/46_uX7R_QTHeUI/26m20s.jpg)

- **Read-only**: 가속기가 읽기만 하므로 가속기로 한 번 전송한다.
- **Read-write**: 읽고 쓰므로 양방향 모두 전송한다.
- **Write-only**: 가속기에서 돌아오는 방향으로 한 번만 전송한다.

### 수동 태그의 문제 [27:12]

어떤 버퍼가 RO, RW, WO인지 판단하는 일은 꽤 어렵고, 복잡한 kernel일수록 버퍼 접근을 추적하기 힘들다. 초기에는 HAT에서 버퍼에 손으로 태그를 달았다.

```java
public static void mandel(
   @RO KernelContext kc,
   @RW S32Array2D s32Array2D,
   @RO S32Array pallette,
   float offsetx,
   float offsety,
   float scale) {
   ...
}
```

하지만 사람의 실수가 끼어들 여지가 있고, 태그가 틀리면 버퍼 전송도 틀려진다. 그래서 자동화가 목표가 된다. 슬라이드 "Buffer Tagging — Code Model: Analysis"는 위 `mandel`의 `@RO`/`@RW` 애노테이션에 X 표시를 하고, code reflection으로 이를 자동화·분석하는 두 단계를 제시한다.

- kernel이 호출하는 메서드를 인라이닝해 code model을 kernel의 code model 하나로 합친다.
- 인라이닝된 code model을 순회하며 모든 버퍼 사용에 RO, RW, WO 태그를 단다.

### kernel이 다른 메서드를 호출할 때 [27:12]

자동화의 특별한 난관은 kernel이 다른 메서드를 호출하는 경우다. HAT kernel은 계산을 돕는 다른 메서드로 버퍼를 넘길 수 있고, 버퍼를 추적하려면 메서드 호출을 따라가야 한다. 그러려면 버퍼를 각 메서드 파라미터에 매핑해야 하는데, 호출이 많고 중첩될수록 번거로워진다.

```java
public static void kernel(
    @?? KernelContext kc,
    @?? S32Array2D s32Array2D,
    @?? S32Array pallette) {
    ...
    helper1(s32Array2D, pallette);
}

public static void helper1(
    @?? S32Array2D s32Array2D,
    @?? S32Array pallette) {
    helper2(s32Array2D, pallette);
}
```

더 깔끔한 방법은 호출된 메서드의 내용을 kernel 메서드 안에 넣는 것, 즉 **인라이닝**이다. 그러면 kernel과 호출된 메서드를 한 번의 패스로 분석할 수 있고, 호출 사이에서 버퍼를 파라미터에 매핑할 필요가 없어진다.

### 인라이닝과 제어 흐름 통합 [28:15]

호출되는 메서드(callee)를 kernel(caller)에 인라이닝하는 것은 callee에 return 지점이 하나뿐이면 간단하다. 제어 흐름을 바꾸거나 추가하지 않고 callee 코드를 그대로 넣으면 되고, 배열에 어떤 값이 저장될지 바로 알 수 있다. 문제는 return 지점이 여러 개일 때다. 단순한 예에서도 어떻게 넣어야 할지 덜 명확하고, 큰 메서드라면 제어 흐름을 합치기가 훨씬 어렵다. callee의 return 문을 caller의 배열 접근으로 바꾸는 방법도 생각할 수 있지만, caller를 수정하는 일은 피하고 싶다. 원하는 것은 callee 코드를 끼워 넣는 것뿐이다.

![Callee의 code model에는 ReturnOp가 두 개 있으므로, caller에 넣기 전에 하나의 return 지점으로 합쳐야 한다](../slides/46_uX7R_QTHeUI/29m30s.jpg)

code reflection은 이를 훨씬 쉽게 만든다. 두 메서드를 code model로 시각화하면 어떻게 합칠지 보인다. callee의 code model(`ForOp` → `IfOp` → `BranchOp`/`ReturnOp`, 루프 뒤 `ReturnOp`)에는 return 지점이 두 개 있지만, caller(`VarOp`, `InvokeOp`, `ArrayStoreOp`)에 끼워 넣으려면 진입점과 출구가 각각 하나여야 한다. 그래서 먼저 새 return 지점을 하나 만들고, 기존 return operation들을 그 지점으로 가는 branch operation으로 바꿔 callee의 제어 흐름을 하나로 통합한다. 그러면 두 code model을 합칠 수 있다.

Java로 표현하면 대략 이렇다. Java 소스는 code model에 있는 모든 종류의 분기를 직접 표현할 수 없어 모양이 조금 다르지만, 분석은 어차피 code model 수준에서 이루어진다.

```java
caller() {
    array[i] = callee();
}

callee() {
    for (...) {
      if (...) return n;
    }
    return m;
}

// 인라이닝된 caller()
caller() {
    int result = 0;
    boolean finished = false;
    for (...) {
      if (...) {
        result = n;
        finished = true;
        break;
      }
    }
    if (!finished) {
      result = m;
    }
    array[i] = result;
}
```

return operation을 하나로 통합해 callee를 인라이닝할 수 있게 되었고, 이를 kernel 메서드에 적용하면 버퍼 사용을 한 번의 패스로 추적할 수 있다.

### 인라이너와 태깅 코드 [30:22]

인라이너는 메서드를 순회하며 각 operation을 기존 code model에 덧붙인다. 발표 슬라이드에서 강조된 부분은 return operation을 처리하는 코드로, 제어 흐름을 하나의 return 지점으로 합쳐야 할 때 새 return block을 만들어 그 지점을 담는다. 새 return operation이 제어 흐름을 한 지점으로 모으면 그 block은 code model 끝에 덧붙는다.

```
inline(Block.Builder bb, O invokableOp, ...) {
    iterate through operations in invokableOp body -> {
      if (op is a returnOp and exits the current method) {
        returnBlock = compute(... -> {
          join return operations into one block if needed
          inline the return block into block builder
        });
        if (we created a new return block) {
          replace the return op with a branch to the return block
        }
      } else {
        append the current op to block builder
      }
    });
    return bb
}
```

kernel 안의 메서드 호출들을 차례로 인라이닝해야 하므로 루프가 필요하다(중첩 호출 포함).

```
inlineLoop(FuncOp funcOp) {
    lower the funcOp to SSA
    while (the funcOp has been changed) {
      iterate through operations in the funcOp body -> {
        if (op is an invokeOp and its corresponding funcOp is reflectable){
          lower the called function
          inline the called function
          store the called function's return value in the invokeOp result
        } else {
          append the current op to block builder
        }
      };
    }
    return the funcOp;
}
```

인라이닝이 끝난 code model을 순회하며 버퍼 접근에 태그를 단다. 주된 관심사는 invoke operation인데, HAT에서 버퍼는 invoke로 접근되기 때문이다.

```
buildAccessMap(FuncOp funcOp) {
    for each element in funcOp -> {
      if element is an invokeOp -> {
        determine if the invokeOp is a read or write
        operation on a buffer
        update access type of buffer if necessary
      }
      if element is ... -> {}
      ...
    }
}
```

태깅 결과는 kernel을 실행할 때까지 저장해 둔다. HAT에는 **minimize copies** 옵션이 있어, 이를 켜면 태깅 결과가 백엔드로 넘어가고 백엔드는 이를 보고 버퍼 데이터를 디바이스로/에서 복사할지 결정한다.

### 태깅 예시 [31:25]

버퍼 태거는 인라이닝된 kernel을 순회하며 버퍼와 그 접근 유형을 담은 맵을 유지하고, invoke로 표현된 버퍼 접근을 찾는다. 슬라이드의 code model은 다음과 같다.

```
%11 : java.type:"hat.buffer.S32Array" = var.load %4;
%12 : java.type:"hat.KernelContext" = var.load %3;
%15 : java.type:"int" = invoke %11 %14 @java.ref:"S32Array::array(long):int";

%17 : java.type:"hat.buffer.S32Array" = var.load %4;
%18 : java.type:"hat.KernelContext" = var.load %3;
invoke %17 %20 %22 @java.ref:"S32Array::array(long, int):void";

%23 : java.type:"hat.buffer.S32Array" = var.load %5;
%24 : java.type:"hat.KernelContext" = var.load %3;
invoke %23 %26 %27 @java.ref:"S32Array::array(long, int):void";
```

1. 첫 invoke operation(`%15`)은 결과로 정수를 반환하므로 `S32Array`의 getter, 즉 array load다. 어느 배열인지 알기 위해 operand를 따라 거슬러 올라가면, 이 load가 `%4`로 표시되는 배열에 대한 것임을 알 수 있다. 버퍼 맵에 일단 `%4 → RO(read-only)`로 기록한다.
2. 다음 invoke는 반환값이 없으므로(`array(long, int):void`) setter, 즉 array store다. operand를 거슬러 올라가 보니 앞에서 읽은 같은 버퍼 `%4`에 대한 쓰기다. 읽고 쓰기를 모두 했으므로 write-only가 아니라 `RW(read-write)`로 갱신한다.
3. 마지막 invoke는 다른 버퍼 `%5`에 대한 setter다. 이 배열을 맵에 추가하고 `WO(write-only)`로 태그한다. 최종 맵은 `%4 → RW`, `%5 → WO`다. (자막에서는 발표자가 이 마지막 invoke를 "array load"라고 말했지만, 슬라이드에는 setter(`array(long, int):void`)로 나와 있어 write-only 판정과 맞는다.)

buffer tagging은 code model을 외부 언어로 번역하지 않고도 가치를 끌어낼 수 있음을 보여 준다. code model을 분석하는 것만으로 프로그램 안의 최적화 기회를 찾아낼 수 있다. 이 부분을 마무리하는 슬라이드 "Code Reflection: Analysis"는 "변환 결과를 늘 백엔드에서 쓸 필요는 없다. code model을 분석해 최적화를 드러낼 수 있다"며 세 방향을 꼽는다.

- 외부 프로그래밍 모델로 번역하기 전에 최적화 추가
- 인라이닝으로 code model을 단순화해 더 많은 최적화 기회 만들기
- 분석 기반 변환을 위한 툴링과 지원 확대

## 데모: Game of Life [33:33]

HAT 저장소에 있는 예제 중 하나인 Conway의 Game of Life로 만든 시계를 실행한다.

1. **Java sequential 백엔드** [33:55]: `java @.run java-seq life`로 실행한다. 병렬화가 전혀 없어 매우 느리고, 세대가 하나씩 진행되는 것이 눈에 보인다. 터미널 출력에는 `--enable-preview --add-modules=jdk.incubator.code --enable-native-access=ALL-UNNAMED` 옵션과 `hat-core-1.0.jar`, `hat-backend-java-seq-1.0.jar`, `hat-example-life-1.0.jar` 등이 클래스패스로 들어간 `life.Main` 실행 명령, 그리고 "Java backend received computeContext" 메시지가 찍혔다.
2. **OpenCL 백엔드** [34:44]: `java @.run ffi-opencl life`로 같은 예제를 OpenCL로 돌린다(`hat-backend-ffi-opencl-1.0.jar`). 이전보다 훨씬 빠르다. 하지만 여전히 불필요한 버퍼 전송이 많다.
3. **OpenCL + 버퍼 태깅** [35:10]: `HAT=MINIMIZE_COPIES java @.run ffi-opencl life`로 minimize 옵션을 켠다. 같은 OpenCL 백엔드인데 성능이 대략 두 배가 되었다. kernel 간 최적화 같은 추가 최적화 없이 버퍼 전송 최소화만 했는데도 그렇다. 시계는 12:00을 표시하며 계속 돌아간다.

![Game of Life로 만든 시계가 OpenCL 백엔드에서 실행되는 화면 (Generation 13201, 139 Gen/Sec 표시)](../slides/46_uX7R_QTHeUI/37m05s.jpg)

캡처된 실행 화면 중 하나에는 Generation 13201, 139 Gen/Sec가 표시되어 있다. 다만 어느 실행 단계의 수치인지 발표에서 따로 언급하지는 않았다.

4. **Array view로 바꾼 kernel** [35:46]: IntelliJ에서 예제 코드를 보여 준다. 시계를 만드는 kernel인 `ComputeLife.lifePerIdx`는 버퍼 접근 메서드로 작성되어 있지만, code reflection 덕분에 그냥 Java 코드처럼 보인다.

   ```java
   public static void lifePerIdx(int idx, Control control, CellGrid cellGrid) {
       int w = cellGrid.width();
       int h = cellGrid.height();
       int from = control.from();
       int to = control.to();
       int x = idx % w;
       int y = idx / w;

       byte cell = cellGrid.array(idx + from);
       if (x > 0 && x < (w - 1) && y > 0 && y < (h - 1)) { // passports please
           int count =
                   val(cellGrid, from, w, x - 1, y - 1)
                 + val(cellGrid, from, w, x - 1, y + 0)
                 ...
                 + val(cellGrid, from, w, x + 1, y + 1);
           cell = ((count == 3) || ((count == 2) && (cell == ALIVE))) ? ALIVE : DEAD;// B3/S23.
       }
       cellGrid.array(idx + to, cell);
   }
   ```

   이 부분을 주석 처리하고, 아래에 주석으로 준비해 둔 array view 버전을 살린다. 추가 메서드와 포인터 연산 대신 버퍼를 평범한 2D 배열처럼 쓴다.

   ```java
   byte[][] bytes = cellGrid.arrayView();
   byte cell = bytes[x+from][y];
   if (x > 0 && x < (w - 1) && y > 0 && y < (h - 1)) { // passports please
       int count =
               (bytes[x - 1 + from][y - 1] & 1)
             + (bytes[x - 1 + from][y + 0] & 1)
             + (bytes[x - 1 + from][y + 1] & 1)
             + (bytes[x + 0 + from][y - 1] & 1)
             + (bytes[x + 0 + from][y + 1] & 1)
             + (bytes[x + 1 + from][y - 1] & 1)
             + (bytes[x + 1 + from][y + 0] & 1)
             + (bytes[x + 1 + from][y + 1] & 1);
       cell = ((count == 3) || ((count == 2) && (cell == ALIVE))) ? ALIVE : DEAD;// B3/S23.
   }
   bytes[x+to][y] = cell;
   ```

   HAT 백엔드 전체를 다시 컴파일한 뒤 실행하면, 커널 작성 방식이 완전히 달라졌음에도 예제는 이전과 똑같이 동작한다.

## 앞으로의 계획 [37:54]

결론 슬라이드는 두 가지로 정리된다.

- code reflection은 Java 코드를 변환하는 강력한 도구다. 외부 프로그래밍 모델로 번역하거나 바이트코드로 실행할 수 있고, code model을 분석해 최적화를 찾고 만들어 낼 수 있다.
- HAT는 code reflection이 Java의 영역을 외부 프로그래밍 모델로 넓히는 힘을 보여 준다. 병렬 프로그램을 Java로도, 가속기에서도 효율적으로 실행할 수 있다. 특히 Java로 디버깅·테스트할 수 있다는 점은 비슷한 구현들과 비교해 큰 장점이다. 또 code reflection 덕분에 HAT 안에서 Java 구성 요소와 문법을 그대로 쓸 수 있다.

향후 계획은 다음과 같다.

**Code reflection**
- incubation을 거쳐 정식 공개로 나아가고 있다.
- 새 기능: 패턴 매칭, code model 질의(querying) 등
- 분석, 변환, 시각화를 위한 추가 툴링. 외부 기여도 받는다.
- `@Reflect` 애노테이션의 대안: 언어 기능이 되는 것을 목표로 하므로, 언젠가 애노테이션이 사라질 수 있다.

**HAT**: 견고한 dialect로 강력하고 효율적인 kernel을 지원하는 방향을 탐색 중이다.
- local memory와 shared memory 활용
- code model을 위한 자체 툴링 확장
- dialect와 code reflection으로 더 많은 GPU 타입 지원: 다양한 vector 타입, tensor, tile 등

같은 날 이어지는 관련 세션으로 "Under the HAT: Empowering GPU Acceleration for Java..."(14:00), "Writing GPU-Ready AI Models in Pure Java with Babylon..."(16:00), "Integrating ONNX for Generative AI LLMs in Java..."(17:00)가 소개되었다.

## Q&A [39:59]

**Q. (질문 음성이 녹음되지 않음. 답변으로 미루어 인라이닝 대신 호출 간 버퍼-파라미터 매핑을 유지하는 방식을 고려했는지 묻는 질문으로 보인다.)**
A. 고려해 봤다. 다만 code model은 백엔드의 다른 부분에서 수정되거나 변환될 수 있어서, 미리 만들어 둔 매핑이 금방 낡는다. 나중에 존재하지 않는 대상을 참조하게 될 수 있다. 인라이닝하면 이런 문제를 피할 수 있다.

**Q. (질문 음성 불명확. custom operation의 용도에 관한 질문으로 보인다.)**
A. custom operation은 특화된 백엔드용 코드를 쉽게 작성하게 해 준다. HAT에서는 가속기·GPU 전용 구성 요소를 Java에서 그대로 쓸 수 있게 해 주므로, 프로그래머가 별도의 수고 없이 평범한 Java로 코딩하면 변환된다. dialect를 만드는 데 특히 좋고, HAT나 ONNX 등 Java를 번역하려는 다른 백엔드에도 꽤 유용하다. 이어진 다른 질문에는 "현재는 지원하지 않지만 고려할 만하다"고 답했다.

**Q. CUDA에서는 블록과 스레드 수를 정해 kernel을 launch한다. 1차원이 아니라 3차원 배열이라면 Babylon에서는 실행 차원을 어떻게 지정하나?**
A. HAT kernel의 작업 공간(work space)은 사용자가 정할 수 있다. 자세한 내용은 Hans의 발표(Under the HAT)에서 깊게 다룬다. 기본적으로 kernel 디스패치, 작업 공간 결정 등 디바이스 관련 일은 HAT 백엔드가 처리한다. 질문자는 하드웨어에 어떻게 매핑하느냐가 성능을 크게 좌우하며 그것이 프로그래머의 요령이라고 덧붙였고, 발표자도 동의했다.

## 정리

- code reflection은 `@Reflect`가 붙은 메서드·람다를 SSA 형태의 불변 트리인 code model로 노출한다. AST보다 다루기 쉽고 바이트코드보다 정보가 풍부한 중간 지점이라 변환과 번역에 알맞다.
- code model은 순회·생성·변환할 수 있고, `Op`를 상속한 custom operation을 모아 HAT dialect 같은 도메인 전용 dialect를 만들 수 있다.
- HAT의 array view는 사용자에게 `bytes[x][y]` 같은 일반 배열 문법을 주고, 백엔드에서는 array load/store를 getter/setter invoke나 `HATPtrLoadOp` 같은 pointer op로 바꿔 기존과 같은 디바이스 코드를 만든다.
- buffer tagging은 kernel이 호출하는 메서드를 인라이닝(return 지점 통합)한 뒤 invoke를 분석해 RO/RW/WO를 자동으로 판정한다. 번역 없이 분석만으로도 최적화가 가능하다는 사례다.
- Game of Life 데모에서 `HAT=MINIMIZE_COPIES`로 버퍼 전송을 줄이자 같은 OpenCL 백엔드에서 성능이 약 두 배가 되었다. GPU 오프로딩에서는 kernel 자체만큼 데이터 이동 비용이 중요하다.
- kernel을 Java 백엔드로도 실행해 디버깅할 수 있다는 점이 HAT의 실무적 강점이다. code reflection은 incubation을 앞두고 있고 외부 기여도 열려 있다.
