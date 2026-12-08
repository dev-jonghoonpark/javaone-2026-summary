---
index: 24
id: 92kiWnObur8
title: "Under the HAT: Empowering GPU Acceleration for Java"
title_ko: "HAT의 내부: Java를 위한 GPU 가속"
speakers: ["Juan Fumero (Oracle)"]
type: talk
category: runtime
tags: ["HAT", "Project Babylon", "Code Reflection", "GPU", "CUDA", "OpenCL", "Panama", "Flash Attention", "Matrix Multiplication"]
tldr: "Babylon의 code reflection과 Panama FFM 위에 만든 HAT(Heterogeneous Accelerator Toolkit)로 Java 코드를 CUDA/OpenCL로 변환해 GPU에서 실행하는 프로그래밍 모델을 설명하고, flash attention과 행렬 곱 사례에서 cuBLAS에 근접한 성능을 보여준다."
---

## 한눈에 보기
Oracle Java Core Libraries 팀의 Juan Fumero가 Project Babylon의 GPU 백엔드인 HAT를 소개한 세션이다. Java는 "write once, run anywhere" 덕분에 서버와 클라우드에서 강하지만, 가속기 영역에서는 네이티브 라이브러리나 별도 프로그래밍 모델을 강요받아 왔다. Sumatra, Aparapi, TornadoVM 등 기존 시도는 추상화 때문에 성능을 일부 포기했지만, HAT는 code reflection으로 코드를 직접 변환하고 데이터 이동까지 오케스트레이션해 "네이티브만큼 빠르게"를 목표로 한다. kernel/compute/application 세 계층의 프로그래밍 모델, MLIR에서 영향을 받은 dialect 기반 변환을 설명하고, flash attention 데모와 DFT, 행렬 곱 사례 연구로 성능을 검증한다.

## 주요 내용
### Code Reflection 3분 요약 [02:07]
- Babylon은 (1) Java 메서드와 lambda의 심볼릭 표현인 code model을 만드는 code reflection API, (2) GPU 백엔드인 HAT로 구성된다.
- `@Reflect`를 붙이면 javac가 code model을 생성해 class 파일에 저장하고, 런타임에 조회·분석·변환·코드 생성할 수 있다. code model은 각 요소가 고유 ID를 갖는 SSA에 가까운 형태다.
- 예: 곱셈과 덧셈을 FMA 연산으로 바꾸는 변환. HAT는 이런 변환을 계속 활용해 CUDA/OpenCL 모델에 맞춘다.
- 응용 예: LINQ 스타일 쿼리, 자동 미분, ONNX Runtime 연동, GPU 프론트엔드. code reflection은 incubator를 위한 JEP가 제출된 상태다.

### 왜 GPU이며 기존 시도와 무엇이 다른가 [06:16]
- GPU는 AI/ML뿐 아니라 HPC, n-body/물리 시뮬레이션, 빅데이터에도 쓰인다. Sumatra 이후 Panama와 code reflection으로 다시 도전할 기회가 생겼다.
- 기존 프로젝트: Sumatra(Oracle), Aparapi(AMD), IBM의 GPU용 JIT, NVIDIA의 연구 프로젝트, TornadoVM(여러 kernel을 compute graph로 분석). 대부분 단일 kernel 가속 중심이고 추상화로 성능을 일부 포기했다.
- LLM 같은 영역에서는 "Java보다 조금 빠른 것"으로는 부족하고 네이티브 수준 성능이 필요하다.
- 실행 흐름: Java 프로그램 중 병렬화 가능한 부분 → engine(변환, 최적화, 코드 생성, 데이터·실행 오케스트레이션) → OpenCL/CUDA/SPIR-V 소스 → 드라이버가 바이너리로 컴파일. 과제는 병렬성 표현, 변환·최적화, 벤더 중립성이다.

### HAT 구성과 생태계 내 위치 [14:38]
- kernel 프로그래밍 API, 여러 kernel을 묶는 compute graph API, 사용자 정의 데이터 타입을 위한 interface 기반 데이터 추상화(iface), pluggable backend(CUDA, OpenCL, Java)를 제공한다.
- Java 백엔드는 IDE 안에서 디버깅할 수 있게 해 주며(CUDA/OpenCL 디버깅은 매우 어렵다), 프로그래밍 모델이 Vector API와 잘 맞는다. Metal, XLA 등 백엔드 확장을 환영한다.
- 데이터는 Panama FFM으로 off-heap에 둔다. "Java 애플리케이션은 항상 CPU에서 실행되는 HAT 애플리케이션"이라는 관점을 제시한다.

