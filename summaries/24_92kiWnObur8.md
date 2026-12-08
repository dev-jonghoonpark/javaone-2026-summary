---
index: 24
id: 92kiWnObur8
title: "Under the HAT: Empowering GPU Acceleration for Java"
title_ko: "HAT의 내부: Java를 위한 GPU 가속"
speakers: ["Juan Fumero (Oracle)"]
type: talk
category: runtime
tags: ["HAT", "Project Babylon", "Code Reflection", "GPU", "CUDA", "OpenCL", "Panama FFM", "Matrix Multiplication"]
tldr: "Babylon의 code reflection과 Panama FFM 위에 만든 HAT(Heterogeneous Accelerator Toolkit)는 Java 메서드를 CUDA/OpenCL 코드로 변환하고 데이터 이동까지 관리한다. Apple M4에서 flash attention이 Java 순차 실행보다 약 60배 빨랐고, NVIDIA A10 행렬 곱에서는 Java로 쓴 커널이 cuBLAS에 근접하는 성능을 냈다."
---

## 개요

발표자 Juan Fumero는 Oracle Java Platform Group의 Java Core Libraries 팀 소속 Consulting Member of Technical Staff다. 문제의식은 이렇다. Java는 "write once, run anywhere" 덕분에 서버·클라우드·엔터프라이즈에서는 강하지만, GPU 같은 가속기로 가면 사실상 쓸 수 없는 언어가 된다. 개발자는 네이티브 라이브러리를 호출하거나 Java 환경과 네이티브 환경이라는 두 개의 프로그래밍 모델을 오가야 한다. Project Panama(FFM)와 Project Babylon(code reflection)이 등장하면서 Java 코드에서 외부 프로그래밍 모델을 훨씬 쉽게 겨냥할 수 있게 되었고, 그 결과물이 HAT다.

발표는 여섯 부분으로 구성된다. code reflection 3분 요약, HAT 소개, HAT 프로그래밍 모델(예제와 실행 방법 포함), 사용자 정의 데이터 구조의 비용을 측정한 사례 연구, cuBLAS와 행렬 곱 성능을 비교한 사례 연구, 결론 순이다. 중간에 flash attention 데모로 생성된 OpenCL 코드와 실행 장치를 직접 보여준다.

결론은 이렇다. HAT는 API부터 코드 생성까지 소프트웨어 스택 전체를 다루고, 사용자 정의 데이터 구조의 비용은 거의 없으며, 행렬 곱은 CPU 7 GFLOP/s에서 GPU 14 TFLOP/s까지 끌어올릴 수 있다. code reflection 자체는 GPU 부분을 뺀 채로 incubation을 준비하고 있다.

## Code Reflection 3분 요약 [02:07]

Babylon은 크게 두 가지를 제공한다. 첫째는 향상된 reflection API다. Java 메서드와 lambda의 심볼릭 표현, 즉 **code model**을 만들고 이를 분석·조작·변환하거나 외부 프로그래밍 모델용 코드를 생성할 수 있다. 둘째가 GPU 백엔드인 HAT다.

예제는 세 개의 float를 받아 곱셈과 덧셈을 하는 단순한 메서드다.

```java
@Reflect
float compute(float a, float b, float c) {
    return a * b + c;
}
```

`@Reflect` 어노테이션은 javac에게 이 메서드의 code model을 만들어 class 파일에 저장하라고 지시한다. 런타임에 class 파일에서 code model을 꺼내 원하는 처리를 하면 된다. 생성된 code model은 다음과 같다.

```
func @"compute" (%0 : java.type:"float", %1 : java.type:"float", %2 : java.type:"float")java.type:"float" -> {
    %3 : Var<java.type:"float"> = var %0 @"a"
    %4 : Var<java.type:"float"> = var %1 @"b"
    %5 : Var<java.type:"float"> = var %2 @"c"
    %6 : java.type:"float" = var.load %3
    %7 : java.type:"float" = var.load %4
    %8 : java.type:"float" = mul %6 %7
    %9 : java.type:"float" = var.load %5
    %10 : java.type:"float" = add %8 %9
    return %10
};
```

처음 보면 위압적이지만 구조는 단순하다. 메서드 이름과 같은 함수 `compute`가 있고, 파라미터 `%0`, `%1`, `%2`가 a, b, c에 대응한다. 모든 요소가 고유 ID를 가지며 SSA 표현에 가깝다. 변수 선언(`var`)에서 원래 이름이 보이고, 그 사이에 load와 실제 연산(`mul`, `add`)이 있다.

흥미로운 부분은 변환이다. `mul`과 `add` 조합을 찾아 FMA(fused multiply-add) 연산 하나로 바꾸는 작은 최적화를 하면 `%9 : java.type:"float" = fma %6 %7 %8`이 들어간 새 code model이 나온다. HAT는 이런 변환 전략을 계속 써서 Java 코드를 CUDA나 OpenCL 프로그래밍 모델에 맞춘다. 이 예제는 Babylon 저장소의 example suite에 있고 다음과 같이 실행한다. IDE에서 단계별로 디버깅하며 따라가기 좋다.

