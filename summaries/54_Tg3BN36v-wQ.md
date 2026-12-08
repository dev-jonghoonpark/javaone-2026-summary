---
index: 54
id: Tg3BN36v-wQ
title: "Reliable AI Agents Using Domain Modeling with Koog in Java"
title_ko: "Koog과 도메인 모델링으로 Java에서 신뢰할 수 있는 AI 에이전트 만들기"
speakers: ["Vadim Briliantov (JetBrains)"]
type: talk
category: ai
tags: ["Koog", "AI Agents", "Domain Modeling", "Graph Strategy", "GOAP", "Persistence", "History Compression", "Spring Boot"]
tldr: "JetBrains Koog의 Java API 출시 발표. 모든 도구를 열어 둔 while 루프 대신 도구 범위와 입출력 타입이 정해진 subtask를 타입 안전한 그래프로 이어 에이전트를 통제하고, chat memory·persistence·observability·history compression으로 엔터프라이즈 수준의 신뢰성과 비용 효율을 확보하는 방법을 은행 지원 에이전트 예제로 보여 준다."
---

## 개요

발표자 Vadim Briliantov는 JetBrains에서 2017년부터 일해 온 개발자로 IntelliJ, 라이브러리, Ktor, Qodana Cloud를 거쳐 지금은 JVM용 AI 에이전트 프레임워크 Koog을 만들고 기술 리드를 맡고 있다. 스스로를 커피 애호가라고 소개하고, 발표 전체를 "매번 똑같이 맛있는 커피를 내리는 일"에 빗대어 끌고 간다. 커피 맛을 망치는 가장 큰 적은 무작위성이고, 이를 잡으려면 정밀한 도구와 정밀한 레시피가 둘 다 있어야 한다. AI 에이전트도 같다. 도구(tool)만으로는 결과를 보장하지 못하고, 에이전트가 따라야 할 레시피, 즉 통제 가능한 전략(strategy)이 필요하다.

핵심 주장은 한 문장으로 요약된다. "Naive prompting은 희망을 주고, domain modeling은 신뢰할 수 있는 계약을 준다." 해야 할 일을 텍스트 프롬프트로 길게 설명하는 대신, 모델이 반드시 채워야 하는 결과를 Java record 같은 타입으로 정의하고 단계마다 쓸 수 있는 도구를 제한한다. 이렇게 만든 subtask를 타입 호환성이 컴파일 타임에 검사되는 그래프로 연결하면 에이전트 흐름을 개발자가 쥐게 된다.

발표는 은행 백엔드용 고객 지원 에이전트를 단계적으로 키워 가는 방식으로 진행된다. 4줄짜리 기본 에이전트에서 출발해 도구 정의, Spring Boot 통합, chat memory를 붙이고, 기본 전략의 문제를 짚은 뒤 도메인 모델링 기반 그래프 전략으로 바꾼다. 이어 functional·planner(GOAP) 전략을 소개하고, 운영 단계 문제인 장애 복구(persistence), 관측성(observability), 비용과 긴 컨텍스트(history compression)를 차례로 다룬다. 이날은 Koog의 Java API가 처음 공개되는 날이기도 했다.

## 커피 비유와 AI 에이전트의 구조 [00:00]

대부분의 사람에게 커피는 버튼 하나로 끝나는 일이지만, 발표자는 매일 아침 "완벽하게 재현 가능한 맛"을 위해 싸운다고 말한다. 포터필터에 원두 가루를 담는 방식만 달라도 과소 추출이나 과다 추출이 생긴다. 그래서 가루를 고르게 펴 주는 coffee stirrer 같은 도구까지 쓴다. 슬라이드 문구 그대로 "Randomness → unreliability"이고, "Precise recipe = more control"이다. 레시피를 Java 개발자와 공유한다면 파라미터를 담은 record 클래스로 정의하겠다고 한다. 레시피 인스턴스 하나만 보면 어떤 맛이 나올지 정확히 알 수 있기 때문이다.

```java
public record CoffeeRecipe(
    String beanOrigin,
    String beanName,
    int roastLevel,         // 1-10
    double grindingLevel,   // 0-10
    double inputWeight,     // grams
    double outputWeight,    // grams
    int temperature,        // 90-100 °C
    double pressure,        // 1-12 bars
    int extractionTime      // seconds (0-60)
) {}

var recipe = new CoffeeRecipe(
    /* beanOrigin = */ "Indonesia, Java",
    /* beanName = */ "Java Ijen",
    /* roastLevel = */ 3,          // 1-10
    /* grindingLevel = */ 2.5,     // 1-7
    /* inputWeight = */ 16.1,      // grams
    /* outputWeight = */ 35.4,     // grams
    /* temperature = */ 92,        // °C
    /* pressure = */ 9,            // bars
    /* extractionTime = */ 25      // seconds
);
```

두 번째 슬라이드 제목은 "Precise recipe = guaranteed taste"다. 이 비유가 뒤에 나오는 "결과를 record로 정의한다"는 아이디어로 이어진다.

AI 에이전트는 세 요소로 이루어진다.

- **Environment**: 에이전트가 조작하는 대상. 메일, 브라우저, 셸 같은 것들이다.
- **Agent**: 전략에 따라 전체 흐름을 조율하는 로직.
- **LLM**: 하나 이상의 모델.

사용자 입장에서는 요청을 보내고 결과를 받는 단순한 과정이다. 내부에서는 에이전트가 모델에 요청을 반복해서 보내고, 모델은 매번 일반 텍스트(assistant message) 아니면 tool call을 돌려준다. tool call이면 에이전트가 environment의 도구를 실행해 결과를 다시 모델에 넘긴다. 이 과정은 에이전트를 움직이는 전략이 끝내라고 판단할 때까지 이어진다.

발표자는 청중에게 묻는다. Java 엔지니어가 에이전트를 만든다면 environment는 무엇인가? 답은 "당신의 Java 애플리케이션"이다. 에이전트는 Java 앱 안의 도구를 조율하게 된다. 그러니 "AI니까 Python 기반 에이전트가 Java 앱을 다스려야 한다"는 말은 들을 필요가 없다. 엔터프라이즈가 JVM 위에서 돌아간다면 에이전트도 Java로 만드는 것이 이미 답이라는 주장이다. 인도네시아 자바 원두 봉투("Java Beans") 사진이 농담으로 곁들여졌다.

## Koog 소개와 Java API 출시 [05:18]

