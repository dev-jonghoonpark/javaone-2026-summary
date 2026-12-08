---
index: 11
id: ewSwIZvN9lY
title: "Agent Helidon: License to Scale"
title_ko: "에이전트 Helidon: 확장 면허"
speakers: ["Ryan Eberhard (Oracle)", "Joe Di Pol (Oracle)"]
type: talk
category: ai
tags: ["Helidon", "LangChain4j", "MCP", "Virtual Threads", "Agentic AI", "RAG", "Guardrails", "Helidon 4.4"]
tldr: "Helidon 4.4의 컴파일 타임 declarative API와 LangChain4j 통합으로 분류·라우팅·요약 agent를 sequence로 엮고, RAG·guardrail·로컬 tool·MCP server를 annotation과 YAML 설정만으로 조합하는 Helidon Agentic Assistant를 데모로 보여준 세션."
---

## 개요

Helidon 프로젝트의 Ryan Eberhard와 Joe Di Pol이 진행한 세션으로, 발표는 주로 Ryan Eberhard가 맡았다. 주제는 Helidon과 LangChain4j의 통합, 그리고 이를 이용해 agentic 애플리케이션을 만드는 방법이다. 발표 일주일 전에 나온 Helidon 4.4의 새 기능을 소개하고, 같은 날 오후와 다음 날 열리는 hands-on lab에서 참가자가 직접 만들게 될 애플리케이션을 그대로 시연했다.

구성은 슬라이드의 목차를 따른다. LangChain4j로 본 Java와 AI, agentic 애플리케이션의 building block, Helidon 4.4 소개, agentic 애플리케이션 만들기, 데모 순이다. Helidon 쪽 이야기는 virtual thread 기반으로 다시 짠 웹 서버와 성능, 런타임 reflection 없이 컴파일 타임에 코드를 생성하는 declarative API, tip & tail 릴리스 정렬이 중심이다. AI 쪽 이야기는 `@Ai.Agent`, `@SequenceAgent`, `@InputGuardrails`, `@Ai.Tools`, `@Ai.McpClients` 같은 annotation으로 agent workflow를 선언하고, 모델·임베딩 저장소·retriever·MCP client는 `application.yaml`에서 바꾸는 방식이다.

결론은 Java(고성능 런타임) + Helidon(virtual thread 기반의 가벼운 마이크로서비스) + LangChain4j(통합된 고수준 AI API)를 합치면 고성능이면서 생산적인 AI 플랫폼이 된다는 것이다.

## 왜 LangChain4j인가 [01:03]

Helidon 팀은 LangChain4j 프로젝트에 직접 참여하지 않지만, 통합 대상을 검토했을 때 LangChain4j가 분명한 선택이었다고 한다. 이유는 다음과 같다.

- 20개가 넘는 모델에 대해 통합 API를 제공한다. 그래서 Helidon 애플리케이션에서 특정 agentic 호출에 쓰는 모델을 쉽게 바꾸거나, 한 애플리케이션에서 여러 모델을 함께 쓸 수 있다.
- 임베딩과 vector store용 provider·통합이 30개가 넘는다. 슬라이드에는 Oracle DB 26ai를 포함한 embedding store가 명시되어 있다.
- chat memory, tool(로컬 Java 메서드를 모델이 실행할 수 있는 tool로 바꾸는 기능), document loader·parser, RAG를 통한 LLM 확장을 지원한다.
- 최근 버전에서는 agent를 순차 실행하거나 조건부로 실행하는 workflow, 그리고 사용 가능한 tool과 sub-agent를 순수하게 agent 판단으로 돌아다니는 방식까지 지원하며, 비동기·스트리밍 agent도 지원한다.

## 엔터프라이즈 유스케이스 세 가지 [03:09]

LangChain4j의 여러 유스케이스 중 이번 lab 애플리케이션 설계를 이끈 세 가지를 골라 설명했다.

1. **엔터프라이즈 콘텐츠 위의 RAG.** 내부 문서, PDF, 티켓, Confluence 페이지, 지식 베이스 요약에 쓴다. 찾아 보지 않고 LLM에 요청을 보내면 context window가 터지고 비용도 크다. 임베딩과 vector store로 관련 조각을 찾아 요청에 넣어야 인용이 붙은 더 정확한 답을 얻고 hallucination이 줄어든다.
2. **Tool / function calling.** 티켓 생성, HR 시스템 조회, 재고 확인처럼 "실제로 무언가를 하는 assistant"를 만든다. 단순 prompt-response 챗봇에서, 명확한 통제 지점이 있는 workflow 자동화로 넘어간다.
3. **multi-step workflow와 agent.** triage, 쇼핑 카트 옵션 비교처럼 추론과 여러 동작이 필요한 복잡한 작업은 여러 agent가 필요하다. 요약하거나 선택지를 고르는 좀 더 구체적인 결정을 하는 agent를 workflow에 넣으면, 여러 서비스에 흩어진 수작업 orchestration보다 단위 테스트하기 쉽고 유지보수할 사람이 이해하기도 쉽다.

