---
index: 1
id: 1LnpBJ6TLLc
title: "Building and Securing MCP Servers for Java Developers"
title_ko: "Java 개발자를 위한 MCP 서버 구축과 보안"
speakers: ["Dan Vega (Broadcom)"]
type: talk
category: ai
tags: ["MCP", "Spring AI", "Tool Calling", "MCP Inspector", "OAuth", "Context Window", "Streamable HTTP"]
tldr: "LLM의 한계를 tool calling으로 보완하는 원리와, 도구를 앱마다 다시 만들지 않도록 재사용 가능한 MCP 서버로 묶는 이유를 설명하고, Spring AI의 @McpTool·@McpResource로 서버를 만들어 MCP Inspector와 ChatGPT 커넥터로 검증하는 과정까지 보여준 실전 입문 세션."
---

## 개요

Dan Vega는 Broadcom의 Spring Developer Advocate이자 Java Champion이고, 『Fundamentals of Software Engineering』의 저자다. 동료와 함께 매주 월요일 Spring 소식을 다루는 라이브 스트림 "Spring Office Hours"(springofficehours.io)를 진행하고, 이를 팟캐스트로도 낸다. 발표 부제는 "A Practical Guide to Model Context Protocol (MCP)"이다. Spring 이야기가 나오지만 MCP의 공식 Java SDK 자체가 Spring 팀에서 나온 것이므로, Spring을 쓰지 않는 Java 개발자도 들을 만하다고 강조하며 시작한다.

출발점은 AI 기술 홍수에 지친 개발자들이다. Vega는 "약간의 집단 상담"이라며, 모든 것을 한 번에 배울 필요는 없고 구성 요소(building block)를 이해하고 쌓아 올리면 된다고 말한다. 그 쌓기 순서의 한 단계인 "도구와 액션", 그중에서도 MCP에 집중한다.

발표는 LLM의 한계 → 이를 보완하는 프롬프트 가드·프롬프트 스터핑·RAG·도구 → 토큰과 컨텍스트 윈도우 비용 → 도구의 숨은 비용과 재사용 문제 → MCP의 개념(primitive, transport, 보안) → Spring에서 MCP 서버 만들기 → 라이브 데모(Dan Vega as a Service) 순서로 진행된다. 결론은 "API는 시스템을 위한 것이고, MCP는 LLM을 위한 것"이며, 익숙한 Spring 프로그래밍 모델 위에 어노테이션 몇 개만 더하면 어떤 AI 클라이언트에서나 쓸 수 있는 도구 서버를 만들 수 있다는 것이다.

## AI 학습 피로와 AI 개발자 스택 [01:35]

청중에게 "AI 쪽 변화에 압도당하는 기분인 사람?"이라고 묻자 Vega 자신도 손을 든다. 슬라이드에는 "지금 배워야 한다는 것들"이 가득하다. LLMs, Fine-Tuning, AI Agents, MCP, Function Calling, Windsurf, Vibe Coding, Context Engineering, Guardrails, GPT-5, Llama, DeepSeek, Prompt Chaining, Evals, Hallucination Mitigation, Computer Use 등이다. 이게 이번 주 목록일 뿐이고 다음 주면 또 새로운 것이 나온다. 지난주에 배우라던 것도 아직 배우는 중인데 말이다.

좋은 소식은 이걸 다 배울 필요가 없다는 것이다. 구성 요소를 이해하고, 어떤 해법이 어떤 문제를 푸는지 알면 된다. Vega는 두 가지를 피하라고 한다.

- 이력서 주도 개발(resume-driven development): 이력서에 넣으려고 배우는 것
- 소셜 미디어 주도 개발: 소셜 미디어에서 누가 한다니까 따라 하는 것

예로 Claude Code를 만든 Boris Cherny의 트윗을 보여준다. 자신의 Claude Code 사용법을 소개하면서 "터미널에서 Claude 5개를 병렬로 돌린다"고 쓴 글이다. Vega는 Boris를 좋아한다면서도, Claude Code를 하나도 안 써 본 사람이 처음부터 다섯 개를 돌리려 하지는 말라고 한다.

그가 제시하는 AI 개발자 스택은 아래에서 위로 쌓인다.

1. Models: 모델마다 무엇을 할 수 있는지 이해하고 여러 모델을 시험한다. 매주 새 모델이 나오고, 벤치마크는 매번 역대 최고라고 한다.
2. Context & Memory: 모델은 훌륭하지만 한계가 있다. "Content is king"을 빗대 "context is king"이라고 말한다. 새 프로젝트에는 `CLAUDE.md`나 `AGENTS.md` 같은 메모리를 더하고, 프롬프트, RAG, 벡터 DB로 추가 컨텍스트를 준다.
3. Tools & Actions: 기능을 부여하는 단계다. Vega는 function calling을 처음 접했을 때 AI로 할 수 있는 일에 눈이 뜨였다고 한다. 오늘의 주제인 MCP가 여기에 속한다.
4. Agents & Workflows: 컨텍스트, 메모리, 도구를 다뤄 본 적 없이 곧장 에이전트를 만들려 하지 말라고 한다.
5. Application: 사용자가 실제로 신경 쓰는 것.

MCP는 2024년 11월 Anthropic이 공개했고 이후 Linux Foundation에 기증됐다. Anthropic이 만들었다고 Anthropic 모델 전용은 아니며, 어떤 모델과도 쓸 수 있다. AI 모델과 일관되고 구조화된 방식으로 대화하는 방법을 정의한 프로토콜이다.

## LLM만으로 부족할 때: 한계 [06:20]

"LLM은 아주 똑똑한 인턴과 같다." 설계 문서 초안을 몇 초 만에 쓰고, 복잡한 코드를 작성하고, 데이터를 분석하고 연구를 요약하며, 누구에게나 무엇이든 설명할 수 있다. 동시에 존재하지 않는 API를 만들어 내고, 인용과 통계를 지어내며, "에펠탑은 1875년에 지어졌다"(실제로는 아니다)고 말한다. 이 모든 것을 완벽한 확신을 갖고 한다. 속이려는 의도가 있는 게 아니라 학습한 데이터대로 믿고 있을 뿐이다. 한계를 미리 알면 적절한 도구를 고를 수 있다.

