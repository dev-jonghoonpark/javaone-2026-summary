---
index: 12
id: MMIPCyXZDAk
title: "How To Write Great Java Apps With LLMs and Agents"
title_ko: "LLM과 에이전트로 훌륭한 Java 앱 작성하기"
speakers: ["Adam Bien"]
type: talk
category: ai
tags: ["LLM", "Coding Agents", "Claude Code", "Kiro", "Spec-Driven Development", "BCE", "MicroProfile", "Jakarta EE", "Java 25"]
tldr: "Java의 공개 표준(JAX-RS, JSON-P, MicroProfile 등)은 이미 LLM이 학습했으므로, 표준 API와 BCE 구조, 짧은 skill 규칙만으로도 아주 짧은 프롬프트로 고품질 Java 코드를 생성하고 추론 비용도 줄일 수 있다는 라이브 코딩 세션."
---

## 한눈에 보기
Adam Bien은 지난해 JavaOne에서 보여 준 "표준 기반의 단순한 Java 애플리케이션"을 이번에는 LLM과 에이전트로 만들어 본다. 그의 주장은 JSR, JEP, Jakarta EE, MicroProfile 같은 Java 명세가 수십 년간 공개되어 있었고 RFC 2119식의 정확한 언어로 쓰였기 때문에 LLM이 이를 이미 깊이 알고 있다는 것이다. 그래서 프레임워크 대신 표준 API만 쓰게 하고 Boundary-Control-Entity(BCE) 구조를 쓰면 "create coffee bc" 같은 세 단어 프롬프트로도 일관된 코드가 나온다. Claude Code, Mistral Vibe(Devstral), Kiro를 동시에 돌려도 거의 같은 코드가 나오고, 소스 코드는 사람과 기계가 함께 읽는 유지보수 수단으로 계속 중요하다는 것이 결론이다.

## 주요 내용
### 왜 여전히 소스 코드인가 [04:14]
- Tencent 연구에서 Java는 오류 없이 푼 문제 비율 78.7%로, JavaScript(59%)와 Python(약 60%)보다 높았다
- 소스 코드를 신경 쓰지 않는 바이브 코딩을 끝까지 밀면 바이트코드를 바로 생성하면 된다는 만우절 농담으로 문제 제기
- 20년 전 MDA(PIM/PSM)와 오프쇼어 프로젝트 경험: 결국 의사 언어나 UML보다 간단한 Java 코드가 가장 좋은 명세였다
- 비구조화된 프롬프트는 20년 뒤 유지보수 관점에서 getter/setter Javadoc보다 나쁠 수 있다. 비즈니스 정보와 제약을 코드에 최대한 담고 프롬프트는 짧게 가져가자는 것이 핵심

### 비결: 지루하지만 크롤 가능한 표준 [08:27]
- JSR과 명세 문서는 20년간 인터넷에 공개되어 LLM 학습 데이터가 되었다
- JAX-RS 등은 RFC 2119(MUST, MUST NOT, SHOULD)를 써서 LLM이 이해하기 좋은 정밀한 언어로 되어 있다
- Open Liberty, Helidon, Quarkus 모두 같은 JAX-RS API를 가리키므로 LLM이 헷갈릴 여지가 없다. JDBC 드라이버도 마찬가지
- "API만 쓰고 Quarkus, Micronaut의 존재는 잊어라"고 지시하면 환각이 줄고, 표준은 느리게 변하고 하위 호환되어 버전이나 cutoff도 큰 문제가 아니다
- LLM이 이미 `@Path`, `@GET` 등을 알기 때문에 프롬프트가 짧아지고 추론 비용이 준다

### Claude Code 라이브 코딩: BC 생성 [12:47]
- Quarkus + MicroProfile 브라운필드 프로젝트(health check만 있는 상태)에서 Claude Code 시작
- 자체 skill(microprofile-server)은 Stack Overflow식 습관을 막는 "하지 말 것" 목록: 불필요한 Javadoc, `Impl` 이름, 과도한 단위 테스트 금지. 짧을수록 비용이 절약되어 계속 줄여 간다
- "create coffee bc" 프롬프트로 `coffees` 패키지에 boundary(`CoffeesResource`), control, entity(record)가 생성됨. 커피 머신 사진을 주고 속성을 추출하게 하기도 함
- JSON-P로 `toJSON` 구현, MicroProfile REST Client 테스트, 컴포넌트 설명을 담은 `package-info.java` 생성
- speakers, sessions BC도 한 문장으로 생성. 세션을 mutable로 만들자 "Java record로" 수정 요청. 영속성은 PoC라 메모리에 유지