JetBrains도 1년 반에서 2년 전에 바로 이 문제에 부딪혔고, 그래서 JVM에서 네이티브로 에이전트를 만드는 오픈소스 프레임워크 Koog을 만들었다. 엔터프라이즈 입장에서 목표로 삼은 특성은 다음과 같다.

- Scalable
- Fault tolerant
- Enterprise-ready, reliable
- Observable
- Cost-optimized

발표자는 Koog이 실험 삼아 만든 프레임워크가 아니라고 강조한다. JetBrains 사내 AI 제품을 만들면서 필요해서 생겼고, 수백만 사용자 규모로 에이전트를 운영하다 맞닥뜨린 문제들의 해법을 프레임워크에 담아 오픈소스로 공개했다. 슬라이드("Battle Tested on JetBrains' Products")에 따르면 2025년 5월 JVM용으로 처음 공개했고 당시에는 Kotlin을 대상으로 했다. GitHub 스타는 약 4,000개다. 사용처로는 JetBrains, Mercedes-Benz, 은행, 분석 플랫폼, S&P 500 기업들이 꼽혔다. 그리고 이날 "Launching Today: Koog for Java", 즉 Java 개발자가 Java로 직접 Koog 에이전트를 만들 수 있는 API를 정식으로 내놓았다. 슬라이드 표기로는 Koog 0.7 이상에서 쓸 수 있다.

![Koog AIAgent 구조: Java 앱, 에이전트, LLM 사이의 흐름](../slides/54_Tg3BN36v-wQ/05m35s.jpg)

## 첫 에이전트: AIAgent.builder [06:22]

Java 개발자에게 익숙한 builder 패턴으로 에이전트를 만든다. 구성 순서는 다음과 같다.

1. Java 애플리케이션의 도구를 등록한다.
2. (선택) 신뢰할 수 있는 로직을 위해 커스텀 전략을 지정한다.
3. 특정 모델, 실행할 프롬프트, 동작을 제어하는 기타 파라미터를 설정한다.
4. 하나 이상의 모델에 연결한다. 예제는 OpenAI지만 Ollama 같은 로컬 모델도 쓸 수 있다.

```java
var agent = AIAgent.builder()
    .toolRegistry(
        ToolRegistry.builder()
            .tools(new SearchTools())
            .tools(new EmailTools())
            .build()
    )
    .graphStrategy("custom-strategy", builder -> ...)
    .agentConfig(
        AIAgentConfig.builder()
            .model(OpenAIModels.Chat.GPT5_2)
            .prompt(
                Prompt.builder("id")
                    .system("System instructions")
                    .build()
            )
            .maxAgentIterations(100)
            .build()
    )
    .promptExecutor(
        PromptExecutor.builder().openAI("API_KEY").build()
    )
    .build();
```

발표자는 커피 이야기로 돌아와, 바쁜 환경에서 일하느라 아침에 커피 내릴 시간도 없는 은행 백엔드 개발자를 돕자고 한다. 은행 앱의 도구를 등록하고, 프롬프트와 모델을 정하고, OpenAI에 연결해서 build한다.

```java
var agent = AIAgent.builder()
    .toolRegistry(bankingTools)
    .systemPrompt(
        "You're a banking assistant"
    )
    .llmModel(OpenAIModels.Chat.GPT5_2)
    .promptExecutor(
        PromptExecutor.builder()
            .openAI("API_KEY")
            .build()
    )
    .build();
```

의미 있는 코드 4줄이면 은행 애플리케이션이 곧바로 에이전트형(agentic)이 된다. 전략을 따로 주지 않아도 Koog의 기본 전략이 적용된다. 물론 이 상태로는 프로덕션에 쓸 수 없고, 발표의 나머지가 이를 다듬어 가는 과정이다. 발표자는 많은 LLM·AI 프레임워크가 이 단계에서 멈춰서 로직을 커스터마이즈하거나 전략을 지정할 수 없게 한다고 지적한다. Koog은 그게 가능하다는 점이 차이다.

실행은 `agent.run("Send 100$ to Mike");`처럼 한다. 사용자가 "Mike에게 100달러 보내줘"라고 하면 에이전트는 Mike의 계좌를 조회하고, 현재 잔액을 확인하고, 송금 도구를 호출한다.

## 도구 개발: ToolSet과 의존성 주입 [09:33]

도구는 "AI 에이전트가 호출할 수 있는 Java 메서드"다. 개발자는 메서드를 정의하고, LLM은 그 인자를 만든다. 출력과 로직은 개발자가 통제하지만, 커스텀 전략이 없으면 호출 순서는 모델이 정한다.

도구 정의 방법은 이렇다.

- 도구 묶음 클래스에 마커 인터페이스 `ToolSet`을 구현한다.
- 모든 메서드를 LLM에 노출할 필요는 없으므로, 도구로 쓸 메서드에만 `@Tool`을 붙인다.
- 반환값이 `String`일 때 그 의미를 사람도 모델도 알기 어렵다. 그래서 `@LLMDescription`으로 메서드와 파라미터의 의미를 모델에 설명할 수 있다(선택 사항).

먼저 메일을 보내는 communication 도구 클래스를 만들고, 다음으로 계좌 읽기 도구를 만든다.

```java
public class CommunicationTools implements ToolSet {

    @Tool
    @LLMDescription("Sends email and waits for reply")
    public String sendEmail(
            @LLMDescription("Email of the recipient")
            String recipientEmail,
            @LLMDescription("Content of the email message")
            String text
    ) { ... }

}
```

```java
public class AccountReadTools implements ToolSet {

    private final String userId;
    public AccountReadTools(String userId) { this.userId = userId; }

    @Tool
    @LLMDescription("Returns a list of matching transactions for the current user")
    public List<Transaction> getLatestTransactions(
        Instant startDate,
        Transaction.Status status
    ) { ... }

    @Tool
    @LLMDescription("Get account balance (in USD) for the current user")
    public Integer getAccountBalance() { ... }

    @Tool
    @LLMDescription("Get account information for the current user")
    public UserAccountInfo readAccountInfo() { ... }
}
```

여기서 중요한 점은 `userId`를 생성자로 주입한다는 것이다. 슬라이드 설명 그대로 "DI for parameters, not accessible to LLM"이다. 사용자 ID나 토큰처럼 모델에 노출하면 안 되는 값은 클래스에 넣어 고정한다. 그러면 에이전트는 지금 인증된 사용자만 대상으로 동작한다. 메서드 구현은 생략하고 선언에 집중했다.