## Helidon 소개와 tip & tail 정렬 [05:16]

Helidon은 Java 마이크로서비스 프레임워크이지만 팀은 라이브러리에 가깝다고 생각한다. 기능을 희생하지 않고 단순함과 성능의 균형을 잡는 것이 목표다. 슬라이드는 Helidon을 Java, Cloud, AI의 교집합으로 그리고 세 축의 특징을 정리한다.

- **Java:** 기능을 희생하지 않는 단순함과 성능, 새 JDK 릴리스와 Java 기능의 조기 도입, 처음부터 virtual thread 위에 지은 가볍고 빠른 구조
- **Developer-friendly:** 프로그래밍·API·패키징 모델 선택지, 깔끔한 코드를 쓰고 이해하고 디버깅하고 유지보수하는 생산성, 컨테이너와 Kubernetes 대응
- **Loaded for AI:** 모델·임베딩 저장소 등 LangChain4j 기본 통합, 확장 가능한 virtual thread 기반 MCP server, workflow나 동적 agent를 이용한 agentic AI orchestration

Helidon은 몇 년 동안 Java의 새 기술을 공격적으로 조기 도입해 왔는데, 이제 이를 공식화해 릴리스 로드맵을 Java의 tip & tail 모델에 맞춘다. 방금 Helidon 4.4가 나왔고, 다음 릴리스는 Java 27에 맞춘 **Helidon 27**이다. 이 릴리스에서는 Java tip에서 쓸 수 있는 기능을 적극적으로 채택할 수 있다. 이후 Helidon 29와 Java 29가 새 LTS가 된다. 기업은 최신 성능 개선과 기능을 원하면 tip 릴리스를, 오래 운영하고 유지보수할 애플리케이션이면 LTS 릴리스를 고르는 식으로 선택할 수 있다.

## 하나의 프레임워크, 두 가지 스타일: declarative API [06:20]

Helidon은 오랫동안 두 가지 flavor를 제공했다.

- **Helidon MP:** MicroProfile 명세 기반으로, Jakarta 계열 annotation이 CDI 컨테이너를 구동한다.
- **Helidon SE:** "마법이 없는" Standard Edition으로, 함수형 builder 스타일 API로 라우트와 엔드포인트를 직접 만든다.

고객들은 그 중간을 원했다. annotation의 개발 생산성은 갖고 싶지만 CDI 주입 컨테이너는 원하지 않았고, 매우 빠른 시작 시간과 예측 가능한 동작을 원했다. 그래서 Helidon은 **컴파일 타임에 완전히 처리되는 annotation**을 구현했다. annotation processor가 코드를 생성하는데, 생성된 코드는 직접 썼을 법한 SE의 함수형 builder 스타일 코드와 똑같아서 target 디렉터리에서 그대로 열어 볼 수 있다. annotation 스캐닝도 없고 시작 시점의 비결정적 동작도 없어서 이해하기 쉽고, Project Leyden과도 잘 맞으며 시작이 빠르다.

슬라이드가 정리한 두 스타일의 특징은 다음과 같다.

| Imperative | Declarative |
|---|---|
| 그냥 평범한 Java | 가볍고 고성능인 빌드 타임 dependency injection |
| 코드에 쓴 그대로 동작 | 런타임 reflection, 스캐닝, bytecode 조작 없음 |
| 개발자가 완전히 통제 | 내부적으로 imperative 코드를 생성해 디버깅이 단순 |
| | dependency injection으로 인한 성능 비용이 거의 없음 |
| | 생산성을 위해 annotation 사용 |

declarative 쪽 예시 코드는 Spring 같은 프레임워크에서 기대하는 모양과 비슷하다.

```java
@RestServer.Endpoint
@Http.Path("/greet")
@Service.Singleton
class GreetEndpoint {

    private static final HeaderName HEADER = HeaderNames.create("X-DEV2DEV");

    @Http.GET
    String getDefaultMessageHandler(@Http.HeaderParam(HEADER_NAME) String name) {
        return "Hello " + name + "!";
    }
}
```

