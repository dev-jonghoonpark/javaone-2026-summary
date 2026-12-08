---
index: 34
id: BeWOPypQ2CY
title: "Full-Stack AI in Java: From Cassandra to CarPlay - A Production SaaS Story"
title_ko: "Java로 만든 풀스택 AI: Cassandra부터 CarPlay까지, 프로덕션 SaaS 이야기"
speakers: ["Stephan Wald (BASIS International Ltd.)"]
type: talk
category: case-study
tags: ["LangChain4j", "Cassandra", "pgvector", "Multi-tenancy", "Virtual Threads", "LLM Cost Optimization", "webforJ", "Spring"]
tldr: "민감한 HR 데이터를 다루는 AI SaaS SkillsPilot을 Python 없이 Cassandra, pgvector, LangChain4j, Core Spring, webforJ, Flutter로 구축한 사례. 타입 안전한 @AiService, 가상 스레드, 테넌트별 프롬프트 상속, 키스페이스 단위 격리, 모델 라우팅으로 비용을 줄였고, 모델 간 비용이 196배까지 차이 난다는 실측과 운영에서 얻은 교훈을 공유한다."
---

## 개요

Stephan Wald는 미국 뉴멕시코주 앨버커키에 본사를 둔 BASIS International의 개발 총괄(Head of Development)이며, 독일에서 유럽 운영을 맡고 있다. BASIS는 소프트웨어 개발 도구를 만드는 회사이고, Java로 웹 UI를 만드는 프레임워크 webforJ의 벤더다. 발표는 Wald의 차 안 Android Auto 화면에서 AI와 대화하는 영상으로 시작했다. 제목에는 CarPlay가 들어가 있지만 Java 컨퍼런스에서는 Android Auto 버전이 "덜 민망한 선택"이라는 농담과 함께였다.

메시지는 슬라이드 문구 그대로다. "We built an AI SaaS. Zero Python. Here's our (very own) takeaways." 머신러닝이나 Java AI를 가르치려는 발표가 아니라, 실제 회사가 실제 고객과 매출을 가진 제품을 Java만으로 만든 경험을 공유하는 성공 사례 발표다. 도입부에 "The only true wisdom is in knowing you know nothing"이라는 소크라테스 인용을 띄웠고, 이 인용은 마지막의 "아직 풀지 못한 과제" 슬라이드에서 다시 등장한다.

구성은 제품 소개와 운영 지표, 왜 Java인가(타입 안전성, 동시성), 왜 Cassandra인가, 관측성, 아키텍처 심층 분석(배포, 버킷팅, TTL, 멀티테넌시, 프롬프트 상속, 모델 라우팅), 멀티 LLM 비용 벤치마크, 개인정보 보호, 실패 사례, 프런트엔드(webforJ, Flutter, 차량 플랫폼), 교훈 순이다.

## SkillsPilot이란 [01:05]

SkillsPilot은 원격·하이브리드 근무 환경을 위한 AI 기반 팀 성과 인사이트 플랫폼이다.

- 커뮤니케이션 패턴, 감정(sentiment), 업무량, 번아웃 위험 같은 민감한 HR 신호를 처리한다.
- AI가 플랫폼의 "내부 운영체제" 역할을 하며, 리더가 팀을 더 잘 이끌도록 돕고 리더와 구성원 사이의 일을 매끄럽게 하는 것이 목표다.
- 데이터가 민감하다는 사실이 이 발표에 나오는 모든 아키텍처 결정을 좌우했다.
- 현재 클로즈드 베타다. 신용카드로 가입하는 SaaS가 아니라 HR 전문가 팀의 컨설팅을 통해 도입된다. Wald의 역할은 이 팀이 필요로 하는 기술을 뒷받침하는 것이다.
- 고객 중에는 여러 EU 국가에서 영업하며 직원이 2만 명 넘는 유럽 대형 식료품 유통 기업이 있다.

현재 다루는 영역은 세 가지다.

1. **직원 설문**: "직장 환경 만족도를 1~10점으로 평가하라" 같은 설문을 자연어 채팅으로 진행하고 AI가 응답에서 결론을 끌어낸다.
2. **연간·성과 목표 설정**: 1년에 한 번 상사와 목표를 정하고 1년 뒤 "작년에 뭐라고 썼더라?" 하는 일이 흔하다. AI가 자주 넛지와 후속 확인을 보내 목표를 따라가게 한다.
3. **스마트 업무 위임**: "다음 주까지 발표 자료 만들어 줘"에서 끝나지 않고, 업무 설명이 제대로 되어 있고 실행 가능한 형태로 쓰였는지 확인한다.

플랫폼 이름은 TRM-AI다. CRM이 Customer Relationship Management라면 TRM은 Team Relation Management다. 화려한 브라우저 UI가 핵심이 아니고, 이메일, 전화, Google Chat, Microsoft Teams, WhatsApp 같은 비전통적 채널로 팀원과 대화하는 것이 중심이다. 위에서 말한 일 대부분이 채팅 상황에서 일어나기 때문이다. 관리자용 대시보드와 webforJ로 만든 브라우저 채팅 클라이언트, 스마트폰용 Flutter 앱이 있고, Flutter 앱은 CarPlay와 Android Auto도 지원한다. 비행기보다 자동차로 많이 이동하는 유럽에서 리더가 운전 중 차량 오디오로 AI와 대화할 수 있게 하자는 아이디어다.

## 18개월 운영 지표 [06:18]

![What 18 Months of Production Looks Like](../slides/34_BeWOPypQ2CY/06m20s.jpg)

| 지표 | 값 |
|---|---|
| 프로덕션 베타 사용자 | 1,000+ |
| 설계상 동시 처리 용량 | 10,000+ |
| 대화형 AI 채팅 p99 지연 | 200ms 미만 |
| 관측된 가용성 (Cassandra 클러스터링) | 약 99.9% |
| 단순 기준 대비 비용 절감 | 약 70% |

슬라이드 하단에는 "Bootstrapped. Building in public."이라고 적혀 있다. 지연 목표는 Teams 채팅이나 WhatsApp 같은 채팅 상황에서 AI와의 상호작용 99%에 해당한다. 가용성에 대해서는 다운타임이 한 번도 없었기 때문에 수치로 증명할 방법이 없고, 시스템이 "바위처럼 단단하게" 돌았다는 말로 대신했다.