읽기만 하는 에이전트는 또 하나의 대화형 챗봇에 그친다. 사용자 문제를 실제로 해결하는 능동적인 에이전트가 되려면 쓰기 도구도 있어야 한다. 그래서 같은 방식으로 account write 도구를 만든다. 거래에 대한 분쟁 제기, 거래 취소, 송금이 들어간다.

```java
public class AccountWriteTools implements ToolSet {
    private final String userId;
    public AccountWriteTools(String userId) { this.userId = userId; }

    @Tool
    @LLMDescription("Initiates a dispute for the transaction, returns disputeID")
    public String initiateDispute(String transactionId) { ... }

    @Tool
    @LLMDescription("Cancels the specified transaction")
    public Transaction.Status cancelTransaction(String transactionId) { ... }

    @Tool
    @LLMDescription("Transfers money to the recipient")
    public TransferResult transferMoney(
            @LLMDescription("ID of the recipient") String recipientId,
            @LLMDescription("Amount in USD to be transferred") Integer amount
    ) { ... }
}
```

(`transferMoney` 부분은 슬라이드에서 흐리게 표시되어 판독한 것이다.) 결과적으로 도구는 세 그룹이 된다.

- Conversation (사용자와 소통)
- Database Read
- Database Write

## Spring Boot 통합 [12:40]

에이전트는 혼자 돌지 않고 백엔드에 통합되어야 한다. Koog은 Spring Boot 통합을 기본으로 제공한다. Spring YAML 설정에 사용할 모델들과 API 키를 적으면, Koog의 `MultiLLMPromptExecutor`를 서비스에 주입받을 수 있다.

```java
@Service
public class KoogAgentService {
    private final MultiLLMPromptExecutor promptExecutor;

    ...

    public String launchSupportAgent(String userSessionId, String question) {
        var agent = createAgent(userSessionId);

        return agent.run(question, userSessionId);
    }

    ...
}
```

`agent.run`의 두 번째 인자는 사용자 세션 ID다. 같은 에이전트를 여러 번 실행해도 해당 세션에 접근할 수 있고, 여러 사용자에 대해 병렬로 돌릴 수도 있다. 그다음 `/support` 엔드포인트를 만든다. principal로 사용자를 인증·인가하고 사용자 요청을 받아, 에이전트 서비스로 지원 에이전트를 실행한 뒤 결과를 응답으로 돌려준다.

## Chat Memory: 대화 이어 가기 [13:43]

사용자가 나중에 다시 와서 이전 대화를 이어 가고 같은 엔드포인트를 또 호출하면, 당연히 에이전트가 예전 대화를 기억하기를 기대한다. Koog 에이전트는 일회용이 아니라서 같은 세션으로 여러 번 실행할 수 있다. 대화를 특정 저장소에 보관하려면 chat memory feature를 설치한다. Koog에서는 builder에 다양한 feature를 설치(install)하는 방식으로 기능을 붙인다.

chat memory 설정 항목은 다음과 같다.

- **History provider**: 히스토리를 저장할 곳. 인터페이스는 `store`와 `load` 두 메서드뿐이다.
- **Window size**: 히스토리가 지나치게 쌓이지 않도록 예컨대 최근 50개 메시지만 남긴다.
- **Filter**: 어떤 메시지를 저장할지 직접 구현해서 제어할 수 있다.

```java
var agent = AIAgent.builder()
    ...
    .install(ChatMemory.Feature, config -> {
        config.chatHistoryProvider(historyProvider);
        config.windowSize(50);
    })
    .build();

public interface ChatHistoryProvider {
    public void store(String conversationId, List<Message> messages);
    public List<Message> load(String conversationId);
}
```

provider를 직접 구현할 필요도 거의 없다. 널리 쓰이는 데이터베이스는 기본 연동이 있어서, 예를 들어 JDBC로 PostgreSQL을 쓴다면 data source와 테이블 이름(슬라이드에는 TTL도 있다)만 넘기면 사용자별 세션과 이전 히스토리가 저장된다.

```java
// Out-of-the-box Postgres (via JDBC) provider:
var historyProvider = new PostgresJdbcChatHistoryProvider(
    dataSource,
    tableName,
    ttlSeconds
);
```

시연 흐름은 HTTP 요청 파일로 보여 줬다.

```http
###
POST http://localhost:8080/api/support
Content-Type: application/json
Authorization: Bearer <VADIM's TOKEN>

{
  "question": "Send 100$ to Mike"
}
```

1. "Mike에게 100달러 보내줘" → "죄송합니다, 실패했습니다."
2. 같은 엔드포인트로 "왜?" → "잔액이 99달러뿐입니다. 더 적은 금액으로 진행할까요?"
3. "응, 20달러만" → "Mike에게 20달러를 보냈습니다. 새 잔액은 79.9입니다."

세 번 모두 같은 사용자 세션으로 에이전트를 새로 실행했지만 앞선 대화를 기억하고 있다.

## 기본 전략의 문제: LLM에게 너무 많은 통제권 [15:48]

기억은 되지만 아직 통제가 부족하다. 지금 에이전트는 대화, DB 읽기, DB 쓰기 도구를 한꺼번에 쥐고 있고, 시스템의 모든 동작을 LLM이 결정한다. 청중이 바로 "비결정성"이라고 답한다. 슬라이드 표현 그대로 LLM은 "randomly-working guessing machines"이고, 여기에 지나친 통제권을 주면 시스템이 엉망이 된다. 최고의 모델이라도 1%, 0.1%의 확률로 틀릴 수 있고, 엔터프라이즈는 그것을 용납할 수 없다.

문제는 기본 전략에 있다. 대부분의 에이전트가 이 형태에서 멈추고, 대부분의 프레임워크도 이런 단순 루프형 에이전트만 허용한다. JetBrains도 자체 에이전트를 만들며 이 방식으로는 통제가 안 된다는 결론을 내렸다.

![Koog 기본 전략: Ask LLM → Call Tool → Send Result to LLM 루프](../slides/54_Tg3BN36v-wQ/17m25s.jpg)

기본 전략은 사실상 `while (true)` 루프다. 시작 문자열을 LLM에 보내고, 응답이 `Message.Tool.Call`이면 도구를 호출해 `ToolResult`를 다시 LLM에 보낸다. 응답이 `Message.Assistant`가 되면 끝낸다. 직접 구현할 수도 있는 단순한 구조로, 슬라이드("Default Strategy Equivalent")에 옮긴 코드는 이렇다.

