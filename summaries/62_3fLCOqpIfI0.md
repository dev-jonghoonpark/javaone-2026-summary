---
index: 62
id: 3fLCOqpIfI0
title: "Java for an AI World - JavaOne 2026 Keynote"
title_ko: "AI 시대를 위한 Java - JavaOne 2026 키노트"
speakers: ["Nicolai Parlog (Oracle)", "Mikael Vidstedt (Oracle)", "Chad Arimura (Oracle)", "Georges Saab (Oracle)", "Ana-Maria Mihalceanu (Oracle)", "Lize Raes (Oracle)", "Zhitao Li (Uber)", "Ikroop Dhillon (NVIDIA)", "Josh Long (Broadcom)", "Paul Sandoz (Oracle)", "Patrick Chanezon (Microsoft)", "Brian Benz (Microsoft)", "Billy Korando (Oracle)"]
type: keynote
category: keynote
tags: ["JDK 26", "AI", "Project Babylon", "Project Detroit", "Helidon", "Oracle Java Verified Portfolio", "Spring AI", "LangChain4j", "NVIDIA"]
tldr: "Java 26 출시일에 열린 JavaOne 2026 개막 키노트로, JDK 26 기능을 정리하고 Uber, NVIDIA, Spring, Microsoft 사례와 Babylon, Detroit 프로젝트를 통해 'Java는 AI가 필요한 거의 모든 곳에 있다'는 메시지를 전한다."
---

## 한눈에 보기
2026년 3월 17일 Java 26 출시와 함께 진행된 약 2시간 20분 분량의 라이브 스트림이다. 앞부분에서는 Nicolai Parlog와 Mikael Vidstedt가 JDK 26의 JEP를 하나씩 짚고, 이어지는 키노트 "Java for an AI World"에서 Oracle 리더십이 Oracle Java Verified Portfolio, Helidon의 JDK 릴리스 주기 정렬, Project Detroit 부활을 발표한다. Uber와 NVIDIA는 대규모 ML 서빙과 GPU 가속을, Josh Long은 Spring AI와 Embabel을, Ana-Maria Mihalceanu와 Lize Raes는 엔터프라이즈 AI 패턴 데모를 보여 준다. Paul Sandoz는 Project Babylon(code reflection, HAT)과 Detroit로 Java를 ML 모델 자체에 더 가깝게 가져가겠다는 비전을 제시하고, Microsoft는 GitHub Copilot 기반 현대화 데모를 선보인다. 마지막은 parallelism과 concurrency, 릴리스 주기 토론, 그리고 NVIDIA 인터뷰다.

## 주요 내용
### JDK 26 기능 정리 (Nicolai Parlog, Mikael Vidstedt) [0:00]
- Prepare to make final mean final: 리플렉션(`setAccessible(true)`)으로 final 필드를 바꾸는 것을 기본적으로 막는 integrity by default 작업이다. JDK 26에서는 경고가 나오며, `--enable-final-field-mutation`으로 필요한 코드만 허용하고 `--illegal-final-field-mutation=deny`로 나머지를 막는 방식을 권장한다
- Applet API 완전 제거. JDK 내부에서도 applet을 엉뚱한 용도로 쓰던 곳이 있어 오래 걸렸다
- AOT object caching with any GC: AOT 캐시의 heap 객체를 GC 중립 형식으로 저장해 아카이브 하나로 모든 GC를 지원한다. 대신 memory map이 아니라 streaming 방식이라 CPU 비용이 있다
- HTTP Client의 HTTP/3 지원: 겉으로는 enum 값 하나지만 내부는 UDP 기반 QUIC 구현이다. HTTP/2에서 업그레이드할 수 없어 연결 선택 전략이 있으며, 클라이언트 전용이다
- G1 처리량 개선(JEP 522): 카드 테이블을 이중화해 동기화를 줄였다. 추가 메모리는 heap의 약 0.2%이고 설정 변경이 필요 없다
- 프리뷰와 인큐베이터: PEM 인코딩(2차 프리뷰), Structured Concurrency(6차 프리뷰, Joiner에 `onTimeout` 추가), Lazy Constants(JVM이 초기화 후 상수로 취급해 constant folding), Vector API(여전히 incubator이며 Valhalla의 identity 없는 클래스를 기다림), Primitive Types in Patterns(4차 프리뷰, nullable Boolean을 `case null/true/false`로 처리 가능)
- 릴리스는 6개월 주기라 한 번에 큰 성능 도약은 드물지만, JDK 8, 21, 25와 비교하면 누적 개선이 크다