- 환각(Hallucinations): 사실이나 API 이름을 확신에 차서 지어낸다.
- 오래된 데이터(Stale data): 최신 정보가 없다.
- 편향과 안전성: 학습 데이터(예: Reddit의 유해한 언어)에서 온 고정관념을 출력할 수 있다.
- 도메인 격차: 특정 분야 전문 용어가 필요한 곳에서 일반적인 표현을 쓴다.
- 컨텍스트 윈도우: 크기가 제한돼 있어 긴 대화는 잘리고 앞부분을 잊는다.
- 비결정성: 같은 프롬프트를 10번 주면 10개의 다른 답이 나온다.
- 프라이버시와 보안: 독점 데이터가 신뢰 경계를 벗어나거나 개인 식별 정보가 유출될 수 있다.
- 비용과 지연: 긴 토큰 체인은 예산을 소진하고 사용자 경험을 느리게 한다.
- 다단계 계산에서의 논리 추론 오류

슬라이드("For all the good, there are real constraints we need to address")에는 이 중 여덟 가지가 카드로 정리돼 있다. 비결정성 카드에는 "같은 프롬프트, 다른 답 — 불안정한 테스트, 리뷰 반복(flaky tests, review churn)"이라는 실무 영향까지 적혀 있다.

## 한계를 보완하는 단계적 방법 [08:23]

Vega는 가벼운 것부터 무거운 것으로 올라가는 순서를 권한다. "프롬프트 규칙으로 시작해서, 스터핑으로 넘어가고, 도구로 확장하고, 그것을 MCP 서버로 감싼다." 슬라이드 제목은 "Taming LLM Limitations — Four levers: start simple, escalate as needed"이고 네 개의 레버는 다음과 같다.

| # | 레버 | 슬라이드 설명 |
|---|---|---|
| 1 | Prompt Guarding | 어조, 정직성, 거절 정책 같은 행동을 제약하는 규칙을 넣는다. "똑똑한 인턴의 고용 조건"이라고 생각하면 된다 |
| 2 | Prompt Stuffing / RAG | 작업별 최신 컨텍스트를 주입해 모델이 추측 대신 사실을 인용하게 한다. 답을 컨텍스트 윈도우에 밀어 넣는다 |
| 3 | Tools / Function Calling | 실시간 데이터, 계산, 비즈니스 로직을 위해 모델이 코드나 API를 호출하게 한다. Spring AI에서는 어노테이션 하나다 |
| 4 | MCP (Resources + Prompts + Tools) | 그 도구들을 모든 클라이언트가 공유하는 재사용 가능하고 버전 관리되는 엔드포인트로 묶는다. Build once, use everywhere |

각 단계를 풀어 보면 다음과 같다.

- 프롬프트 가드(Prompt guarding): Acme Bank 웹사이트의 챗봇에 "역대 팝 앨범 톱10"을 물으면 답하지 않아야 한다. "너는 Acme Bank이고 은행 관련 질문에만 답한다" 같은 규칙으로 범위를 제한한다.
- 프롬프트 스터핑(Prompt stuffing): 답에 도움이 되는 정보를 프롬프트에 직접 넣는다. 한 페이지짜리 개인정보 처리방침처럼 작은 텍스트라면 괜찮다. 하지만 데이터가 많으면 매 요청마다 토큰 비용을 내야 한다.
- RAG(Retrieval Augmented Generation): 1,000페이지짜리 PDF를 매번 보낼 수는 없으니 청크로 나눠 벡터 DB에 넣고, 질문이 오면 관련된 부분만 꺼내 넣는다. 환각과 오래된 데이터 문제를 완화하고 작업별로 새로운 내용을 주입한다.
- 도구(Tools): 코드에 동작을 수행하거나 데이터를 가져오는 도구를 정의한다. "오늘 날씨는?"에 모델은 답할 수 없지만, Java 코드에 도구를 정의해 두면 모델이 "나는 모르지만 이걸 가져올 도구가 있으니 호출해 달라"고 돌려보낸다. 애플리케이션이 코드를 실행하고 결과를 컨텍스트로 돌려준다. 이것도 일종의 프롬프트 스터핑이다.
- MCP 서버: 같은 도구를 여러 앱에서 반복해 정의하지 않도록, 어떤 클라이언트에서든 쓸 수 있는 재사용 가능하고 버전 관리되는 엔드포인트로 묶는다.

## 도구(Tool Calling)의 원리 [11:31]

도구는 크게 두 범주로 나뉜다.

- 정보 조회(Information retrieval): 실시간이나 외부 데이터로 모델의 지식을 보강한다. 슬라이드 예시는 "내일 날짜는?", "현재 날씨 예보", "AAPL 주가", "Dan Vega의 최신 YouTube 영상은?", "이 콘퍼런스에서 어떤 발표가 있나?"다.
- 행동 수행(Taking action): 원래라면 사람이 개입해야 할 작업을 자동화한다. 슬라이드 예시는 이메일 보내기, DB 레코드 만들기, 폼이나 PR 제출, CI/CD 워크플로 트리거, Slack에 메시지 올리기다. Vega는 "이 대화 요약을 이메일로 보내 줘" 같은 요청을 예로 들었다.

슬라이드 하단 문구는 "Tools give LLMs hands and feet"이다.

여기서 제품과 모델을 구분해야 한다고 강조한다. ChatGPT에 오늘 날짜나 날씨를 물으면 답한다. 하지만 모델 자체는 상태가 없어서 아무것도 기억하지 못하고, 오늘 날짜를 모르니 내일 날짜도 알 수 없다. 답할 수 있는 건 모델 위에 있는 제품이 "웹 검색 중" 같은 도구를 쓰기 때문이다.

Spring AI에서는 `@Tool` 어노테이션 하나면 된다.

```java
public class DateTimeTools {

    @Tool(description = "Get the current date & time")
    String getCurrentDateTime() {
        return LocalDateTime.now()
            .atZone(LocaleContextHolder
                .getTimeZone().toZoneId())
            .toString();
    }
}
```