```java
var response = agent.requestLLM(input);
while (true) {
    if (response instanceof Message.Assistant)
        return response.getContent();
    else if (response instanceof Message.Tool.Call) {
        agent.executeTool((Message.Tool.Call) response);
        response = agent.requestLLM(input);
    }
}
``` 발표자가 꼽은 문제는 세 가지다.

- **All tools available at once**: 모델에게 선택지가 너무 많아 산만해진다.
- **No guardrails**: 해당 시스템에 맞춘 안전장치가 없다.
- **Requirements are prompted with plain text**: 가드레일을 넣으려 해도 흔히 텍스트 프롬프트로 설명하는 데 그치고, LLM이 그걸 잊지 않기를 바랄 수밖에 없다.

## 도메인 모델링과 Subtask [18:58]

해법은 커스텀 전략이고, 그 접근법으로 naive prompting 대신 domain modeling을 쓴다. 기본 구성 요소는 **subtask**다.

- 문제의 특정 부분에 집중하는 자체 agentic 루프다.
- 제한된 일부 도구만 쓸 수 있다.
- 입력 타입과 출력 타입이 엄격하게 정해져 있다.
- sub-agent처럼 동작하지만 독립 에이전트는 아니다. 기존 에이전트의 일부로서 이전 대화 전체에 접근한다.

subtask는 차례로 쌓아 연결할 수 있다. 원하는 결과를 텍스트로 설명하지 않고 타입 안전한 클래스, 곧 Java record나 POJO로 기술한다. 발표자 비유로는, 지난겨울을 어떻게 보냈고 다음 여름까지 뭘 이루고 싶은지 장황하게 설명해도 손에 남는 건 희망뿐이다. 반면 모델에게 엄격한 타입의 양식을 채우게 할 수 있다. 클래스는 직렬화 가능해야 하고, 필드마다 `@LLMDescription`으로 의미를 알려 줄 수 있다. 모델은 모든 필드가 채워질 때까지 도구를 호출하며 루프를 돌고, 다 채우기 전에는 다음 단계로 넘어가지 못한다.

현실 비유는 은행 대출이다. 말솜씨로 은행 직원을 설득해서 대출을 받을 수는 없다. 여권, 출생 증명서, 소득 증명서 같은 서류를 가져와 정해진 양식을 채워야 다음 단계로 간다. 절차를 건너뛰려 하면 경비원이 막는다. Koog이 바로 그 경비원 역할을 해서, 양식이 다 채워지기 전에는 모델이 다음 subtask로 못 넘어가게 한다. 그래서 결론은 "Naive prompting gives you hope. Domain modeling gives you a contract that you can trust."다.

## 은행 지원 에이전트의 커스텀 전략 설계 [21:05]

![도메인 모델링 기반 전략: Identify Problem → Fix Problem과 AccountIssueSolution record](../slides/54_Tg3BN36v-wQ/22m45s.jpg)

전략은 다음 단계로 구성된다.

1. **Start**: 사용자 요청 문자열을 받는다.
2. **Identify Problem**: 계좌에 무슨 문제가 있는지 파악한다. 도구는 `ConversationTools`, `AccountReadTools`만 허용하고 쓰기는 금지한다. 결과로 `AccountIssueSummary` record를 반드시 채워야 한다(정의는 아래).
3. **Fix Problem**: `AccountIssueSummary`를 받아 문제를 해결한다. 도구는 `AccountReadTools`, `AccountWriteTools`만 허용하고 대화는 금지한다. 결과는 `AccountIssueSolution` record다. 단계끼리는 타입이 호환될 때만 연결된다.
4. **Verify Solution**: 개발자라면 검증도 해야 한다. `AccountIssueSolution`을 받아 Koog이 제공하는 `CriticResult<AccountIssueSolution>`을 낸다. `CriticResult`에는 검증 성공 여부(`isSuccessful`), 실패 시 무엇을 고쳐야 하는지 적은 선택적 문자열 피드백, 그리고 통과시킬 원래 입력이 들어 있다. 이 단계는 다시 사용자와 대화하고 DB를 읽는다.
5. **분기**: 성공이면 `AccountIssueSolution`을 Finish로 보내 종료하고, 실패면 문자열 피드백을 **Adjust** 단계로 보낸다. Adjust는 수정된 `AccountIssueSolution`을 내고 다시 Verify로 간다. 검증을 통과할 때까지 이 루프가 반복된다.

슬라이드에 나온 결과 타입 정의는 이렇다. 먼저 Identify Problem 단계가 채워야 하는 양식이다. 필드마다 `@LLMDescription`으로 의미를 적었다.

```java
@LLMDescription("Full information about the issue with user's bank account")
public record AccountIssueSummary(
    @JsonProperty("accountNumber")
    @LLMDescription("Account number of the user in the database")
    String accountNumber,

    @JsonProperty("username")
    @LLMDescription("Username of the account holder")
    String username,

    @JsonProperty("currentBalance")
    @LLMDescription("Current account balance in US dollars")
    Integer currentBalance,

    @JsonProperty("relatedTransactionId")
    @LLMDescription("ID of the related transaction, if applicable")
    String relatedTransactionId,

    @JsonProperty("disputeId")
    @LLMDescription("ID of the dispute if one was initiated for this issue")
    String disputeId,

    @JsonProperty("problem")
    @LLMDescription("What exactly is the user's issue with their account")
    String problem,

    @JsonProperty("resolved")
    @LLMDescription("Was the issue already resolved during conversation?")
    boolean resolved
) { ... }
```

Koog이 제공하는 검증 결과 타입은 다음과 같은 형태다.

```java
public record CriticResult<T>(
    Boolean successful,
    String feedback,
    T input
) {}
```

Fix Problem 단계의 결과 타입은 이렇다.

```java
@LLMDescription("What has been done to resolve the issue")
public record AccountIssueSolution(
    @JsonProperty("accountNumber")
    @LLMDescription("Account number that was affected")
    String accountNumber,

    @JsonProperty("actionsTaken")
    @LLMDescription("Brief summary of the actions taken")
    String actionsTaken
) { ... }
```

이 전략은 앞서 만든 어떤 것보다 신뢰할 수 있고, 집중되어 있고, 통제 가능하다. 커피와 마찬가지로 도구가 아무리 정밀해도 그것만으로는 결과를 보장할 수 없고, 무엇이 일어날지를 지배하는 올바른 레시피, 즉 전략이 필요하다.

