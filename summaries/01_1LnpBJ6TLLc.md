---
index: 1
id: 1LnpBJ6TLLc
title: "Building and Securing MCP Servers for Java Developers"
title_ko: "Java 개발자를 위한 MCP 서버 구축과 보안"
speakers: ["Dan Vega (Broadcom)"]
type: talk
category: ai
tags: ["MCP", "Spring AI", "Tool Calling", "MCP Inspector", "OAuth", "Context Window"]
tldr: "LLM의 한계를 tool calling으로 보완하고, 이를 재사용 가능한 MCP 서버로 묶어 Spring AI로 만들고 Inspector로 검증하는 과정을 실습으로 보여준 세션."
---

## 한눈에 보기
Spring 개발자 애드보킷 Dan Vega가 AI 기술 홍수에 압도된 개발자들에게 "모든 걸 한꺼번에 배울 필요는 없다"며, 모델 → 컨텍스트/메모리 → 도구/액션 → 에이전트로 쌓아 올리는 학습 스택을 제시한다. 그중 도구 계층, 특히 MCP(Model Context Protocol)에 집중해 LLM의 한계(환각, 오래된 데이터, 컨텍스트 윈도우)를 tool calling으로 보완하는 원리, 도구를 앱마다 중복 정의하는 문제를 MCP가 어떻게 해결하는지 설명한다. 이어 MCP의 primitive(tools, resources, prompts)와 transport, OAuth 기반 보안을 다루고, start.spring.io에서 Spring AI MCP 서버를 만들어 MCP Inspector와 ChatGPT/Claude 커넥터로 실행해 보는 데모로 마무리한다.

## 주요 내용
### AI 피로감과 개발자용 AI 스택 [00:04]
- 소셜 미디어가 매주 새로 배워야 할 키워드(LLM, evals, vibe coding, Claude Code, structured output 등)를 쏟아내는 상황을 "therapy session"이라 부르며 공감대 형성
- resume-driven development, social media-driven development 경계. Claude Code 5개 병렬 실행 같은 고급 사용법을 처음부터 따라 하지 말 것
- 스택: Models → Context & Memory(CLAUDE.md/AGENTS.md, 프롬프트, RAG, vector DB) → Tools & Actions → Agents/Workflows → Application. 아래 계층부터 차근차근 쌓기를 권장
- MCP는 2024년 11월 Anthropic이 공개했고 이후 Linux Foundation에 기증됨. 특정 모델 전용이 아닌 범용 프로토콜

### LLM의 한계와 보완 단계 [06:18]
- LLM은 "super smart intern": 빠르지만 자신 있게 틀린다(존재하지 않는 API, 가짜 인용 등)
- 한계 목록: 환각, stale data, 편향, 도메인 지식 부족, 컨텍스트 윈도우 잘림, 비결정성, 프라이버시/PII, 토큰 비용, 다단계 추론 오류
- 보완 순서: prompt guarding(예: Acme Bank 챗봇은 은행 질문만) → prompt stuffing(짧은 문서 직접 삽입) → RAG(대용량 문서 청크를 vector DB에서 검색) → tools → 이를 MCP 서버로 패키징

### Tool calling의 동작 원리 [11:31]
- 도구의 두 용도: 정보 검색(날짜, 날씨, 주가)과 액션 수행(이메일 발송, DB 레코드 생성)
- 모델 자체는 stateless라 오늘 날짜도 모른다. ChatGPT 같은 "제품"이 도구를 붙여 답하는 것이므로 제품과 모델을 구분해야 함
- Spring AI에서는 `@Tool` 어노테이션과 description만으로 정의. 이름·설명·스키마가 tool definition으로 LLM에 전달되고, 어떤 도구를 부를지는 모델이 결정
- 모델이 도구 호출을 요청하면 애플리케이션이 Java 메서드를 실행해 결과를 컨텍스트로 돌려주는 흐름

### 토큰, 가격, 컨텍스트 윈도우 [14:37]
- 토큰은 LLM의 화폐. 1토큰은 약 3/4 단어. 예시로 입력 100만 토큰당 $1.75, 출력 $14 vs Gemini 2.5 Flash Lite는 $0.10/$0.40
- 컨텍스트 윈도우에는 system/user/assistant 메시지와 도구 정의까지 모두 들어간다. context rot으로 중간 이후 성능이 떨어져 Claude Code 같은 도구가 auto compact 수행
- 도구의 숨은 비용: 도구가 많으면 토큰 소모, 비슷한 description끼리 선택 정확도 저하, `/context`로 보면 MCP 도구만으로 25~30%를 쓰기도 함. 또 도구는 앱 간 재사용 불가

