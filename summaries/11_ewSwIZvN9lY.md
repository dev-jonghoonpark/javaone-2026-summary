---
index: 11
id: ewSwIZvN9lY
title: "Agent Helidon: License to Scale"
title_ko: "에이전트 Helidon: 확장 면허"
speakers: ["Ryan Eberhard (Oracle)"]
type: talk
category: ai
tags: ["Helidon", "LangChain4j", "MCP", "Virtual Threads", "Agentic AI", "RAG", "Guardrails", "Helidon 4.4"]
tldr: "Helidon 4.4의 컴파일 타임 declarative API와 LangChain4j 통합으로 분류·라우팅·요약 agent 워크플로, RAG, guardrail, 로컬 tool과 MCP server를 코드 변경 없이 설정만으로 조합하는 방법을 데모로 보여준다."
---

## 한눈에 보기
Helidon 팀의 Ryan Eberhard가 Helidon과 LangChain4j의 통합, 그리고 이를 이용한 agentic 애플리케이션을 소개한 세션이다. 문제의식은 AI agent의 기능은 빠르게 발전하지만 agent와 그 하위 서비스의 성능·확장성은 상대적으로 주목받지 못했다는 점이다. Helidon은 virtual thread 기반 웹 서버와 annotation processor로 컴파일 타임에 코드를 생성하는 declarative API를 제공하고, LangChain4j는 모델·벡터 스토어 추상화와 agent 오케스트레이션을 담당한다. 핸즈온 랩용 "Helidon Agentic Assistant" 데모를 통해 모델 교체나 로컬 tool에서 MCP server로의 전환을 YAML 설정만 바꿔 처리하는 모습을 보여준다.

## 주요 내용
### 왜 LangChain4j인가 [01:03]
- 20개 이상의 모델에 대한 통합 API, 30개 이상의 embedding/vector store 통합을 제공해 모델 교체나 여러 모델 혼용이 쉽다.
- chat memory, Java 메서드를 tool로 노출하는 기능, sequence/conditional/순수 agentic 워크플로, 비동기·streaming agent를 지원한다.
- 주요 사용 사례 세 가지: 사내 문서 RAG(컨텍스트 폭증과 hallucination 감소), tool/function calling(티켓 생성, HR 조회 등 행동 수행), 다단계 multi-agent 워크플로(수작업 오케스트레이션보다 테스트·유지보수가 쉬움).

### Helidon 소개와 Tip & Tail 로드맵 [05:16]
- Helidon은 단순함과 성능의 균형을 추구하는 Java 마이크로서비스 라이브러리로, 새 Java 기능을 공격적으로 조기 도입해 왔다.
- Java의 tip & tail 모델에 릴리스를 맞춘다. 다음 버전은 Java 27에 맞춘 Helidon 27이며, 이후 Helidon 29/Java 29가 LTS가 된다.
- 기존 MicroProfile(CDI 기반 MP)과 builder 스타일 SE에 더해, 어노테이션 생산성은 유지하면서 CDI 컨테이너 없이 annotation processor로 SE 스타일 코드를 생성하는 declarative API를 도입했다. 시작 시 annotation scanning이 없어 Leyden과 잘 맞고 동작이 예측 가능하다.

### Virtual Threads로 재구현한 웹 서버 [08:27]
- Helidon 1~3은 요청당 OS 스레드 풀 방식이라 확장성에 한계가 있었고, reactive 패턴은 강력하지만 스택 트레이스에 맥락이 없어 새벽 장애 대응이 어려웠다.
- JDK 21에서 virtual thread가 정식화됐지만 pinning 문제가 있었다. 수정은 JDK 23/24에 들어갔고 21로 backport되지 않았다. 처음엔 답답했지만 위험한 런타임 변경을 backport하지 않은 결정이 옳았고 tip & tail 모델을 입증했다고 평가한다.
- Helidon은 웹 서버를 virtual thread 기반으로 처음부터 다시 구현해 초당 요청 수에서 큰 성능 향상을 얻었다.

### Helidon 4.4의 새 기능 [13:42]
- Java Verified Portfolio를 통한 상용 지원, tip & tail 채택, Leyden 기반 시작 시간 개선.
- declarative API, 빌드 타임 코드 생성 기반 JSON parser, 새로운 throughput limit(rate limiting 옵션), AI용 OpenTelemetry 지원, LangChain4j agentic 통합, MCP server 스펙 업데이트, Oracle AI Database 26ai 지원.
- 모든 public API를 stable/incubating으로 구분하기 시작했다. incubating 기능은 설정에서 명시적으로 허용해야 한다.

