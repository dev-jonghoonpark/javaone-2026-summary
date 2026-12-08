---
index: 25
id: UlgvxMTDAu8
title: "AI Solutions with Spring AI 2.0 and Java [I/O] Inside Java Podcast 63"
title_ko: "Spring AI 2.0과 Java로 만드는 AI 솔루션 (Inside Java Podcast 63)"
speakers: ["Lize Raes (Oracle)", "Dan Vega (Broadcom)"]
type: podcast
category: ai
tags: ["Spring AI", "LangChain4j", "Embabel", "Structured Output", "MCP", "Agent Skills", "Prompt Engineering"]
tldr: "Lize Raes와 Dan Vega가 Spring AI와 LangChain4j의 모델 추상화와 structured output, 결정적 에이전트 워크플로, MCP 서버와 skill의 쓰임새, 프롬프트 엔지니어링의 변화, Python으로 옮기지 않아도 되는 Java AI 생태계를 이야기한다."
---

## 한눈에 보기
Inside Java Podcast의 새 쇼 "Input/Output" 첫 에피소드로, JavaOne 2026에서 LangChain4j 기여자인 Oracle의 Lize Raes가 Broadcom의 Spring Developer Advocate Dan Vega와 대화한다. 두 사람은 Spring AI와 LangChain4j가 기능 면에서 비슷한 속도로 발전하고 있다는 데 동의한다. 엔터프라이즈 애플리케이션에서는 자율 에이전트보다 단계가 정해진 결정적 agentic workflow와 사람의 검증이 더 적합하다고 본다. 결론은 "AI는 또 하나의 integration일 뿐"이라는 것이다. 모델을 학습시키는 게 아니라 소비하는 시대이므로, 기존 Java 스택을 버리고 Python으로 옮길 이유가 없다.

## 주요 내용
### 가장 좋아하는 기능: 모델 추상화와 structured output [01:05]
- Dan: 벤치마크를 믿지 않고 직접 써 보고 싶다. Spring AI는 OpenAI, Anthropic, Google 같은 구현이 아니라 인터페이스에 맞춰 코드를 쓰므로, 설정 몇 줄로 모델을 바꾸거나 여러 모델을 함께 쓸 수 있다.
- Lize: LangChain4j의 structured output을 꼽는다. 모델이 JSON으로 답하도록 강제하고 필드를 검사해 POJO로 받으므로 테스트하기 쉽고 결정적이다.
- 프롬프트로 "pretty please"라고 부탁해도 형식이 항상 지켜지지는 않는다. 최근에는 provider API에 native structured output이 들어가 타입을 넘기면 그대로 돌려받는다.

### 결정적 에이전트: Embabel과 agentic workflow [04:11]
- Rod Johnson이 만든 Embabel은 게임 분야의 goal-oriented action planning에서 아이디어를 가져왔다. 목표와 액션을 주면 몇 번을 실행해도 같은 방식으로 목표에 도달하는 결정적 에이전트를 지향하며, Spring AI 위에 만들어졌다.
- Lize의 경험: Spring 메서드에 이미 있는 타입(예: draft → writer)으로 에이전트 실행 순서를 자동으로 잇는다.
- 도구 목록이 길어지면 supervisor 에이전트가 하위 에이전트, skill, tool을 고르는 방식은 자주 실패한다. LangChain4j agentic 모듈에서도 고정 워크플로로 묶는 방식을 선호한다.
- 코딩 에이전트는 자율적이어도 되지만, 비즈니스 애플리케이션은 미리 정한 단계와 단계 사이의 사람 검증이 필요하다. AI의 결과는 "제안"으로 다룬다.

### Spring AI 로드맵 [07:15]
- 녹화 시점에 Spring AI 2.0 milestone 3이 막 나왔다. 2.0은 지난 11월 출시된 Spring Boot 4에 대응하며 Jackson 3 지원이 들어갔다(패키지 변경 등).
- 우선 2.0 정식 출시가 목표이고, 공식 Java MCP 라이브러리와 보조를 맞추는 작업이 진행 중이다. MCP 서버는 Spring Security와 통합된다.