평범한 Java 메서드에 어노테이션을 붙였을 뿐이다. 슬라이드는 두 가지를 짚는다.

- Name + Description: `@Tool`이 이 메서드를 등록하고, description이 모델에게 언제 이 도구를 쓸지 알려준다. 그래서 description이 매우 중요하다.
- Model Decides: 도구를 호출하는 건 개발자가 아니다. 모델이 description을 읽고 필요할 때 스스로 호출을 결정한다. "제발 이 도구를 불러 줘"라고 제안할 수는 있고 실제로 부를 수도 있지만, 결정권은 모델에 있다.

![Spring AI의 tool calling 흐름](../slides/01_1LnpBJ6TLLc/13m30s.jpg)

Spring AI에서의 흐름은 다음과 같다.

1. Chat Request에 tool definition 목록(name, description, input schema)이 함께 담겨 AI 모델로 간다. 개발자가 정의한 건 description뿐이지만 그걸로 충분하다.
2. "내일 날짜가 뭐야?"를 받은 모델은 답을 모르니 도구 목록의 description을 보고 "현재 날짜와 시간을 가져온다"는 도구를 찾아 tool call 요청을 돌려보낸다.
3. Spring AI가 이 요청을 받아 해당 Java 메서드(Tool)를 호출한다.
4. 도구 결과가 Spring AI로 돌아온다.
5. 결과를 컨텍스트에 담아 다시 모델로 보낸다.
6. 모델이 최종 Chat Response를 만든다.

Spring에서는 도구만 정의하면 이 과정이 모두 내부에서 처리된다.

## 토큰과 LLM 가격 [14:35]

MCP로 넘어가기 전에 토큰과 가격을 짚는다. 토큰은 LLM의 화폐다.

ChatGPT 같은 제품 가격(Free $0, Go $8, Plus $20, Pro $200/월)은 모델 위에 얹힌 제품의 가격이다. 애플리케이션에서 모델을 쓰면 API 가격이 적용된다. Vega가 예로 든 모델은 입력 100만 토큰당 $1.75, 출력 100만 토큰당 $14로, 꽤 비싸다.

토큰은 대략 단어의 4분의 3이다. 100토큰은 약 75단어이고, 1토큰은 약 4글자다. OpenAI의 tokenizer 같은 도구에 텍스트를 넣으면 색으로 구분해 쪼개 보여준다. 슬라이드 예시 "Tell me an interesting fact about Java"는 38글자, 7토큰이며 `[60751, 668, 448, 9559, 2840, 1078, 13114]`라는 토큰 ID 배열이 된다. 모델이 보는 건 이 배열뿐이다. 항상 단어 단위로 끊기는 것은 아니고 단어를 쪼개거나 공백을 포함하기도 한다.

이게 중요한 이유는 컨텍스트 윈도우 때문이다. 모델로 오가는 모든 것은 토큰으로 측정되고, 토큰이 많을수록 비용이 늘어난다. 도구도 토큰을 더한다. 컨텍스트 윈도우(예: 200K 토큰)를 채우는 요소는 다음과 같다.

- System 메시지: 대화 전체의 맥락
- User 메시지: 사용자가 입력한 프롬프트
- Assistant 메시지: 모델의 응답
- Tools: 등록한 도구 정의. 도구가 100개면 100개 모두 컨텍스트에 들어간다.

![LLM 가격 비교표 (100만 토큰당, 2025년 중반 기준)](../slides/01_1LnpBJ6TLLc/16m50s.jpg)

| Model | Context | Input | Output | Notes |
|---|---|---|---|---|
| GPT-5 (OpenAI) | ~400K | $1.25 | $10.00 | Cached: $0.125 |
| GPT-5 Mini | ~400K | $0.25 | $2.00 | Cached: $0.025 |
| GPT-5 Nano | ~400K | $0.05 | $0.40 | Cached: $0.005 |
| Claude Sonnet 4 | 200K | $3.00 | $15.00 | |
| Claude Opus 4.1 | 200K | $15.00 | $75.00 | 32K output |
| Gemini 2.5 Flash-Lite | 1M | $0.10 | $0.40 | |
| Gemini 2.5 Flash | 1M | $0.30 | $1.25 | |
| Gemini 2.5 Pro | 1M | $1.25 | $10.00 | >200K: $2.50/$15 |
| Grok 3 (xAI) | 131K | $3.00 | $15.00 | Cached: $0.75 |

슬라이드의 핵심 메시지는 이렇다. 도구 호출 한 번이 500~2,000토큰의 오버헤드를 더할 수 있고, 도구가 10개면 사용자가 질문하기도 전에 최대 20K 토큰이 든다. Vega는 가격이 모델을 고르는 유일한 기준은 아니지만, 처리량이 많은 서비스라면 출력 100만 토큰당 $14와 Gemini 2.5 Flash-Lite의 $0.10/$0.40 사이의 차이를 고려해야 한다고 말한다.

### Context Rot [17:30]

![Context Rot: 위치에 따른 정확도](../slides/01_1LnpBJ6TLLc/17m30s.jpg)

컨텍스트 윈도우가 크다고 답이 좋아지는 것은 아니다. 슬라이드는 두 연구를 인용한다.

- Lost in the Middle (Liu et al., 2023): LLM은 컨텍스트의 처음과 끝에 있는 정보를 더 잘 쓴다. 중간에 있으면 성능이 크게 떨어진다. 차트에서 정답 위치가 1번째(처음)와 20번째(끝)일 때는 정확도가 70% 안팎이고, 10번째와 15번째(중간)일 때는 60% 남짓으로 떨어진다.
- Context Length Hurts (Du et al., 2025): 검색이 완벽하더라도, 모델이 주장하는 한도 안에서 입력 길이가 늘어나면 성능이 13~85% 떨어진다.

그래서 Claude Code 같은 도구는 컨텍스트가 일정 비율 차면 자동으로 압축(auto compact)한다. 슬라이드의 결론은 "컨텍스트를 더 채워 넣는 것이 항상 답은 아니다. 그래서 도구와 MCP가 중요하다"이다.

## 도구의 숨은 비용과 재사용 문제 [17:50]