### 역할 분담과 Agent 구성 [15:54]
- 데모 앱은 Helidon MP와 SE 문서를 각각 별도 RAG로 적재하고, 분류 agent → 라우터 agent → 요약 agent 순서로 처리한다.
- Helidon: 앱 시작/라이프사이클, 컴파일 타임 DI와 service registry, HTTP endpoint, JSON binding, YAML 설정. LangChain4j: agent 정의, 오케스트레이션, prompt template, 모델 바인딩, tool calling, retrieval.
- LangChain4j를 직접 쓰면 모델이나 스토어를 바꿀 때 builder 코드를 수정해야 하지만, Helidon 설정을 쓰면 YAML만 바꾸면 된다.
- 분류 agent는 "cheap model"을 지정하고 `@UserMessage`로 prompt를 주입하며, 결과를 agentic session의 `flavor` 키에 저장해 다음 agent가 꺼내 쓴다. 쉬운 질문은 저렴한 모델에 맡겨 비용을 아낀다.

### Guardrails와 Tools [22:20]
- 입력 guardrail은 LLM 호출 전에 prompt injection, 금지어, 경쟁사 이름 등을 검사한다. 키노트에서 소개된 질병 연구 앱의 생물무기 악용 방지 사례가 예시로 나왔다. guardrail 자체를 저렴한 모델 agent로 구현할 수도 있다.
- 출력 guardrail은 hallucination이나 부적절한 응답(예: 경쟁 매장을 추천하는 응답)을 감지해 재시도시킨다.
- `@Tool`로 로컬 Java 메서드를 노출하며, 예시로 Helidon CLI를 실행해 설치된 버전을 확인하는 tool을 보여줬다.

### 데모: Agentic Assistant와 MCP 전환 [26:37]
- `java -jar`로 실행한 뒤 MP 관련 질문은 분류 agent가 MP로 판정해 MP RAG에서 답하고, SE의 DI 질문은 SE RAG에서 코드와 함께 답했다. 랩 편의를 위해 파일 기반 content retriever와 in-memory vector store를 썼다.
- 요약 요청에서 MP 대화가 누락되는 결과가 나와 "AI와 함께하는 삶"이라며 웃어넘겼다.
- 설정에는 in-process retriever, OCI Generative AI의 OpenAI 호환 API, cheap model(Llama 4 Scout)과 비싼 모델이 정의되어 있다.
- 로컬 tool을 MCP server로 리팩터링하면 MCP server 이름·경로·tool 어노테이션을 정의하고, 클라이언트는 `@Tool` 대신 `@McpClient`와 설정의 MCP client 섹션만 바꾸면 된다. CLI 명령 질문에서 MCP server를 통해 버전을 조회하는 것을 확인했다.

### Q&A [36:25]
- chat memory는 LangChain4j가 관리한다. 쿠키 기반 HTTP session과 자동으로 연결하는 기능은 없으며, 마이크로서비스 특성상 세션 식별 인자를 넘겨야 한다.

## 인상적인 포인트
- JDK 21에 pinning 수정이 backport되지 않은 것에 처음엔 불만이었지만 "they actually made the right choice"라며 tip & tail 모델이 이 기능으로 입증됐다고 평가했다.
- reactive 시대의 장애 대응: 새벽 2시 스택 트레이스에 맥락이 없어 로그로 추적해야 했다는 경험담이 virtual thread의 유지보수 이점을 잘 보여준다.
- 컴파일 타임에 생성된 코드는 target 디렉터리에서 직접 열어볼 수 있는 평범한 SE 스타일 코드라 "no magic"이라는 점.

## 실무 적용 포인트
- agent 파이프라인에서 분류나 guardrail 같은 쉬운 단계는 저렴한 모델에 맡기고, 최종 응답만 비싼 모델을 쓰는 식으로 비용을 최적화하자.
- 모델, 벡터 스토어, MCP client 정보를 코드가 아닌 설정으로 분리해 두면 모델 교체나 로컬 tool에서 MCP server로의 전환이 쉬워진다.
- 시작 시간과 예측 가능성이 중요하면 런타임 annotation scanning 대신 컴파일 타임 코드 생성 방식의 프레임워크(Helidon declarative 등)를 검토하자.
- virtual thread의 pinning 문제를 겪고 있다면 JDK 24 이상으로의 업그레이드를 고려하자.