```bash
$ java --add-modules jdk.incubator.code \
    -cp target/crsamples-1.0-SNAPSHOT.jar \
    oracle.code.samples.DialectFMAOp
```

code reflection은 GPU 말고도 쓰임새가 많다. Paul Sandoz는 Java 안에 LINQ 같은 언어를 만드는 글과 자동 미분 글을 썼고, 동료 Adam은 ONNX Runtime 연동을 만들었다. 같은 날 "Java and AI", "Reflecting on HAT: A Project Babylon Case Study", "Writing GPU-Ready AI Models in Pure Java with Babylon", "Integrating ONNX for Generative AI LLMs in Java" 세션이 관련 주제를 다뤘다.

code reflection은 JEP 8361105 "Code reflection (Incubator)" 초안으로 제출된 상태다(Owner: Paul Sandoz, Status: Submitted, Component: core-libs). 확정된 일정은 없지만 첫 incubation을 목표로 작업 중이며, 코드는 GitHub `openjdk/babylon`에, 예제는 `code-reflection/cr-examples`에 있다. 참여하려면 babylon-dev 메일링 리스트를 이용하면 된다.

## 왜 GPU이고, 기존 시도와 무엇이 다른가 [06:50]

GPU를 고른 질문은 "code reflection이 GPU 프로그래밍 모델을 지원할 만큼 충분히 좋은가?"였다. GPU 지원은 code reflection의 이상적인 시험대다. 또한 Project Sumatra 이후 Java에서 가속을 다시 시도할 기회이기도 하다. 오늘의 대표 사례는 AI/ML이지만 HPC, n-body·물리 시뮬레이션, 빅데이터 등 GPU의 용도는 LLM보다 훨씬 넓다.

바퀴를 새로 발명하려는 것은 아니다. 기존 프로젝트를 슬라이드에 정리했다.

- Sumatra(Oracle의 OpenJDK 프로젝트)
- Aparapi(AMD에서 시작)
- IBM GPU J9
- RootBeer
- JaBEE
- Marawacc
- TornadoVM(현재 가장 잘 알려진 프로젝트)

발표자의 경험상 이 프로젝트들은 대부분 **커널 하나를 고립된 상태로 가속**하는 데 집중했다. TornadoVM은 한 걸음 더 나아가 여러 커널을 compute graph로 묶어 프로그램 단위로 분석하고 실행했다. 다들 좋은 추상화를 제공했지만 그 대가로 성능 일부를 포기했을 수 있다. 많은 애플리케이션은 GPU에서 돌리기만 해도 Java보다 충분히 빨라지지만, AI 같은 분야에서는 "Java보다 조금 빠른 것"으로는 부족하고 가능하면 네이티브만큼 빨라야 한다. HAT는 더 넓은 프로그램 분석과 고성능을 위한 "extra mile"에 집중하고, 성능을 잃지 않는 새 추상화를 연구한다.

## Java에서 GPU까지의 실행 흐름과 세 가지 과제 [10:05]

여기서 목표는 미리 빌드된 바이너리나 최적화 라이브러리를 호출하는 것이 아니라 **Java 코드 자체를 가속기로 offload**하는 것이다.

![Java에서 GPU 바이너리까지의 흐름과 단계별 과제](../slides/24_92kiWnObur8/13m30s.jpg)

다이어그램은 왼쪽(고수준)에서 오른쪽(저수준)으로 컴파일·실행 흐름을 보여준다.

1. **Single source code(host + device)**: Java 프로그램 전체가 GPU에 맞는 것은 아니다. 순차 실행 부분이 있고, offload하고 싶은 병렬 구간이 있다.
2. **Engine**: 병렬 구간을 받아 변환(transform)·최적화·JIT하고, 코드와 데이터를 오케스트레이션한다. 관리형 런타임에서는 커널을 offload해서 돌리는 것만으로는 성능이 보장되지 않는다. 필요한 데이터만 보내고 실행을 제대로 관리해야 한다. 그래서 engine이 가장 중요한 부분이다.
3. **Device code**: discrete GPU나 integrated GPU용 코드를 만든다. 보통 source-to-source 방식으로 Java를 OpenCL, CUDA, SPIR-V로 바꾼다.
4. **GPU 드라이버의 JIT 컴파일**: 생성된 소스를 드라이버가 최종 바이너리로 컴파일한다. 그래서 engine은 드라이버와도 효율적으로 통신해야 한다.

이 흐름에서 세 가지 과제가 나온다.

- **(1) 병렬성 표현**: 처음부터 GPU를 고려해 설계하지 않은 Java에서 GPU 코드를 어떻게 표현하는가.
- **(2) 코드/데이터 오케스트레이션**: Java 코드를 어떻게 변환하고 최적화하며, 실행을 어떻게 조율하는가.
- **(3) 벤더 중립성과 효율**: NVIDIA나 AMD 한쪽에 종속되지 않으면서 벤더별로 효율적인 코드를 어떻게 생성하는가. Java의 철학처럼 하드웨어에 구애받지 않으면서도 높은 성능을 내야 한다.

여기서는 GPU에 집중하지만 FPGA, TPU 같은 텐서 처리 장치, 향후 RISC-V 코프로세서 등 다른 가속기를 꽂을 수도 있다.

