---
index: 43
id: pgK9Exj3INk
title: "Agent-Agnostic Guardrails: Universal Java Code Quality with AGENTS.MD and Static Analysis"
title_ko: "에이전트 독립적 가드레일: AGENTS.md와 정적 분석으로 지키는 Java 코드 품질"
speakers: ["Shuchita Prasad (J P Morgan)"]
type: talk
category: ai
tags: ["AGENTS.md", "Coding Agents", "Context Engineering", "Checkstyle", "SpotBugs", "ArchUnit", "GitHub Copilot", "Junie"]
tldr: "코딩 에이전트를 바꿔도 같은 표준이 유지되도록 AGENTS.md를 단일 지침원으로 두고, Checkstyle·SpotBugs·ArchUnit을 `mvnw verify`에 묶어 에이전트가 위반을 스스로 고치게 하는 피드백 루프를 Spring Boot 데모로 보여준 사례 발표."
---

## 개요

JP Morgan Chase의 Senior Lead Engineer인 Shuchita Prasad는 청중에게 코딩 에이전트를 쓰는지 묻는 것으로 발표를 시작한다. 벤더가 무엇이든 이미 대부분이 에이전트를 쓰고 있다는 전제 위에서, 이 발표가 다루는 질문은 두 가지다. 첫째, 한 코딩 에이전트에서 다른 에이전트로 옮겨 갈 때 팀의 코딩 표준과 가이드라인을 어떻게 그대로 유지할 것인가. 둘째, Checkstyle, SpotBugs, ArchUnit 같은 정적 분석 도구를 붙이면 에이전트가 생성한 코드에 어떤 효과가 있는가.

발표는 문제 정의, context engineering, AGENTS.md 작성법, 세 가지 정적 분석 도구, 정적 분석을 이용한 에이전트 피드백 루프, 라이브 데모, Call to Action 순서로 진행된다. 발표 자료 자체가 VS Code에서 띄운 Markdown 프리뷰이고, 데모는 IntelliJ IDEA에서 GitHub Copilot과 JetBrains AI Assistant(Junie)를 번갈아 쓰며 진행했다.

결론은 "프롬프트를 더 잘 쓰는 법"이 아니라 "표준을 어떻게 강제할 것인가"를 물어야 한다는 것이다. 표준은 AGENTS.md에 한 번 정의해 어떤 에이전트든 읽게 하고, 그 표준이 실제로 지켜졌는지는 빌드에 통합된 정적 분석이 검증한다. 세션 소개문에 따르면 이 방식을 적용한 뒤 위반은 약 85% 줄고 단위 테스트 커버리지는 약 60% 늘었다. 다만 발표 중 데모에서는 이 수치를 직접 집계해 보여 주지는 않았다.

## 문제 정의: 에이전트 불일치 [01:11]

슬라이드는 문제를 "AI coding agents are powerful, but unpredictable"로 요약하고 다음 과제를 꼽는다.

- 에이전트마다 코드를 다르게 작성한다
- 에이전트마다 규칙 정의 방식이 다르다
- 에이전트 버전이 바뀌면 일관성이 없다
- 코드 품질에 대한 책임 소재가 없다
- 프롬프트가 바뀌면 출력도 바뀐다

결과적으로 리뷰, 유지보수, 검증이 어려운 프로덕션 코드가 생긴다.

발표자는 instruction 파일이 등장한 배경부터 설명한다. 처음에는 모두 프롬프트를 어떻게 써야 좋은 결과가 나오는지 고민했다. 그러다 모든 프롬프트에 적용되는 같은 지시를 매번 반복할 수는 없다는 점을 깨달았고, 코딩 에이전트들이 instruction 파일을 내놓았다. 여기에 규칙을 적어 두면 채팅과 세션을 넘어 에이전트의 메모리에 유지된다.

문제는 이 파일이 에이전트마다 다르다는 점이다. GitHub Copilot은 `copilot-instructions.md`, Windsurf는 자체 `rules.md`, Claude는 `CLAUDE.md`를 쓴다. 여러 에이전트를 실험하고 옮겨 다니는 개발자는 이 파일들을 계속 동기화해야 한다. 그런데 팀의 규칙과 표준은 어떤 도구를 쓰느냐에 따라 바뀌지 않는다. 이것이 첫 번째 문제다.

두 번째 문제는 규칙을 정의해도 에이전트가 그대로 코드를 생성하리라고 "기대"할 수밖에 없다는 점이다. 엔터프라이즈 환경이나 실제 프로덕션에서는 반드시 테스트하고 확인해야 마음이 놓인다. 이 부분은 새로운 개념이 아닌 정적 분석으로 해결한다. 개발자가 쓴 코드에도 오래전부터 써 온 도구들이다. 정리하면 shift-left 접근이다. instruction 파일은 에이전트에게 초기 피드백을 주어 처음부터 표준에 맞는 코드를 만들게 하고, LLM 스스로도 실수할 수 있다고 경고하는 만큼 정적 분석 도구가 사후 검증을 맡는다.

## 해법: 에이전트 독립적 표준으로서의 AGENTS.md [05:20]

![어떤 코딩 에이전트든 AGENTS.md를 단일 진실 원천으로 삼아 일관된 품질의 프로덕션 코드를 만든다는 구조](../slides/43_pgK9Exj3INk/05m20s.jpg)

제안하는 해법은 어떤 코딩 에이전트를 쓰든 AGENTS.md라는 파일을 표준의 단일 진실 원천(Source of Truth)으로 두는 것이다. 발표자 설명에 따르면 2025년 중반 OpenAI, Google 등 코딩 에이전트 벤더들이 공유 표준에 합의했고, 개발자가 여러 규칙 파일을 오갈 필요가 없도록 AGENTS.md라는 오픈 표준이 만들어졌다. 2025년 12월에는 MCP를 관리하는 Linux Foundation으로 이관되었다. 에이전트가 무엇이든 instruction, 규칙, 표준을 AGENTS.md에 정의하면 그것이 코드 생성의 기준이 된다.