"등록한 모든 도구는 쓰이지 않을 때도 컨텍스트를 먹는다." 슬라이드는 200K 토큰 컨텍스트 윈도우를 System Prompt, Tool Definitions(도구 10개 x 약 500토큰), Chat History, 그리고 사용자 질문과 응답에 쓸 수 있는 나머지로 나눠 보여준다.

도구가 많을 때 생기는 문제는 셋이다.

- 컨텍스트 예산 소모: 질문을 하기도 전에 토큰을 쓴다. 슬라이드 수치로는 도구 정의 하나가 200~2,000토큰이고, 도구 50개를 등록하면 대화가 시작되기도 전에 25K~100K 토큰을 태운다. Claude Code에서 `/context`를 쳐 보면 MCP 서버와 도구를 많이 등록했을 때 메시지를 입력하기도 전에 컨텍스트의 25~30%를 쓰고 있을 수 있다.
- 선택 정확도: 도구가 많아 description이 서로 비슷해지면, 도구 선택은 모델이 하기 때문에 엉뚱한 도구를 고를 수 있다. 슬라이드는 "도구가 약 20개를 넘으면 결정 품질이 크게 떨어진다"고 적었다.
- 재사용 불가: 한 앱에서 만든 도구를 다른 앱에서 쓰려면 기능을 복제해야 한다.

MCP가 바로 이 문제, 즉 표준화되고 재사용 가능하며 공유할 수 있는 도구 엔드포인트의 부재를 해결한다.

## MCP의 구성 요소 [19:50]

MCP는 LLM에 도구, 데이터, 시스템에 대한 구조화된 접근을 제공하는 표준 프로토콜이다.

![MCP가 해결하는 문제](../slides/01_1LnpBJ6TLLc/20m20s.jpg)

| MCP 없이 | MCP와 함께 |
|---|---|
| 앱마다 도구 통합을 다시 작성 | 서버를 한 번 만들면 어떤 클라이언트든 연결 |
| 클라이언트마다 각자의 버그 | 표준 프로토콜, 버그 감소 |
| 유지보수 부담이 분산됨 | 유지보수할 코드베이스는 하나 |
| 프로바이더 종속 | 모델·프로바이더 중립 |

MCP의 이점은 다음과 같다.

- 모듈성: AI 앱은 처음에 가볍게 시작하고, 필요할 때 추가 컨텍스트를 끌어와 환경을 깊이 인식할 수 있다.
- 재사용성: 서버 하나를 프로토콜을 지원하는 모든 클라이언트가 쓴다.
- 언어 중립: 오늘은 Java로 만들지만 사용자에게는 상관없다. Vega 자신도 Node, Python, Java로 작성된 MCP 서버를 섞어 쓴다.
- 세밀한 제어: 어떤 데이터와 도구에 접근할 수 있는지 기술하고, 원치 않는 곳에는 접근하지 못하게 할 수 있다.
- 프라이버시와 보안 유지

### MCP 서버와 기존 API의 차이 [21:55]

"이미 API가 있는데 왜 MCP를 따로 만들어야 하나"라는 질문을 자주 받는다고 한다. 둘 다 기능을 노출하지만 소비자가 근본적으로 다르다.

| 항목 | 전통적 API | MCP 서버 |
|---|---|---|
| 소비자 | 소프트웨어 시스템과 개발자 | LLM과 AI 애플리케이션 |
| 발견(Discovery) | 문서와 수동 통합 필요 | 클라이언트가 자동으로 발견 |
| 스키마 | REST, GraphQL, gRPC 등 제각각 | JSON-RPC 2.0, 항상 일관됨 |
| 결정 | 어떤 엔드포인트를 부를지 개발자가 결정 | 모델이 스스로 알맞은 도구를 고름 |
| 컨텍스트 | AI 컨텍스트 윈도우를 고려하지 않고 설계됨 | AI 컨텍스트 윈도우를 전제로 설계됨 |

기존 API는 이미 여러 클라이언트를 위해 많은 데이터를 돌려주도록 설계돼 있다. 그대로 LLM에 노출하면 원치 않는 데이터까지 노출되고 토큰도 낭비된다. 그래서 Vega는 MCP 서버를 새로 만들고 필요한 정보만 점진적으로 가져오는 방식을 선호한다. 요약하면 "API는 시스템을 위한 것, MCP는 LLM을 위한 것"이다.

![MCP in Action: 서버 하나를 모든 클라이언트가 사용](../slides/01_1LnpBJ6TLLc/23m15s.jpg)

Java/Spring AI로 MCP 서버를 하나 만들면 Claude Desktop, Cursor 같은 IDE, Spring Boot 앱, CLI 도구 등 MCP를 지원하는 모든 클라이언트가 코드 변경 없이 자동으로 발견해 쓴다. 지금 쓰는 도구 대부분이 이미 MCP를 지원한다.

### Java 개발자가 관심을 가져야 하는 이유 [23:35]

![Why Java Developers Should Care](../slides/01_1LnpBJ6TLLc/24m30s.jpg)

- 공식 Java SDK: Spring 팀이 공식 MCP Java SDK를 만들어 Anthropic에 기증했다. 서드파티 래퍼가 아니라 레퍼런스 구현이다. modelcontextprotocol.io의 SDK 목록에서 Java를 고르면 받는 것이 이것이다. Vega는 덕분에 SDK 티어도 올라갔다고 전한다. Spring 없이 순수 Java로 MCP 서버를 만들 때도 이 SDK를 쓴다.
- Spring AI 통합: `@McpTool`, 자동 구성 등 이미 아는 Spring 프로그래밍 모델로 일급 MCP 지원을 받는다.
- 기술의 이전: 의존성 주입, 테스트, 보안, 관측성 등 Spring에 대해 아는 모든 것이 MCP 서버에 그대로 적용된다.
- 엔터프라이즈 대응: OAuth2, Spring Security, Spring Authorization Server로 처음부터 프로덕션급 보안을 갖출 수 있다.

### Primitive: Tools, Resources, Prompts [24:45]

MCP 서버의 첫 번째 구성 요소는 primitive다. 사람들은 MCP 서버에 도구만 있다고 생각하지만 세 가지가 있다.