## HAT 구성 요소와 JVM 생태계 내 위치 [14:35]

HAT(Heterogeneous Accelerator Toolkit)는 하드웨어 가속기를 겨냥하는 Java 툴킷이다. 현재 다음을 제공한다.

- **커널 프로그래밍 API**
- **커널 조합 API(compute graph)**: TornadoVM처럼 여러 커널을 묶는다.
- **데이터 추상화 인터페이스(`Iface`)**와 가속기로의 간편한 매핑: 타입 집합을 제한하면 개발자가 그 타입만 써야 해서 적용할 수 있는 애플리케이션이 줄어든다. 사용자 정의 타입을 인터페이스로 표현할 수 있다는 점이 큰 장점이다.
- **pluggable backend**: CUDA(NVIDIA GPU), OpenCL, Java, 그리고 직접 만든 백엔드.

가속기가 아닌 Java 백엔드를 두는 이유는 주로 디버깅이다. CUDA, OpenCL, oneAPI 애플리케이션을 디버깅해 본 사람은 알겠지만 정말 어렵다. IDE와 Java 생태계 안에서 디버깅할 수 있다는 것은 큰 이득이다. 또 HAT 프로그래밍 모델은 Java Vector API와 잘 맞아서 Vector API 기반 Java 백엔드도 가능하다. Metal이나 XLA 같은 백엔드를 개발자가 직접 추가하기를 기대한다.

![HAT가 Java와 JVM 스택에 들어가는 위치](../slides/24_92kiWnObur8/16m45s.jpg)

맨 아래에 CPU와 GPU/가속기 하드웨어가 있고, 그 위에서 JVM이 CPU 실행을 관리한다. 옆에 끼우는 퍼즐 조각이 "Accelerator / Panama FFM Native / Vendor's Runtime"으로, 사람들이 교체하고 확장하기를 바라는 부분이다. 여기에 GPU 드라이버나 Google TPU 드라이버 같은 벤더 런타임과 Panama 네이티브 인터페이스 연결이 들어간다. HAT는 주로 off-heap 타입을 지원한다. 그 위에 병렬성을 표현하고 런타임과 상호작용하는 HAT API가 있고, Panama FFM과 code reflection API 연결은 기본으로 따라온다. 맨 위가 Java/HAT 애플리케이션이다. 발표자는 "Java 애플리케이션은 항상 CPU에서 도는 HAT 애플리케이션"이라고 표현했다. 가속기에서 돌리고 싶으면 HAT API를 쓰면 된다는 뜻이다.

## HAT 프로그래밍 모델: 벡터 곱셈 "HATify" [18:35]

먼저 단서가 붙었다. HAT는 계속 발전 중이고 인터페이스도 바뀌고 있다. 이름은 다음 달에 바뀔 수 있지만 핵심 개념은 유지된다. GPU의 hello world인 벡터 곱셈으로 설명한다.

**v1: 평범한 Java.** 입력과 출력은 모두 파라미터로 전달하고 객체를 반환하지 않는다. HAT로 옮기기 쉬운 형태다.

```java
public void vectorMultiplication(float[] a, float[] b, float[] c) {
    for (int i = 0; i < a.length; i++) {
        c[i] = a[i] * b[i];
    }
}
```

**v2: 반복 한 번의 작업을 분리.** 루프 본문을 별도 메서드로 빼내 "반복 한 번에 할 일"을 고립시킨다.

```java
public void compute(int i, float[] a, float[] b, float[] c) {
    c[i] = a[i] * b[i];
}

public void vectorMultiplication(float[] a, float[] b, float[] c) {
    for (int i = 0; i < a.length; i++) {
        compute(i, a, b, c);
    }
}
```

이것이 GPU 프로그래밍 모델로 옮기는 핵심이다. HAT에서는 스레드 하나가 할 일을 표현하고, 보통 스레드 하나를 반복 하나에 대응시킨다. 반드시 그래야 하는 것은 아니지만 GPU에서는 입력 데이터 항목마다 스레드를 하나씩 할당하는 방식이 흔하다. 각 스레드는 독립적으로 실행되고, 실제로는 블록 단위로 lock-step으로 돈다.

**Step 1: 커널 표현.** 스레드당 작업을 표현하는 메서드에 `@Reflect`를 붙인다. HAT 런타임과 컴파일러가 이 code model에서 CUDA나 OpenCL 코드를 생성한다.

```java
@Reflect
public void compute(KernelContext kc, F32Array a, F32Array b, F32Array c) {
    if (kc.gix < arrayA.length()) {
        float valueA = arrayA.array(kc.gix);
        float valueB = arrayB.array(kc.gix);
        arrayC.array(kc.gix, (valueA * valueB));
    }
}
```

- `KernelContext`는 스레드 정보를 제공한다. `kc.gix`(global index)는 "지금 몇 번째 반복을 실행 중인가"와 같다. local index, 스레드 블록, barrier에도 이 객체로 접근한다. CUDA, OpenCL, oneAPI에 익숙하다면 매우 비슷하게 느껴질 것이다.
- `F32Array`는 float 배열을 나타내는 HAT 타입이고 Panama FFM으로 off-heap에 저장된다.
- `if (kc.gix < arrayA.length())` 가드가 필요한 이유는 런타임에 배열 크기와 상관없이 스레드를 몇 개든 띄울 수 있어서다. 1,000개짜리 배열에 실수로 100만 개 스레드를 띄우면 잘못된 메모리에 접근한다. GPU 프로그래밍에서 이 가드는 프로그래머가 직접 넣는다.