imperative 쪽은 `HttpService`를 구현하고 `routing(HttpRules rules)`에서 `rules.get("/", this::getDefaultMessageHandler)`로 핸들러를 등록한 뒤, 핸들러에서 `response.send("Hello " + request.headers().get(HEADER).get() + "!")`를 호출하는 평범한 Java 코드다.

## virtual thread로 다시 지은 웹 서버 [08:27]

![Virtual-Thread base makes scale normal and effortless](../slides/11_ewSwIZvN9lY/09m15s.jpg)

virtual thread는 JVM이 관리하는 경량 스레드로, 이제 platform thread라 불리는 OS 스레드와 구별된다. Helidon 1~3에서는 요청마다 OS 스레드 하나를 할당했고, 스레드 풀 크기가 웹 서버 확장성의 한계가 됐다. 이 한계 때문에 reactive 패턴이 발전했는데, 강력하지만 제대로 쓰기 어렵다. 특히 새벽 2시에 장애가 터졌을 때 reactive 시절의 stack trace에는 맥락이 없다. 메서드 두 단계 깊이만 보여 주니, 로그를 뒤져 무슨 일이 있었는지 추적해야 했다. 그래서 Project Loom이 virtual thread를 만든 것은 성능은 물론 유지보수성 측면에서도 큰 이득이었다. JDK 19에서 처음 등장했고 JDK 21에서 정식 기능이 됐다.

슬라이드의 비교는 다음과 같다.

- Helidon v1~3: Helidon(reactive) WebServer → Netty → Platform Threads
- Helidon 4: Helidon(blocking) Virtual Thread WebServer → Virtual Threads → Platform Threads. JDK 21+와 Java virtual thread 기반으로, 서버 계층을 처음부터 새로 만들었고, Java 팀과 협력해 개발했으며, virtual thread를 위해 설계되어 이를 전면 활용하고, 모든 요청이 각자의 virtual thread에서 실행된다.
- 결과: 더 빠른 기동, 더 적은 자원, 더 높은 확장성, 더 낮은 비용, 더 단순한 프로그래밍, 더 나은 보안

| | Platform(OS) thread | Java virtual thread |
|---|---|---|
| 메모리 오버헤드 | 수백 KB ~ 수 MB | 수백 바이트 |
| 동시 실행 상한 | 수천 | 수백만 |

슬라이드 하단에는 Brian Goetz의 "I think Loom is going to kill reactive programming"이라는 발언 링크도 달려 있다.

Eberhard는 Java Platform Group에 공을 돌린다. JDK 21에서 virtual thread가 정식 지원됐지만 pinning 문제가 있었다. 요청 처리 중 virtual thread가 carrier thread(platform thread)를 내놓아 다른 virtual thread가 쓰게 해야 하는데, pinning이 걸리면 virtual thread가 platform thread에 붙어 있어 확장성이 떨어진다. LTS인 JDK 21을 쓰고 싶었던 고객들은 이 문제를 JDK 21에서 고쳐 달라고 요구했다. 그러나 Java 팀은 수정 과정에서 JVM 런타임 깊숙이 많은 변경이 필요하다는 것을 깨닫고 JDK 21로 backport하는 것이 안전하지 않다고 판단했다. 수정은 JDK 23에, 추가 수정은 JDK 24에 들어갔고 JDK 21에는 backport되지 않았다. 처음에는 Helidon 팀도 답답했지만, 돌이켜보면 옳은 선택이었고 tip & tail 모델이 이 기능으로 입증됐다고 본다. Helidon은 키노트에서 언급된 대로 JVM의 이점을 사용자에게 전달하기 위해 필요한 일을 하는 공격적인 조기 도입자로서, 웹 서버를 virtual thread 위에 처음부터 다시 구현했다.

![Performance Comparison: Plaintext 처리량](../slides/11_ewSwIZvN9lY/12m50s.jpg)

그 결과 초당 요청 수에서 큰 성능 향상을 얻었다. "Millions of threads. Zero drama. Scale without guilt."라는 부제의 Plaintext 비교 차트(단위: 백만)는 대략 다음과 같다.

| 프레임워크 | Plaintext 처리량(차트 판독, 백만 단위) |
|---|---|
| Dropwizard | 약 0.6 |
| Spring WebFlux | 약 2.4 |
| Quarkus Reactive | 약 7.4 |
| Helidon | 약 9.9 |

Spring WebFlux에서 Helidon으로 향하는 화살표에 "+306%"가 표시되어 있다.

## Helidon 통합 목록과 Helidon 4.4 [13:42]