## Context engineering: 에이전트가 보는 것 [06:21]

AGENTS.md는 에이전트가 보는 전체 컨텍스트 중 작은 일부일 뿐이라서, 발표자는 context engineering부터 정리한다. 슬라이드의 정의는 "Curate what the AI sees to reduce guessing"이다. 쉽게 말하면 코딩 에이전트가 코드에서 무엇을 볼 수 있느냐의 문제다.

비유는 이렇다. LLM은 아주 박식한 시니어 엔지니어와 같다. 그런 사람이 새로 팀에 합류해도 우리는 팀이 따르는 표준과 관행을 알려 준다. LLM도 마찬가지로 "새 팀원처럼 브리핑"해야 한다. 규칙과 제약, 예시를 제공하고, 컨텍스트가 좋을수록 놀랄 일이 줄어든다. 핵심은 AGENTS.md가 퍼즐의 한 조각이라는 점이다.

![컨텍스트 윈도우를 구성하는 여섯 계층: system instructions, custom instructions, conversation history, implicit context, explicit references, tool outputs](../slides/43_pgK9Exj3INk/07m30s.jpg)

컨텍스트 윈도우, 즉 AI가 실제로 보는 것은 위에서부터 다음 계층으로 이루어진다 [07:23].

| 계층 | 내용 | 설명 |
|---|---|---|
| System Instructions & Behavior Guidelines | 에이전트 규칙, 안전 가드레일, 기본 동작 | 도구나 벤더가 설정한다. 예: Copilot이 "너는 전문 코딩 어시스턴트다, 경계는 이렇다"라고 정해 둔 것. 사용자가 보통 바꿀 수 없다 |
| Custom Instructions | 프로젝트별 규칙: AGENTS.md, 코딩 표준, 팀 컨벤션 | AGENTS.md와 벤더별 instruction 파일이 위치하는 곳 |
| Conversation History | 현재 세션의 프롬프트, 응답, 수정 | 대화가 길어지면 모두 쌓인다 |
| Implicit Context | 열린 파일, 선택한 코드, git diff | IDE가 조용히 넘기는 정보 |
| Explicit References | 직접 첨부한 파일·문서(`#file`, `#codebase`, 붙여 넣은 스니펫) | 명시적으로 "이 파일을 참고해"라고 지정한 것 |
| Tool Outputs | 터미널 결과, 검색 결과, API 응답 | 실시간으로 되먹여지는 피드백 |

대화 이력에 대해서는 실무적인 경고를 덧붙인다. 에이전트와 계속 대화하다 보면 처음에는 잘 되다가 중간 어딘가에서 엉뚱하게 흘러가는 경험을 다들 해 봤을 것이다. 대화 이력 전체가 컨텍스트 윈도우에 계속 더해지기 때문이다. 에이전트가 요약을 하긴 하지만 컨텍스트 윈도우에는 정해진 한도가 있다. 이 발표는 CLI가 아니라 IDE에서 쓰는 코딩 에이전트에 초점을 맞춘다. implicit context는 언급하지 않았더라도 IDE에 열려 있는 파일이 컨텍스트로 들어가는 것을 말한다. tool output은 과거 데이터로 학습된 모델에 없는 정보를 파일 읽기, 검색, 웹 조회 등으로 가져오게 하는, 에이전트가 LLM에 준 "외부 능력"이다.

"What You Control" 슬라이드 [10:35]는 통제 가능한 영역을 정리한다.

- Prompt: 작업 + 제약
- Standards: `AGENTS.md` + 스타일 규칙
- Context: 아키텍처 + 예시
- Tools: 빌드/테스트/lint 피드백

통제할 수 없는 것은 모델의 추론과 완벽히 반복 가능한 출력이다. LLM은 비결정적 출력을 내므로, 할 수 있는 일은 프롬프트와 지침으로 영향을 주고 가드레일로 검증하는 것이다. 발표자는 이 습관이 큰 확신을 준다고 말한다.

## AGENTS.md 작성법 [11:41]

AGENTS.md는 "에이전트를 위한 README"다. 개발자가 README를 읽듯 에이전트가 읽는, 오픈된 Markdown 기반 형식이다. 많은 에이전트가 지원하며 agents.md 사이트에서 생태계를 확인할 수 있다. "What is AGENTS.md?" 슬라이드는 이를 "코딩 표준을 정의하는 human-readable, machine-executable 형식"이라고 정의하고 핵심 특성을 네 가지로 든다.

- 오픈된 Markdown 기반 형식
- 어떤 AI 코딩 에이전트와도 동작
- 사람과 AI 모두 읽을 수 있음
- 빌드 시스템으로 강제할 수 있음

필수 항목은 없고 무엇을 정의할지는 팀이 정한다. 슬라이드에 제시된 구조 예시는 다음과 같다.

```markdown
# Project Overview

## Build and Test Commands

## Code Quality and Style
- Public methods must have JavaDoc comments
- No null pointer dereferences
- Follow resource-leak prevention patterns

## Architecture
- Dependency injection required
- No static initialization blocks
- Immutable objects for data transfer

## Security Consideration
- Ensure logs do not contain sensitive data / PII
- Validate all user inputs to prevent injection attacks (e.g., SQL injection, XSS)
```

### 계층형 배치와 탐색 순서 [12:45]

컨텍스트 윈도우는 유한하므로 모든 것을 AGENTS.md 하나에 몰아넣지 않는 것이 좋다. 루트 폴더에 AGENTS.md를 하나 두고, 모듈 단위로 또 하나를 둘 수 있다. 데모에서 쓰는 Spring Boot 애플리케이션처럼 계층형 아키텍처라면 service 계층과 controller 계층이 각자 AGENTS.md를 갖는다. 루트에는 모든 계층에 적용되는 규칙, 예를 들어 계층을 가로지르는 로깅 규칙을 두고, API 관련 규칙은 controller 쪽에, 서비스 규칙은 service 쪽에 둔다. 이렇게 하면 변경하려는 계층의 파일만 로드되므로 컨텍스트 윈도우를 불필요하게 채우지 않는다.