### 개막과 Oracle 발표 (Chad Arimura, Georges Saab) [30:57]
- Java 26은 6개월 주기의 17번째 릴리스다. Java 다큐멘터리 예고편을 공개했고(여름 공개 예정), 기능 흐름은 데이터 지향·함수형, 학습 용이성, 런타임 성능, 무결성, AI 다섯 갈래로 정리했다
- 우크라이나 최전선 도시의 13세 개발자 Arsiini가 "전쟁 중에도 포기하지 말라"는 영상 메시지를 보냈다
- Java Playground가 JDK 26으로 업데이트됐다. Oracle VS Code Java 확장은 javac 코드 경로를 사용하고, 코드 스니펫 공유와 Java notebook을 지원한다
- Oracle Java Verified Portfolio: Java SE 구독자와 OCI 사용자에게 JavaFX, VS Code Java 확장, Helidon의 상용 지원을 제공한다. JavaFX도 tip-and-tail 방식으로 LTS별 지원을 받는다
- Helidon은 JDK와 버전 번호와 주기를 맞추고(Java 27에 Helidon 27), LTS 라인을 제공하며, OpenJDK 프로젝트로 제안될 예정이다
- Project Detroit 재개: FFM API를 기반으로 Java에서 JavaScript(V8)와 Python(CPython)을 함께 쓰게 한다

### AI 사례: Uber와 NVIDIA [52:40]
- Uber Michelangelo: 10년 가까이 Java로 ML을 서빙하고 있다. 매월 2만 개 이상 모델을 학습하고 5천 개 이상을 서빙하며, 피크 때 초당 4천만 건 이상 예측을 처리한다. 운영 인력은 10명 미만이다
- 고객이 12개월 안에 모델 규모를 300배(300%가 아니라) 키워야 한다고 요구해 NVIDIA GPU(Triton, TensorRT, MIG)를 도입했다. JVM 인스턴스당 RPS가 10~100배 늘어 CPU 측(JVM)과 GPU 측 서빙을 분리하고 스레드 수와 GC를 튜닝했다
- NVIDIA(Ikroop Dhillon): 소프트웨어 엔지니어가 하드웨어 엔지니어의 2배다. cuVS Java와 cuVS Lucene 래퍼로 인덱싱 약 6배, 검색 약 12배 빨라졌고 Panama 기반으로 만들었다. Nemotron 3 Super(120B), Nemotron VL, voice chat 모델과 NIM 컨테이너는 Spring AI, LangChain4j, Embabel과 연동된다. Panama와 Babylon으로 Java 가속을 계속 탐색한다

### 프레임워크와 엔터프라이즈 패턴 데모 [1:07:01]
- Josh Long: start.spring.io로 Spring AI, Security(passkey/WebAuthn), observability, virtual threads 앱을 만든다. 컴파일 없이 소스 파일을 바로 실행하는 기능과 Leyden AOT 캐시로 약 0.5초 시작을 보여 줬다. MCP 서버 벤치마크에서 JVM이 Node, Python, Go보다 앞섰다고 언급했다
- Embabel(Rod Johnson 대신 소개): LLM 없이 GOAP(goal-oriented action planning)로 결정적 계획을 세우고, 도구를 필요할 때만 펼치는 unfolding tools로 context 낭비를 줄인다
- Ana-Maria와 Lize의 의료 예약 헬프데스크 데모: Quarkus와 LangChain4j 기반 AI triage가 분류와 confidence를 내고, 임계값 아래면 사람 검토 큐로 보낸다. 긴급도는 Deep Netts로 학습한 도메인 모델, 유사 티켓 검색은 Helidon과 Oracle AI Database 26ai의 벡터 검색, 문서 인용은 Docling을 쓴다. 버그 티켓은 Codex를 감싼 코딩 에이전트가 원인을 찾고 PR을 만든다
- 패턴 정리: 구조화 응답을 Java 타입에 매핑, retry·circuit breaker·tracing·비동기 workflow, 기존 보안·감사 인프라 재사용, AI 결과는 제안으로만 취급해 사람이 최종 승인, 쉬운 되돌리기. 학습(Deep Netts), 추론(DJL), 에이전트(LangChain4j, Spring AI)까지 Java로 전 과정을 다룰 수 있다