## 전략을 코드로: AIAgentSubgraph와 AIAgentGraphStrategy [24:13]

핵심 구성 요소인 subtask를 만드는 방법부터 본다. 단일 노드가 아니라 루프를 가진 하위 그래프라서 이름이 `AIAgentSubgraph`다.

```java
AIAgentSubgraph.builder()
        .withInput(<Input Data Type>.class)
        .withOutput(<Output Data Type>.class)
        .limitedTools(<Subset(s) of tools>)
        .withTask(input -> "<Final goal of the subtask (text)>")
        .usingLLM(<Model to use for the subtask>)
        .build();
```

`usingLLM`으로 단계마다 모델을 바꿀 수 있다(선택). 실제 은행 에이전트의 단계들은 다음과 같다.

```java
var identifyProblem = AIAgentSubgraph.builder()
        .withInput(String.class)
        .withOutput(AccountIssueSummary.class)
        .limitedTools(communicationTools, databaseReadTools)
        .withTask(input -> "Identify the problem with the user and formulate a problem description")
        .usingLLM(OpenAIModels.Chat.GPT5_2)
        .build();

var fixProblem = AIAgentSubgraph.builder()
        .withInput(AccountIssueSummary.class)
        .withOutput(AccountIssueSolution.class)
        .limitedTools(databaseReadTools, databaseWriteTools)
        .withTask(input -> "Now solve the user's problem")
        .usingLLM(AnthropicModels.Sonnet_4)
        .build();

var verifySolution = AIAgentSubgraph.builder()
        .withInput(AccountIssueSolution.class)
        .withVerification(solution -> "Now verify that the problem is actually solved!")
        .limitedTools(communicationTools, databaseReadTools)
        .usingLLM(OpenAIModels.Chat.O3)
        .build();

var adjust = AIAgentSubgraph.builder()
        .withInput(String.class)
        .withOutput(AccountIssueSolution.class)
        .limitedTools(databaseReadTools, databaseWriteTools)
        .withTask(feedback ->
            "Fix the solution based on the provided feedback: " + feedback)
        .usingLLM(AnthropicModels.Sonnet_4_5)
        .build();
```

모델 선택에도 이유가 있다. 대화가 많은 문제 파악 단계에는 발표자 경험상 대화를 더 잘하는 GPT 계열을, 문제 해결 단계에는 tool calling이 더 정확한 Anthropic Sonnet을 쓴다. 검증 단계는 출력 클래스를 채우게 하는 대신 `withVerification`을 써서 입력에 대한 `CriticResult`를 반환하게 한다. Adjust 단계도 같은 패턴에 파라미터, 질문, 모델만 다르다. 문자열 피드백을 받아 task 문장에 붙이고, DB 읽기·쓰기 도구로 해결책을 고치며, 모델은 Sonnet 4.5를 쓴다.

다음은 이것들을 묶는 그래프다.

```java
var graph = AIAgentGraphStrategy.builder()
        .withInput(String.class)
        .withOutput(AccountIssueSolution.class);

graph.edge(graph.nodeStart, identifyProblem);
graph.edge(identifyProblem, fixProblem);
graph.edge(fixProblem, verifySolution);

graph.edge(AIAgentEdge.builder()
        .from(verifySolution)
        .to(adjust)
        .onCondition(verification -> !verification.isSuccessful())
        .transformed(CriticResult::getFeedback)
        .build()
);

graph.edge(AIAgentEdge.builder()
        .from(verifySolution)
        .to(graph.nodeFinish)
        .onCondition(CriticResult::isSuccessful)
        .transformed(CriticResult::getInput)
        .build());

graph.edge(adjust, verifySolution);

return graph.build();
```

![그래프 전략 코드와 Verify/Adjust 피드백 루프 다이어그램](../slides/54_Tg3BN36v-wQ/27m20s.jpg)

분기 조건은 타입 안전한 람다로 작성한다. 여기서 타입 검사가 효과를 보여 준다. `verifySolution`은 `CriticResult`를 내지만 `adjust`는 문자열 피드백을 받는다. 타입이 맞지 않으니 `transformed` 없이는 edge를 build할 수 없다. `transformed`로 `CriticResult`의 feedback getter를 꺼내야 비로소 edge가 만들어진다. 어떤 연결이든 입출력 타입이 호환될 때만 이어지므로 컴파일 타임 검사를 받는다.

## 자동 컨텍스트 관리와 커스텀 노드 [27:20]

전략을 만드는 동안 히스토리나 컨텍스트 관리는 한 번도 언급되지 않았다(청중이 앞서 chat history 얘기는 했다고 짚기도 했다). Koog이 컨텍스트를 기본으로 관리해서 히스토리를 다음 단계로 알아서 넘겨 주기 때문이다. 단계마다 모델이 바뀌면 이전 모델과의 히스토리를 다음 모델에 맞게 다시 설명(re-explain)해 준다. JetBrains가 직접 겪은 실수도 있다. 이전에 쓰던 도구가 다음 단계에서 사라지면 일부 모델, 특히 작은 모델은 깨진다. 이 문제도 기본으로 해결해서 과거의 tool call을 올바른 방식으로 다시 설명한다.

LLM이 자율적으로 움직이는 subtask 외에 **커스텀 노드**도 만들 수 있다. 전략 어디에나 넣을 수 있는 action이나, 특정 상황에 맞춘 guardrail이다. `AIAgentNode.builder`에 입력·출력 클래스와 Java 람다로 작성한 action을 준다.

```java
var askUserConfirmation = AIAgentNode.builder()
    .withInput(AccountIssueSolution.class)
    .withOutput(UserResponse.class)
    .withAction((input, ctx) -> {
        // TODO: send via HTTP and present solution in UI
        System.out.println("WDYT about solution:" + input.actionsTaken());
        // TODO: read user's response and parse
        return new UserResponse(true, "I think this solution is good");
    })
    .build();
```

예시는 사용자에게 피드백을 받아 에이전트에 넘기는 노드다.

## 그래프 전략의 장점과 Mercedes-Benz 사례 [29:27]

그래프 전략의 장점은 세 가지로 정리된다.