![에이전트가 AGENTS.md를 찾는 순서: 루트(global) → 모듈 → 가장 가까운 로컬 파일. 규칙은 위에서 아래로 병합되고 충돌 시 가장 가까운 파일이 이긴다](../slides/43_pgK9Exj3INk/12m45s.jpg)

슬라이드는 탐색 순서를 다음과 같이 보여 준다.

```text
Agent starts here
      |
      v
project-root/              <- 1. Read first (global rules)
+-- AGENTS.md  [ROOT]
+-- src/
    +-- main/              <- 2. Read next (module rules)
    |   +-- AGENTS.md  [MODULE]
    |   +-- java/
    |       +-- com/myapp/service/    <- 3. Read last (nearest wins)
    |           +-- AGENTS.md  [LOCAL] <-- most specific, overrides parent
    |           +-- UserService.java  <-- file being generated
```

규칙은 위에서 아래로 병합되며(merge top-down), 충돌하면 가장 가까운 AGENTS.md가 상위 파일을 덮어쓴다.

### 자동 생성 파일을 그대로 쓰지 말 것 [13:49]

모든 코딩 에이전트는 AGENTS.md를 자동 생성해 주는 기능이 있다. 발표자는 한두 달 전 "AGENTS.md를 쓰면 오히려 결과가 나빠진다"는 논문이 나왔다는 점을 언급하면서, 결국 AGENTS.md를 어떻게 작성하느냐가 관건이라고 해석한다. 에이전트가 이미 알고 있거나 다른 계층이 처리하는 내용으로 파일을 채우면 안 된다. `@RestController`를 쓰는 법 같은 것은 에이전트가 이미 안다. 두세 가지 방법이 가능한 지점에서 팀이 택한 표준만 적는다.

### 데모 프로젝트의 AGENTS.md [14:51]

IntelliJ IDEA로 연 `spring-boot-demo` 프로젝트에는 루트 `AGENTS.md`와 함께 `controller/AGENTS.md`, `repository/AGENTS.md`, `service/AGENTS.md`가 있고, 루트에 `checkstyle.xml`, `checkstyle-suppressions.xml`, `spotbugs-exclude.xml`, `pom.xml`, test 쪽에 `architecture/ArchitectureTest.java`가 있다.

![데모 프로젝트의 루트 AGENTS.md. Checkstyle·SpotBugs·ArchUnit이 강제하는 AI 코딩 에이전트의 진실 원천이며 계층별 규칙은 패키지별 AGENTS.md에 있다고 명시한다](../slides/43_pgK9Exj3INk/15m30s.jpg)

루트 파일은 "AGENTS.md — Spring Boot Coding Standards"라는 제목 아래 "Source of truth for AI coding agents. Enforced by Checkstyle, SpotBugs, ArchUnit. Layer-specific rules live in nested `AGENTS.md` files under each package."라고 선언한다. 화면에 보인 주요 내용은 다음과 같다.

- Project Overview: Spring Boot 3.2.x, Java 21, Maven / Controller → Service → Repository 계층형 아키텍처 / JPA, H2(dev), PostgreSQL(prod)
- Build Commands: `./mvnw verify`(모든 품질 검사를 포함한 전체 빌드), `./mvnw test`(단위 + 아키텍처 테스트만)
- 외부 HTTP/DB 호출에 명시적 타임아웃 설정, 무한 대기 금지
- Java 21: 불변 DTO/값 객체에는 `record` 선호, 가독성이 좋아지면 pattern matching과 switch expression 사용, virtual thread는 I/O-bound 동시성에만(CPU-bound 금지), 외부로 나가는 응답·설정에는 불변 컬렉션
- Testing: 테스트 클래스는 소스 이름을 따른다(`BookServiceImplTest`, `BookControllerTest`)
- 그 외 definition of done, 로깅, 공통 코딩 규칙, ArchUnit, 보안, 성능 섹션

controller 계층 AGENTS.md("Rules for `controller` package. Extends root `AGENTS.md`.")에는 다음 규칙이 있다.

- 모든 controller 클래스에 `@RestController` + `@RequestMapping`
- 생성자 주입만 허용: `private final` 서비스 필드 + `@RequiredArgsConstructor`
- 서비스 인터페이스(`BookService`)를 주입하고 `Impl` 클래스나 `@Repository`는 직접 주입하지 않는다
- controller는 얇게 유지해 HTTP 관심사만 다루고 로직은 `@Service`에 위임
- CRUD에는 `@GetMapping`/`@PostMapping`/`@PutMapping`/`@DeleteMapping`을 쓰고 범용 `@RequestMapping`은 쓰지 않는다
- 경로는 REST 규칙을 따르는 소문자, 항상 `ResponseEntity<T>` 반환(raw 객체 금지)
- 상태 코드: GET/PUT `200`, POST `201`, DELETE `204`, 검증 실패 `400`, 미발견 `404`
- Validation: 요청 본문에 `@Valid`와 Bean Validation(`@NotBlank`, `@Positive`, `@Email` 등), 리소스 식별자는 `@PathVariable`, 쿼리 필터는 `@RequestParam`, 선택 파라미터는 `@RequestParam(required = false)`
- 이어서 Exception Handling 섹션

repository 계층 AGENTS.md [26:00]에는 복잡한 쿼리에 JPQL `@Query`와 `@Param` 바인딩 사용, 항상 파라미터화된 쿼리(사용자 입력을 문자열로 이어 붙이지 않기, SQL injection 위험), native SQL은 꼭 필요할 때만 쓰고 `nativeQuery = true`와 이유 주석 추가 같은 규칙이 있다. 반환 타입 규칙도 있다. 없을 수 있는 단건은 `Optional<T>`, 다건은 `List<T>`(없으면 빈 리스트), 존재 확인은 `boolean`(`existsBy*`), 개수는 `long`(`countBy*`), 페이지 결과는 `Page<T>`(`Pageable` 파라미터)를 쓰고 `null`은 절대 반환하지 않는다. 그다음은 "No Business Logic" 섹션이다.