### Java를 ML 모델에 더 가깝게: Babylon과 Detroit (Paul Sandoz) [1:23:42]
- "Java는 AI가 필요한 거의 모든 곳에 있다." 모델은 전체 소프트웨어의 작은 부분이고, 연결·오케스트레이션·운영은 Java가 잘하는 일이다. 다만 모델 자체는 Python이 C/C++을 감싼 형태다
- JDK 26의 숨은 개선 예: 런타임 배열 aliasing 검사로 auto-vectorization 확대(Emanuel Peter)
- Integrity by default 덕분에 JDK 내부를 자유롭게 바꿀 수 있고, 그 위에 안정적인 라이브러리 계층을 쌓을 수 있다
- Babylon code reflection: 메서드 본문까지 code model로 반영해 CUDA C 같은 외부 프로그래밍 모델로 변환한다. "Panama가 외부 라이브러리를 위한 것이라면 Babylon은 외부 프로그래밍 모델을 위한 것"
- HAT(Heterogeneous Accelerator Toolkit): Java 커널을 JVM에서 디버그하고 GPU에서 실행한다. ShaderToy 셰이더를 Java로 작성해 노트북 GPU에서 200fps 이상(CPU parallel stream으로는 약 25fps)
- ONNX 기반 실험 "Java ONNX Script": Java로 작성한 LLM(Llama 3.2 1B)과 Stable Diffusion(SD-Turbo)을 Java 에이전트가 연결하는 데모
- Detroit는 V8과 CPython 기반의 라이브러리로 개발되며, 코드가 GitHub의 OpenJDK 저장소에 공개되어 있다

### Microsoft: 에이전트 시대의 Java [1:41:53]
- Patrick Chanezon: 개발자는 "에이전트의 매니저"가 된다. Microsoft Foundry에 1만 1천여 개 모델이 있고, GitHub Copilot Java SDK가 공개됐다. Microsoft는 프로덕션에서 JVM 250만 개를 운영한다
- Brian Benz 데모: Java 5와 Struts로 된 레거시 앱을 GitHub Copilot app modernization으로 평가하고 Java 25로 업그레이드한다. Foundry에서 GPT-5를 비교·선택해 reasoning summary가 있는 스키 여행 추천 기능을 추가하고, AKS와 PostgreSQL에 배포했다. Azure Command Launcher for Java(`jaz`)는 entrypoint의 `java`를 바꾸기만 하면 컨테이너용 JVM 설정을 자동 최적화한다

### 라이브 스트림 후속: 동시성과 릴리스 주기, NVIDIA 인터뷰 [2:02:38]
- Parallel stream은 platform thread를 쓴다. parallelism(CPU 집약적 작업 분할)과 concurrency(독립 요청의 동시 처리, 대기가 잦음)는 다르다. 스트림에서 virtual thread가 필요하면 `Gatherers.mapConcurrent`를 쓴다
- JDK 26에서 클래스 초기화를 기다리는 virtual thread가 pinning되지 않고 unmount되도록 개선됐다(JEP 미만 변경)
- 1년 주기로 바꾸자는 의견에는 6개월이 프리뷰 피드백에 유리하다고 반박했다. 연도와 버전 번호를 맞추자는 아이디어는 논의됐지만 Mark Reinhold는 이미 결정된 사안이라고 했다
- NVIDIA 인터뷰: NIM은 "R&D 팀" 역할을 하는 최적화 컨테이너이고, Nemotron은 open weight에 학습 데이터와 레시피까지 공개한다. 엔터프라이즈에서는 추론이 중요하다. OCI GenAI에 Nemotron 3 Super를 day-0로 제공했고, Oracle AI Database에 cuVS 가속, AI Data Platform에 cuDF를 통합했으며, Sky TV의 cuOpt 경로 최적화 사례를 소개했다. 시작점은 build.nvidia.com이다

## 인상적인 포인트
- Uber: 초당 4천만 건 이상 예측을 10명 미만 팀이 운영하고, 모델 규모를 "300x, not 300%" 키워야 하는 상황이다
- Paul Sandoz: "Project Panama is to foreign libraries as Project Babylon is to foreign programming models." 같은 Java 셰이더가 GPU에서는 200fps, CPU에서는 25fps
- Lize Raes의 엔터프라이즈 AI 원칙: AI 결과는 제안일 뿐이고 사람이 최종 책임을 지며, 마음에 들지 않으면 한 번에 되돌릴 수 있어야 한다
- Chad Arimura: Java는 700억 대 이상의 기기에서 실행되고, Java 26은 2018년 이후 6개월 주기의 17번째 릴리스다

## 실무 적용 포인트
- JDK 26에서 `--illegal-final-field-mutation=deny`로 테스트해 리플렉션으로 final 필드를 바꾸는 코드를 찾아낸다
- 업그레이드만으로 G1 처리량 개선, GC 무관 AOT 캐시, HTTP/3 클라이언트를 얻는다. Leyden AOT 캐시로 시작 시간을 측정해 본다
- AI 기능은 confidence 임계값과 사람 검토 큐, 구조화 출력, 기존 resilience·관측 패턴과 함께 설계한다
- CPU 집약 병렬 작업은 platform thread(parallel stream), I/O 대기가 많은 동시 작업은 virtual thread나 `Gatherers.mapConcurrent`로 구분해 쓴다