**Step 2: 어떤 메서드를 offload할지 정의하는 compute context.** 스레드 수는 `NDRange`로 정한다.

```java
@Reflect
public static void computeContext(ComputeContext cc,
                                  F32Array arrayA,
                                  F32Array arrayB,
                                  F32Array arrayC) {

    // Define how many threads to run
    // In this case, we launch as many threads as data items in arrayA
    NDRange ndRange = NDRange.of(arrayA.length());

    // Launch the kernel (JIT compile + dispatch)
    cc.dispatchKernel(ndRange, kc -> compute(kc, arrayA, arrayB, arrayC));
}
```

compute context도 `@Reflect`가 붙어 있어 code reflection으로 접근할 수 있다. 이 예제는 커널 하나만 띄우지만 실제로는 계산 그래프를 정의하는 곳이고, 여러 커널을 띄울 수 있다. code reflection으로 애플리케이션 전체의 데이터 흐름을 분석해 데이터 전송을 최소화하는 일이 이 블록에서 일어난다. `NDRange`는 1D, 2D, 3D를 지원한다. 벡터처럼 1차원 데이터면 1D 그리드, 원소마다 독립적으로 처리할 수 있는 행렬이면 2D, 볼륨이면 3D를 쓴다. 전역 공간에서 스레드를 나누는 block partition도 지정할 수 있고, 파티션에 따라 성능이 달라진다.

**Step 3: 호출과 데이터 관리.** 나머지는 일반 Java 코드다.

```java
final int size = 1024;
var accelerator = new Accelerator(Backend.CUDA);
var arrayA = F32Array.create(accelerator, size);
var arrayB = F32Array.create(accelerator, size);
var arrayC = F32Array.create(accelerator, size);

accelerator.compute((@Reflect Compute) cc ->
        MyClass.computeContext(cc, arrayA, arrayB, arrayC, size));
```

`Accelerator` 객체에 CUDA나 OpenCL 백엔드를 붙이고, `compute`에 compute context를 호출하는 lambda를 넘긴다. 이 lambda도 code reflection으로 접근할 수 있다. 데이터는 accelerator를 통해 할당하므로 특정 가속기에 묶인다. HAT의 모든 타입에는 Panama로 메모리를 할당하는 팩토리 메서드가 있고, 데이터는 off-heap에 저장된다. 지금은 호스트(CPU) 쪽에 두지만 공유 메모리 시스템이나 discrete GPU에서는 GPU 메모리에 직접 둘 수도 있다.

## 코드는 어디서 실행되는가: 세 계층 [26:20]

![Kernel / Compute / Java application 세 계층](../slides/24_92kiWnObur8/26m45s.jpg)

전체 예제(`ExampleHAT` 클래스)를 세 계층으로 나누면 다음과 같다.

- **Kernel Layer**(`vectorMul`): 가속기에서 실행된다. 문법적으로는 올바른 Java지만 의미적으로는 올바르지 않아도 되고, HAT에서는 실제로 그렇다. Java 안에 일종의 DSL을 만드는 셈이다. 디버깅할 때 말고는 Java에서 실행되지 않고, GPU로 offload되어 dispatch된다.
- **Compute Layer**(`compute`): JVM에서 Java 런타임으로 실행된다. 문법과 의미 모두 올바른 Java지만 제한된 부분집합이다. 예를 들어 재귀는 지원하지 않는다. `@Reflect`로 접근 가능해야 하므로 무엇을 넣을지 주의해야 한다. 이 계층을 offload해 네이티브 코드로 생성할 수도 있고 다른 언어도 가능하지만, 지금은 Java 런타임으로 실행한다.
- **Java application**(`setupAndLaunch`): compute layer를 호출하는 표준 Java이고 호스트 JVM에서 돈다. 전체 예제에서는 `new Accelerator(lookup(), Backend.FIRST)`로 가속기를 잡고 `NDRange.of(Global1D.of(arrayA.length()))`처럼 범위를 지정한다.

## GPU 메모리 계층 활용 [28:30]

![GPU 메모리 계층과 HAT의 MappableIface/NonMappableIface](../slides/24_92kiWnObur8/28m30s.jpg)

GPU에는 VRAM이라고도 부르는 큰 global memory가 있고, 그 위에 L2 캐시, 그리고 여러 SM(Streaming Multiprocessor, NVIDIA 용어)이 있다. SM은 CPU 코어에 해당한다고 보면 된다. SM 안에는 L1 캐시/shared memory, register file, LD/ST, warp scheduler, special unit 같은 기능 장치가 있다.