## 왜 정적 분석이 필요한가 [15:54]

AGENTS.md에 표준을 다 정의했는데 굳이 정적 분석 도구까지 붙여야 하느냐는 질문에 대한 답은 "AGENTS.md defines standards. Static tools enforce them."이다. AGENTS.md를 주면 에이전트가 표준에 맞춰 코드를 만들겠지만 보장은 없다. 80~90% 확률로 지킬 뿐이고, 기대한 대로 실제 코드가 나왔는지 확인할 가드레일, 테스트, 검사가 필요하다.

슬라이드가 말하는 격차(The Gap):

- 표준이 문서에만 존재한다
- 에이전트가 미묘한 요구 사항을 놓칠 수 있다
- 수동 리뷰는 느리고 주관적이다
- 위반이 커밋으로 새어 들어간다

해법(The Solution):

- 자동화되고 측정 가능한 품질 지표
- 수동 리뷰는 기능 로직에 집중
- 표준을 지키지 않은 코드의 머지를 차단

## 에이전트 피드백 루프 [16:58]

![Agent Feedback Loop with Static Analysis: 코딩 에이전트가 코드를 생성하면 ./mvnw verify에서 Checkstyle·SpotBugs·ArchUnit이 검증하고, 위반이 있으면 보고서와 AGENTS.md를 근거로 에이전트가 고쳐 다시 검증한다](../slides/43_pgK9Exj3INk/17m20s.jpg)

워크플로는 단순하다. 코딩 에이전트가 코드를 생성하고 다듬는다. 빌드와 검증 단계(`./mvnw verify`)에서 Checkstyle(스타일·포맷 규칙), SpotBugs(버그 패턴 탐지), ArchUnit(아키텍처 제약)이 돈다. 검증 결과는 두 갈래로 나뉜다.

- Violations Found: JavaDoc 누락, 잠재적 null pointer dereference, 계층 규칙 위반 등. 보고서가 AGENTS.md와 함께 에이전트에 되먹여진다.
- All Checks Pass: 기능 리뷰 준비 완료. 반복적인 품질 기준은 자동으로 검증되었다.

에이전트는 수정 사항을 적용하고 코드를 다시 생성해 verify를 재실행하며, 모든 도구가 통과할 때까지 루프가 이어진다. 발표자가 든 도구는 예시이며, 팀에 맞는 정적 분석 도구를 골라 쓰면 된다.

## 세 가지 도구: Checkstyle, SpotBugs, ArchUnit [18:01]

### Checkstyle: 코드 스타일 불일치

표준이 없으면 네이밍 컨벤션이 제각각이고, 들여쓰기·포맷이 다르며, 중괄호 위치가 무작위가 되고, 코드 리뷰가 어려워진다. 결과는 유지보수 악몽, 일관성 없는 코드베이스, 낮은 가독성이다. 팀은 보통 메서드 이름은 이렇게, 서비스 이름은 이렇게 하자고 합의하는데, 읽기 쉬운 표준 코드는 개발자뿐 아니라 결국 코딩 에이전트에게도 도움이 된다.

Checkstyle은 코드 스타일·포맷 규칙을 강제하고, 네이밍 컨벤션을 검증하며, 들여쓰기·공백·줄 길이를 검사하고, CI/CD 파이프라인에서 빌드와 함께 돈다. 목표는 shift left다.

많은 조직이 이미 CI/CD에 Sonar를 쓰는데 왜 Checkstyle 같은 도구를 따로 붙이느냐는 질문을 예상하고 발표자는 이렇게 답한다. Sonar는 외부 서버가 필요하다. 반면 이 도구들은 외부 서버나 MCP 연동 없이 빌드 단계에서 바로 피드백을 준다 [19:05].

### SpotBugs: 런타임·보안 버그

표준이 없을 때 생기는 문제는 null pointer exception, 리소스 누수(닫히지 않은 스트림), 타입 캐스팅 오류, 정수 오버플로, 동시성 문제이고, 그 결과는 프로덕션 장애와 보안 사고다. SpotBugs는 잠재적 null pointer dereference를 탐지하고, 파일·커넥션 리소스 누수를 찾고, 타입 불일치를 식별하고, 정수 overflow/underflow를 잡고, 동시성 버그를 보고한다. 규칙을 직접 정의할 수도 있고 내장 규칙도 많다.

### ArchUnit: 아키텍처 위반 [19:40]

표준이 없으면 순환 의존, 계층 위반, 원치 않는 모듈 간 상호작용, 잘못된 위치의 비즈니스 로직, 무관한 컴포넌트 간 결합이 생긴다. 결과는 유지보수 불가능한 시스템과 어려운 리팩터링이다.

발표자는 controller, service, DAO 계층으로 나뉜 Spring Boot API를 예로 든다. 프로젝트 초기에는 모두 깔끔하게 지킨다. 그러다 1년 반에서 2년이 지나면 P1 장애 대응, 기능 개선 같은 압박이 생기고 팀원이 떠나고 새로 들어오면서 지키려던 계층 경계가 결국 흐려진다. ArchUnit은 이런 규칙을 JUnit 테스트로 작성해 실행하게 해 준다. 아키텍처 규칙을 테스트로 강제하고, 계층 분리를 검증하고, 순환 의존을 막고, 모듈 간 접근을 통제하며, 아키텍처를 코드로 문서화한다. 특정 service 클래스에 `@Transactional`이 반드시 있어야 한다는 식으로 필수 애너테이션을 검증하는 기능도 있다.

데모 프로젝트의 `ArchitectureTest.java` [39:05]는 test 폴더에 있어 JUnit 클래스로 실행된다. `@AnalyzeClasses(packages = "javaone.demo", importOptions = ImportOption.DoNotIncludeTests.class)`로 분석 대상을 정하고, 계층과 기본 패키지를 정의한 뒤 규칙을 선언한다. 화면에 보인 규칙 일부:

```java
@ArchTest
static final ArchRule servicesShouldNotDependOnControllers =
        noClasses()
                .that().resideInAPackage(BASE_PACKAGE + ".service..")
                .should().dependOnClassesThat().resideInAPackage(BASE_PACKAGE + ".control...")
                .as("Services must not depend on controllers (AGENTS.md § Architecture)");

@ArchTest
static final ArchRule repositoriesShouldNotDependOnServices =
        noClasses()
                .that().resideInAPackage(BASE_PACKAGE + ".repository..")
                .should().dependOnClassesThat().resideInAPackage(BASE_PACKAGE + ".service...")
                .as("Repositories must not depend on services (AGENTS.md § 4)");
```

규칙 설명에 AGENTS.md의 해당 절을 적어 두어, 위반 메시지가 에이전트에게 되먹여질 때 어느 표준을 어겼는지 바로 연결되게 했다. 발표자는 ArchUnit이 런타임 성능에 영향을 주지 않으며, 프로젝트를 깔끔하게 유지하기 위한 아키텍처 규칙만 담당한다고 덧붙였다.

## AGENTS.md에 도구를 연결하기 [21:12]

슬라이드는 표로 정리했지만, 실제 AGENTS.md에서는 이런 표로 공간을 낭비하지 않겠다고 발표자는 말한다. 핵심은 definition of done에 "Checkstyle, SpotBugs, ArchUnit으로 빌드를 돌려 통과해야 완료"라고 적는 것이다.

```markdown
## Plugins

Mandatory validation tools integrated with this AGENTS.md:

| Tool       | Config                 | Purpose                  |
|------------|------------------------|--------------------------|
| Checkstyle | checkstyle.xml         | Code style enforcement   |
| SpotBugs   | spotbugs.xml           | Runtime bug detection    |
| ArchUnit   | ArchitectureTest.java  | Architecture validation  |

## Integration Instructions
1. Agent reads AGENTS.md as standard contract
2. Agent generates code accordingly
3. Build runs: ./mvnw verify
4. If violations found → agent receives error report
5. Agent regenerates fixes and retries
```

에이전트는 AGENTS.md를 읽고, 코드를 생성하고, `mvnw verify`를 돌려 위반을 찾고, 고치고, 통과할 때까지 재시도한다. 이 루프가 표준을 모두 따르는 깨끗한 코드를 만든다.

데모 프로젝트의 `pom.xml`에는 세 도구 외에 세 번째 플러그인으로 JaCoCo Maven Plugin도 있다 [30:05]. `verify` 단계에서 단위·통합 테스트 커버리지를 측정해 AGENTS.md의 Testing 절에 정의된 임계값(line coverage 최소 80%, branch coverage 최소 80%)에 못 미치면 빌드를 실패시키며, 보일러플레이트 클래스는 제외 목록으로 뺀다고 주석에 적혀 있다.

## 기대 효과와 주의 사항 [22:16]

슬라이드의 Key Benefits는 세 가지다.

- Agent Independence: 어떤 코딩 에이전트든 일관된 코드를 만들고, 에이전트를 교체할 수 있게 된다
- Build Accountability: 표준을 통과하지 못한 코드는 배포되지 않고, 지표는 주관이 아니라 객관이다
- Team Confidence: 코드 리뷰가 예측 가능해지고 유지보수가 쉬워진다

Claude에 대한 주의도 있다. 발표 시점 기준으로 Claude는 IDE나 채팅에서 AGENTS.md를 기본 지원하지 않는다. 코딩 에이전트를 쓰는 방법은 두 가지다. Claude처럼 벤더에 직접 구독해 그 벤더의 에이전트를 쓰거나, GitHub Copilot이나 IDE AI Assistant 같은 "래퍼"를 써서 셸은 그대로 두고 여러 벤더의 모델을 골라 쓰는 방식이다. Claude에서 AGENTS.md를 쓰려면 이런 래퍼 인터페이스를 쓰거나, `CLAUDE.md`에서 AGENTS.md를 명시적으로 참조하게 하면 된다. Q&A에서는 Claude CLI가 문서상 AGENTS.md를 지원한다고 덧붙였다.

빌드가 green이면 최소한 이런 유형의 이슈는 걸러졌다는 확신을 얻는다. 그렇다고 사람이 개입할 필요가 없다는 뜻은 아니다. 기술적 규칙은 도구에 맡기고, 사람 리뷰어는 좋은 코드의 수많은 규칙을 외우는 대신 기능적 정확성에 집중해야 한다. 끝내고 바로 프로덕션에 배포해도 된다고 가정해서는 안 된다.

"Why This Matters" 슬라이드 [24:23]의 문구는 "Prompts are fragile. Standards are forever."다. 에이전트는 빠르게 진화하고, 팀은 커지고, 요구 사항은 바뀌지만 프로덕션 코드는 안정적이어야 한다. 새 에이전트가 나오고 모델이 개선되어도 5년, 10년, 15년 전에 좋은 코드였던 것은 누가 쓰든 지금도 좋은 코드다. 그러니 표준을 일찍 정의하고 어떤 에이전트에서든 쓰자는 것이다.

## 라이브 데모 [24:45]

데모 로드맵은 다음과 같다.

1. Checkstyle, SpotBugs, ArchUnit, AGENTS.md 없이 프롬프트만으로 CRUD API 코드 생성
2. 플러그인을 추가한 뒤 위반과 코드 품질 확인
3. 표준을 담은 AGENTS.md 작성
4. AGENTS.md와 Checkstyle, SpotBugs, ArchUnit이 통합된 프로젝트에서 코드 생성
5. 에이전트가 플러그인과 AGENTS.md 파일을 읽음
6. 에이전트가 코드 생성
7. 코드 품질 지표 비교

### 1단계: 아무 가드레일 없이 생성 [25:27]

첫 프로젝트(`demo-projects`)는 코드를 생성할 당시 AGENTS.md도 정적 분석도 없었다. 사용한 도구는 IntelliJ IDEA의 AI Chat(발표자 표현으로 "IDEA 판 Copilot")이고, 에이전트는 JetBrains가 만든 Junie다. 프롬프트는 다음과 같았다.