![The Periodic Table of Helidon](../slides/11_ewSwIZvN9lY/13m40s.jpg)

Helidon은 LangChain4j 외에도 많은 백엔드 통합을 갖고 있다. "Helidon 주기율표" 슬라이드는 프로토콜(MCP, JSON-RPC, HTTP 1.1/2, gRPC, WebSocket 등), 로깅·메트릭·트레이싱(OpenTelemetry, Prometheus, Zipkin, Jaeger 등), 메시징(Kafka, JMS, Oracle AQ), 영속성과 DB(Hibernate, EclipseLink, Oracle, MySQL, PostgreSQL, MongoDB, Neo4j 등), fault tolerance, 보안(OCI Vault, HashiCorp Vault, Keycloak, OIDC 등), 테스트, 배포 플랫폼, JSON(Helidon JSON, Jackson, JSON-B, JSON-P), Helidon AI(MCP Server, MCP Client, LangChain4j Agents, LangChain4j Services), AI provider(OCI Generative AI, OpenAI, Ollama, Cohere), embedding store(Coherence, Oracle DB)와 Jakarta EE, MicroProfile 명세까지 한 장에 배치한다. 이 목록은 계속 늘어날 예정이다.

![Helidon 4.4 주요 변경](../slides/11_ewSwIZvN9lY/14m15s.jpg)

Helidon 4.4의 변경 사항은 네 범주로 정리된다.

- **Java:** Java Verified Portfolio(JVP)를 통한 상용 지원, tip & tail 도입, Leyden을 이용한 시작 시간 개선
- **New Features:** 확장된 declarative API, Helidon JSON(역시 빌드 타임 annotation 코드 생성 기반 JSON 파서), throughput limit(요청 rate limiting을 위한 여러 선택지), OpenTelemetry(AI 쪽 지원 포함)
- **AI:** Agentic LangChain4j(agentic workflow, agent 안의 MCP client), 강화된 LangChain4j 통합(개편된 설정, 다중 모델 지원, 이름 붙은 모델과 agent, Helidon bean으로서의 guardrail), MCP spec 업데이트
- **Enhancements:** 성능 향상(HTTP/2, gRPC, Prometheus 출력), DB 26ai 지원, 소소한 개선, 버그 수정, 의존성 업데이트

## AI building block과 Helidon AI [15:20]

AI 애플리케이션의 building block으로 vector DB, 언어 모델(초대형·대형·소형), AG(retrieval, cache, graph), MCP, agent, 보안, 프라이버시, guardrail, orchestration을 든다. Helidon AI는 이 블록들을 묶는 확장 중인 상위 모듈이다.

- **LangChain4j:** 동급 최고의 AI 통합 프레임워크, Java 기반 오픈소스, cloud native AI 서비스 구축을 단순화, LLM·vector store·Gen AI 서비스와 추상화·패턴 지원
- **Helidon MCP:** MCP 프로토콜 구현(모델이 context, tool, 데이터를 소비하는 방식 정의), Helidon으로 MCP server 구축, 프로토콜 개정을 따라감, Java virtual thread를 써서 확장 가능
- **Agentic AI:** agentic workflow, 동적 agent, 고성능, AI agent를 마이크로서비스로 구축

MCP server는 Helidon이 MCP endpoint 생성 API를 기본 제공하고, declarative와 imperative 중 원하는 스타일로 구현할 수 있다.

## 데모 애플리케이션: Helidon Agentic Assistant [15:54]

![The Helidon Agentic Assistant 에이전트 그래프](../slides/11_ewSwIZvN9lY/16m05s.jpg)

lab에서 만들 애플리케이션은 Helidon MP와 Helidon SE에 대한 질문에 답하는 **Helidon Agentic Assistant**다. 소스는 GitHub의 helidon-labs 저장소(`hols/langchain4j-agentic`)에 있다. Helidon 문서를 MP용과 SE용 두 개의 RAG 저장소로 나눠 적재했고, UI는 평범한 채팅 화면이다("UI에는 돈을 쓰지 않는다").

흐름은 다음과 같다.

1. `ChatBotEndpoint`(`POST /chat`)가 질문과 이전 대화 요약(`previousSummary`)을 받는다.
2. `HelidonExpertAgent`(`@SequenceAgent`)가 sub-agent를 순서대로 실행한다.
3. `FlavorClassifierAgent`가 질문이 SE인지 MP인지 분류해 `flavor` 키로 출력한다.
4. `FlavorRouterAgent`가 flavor에 따라 조건부로 `HelidonSeExpert` 또는 `HelidonMpExpert`에 질문을 넘긴다. 각 expert는 자기 content retriever(`se-content`, `mp-content`)를 쓰고 결과를 `lastResponse`로 출력한다.
5. `SummarizerAgent`가 대화 요약을 갱신해 `nextSummary`로 출력하고, 최종 `ExpertMessage`가 반환된다.

