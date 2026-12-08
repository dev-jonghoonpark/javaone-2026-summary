---
index: 2
id: ELaciPXACYw
title: "Transforming JVM Memory Troubleshooting: AI Agents and LangChain4j in Action"
title_ko: "JVM 메모리 트러블슈팅의 변화: AI 에이전트와 LangChain4j 실전"
speakers: ["Poonam Parhar (Oracle)"]
type: talk
category: observability
tags: ["JVM Memory", "Troubleshooting", "GC Logs", "Heap Dump", "NMT", "LangChain4j", "Multi-Agent", "Ollama"]
tldr: "JVM 메모리 문제의 증상과 진단 데이터(GC 로그, 힙 덤프, NMT, pmap 등)를 정리하고, LangChain4j agentic 모듈로 이를 자동 분석하는 멀티 에이전트 트러블슈팅 어시스턴트를 만드는 방법을 보여준다."
---

## 한눈에 보기
Oracle Java Platform Group의 PM이자 전 JVM sustaining 엔지니어인 Poonam Parhar가 JVM 메모리 트러블슈팅을 AI 에이전트로 자동화하는 방법을 소개한다. 전반부에서는 Java 프로세스의 메모리 구조, 메모리 문제의 증상과 원인, 그리고 진단에 쓰이는 데이터 종류를 정리한다. 후반부에서는 진단 데이터 해석에는 오랜 경험이 필요하고 여러 데이터를 상관 분석하기는 더 어렵다는 문제의식에서 출발해, LangChain4j agentic 모듈로 데이터 종류별 전문 에이전트와 supervisor 에이전트를 묶은 멀티 에이전트 어시스턴트를 구현하고 시연한다. 프로젝트는 GitHub에 공개되어 있으며 에이전트 추가 기여를 권한다.

## 주요 내용
### Java 프로세스의 메모리 구조 [01:07]
- GC가 관리하는 영역: Java heap, Metaspace와 Compressed Class Space(JDK 8 이전의 PermGen)
- GC가 관리하지 않는 영역: JIT 컴파일 코드가 저장되는 Code Cache, GC·런타임·컴파일러 등 JVM 내부 할당, 로딩된 jar와 네이티브 라이브러리
- 네이티브 메모리: JNI, JVMTI, NIO direct byte buffer 등에서 할당. 힙 객체가 네이티브 할당을 참조하는 경우 참조를 정리하지 않으면 의도치 않게 네이티브 메모리를 계속 잡고 있게 된다

### 메모리 문제의 증상과 원인 [03:17]
- 증상: OutOfMemoryError, 예상치 못한 메모리 증가, 미묘한 성능 저하
- 원인: 메모리 풀 크기 설정 오류, 메모리 누수, 코드나 디버깅 도구에서 오는 explicit GC 호출, finalizer 과다 사용
- OOM은 Java heap, Metaspace/Compressed Class Space, 네이티브 메모리 각각에서 발생할 수 있다

### 진단 데이터의 종류와 분석 도구 [06:25]
- GC 로그: heap/metaspace 사용량, 메모리 요구량, 잦은 GC, 긴 GC pause 파악
- 힙 덤프: Eclipse MAT의 histogram 뷰로 상위 점유 클래스를 찾고 GC root로부터의 reference path로 누수 원인 추적
- 힙 히스토그램: `jmap`, `jcmd`의 histo 옵션으로 빠르게 클래스별 인스턴스 수와 메모리 확인
- JFR: Old Object Sample 이벤트를 켜고 수집하면 JMC의 Memory > Live Objects 뷰에서 장수 객체와 할당 경로를 확인
- NMT: JVM 내부 네이티브 할당만 추적(외부 네이티브 라이브러리 할당은 불가). baseline 대비 summary diff로 class 카테고리 증가를 보고 클래스 언로딩 문제를 의심
- OS 도구(ps, top, pmap)와 core 파일: 두 시점의 pmap diff로 특정 주소 세그먼트 변화를 찾고 core 파일에서 그 주소를 조사

### 왜 AI인가, 멀티 에이전트 설계 [14:56]
- 진단 데이터 해석에는 깊은 전문성이 필요하고, 수동 파싱은 시간이 많이 들며 비전문가에게는 오류가 잦다
- GC 로그, NMT, pmap처럼 여러 데이터를 놓고 타임스탬프를 맞춰 상관 분석하는 일은 특히 어렵다
- AI 에이전트 정의: 역할과 목적, LLM, 대화·컨텍스트 메모리, 행동을 위한 도구를 갖춘 소프트웨어 시스템
- 구조: GC 로그, 힙 히스토그램, NMT, hs_err 로그 등 데이터별 전문 에이전트와 이를 조율해 통합 응답을 만드는 supervisor 에이전트