- **통제**: 흐름을 개발자가 정한다.
- **시각화**: 그래프는 JVM은커녕 Java도 모르는 ML 동료에게 보여 줘도 이해할 수 있다. 실제로 ML 동료들이 그래프를 보고 개선점을 제안했다고 한다.
- **영속성**: Java 코드 자체는 저장소에 저장했다가 멈춘 지점부터 재개할 수 없다. 하지만 실행의 원자적 단위인 노드는 저장할 수 있고, 다른 머신에서 그 지점부터 재시작할 수 있다.

![Mercedes-Benz의 차량 정비 예약 에이전트 그래프 전략](../slides/54_Tg3BN36v-wQ/30m35s.jpg)

이런 이유로 Mercedes-Benz가 Koog으로 차량 정비 예약 지원 에이전트를 만들었다. 정비를 예약하려고 지원 에이전트에 들어가면 매우 정밀한 커스텀 노드 전략을 따르고, 사용자의 최종 확인을 받은 뒤에야 예약이 잡힌다. 슬라이드의 그래프는 Start → Initial Session Setup → Booking Instructions → Agent Message/User Message 루프 → Confirm → Schedule Booking → End 흐름이다.

## 그래프 없는 전략: Functional과 Planner(GOAP) [30:29]

Koog은 그래프만 고집하지 않는다. AI에는 은탄환이 없고 상황마다 맞는 접근이 다르다는 것이 JetBrains의 경험이다. 지원하는 방식은 다음과 같다.

- Basic Agents
- Graph Strategies
- Functional Strategies (거의 일반 Java 코드에 자동 컨텍스트 관리를 더한 것)
- Multi-agents (A2A)
- Planner strategies (GOAP)

**Functional strategy**는 그래프 전략과 비슷하지만 그래프를 생각할 필요 없이 `for`, `if`, `while` 같은 일반 Java 코드로 동작을 모델링한다. 프로토타이핑이 훨씬 빠르다. 대가도 분명하다. 영속성이 없고, 알고리즘의 논리적 단계에 접근할 수 없어 관측성이 떨어지며, 시각화도 안 된다. 그래도 프로토타이핑에 좋고 Koog 기능 대부분을 쓸 수 있다. 사용법은 같은 `AIAgent.builder`에서 graph strategy 대신 functional strategy를 넘기고 그 안에 원하는 코드를 쓰면 된다. 슬라이드 예제는 앞서 본 기본 전략의 while 루프를 그대로 functional strategy로 옮긴 것이다.

```java
var functionalAgent = AIAgent.builder()
    ...
    .functionalStrategy("name", (AIAgentFunctionalContext ctx, String input) -> {
        var response = ctx.requestLLM(input);
        while (true) {
            if (response instanceof Message.Assistant)
                return response.getContent();
            else if (response instanceof Message.Tool.Call) {
                ctx.executeTool((Message.Tool.Call) response);
                response = ctx.requestLLM(input);
            }
        }
    })
    .build();
```

**Planner strategy**는 functional과 graph의 중간쯤이다. 그래프 전략의 노드는 정의하되 edge는 정의하지 않는다. 노드는 action이라 부르고, 각 action은 precondition과 side effect(belief)를 가진다. 명시적 전이 대신 이것들만 정의하면 GOAP(Goal-Oriented Action Planner) 알고리즘이 런타임에 올바른 실행 경로를 결정한다. 역시 모두 타입 안전하다. 그래프보다는 통제력이 낮아서 어느 정도의 무작위성이 있지만, LLM을 쓰지 않으므로 결정적이다. 개발자가 생각하지 못한 경로를 런타임에 찾아내기도 한다.

```java
var plannerAgent = AIAgent.builder()
    ...
    .plannerStrategy(AIAgentPlannerStrategy.builder("name")
        .goap(MyAgentState::new)
        .action("identify-problem", builder -> builder
            .precondition(state -> state.summary == null)
            .belief(state -> state.withSummary(AccountIssueSummary.some()))
            .execute((ctx, state) ->
                state.withSummary(ctx
                    .subtask("Identify the user's problem and provide a summary")
                    .withInput(state.getAgentInput())
                    .withOutput(AccountIssueSummary.class)
                    .withTools(conversationTools, databaseReadTools)
                    .run()
                )
            )
        )
        ...
        .goal("verified-solution", builder ->
            builder.condition(state ->
                state.verification != null && state.verification.isSuccessful()
            )
        )
        .build()
    )
    .build();
```

world state로 특정 POJO(`MyAgentState`)를 쓰고, action과 goal을 정의하는 구조다.

## 발표 중 질문: 그래프에 없는 경로가 필요하면? [33:37]

청중 한 명이 그래프 전략은 경직되어 있으니, 프롬프트상 다른 단계로 돌아가야 하는데 그쪽으로 가는 edge가 없으면 어떻게 되느냐고 물었다. 발표자는 질문은 끝나고 받겠다면서도 이건 답했다. Koog에는 테스트용 하위 프레임워크가 있어서, 매달린 노드가 없는지, 특정 노드에 도달 가능한지를 테스트하고 배포 전에 보장할 수 있다.

## 영속성: 크래시와 스팟 인스턴스 대응 [34:40]

최고의 전략을 갖춰도 문제가 남는다. LLM은 시간이 걸리고, 사용자 응답(이메일 등)은 더 오래 걸린다. 그 사이에 애플리케이션이 죽을 수 있고(슬라이드의 예는 JVM OutOfMemoryError), 이는 정상적으로 일어나는 일이다. 비용 절감을 위해 Amazon EC2 스팟 인스턴스(최대 90% 할인)를 쓰면 AWS가 프로세스를 선점하고 다른 머신에서 다시 돌릴 수도 있다. 그러면 진행 상황을 잃고, 에이전트를 처음부터 다시 돌려 이미 쓴 토큰 비용을 또 내야 한다. 불일치 상태에 빠질 수도 있다.

해법은 Koog의 persistence feature다. chat memory처럼 에이전트에 설치하는데, 반드시 그래프 에이전트여야 한다.

```java
var agent = AIAgent.builder()
    ...
    .install(Persistence.Feature, config -> {
        config.setStorage(storageProvider);
        config.setEnableAutomaticPersistence(true);
    })
    .build();
```

체크포인트를 저장할 storage를 지정하고, 전략 안의 모든 원자적 단계를 자동으로 체크포인트하도록 켠다.

![Verify Solution 하위 그래프 안의 원자 노드 단위 체크포인트](../slides/54_Tg3BN36v-wQ/36m40s.jpg)