OpenCL, CUDA, oneAPI에서는 데이터를 GPU로 보내면 global memory에 놓인다. 앞의 `F32Array`가 바로 이곳으로 간다. L1 캐시 옆의 shared memory는 scratchpad 메모리로, 거기 둔 데이터는 장치 밖으로 나가지 않지만 빠르기 때문에 많은 애플리케이션이 활용한다. 읽기 전용 데이터용 constant memory도 있다.

HAT도 사용자 정의 타입을 GPU global memory(memory segment), L1 shared memory, constant memory(진행 중)에 배치할 수 있다. 구분은 인터페이스로 한다.

- `MappableIface`를 확장하면 memory segment와 GPU global memory에 매핑된다.
- `NonMappableIface`를 확장하면 GPU의 private 또는 shared memory에 매핑된다.

GPU 아키텍처를 더 알고 싶다면 Aleksa Gordić의 matmul 블로그 글을 추천했다.

## 데모: Apple M4에서 Flash Attention [31:05]

LLM에서 큰 비중을 차지하는 self-attention을 최적화한 기법이 flash attention이다(arXiv 2205.14135). 핵심은 두 가지다.

- **Tiling**: 입력을 shared memory에 맞게 나눠 계산한다.
- **Operation fusion**: matmul과 softmax를 한 커널에서 처리한다.

발표자는 Apple Silicon M4 노트북에서 OpenCL 백엔드로 실행했다. Apple Silicon의 GPU를 쓰려면 OpenCL 백엔드가 필요하다. LLM 컨텍스트 크기에 해당하는 size는 2048이고, 각 버전을 10번씩 돌린다.

```bash
java @.run ffi-opencl flashattention --size=2048 --iterations=10 --verbose
```

비교한 버전은 Java 순차, Java parallel stream, 최적화 없는 HAT self-attention, HAT flash attention(FP32), HAT flash attention(FP16)이다. 라이브 실행 결과의 평균은 대략 다음과 같다.

| 버전 | 평균 시간 | Java 대비 |
|---|---|---|
| Java Self-Attention(순차) | 약 584 ms | 1x |
| Java Parallel Stream | 약 54 ms | 10.73x |
| HAT Self-Attention | 약 46 ms | 12.72x |
| HAT Flash-Attention(FP32) | 약 13.1 ms | 44.41x |
| HAT Flash-Attention(FP16) | 약 10.0 ms | 58.53x |

parallel stream 대비로는 self-attention 1.19x, flash attention 4.15x, FP16 flash attention 5.46x였다. 같은 HAT 안에서 self-attention 대비 flash attention은 3.5x, FP16은 4.61x다. 발표 슬라이드에 정리된 수치(Java 대비 FP16 62.35x, stream 대비 5.89x)도 비슷한 규모다. 정리하면 end-to-end로 Java 순차보다 약 60배, parallel stream보다 약 5~6배 빠르다.

![Flash attention 데모 요약 슬라이드](../slides/24_92kiWnObur8/35m00s.jpg)

다음으로 `HAT=SHOW_CODE` 환경 변수를 켜면 code reflection으로 자동 생성된 OpenCL 코드가 출력된다. FP16 버전의 커널 시그니처는 `HAT_KERNEL void flashAttentionF16(HAT_GLOBAL_MEM KernelContext_t* kernelContext, HAT_GLOBAL_MEM F16Array_t* Q, ... K, V, O, m, l, int N, int d, float softmaxScale)` 형태다. 본문에서는 `HAT_BIX`, `HAT_LIX`로 블록·로컬 인덱스를 읽고, `blockM = 32`, `blockN = 32`, `headDim = 64`로 타일을 나누고, `HAT_LOCAL_MEM SharedF16Array_t sharedArray`에 Q/K/V를 올린 뒤 `HAT_BARRIER`로 동기화한다. 앞부분에는 `#pragma OPENCL EXTENSION cl_khr_fp16 : enable`, `#define HAT_KERNEL __kernel`, `#define HAT_GLOBAL_MEM __global`, `#define HAT_LOCAL_MEM __local`, `#define HAT_BARRIER barrier(CLK_LOCAL_MEM_FENCE)` 같은 매크로와 bfloat16 변환 함수가 붙는다. 대부분의 Java 개발자가 직접 쓰고 싶지 않을 매우 저수준의 코드를 자동으로 만들어 준다는 점을 보여준다.

이어서 `HAT=SHOW_CODE,INFO`로 `INFO` 플래그를 추가하면 가속 코드가 실행될 때마다 사용한 장치 정보가 출력된다. Platform "Apple", OpenCL 1.2, Device Type GPU, `OpenCLBackend::OpenCLQueue::dispatch`, `numDimensions: 1`, `GLOBAL [2048,1,1]`, `LOCAL [32,1,1]`이 찍혀 노트북의 Apple GPU에서 돌았음을 확인할 수 있었다.

데모 도중 청중이 실행 중에 macOS Activity Monitor로 GPU 사용을 실시간 확인할 수 있느냐고 물었다. 발표자는 지금은 그런 기능이 없지만 확장할 수 있다고 답했다.

## Under the HAT: code reflection과 dialect [35:00]

HAT는 code model을 GPU 컴퓨팅용으로 특화(dialectify)한다. dialect는 하드웨어 가속기를 겨냥한 도메인 특화 code model이라고 보면 된다. MLIR과 그 GPU dialect에서 많은 영향을 받았다. HAT dialect는 code reflection의 기본 code model에 다음을 추가한다.