- Tools: 핵심이다. 기능을 추가하고, 행동을 수행하거나 추가 컨텍스트를 가져온다. 예: 파일 읽기·쓰기, 웹 검색.
- Resources: 정적인 데이터를 제공한다. 좋은 사례로, 누군가 데이터베이스 스키마를 resource로 노출했다. DB 전체 접근 권한을 주지 않고 스키마만 줘도 "주문과 고객은 어떻게 연결되나?" 같은 질문을 할 수 있다. 실시간 데이터라면 tool call이 맞고, 정적 데이터는 resource로 준다. 예: 특정 DB 레코드, 특정 Slack 채널, 특정 캘린더.
- Prompts: 서버와의 상호작용을 구조화하는 재사용 가능한 템플릿이다. 원하는 결과를 얻으려고 공들여 쓰던 상세한 프롬프트를, 서버 제작자가 다른 사람들이 어떻게 쓸지 고려해 미리 만들어 두는 것이다.

GitHub MCP 서버나 직접 만든 MCP 서버처럼, 서버마다 tools, prompts, resources를 가질 수 있다.

![MCP 클라이언트가 GitHub MCP 서버와 DVAAS MCP 서버를 함께 쓰는 구조](../slides/01_1LnpBJ6TLLc/26m45s.jpg)

슬라이드의 구조도에서 MCP Client는 GitHub MCP Server(뒤에 GitHub API)와 DVAAS MCP Server(뒤에 YouTube API, Transistor API, Beehiiv API)에 동시에 연결된다. 각 서버는 Tools, Prompts, Resources를 갖는다.

primitive별 슬라이드는 무엇(WHAT)과 언제(WHEN), 예시를 정리했다.

| Primitive | 무엇 | 언제 | 예시 |
|---|---|---|---|
| Tools | AI 애플리케이션이 호출해 행동을 수행하는 실행 가능한 함수(파일 작업, API 호출, DB 쿼리 등) | 텍스트 생성을 넘어 현실 세계에서 무언가를 해야(DO) 할 때 | `read_file()`, `write_file()`, `execute_sql()`, `send_email()`, `git_commit()`, `slack_post()`, `web_search()`, `calculate()` |
| Resources | AI 애플리케이션에 맥락 정보를 주는 데이터 소스(파일 내용, DB 레코드, API 응답 등) | 응답하거나 행동하기 전에 기존 정보를 이해·참조해야 할 때 | `file://project/README.md`, `db://users/profile/123`, `git://repo/commit/history`, `slack://channel/messages`, `calendar://events/today`, `email://inbox/recent` |
| Prompts | 언어 모델과의 상호작용을 구조화하는 재사용 템플릿(system prompt, few-shot 예시 등) | 여러 대화에서 일관되고 잘 다듬어진 프롬프트가 필요하거나 AI 동작 패턴을 표준화하고 싶을 때 | `code_reviewer`, `meeting_summarizer`, `technical_writer`, `bug_triager`, `customer_support`, `data_analyst` |

슬라이드 하단 문구는 각각 "Tools는 model-driven, function calling을 MCP로 표준화한 것", "Resources는 application-driven, AI에게 우리 정보 세계에 대한 접근을 주는 것", "Prompts는 user-driven, 모듈화되고 공유 가능한 프롬프트 엔지니어링"이다.

primitive마다 상호작용 모델이 다르다는 점이 중요하다.

| Primitive | 주도 주체 | 설명 | 제공하는 것 |
|---|---|---|---|
| Tools | 모델 주도(Model-Driven) | 모델이 언제 호출할지 결정하고 결과도 모델이 사용한다 | Actions: 함수 실행, API 호출, 데이터 수정 |
| Resources | 애플리케이션 주도(Application-Driven) | 데이터가 필요하면 애플리케이션이 resource를 불러온다 | Context: 파일, DB 레코드, 메모리 |
| Prompts | 사용자 주도(User-Driven) | Claude Desktop 같은 클라이언트에서 사용자가 직접 프롬프트를 골라 실행한다(슬래시 명령, 버튼 클릭, 메뉴 등) | Workflows: 필요할 때 컨텍스트 윈도우에 추가 |

### Transport [27:15]

transport는 MCP 클라이언트와 서버 사이의 통신 기반으로, 메시지를 주고받는 실제 메커니즘을 처리한다. 와이어 포맷은 JSON-RPC 2.0이다.

![MCP의 세 가지 transport](../slides/01_1LnpBJ6TLLc/29m35s.jpg)

- Standard I/O (`stdio`): 명령줄 도구, 로컬 통합, 간단한 프로세스 간 통신, 셸 스크립트와의 연동. 웹에 공개할 생각 없이 나만 쓰는 로컬 서버라면 이것으로 충분하다. Vega도 여기서 시작했다. 그래도 MCP를 지원하는 여러 도구에서 쓸 수 있다.
- Server-Sent Events (SSE): 서버에서 클라이언트로의 단방향 스트리밍만 가능하다. 제한된 네트워크, 간단한 업데이트용이다. 웹에 올리려고 처음 쓰였지만 금세 문제가 많다는 것이 드러났다.
- Streamable HTTP: 웹 기반 통합, 양방향 스트리밍, 요청/응답 스트리밍, 현대적인 HTTP 인프라.

세 가지가 있지만 실질적인 선택지는 둘이다. 로컬이면 stdio, 공개용이면 Streamable HTTP.

## MCP 서버 보안 [29:55]

부제는 "로컬 개발에서 글로벌까지 확장 가능한 MCP 서버 보안"이다. 로컬에서 도구를 만들어 쓰다가 유용하다 싶어 다른 사람에게 공개하려는 순간 보안이 필요해진다. 인가(authorization)로 할 수 있는 일은 다음과 같다.

- 비공개 컨텍스트 공유: 신뢰 경계를 만들어 MCP 서버가 내부 문서와 독점 시스템에 접근할 수 있게 한다.
- 계정 바인딩: 서버 하나를 두고 누가 인가를 받고 들어왔느냐에 따라 다른 동작을 할 수 있다.
- 서드파티 통합: Salesforce, GitHub 등 기존 OAuth 프로바이더와 연동한다.

