---
index: 3
id: FNM5HeI9QmM
title: "Java in the Age of AI [AtA] Inside Java Podcast 76"
title_ko: "AI 시대의 Java (Ask the Architects, Inside Java Podcast 76)"
speakers: ["Lize Raes (Oracle)", "Paul Sandoz (Oracle)"]
type: podcast
category: runtime
tags: ["Project Babylon", "HAT", "Code Reflection", "GPU", "Panama", "Valhalla", "ONNX"]
tldr: "Java는 AI를 플랫폼에 직접 넣지 않고 Valhalla·Panama·Babylon이라는 빌딩 블록을 제공해 라이브러리가 GPU 실행, 추론, 장기적으로는 학습까지 구현하도록 한다는 Paul Sandoz의 설명."
---

## 한눈에 보기
JavaOne 2026 현장에서 녹음된 Inside Java Podcast "Ask the Architects" 에피소드로, Lize Raes가 Project Babylon 리드 Paul Sandoz와 Java의 AI 지원 전략을 이야기한다. 핵심 메시지는 JDK가 AI 기능을 플랫폼에 직접 내장하지 않고, Valhalla(새 숫자 타입), Panama(네이티브 라이브러리 연동), Babylon(code reflection)을 조합해 라이브러리가 AI 솔루션을 만들 수 있게 한다는 것이다. 대화는 Babylon의 code model과 GPU 라이브러리 HAT의 프로그래밍 모델을 거쳐, 에이전트·추론·학습 영역에서 Java가 어디쯤 와 있는지에 대한 평가로 이어진다. 에이전트 쪽은 이미 강하고, 추론은 점점 덜 고통스러워지는 중이며, 학습은 장기 과제라는 것이 결론이다.

## 주요 내용
### AI를 위한 OpenJDK 프로젝트들 [00:39]
- 목표는 AI를 플랫폼에 넣는 것이 아니라 그 위에 AI 솔루션을 만들 수 있는 역량을 제공하는 것
- Valhalla: 더 많은 숫자 타입을 가능하게 함. 이미 incubating Vector API에 ML에서 많이 쓰는 Float16을 추가했고, 앞으로는 FP8 같은 특수 타입을 사용자가 직접 정의할 수 있게 됨
- Panama: Python처럼 PyTorch 백엔드 등 네이티브 ML 라이브러리에 접근
- Babylon: Java 코드를 추론·변환해 GPU 코드나 ML 모델처럼 플랫폼이 지원하지 않는 형태로 번역

### Project Babylon과 code model [02:50]
- 메서드나 람다에 reflect 어노테이션을 붙이면 javac가 code model을 만들어 class 파일에 저장하고 런타임에 접근 가능
- 고수준 code model에서 출발해 여러 단계의 lowering(code model → code model)을 거쳐 OpenCL C99, CUDA C, SPIR-V 등으로 출력. 어느 단계에서 "lowering 엘리베이터"를 내릴지 선택 가능
- JDK는 변환 메커니즘과 유틸리티만 제공하고, GPU·ML 모델·SQL 변환 자체는 플랫폼에 넣지 않음. "Swiss Army knife" 같은 범용 도구가 목표
- 덜 다뤄진 용례: Java→Java 변환(AOP식 로깅 삽입, 트랜잭션 래핑), 스트림 파이프라인을 효율적인 for 루프로 합치는 stream fusion. Babylon 저장소 테스트에 forward auto-diff 등 다양한 예제가 있음
- 현재 실험 단계라 커스텀 빌드가 필요하며, JEP는 submitted 상태. incubation을 위한 최소 기능 세트로 줄이는 중이고, 출시 시점은 미정

### HAT: Heterogeneous Accelerator Toolkit [08:38]
- Babylon 위에서 GPU 지원을 구현한 라이브러리로, Java 코드를 GPU 코드로 실행. OpenCL C99/CUDA C99를 생성하는 프론트엔드 컴파일러이며 중간 단계 출력 가능
- 프로그래밍 모델은 CUDA와 유사: 반복 간 의존성이 없는 루프를 수십만 개 스레드로 병렬 실행
- 커널 코드 제약: 예외(try-catch) 없음, 재귀 불가, static 메서드 중심의 C 스타일·배열 기반 프로그래밍. Java 의미론을 GPU로 옮기는 변환은 손실이 있지만 기능적으로는 동등
- 제어 흐름은 쓸 수 있지만 분기(divergence)가 생기면 스레드 활용률이 떨어짐