### 데모 [22:16]
- OCI Generative AI를 백엔드로 사용하는 CLI 어시스턴트. analyze, compare, correlate, 로드 후 대화 등의 명령 제공
- 작게 설정한 힙의 GC 로그 분석: 1GB 힙, 평균 pause, 메모리를 회수하지 못하는 과도한 Full GC를 짚고 힙 증설과 pause 목표 조정을 권고
- 누수 중인 프로세스의 히스토그램 두 개 비교: HashMap entry와 ArrayList 증가, `com.example.MyCacheEntry`를 유력 원인으로 지목
- GC 로그 + NMT diff + pmap 상관 분석: 타임스탬프를 맞춰 class loader 관련 metaspace 누수를 찾아내고 우선순위가 매겨진 권고 제시

### LangChain4j로 구현하기 [26:37]
- Maven에 `langchain4j`와 `langchain4j-agentic` 의존성 추가
- `@Agent`로 이름·설명 정의, `@SystemMessage`로 역할과 목표, `@UserMessage` 템플릿의 placeholder(예: log content)를 메서드 파라미터로 치환
- 메모리를 붙일 수 있고, `@Tool`로 GC 처리량 계산 도구 추가(전체 실행 시간에서 GC 시간을 뺀 값을 전체 시간으로 나눔)
- `AgenticServices.agentBuilder`로 GC 로그·hs_err·NMT·히스토그램 에이전트를 만들고, `supervisorBuilder`에 chat model, 하위 에이전트, 역할을 지정
- LLM 연결: 커뮤니티 패키지의 `OciGenAiChatModel`, 로컬은 `OllamaChatModel`(Llama 3.2). 에이전트마다 다른 모델을 쓸 수 있다

### Q&A [35:09]
- 현재는 수집된 데이터를 사후에 넣는 방식이지만, 애플리케이션에 연결해 주기적으로 수집·분석하도록 바꿀 수 있다
- 컨텍스트 창보다 큰 파일은 청크로 나누어 여러 번 보내거나, 청크별 요약 후 재분석, 앞부분과 끝부분만 잘라 보내는 방식을 쓴다
- 단일 에이전트 + MCP 도구 대신 전문 에이전트를 택한 이유는 역할과 범위를 좁혀 혼동을 줄이기 위해서다
- 한계: supervisor가 엉뚱한 하위 에이전트를 부르기도 하고, 모든 에이전트 정보를 넘기느라 컨텍스트 사용량이 늘어난다. 데이터 타입을 판별해 결정적으로 라우팅하는 조건 분기로 보완할 수 있다
- 디버깅은 에이전트 로그와 트레이스를 직접 읽는 수동 방식. 출력은 문자열 대신 LangChain4j로 객체에 매핑할 수 있다

## 인상적인 포인트
- 세 종류의 진단 데이터(GC 로그, NMT diff, pmap)를 넣자 타임스탬프를 정렬해 class loader 기반 metaspace 누수를 짚어낸 상관 분석 데모
- "agents are autonomous but the debugging of agents is manual" - 에이전트는 자율적이지만 그 디버깅은 여전히 수작업이라는 솔직한 평가
- supervisor 에이전트의 라우팅 오류 문제를 인정하고, AI 판단과 결정적 분기를 섞는 방안을 제시한 점

## 실무 적용 포인트
- 메모리 누수 대응용으로 JFR을 Old Object Sample 이벤트와 함께 수집하고, NMT는 baseline을 잡아 summary diff로 추세를 본다
- 진단 데이터 해석을 LLM에 맡길 때는 데이터 종류별로 역할을 좁힌 전문 에이전트를 만들고, 라우팅은 파일 타입 판별 같은 결정적 로직으로 보완한다
- 처리량 계산처럼 정확해야 하는 수치는 LLM이 아닌 `@Tool` 메서드로 계산하게 한다
- 로컬 Ollama 모델로 시작해 보고, 필요한 에이전트만 원격 대형 모델로 바꾸는 식으로 모델을 섞어 쓸 수 있다
