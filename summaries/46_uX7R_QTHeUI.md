---
index: 46
id: uX7R_QTHeUI
title: "Reflecting on HAT: A Project Babylon Case Study"
title_ko: "HAT 돌아보기: Project Babylon 사례 연구"
speakers: ["Ruby Chen"]
type: talk
category: runtime
tags: ["Project Babylon", "Code Reflection", "HAT", "GPU", "CUDA", "OpenCL", "Panama FFM", "Code Model"]
tldr: "Project Babylon의 code reflection이 만드는 code model의 구조와 변환 방법을 설명하고, HAT가 이를 이용해 array view로 Java다운 GPU 커널 작성을 지원하고 인라이닝 기반 buffer tagging으로 데이터 전송을 줄여 성능을 약 두 배로 높인 사례를 보여 준다."
---

## 한눈에 보기
Java는 강력하지만 GPU처럼 수많은 스레드를 가진 가속기에 직접 접근하지 못하고, CUDA를 직접 짜고 JNI로 호출하는 방식은 플랫폼 독립적이지 않다. Ruby Chen은 Project Babylon의 code reflection이 Java 메서드와 람다를 SSA 형태의 불변 트리인 code model로 표현해 순회·생성·변환할 수 있게 한다고 설명한다. HAT(Heterogeneous Accelerator Toolkit)는 이 code model을 이용해 Java 커널을 CUDA나 OpenCL로 변환하는데, 발표는 두 가지 사례를 깊이 다룬다. 하나는 일반 배열 문법으로 off-heap 버퍼를 다루게 해 주는 array view 변환이고, 다른 하나는 인라이닝 후 버퍼 접근을 분석해 read/write 태그를 자동으로 붙이는 buffer tagging이다. Game of Life 데모에서 OpenCL 백엔드에 버퍼 최소화를 켜자 성능이 약 두 배가 되었다.

## 주요 내용
### Code Reflection과 Code Model [02:05]
- Project Babylon이 도입하는 Java 확장으로 JEP 진행 중이며 incubation을 준비하고 있다
- `@Reflect`를 붙인 메서드와 람다에 대해 code model 생성. SSA 형태의 불변 트리이며 MLIR과 LLVM 계열 컴파일러에서 영감을 받았다
- 컴파일 과정에서 AST와 바이트코드 사이에 위치한다. AST는 구문 노이즈가 많고 너무 고수준이며, 바이트코드는 char/short가 int가 되고 루프가 goto가 되는 등 정보가 사라져 너무 저수준이다. code model은 그 중간인 "Goldilocks" 지점
- 구성 요소: operation(루트는 `FuncOp`), body, block(SSA basic block과 유사하며 return, branch 같은 terminating op로 끝나고 파라미터를 가짐). 각 op의 결과는 `%` 값으로 이후 op에서 참조
- 접근: `Method` 인스턴스를 얻어 code reflection에 넘기면 `FuncOp`를 반환. `elements()` 스트림으로 순회하고 특정 op 타입만 필터링 가능
- 생성: builder로 body를 만들고 block builder에 op를 추가하며, 구조적 정합성(각 block이 terminating op로 끝나는지)을 검사
- 변환: 입력 모델을 순회하면서 규칙에 따라 새 모델을 만든다. 로깅 삽입, 외부 프로그래밍 모델 변환, 미분 가능 프로그래밍, LINQ 스타일 쿼리, ONNX, GPU 프로그래밍 등에 활용

### HAT 개요와 프로그래밍 모델 [10:26]
- Heterogeneous(다양한 디바이스와 언어), Accelerator(GPU, CPU, FPGA), Toolkit(라이브러리)
- Panama FFM과 Babylon을 기반으로 Java 코드를 CUDA, OpenCL 등으로 변환해 실행. Java가 AI와 GPU 컴퓨팅에서 경쟁력 있음을 보이는 것이 목표 중 하나
- 플러그형 백엔드: CUDA, OpenCL 런타임을 지원하고 과거에는 PTX, SPIR-V, HIP도 지원했다. 사용자가 백엔드를 직접 만들 수 있고, Java로도 커널을 실행할 수 있어 디버깅에 유용
- 세 계층: 각 스레드에서 실행되는 kernel 메서드(`@Reflect`, `KernelContext`, `S32Array` 같은 배열 클래스), ND range로 커널을 디스패치하는 compute 메서드(역시 reflect해 커널 간 최적화 지점 노출), accelerator와 전역 배열을 만드는 일반 Java 코드(`@Reflect` 불필요)