Vega의 말로는 "인가가 없으면 MCP 서버는 샌드박스 장난감이고, 인가가 있어야 엔터프라이즈용 도구가 된다". MCP 서버가 처음 대거 공개됐을 때 제대로 보호하지 않아 보안 문제가 많았다. GitHub를 탓하려는 건 아니라면서, MCP 서버를 통해 다른 사람의 비공개 저장소에 접근할 수 있었던 사례를 예로 들었다. 화면에 띄운 글은 Invariant의 "GitHub MCP Exploited: Accessing private repositories via MCP"(2025-05-26)로, 공식 GitHub MCP 서버의 취약점 때문에 악성 GitHub Issue 하나로 사용자의 에이전트를 가로채 비공개 저장소 데이터를 유출시킬 수 있었다는 내용이다.

슬라이드 "Securing MCP Servers (With Java / Spring)"는 이를 세 부분으로 정리한다.

- Security Challenge: 로컬 MCP 서버(stdio transport)는 인증이 필요 없을 수 있지만, 엔터프라이즈 HTTP 배포에는 견고한 보안과 권한 관리가 필요하다.
- OAuth2 Integration: 새 MCP 명세(2025-03-26)는 OAuth2 프레임워크를 활용한다. MCP 서버는 Resource Server(토큰 검증)이자 Authorization Server(토큰 발급) 역할을 한다.
- Implementation: (1) Spring Security와 Spring Authorization Server 의존성 추가, (2) `application.properties`에 OAuth2 클라이언트 자격 증명 설정, (3) 인증과 토큰 검증을 위한 `SecurityFilterChain` 작성.

![Spring 기반 MCP 서버의 OAuth 보안 흐름](../slides/01_1LnpBJ6TLLc/31m55s.jpg)

MCP 명세에서 보안 부분은 자주 바뀌어 왔고 OAuth 기반이다. Spring Boot로 구성한 흐름은 다음과 같다.

1. MCP Client가 Spring Authorization Server에 access_token을 요청하고 발급받는다.
2. 토큰을 담아 MCP 요청을 보낸다(`GET /sse`, `Authorization: Bearer <...>`). Spring Security Resource Server가 들어온 요청을 검증하고 access token을 확인한다.
3. 인가된 MCP 요청이 Spring AI MCP Server로 전달된다.

Spring에서 더 자세히 알고 싶다면 동료 Daniel Garnier-Moiroux가 Spring 블로그에 쓴 글과 Vega의 YouTube 영상을 참고하라고 한다. 이 외에도 MCP 서버 기능을 확장하는 고급 기능이 많지만 이번 세션에서는 다루지 않았다.

## Java와 Spring으로 MCP 서버 만들기 [32:45]

modelcontextprotocol.io의 SDK 페이지에는 TypeScript, Python, Go, Kotlin, Swift, Java, C#, Ruby, Rust 공식 SDK가 있고 모두 같은 핵심 기능과 전체 프로토콜을 지원한다. Spring이라면 start.spring.io에서 시작한다.

- transport 수준을 고른다. 로컬용인지 웹용인지에 따라 정한다. 웹에 올릴 거라면 `Spring Web` 의존성을 추가한다.
- `Model Context Protocol Server`(Spring AI의 MCP 서버 지원)를 고른다. MCP 클라이언트도 만들 수 있어서, 여러 서버를 쓰는 클라이언트를 Spring으로 만들 수도 있다.
- 보안이 필요하면 `Model Context Protocol Security [Experimental]`(Spring AI의 MCP 서버·클라이언트와 OAuth2 Authorization Server용 보안)도 추가한다.

슬라이드의 Initializr 화면 설정은 Maven, Java, Spring Boot 4.0.3, Group `dev.danvega`, Artifact `dvaas`, Description "Dan Vega As A Service (dvaas)", Jar 패키징, YAML 설정, Java 25다.

Spring 프로그래밍 모델은 그대로다. 의존성 주입, 어노테이션, 자동 구성 위에 MCP 전용 API가 몇 개 얹힐 뿐이다.

| API | 어노테이션 | 역할 |
|---|---|---|
| Tools | `@McpTool` | AI가 호출할 수 있는 실행 가능한 함수. 메서드를 정의하고 어노테이션을 붙이면 나머지는 Spring이 처리 |
| Prompts | `@McpPrompt` | LLM 상호작용을 구조화하는 재사용 템플릿. 서버가 제공하는 프롬프트 템플릿을 클라이언트에 노출 |
| Resources | `@McpResource` | AI가 참조할 수 있는 데이터 소스. 파일, DB 레코드, API 응답을 주소 지정 가능한 URI로 노출 |

컴포넌트 클래스에 `@McpTool`과 description을 붙인 메서드를 두면 그것이 실행될 도구가 된다. 여기서도 description이 모델이 도구 목록에서 보는 내용이므로 가장 중요하다.

```java
@Component
public class VideoTools {

    @McpTool(name = "get-recent-videos", description = "Returns last 5 videos from Dan Vega's YouTube Channel")
    public List<Video> getRecentVideos() {
        return List.of(
                new Video("Building a Terminal UI for Spring Initializr with Java",
                        "https://www.youtube.com/watch?v=J9C2MiQTIYs"),
                new Video("Spring Boot RestClient.Builder Explained (Builder Pattern)",
                        "https://www.youtube.com/watch?v=aocKQ2-U3wU"),
                new Video("Spring AI Prompt Caching: Stop Wasting Money on Repeated Tokens",
                        "https://www.youtube.com/watch?v=eYb7BKW4QcU"),
                new Video("Spring REST Client with Service Discovery (Eureka)",
                        "https://www.youtube.com/watch?v=s9yyxyvYuq4"),
                new Video("Claude Code Tasks: Stop Babysitting Your AI Agent",
                        "https://www.youtube.com/watch?v=NAWKFRaR0Sk")
        );
    }
}
```

평범한 Java 코드이므로 테스트도 평소처럼 한다. Vega는 Spring Boot 테스트로 도구를 검증하는 예를 보여줬다.