예를 들어 Verify Solution 하위 그래프 안에서 LLM 요청을 보내는 원자 노드에 있다고 하자. 그 노드가 실행되기 전이나 후에 Koog은 알고리즘상의 정확한 위치(노드), 메시지 히스토리, 기타 메타데이터를 합친 에이전트 상태 전체를 체크포인트한다. 슬라이드에 예로 든 메시지 히스토리는 System Message, User Question, Tool Call 1, Tool Response 1, Tool Call 2, Tool Response 2 ... 순으로 쌓인 목록이다. 크래시가 나면 같은 에이전트가 같은 메시지 히스토리뿐 아니라 전략 안의 정확한 위치에서 복구된다("SAME agent recovers after a crash"). storage provider는 인터페이스지만 인기 있는 데이터베이스용 기본 연동이 있다.

```java
var storageProvider = new PostgresJdbcPersistenceStorageProvider(
    createDataSource("JDBC_URL", "JDBC_USER", "JDBC_PASSWORD")
);
```

## 관측성: OpenTelemetry, Langfuse, W&B Weave [36:45]

에이전트를 짜 놓고 잘 돌아가리라 믿을 수는 없다. 런타임에 디버깅하고 모니터링하고 온콜도 서야 하니 관측성 도구와 통합해야 한다. 관측성도 feature로 설치한다.

```java
var agent = AIAgent.builder()
    ...
    .install(OpenTelemetry.Feature, config -> {
        config.addSpanExporter(...);
        config.addSpanProcessor(...);
    })
    .build();
```

OpenTelemetry 툴링의 span exporter와 span processor를 붙이면 된다. AI 전용 관측성 도구 연동도 있다.

- **Langfuse**: Langfuse exporter와 자격 증명을 추가하면 Langfuse 콘솔에서 에이전트의 실행 그래프(단계, 노드), tool call, 각 연산의 소요 시간, 사용한 토큰 등을 볼 수 있다. 실행을 분석하고 ML 동료와 공유해 개선할 수 있다.
- **Weights & Biases (Weave)**: 마찬가지로 exporter와 자격 증명만 추가하면 W&B 콘솔에서 같은 정보를 본다.
- Datadog과 Dynatrace 기본 지원은 앞으로 추가할 예정이고, 지금도 span exporter로 직접 연동할 수 있다.

![Langfuse에서 본 Koog 에이전트 트레이스와 실행 그래프](../slides/54_Tg3BN36v-wQ/38m15s.jpg)

## History Compression: 비용과 긴 컨텍스트 [38:48]

에이전트 규모를 키우면 가장 먼저 부딪히는 문제가 두 가지 있다. JetBrains도 여러 코딩 에이전트를 만들면서 직접 겪었다.

- **Problem 1: 오래 도는 에이전트는 비싸다.** SWE-bench 벤치마크 한 번 돌리는 데 수백 달러가 든다.
- **Problem 2: LLM은 긴 컨텍스트를 힘들어한다.** tool call과 응답이 쌓이면 메시지 히스토리가 길어진다. 다음 행동을 정하려면 모델이 "지금까지의 책 한 권"을 다 읽어야 한다. 시간이 오래 걸리고, 같은 토큰 비용을 처음부터 다시 내며, 작은 모델은 결국 컨텍스트 한도에 걸려 예외로 깨진다.

해법은 history compression이다. 발표자가 아는 한 JVM에서 이런 기능을 기본으로 제공하는 프레임워크는 Koog뿐이다. 전략 어디에나 넣을 수 있는 노드 형태다.

```java
var compressHistory = AIAgentNode.llmCompressHistory()
    .withInput(AccountIssueSolution.class)
    .build();
```

출력 타입은 입력과 같다. 하위 히스토리만 바꾸기 때문이다. 두 단계 사이 어디에든 넣을 수 있고, 실행 조건("히스토리가 너무 길다"의 기준)은 일반 Java 메서드로 정한다. 슬라이드 예시는 Adjust에서 Verify Solution으로 돌아가는 edge에 조건을 걸어, 히스토리가 길지 않으면 바로 Verify Solution으로, 너무 길면 Compress History 노드를 거쳐 가게 한 구조다.

![History Compression 노드를 Adjust와 Verify Solution 사이 조건부 경로에 넣은 그래프](../slides/54_Tg3BN36v-wQ/40m30s.jpg)

기본 동작은 지금까지의 히스토리를 TL;DR 하나로 요약하고, 에이전트는 그 메시지 하나만 가지고 진행하는 것이다. 빠르고 효율적이지만 새 문제가 생긴다. 이번엔 히스토리가 너무 짧아서 모델이 다음 결정을 내릴 정보가 부족해진다. JetBrains도 에이전트 평가 중에 이 문제를 겪었고, 그래서 **압축 전략**을 만들었다. `HistoryCompressionStrategy`는 인터페이스이고 기본 구현이 몇 가지 있다.

**Chunking**: 히스토리를 일정 크기(예: 20개)로 잘라 각각 독립적으로 압축한다. 책 전체 대신 대화의 줄거리(plot)를 읽게 되는 셈이다. 자체 벤치마크에서 단일 메시지 압축보다 훨씬 낫다는 결과가 나왔지만, 아직 충분히 정밀하지는 않았다.

```java
var compressHistory = AIAgentNode.llmCompressHistory()
    .withInput(AccountIssueSolution.class)
    .compressionStrategy(HistoryCompressionStrategy.Chunked(20))
    .build();
```

**Fact Retrieval**: 무엇을 만드는지 아는 개발자라면 모델에게 어떤 정보가 중요한지도 안다. 실제로 모델이 중요한 정보를 잊는 일이 있었다. 그래서 보존해야 할 개념(concept)을 지정하는 전략을 만들었다.

```java
var compressHistory = AIAgentNode.llmCompressHistory()
    .withInput(AccountIssueSolution.class)
    .compressionStrategy(new RetrieveFactsFromHistory(
        new Concept(
            "important-steps",
            "What steps were important to fix the problem",
            FactType.MULTIPLE
        ),
        new Concept(
            "suspicious-operation",
            "What banking operations were suspicious",
            FactType.MULTIPLE
        )
    ))
    .build();
```