### MCP의 구성 요소 [19:53]
- MCP 없이는 앱마다 도구 재구현, 유지보수 부담, provider lock-in. MCP 서버는 한 번 만들면 프로토콜을 지원하는 모든 클라이언트가 사용, 언어·모델 무관
- "APIs are for systems, MCPs are for LLMs": 기존 REST API를 그대로 노출하면 불필요한 데이터와 토큰이 새므로, 새 MCP 서버에서 필요한 정보만 점진적으로 노출할 것을 권장
- Spring 팀이 공식 MCP Java SDK를 기증. 순수 Java SDK와 Spring AI 통합 모두 제공
- Primitive 3종: tools(모델 주도), resources(애플리케이션 주도, 예: DB 스키마를 리소스로 제공), prompts(사용자 주도, 재사용 가능한 프롬프트 템플릿)
- Transport: 로컬은 STDIO, 원격은 Streamable HTTP. SSE는 문제가 많아 대체됨

### 보안 [29:22]
- 인가가 있어야 내부 문서 접근, 계정별 동작, 서드파티(OAuth, Salesforce, GitHub) 연동이 가능. "인가 없는 MCP 서버는 sandbox toy"
- 초기 공개 MCP 서버들의 보안 사고 사례(GitHub MCP를 통한 비공개 저장소 노출) 언급
- 스펙에서 자주 바뀌는 부분이 보안. OAuth 흐름: 클라이언트가 authorization server에서 토큰을 받아 요청에 실어 보냄. Daniel Garnier-Moiroux의 Spring AI 블로그 글 참고 권장

### Spring으로 MCP 서버 만들기와 테스트 [32:32]
- start.spring.io에서 Web + Model Context Protocol Server 의존성 선택. 클라이언트도 만들 수 있음
- `@McpTool`, `@McpPrompt`, `@McpResource` 어노테이션과 description. 일반 Java 코드이므로 Spring Boot 테스트로 단위 테스트 가능
- 검증 단계: 클라이언트에 붙이기 전에 MCP Inspector(`npx @modelcontextprotocol/inspector`)로 transport·URL 지정 후 도구 목록과 실행 결과, 인증까지 확인
- 배포는 그냥 jar. Java 앱을 배포하던 곳 어디든 가능

### 라이브 데모: Dan Vega as a Service [36:42]
- LLM에 "Dan Vega의 최근 YouTube 영상 5개"를 물으면 웹 검색 후 틀린 답을 줌 → 이를 MCP 서버로 해결
- `application.yml`에 서버 이름/버전, streamable HTTP(stateless), 포트 8081 설정. `Video` record와 `@Component VideoTools`에 `@McpTool` 메서드 정의
- Inspector로 `localhost:8081/mcp` 접속해 `get recent videos` 실행 확인. `@McpToolParam`으로 max 파라미터 추가를 시도했으나 데모 중 반영 실패
- `@McpResource`로 파일 기반 팟캐스트 리소스 노출. 공개 서버 `mcp.danvega.dev/mcp`를 ChatGPT/Claude 커넥터로 연결해 도구 호출로 즉시 정답을 받는 장면 시연

## 인상적인 포인트
- "Context is king": LLM에서는 콘텐츠보다 컨텍스트 제공이 핵심
- "APIs are for systems, MCPs are for LLMs": 기존 API 재사용보다 LLM용으로 최소한의 정보만 새로 설계하라는 주장
- MCP 서버와 도구를 많이 붙이면 메시지를 입력하기도 전에 컨텍스트의 25~30%를 소모할 수 있다는 경고
- "Without authorization, MCP servers are sandbox toys. With it, they become enterprise-ready tools."

## 실무 적용 포인트
- 도구 description을 신중하게 작성하고 등록 도구 수를 최소화해 토큰 비용과 선택 정확도 문제를 줄인다
- 클라이언트에 붙이기 전 MCP Inspector로 도구·리소스·인증 흐름을 먼저 검증한다
- 로컬 개인용은 STDIO, 외부 공개용은 Streamable HTTP를 선택하고, 공개 서버는 반드시 OAuth 기반 인가를 적용한다
- 사내 데이터를 LLM에 노출할 때 기존 API를 그대로 감싸지 말고 필요한 필드만 반환하는 전용 MCP 도구를 만든다