### 사례 1: Array View [16:42]
- HAT 버퍼는 디바이스가 최적의 공간에 메모리를 할당하고 GC를 피할 수 있도록 off-heap에 둔다. Panama의 `MemorySegment`와 `MemoryLayout`에 묶인 인터페이스 메서드로 접근
- 메서드 호출과 포인터 연산 때문에 코드가 장황하고 디버깅이 어렵다. 일반 Java 배열 문법(`arr[i][j]`)으로 쓰고 싶다
- 사용자에게는 배열처럼 보이게 하고 백엔드에서는 배열 load/store op를 getter/setter invoke op로 바꾸는 "작은 거짓말"
- 변환 과정: kernel context를 읽는 var load나 field load는 그대로 복사하고, array load를 만나면 필요 시 int 인덱스를 long으로 바꾸는 conversion op를 추가한 뒤, reflection으로 맞는 getter/setter를 찾아 invoke op를 만들고 결과를 매핑
- 2D 배열에서는 모델이 지나치게 커진다. 그래서 `Op`를 상속한 custom operation인 pointer op로 배열, 인덱스, load/store 여부를 한 op에 담는다. 이런 custom op의 모음이 HAT dialect이며 vector op 등도 포함
- array load에서 operand를 따라 거꾸로 그래프를 순회해 모든 인덱스를 모은 뒤 pointer op를 만들고, 결과적으로 array view를 쓰지 않았을 때와 같은 디바이스 코드가 생성된다

### 사례 2: 인라이닝과 Buffer Tagging [26:07]
- 가속기와의 데이터 전송은 매우 비싸므로 버퍼를 read only(디바이스로 한 번), read write(양방향), write only(디바이스에서 한 번)로 태그해 전송을 최소화
- 수동 태깅은 실수하기 쉬워 자동화가 필요하다. 커널이 다른 메서드에 버퍼를 넘기면 호출을 따라가며 파라미터 매핑을 해야 해서 번거롭다
- 해법은 호출된 메서드를 커널에 인라이닝해 한 번에 분석하는 것. return이 여러 개인 callee는 새 return block을 만들고 기존 return을 그 block으로의 branch로 바꿔 진입점과 출구를 하나로 통일
- 인라이닝된 모델에서 invoke op를 순회하며, 결과가 있으면 load, 없으면 store로 판단하고 operand를 거꾸로 따라가 어느 버퍼인지 찾아 맵에 태그(read 후 write면 read write로 갱신)
- HAT의 minimize copies 옵션이 태깅 결과를 백엔드로 넘긴다. 번역 없이도 code model 분석만으로 최적화를 얻을 수 있다는 사례

### 데모: Game of Life [33:33]
- Conway의 Game of Life로 만든 시계 예제. Java 순차 백엔드는 매우 느리다
- OpenCL 백엔드로 바꾸자 크게 빨라졌고, buffer tagging(minimize)을 켜자 다시 약 두 배 성능
- 커널 코드를 버퍼 메서드 호출에서 2D array view 문법으로 바꿔 재컴파일해도 동일하게 동작

### 향후 계획과 Q&A [37:54]
- Code reflection: incubation과 정식 공개를 향해 진행, 패턴 매칭과 code model 쿼리, 분석·변환·시각화 도구 추가 예정. 외부 기여 환영. `@Reflect` 어노테이션은 언어 기능으로 바뀌는 것이 목표
- HAT: local/shared memory 활용, 자체 도구 확장, vector, tensor, tile 등 더 많은 디바이스 타입을 dialect로 지원
- 인라이닝을 택한 이유: 백엔드의 다른 단계가 code model을 계속 변환하므로 기존 매핑이 쉽게 낡아 버린다
- 커널 실행 차원(work space)은 ND range로 지정하고 디스패치는 HAT 백엔드가 처리한다

## 인상적인 포인트
- code model은 AST(너무 고수준)와 바이트코드(너무 저수준) 사이의 "Goldilocks" 표현이라는 설명
- array view는 사용자에게 배열처럼 보여 주고 뒤에서 메서드 호출로 바꾸는 "little white lie"라는 표현
- buffer tagging만으로 OpenCL 백엔드 성능이 약 두 배가 된 Game of Life 데모
- Java 백엔드로 커널을 실행해 디버깅과 테스트를 할 수 있다는 점이 비슷한 다른 구현 대비 큰 장점이라는 평가

## 실무 적용 포인트
- GPU 연산을 Java에서 시도하려면 Babylon 저장소의 HAT 예제(Game of Life, 행렬 곱 등)로 시작하고, 먼저 Java 백엔드에서 커널을 디버깅한다
- 가속기 성능은 커널 연산보다 호스트와 디바이스 간 데이터 전송에 좌우되는 경우가 많으므로 버퍼 접근 유형을 명확히 하는 것이 중요하다
- code reflection API는 GPU 외에도 로깅 삽입, 쿼리 변환, ONNX 모델링 같은 코드 변환 도구에 쓸 수 있으니 incubation 단계에서 미리 실험하고 피드백을 준다