### 여러 에이전트와 Spec-Driven Development [26:47]
- Mistral Vibe(Devstral, 로컬 실행 가능)로 같은 폴더에서 registration BC를 만들자 기존 코드에서 패턴을 배워 거의 같은 코드 생성
- 좋은 코드는 LLM 간에 이식 가능하다. 독일 기업들은 추론 비용(하루 수백~수천 달러)에 민감해 모델을 갈아탈 가능성이 높다
- Kiro로 attendee BC를 spec-driven 방식으로: spec(user story) 검토, design 검토 후 코드 생성. PM/PO와 소통하기 좋고 markdown으로 GitHub/Jira에 저장 가능하지만 단순 컴포넌트에는 오버헤드
- 에이전트 간 교차 리뷰는 하지 않는다. 비결정적이므로 결정적인 것은 좋은 테스트와 그 테스트의 리뷰뿐

### Java 25 스크립트와 skill 다듬기 [36:26]
- curl 대신 Java 25 단일 파일 스크립트(shebang, `HttpClient`)로 health check 작성. 보안 검토가 쉽고 반복 실행 가능
- 생성된 스크립트에 timeout이 없어 지적. skill에는 구체적 방법이 아니라 "timeout을 고려하라" 수준으로 적는다
- solarized 색상 enum을 정의한 ZCL 스킬로 컬러 로깅 추가

### 대규모 프로젝트, 다이어그램, 레거시 [42:45]
- "speaker should have relation to sessions"처럼 짧은 지시에도 에이전트가 해당 BC 폴더만 바로 찾아간다
- 기능 단위 구조(BC) 덕분에 LLM이 한 폴더만 읽으면 되어 대규모 프로젝트에서도 빠르고 정확하며 저렴하다. 기술 계층 구조라면 전체를 읽어 큰 프롬프트를 보내야 한다
- README에 Mermaid로 BC 개요 다이어그램 생성
- 레거시(GlassFish, Java EE 6) 마이그레이션은 새 skill을 로드하고 plan 모드에서 질문을 먼저 많이 던진 뒤 작은 단위로 반복. 빅뱅 금지. "session"을 인증 세션으로 오해하는 등의 함정 주의
- 20개 에이전트를 띄우는 방식은 토큰을 엄청 태운다. LLM이 잘못 행동하면 skill을 업데이트하는 루프로 운영

### 비용 절감과 이식성 [48:07]
- Opus 4.6과 Mistral 모두 BCE와 표준이 탐색 비용을 줄여 50~60% 추론 비용 절감이 가능하다고 답변(80%는 다소 높게 봄)
- 프런트엔드에서도 웹 표준 기반 Web Components로 같은 경험
- 실제 프로젝트에서는 GitHub issue가 프롬프트이고, 파이프라인에서 시스템 테스트가 돈다
- Quarkus에서 Helidon으로 옮길 때 바뀌는 것은 `pom.xml`과 application properties뿐(Prague JUG에서 실제로 시연)
- AI rails skill은 약 150줄: 클래스명에 Service/Manager 금지, 단위 테스트 3개 이하, 테스트 메서드명 `test`/`should` 접두사 금지, 코드를 되풀이하는 Javadoc 금지, 커스텀 예외는 꼭 필요할 때만

## 인상적인 포인트
- "create coffee bc" 같은 세 단어 프롬프트로 지난해 직접 작성한 코드와 거의 같은 결과가 나왔다는 점
- Claude Code, Mistral Vibe, Kiro 세 에이전트가 같은 코드베이스에서 거의 동일한 코드를 생성: 좋은 코드는 LLM 사이에서 이식 가능하다
- LLM을 신뢰하느냐는 질문에 "No"라고 답하며, 코드가 너무 잘 나와서 생성 후 리뷰하는 규율을 지키는 것이 오히려 어렵다고 지적
- 단위 테스트를 3개로 제한하는 이유: 생성물이 적을수록 리뷰할 양이 줄고, 짧은 프롬프트로 반복하는 편이 낫다

## 실무 적용 포인트
- 에이전트에게 프레임워크 고유 API 대신 Jakarta EE/MicroProfile 표준 API만 쓰도록 지시하면 환각이 줄고 이식성이 높아진다
- 기술 계층이 아닌 기능(BC) 단위 패키지 구조를 쓰면 에이전트의 탐색 범위가 좁아져 토큰 비용과 오류가 줄어든다
- skill이나 rules 파일은 "하지 말 것" 위주로 짧게 유지하고, 에이전트가 잘못할 때마다 갱신한다
- 셸 스크립트 대신 Java 25 단일 파일 스크립트를 쓰면 검토와 재사용이 쉽다