다이어그램 하단은 agent에 연결된 모델과 tool을 보여준다. `cheap-model`은 classifier와 summarizer가, `expensive-model`은 SE expert와 MP expert가 쓴다. `CliTools`(`@Ai.Tool`), 선택 사항인 MCP client(`@Ai.McpClients`), content retriever(`se-content`/`mp-content`)도 연결되어 있다. 이 전체 workflow와 vector store 질의를 LangChain4j가 관리한다.

## 책임 분담과 가장 단순한 예제 [17:00]

| Helidon이 제공 | LangChain4j가 제공 |
|---|---|
| 애플리케이션 시작과 lifecycle | agent 정의 |
| dependency injection / service registry | agent orchestration |
| HTTP endpoint 노출 | prompt template |
| JSON binding | 모델 binding |
| 설정(configuration) | tool calling |
| 정적 web UI 호스팅 | retrieval 통합 |

Eberhard가 특히 강조한 것은 설정이다. LangChain4j API를 직접 쓰는 것도 가능하지만, OpenAI 계열 모델 대신 다른 모델을 쓰거나 Oracle DB 대신 다른 백엔드를 쓰려면 적어도 builder 패턴 코드 일부를 바꿔야 한다. LangChain4j의 프런트엔드 API는 일관적이지만 모델이나 저장소 선택이 바뀌면 코드도 바뀐다. Helidon은 YAML 설정 모델로 HTTP endpoint와 포트, 각종 통합, LangChain4j 세부 설정까지 구성할 수 있게 해서 이 문제를 없앤다.

```java
@Ai.Service
public interface ChatAiService {
    String chat(String question);
}

var chatSvc = Services.get(ChatAiService.class);
String response = chatSvc.chat("Tell me a joke about Java");
```

```yaml
# ./application.yaml
langchain4j:
  open-ai:
    chat-model:
      enabled: true
      api-key: "demo"
      model-name: "gpt-4o-mini"
```

다른 모델로 바꾸려면 설정만 고치고 다시 실행하면 된다. 코드는 바꾸지 않는다.

## declarative agent 정의와 모델 binding [20:12]

classifier agent는 사용자의 질문이 Helidon MP에 관한 것인지 SE에 관한 것인지 판단한다. 이 정도 질문은 싼 모델로 충분하다. orchestration을 할 때는 쉬운 질문을 저렴한 agent에 맡겨 비용을 아끼는 설계가 중요하다.

```java
@Ai.Agent("flavor-classifier")
@Ai.ChatModel("cheap-model")
public interface FlavorClassifierAgent {

    @UserMessage("""
            Analyze the following user request about Helidon framework and categorize it as 'mp' - MicroProfile flavor
            or 'se' - Standard Edition flavor of Helidon.

            In case the request doesn't belong to any of those categories categorize it as 'se'.
            Reply with only one of those words and nothing else.
            The user request is: '{{question}}'.
            """)
    @Agent(value = "Categorize a user request", outputKey = "flavor")
    HelidonFlavor classify(@V("question") String question);
}
```

`@Ai.Agent`와 `@Ai.ChatModel`은 Helidon annotation이고, 모델은 문자열 이름("cheap-model")으로 참조한다. `@UserMessage`는 LLM에 보낼 prompt를 주입하는 LangChain4j 기능이다. 핵심은 `outputKey = "flavor"`다. 분류 결과가 agentic session에 `flavor` 키로 저장되고, 다음 agent는 key-value 저장소처럼 그 값을 꺼내 쓴다. 이렇게 공유 context를 통해 정보가 agent에서 agent로 흐른다.

## sequence로 agent orchestration [21:17]

front door 역할을 하는 `HelidonExpertAgent`는 세 sub-agent에 순서대로 일을 위임한다.

```java
@Ai.Agent("helidon-expert")
public interface HelidonExpertAgent {

    @SequenceAgent(outputKey = "jsonResponse", subAgents = {
            FlavorClassifierAgent.class,
            FlavorRouterAgent.class,
            SummarizerAgent.class
    })
    @SystemMessage("""
            You are Frank, a helpful Helidon expert.
            ...
            Use the following conversation summary to keep context and maintain continuity:
            {{previousSummary}}
            """)
    ExpertMessage chat(@V("question") String question, @V("previousSummary") String previousConversationSummary);
}
```