은행 에이전트라면 문제 해결 과정의 중요한 단계와 의심스러운 거래를 남기는 식이다. 이 전략으로 벤치마크 성능이 6~8% 올랐다. 내부적으로는 꽤 복잡한 알고리즘이고 ML 엔지니어들과 여러 번 고치며 평가했다. 모델(필요하면 별도 모델)로 히스토리에서 사실을 추출한 다음, 그 사실이 자연스럽게 언급되도록 대화의 줄거리를 재구성한다. 그렇게 하는 것이 가장 잘 동작했다고 한다. 사용자는 개념만 지정하면 된다. 결과적으로 LLM 앞에는 책 한 권 대신 중요한 종이 몇 장만 남는다.

![Fact Retrieval 압축: 두꺼운 히스토리에서 핵심 사실 몇 장만 남기기](../slides/54_Tg3BN36v-wQ/43m25s.jpg)

전체 예제 코드는 QR 코드로 GitHub 예제 저장소에 공개했다.

## 요약 [43:59]

![발표 요약 슬라이드: Koog로 신뢰할 수 있는 에이전트를 만드는 8단계](../slides/54_Tg3BN36v-wQ/44m40s.jpg)

1. 단순한 `AIAgent`로 시작한다.
2. 도구를 Java로 작성한다.
3. 필요하면 Spring 백엔드에 연결한다.
4. `ChatMemory`로 세션을 붙여 과거 대화를 잊지 않게 한다.
5. 타입 안전한 Strategy(graph/GOAP/functional)를 상황에 맞게 짜서 신뢰성과 통제력을 얻는다.
6. `Persistence`로 크래시 복구를 가능하게 한다.
7. Observability 도구에 연결해 시스템을 모니터링한다.
8. `HistoryCompression`으로 비용을 최적화한다.

이 밖에도 발표에서 다루지 못한 도구가 많다. 웹사이트는 www.jetbrains.com/koog, 저장소는 github.com/JetBrains/koog이다. 마무리 문구는 "Try KOOG today. Cook YOUR Enterprise AI tomorrow!"였다.

## Q&A [45:02]

**Q. MCP를 지원하나?**
A. 지원한다. 다만 백엔드 안에서 에이전트를 만든다면 같은 프로세스이므로 도구를 네이티브로 호출하는 편이 훨씬 빠르다. 원격에 있는 것을 호출해야 할 때 MCP를 쓰면 된다.

**Q. 에이전트가 특정 입력으로 도구를 써도 되는지 어떻게 검사하나?**
A. 자주 받는 질문이다. 답은 의외로 단순해서, 도구 구현 안에 가드레일을 넣으면 된다. 도구가 무엇을 하고 모델에 무엇을 돌려줄지는 개발자가 통제한다. 허용되지 않는 작업을 요청받으면 코드에서 확인하고 적절한 예외나 문제 설명을 모델에 돌려준다. 그러면 모델이 재시도하거나 다른 방법을 찾는다. 예제의 계좌 정보 조회는 user ID를 모델이 넘기는 게 아니라 클래스에 주입했기 때문에 이미 인증된 사용자로만 동작한다.

**Q. JVM의 다른 에이전트 프레임워크와 비교하면?**
A. Spring AI와 LangChain4j는 LLM 프레임워크다. LLM 연동과 벡터 DB 연동에 강하다. Koog도 그것들을 제공하고 Spring AI와 통합할 수도 있어서, 모델이나 저장소 연결은 Spring AI에 맡기고 오케스트레이션은 Koog으로 할 수 있다. Koog의 초점은 Spring AI에는 없는 커스텀 전략, 그리고 JetBrains가 겪은 공통 문제의 해법(history compression, 메시지 재작성, 작은 모델을 위한 도구 처리 보정, persistence 계층)이다. 이런 것은 LLM 프레임워크가 아니라 더 상위 프레임워크의 몫이다. Embabel도 커스텀 전략을 제공하는 좋은 프레임워크지만 주로 GOAP planner 에이전트에 집중한다. Koog은 GOAP 외에 functional·graph 방식, persistence, history compression까지 갖추고 있다.

**Q. 직접 확장할 수 있는 범용 hook이 있나?**
A. event handler feature로 노드 시작, LLM 호출 시작과 출력, tool call 등 모든 이벤트를 처리할 수 있다. 더 낮은 수준의 API인 pipeline으로는 에이전트 동작 자체를 바꿀 수 있다. 다음 릴리스에 들어갈 long-term memory와 Amazon Bedrock AgentCore 통합이 그 예다. LLM 호출 직전에 이벤트를 가로채 Bedrock 같은 장기 기억 제공자에서 정보를 가져와 프롬프트를 보강하고, 모델에 보낸 뒤 히스토리를 갱신한다. 발표에서 소개한 기능들도 전부 이 프리미티브 위에 만들어졌고, 모든 인터페이스를 직접 구현해 동작을 커스터마이즈할 수 있다.

**Q. 영속성을 쓰다가 버그 있는 버전의 히스토리로 재시작하지 않으려면?**
A. storage를 직접 구현해 로직을 통제하거나, Postgres라면 마이그레이션으로 처리한다. 깨진 버전의 행을 지우거나 테이블 이름을 바꾸는 식으로 데이터베이스 수준에서 버전을 관리하면 된다.

## 정리

- 신뢰할 수 있는 에이전트에는 도구만큼 전략이 중요하다. 모든 도구를 열어 둔 기본 while 루프는 LLM에 너무 많은 통제권을 넘기고, 텍스트 프롬프트로 건 가드레일은 희망 수준에 머문다.
- 원하는 결과를 Java record 같은 타입으로 정의하고, 단계마다 도구를 제한한 subtask를 타입 호환성이 컴파일 타임에 검사되는 그래프로 연결하면 흐름을 개발자가 통제할 수 있다. 단계마다 모델을 다르게 고르는 것도 가능하다.
- 모델에 노출하면 안 되는 값(user ID, 토큰)은 도구 파라미터가 아니라 의존성 주입으로 넘기고, 권한 검사는 도구 구현 안에서 한다.
- 그래프 전략은 시각화와 노드 단위 체크포인트가 가능해서, 크래시나 스팟 인스턴스 선점 후에도 정확한 지점에서 재개할 수 있다. 빠른 프로토타이핑에는 functional 전략, 런타임 경로 탐색에는 GOAP planner를 고를 수 있다.
- 운영 단계에서는 OpenTelemetry/Langfuse/W&B로 실행을 관측하고, history compression(특히 도메인 개념을 지정하는 fact retrieval)으로 토큰 비용과 컨텍스트 한도 문제를 함께 다룬다.