## 스택: All Java. No Python. No Node. No Exceptions. [06:18]

![전체 파이프라인](../slides/34_BeWOPypQ2CY/07m15s.jpg)

파이프라인은 Data(Cassandra + pgvector) → AI Orchestration(LangChain4j) → Business Logic(Core Spring) → Web Frontend(webforJ) / Mobile(Flutter, Android)이다. 슬라이드 문구는 "One runtime. One language. One team."이다.

- **Cassandra**: 멀티테넌트·분산 환경에 잘 맞는 기능이 많아 선택했다(뒤에서 자세히).
- **pgvector**: RAG용 벡터 DB로 추가.
- **LangChain4j**: Java 쪽 LLM 통합.
- **Core Spring**: Spring Boot가 아니라 Core Spring을 골랐다. Spring Boot의 의견이 반영된(opinionated) 선택을 설정으로 하나씩 걷어내기보다, 필요한 것만 Spring에서 골라 조립하는 쪽으로 가자는 판단이었다. Spring Boot도 결국 Spring을 Boot 팀이 좋다고 생각하는 조합으로 묶은 것인데, 이 프로젝트에는 늘 바꿔야 할 부분이 있었다고 한다.

## "AI = Python"? 이해는 하지만 점점 틀린 말 [08:25]

슬라이드의 주장은 이렇다.

- 모델 학습은 Python의 영역이다. 실제로 그렇고, 그럴 만한 이유가 있으며, 아무도 빼앗지 않는다.
- 하지만 프로덕션 AI는 라이브러리 import가 아니라 HTTP 위의 오케스트레이션이다.
- 모델이 API 호출이 되면 Java의 강점이 장점으로 바뀐다.
- Azul의 2026 State of Java Survey & Report에 따르면 기업의 62%가 AI에 Java를 쓰고 있다. 1년 전 50%에서 늘었다.
- 이건 역발상이 아니라 떠오르는 주류다. 당일 키노트도 "Java is where AI should be!"라고 했다.

### 타입 안전성: 강제냐 선택이냐 [09:27]

| | Python | Java |
|---|---|---|
| Type checking | 런타임 (Pydantic) | 컴파일 타임 |
| Enforcement | 선택 (mypy, Pyright) | 필수 |
| Toolchain | 외부, 조립 필요 | 네이티브, 내장 |
| Team consistency | 규율에 의존 | 보장 |

Python에서도 Pydantic 같은 라이브러리로 타입 검증을 할 수 있지만, 매번 추가하고 유지하는 걸 기억해야 한다. Java는 기본으로 강제되고 도구 체인도 내장이다. 새 팀원이 오면 Spring과 Log4j를 쓰는 Java 프로젝트만 보면 되고, 누구는 다른 Python 버전이나 라이브러리 버전을 써서 다른 머신에서 안 돌아가는 일이 없다. 슬라이드에는 "민감한 HR 데이터에서 '조용히 틀리는 것'은 디버깅 불편이 아니라 컴플라이언스 사고다"라는 문장이 붙어 있다.

SkillsPilot이 쓰는 패턴은 다음과 같다.

```java
// The return type — a Java record, not a loose Map or dict
public record CheckInAnalysis(
    List<Insight> observationsAndTrends,
    List<Insight> warningsAndRisks,
    List<Insight> opportunitiesAndRecommendations
) {}

// The AI service — this is all the plumbing you write
@AiService
public interface CheckInAnalysisService {

    @SystemMessage("{{systemPrompt}}")
    @UserMessage("{{userPrompt}}")
    @StructuredOutput                  // <- JSON schema enforced by the framework
    CheckInAnalysis analyze(
        @V("systemPrompt") String systemPrompt,  // <- resolved per tenant
        @V("userPrompt")   String userPrompt     // <- resolved per department
    );
}
```

슬라이드가 짚은 세 가지 포인트다.

1. **Record가 곧 계약이다.** LLM 출력은 컴파일 타임에 검사되는 구조로 역직렬화된다. 필드가 틀리면 즉시 파싱 예외가 난다.
2. **@StructuredOutput.** LangChain4j가 모델에 JSON 스키마를 보내고 응답을 검증한다. 타입 안전성이 하류가 아니라 경계에서 보장된다.
3. **두 프롬프트 모두 파라미터화.** 프롬프트를 코드에 하드코딩하지 않는다. 테넌트와 부서별로 Cassandra에 저장해 상속·재정의하므로 재배포가 필요 없다.

프롬프트를 DB에 두는 이유는 고객 맞춤 때문이다. 시스템 기본 프롬프트를 내장해 배포하고, 고객 도입 시 프롬프트를 조정하며, 공장 같은 특정 부서가 따로 바꾸고 싶으면 그것도 DB에서 한다. 회사 고유 어휘를 위한 테이블도 있다. 예를 들어 식료품 유통 고객의 경영진은 인지학(anthroposophy)적 성향이 강해 직원에게 존중하는 화법을 쓰는데, AI도 이 언어를 이어받기를 원했다. 이것도 DB의 프롬프트로 처리한다.

### 동시 LLM 호출: Python에서도 가능하지만, 기본값으로 만드는 건 Java [11:32]

![Python asyncio vs Java 21 virtual threads](../slides/34_BeWOPypQ2CY/12m20s.jpg)

양쪽에서 개발자가 하는 행동은 같다. `httpClient.send()` 또는 `requests.get()`이다.

- **Python asyncio**: 협력적, 단일 스레드, opt-in. 제대로 쓰면 동시 LLM 호출을 잘 처리한다. 함정은 누군가 async 코루틴 안에서 aiohttp 대신 `requests.get()`을 쓰는 경우다. 이벤트 루프가 막히고 다른 코루틴이 모두 멈춘다. 예외도 경고도 없다. 부하가 낮은 테스트 환경에서는 충분히 빨라서 알아채지도 못한다. 스케일이 커지면 경합이 생기고 모든 게 느려진 뒤에야 원인을 찾기 시작한다. 슬라이드 표현으로 "팀의 규율이 하중을 떠받친다."
- **Java 21 가상 스레드**: 선점형, JVM 관리, 자동. 같은 블로킹 호출을 해도 JVM이 스레드를 투명하게 파킹하고 다른 스레드는 계속 돈다. async 문법도, 특별한 라이브러리도 필요 없다. "하중을 떠받치는 건 팀이 아니라 JVM이다."