- GPU 스레드 접근
- GPU barrier
- 가속기의 메모리 계층별 할당(shared, private 등)
- 메모리 계층 간 데이터 접근
- 특수 타입 연산(bfloat16, float16, 명시적 vector 타입)
- vector 연산 등

목표는 개발자가 하드웨어 가속기 백엔드를 만들 수 있는 최소한의 연산 집합을 확정하는 것이다. 새 백엔드를 원하면 이 dialect를 확장하면 된다.

![Java 코드가 HAT dialectify 과정을 거쳐 HAT dialect가 되는 과정](../slides/24_92kiWnObur8/36m20s.jpg)

슬라이드는 행렬 곱 애플리케이션에서 가져온 코드 조각을 예로 든다.

```java
final int linearLocalId = kc.liy * kc.lsx + kc.lix;
final int threadCol = kc.lix;
final int threadRow = kc.liy;

SharedMemory tileA = SharedMemory.createLocal();
SharedMemory tileB = SharedMemory.createLocal();
```

`kc.liy`는 Y 차원의 local index, `kc.lsx`는 X 차원 local size다. dialect를 적용하기 전의 code model에서는 이것들이 `field.load %36 hat.KernelContext::liy:int` 같은 단순한 필드 load로 보이고, `SharedMemory.createLocal`도 일반 메서드 호출(`invoke`)일 뿐이다. 여기에 Array Views, Thread Selection, Barriers, Math Intrinsics, Vector Ops, Vector Lanes, F16/BFloat16 같은 변환을 단계적으로 적용하는 것이 HAT dialectify 과정이다. 결과 code model에서는 local index 접근이 `hat.dialect.HATThreadOp$HAT_LI$HAT_LIY` 같은 dialect 연산이 되고, shared memory 할당은 `hat.dialect.HATMemoryVarOp$HATLocalVarOp`가 된다. 이 형태가 되면 효율적인 코드 생성 방법을 알 수 있다.

## HAT가 Java 개발자에게 주는 가치 [37:55]

1. **pluggable backend 시스템**: 하드웨어 가속기를 겨냥하는 백엔드를 끼울 수 있고 기본 Java 구현이 있다. 자기 백엔드를 만들 때 무엇을 오버라이드하고 확장하면 되는지가 정리된 툴킷이다.
2. **확장 가능한 타입 시스템**: `interface MyType extends MappableIface/NonMappableIface` 형태로 외부 프로그래밍 모델용 타입을 정의하고 가속기의 메모리 계층을 활용한다. shared, global, constant memory는 흔하지만 가속기마다 다른 메모리 영역이 있을 수 있다.
3. **확장 가능한 Java code model(dialect)**: 텐서 유닛이나 RISC-V 가속기 같은 다른 하드웨어로 확장할 수 있다.

## 사례 연구 1: 사용자 정의 데이터 구조의 비용 [39:15]

다른 프로젝트와 비교해 HAT가 가진 차별점은 개발자가 직접 데이터 타입을 조합할 수 있다는 것이다. 그렇다면 이 추상화가 성능 페널티를 주는지 확인해야 한다. 대상은 계산량이 많고 복소수를 핵심으로 쓰는 DFT(Discrete Fourier Transform)다. 복소수는 실수부와 허수부 float의 튜플이다.

```java
// HAT User Defined Types (UDT)
static void dftKernel(
    KernelContext kc,
    ComplexArray input,
    ComplexArray output) {
  ...
  Complex c = input.complex(k);
  sumReal+=(c.real()*cReal)-(c.imag()*cImag);
  sumImag+=(c.real()*cImag)+(c.imag()*cReal);
  ...
}
```

```java
// HAT Separated Arrays (decomposition)
static void dftPlain(
    KernelContext kc,
    F32Array inReal,
    F32Array inImag,
    F32Array outReal,
    F32Array outImag) {
  ...
  sumReal += (inReal.array(k) * cReal)-(inImag.array(k) * cImag);
  sumImag += (inReal.array(k) * cImag)+(inImag.array(k) * cReal);
  ...
}
```

`ComplexArray`는 사용자 정의 타입이고(`Complex c1 = array.complex(i); c1.real(2.1f);`처럼 쓴다), 오른쪽은 HAT가 제공하는 기본 배열 타입으로 구조체를 필드별 배열로 분해한 버전이다. 이 예는 단순하지만 실제 Java 프로그램은 GPU로 옮기고 싶은 더 복잡한 구조를 가진 경우가 많다.

![A10 GPU에서 DFT의 UDT vs Decomposed 성능](../slides/24_92kiWnObur8/40m50s.jpg)

OCI의 NVIDIA A10 GPU(CUDA 백엔드)에서 실행했다. x축은 입력 크기(1k~128k), y축은 Java parallel stream 대비 speedup이다. 두 버전은 1k에서 약 1.2x, 16k에서 약 22x, 128k에서 약 32x로 거의 똑같은 곡선을 그린다. 데이터 복사, 커널 실행, 런타임 오버헤드를 모두 포함한 end-to-end 기준으로는 차이가 없다. 같은 양의 데이터를 주고받으니 예상한 결과다.