### GPU 프로그래밍을 위한 언어 지원 [10:55]
- 순차 루프에 어노테이션만 붙여 병렬화하는 OpenACC 방식은 택하지 않음. 병렬화를 명시적으로 표현하는 것이 HAT의 방향
- CUDA 같은 저수준 모델뿐 아니라 NVIDIA의 tile 기반 같은 고수준 모델도 Java에서 활용하는 것을 목표로 하며, 여러 벤더의 GPU를 아우르는 크로스플랫폼 지향
- GPU 디버깅이 어렵기 때문에 Java 백엔드에서 먼저 실행해 테스트 가능: 단일 스레드 순차 백엔드와 fork/join 기반 멀티스레드 백엔드. 향후 Vector API를 쓰는 최적화 CPU 백엔드도 가능

### 왜 Java로 AI 워크로드를 돌리나 [15:02]
- Java는 컴퓨팅 플랫폼이고 GPU도 그 일부. 다만 GPU는 특화 영역이라 HotSpot에 넣지 않고 라이브러리가 담당
- HAT를 발판 삼아 ML, HPC, 선형대수 라이브러리를 Java로 만들 수 있음
- 이미 Java 스택을 가진 기업은 병렬화 가능한 일부 코드만 HAT로 옮기고 나머지 자산은 유지 가능. CUDA C 개발자 대신 더 많은 Java 개발자를 활용
- 원리상 FPGA도 백엔드 타깃이 될 수 있음

### Java의 AI 현주소와 앞으로 [17:42]
- 에이전트: LangChain4j, Spring AI 등으로 이미 강한 위치이고 프로덕션에서도 사용 중. 큰 변화보다 마찰 지점을 개선하는 정도
- 추론: 아직 다소 고통스러움. Panama로 ONNX Runtime에 바인딩, Vector API로 CPU에서 직접 모델 구현, HAT로 Java 모델을 GPU에서 실행하는 식의 단계별 선택지. 생태계에서 토크나이저까지 묶은 ONNX 라이브러리도 등장
- 학습: 가장 어려운 영역. 생태계가 Java 학습에 집중하지 않는 탓도 크며 장기 과제
- Babylon의 ONNX 실험은 Java로 작성한 모델을 순수 ML 모델로 추출할 수 있음을 보였고, 그 위에 auto-diff → 바이트코드 컴파일 → SGD 루프로 학습까지 이어가는 비전을 제시

## 인상적인 포인트
- "We're not really embedding AI into the platform... we're giving the capabilities to build AI solutions on top" — AI를 내장하지 않고 빌딩 블록을 준다는 원칙
- NVIDIA가 셰이더 언어 대신 C 기반 범용 언어로 GPU를 프로그래밍하게 한 것이 오늘날 4조 달러 기업의 출발점이었다는 설명
- 실험 단계인 지금 가장 필요한 것은 "무엇이 잘 안 됐는지"에 대한 피드백이라는 요청
- Babylon이 내년에는 JDK에 들어가 있기를 바라지만 "don't hold me to that"이라며 약속은 피함

## 실무 적용 포인트
- 커스텀 빌드로 Babylon/HAT를 직접 써 보고, 저장소의 테스트(stream fusion, auto-diff, ONNX 등)를 예제로 참고
- 성능 개선이 필요하면 전체를 재작성하지 말고 병렬화 가능한 핫스팟만 HAT 커널로 옮기는 접근을 검토. 먼저 Java 백엔드로 디버깅
- 추론이 필요하면 Panama로 ONNX Runtime을 바인딩하는 방식이 현재 가장 현실적인 선택지
- 에이전트 기능은 LangChain4j, Spring AI 등 기존 프레임워크로 지금 바로 시작 가능