슬라이드의 결론은 "질문은 '팀이 올바른 async 코드를 쓸 수 있는가'가 아니라 '모든 개발자가, 모든 PR에서, 영원히 그렇게 할 것인가'다"이다. Wald는 일관성에 집착한다고 했다. 기본값으로 만들 수 있다면 새 팀원을 포함해 누구도 망칠 수 없고, 그런 규약을 따로 가르칠 필요도 없다. Java는 이걸 공짜로 준다.

## 왜 Cassandra인가 [13:37]

![Why Cassandra?](../slides/34_BeWOPypQ2CY/14m00s.jpg)

Cassandra는 표준 SQL DB라기보다 키-문서 저장소에 가깝다. Apple, Netflix, Instagram, Discord, Uber, Spotify, eBay, Bloomberg, Intuit 등이 쓴다. 매력적인 기능은 다음과 같다.

- **기본이 분산**: 노드 여러 개를 두면 데이터가 복제되고, 과반이 살아 있는 한 항상 데이터를 제공한다.
- **파티션 기반 스케일링**: 스키마가 곧 스케일링 전략이다. AI와 사람이 주고받는 채팅 로그 같은 쓰기 스트림에 최적화돼 있다. 반대로 임의 조회에는 약하므로 인덱스 설계를 신중히 해야 한다. 키 단위로 파티셔닝해 클러스터를 일정 크기 안에 묶어 두면 수 기가바이트짜리 단일 덩어리가 생기지 않아 양방향으로 확장하기 좋다.
- **네이티브 TTL**: 행이 만료되므로 cron 작업이 필요 없다.

멀티테넌트 AI SaaS에서 Cassandra를 고른 이유는 다음과 같다.

- **구조적인 테넌트 격리**: 엔터프라이즈 테넌트마다 키스페이스 하나. WHERE 절이 아니라 물리적인 데이터 경계다.
- **쓰기 시점의 비용 추적**: 모든 AI 호출이 테넌트, 공급자, 모델, 토큰, 비용을 기록한다. 버킷 파티션, 90일 TTL, 일별 롤업.
- **재설계 없는 수평 확장**: 오늘 1,000명, 설계는 10,000명 이상. 노드만 추가하면 된다. 스키마, 코드, 파티션은 그대로다.
- 그리고 Cassandra도 Java다. JVM 위에서 돌고, DataStax Java 드라이버가 레퍼런스 드라이버라 새 기능과 네이티브 async를 가장 먼저 받는다. 주된 이유는 아니었지만 Java 컨퍼런스에서 언급할 만하다고 했다.

구조는 SSO로 시작한다. 사용자가 로그인하면 테넌트에 배정되고, 테넌트 정의에 Cassandra 클러스터가 들어 있다. 그래서 EU 고객은 EU 클러스터에, 미국 고객은 미국 클러스터에 두면서도 SSO 관리는 하나로 할 수 있다. 특정 고객은 전용 Cassandra 클러스터를 요구할 수 있고, 작은 고객들은 같은 클러스터를 공유한다. 이때도 키스페이스와 Cassandra의 기록 방식 덕분에 테넌트 간 데이터가 새지 않는다. 모든 것을 컨테이너로 분리하지 않아도 격리가 보장된다.

## 관측성: 모든 것을 DB에 기록한다 [16:44]

![Observability: We Log everything. To the database.](../slides/34_BeWOPypQ2CY/17m25s.jpg)

`@AiService` 호출은 `llm_usage_log`(tenant_id, provider, model, tokens, cost, category)에 기록된다. TTS, STT도 같은 패턴(`tts_usage_log`, `stt_usage_log`)이며 50개 버킷, 90일 TTL이다. 이를 `llm_usage_daily`(tenant, date, provider, model), `llm_usage_monthly`(tenant, month, provider, model)로 롤업한다. Micrometer, Prometheus, 대시보드 없이도 다음을 얻는다.

- 테넌트별 과금(누가 얼마를 쓰는가)
- 플로우별 비용 귀속(어떤 기능이 가장 비싼가)
- 모델별 비교(비용과 품질의 트레이드오프)
- 드리프트 감지(토큰 수 이상치)

이유는 분산 아키텍처에 있다. 여러 JVM이 작업을 처리하므로 프로세스 내부 메트릭으로는 전체 그림이 안 보인다. 데이터가 한곳에 있어야 과금용으로 토큰 사용량을 합칠 수 있다. 모든 AI 호출(LLM, TTS, STT)은 tenant, provider, model, 토큰 수, 비용 분할, prompt_category, conversation_id를 Cassandra에 쓴다. 롤업 테이블은 원시 로그를 청구 가능한 단위로 바꾼다. "테넌트 A가 12달러 썼다"가 아니라 "3월 LLM 비용의 63%가 테넌트 A의 체크인 분석 플로우에서 나왔다"는 수준이다. 월말 배치 작업 없이 Spring과 Cassandra 스택 안에서 자동으로 이뤄진다.

JFR을 배제하는 건 아니다. JFR은 실시간 계층으로, 지연과 토큰 급증에 대한 커스텀 이벤트를 약 1% 오버헤드로 기록하며 JVM에 기본 포함된다. Cassandra 원장은 과금 계층이다. 둘은 서로를 대체하지 않는다. 또 사용량 레코드가 Java record이므로 컬럼이 틀리면 컴파일 에러가 나지, 조용히 데이터가 사라지지 않는다.

## 아키텍처 심층 분석: 배포 [18:49]

![All in Java: No venv, no CUDA conflicts, no drama.](../slides/34_BeWOPypQ2CY/19m00s.jpg)

Java 쪽은 Maven으로 Spring 클래스, 서비스, 엔티티를 JAR 하나로 빌드한다. Flutter 앱은 REST 엔드포인트로 백엔드와 통신한다. webforJ는 UI를 Java로 개발하는 프레임워크라 JAR를 의존성으로 넣기만 하면 UI 계층과 Spring 서비스가 같은 JVM에서 돈다. 서드파티도 REST API로 붙는다.