대화 요약이 system message에 포함되어 agent에 전달되기 때문에 대화 흐름이 유지된다.

## guardrail [22:20]

Eberhard는 lab 애플리케이션을 만든 동료들이 결국 guardrail을 빼 버렸다는 것을 나중에 알았지만, 실제 애플리케이션에서는 중요한 building block이라 소개하기로 했다고 말한다. LangChain4j는 입력과 출력 guardrail을 모두 탄탄하게 지원한다.

- **입력 guardrail:** 사용자 prompt가 LLM에 가기 전에 Java 코드로 검사한다. prompt injection 공격을 막을 기회다. 앞선 키노트에서 소개된 질병 연구 지원 애플리케이션은 누군가 이를 생물무기 개발에 악용할 수 있다는 우려 때문에, 사용자가 질병 치료가 아니라 약물의 독성을 높이려 하는지 요청을 검사했다. 원치 않는 키워드나 경쟁사 이름을 찾는 단순한 Java 메서드일 수도 있고, guardrail 자체가 하나의 agent일 수도 있다. "다음 요청이 부적절한지 판단하라"는 prompt로 싼 모델에 먼저 물어보고, 통과하면 비싼 LLM에 전체 요청을 보내는 식이다.
- **출력 guardrail:** LLM 응답에서 hallucination이나 부적절한 내용의 징후를 찾는다. Chick-fil-A의 챗봇이 비꼬는 투로 고객에게 Arby's에 가라고 권했다면 이를 막고 재시도하게 할 수 있다. LangChain4j annotation으로 LLM에 다시 요청하는 시퀀스를 구성할 수 있다.

```java
@Ai.Agent("helidon-se-expert")
public interface HelidonSeExpert {

    @UserMessage("""
            You are a Helidon SE expert.
            Analyze the following user request about Helidon SE and provide the best possible answer.
            The user request is {{request}}.
            """)
    @Agent(value = "A Helidon SE expert", outputKey = "response")
    @InputGuardrails(ForbiddenWordsInputGuardrail.class)
    String askExpert(@V("request") String request);
}
```

가장 단순한 형태인 금지어 검사 guardrail은 그냥 Java 코드다. Helidon 4.4부터 guardrail을 Helidon bean(`@Service.Singleton`)으로 등록할 수 있다.

```java
@Service.Singleton
public class ForbiddenWordsInputGuardrail implements InputGuardrail {

    ...

    @Override
    public InputGuardrailResult validate(UserMessage userMessage) {
        for (String forbiddenWord : forbidden) {
            if (userMessage.singleText().contains(forbiddenWord)) {
                return this.fatal("Inappropriate Helidon question! Prompt containing: " + forbiddenWord);
            }
        }
        return this.success();
    }
}
```

## 로컬 tool [25:32]

MCP server 이전에, LangChain4j는 현재 Java 런타임의 평범한 메서드를 LLM이 호출할 수 있는 tool로 노출할 수 있다. 데모에서는 설치된 Helidon 버전을 알려 주는 tool을 정의했다. 발표에서는 Helidon CLI의 버전을 확인하는 tool이라고 설명했지만, 슬라이드 코드는 설정값을 읽어 버전을 돌려준다.

```java
@Ai.Agent("helidon-se-expert")
@Ai.Tools(CliTools.class)
public interface HelidonSeExpert {

    @UserMessage("""
            You are a Helidon SE expert.
            Analyze the following user request about Helidon SE and provide the best possible answer.
            The user request is {{question}}.
            """)
    @Agent(value = "A Helidon SE expert", outputKey = "lastResponse")
    String askExpert(@V("question") String question);
}
```

```java
@Service.Singleton
public class CliTools {

    @Tool("Returns a version of the latest released Helidon")
    String getLatestHelidonVersion() {
        var version = config.get("app.latest-helidon-version").asString().orElse("4.0.0");
        LOGGER.log(INFO, "Latest released Helidon version: " + version);
        return version;
    }
}
```

## 데모 1: 분류·라우팅·요약 [26:37]

![데모 화면: Helidon Agentic Assistant 응답](../slides/11_ewSwIZvN9lY/28m25s.jpg)

lab의 최종 버전을 `java -jar target/helidon-agentic-assistant.jar`로 실행하자 8080 포트에서 서버가 떴다. 로그에는 Helidon SE 4.4.0 기동, incubating feature(JSON Binding)와 preview feature(LangChain4j, In-Process Models, OpenAI) 사용 경고가 함께 찍혔다. lab 참가자는 RAG나 일부 tool이 빠진 bootstrap 서비스에서 출발해 하나씩 추가하고 설정하는 방법을 배우게 된다.