커널 시간만 따로 측정하자 흥미로운 결과가 나왔다. 작은·중간 크기에서는 사실상 같았지만, 큰 크기에서는 분해 버전이 약 1% 빨랐다. NVIDIA Nsight Compute(NCU) 프로파일러로 확인하니 다음 줄이 원인이었다.

```c
HAT_GLOBAL_MEM Complex_t* complexInput = &input->complex[(long)k];
```

global memory에서 구조체 포인터를 load하는 이 줄이 0.7% 정도를 차지했다. CUDA를 생성하기 때문에 NVIDIA의 디버깅·프로파일링 도구를 그대로 쓸 수 있다는 점도 장점이다. 절대 시간으로는 약 0.5 ms 차이라서 대부분 무시할 만하지만, 밀리초가 중요한 경우라면 해결해야 한다. code reflection으로 코드를 변환해 이 포인터를 global memory 대신 private이나 shared memory에 두면 피할 수 있다. 아직 구현하지는 않았고, 알고리즘을 다시 설계하면 해결할 수 있다는 것이 결론이다.

## 사례 연구 2: 행렬 곱으로 cuBLAS에 얼마나 다가갈 수 있나 [43:30]

shared memory, private memory, loop tiling, FP16, vector 연산 등 지금까지의 개념을 모두 동원해 네이티브 라이브러리와 얼마나 차이 나는지 측정했다. 비교 대상은 NVIDIA의 선형대수 라이브러리 cuBLAS다. 더 빠른 방법이 아예 없지는 않지만 사실상 가장 빠른 구현으로 볼 수 있다. 행렬 곱은 LLM의 추론과 학습에 많이 쓰이는 핵심 커널이고, 다른 애플리케이션에도 쓸모 있는 고급 구성 요소를 많이 사용한다.

출발점은 평범한 Java 코드다.

```java
static void matmul(F32Array matrixA, F32Array matrixB, F32Array matrixC, final int size) {
    for (int i = 0; i < size; i++) {
        for (int j = 0; j < size; j++) {
            float sum = 0;
            for (int k = 0; k < size; k++) {
                float a = matrixA.array(i * size + k);
                float b = matrixB.array(k * size + j);
                sum += a * b;
            }
            matrixC.array(i * size + j, sum);
        }
    }
}
```

실험 환경은 다음과 같다.

| 항목 | 값 |
|---|---|
| OCI 인스턴스 | BM.GPU.A10 |
| CPU | Intel Xeon Platinum 8358 @ 2.60GHz |
| System RAM | 236 GB |
| GPU | NVIDIA A10 |
| OS / 커널 | Ubuntu 22.04.5 LTS / 6.8.0-1039-oracle |
| NVIDIA Driver / CUDA SDK | 580.105.08 / 13.0.88 |
| Java(Babylon) | 9b1ef462b0a |
| JDK Base | 26.ea.10-open |
| 행렬 크기 | 1024x1024 |

```bash
java @hat/run ffi-cuda \
  matmul \
  --kernel=<VERSION> \
  --iterations=100 \
  --size=<SIZE>
```

최적화 과정은 OpenJDK Babylon 사이트의 글 "hat-matmul"에 프로파일러 정보와 함께 단계별로 정리되어 있고, 발표에서는 요약만 했다.

![NCU로 측정한 단계별 행렬 곱 성능](../slides/24_92kiWnObur8/45m10s.jpg)

NCU로 측정한 결과(GFLOP/s, 높을수록 좋음)는 다음과 같다.

| 버전 | 설명 | GFLOP/s | 시간 |
|---|---|---|---|
| Streams(CPU) | Java parallel stream | 7.182 | 299 ms |
| HAT-1D | 1D range로 직접 포팅 | 22.42 | 95 ms (+3x) |
| HAT-2D | 2D range | 237.3 | 9 ms (+10x) |
| HAT-2DLI | X/Y 인덱스 교환(loop interchange)으로 global memory coalescing 개선 | 980.6 | 2.1 ms (+4x) |
| HAT-2DSM | shared memory + loop tiling | 1302 | 1.6 ms (+1.33x) |
| HAT-2DSMRT | shared memory + register tiling | 5757 | 373 us (+5.8x) |
| HAT-2DSMRT_V | vector 타입 추가 | 5757 | 373 us (+0x) |
| HAT-2DSMRT_16 | FP16 | 7642 | 281 us (+1.32x) |
| cuBLAS | FP32 | 8911 | 244 us |

단계별 의미를 풀면 이렇다. 1D 직접 포팅은 22 GFLOP/s였지만 행렬 곱은 2D로 표현할 수 있어서 2D range로 바꾸자 200 GFLOP/s를 넘었다. 인덱스를 바꾸는 loop interchange로 1 TFLOP/s에 가까워졌다. shared memory와 loop tiling은 global memory의 배열을 shared memory로 복사해 계산하고 결과를 global로 돌려보내는 방식이다. 그다음 단계인 register tiling은 메모리 계층을 한 단계 더 내려가 global에서 shared로, shared에서 private으로 옮기고 private에서 MMA(matrix multiply accumulate)를 계산한 뒤 결과를 global로 보낸다. 이렇게 5.7 TFLOP/s가 나왔다. vector 타입은 이 커널에 다른 문제가 있어 효과가 없었다. FP16은 엄밀히 말하면 FP32인 cuBLAS와 공정한 비교가 아니지만, LLM은 양자화를 허용하므로 실험해 봤고 7.6 TFLOP/s를 얻었다.