슬라이드는 두 배포를 대비한다.

- **Python 배포(엔터프라이즈 온프렘 시나리오)**: venv 안에 numpy==1.24, torch==2.1.0, langchain==0.1, pydantic==2.5, 시스템에는 CUDA 12.1, cuDNN 8.9, libssl 3.0, gcc 12.2. 결과는 "CUDA mismatch with torch", "numpy binary incompatible", "pip install took 47 minutes", "works on my machine". 배포가 하나의 프로젝트가 된다.
- **Java 배포(어디서나 같은 아티팩트)**: app.jar(Spring + REST + webforJ), JVM(어느 벤더, 어느 OS). 온프렘이라도 같은 JAR + JVM + 설정이면 되고, Ollama/vLLM 로컬 모델에도 같은 @AiService로 코드 변경 없이 붙는다. 배포는 하나의 단계일 뿐이다. 흐름은 Develop → CI → Docker → K8s → client rack.

슬라이드 하단에는 "uv와 Docker가 Python 패키징을 개선했지만 모든 걸 컨테이너화할 수는 없다"는 단서도 달려 있다.

온프렘 배포는 처음부터 요구 사항이었다. HR 데이터에 민감한 회사가 많고, 유럽은 최근 개인정보 관련 입법이 더 엄격해졌다. 수십 년간 검증된 Maven 빌드 파이프라인과 Java 덕분에, Python 라이브러리를 골라 빌드 파이프라인에서 제각각 다른 결과물을 고객에게 보내는 일을 피할 수 있었다.

## 아키텍처 개요와 채팅 인터페이스 [20:57]

| 계층 | 구성 |
|---|---|
| Presentation | webforJ(웹), Flutter(모바일), Android Auto / CarPlay(테스트 중) |
| Orchestration | LangChain4j, Core Spring, Spring Security |
| Data | Cassandra(SSO + 운영 데이터), pgvector(RAG) |

슬라이드 하단 문구는 "처음부터 멀티테넌트, 설계 단계에서 데이터 거주지 통제, Core Spring으로 의도적인 명시적 와이어링"이다. Cassandra SSO 클러스터는 유럽용과 다른 대륙용을 따로 둘 수 있다. 현재 이 제품의 미국 고객은 없다. 프레젠테이션 계층에는 MS Teams, Google Meet, WhatsApp도 넣었어야 했다고 덧붙였다.

Wald는 사람들이 시스템과 채팅하고, 나아가 말로 대화하는 데 빠르게 익숙해질 것이라고 본다. 2년도 안 걸릴 것이라고 했다. 장거리 운전 중에 ChatGPT와 대화하며 준비를 시키는 친구 이야기도 했다. 코딩 에이전트 시대에 작년 가장 성공한 프로그래밍 언어가 영어였듯, 비즈니스 애플리케이션에서도 자연어가 점점 중요해질 것이라는 전망이다.

## Cassandra 설계: 버킷팅과 TTL [23:06]

Cassandra에는 데이터 버킷 개념이 있다. 버킷이 너무 커지면 특히 쓰기, 삭제, 업데이트가 느려진다. SQL DB와 동작 방식이 다르기 때문이다.

여기에 저장되는 것은 사용자, 테넌트, 멤버십, 세션, API 키, 감사 로그 등 모든 운영 데이터이며, 엔터프라이즈 테넌트마다 키스페이스 하나로 데이터 경계를 구조적으로 만든다. 버킷팅 전략은 다음과 같다.

```text
Users:              hash(email) % 1000                 -- 균등 분포, 핫 파티션 없음
Tenant memberships: hash(tenant_id + user_id) % 1000
Usage logs:         hash(tenant_id) % 50               -- LLM/TTS/STT 사용량 추적
```

파티션 크기는 주의력이 아니라 수학으로 100MB 이하에 머문다. Cassandra를 쓴다면 버킷팅 전략을 꼭 공부하라고 권했다.

TTL로 관리하는 세션 덕분에 정리 작업이 없다 [24:10].

- 활성 세션, 리프레시 토큰, 비밀번호 재설정 토큰 모두 TTL로 관리한다. JWT 같은 토큰을 기록할 때 바로 TTL을 주면 정리 작업을 스케줄링할 필요가 없다.
- 18개월 운영 동안 스케줄된 정리 작업은 0개다.

감사 추적도 스키마에 녹였다.

- `config_audit_log`: `(entity_id, month_bucket)`으로 파티션, 90일 TTL
- `user_security_events`: `(user_id, event_id)`로 파티션
- 사용량 로그(`llm_usage_log`, `tts_usage_log`, `stt_usage_log`): 90일 TTL, 테넌트 범위, 대화 단위 granularity
- 감사 컴플라이언스는 애플리케이션 로직이 아니라 파티션 설계에서 자연스럽게 나온다. 컴팩션도 신경 쓸 필요가 없다.

![Cassandra 클러스터와 테넌트 라우팅 설계](../slides/34_BeWOPypQ2CY/24m45s.jpg)

전체 설계도는 이렇다. 중앙 SSO/IAM은 Cassandra 인스턴스 하나에 있으며, `users`(PK: user_bucket, user_id; email, password, MFA, status; hash(email) % 1000)와 `tenants`(PK: tenant_id; keyspace_name, cluster_name, cluster_type), 그리고 둘을 잇는 `user_tenant_memberships`(PK: bucket, tenant_id, user_id + role, branch)가 있다. 멤버십이 사용자 → 테넌트 → 클러스터 → 키스페이스로 라우팅한다.

- Cassandra cluster: EU에는 `tenant_grocery_eu`, `tenant_retail_eu` 같은 키스페이스가 공유 인스턴스에 분리돼 있다(config_audit_log, org_hierarchy, prompt_templates, tenant_config, TTL 90일). `llm/tts/stt_usage_log`(PK: tenant, bucket % 50, req)도 여기 있다.
- Cassandra cluster: US에는 전용 인스턴스(자체 인프라)를 쓰는 `tenant_corp_us`가 있다.
- TTL 관리: user_sessions 30일, password_reset 24시간, security_events 90일.