1. 먼저 "Are you alive?"라고 묻자 assistant가 Helidon 서비스의 health endpoint에 빗대어 `curl http://localhost:8080/health/live`로 liveness를 확인하는 방법을 답했다.
2. "What specifications are included in Helidon MP?"를 보내자 콘솔에 `Activate MP Expert!` 로그가 찍혔다. classifier가 MP 질문으로 판단했고, workflow가 MP RAG를 쓰는 agent로 요청을 넘긴 것이다. 답변은 "Helidon MP bundles a set of MicroProfile specifications…"로 시작해 MicroProfile Metrics 등 명세와 의존성 예시를 정리했다.
3. "How is dependency injection performed in Helidon SE?"는 SE expert로 라우팅됐다. 응답이 조금 느렸는데, lab의 외부 의존성을 줄이려고 실제 vector store 대신 LangChain4j의 파일 기반 content retriever와 in-memory vector store를 썼기 때문이다. 답변에는 `helidon-service-registry` 의존성 추가, annotation processing 활성화, `@Service`, `@Service.Inject`, `@Configuration.Value` 사용법 같은 단계와 코드가 포함됐다.
4. "Give me a summary of our conversation"을 요청하자 SE의 dependency injection 부분만 요약하고 앞선 MP 대화는 빠졌다. Eberhard는 "기대한 그대로는 아니지만 AI와 함께하는 삶이 원래 그렇다"며 넘어갔다.

## 설정 파일 살펴보기 [30:05]

`application.yaml`에서 구성되는 요소는 다음과 같다.

- `server`: host `0.0.0.0`, port `8080`, classpath의 `/WEB`에서 `index.html`을 제공하는 static content 설정
- `declarative: ignore-incubating: true`: 데모의 일부 기능이 incubating 상태라 이를 허용하는 설정. Helidon은 OpenJDK처럼 모든 public API를 stable과 incubating으로 구분하기 시작했고, OpenJDK 수준에 이르려면 아직 단계가 남았지만 큰 진전이라고 설명했다.
- `langchain4j.providers`: in-process 임베딩 모델 provider(`lc4j-in-process`, `all_minilm_l6_v2`)와 `open-ai` provider. open-ai는 OCI Generative AI의 OpenAI 호환 API에 연결되며 API 키는 `${OCI_API_KEY}`로 주입한다. lab에서는 참가자에게 API 키를 나눠 준다.
- 모델: `cheap-model`은 `meta.llama-4-scout-17b-16e-instruct`, `expensive-model`은 `openai.gpt-oss-120b`
- `embedding-stores`: `se-embedding-store`와 `mp-embedding-store`. 둘 다 `lc4j-in-memory` provider이고 각각 `se-embeddings.json`, `mp-embeddings.json` 파일에서 로드한다.
- `content-retrievers`: `se-content-retriever`와 `mp-content-retriever`가 각 embedding store를 사용한다.
- `mcp-clients`: `cli-tools-mcp-server`의 uri `http://localhost:8081/cli`가 주석 처리되어 있다.
- `app`: `latest-helidon-version: 4.4.0-FROM-TOOL`, `docs-zip-path`

애플리케이션 코드에는 "이 agent는 cheap model을 쓴다"는 annotation만 있다. 싼 모델이 너무 싸서 성능이 부족하면 코드 수정 없이 설정만 바꿔 교체할 수 있다.

## 데모 2: 로컬 tool을 MCP server로 바꾸기 [33:18]

![설정의 mcp-clients 부분](../slides/11_ewSwIZvN9lY/35m15s.jpg)

로컬 tool로 만든 버전 조회 기능을 MCP server로 리팩터링할 수 있다. `mcp-server` 모듈의 `CliToolsMcpServer`는 `io.helidon.extensions.mcp.server.Mcp`, `McpToolResult`, `io.helidon.json.schema.JsonSchema` 등을 import하고, `@Mcp.Path("/cli")`와 `@Mcp.Server("cli-tools-mcp-server")` annotation으로 MCP server 이름과 경로, 제공 tool을 선언한다.

애플리케이션 쪽 변경은 두 가지뿐이다.