### 프로그래밍 모델: 벡터 곱 예제 [18:52]
- 루프 본문을 반복 1회 분량의 메서드로 분리하고, GPU에서는 스레드 하나가 반복 하나를 맡는다.
- kernel 메서드는 `@Reflect`를 붙이고 `KernelContext`(thread ID, global/local index, barrier, block 정보)와 `F32Array` 같은 off-heap 타입을 받는다. 스레드 수가 데이터보다 많을 수 있으므로 `if (index < size)` 가드를 프로그래머가 넣는다.
- compute 메서드는 `ComputeContext`로 kernel 실행 그래프와 1D/2D/3D ND range, 파티션을 정의한다. code reflection으로 데이터 흐름을 분석해 전송을 최소화한다.
- 실행은 `Accelerator` 객체(CUDA 또는 OpenCL 백엔드)에 lambda로 compute를 넘기며, 데이터는 타입별 factory 메서드로 할당한다.
- kernel 계층은 문법상 Java지만 의미상으로는 GPU용 DSL이고, compute 계층은 재귀 금지 등 제약된 Java이며, 애플리케이션 계층은 일반 Java다.

### GPU 메모리 계층 활용 [28:15]
- global memory, L2, SM(streaming multiprocessor)별 L1/shared memory, register, constant memory 구조를 설명한다.
- HAT는 현재 global과 shared memory 배치를 지원한다. `MappableIface`를 상속한 타입은 global memory로, non-mappable 타입은 shared/private memory로 보낸다.

### 데모: Flash Attention [30:22]
- LLM self-attention의 최적화 기법인 flash attention(tiling, shared memory, matmul과 softmax 융합)을 Apple Silicon에서 OpenCL 백엔드로 실행했다(context size 2048, 각 10회).
- Java 순차 실행 약 600ms, parallel stream은 조금 빠름, HAT flash attention FP32는 약 12ms, FP16은 10ms 미만이었다. 순차 대비 약 60배, parallel stream 대비 약 5~6배 빠르다.
- show code 플래그로 자동 생성된 저수준 OpenCL 코드를, info 플래그로 사용한 장치(Apple GPU)를 확인했다.

### 내부 구조: Dialect 변환 [34:37]
- MLIR(특히 GPU dialect)의 영향을 받은 HAT dialect로 기본 code model에 thread 접근, barrier, 메모리 영역, FP16 같은 특수 타입, vector 연산을 추가한다.
- 예: `kc.liy` 같은 필드 접근을 단계적인 "dialectify" 변환으로 local index 연산으로 바꾼 뒤 효율적인 코드를 생성한다. dialect를 확정해 새 백엔드 개발자에게 제공하는 것이 목표다.

### 사례 연구 1: 사용자 정의 타입의 비용 (DFT) [38:47]
- complex number 배열을 사용자 정의 타입으로 표현한 경우와 실수부/허수부 배열로 분해한 경우를 OCI A10 GPU에서 비교했다. end-to-end 성능은 동일했다.
- kernel만 보면 큰 입력에서 분해 버전이 약 1% 빨랐다. NVIDIA Nsight Compute(ncu)로 분석한 결과 global memory 포인터 로드 한 줄이 0.7% 차이를 만들었다(약 0.5ms). code reflection 변환으로 private/shared memory로 옮겨 해결할 수 있다.

### 사례 연구 2: 행렬 곱 vs cuBLAS [43:02]
- 1K x 1K 기준 단계별 최적화 결과: parallel stream 약 7 GFLOPS → HAT 1D range 22 GFLOPS → 2D range 200 GFLOPS → 인덱스 교환(coalesced access) 약 1 TFLOPS → shared memory + loop tiling 1.3 TFLOPS → register tiling 5.7 TFLOPS → FP16 7.6 TFLOPS. cuBLAS(FP32)는 8.9 TFLOPS였다(ncu의 주파수 고정과 캐시 flush 조건).
- CUDA event로 측정하면 HAT FP32 10 TFLOPS 대 cuBLAS 12.7 TFLOPS, FP16은 14 TFLOPS까지 나왔다.
- 더 큰 행렬에서는 HAT가 cuBLAS의 약 60% 수준이며, 아직 tensor core나 warp 연산을 쓰지 않아 개선 여지가 있다.

## 인상적인 포인트
- 순수 Java로 작성한 행렬 곱이 CPU 7 GFLOPS에서 GPU 10 TFLOPS 이상까지 올라가 cuBLAS에 근접했다. "It's low-level, but it's written in Java."
- flash attention이 Java 순차 실행 600ms에서 HAT FP16 10ms 미만으로 줄었다.
- Java 백엔드를 두어 GPU kernel을 IDE에서 디버깅할 수 있다는 점. GPU 개발의 큰 고통을 정면으로 겨냥한다.
- CUDA를 생성하기 때문에 ncu 같은 NVIDIA 도구로 생성 코드를 그대로 프로파일링할 수 있다.

## 실무 적용 포인트
- GPU 가속을 고려한다면 루프 본문을 "반복 1회 단위의 순수 메서드"로 분리하고 입출력을 파라미터로 받는 구조로 먼저 리팩터링해 두자.
- Babylon 저장소의 code reflection 예제와 HAT 예제(행렬 곱 단계별 최적화 글 포함)로 실험해 보고 메일링 리스트로 피드백하자.
- GPU 성능은 kernel뿐 아니라 데이터 이동과 메모리 계층(coalescing, shared memory, tiling)에 크게 좌우된다. 최적화 순서를 이 사례처럼 단계적으로 측정하자.
- 정밀도 요구가 허용된다면 FP16 같은 저정밀 타입으로 추가 성능을 얻을 수 있다.
