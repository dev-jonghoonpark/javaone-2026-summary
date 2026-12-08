---
index: 54
id: Tg3BN36v-wQ
title: "Reliable AI Agents Using Domain Modeling with Koog in Java"
title_ko: "Koog과 도메인 모델링으로 Java에서 신뢰할 수 있는 AI 에이전트 만들기"
speakers: ["Vadim Briliantov (JetBrains)"]
type: talk
category: ai
tags: ["Koog", "AI Agents", "Domain Modeling", "Graph Strategy", "GOAP", "Persistence", "History Compression", "Spring Boot", "Langfuse"]
tldr: "JetBrains의 Koog 테크 리드 Vadim Briliantov가 Java API 출시와 함께, 텍스트 프롬프트 대신 타입이 정해진 subtask 기반 그래프 전략으로 에이전트를 통제하고 영속성·관측성·히스토리 압축으로 엔터프라이즈 수준의 신뢰성과 비용 효율을 얻는 방법을 은행 지원 에이전트 예제로 보여 준다."
---

## 한눈에 보기
JetBrains 사내 AI 제품을 위해 만든 오픈소스 JVM 에이전트 프레임워크 Koog(GitHub 스타 약 4,000개)의 Java API가 이 세션에서 공개되었다. 발표자는 좋은 커피를 매번 똑같이 내리려면 정밀한 도구와 정확한 레시피가 필요하듯, 신뢰할 수 있는 에이전트에도 도구와 함께 통제 가능한 전략이 필요하다고 말한다. 핵심 주장은 "naive prompting은 희망을 주고, domain modeling은 믿을 수 있는 계약을 준다"이다. 모든 도구를 한꺼번에 열어 둔 기본 while 루프 대신, 도구 범위와 입출력 타입이 정해진 subtask를 타입 안전한 그래프로 잇는다. 여기에 chat memory, persistence, observability, history compression을 기능(feature)으로 붙여 엔터프라이즈 요구를 채운다.

## 주요 내용
### 에이전트의 구조와 Koog의 탄생 [03:12]
- AI 에이전트는 agent, environment, model로 구성된다. LLM 응답은 텍스트 아니면 tool call이고, 전략이 끝내기로 판단할 때까지 반복한다. Java 개발자에게 environment는 곧 자신의 Java 애플리케이션이다.
- "Python 에이전트가 Java 앱을 조종해야 한다"는 말은 듣지 말라. JVM 기업이라면 답은 이미 Java다.
- Koog은 JetBrains가 수백만 사용자 규모로 에이전트를 운영하며 겪은 문제의 해법을 묶은 프레임워크다. 확장성, 장애 내성, 관측성, 비용 최적화에 초점을 두고, Mercedes-Benz, 은행, 대형 플랫폼 기업이 쓰고 있다. 이날 Java API를 출시했다.

### 기본 에이전트, 도구, Spring 통합 [06:22]
- `AIAgent.builder()`로 tool 등록, (선택) strategy, 모델과 프롬프트 설정, LLM 연결(OpenAI, Ollama 등)을 한다. 은행 백엔드 예제는 의미 있는 코드 4줄로 에이전트가 된다.
- 도구는 `ToolSet` 마커 인터페이스를 구현한 클래스의 메서드에 tool 표시와 LLM description을 붙여 만든다. user ID나 토큰처럼 모델에 노출하면 안 되는 값은 클래스에 주입해서 고정한다.
- 도구를 communication, account read(거래 내역, 잔액), account write(분쟁 제기, 거래 취소, 송금)로 나눈다.
- Spring Boot 통합: YAML로 모델과 키를 설정하고 multi-LLM prompt executor를 주입받아 `/support` 엔드포인트에서 사용자 세션별로 에이전트를 실행한다.
- Chat memory 기능: history provider(store/load), 윈도 크기(예: 최근 50개), 메시지 필터를 설정한다. PostgreSQL/JDBC 등은 기본 연동을 제공한다. "Mike에게 100달러 보내줘" → 실패 → "왜?" → "잔액이 99달러" → "20달러만" 흐름을 시연했다.

### 기본 전략의 문제와 도메인 모델링 [16:52]
- 기본 전략은 모델이 assistant 메시지를 낼 때까지 도는 while(true) 루프다. 모든 도구가 한꺼번에 열려 있어 모델이 산만해지고, guardrail은 텍스트 프롬프트로 "기억해 주기를 바라는" 수준에 그친다. 0.1%의 비결정성도 엔터프라이즈는 받아들일 수 없다.
- Subtask: 제한된 도구, 엄격한 입력 타입, 엄격한 출력 타입을 가진 자체 agentic 루프다. 이전 대화에 접근할 수 있다. 출력은 LLM description이 붙은 Java record로 정의하고, 모든 필드가 채워질 때까지 모델은 다음 단계로 넘어갈 수 없다.
- 비유: 은행 대출은 말솜씨가 아니라 서류와 양식으로 받는다. Koog은 양식이 다 채워졌는지 확인하는 "경비원" 역할을 한다.