```java
@SpringBootTest
class VideoToolsTest {

    @Autowired
    VideoTools videoTools;

    @Test
    void shouldReturnFiveRecentVideos() {
        List<Video> videos = videoTools.getRecentVideos();
        assertThat(videos).hasSize(5);
    }

    @Test
    void shouldReturnVideosWithTitleAndUrl() {
        List<Video> videos = videoTools.getRecentVideos();
        assertThat(videos).allSatisfy(video -> {
            assertThat(video.title()).isNotBlank();
            assertThat(video.url()).startsWith("https://www.youtube.com/watch?v=");
        });
    }
}
```

### 테스트와 검증 [34:38]

검증 방법은 여러 가지다.

- 서버 실행(Run your server)
  - stdio: 실행 가능한 JAR로 패키징해 로컬 프로세스로 돌린다. IDE 통합과 CLI 도구에 적합하다.
  - HTTP: Streamable HTTP transport를 쓰는 웹 서버로 띄운다. 공유·원격 배포에 적합하다.
- MCP 클라이언트로 테스트(Test with an MCP client)
  - Spring MCP Client: 테스트 스위트 안에서 프로그래밍 방식으로 검증
  - Claude Desktop: Anthropic 데스크톱 앱에서 대화형으로 검증
  - Cursor / Windsurf / Junie: IDE의 AI 어시스턴트 안에서 검증
  - 그 밖의 어떤 MCP 클라이언트든: 프로토콜이 열려 있으니 맞는 것을 쓰면 된다

하지만 Vega가 가장 먼저 쓰는 건 Anthropic의 MCP Inspector다. modelcontextprotocol.io에 안내가 있다. transport 종류를 고르고 URL을 넣어 서버에 연결하면 그 서버의 모든 기능을 볼 수 있다. 직접 만든 서버가 아니라 GitHub MCP 서버 같은 것을 시험할 때도 유용하다. 인증도 단순 토큰부터 OAuth2의 복잡한 절차까지 여기서 먼저 시험해 볼 수 있다.

### 배포 [36:30]

"MCP 서버를 만들었다면 누구나 쓸 수 있게 어디에 어떻게 배포하나?" Spring이라면 그냥 jar 파일이므로 Spring이나 Java 앱을 배포하던 곳 어디에나 배포하면 된다. Vega는 VMware Tanzu 소속이라며 Tanzu Platform을 소개했다. 개발 팀의 코딩 어시스턴트가 MCP Gateway(MCP 인증, MCP 관측성, capability filtering 제공. capability filtering은 로드맵)를 거쳐 공유 MCP 서버들에 접근하고, IT/Ops 팀은 서버를 쉽게 배포하고 자동 확장하는 구조다.

## 데모: Dan Vega as a Service [36:50]

데모 주제는 "Dan Vega as a Service(dvaas)"다(github.com/danvega/dvaas). LLM에 "Dan Vega의 최근 YouTube 영상 5개는?"이라고 물으면, 모델은 학습하지 않은 데이터라 웹 검색과 YouTube, 블로그를 뒤지다가 결국 "Dan의 영상 5개"라며 최근 영상이 아닌 것을 내놓는다. 일종의 환각이다. 그래서 이 정보를 노출하는 MCP 서버를 만들었다. danvega.dev/mcp 페이지에 따르면 YouTube 영상, 블로그 글, 발표, 뉴스레터, 팟캐스트 에피소드에 걸친 21개 도구를 제공하며, 서버 URL은 `https://mcp.danvega.dev/mcp`다. 누구나 이 URL을 원하는 클라이언트에 등록해 쓸 수 있다.

### 1단계: 프로젝트 생성과 설정 [37:44]

start.spring.io에서 group을 `dev.danvega`, artifact를 `dvaas`로 지정하고 `Spring Web`과 `Model Context Protocol Server` 의존성만 추가한다. 이것만으로 MCP 서버를 만들 수 있다. IntelliJ에서 연 프로젝트는 일반 Spring 앱과 거의 같다(`DvaasApplication`, `application.yaml`, `recent-podcasts.md` 등).

`application.yaml`에 몇 가지 속성을 정의했다.

```yaml
spring:
  application:
    name: dvaas
  # define mcp server configuration
  ai:
    mcp:
      server:
        name: dvaas-mcp-server
        version: 1.0.0
        protocol: stateless
        stdio: false

server:
  port: 8081
```

- 서버 이름과 버전
- 프로토콜: 로컬용인지 Streamable HTTP인지 정한다. 설정의 `stateless`는 Streamable HTTP의 stateless 버전이다. Streamable HTTP에는 stateless와 stateful 버전이 있고 둘 다 Streamable HTTP다.
- `stdio: false`: 로컬(stdio)용이 아니라 웹용이라는 설정
- 서버 포트 8081

### 2단계: 첫 도구 작성 [39:51]

- 영상을 표현하는 record `Video(String title, String url)`를 만든다.
- `VideoTools` 클래스를 만들고 `@Component`를 붙여 Spring이 관리하게 한다.
- 메서드에 `@McpTool`로 이름과 description을 지정한다(코드는 앞의 `VideoTools` 슬라이드와 같다). Spring 없이 순수 Java SDK로 만들 때도 같은 어노테이션을 쓴다.
- 데모에서는 정적 데이터로 영상 5개를 반환한다. 실제 공개 버전은 YouTube API에 연결된 서비스를 호출해 실시간 데이터를 가져온다.

설정 몇 줄과 도구 하나로 MCP 서버가 완성된다.

### 3단계: MCP Inspector로 검증 [40:55]

앱을 실행하고 `npx @modelcontextprotocol/inspector`로 Inspector를 띄운다(문서에 명령이 있다). 회의장 네트워크 탓인지 시작이 좀 늦었다. 터미널에는 세션 토큰과 함께 "MCP Inspector is up and running at `http://localhost:6274/?MCP_PROXY_AUTH_TOKEN=...`"이 찍히고 브라우저가 열린다. 화면의 Inspector 버전은 v0.21.1이다. 애플리케이션 로그에는 `McpServerStatelessAutoConfiguration : Registered tools: 1`과 `Tomcat started on port 8081`이 보인다.