사용자는 SSO 계정이고, 테넌트 멤버가 될 수 있으며, 멤버십에는 Cassandra 인스턴스 정보도 들어 있다. 테넌트는 Cassandra 인스턴스를 공유하거나(키스페이스로 격리되는 표준 SaaS 경우) 전용 클러스터를 가질 수 있다. 덕분에 중앙 IAM 하나로 데이터 거주지를 지리적으로 분리할 수 있다. 대형 엔터프라이즈 고객이라면 같은 스크립트로 그 회사 데이터센터에 통째로 배포할 수도 있다.

## LangChain4j와 프롬프트 템플릿 상속 [25:13]

프롬프트 해석은 객체 지향 상속처럼 동작한다.

```text
SYSTEM default
  └ TENANT override
      └ DEPARTMENT override
```

`prompt_templates`는 Cassandra에 있다. PK는 `((owner_type, owner_id), template_code, version_name, language)`이고, is_active 플래그, 버전별 롤아웃, 로케일별 관리를 지원한다.

예로 SMART 목표 검사 기능을 들었다. 리더십 교육에서 쓰는 SMART 기준(명확하고 달성 가능하며 기한이 있는 등)에 따라, AI가 "발표 자료 만들기" 같은 목표가 제대로 정의됐는지 검증하고 "기한이 없다"는 식으로 피드백한다. 배포되는 건 범용 프롬프트지만, 테넌트(고객사)가 자체 규칙으로 덮어쓰고, 부서가 다시 덮어쓸 수 있다. 덮어쓰지 않으면 부모 프롬프트를 그대로 물려받는다.

- 여러 LLM 공급자를 쓴다.
- 반환 타입이 파싱 방식을 결정한다. String이면 원문, record면 JSON으로 파싱한다.
- 새 고객이나 맞춤 프롬프트는 풀 리퀘스트가 아니라 DB 쓰기다. 데모 환경을 만들 때도 레코드만 쓰면 된다.

## 모델 라우팅: 하나의 코드베이스, 세 가지 모드 [27:18]

| 모드 | 위치 | 대상 | 상태 |
|---|---|---|---|
| Cloud LLM | OpenAI / Anthropic API | 표준 테넌트 | Production |
| GPU Spot | AWS, 자체 관리 | 비용 최적화 | Production |
| On-premise | 고객 소유 GPU | 데이터 주권 | Config-ready |

- 세 모드 모두 같은 `@AiService` 인터페이스를 쓴다.
- Ollama로 Mistral:7B, Llama3, granite-4-small, gpt-oss:20b를 검증했다. 같은 Java 코드, 다른 설정이다.
- "직원 데이터는 사내에 남아야 한다"는 요구는 코드가 아니라 설정 변경이다. LangChain4j 덕분에 모델 전환이 몇 분짜리 설정 작업이 됐다.
- 스팟(또는 자체) GPU로 비용을 줄인다.

저비용 GPU도 운영하고 있어서, 사용자가 기다리지 않는 백그라운드 하우스키핑 LLM 작업은 저렴한 자체 호스팅 모델로 보낸다. 데이터가 사내를 떠나면 안 된다는 고객은 고성능 하드웨어를 마련해야 하지만, 키노트에서 소개된 NVIDIA 모델 같은 것을 배포해 설정만 바꾸면 된다. AWS 스팟 인스턴스도 아직 충분히 활용하지 못하고 있다고 했다. 가격을 걸어 두고 가격이 충분히 낮아지면 인스턴스가 떠서 AI 작업을 처리하는 방식이다. 모든 일이 즉시 처리될 필요는 없다.

Wald는 "AI도 밤에는 자야 한다"고 표현했다. 낮 동안 쌓인 지식을 밤에 정리하고 충돌을 해소해야 한다. 신중하게 설계하지 않으면 멀티 에이전트 시스템은 지식이 서로 어긋나기(diverge) 때문이다. 사람의 뇌처럼 에이전트도 쉬면서 정리해야 하며, 이를 다룬 학술 논문도 있다고 했다. 이런 하우스키핑 작업은 저렴한 인스턴스에서 돌리면 된다.

## 멀티테넌시: 기본이 강한 격리 [29:24]

- TenantId는 항상 강제된다.
- `AbstractRoutingDataSource`로 JWT에서 동적 라우팅하며, Core Spring에서 명시적으로 와이어링한다.
- Cassandra는 엔터프라이즈 테넌트마다 키스페이스 하나로 물리적 경계를 만든다.
- `org_hierarchy`가 프롬프트 해석과 부서 설정을 주도한다.
- `tenant_config`는 `entity_id` 범위로 부서 단위 재정의를 지원한다.
- PKI: 테넌트별 인증 기관, 필요한 곳에는 mTLS.
- 데이터 거주지는 인프라 계층에서 강제한다.

여기에 테넌트별 암호화 키 저장소를 두어, Spring 스택에서 DB에 쓰고 읽을 때 민감 데이터를 테넌트 키로 암호화한다. 실수로 다른 테넌트의 데이터를 손에 넣어도 키가 없으면 아무것도 할 수 없다. 과하다고 보는 사람도 있겠지만, 컨설팅 팀이 상대하는 대기업들은 인사 데이터의 보안과 안전에 매우 민감하다.

## 멀티 LLM 전략: 비용 196배 차이 [30:28]

![Cost benchmark for checking SMART Criteria in Task Formulation](../slides/34_BeWOPypQ2CY/31m05s.jpg)

이 차트는 물리학 석사를 막 마친 팀원(석사 논문 주제는 양자 컴퓨터 캘리브레이션)이 만든 내부 연구 결과다. Wald는 오랜만에 LaTeX로 쓴 PDF와 에러 바가 있는 차트를 봤다며, 소프트웨어 엔지니어는 보통 안 하는 일이라 다른 분야 사람과 함께 일하는 의미가 크다고 했다.

차트 조건은 다음과 같다.