![Junie에 준 프롬프트: Java 21 JDK, Maven 3.9, spring-boot-starter-parent 3.2.3과 web, data-jpa, h2, lombok 의존성으로 Spring Boot 프로젝트를 만들라는 요청. Plan 7/7 completed](../slides/43_pgK9Exj3INk/26m50s.jpg)

```text
create a spring boot project with - Java 21 JDK
• Maven 3.9 parent spring-boot-starter-parent 3.2.3 and Dependencies:
• spring-boot-starter-web
• spring-boot-starter-data-jpa
• com.h2database:h2 (runtime)
• org.projectlombok:lombok (optional)
...
```

Junie는 계획 7단계를 모두 마치고 Spring context와 H2 데이터베이스가 정상 초기화되는 것까지 확인했다. 생성된 코드는 나쁘지 않다. 메서드는 제대로 만들어졌고 `BookControllerIntegrationTest`처럼 MockMvc 기반 테스트도 있다. 그런데 `BookController`를 보면 다음과 같다.

```java
@RestController
@RequestMapping("/api/books")
public class BookController {

    private final BookService bookService;

    @Autowired
    public BookController(BookService bookService) { this.bookService = bookService; }

    @GetMapping
    public List<Book> getAllBooks() { return bookService.getAllBooks(); }

    @GetMapping("/{id}")
    public ResponseEntity<Book> getBookById(@PathVariable Long id) { ... }
```

문서화가 전혀 없다. 엔티티 `Book`을 그대로 반환하고, `List<Book>`을 `ResponseEntity` 없이 돌려준다. `BookService.updateBook`은 `orElseThrow(() -> new RuntimeException("Book not found with id " + id))`처럼 범용 예외를 던진다. Spring Boot에서는 예외를 곳곳에서 따로 처리하는 대신 global exception handler를 두는 것이 올바른 방식인데, 생성된 코드에는 그것도 없다. 에이전트에게 표준을 알려 주지 않았으니 포맷과 네이밍도 따를 리 없다.

### 2단계: 정적 분석을 붙이고 빌드 [27:48]

그다음 정적 분석 도구를 통합하고 빌드를 돌리자 상당수의 위반이 나왔다. 표준을 지키는 일이 사후 작업이 되어 버린 것이다. 터미널에 찍힌 `checkstyle-validate` 결과 일부는 다음과 같다(경로는 줄임).

```text
[INFO] --- checkstyle:3.3.1:check (checkstyle-validate) @ demo ---
[INFO] Starting audit...
[WARN] ...\controller\BookController.java:7:47: Using the '.*' form of import should be avoided - org.springframework.web.bind.annotation.*. [AvoidStarImport]
[WARN] ...\DemoApplication.java:9:1: Line contains a tab character. [FileTabCharacter]
[WARN] ...\DemoApplication.java:10:1: Line contains a tab character. [FileTabCharacter]
[WARN] ...\service\BookService.java:28:5: 'METHOD_DEF' should be separated from previous line. [EmptyLineSeparator]
[WARN] ...\test\...\DemoApplicationTests.java:9:1: Line contains a tab character. [FileTabCharacter]
...
```

와일드카드 import, 탭 문자, 메서드 사이 빈 줄 누락처럼 에이전트에게 알려 주지 않은 스타일 규칙이 그대로 위반으로 잡혔다.

여기서 발표자는 흥미로운 관찰을 공유한다 [28:51]. AGENTS.md를 두지 않더라도 정적 분석 도구를 먼저 통합해 두고 코드를 생성하면, 코딩 에이전트가 프로젝트를 스캔해 Checkstyle, SpotBugs, ArchUnit이 있다는 것을 알아채고 그에 맞춰 코드를 만든다. 데모에서 도구를 생성 뒤에 붙인 이유는 아무것도 없을 때 에이전트가 무엇을 따라야 할지 알 수 없다는 점을 보여 주기 위해서였다.

### 3단계: AGENTS.md + 정적 분석 + GitHub Copilot [29:56]

두 번째 프로젝트(`spring-boot-demo`)는 계층형 AGENTS.md와 `pom.xml`의 Checkstyle, SpotBugs, ArchUnit 통합을 모두 갖췄다. GitHub Copilot 채팅 창에는 Ask, Edit(deprecated), Agent 모드가 있는데, Ask는 코드를 제안만 하고 직접 변경하지 않는다. 발표자는 에이전트가 직접 변경하도록 Agent 모드에 GPT-5.1 모델을 골라 도서 CRUD API 생성을 요청했다.

에이전트는 먼저 루트 AGENTS.md를 읽고 계획을 세운 뒤, 변경이 여러 계층에 걸치므로 하위 AGENTS.md들까지 모두 읽었다 [31:06]. 이어 규칙을 하나씩 확인하며 `BookCreateRequest.java`, `BookResponse.java`, `BookRepository.java`, `CustomException.java`, `ApiErrorResponse.java` 등을 만들었고, 테스트인 `BookServiceImplTest.java`, `BookControllerTest.java`까지 생성했다(최종 변경 13개 파일, +501줄). 발표자는 데모용이라 AGENTS.md를 다소 장황하게 썼지만 실제로는 짧게 써도 된다고 말했다.

![GitHub Copilot Agent 모드가 AGENTS.md를 따라 생성한 결과: DTO record, ApiErrorResponse, 테스트 클래스 등 13개 파일 변경](../slides/43_pgK9Exj3INk/32m50s.jpg)

결과 코드는 1단계와 확연히 다르다 [33:14]. 문서화가 갖춰졌고, 커스텀 예외와 global exception handler가 있다. AGENTS.md에 명시했기 때문이다.

```java
@RestController
@RequestMapping("/books")
@RequiredArgsConstructor
public class BookController {

    private final BookService bookService;

    /**
     * Creates a new book resource.
     *
     * @param request validated request payload
     * @return HTTP 201 Created with the created book in the response body
     */
    @PostMapping
    public ResponseEntity<BookResponse> createBook(@Valid @RequestBody fi... ) {
        BookResponse response = bookService.createBook(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(response);
    }
```