### 은행 지원 에이전트의 그래프 전략 [21:05]
- identify problem(대화와 읽기 도구만, → `AccountIssueSummary`) → fix problem(읽기와 쓰기 도구만, → `AccountIssueSolution`) → verify(대화와 읽기, → `CriticResult`: 성공 여부, feedback, 원본 입력) → 실패하면 adjustment로 돌아가 반복하고, 성공하면 finish.
- `AIAgentSubgraph.builder()`로 입출력 클래스, 도구 집합, 작업 지시, 단계별 모델을 지정한다. 예를 들어 대화 단계에는 GPT, 도구 호출 단계에는 Anthropic Sonnet을 쓴다.
- `AIAgentGraphStrategy.builder()`와 `AIAgentEdge.builder()`로 노드를 잇는다. 조건은 타입 안전한 lambda이고, 타입이 맞지 않으면(`CriticResult` → `String`) transformed로 변환해야 빌드된다. 체인은 컴파일 타임에 검증된다.
- 단계 간 히스토리 전달, 모델 전환 시 이전 대화 재설명, 사라진 도구의 과거 tool call 재작성(작은 모델이 깨지는 문제)을 Koog이 자동으로 처리한다.
- 커스텀 노드(액션, guardrail, 사용자 피드백 요청)를 만들 수 있고, 그래프는 시각화와 영속화가 가능하다. Java를 모르는 ML 동료와도 함께 검토할 수 있다. Mercedes-Benz의 정비 예약 지원 에이전트가 사례다.

### 다른 전략 방식: functional과 planner [30:29]
- Functional strategy는 일반 Java의 for/if/while로 빠르게 프로토타이핑할 수 있다. 대신 persistence, 세부 관측성, 시각화를 잃는다.
- Planner strategy(GOAP, goal-oriented action planning): precondition과 side effect가 있는 action만 정의하면 planner가 런타임에 경로를 정한다. LLM을 쓰지 않으므로 결정적이고, 개발자가 생각지 못한 경로를 찾기도 한다.
- "AI에는 silver bullet이 없다": 상황에 따라 방식을 골라야 한다. 도달할 수 없는 노드는 Koog 테스트 프레임워크로 배포 전에 검증할 수 있다.

### 운영 기능: persistence와 observability [34:40]
- 크래시나 EC2 spot 인스턴스 회수로 진행 상황과 이미 쓴 토큰 비용을 잃지 않도록, persistence 기능이 그래프의 모든 원자 노드 실행 전후에 노드 위치, 메시지 히스토리, 메타데이터를 checkpoint한다. 다른 머신에서도 정확히 그 지점부터 재개한다.
- Observability 기능은 OpenTelemetry span exporter와 연동된다. Langfuse와 Weights & Biases 연동을 기본 제공하고 Datadog과 Dynatrace는 예정이다. 노드, tool call, 시간, 토큰을 그래프로 본다.

### 비용 최적화: history compression [38:48]
- 긴 실행은 비싸다(SWE-bench 한 번에 수백 달러). 컨텍스트가 길어지면 느려지고, 같은 토큰을 반복해서 내고, 작은 모델은 한계에 걸려 실패한다.
- 전략 어디에든 history compression 노드를 넣고 실행 조건을 Java 함수로 정한다. 단순 TL;DR 요약은 정보가 너무 적다는 문제가 있다.
- Chunking: 20개씩 나눠 각각 압축해 대화의 "줄거리"를 남긴다. Fact retrieval: "중요한 단계", "의심스러운 거래" 같은 개념을 지정하면 해당 사실을 추출하고 자연스러운 대화로 재구성한다. JetBrains 벤치마크에서 6~8% 개선되었다.

### Q&A [45:02]
- MCP를 지원하지만, 백엔드 안이라면 도구를 네이티브로 호출하는 편이 빠르다.
- 도구 권한 검사는 도구 구현 안에서 하고 거부 사유를 모델에 돌려준다. 사용자 ID는 모델이 아니라 주입된 값을 쓴다.
- Spring AI와 LangChain4j는 LLM과 벡터 DB 통합에 강한 LLM 프레임워크다. Koog은 그 위의 오케스트레이션 계층으로 커스텀 전략, 히스토리 압축, 메시지 재작성, persistence를 제공하며 Spring AI와 함께 쓸 수 있다. Embabel은 GOAP 중심이다.
- 이벤트 핸들러와 저수준 pipeline API로 동작을 가로챌 수 있다. 다음 릴리스에 long-term memory와 Amazon Bedrock AgentCore 연동이 들어간다. 망가진 체크포인트는 DB 마이그레이션 등으로 관리한다.

## 인상적인 포인트
- "Naive prompting gives you hope. Domain modeling gives you a contract that you can trust."
- 은행 대출 비유: 모델은 말솜씨로 다음 단계에 갈 수 없고, 타입이 정해진 "양식"을 채워야만 넘어간다.
- 그래프 엣지는 입출력 타입이 맞아야 컴파일된다. 에이전트 흐름의 오류를 컴파일 타임에 잡는다.
- fact retrieval 방식 히스토리 압축으로 사내 벤치마크에서 6~8% 개선을 얻었다.

## 실무 적용 포인트
- 에이전트 출력은 텍스트로 지시하지 말고 LLM description이 붙은 record로 정의해, 모든 필드가 채워져야 다음 단계로 가게 만든다.
- 단계별로 쓸 수 있는 도구 범위(읽기, 쓰기, 대화)를 나누고, 검증 단계와 재조정 루프를 그래프로 명시한다. 단계마다 더 잘 맞는 모델을 고를 수 있다.
- 사용자 ID 같은 보안 컨텍스트는 도구 클래스에 주입해 모델이 바꾸지 못하게 하고, 권한 검사는 도구 구현 안에서 한다.
- 장시간 실행 에이전트는 persistence로 checkpoint하고, Langfuse 등으로 trace를 수집하며, fact retrieval 기반 history compression으로 토큰 비용을 줄인다.