- 설정에서 `mcp-clients` 블록의 주석을 해제해 MCP server가 있다는 것을 알린다.
- agent의 `@Ai.Tools` annotation을 `@Ai.McpClients`로 바꾼다. 실제 `HelidonSeExpert` 소스에는 `@Ai.Tools(CliTools.class)` 아래 `// Use MCP instead of @Ai.Tools`, `//@Ai.McpClients("cli-tools-mcp-server")` 주석이 준비되어 있다.

로컬 tool 버전을 종료하고, 별도 창에서 MCP server를 띄운 뒤, 이 두 가지가 바뀐 버전의 애플리케이션을 실행했다. 그리고 "please give me only the CLI command to generate a Helidon SE quickstart"라고 물었다. 이 질문은 CLI 버전 정보를 반드시 조회하게 만든다. 응답은 다음과 같았다.

```bash
helidon init --batch
  --version 4.4.0-FROM-MCP-SERVER
  --name my-se-quickstart
  -Dpackage=io.helidon.quickstart.se
  -Dflavor=se
  -Dapp-type=quickstart
```

MCP server는 버전을 `4.4.0-FROM-MCP-SERVER`로 하드코딩해 돌려주므로, 이 값이 들어간 것으로 MCP server를 거쳤다는 것을 확인할 수 있다. 로컬 tool 버전이라면 설정의 `4.4.0-FROM-TOOL`이 나왔을 것이다. lab 문서(`08_bonus_using_mcp_server.md`)는 expert prompt가 MCP 전용 표현이 아니라 일반적인 "tool"이라는 말을 쓰기 때문에, 로컬 `@Ai.Tools`에서 `@Ai.McpClients`로 바꿔도 같은 지시가 계속 작동한다고 설명한다.

## 요약 [36:45]

![Summary: Java + Helidon + LangChain4j = High Performance, Productive AI Platform](../slides/11_ewSwIZvN9lY/37m10s.jpg)

- **Java:** 고성능 런타임, 실전 검증, 넓은 개발자 풀
- **Helidon:** virtual thread로 가볍고 빠름, AI 애플리케이션을 마이크로서비스로 개발, cloud-native하고 확장 가능
- **LangChain4j:** AI용 통합 고수준 API, provider·모델·저장소 지원, 빠른 발전
- **= High Performance, Productive AI Platform:** 견고하고 고가용성, 모든 클라우드 provider에서 사용 가능, 잘 훈련된 아키텍트 풀

## Q&A [37:25]

- **Q. chat memory는 어떻게 처리하나? HTTP session과 연동해 주는 기능이 있나?**
  A. chat memory는 LangChain4j가 처리하고, 메모리 크기 같은 설정도 LangChain4j 쪽에 있다. Helidon에는 쿠키 등을 기반으로 HTTP session을 자동으로 chat memory에 매핑하는 기능은 없다. 마이크로서비스 구조이므로 세션을 나타내는 인자를 직접 전달해야 한다.

## 정리

- Helidon 4 웹 서버는 virtual thread 위에서 처음부터 다시 만들어졌다. 요청마다 virtual thread를 쓰는 blocking 스타일로 reactive 수준 이상의 처리량을 내면서도 stack trace와 디버깅은 단순하다. pinning 수정은 JDK 23·24에 들어갔으므로 최신 JDK를 쓰는 편이 유리하다.
- declarative API는 annotation을 컴파일 타임에 처리해 평범한 SE 코드를 생성한다. 런타임 reflection과 스캐닝이 없어 시작이 빠르고, Leyden·native image와도 잘 맞으며, 생성된 코드를 직접 열어 볼 수 있다.
- agent workflow는 `@Ai.Agent`, `@SequenceAgent`, `outputKey` 기반 공유 context로 선언적으로 구성된다. 분류나 요약 같은 쉬운 단계는 `cheap-model`, 전문 답변은 `expensive-model`처럼 모델을 이름으로 나눠 비용을 관리할 수 있다.
- 모델, 임베딩 저장소, content retriever, MCP client를 `application.yaml`에서 관리하므로 provider나 모델 교체가 코드 변경 없이 가능하다.
- 로컬 `@Tool`을 MCP server로 옮길 때 애플리케이션 쪽 변경은 annotation(`@Ai.Tools` → `@Ai.McpClients`)과 설정 주석 해제뿐이다. prompt에 MCP 전용 표현을 쓰지 않으면 같은 지시가 그대로 동작한다.
- guardrail은 Helidon bean으로 등록하는 Java 클래스이거나 싼 모델을 쓰는 별도 agent일 수 있다. 데모 앱에서는 빠졌지만 prompt injection과 부적절한 출력을 막기 위해 실제 서비스에는 넣어야 할 요소다.