DTO는 `public record BookCreateRequest(@NotBlank String title, ...)`처럼 record로 만들어졌고, `exception` 패키지에는 `BookNotFoundException`, `CustomException`, `GlobalExceptionHandler`가 생겼다. 도메인 예외는 공통 상위 클래스 `CustomException`을 상속하고, global handler가 이를 한곳에서 구조화된 오류 응답으로 바꾼다.

```java
/**
 * Exception thrown when attempting to create a book that already exists...
 */
public class BookAlreadyExistsException extends CustomException {
    public BookAlreadyExistsException(final String title) {
        super("Book with title '%s' already exists".formatted(title));
    }
}

// GlobalExceptionHandler
/**
 * Handles domain-specific {@link CustomException} instances.
 *
 * @param ex the thrown domain exception
 * @return structured error response with HTTP 400 status
 */
@ExceptionHandler(CustomException.class)
public ResponseEntity<ApiErrorResponse> handleCustomException(final CustomException ex) {
    ApiErrorResponse body = new ApiErrorResponse("DOMAIN_ERROR", ...);
    return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(body);
}
```

Copilot 채팅에는 `BookAlreadyExistsException`용 `@ExceptionHandler` 메서드를 추가하고 오류 코드와 메시지를 담은 DTO로 `HttpStatus.CONFLICT`(409)나 `BAD_REQUEST`(400)를 돌려주겠다는 계획이 보였다. `BookServiceImpl`은 `@Service`, `@RequiredArgsConstructor`, `@Transactional`이 붙고, 생성 시 `bookRepository.existsByTitle(...)`로 중복을 확인해 `BookAlreadyExistsException`을 던진다. 이 지점에서 발표자는 요령을 다시 강조한다. 무거운 AGENTS.md를 처음부터 만들지 말고, 에이전트가 기본으로 무엇을 생성하는지 먼저 실험해 보고, 기본으로 해 주는 규칙은 AGENTS.md에 넣지 않는다. 그래야 파일이 가볍게 유지되고 토큰 사용량도 줄어든다.

### 4단계: 같은 코드베이스에서 AI Assistant로 전환 [33:14]

이번에는 같은 코드에서 JetBrains AI Assistant로 바꿨다. 여기서는 Junie, Claude, Codex 등 원하는 에이전트를 고를 수 있고, 발표자는 AI Assistant Pro 버전에 Junie를 Auto 모드("Junie will figure it out")로 설정했다. Auto는 코드를 직접 변경한다는 뜻이다. 같은 코드에 기능 추가를 요청하자 [34:20] AI Assistant 역시 먼저 AGENTS.md를 읽었다. 에이전트를 바꿔도 표준은 바뀌지 않았다는 것이 요점이다. 에이전트는 기존 코드를 스캔한 뒤 요청한 API 변경을 진행했다. 결과 `BookServiceImpl`에는 `private static final int MAX_PAGE_SIZE = 100;`이 추가되었고, 조회 메서드에는 `@Transactional(readOnly = true)`가 붙었으며, 계획 설명에는 "paginated results, and page size capping in the book service implementation"이 언급되었다.

진행 중인 계획에는 "6. Run `./mvnw verify` to ensure all quality checks and ..." 단계가 있었고, 실제로 에이전트가 `.\mvnw.cmd verify` 실행 허가를 요청했다 [36:32]. 앞서 말한 피드백 루프가 이 `mvnw verify`로 동작한다. 위반이 있으면 에이전트가 고친다. 다만 발표자 경험상 정적 분석이 이미 통합되어 있으면 100%는 아니어도 대부분의 경우 이슈가 생성 단계에서 이미 처리된다.

발표자가 보여 준 두 에이전트 말고도 agents.md 사이트에는 AGENTS.md를 기본 지원하는 에이전트 목록이 있다. 화면에는 Codex(OpenAI), Amp, Jules(Google), Cursor, Factory, RooCode, Aider, Gemini CLI(Google), goose, Kilo Code, opencode, Phoenix, Zed, Semgrep, Warp 등이 보였다. IntelliJ IDEA와 VS Code 모두 AGENTS.md를 잘 지원한다. 단 IntelliJ IDEA는 최신 버전만 지원하고 구버전은 지원하지 않으니 시도할 때 버전을 확인해야 한다.

## 정리와 Call to Action [37:35]

![Summary: AGENTS.md(사람과 기계가 읽는 표준 계약), Checkstyle(스타일 일관성), SpotBugs(런타임·보안 버그 방지), ArchUnit(아키텍처 무결성). Standards + Tools + Feedback Loop = Ready for Functional Review](../slides/43_pgK9Exj3INk/37m50s.jpg)

| Component | Purpose |
|---|---|
| AGENTS.md | 사람과 기계가 함께 읽는 표준 계약 |
| Checkstyle | 코드 스타일 일관성 강제 |
| SpotBugs | 런타임·보안 버그 방지 |
| ArchUnit | 아키텍처 무결성 유지 |

통합 공식은 "Standards + Tools + Feedback Loop = Ready for Functional Review"다. 가드레일 없이 만든 코드도 틀린 것은 아니었지만, 원하는 바를 명확히 알리자 품질 차이가 뚜렷했다.

AGENTS.md는 여러 에이전트와 호환되는 Markdown 파일이고, 도움이 된다고 생각하는 것은 무엇이든 넣어 설계할 수 있다. 다만 과하게 채우지 말고, 에이전트가 생성해 준 파일을 그대로 쓰지 말 것을 거듭 당부한다. 순서는 먼저 AGENTS.md 없이 생성해 보고, 무엇이 빠졌는지 보고, 하나씩 추가하는 것이다. 발표자의 GitHub 저장소도 참고용일 뿐이니 직접 실험해 보라고 권한다. 지난 6개월 사이 변화가 커서, 작년 11~12월에 에이전트가 못 하던 일을 지금은 해낸다. 그러니 무엇이 안 되는지 계속 지켜보고 그것만 AGENTS.md에 넣으면 된다.