- 과제: 업무 정의문의 SMART 기준 검사(앞서 설명한 기능)
- 모델당 독립 API 호출 12회(N=12), 프롬프트 캐싱 없음
- 콜드 캐시: 서버 측 캐싱을 막으려고 매번 새 에이전트 인스턴스를 사용. 독립 호출자 기준 최악의 호출당 비용
- 바이올린 플롯(전체 비용 분포, 중앙값과 극값 표시), y축은 호출당 비용(USD 센트, 로그 스케일)
- 2026년 3월 기준, SkillsPilot 내부 평가

x축은 저렴한 모델부터 비싼 모델 순이다. Mistral Small 3.2(24B), Ministral 3(14B), DeepSeek V3.2(685B-A37B), Mistral Large 3(675B-A41B), Cerebras Qwen 3(235B-A22B), Mistral Medium 3.1, GPT-5 Nano, GPT-5 Mini, Haiku 4.5, GPT-4.1, GPT-5.2, GPT-5.4, Sonnet 4.6, Opus 4.6. 가장 싼 Mistral Small 3.2와 가장 비싼 Opus 4.6의 차이는 **196배**다.

GPT-5 Nano는 에러 바(분포)가 넓었다. 추론 비용뿐 아니라 답의 정확성에서도 변동이 컸다는 뜻이다. 청중이 "가장 작은 Mistral이 정확하기도 했냐"고 묻자, Wald는 Mistral이 정확하면서도 가장 저렴한 아주 좋은 선택이었다고 답했다. Qwen 같은 모델을 빠른 추론 하드웨어에서 호스팅하는 Cerebras도 좋은 경험이었다고 했다(미국에서 서비스하는지는 확실하지 않다고 덧붙였다).

핵심 교훈은 과제를 제대로 해내는 가장 작은 모델을 고르되 너무 작게 가지는 말라는 것이다. 파라미터가 너무 큰 모델에 과제를 주면 성급하게 과하게 처리하거나 말이 많아져 본론에 이르지 못하기도 한다. "모든 걸 Opus 4.6에 던지지 말라." 특히 Anthropic이 지난주 추가 요금 없이 컨텍스트 윈도를 100만 토큰으로 열었고, GPT는 이미 그만큼 지원하지만 약 20만 토큰을 넘으면 추가 요금을 받는다. 컨텍스트가 커지면 비용이 매우 커질 수 있다.

### 비용 최적화: 인프라 절감 [34:45]

| 수단 | 메커니즘 | 효과 |
|---|---|---|
| Semantic caching | LLM 호출 전 벡터 유사도 확인 | 반복 호출 제거 |
| Model routing | 같은 과제에서 40배의 비용 범위 | 과제에 맞는 모델 |
| Spot instances | AWS 스팟 GPU + 폴백 | 온디맨드 대비 약 70% 절감 |

슬라이드에는 "gpt-4.1-nano 호출당 약 $0.001 vs gpt-5 호출당 약 $0.040, 구조화된 출력은 비슷하다. 우리는 기본으로 더 싼 쪽을 쓴다"는 메모도 있다. 시간에 민감하지 않은 작은 작업에는 자체 호스팅 GPU를 쓴다.

## 민감 데이터: 아키텍처로서의 개인정보 보호 [35:47]

- **Consent-first**: 옵트인 없이는 AI 처리가 없다. 동의는 감사 로그에 남는다.
- **Java로 타입이 지정된 PII 제거 파이프라인**: 단계 하나가 빠지면 컴파일 에러다.
- **처음부터 Passkey / WebAuthn(FIDO2)**: 피싱 저항성이 아키텍처 수준이다.
- **설계부터 감사**: 모든 AI 추론과 접근 기록이 불변이고 테넌트 범위다.
- **EU 데이터 거주지를 인프라 계층에서 강제**: 설정 토글이 아니다.
- 식료품 유통 고객의 경우 직원 데이터가 EU를 떠나지 않고, 독일조차 떠나지 않는다.

이런 사고방식은 지금의 유럽 분위기에서 나온다. 시행 중인 EU AI Act는 예를 들어 직장 내 감정 분석을 금지하며, 올여름부터 적용된다. 과징금이 크기 때문에 매우 조심해야 한다.

## 실패 사례: 인프라가 아니라 AI의 행동 [35:47]

| 모델 | 실패 |
|---|---|
| GPT-5 Nano | 스키마 혼동. 데이터 대신 JSON 스키마 자체를 반환했다. |
| Ministral 3 (14B) | 자기모순. 같은 실행에서 같은 기준을 "충족"과 "미충족(gaps)" 양쪽에 넣었다. |

GPT-5 Nano가 돌려준 응답은 다음과 같았다.

```json
"score": {
  "type": "integer",
  "description": "Anzahl der erfuellten Prinzipien"
}
```

답 대신 스키마를 되돌려 줬고, 테스트에서 여러 번 실패했다. 또 JSON 스키마를 엄격히 따르라는 규칙이 있었는데도 레이블을 독일어로 번역해 버리기도 했다. 작은 모델은 일관되게 논증하지 못해, 같은 입력에 모순된 출력을 낸다. 반대로 Wald는 작은 모델이 온도 설정에서 더 일관되고 비슷한 출력을 내는 경향이 있고, 큰 모델은 결과 변동이 더 크기도 하다고 말했다.

슬라이드의 교훈은 다음과 같다.

- Java의 타입이 지정된 `@AiService`에서는 형식이 틀리면 경계에서 파싱 예외가 난다. 하류가 아니다.
- 196배 비용 범위가 있으니 더 싼 모델을 쓰게 될 것이고, 싼 모델은 더 창의적으로 실패한다.
- 계약을 강제하는 시스템을 만들지 않는 한 출력이 계약에 맞는다고 확신할 수 없다.
- 임베딩 모델은 첫날부터 버전 관리하라. 나중에 소급해 붙였는데 매우 고통스러웠다. MLOps 파이프라인도 처음부터 갖춰야 한다. 그렇지 않으면 일이 금세 감당할 수 없게 커진다.

## 배포: 하나의 아티팩트, 어느 환경이든 [37:56]