### MCP 서버와 skill은 언제 쓰나 [08:17]
- "social media driven development"를 피하라. Claude Code 인스턴스를 하나도 안 돌려 봤다면 10개부터 시작하지 말고 기본부터 만들어 보라.
- MCP 서버는 LLM의 hallucination과 부족한 context를 보완해 외부 context를 가져오고 액션을 수행한다. skill은 "두 번 이상 반복하는 일"을 패키징한 것이다.
- 예: LLM이 Spring Boot 4와 Jackson 3의 불변 `JsonMapper`를 모르고 Jackson 2의 `ObjectMapper`로 되돌리려 하므로 Spring Boot 4 skill을 만든다.
- 예: 뉴스레터 플랫폼(Beehiiv) API와 통신하는 일은 MCP 서버가 맡고, 마크다운 초안을 발행 형식에 맞게 다듬는 규칙은 skill이 맡는다.
- Lize: 프레임워크 기능을 한 시간쯤 전부 직접 써 보고, debug 로그로 모델에 실제로 무엇이 전달되는지 확인하라. 프레임워크 속 "마법"을 이해해야 디버깅하고 개입할 수 있다.

### 프롬프트 엔지니어링의 변화 [12:27]
- Dan: 1년 전이라면 책에 프롬프트 엔지니어링 장을 넣었겠지만 지금은 아니다. 모델이 좋아져서 역할 지정 같은 장치를 덜 쓰는데도 결과가 낫다.
- Lize: 프롬프트 요령은 모델마다 다르다. ChatGPT처럼 같은 버전 이름 아래 스냅샷이 몇 주마다 바뀌므로 애플리케이션에서는 스냅샷 버전을 고정하라.
- 코딩 에이전트 사례: 어떤 Sonnet 버전은 질문만 해도 구현을 시작했고, 다음 버전은 반대로 구현하라고 해야 움직였다.

### Java AI 생태계의 풍부함 [14:30]
- 한 고객이 Lambda 함수에서 Bedrock을 호출하려고 Java 팀 전체를 Python으로 옮기려 했다. 그럴 필요가 없다는 점을 알리는 교육이 필요하다.
- LLM과 에이전트 통합에 관해서는 Python에만 있고 Java에 없는 기능은 사실상 없다.
- Lize의 키노트 데모: 헬프데스크 티켓 triage에 Java로 직접 학습한 모델을 MCP 서버로 붙였다. 어차피 항상 호출해야 하는 urgency score라면 AI가 판단해 부르게 하기보다 코드에서 바로 호출하는 편이 3초 빠르다. "AI에서는 때로 단순한 것이 낫다."
- RAG 서비스가 AI 요약 대신 원문 출처(citation)를 하이라이트해 돌려준 점도 언급했다.

## 인상적인 포인트
- "AI is just another integration": 데이터 계층과 통신하는 것처럼 AI와 통신하는 것도 integration일 뿐이고, Java는 엔터프라이즈에서 이 일에 잘 맞는 위치에 있다.
- skill에 대한 Dan의 기준은 "once you've done something twice, can this be a skill?"이다.
- "Social media driven development"를 경계하라는 조언도 했다.
- 같은 모델 이름이라도 스냅샷이 바뀌면 동작이 달라진다. 운영 애플리케이션에서는 스냅샷 버전을 고정해야 한다.

## 실무 적용 포인트
- LLM 응답을 타입으로 받아야 한다면 provider의 native structured output이나 프레임워크의 structured output으로 POJO에 매핑하고, 이를 기준으로 테스트를 작성한다.
- 엔터프라이즈 기능은 자율 에이전트보다 단계가 정해진 agentic workflow로 구성하고, 비즈니스상 중요한 단계 앞에 사람 검증을 둔다.
- 반복되는 LLM 실수(예: 새 라이브러리 버전 API)는 skill로 만들고, 외부 시스템 연동은 MCP 서버로 분리한다.
- 프레임워크의 debug 로그로 실제 프롬프트를 확인하고, 항상 호출해야 하는 단계는 LLM에 맡기지 말고 코드로 직접 호출한다.