- Transport Type: Streamable HTTP. 로컬이면 STDIO를 고른다.
- URL: `http://localhost:8081/mcp`. `/mcp` 경로는 명세의 일부다.
- Connect를 누르면 상단에 Resources, Prompts, Tools 등 탭이 나타난다.
- Tools → List Tools를 누르면 `get-recent-videos`("Returns last 5 videos from Dan Vega's YouTube Channel")가 보이고, Run Tool을 누르면 영상 5개가 JSON으로 반환된다(Tool Result: Success). History에는 `initialize`, `tools/list`, `tools/call`이 차례로 기록된다.

Vega는 클라이언트에 붙이기 전에 서버가 제대로 동작하는지 확인하는 첫 단계로 이 방법을 쓴다.

### 4단계: 파라미터 추가 (실패) [41:57]

다음으로 도구에 파라미터를 추가했다. `@McpToolParam` 어노테이션으로 "반환할 최대 영상 수(max)"라는 description을 붙이고, 영상 목록에서 `Math.min(max, videos.size())`만큼 `subList`를 잘라 반환하도록 바꿨다.

```java
@McpTool(name = "get-recent-videos", description = "Returns last 5 videos from Dan Vega's YouTube Channel")
public List<Video> getRecentVideos(@McpToolParam(description = "The max number of videos to return") Integer max) {
    var videos = List.of(
            new Video("Building a Terminal UI for Spring Initializr with Java", "..."),
            ...
    );
    return videos.subList(0, Math.min(max, videos.size()));
}
```

이 파라미터 어노테이션이 Inspector 같은 도구에 보기 좋게 나타난다는 걸 보여주려 했지만, 재연결과 재시작을 해도 Inspector에 파라미터 입력란이 나타나지 않았다. 그대로 Run Tool을 누르자 Tool Result가 Error로 나오며 `"Cannot invoke "java.lang.Integer.intValue()" because "max" is null"`이 표시됐다. Vega는 "아쉽지만 괜찮다"며 변경을 되돌렸다.

### 5단계: Resource 추가 [45:10]

`PodcastResource` 클래스를 만들어 `@Component`로 등록하고, 파일에서 정적 데이터(최근 팟캐스트 목록)를 읽어 `@McpResource`로 노출했다.

```java
@Component
public class PodcastResource {

    @McpResource(uri = "file://recent-podcasts.md",
        name = "Recent Podcasts",
        description = "Recent episodes from the Spring Office Hours podcast")
    public String getRecentPodcasts() throws IOException {
        return new ClassPathResource("recent-podcasts.md")
                .getContentAsString(StandardCharsets.UTF_8);
    }

}
```

서버를 다시 실행하고 Inspector에서 재연결한 뒤 Resources → List Resources를 누르자 "Recent Podcasts"가 나타났고, 선택하면 `uri: "file://recent-podcasts.md"`, `mimeType: "text/plain"`과 함께 "# Recent Spring Office Hours Podcasts" 목록(S5E9: Java Community Update, S5E8: DevNexus Preview 등) 텍스트가 반환됐다. History에는 `resources/list`, `resources/read`가 기록된다. tools, resources, prompts가 이렇게 각각의 어노테이션으로 정의된다.

### 6단계: 공개 서버를 ChatGPT에서 사용 [46:12]

마지막으로 공개 호스팅된 Spring AI MCP 서버 `mcp.danvega.dev/mcp`를 ChatGPT의 커넥터로 연결했다. Claude에서도 같은 방식으로 할 수 있다. ChatGPT 입력창의 "+"에서 커넥터 목록을 열면 "Dan Vega as a Service"가 있다(화면은 Developer Mode). "What are the latest videos on Dan Vega's YouTube channel?"이라고 묻자 모델은 학습 데이터에 없으니 사용 가능한 도구 목록을 보고, 이 작업을 할 수 있는 도구를 찾아 호출("Called tool")해 곧바로 정확한 정보를 가져왔다.

![ChatGPT가 dvaas 커넥터의 도구를 호출해 최신 영상 10개를 가져온 결과](../slides/01_1LnpBJ6TLLc/47m50s.jpg)

응답은 2026년 1월 26일~2월 19일에 올라온 영상 10개를 제목과 게시일로 나열했다("Building a Terminal UI for Spring Initializr with Java — published Feb 19, 2026"부터 "Claude Code on the Go: 2 Ways to Fix Issues Without Your Laptop — published Jan 26, 2026"까지). 도구 없이 물었을 때 웹 검색을 헤매던 것과 대조적이다. 공개 버전은 기본으로 10개를 반환하지만 "두세 개만"처럼 개수도 받는다.

Vega는 우스운 예제지만 조직 안에서 AI에 제공해야 하는 어떤 정보에도 그대로 적용된다고 말하며 발표를 마쳤다. 별도 Q&A는 없었다.

## 정리

- AI 학습은 모델 → 컨텍스트·메모리 → 도구·액션 → 에이전트 순으로 쌓는다. 앞 단계를 건너뛰고 에이전트부터 만들려 하지 말자.
- LLM의 한계(환각, 오래된 데이터, 컨텍스트 제한)는 프롬프트 가드 → 프롬프트 스터핑 → RAG → 도구 → MCP 서버 순으로 필요한 만큼만 보완한다. 도구 호출 여부는 모델이 description을 보고 결정하므로 description을 정확하게 쓰는 것이 핵심이다.
- 등록한 도구는 쓰지 않아도 컨텍스트 토큰을 먹고, 비슷한 도구가 많으면 선택 정확도도 떨어진다. 도구 수와 모델 가격, context rot를 함께 고려해 설계한다.
- 기존 API를 그대로 LLM에 노출하지 말고, LLM 소비에 맞춘 MCP 서버를 새로 만들어 필요한 정보만 노출한다. transport는 로컬이면 stdio, 공개용이면 Streamable HTTP를 쓴다.
- Spring AI에서는 `@McpTool`, `@McpResource`, `@McpPrompt`와 YAML 몇 줄로 서버를 만들 수 있다. 클라이언트에 붙이기 전에 MCP Inspector로 먼저 검증한다.
- 공개 서버라면 OAuth 기반 인가(Spring Authorization Server와 Resource Server)를 반드시 적용한다. 인가 없는 MCP 서버는 샌드박스 장난감에 불과하다.