- 단일(fat) JAR: 노트북 → CI → 스테이징 → 프로덕션까지 같은 아티팩트.
- Docker + Kubernetes: 표준 JVM 컨테이너, 특별한 런타임 없음. 모든 라이브러리와 의존성을 포함한 순수 바닐라 Java.
- GraalVM Native Image: 검토 중이지만 우선순위는 아니다. Java 25로 충분히 빨라졌다. 사람이 AI의 답을 읽고 생각하는 시간이 AI보다 훨씬 길어서, 지금은 모든 게 "사용자 속도"로 돈다.
- 온프렘: JAR + JVM + 설정. 고객과의 대화 주제는 우리 의존성이 아니라 그들의 하드웨어다.
- "직원 데이터가 건물을 떠날 수 없다"면 코드베이스가 아니라 설정을 바꾼다.

## 프런트엔드: 왜 전부 Java인가 [39:02]

webforJ를 고른 이유 하나는 Wald의 월급을 주는 회사 제품이라서라고 솔직히 말했다. 하지만 아키텍처에도 잘 맞았다.

- AI 응답의 Java record를 DTO 변환 없이 UI에서 그대로 쓴다. 엔티티 레코드가 UI 필드에 Java 수준에서 바로 바인딩되므로 추가 코드가 필요 없다.
- IntelliJ에서 필드 이름을 리팩터링하면 AI 서비스, REST, UI까지 컴파일 타임에 전파된다.
- 개발자 한 명이 기능 하나를 Cassandra → AI → Spring → webforJ까지 끝에서 끝까지 맡는다.
- 작은 팀에게는 생산성과 효율의 승수이지, 종교적 논쟁이 아니다.

슬라이드에는 부서의 하위 조직 구조를 편집하는 조직 계층(Organization Hierarchy) 화면이 예시로 나왔다.

webforJ 소개 슬라이드의 내용은 다음과 같다.

- JavaScript, HTML, CSS가 없다. 팀은 이미 Java를 안다.
- Core Spring이나 Spring Boot와 함께 동작한다. SkillsPilot은 Core Spring을 쓰고, webforJ는 Boot 예제를 제공한다.
- 30개 이상의 컴포넌트, `@Route` SPA 내비게이션, `@Autowired` DI.
- BASIS International은 40년간 지속 운영했고 분기별로 릴리스한다.

### Flutter: 같은 백엔드, 새 화면 [40:05]

Flutter는 두 번째 UI 프레임워크다(Teams, WhatsApp 등을 포함하면 세 번째).

- Android: Google Play 스토어에 있고, 클로즈드 베타 사용자가 쓰고 있다. 테넌트 설정이 필요하므로 폐쇄 배포 그룹으로 운영한다.
- iOS: Flutter가 같은 코드베이스로 iOS도 잘 지원한다.
- Dart: 강한 타입과 익숙한 OO 덕분에 Java 개발자의 인지적 도약이 짧다.
- 백엔드 변경 없음: 같은 Core Spring, LangChain4j, Cassandra, JWT 인증.
- 폰 앱은 잘 된다. 차량 플랫폼부터가 흥미롭고, 솔직해져야 하는 부분이다.

### From Cassandra to CarPlay [41:09]

- 현장 서비스 용도: 운전 중 체크인, 음성 우선 팀 상황 파악, 핸즈프리 준비.
- 같은 LangChain4j, Core Spring, Cassandra로 백엔드 변경은 0이다.
- Android Auto: 테스트 중(도입부 영상).
- CarPlay: 테스트 중. iOS 차량 통합은 엉망이다. Java 탓은 아니다.

CarPlay가 없었다면 Apple 스토어에 올릴 수 있었지만, CarPlay를 지원하려면 운전자 안전 때문인지 지나치게 복잡한 인증 요건을 맞춰야 했다. 폐쇄 개발 환경에서는 동작하지만 iOS 스토어에 내놓기는 바라는 것보다 훨씬 어렵다. 교훈은 이런 플랫폼을 거치면 속도를 플랫폼이 통제한다는 것이다. 슬라이드에는 고백도 적혀 있다. "사람들은 (아직) 차에서 AI를 부를 준비가 안 됐다. 우리는 그들이 준비되면 준비돼 있다."

## 교훈 [41:09]

### 긍정적으로 놀란 점

- 가상 스레드는 거의 김빠질 정도였다. 켜면 끝이다.
- 공급자 추상화: LLM 전환은 분 단위의 설정 변경이다.
- 타입 시스템이 테넌트 데이터를 오염시키기 전에 행동 회귀를 잡았다. 앞서 본 잘못된 응답도 JSON을 파싱하는 순간 바로 걸렸다. 하류 어딘가에서 파싱이 깨져 끝없이 디버깅할 일이 없었다. Spring AI나 LangChain4j 같은 라이브러리를 쓸 강력한 이유다.
- Cassandra TTL: 18개월간 정리 작업 0, 유지보수 시간대 0.
- Core Spring의 장황함은 멀티테넌시에서 보상받았다. 프로덕션에 마법이 없다.

### 다시 한다면 다르게 할 점 [42:12]

- **너무 이른 시점에 너무 많은 LLM 공급자**: 푼돈 아끼다 큰돈 잃는 격이었다. 초기에는 비용 연구에 너무 많은 시간을 쓰지 말고, 통합하고 실패 모드를 익힌 뒤 확장하라. 다만 성장하면 196배 차이가 의미가 커진다는 점은 알고 있어야 한다.
- **임베딩 모델 버전 관리와 LLM 레지스트리를 첫날부터**: 나중에 붙이지 말고 API처럼 버전을 관리하라.
- **모델 레지스트리**: 프로덕션에서 쓴 모델을 시간에 따라 추적하라(더 넓게는 첫날부터 MLOps). 드리프트 감지도 바로 구현하는 게 좋다. 팬데믹, 코로나 이후, 전쟁처럼 환경이 바뀌면 모델이 틀린 가정 위에서 동작할 수 있다. 사용자 행동이나 입력이 바뀌면 AI 출력도 달라진다. 새 시스템에서 잘 돌았다고 1년 뒤에도 같다는 보장은 없으니 입력·출력 통계를 추적해 결과 드리프트를 감지하라.
- **CarPlay를 과소평가했다**: 게이트가 있는 플랫폼에서는 그들의 일정과 규칙이 곧 우리의 일정과 제약이다.

### 소크라테스를 기억하는가: 지금 팀을 잠 못 들게 하는 것들 [44:17]

![Remember Socrates? What keeps us busy right now](../slides/34_BeWOPypQ2CY/45m05s.jpg)