Call to Action 슬라이드 [39:41]는 질문을 바꾸자고 말한다. "How do I prompt better?"가 아니라 "How do I enforce standards?"를 물어야 한다. 지향점은 표준 주도 개발, 측정 가능한 품질, 팀 확장성, 엔터프라이즈 도입이다. 발표자는 프롬프팅보다 프로젝트 전반의 표준을 어떻게 정의하고 그 컨텍스트를 어떻게 전달할지, 그리고 그것을 어떻게 측정할지에 집중해야 한다고 정리한다. 사람의 개입이 필요 없다고 가정해서도 안 된다. 100번 중 5~10번은 환각이 생기기 때문에 human oversight가 필요하며, 그 감독은 기능적 측면에 맞춰져야 한다.

샘플 프로젝트 생성 방법, 루트와 하위 디렉터리의 AGENTS.md는 GitHub 저장소 `ShuchitaTechTalks/agent-agnostic-guardrails`에 있고, README.md의 프롬프트로 프로젝트를 재현할 수 있다. 마지막 슬라이드의 문구는 "Let's make AI-generated code boring, predictable, and better quality."다. 참고 자료로 agents.md, checkstyle.sourceforge.io, spotbugs.readthedocs.io, archunit.org가 제시되었다.

## Q&A [41:51]

**Q. 데모는 프로젝트 단위였는데, 조직 전체와 여러 프로젝트에 같은 규칙을 어떻게 적용하나?**
시도한 방법은 AGENTS.md를 중앙 GitHub 위치에 두고, 새 프로젝트를 스캐폴딩할 때 그 파일을 가져와 쓰는 것이다. 문제는 누구든 AGENTS.md를 수정할 수 있고 이를 막을 방법이 없다는 점이다. GitHub 조직 수준에서 코딩 에이전트별로 설정하는 방법은 있지만, 에이전트를 가로질러 동작하는지는 확실하지 않다. 에이전트별로는 가능하지만 에이전트 공통으로는 아직 답이 없으며, 타당한 우려라 추후 답하겠다고 했다.

**Q. test 폴더에도 AGENTS.md를 둬야 하나?**
발표자는 controller AGENTS.md 안에 해당 controller의 테스트 절을 두었다. `pom.xml`에 코드 커버리지 도구(JaCoCo)를 통합해 두었고, definition of done에 "테스트도 생성할 것"을 적어 두었기 때문이다. 코드와 테스트를 함께 생성하기를 기대한다면 해당 계층 AGENTS.md에 테스트 규칙을 넣고, 테스트를 별도 단계로 하고 싶다면 분리하면 된다. 에이전트에게 무엇을 기대하느냐에 달렸다.

**Q. AGENTS.md는 IDE 전용인가?**
VS Code, IntelliJ IDEA를 비롯한 IDE와 여러 CLI도 지원한다. Claude는 IDE나 채팅에서는 기본 지원하지 않지만 문서상 CLI 버전은 지원한다.

**Q. AGENTS.md를 사람도 읽게 되나?**
경계가 있다. 토큰 사용량을 추적해 보면 알 수 있는데, README는 장황하게 써도 되지만 AGENTS.md에 모든 표준을 쏟아부어서는 안 된다. 개발자에게는 지켜야 할 것이 50가지라도 그중 20~30가지, 혹은 절반은 에이전트가 기본으로 해 준다. 그래서 AGENTS.md는 간결하게, 에이전트를 위해 쓴다. 개발자용 문서로 쓰면 에이전트가 기본 제공하는 부분이 빠져 있어 불완전하다.

**Q. 여러 세션이나 에이전트 사이에서 맥락을 공유할 수 있나?**
AGENTS.md는 채팅 세션을 닫아도 사라지지 않는다. 또 최근 코딩 에이전트들이 memory라는 비교적 새로운 기능을 도입했다. 기억시키고 싶은 것을 메모리에 추가할 수 있고, 예를 들어 Copilot은 메모리가 낡지 않도록 정해진 주기로 갱신한다. 하지만 에이전트 간에 메모리 자체를 공유하는 방법은 모른다. 발표자가 쓰는 방법은 첫 번째 에이전트에게 지금까지 한 작업을 MD 파일로 문서화하게 하고, 두 번째 에이전트에 그 파일을 참조로 넘기는 것이다. 작업을 단계별로 쪼개 명확히 해야 요약 과정에서 맥락이 사라지지 않는다.

## 정리

- 에이전트별 instruction 파일(`copilot-instructions.md`, `rules.md`, `CLAUDE.md`)을 따로 관리하지 말고 AGENTS.md를 단일 진실 원천으로 둔다. Claude처럼 지원하지 않는 도구는 `CLAUDE.md`에서 AGENTS.md를 참조하게 한다.
- AGENTS.md는 루트(공통 규칙), 모듈, 패키지 계층으로 나누고 가장 가까운 파일이 우선하게 해서 필요한 규칙만 컨텍스트에 올린다.
- 에이전트가 기본으로 하는 일은 적지 않는다. 먼저 AGENTS.md 없이 생성해 보고 빠진 부분만 하나씩 채운다. 자동 생성된 AGENTS.md를 그대로 쓰지 않는다.
- AGENTS.md는 표준을 정의하고 정적 분석은 그것을 강제한다. Checkstyle·SpotBugs·ArchUnit(필요하면 JaCoCo 커버리지 임계값까지)을 `./mvnw verify`에 묶고, definition of done에 "verify 통과까지 수정·재시도"를 적어 피드백 루프를 만든다.
- 정적 분석 플러그인이 빌드에 있기만 해도 에이전트가 이를 스캔해 규칙에 맞춰 생성하는 경향이 있으므로, 도구 통합은 사후 검증과 사전 유도를 동시에 한다.
- 빌드가 green이어도 사람 리뷰는 필요하다. 다만 리뷰어는 스타일 규칙이 아니라 기능적 정확성에 집중한다.