NCU는 버전 간 비교에 아주 좋은 도구지만, 정확한 측정을 위해 GPU 클럭을 고정하고 매번 캐시를 flush한다. 클럭을 고정하지 않고 캐시도 flush하지 않는 CUDA events로 측정하면 실제 환경에 더 가까운 수치가 나온다.

![CUDA events로 측정한 행렬 곱 성능](../slides/24_92kiWnObur8/48m25s.jpg)

CUDA events 기준으로는 Streams 7.226, HAT-1D 41.88, HAT-2D 453.7, HAT-2DLI 1745, HAT-2DSM 2467, HAT-2DSM-RT 10030, HAT-2DSM-RT_V 10230, HAT-2DSM-RT-FP16 14070 GFLOP/s이고, cuBLAS는 12790 GFLOP/s다. CPU 7 GFLOP/s에서 GPU 14 TFLOP/s까지 올라간 셈이다. 공정한 비교는 둘 다 FP32인 HAT-2DSM-RT(약 10 TFLOP/s)와 cuBLAS(12.7 TFLOP/s)다. 저수준이긴 해도 Java로 작성한 코드라는 점이 핵심이다.

마지막으로 1024x1024에서 8192x8192까지 행렬을 키워 봐도 추세는 비슷했다. 솔직히 말하면 HAT가 생성한 CUDA 커널은 cuBLAS 성능의 약 60%를 낸다. cuBLAS가 쓰는 명시적 tensor 연산이나 warp 연산을 HAT는 아직 지원하지 않는다. 발표자는 code reflection 덕분에 그 수준에 도달하기가 더 쉬울 것이라고 본다.

## 다음 단계와 결론 [49:40]

향후 계획은 세 가지다.

- code reflection은 GPU 포트를 뺀 채로 incubation 과정에 들어간다.
- 하드웨어 가속기용 dialect와 code reflection 작업을 계속한다.
- 저수준 프로그래밍을 끌어올려 Java에서 GPU 프로그래밍을 활용할 수 있는 추상화를 제공한다.

![Takeaways 슬라이드](../slides/24_92kiWnObur8/49m45s.jpg)

Takeaways 슬라이드는 네 가지로 요약된다. HAT는 API부터 코드 생성까지 소프트웨어 스택 전체를 다룬다. 하드웨어 가속을 위한 확장 가능한 시스템이다. 사례 연구에서 7 GFLOP/s를 14 TFLOP/s로 끌어올렸고 사용자 정의 데이터 추상화의 비용은 최소였다. code reflection만 먼저 incubation을 향해 가고 있다(JEP 8361105). 발표자는 피드백과 제안을 기다린다며 발표를 마쳤다.

## 정리

- HAT는 `@Reflect`로 얻은 code model을 GPU dialect로 변환해 CUDA/OpenCL 소스를 생성하고, Panama FFM으로 off-heap 데이터를 관리하며, compute context 분석으로 데이터 이동까지 오케스트레이션한다. 커널 offload만으로는 성능이 보장되지 않는다는 것이 설계의 출발점이다.
- 프로그래밍 모델은 kernel(GPU에서 실행되는 Java 문법의 DSL), compute(제한된 Java, `NDRange`로 스레드 구성), application(일반 Java) 세 계층이다. CUDA/OpenCL 경험이 있으면 `KernelContext`, global/local index, barrier, shared memory 개념이 그대로 대응된다.
- `MappableIface`/`NonMappableIface`로 사용자 정의 타입을 GPU global memory나 shared/private memory에 둘 수 있다. DFT 실험에서 사용자 정의 타입의 end-to-end 비용은 사실상 0이었고, 큰 입력에서 커널 시간이 약 1%(0.5 ms) 늘어나는 정도였다.
- 생성된 코드가 CUDA이므로 NVIDIA NCU 같은 네이티브 프로파일러를 그대로 쓸 수 있고, Java 백엔드로 IDE 안에서 커널을 디버깅할 수 있다.
- 행렬 곱은 2D range, loop interchange, shared memory tiling, register tiling을 차례로 적용해 Java parallel stream 7 GFLOP/s에서 FP32 약 10 TFLOP/s(FP16 14 TFLOP/s)까지 올라갔다. 1K 행렬에서는 cuBLAS(12.7 TFLOP/s)에 근접했고 큰 행렬까지 보면 약 60% 수준이다. 남은 격차는 tensor core와 warp 연산 미지원에서 온다.
- code reflection은 JEP 8361105로 incubation을 준비 중이지만 HAT는 그 범위에 포함되지 않는다. API와 이름이 계속 바뀌는 실험 단계이니 지금은 Babylon 저장소의 예제와 babylon-dev 메일링 리스트로 따라가는 것이 현실적이다.