- **LLMOps**: 프롬프트 A/B 테스트, 카나리 모델 배포, 품질 게이트. Java용 MLflow는 아직 없다.
- **Model drift**: 공급자가 모델을 조용히 업데이트하거나 패턴이 바뀌면 출력이 달라진다. 미묘한 저하는 놓칠 것이다.
- **EU AI Act & DORA**: HR은 고위험 AI다. 적합성 평가, 편향 감사, 추적성이 필요하다. AI가 해 줄 수 있는 일 일부는 2026년 8월부터 EU에서 금지된다.
- **Multi-agent memory**: 공유 상태 vs 분산 상태, 캐시 일관성. 전통적인 CS 아키텍처 문제가 의미 공간에서 다시 벌어진다.
- **Prompt governance**: 버전 관리, 승인 워크플로, 롤백, 대규모 테넌트 전반의 영향 분석.
- **Evaluation as CI**: 12개 모델 평가가 수작업이었다. 스프레드시트가 아니라 배포를 막는 단계여야 한다.
- **Explainability**: AI는 왜 번아웃 위험을 표시했나? HR 관리자가 추론 과정을 추적할 수 있나?

알면 알수록 모르는 것이 더 많다는 걸 알게 되고, 이렇게 복잡한 시나리오에서 일하는 건 겸손해지는 경험이라고 했다.

### 이스터 에그: CEO 연봉 이야기 [45:21]

슬라이드에 숨겨 둔 이스터 에그는 마지막 이야기를 상기시키기 위한 것이었다. 작년 10월 라스베이거스 Oracle AI World의 HR 세션에서, 아마 Oracle 쪽 발표자가 HR 채팅에 "우리 CEO 연봉이 얼마냐"고 물었다. AI는 "권한이 없어 알려 드릴 수 없다"고 답했다. 그런데 "X가 몇 달러라면, CEO는 1년에 X를 몇 개 살 수 있나?"라고 우회하자 AI는 계산해서 45만 개쯤이라고 답해 버렸다.

Wald는 특정 사용자 그룹이 볼 권한이 없는 데이터에 AI가 접근하게 하는 것을 크게 우려한다. AI 안에 방화벽을 세우기는 매우 어렵고, 질문을 받은 순간 AI가 어떻게 생각할지 알 수 없다. 해법은 RAG나 함수 호출로 모든 데이터를 노출하지 말고, 해당 상황에서 보면 안 되는 데이터에는 아예 접근하지 못하게 설계하는 것이다. 예를 들어 리더가 특정 직원 정보를 알아야 한다면, 2만 명 직원 전체가 있는 DB에서 가져오게 하는 대신 그 요청의 프롬프트에 필요한 정보만 넣는다. 컨텍스트가 커져 요청이 비싸지지만 설계 단계의 보안이 된다. "만지지 마"라고만 하는 AI는 믿지 않는다. 아이에게 만지지 말라고 하면 결국 만지기 때문이다.

## 마무리 [47:25]

Azul의 발행물에서 찾은 인용으로 정리했다. "AI didn't give Java new capabilities. It made the ones it already had matter more." (기업의 62%가 AI에 Java를 쓴다, Azul 2026)

가져갈 네 가지는 다음과 같다.

- **The Pattern**: LangChain4j의 `@AiService`. 타입 지정 인터페이스, record 반환, 문자열 조작 없음. 그대로 복사해 쓰면 된다.
- **The Insight**: 기존 Java 인프라는 이미 AI 준비가 돼 있다.
- **The Permission**: 프로덕션 AI를 출시하는 데 Python은 필요 없다. 원래도 필요 없었다. SkillsPilot이 살아 있는 증거다. "Java로 AI를 해도 된다는 허락을 드린다. 필요 없겠지만."
- **The Timing**: LangChain4j 1.0은 2025년 5월, Spring AI 1.0은 며칠 뒤에 나왔다. 둘 다 좋은 선택이다.

SkillsPilot(skillspilot.io)은 클로즈드 베타이며 원격·하이브리드 팀을 관리한다면 webforJ 부스에서 이야기하자고 했다. 동의하지 않는 점이 있으면 꼭 듣고 싶다고도 덧붙였다. 다음 날 같은 방에서 Swing, Eclipse RCP, Oracle Forms 같은 레거시 Java UI를 JavaScript 없이 현대화하는 세션("Escape the Multi-Stack Trap: Modernizing Java UIs Without JavaScript", LRN1463)을 진행한다고 안내하며 마쳤다. 별도 Q&A 시간은 없었다.

## 정리

- 프로덕션 AI는 대부분 HTTP 위의 오케스트레이션이다. 모델 학습이 아니라면 타입 안전성, 가상 스레드, 단일 JAR 배포 같은 Java의 기존 강점이 그대로 경쟁력이 된다.
- LangChain4j `@AiService` + record 반환 + `@StructuredOutput` 패턴을 쓰면 LLM의 잘못된 출력이 경계에서 파싱 예외로 걸린다. 싼 모델일수록 더 창의적으로 실패하므로 이 안전망이 중요하다.
- 프롬프트는 코드가 아니라 데이터로 관리한다. 시스템 → 테넌트 → 부서 상속 구조로 두면 고객 맞춤이 PR이 아니라 DB 쓰기가 된다.
- 멀티테넌트 격리는 WHERE 절이 아니라 키스페이스, 테넌트별 암호화 키, 인프라 계층 데이터 거주지로 구조적으로 보장한다. Cassandra의 버킷팅과 TTL로 정리 작업 없는 운영이 가능하다.
- 같은 과제에서 모델 간 비용이 196배까지 차이 난다. 과제를 해내는 가장 작은 모델을 고르고, 시맨틱 캐싱, 모델 라우팅, 스팟 GPU로 비용을 줄인다. 다만 초기에 너무 많은 공급자를 비교하느라 시간을 쓰지는 말 것.
- 임베딩·모델 버전 관리, 모델 레지스트리, 드리프트 감지, 평가 자동화(Evaluation as CI)는 첫날부터 준비한다. 권한 밖 데이터는 AI에게 "만지지 마"라고 하지 말고 아예 접근할 수 없게 설계한다.
