---
index: 48
id: ojnrQBcXDik
title: "Copilot in Your Java Tooling: From CLI to SDK to Plugins"
title_ko: "Java 도구 속의 Copilot: CLI에서 SDK, 플러그인까지"
speakers: ["Bruno Borges (Microsoft)"]
type: talk
category: ai
tags: ["GitHub Copilot", "Copilot CLI", "Copilot SDK for Java", "Coding Agent", "GitHub Agentic Workflows", "JMeter", "Spring Boot"]
tldr: "GitHub Copilot을 IDE, 터미널(Copilot CLI), github.com 클라우드 코딩 에이전트, GitHub Agentic Workflows, 그리고 새로 발표된 Copilot SDK for Java까지 개발 생명주기 전반에서 쓰는 방법을 라이브 데모 위주로 보여 주고, SDK로 JMeter에 Copilot 채팅을 넣은 플러그인을 예로 'AI를 자기 도구 안에 넣는' 방향을 제시한다."
---

## 개요

Bruno Borges는 Microsoft에서 Java 개발자 대상 활동을 하는 발표자로, 이 세션에서 GitHub Copilot을 소프트웨어 개발 생명주기 전반에서 쓰는 방법을 정리한다. 발표 초반에 "AI가 제대로 동작할지 모르니" 일찍 시작하겠다고 농담했는데, 실제로 데모 중 일부는 실패했다가 살아나고 일부는 끝내 스크린샷으로 대체됐다.

문제의식은 슬라이드 "Prompt once. Agents everywhere."로 요약된다. Java의 "Write once, run anywhere"처럼, 개발자가 어느 환경에 있든(github.com, IDE, 터미널, Slack/Teams, CI) 같은 코딩 에이전트에 접근할 수 있어야 한다는 것이다. 발표는 IDE 경험과 JetBrains·Eclipse 로드맵 → Copilot CLI 라이브 데모(Spring Boot to-do 앱 생성, GitHub 푸시, 이슈를 클라우드 에이전트에 할당, PR 로컬 검증) → GitHub Agentic Workflows 데모(이슈 effort 라벨링) → `/fleet`을 이용한 병렬 에이전트 → CLI 슬래시 명령과 코딩 에이전트 기능 정리 → Copilot SDK for Java 발표와 JMeter 플러그인 데모 순으로 진행된다.

결론은 CLI에서 아이디어를 시작하고, IDE에서 직접 손보고, github.com에서 이슈 단위로 클라우드 에이전트에 일을 맡기고, 반복 가능한 작업은 Agentic Workflows나 SDK로 도구 안에 넣으라는 것이다.

## AI 활용의 세 물결과 "Prompt once, agents everywhere" [00:55]

![Riding the waves: 코드 완성 → Agentic SDLC → Hybrid teams](../slides/48_ojnrQBcXDik/00m55s.jpg)

슬라이드는 AI 활용을 세 단계로 나눈다.

| 단계 | 형태 | 시기 |
|---|---|---|
| Wave 1 | Pair programmer, 코드 완성 | 2021–2023 |
| Wave 2 (Today) | Beyond pair programmers, Agentic SDLC | 2024–현재 |
| Wave 3 | Teams + agents, Hybrid teams | 2026+ |

많은 개발자가 이미 AI를 페어 프로그래머로 쓰고 있지만, 지금은 개발자 작업의 확장으로 쓰는 단계이고, 앞으로는 에이전트가 팀의 개발자로 함께 일하는 하이브리드 팀을 지향한다.

Copilot에 접근할 수 있는 지점은 다음과 같다.

- **github.com**: 이슈를 만들어 Copilot에 할당하면 Copilot이 PR을 만들고, 사람이 리뷰 후 머지한다.
- **IDE·에디터**: Visual Studio Code, Visual Studio, IntelliJ, Eclipse, Xcode.
- **터미널**: 작년에 공개된 GitHub Copilot CLI. Borges는 Claude Code와 매우 비슷한 경험이고 같은 모델을 쓴다고 설명한다.
- **기타 통합**: Slack, Microsoft Teams, Azure DevOps, Linear, Jira 같은 서드파티 도구.

모델은 어디서든 Claude 계열, OpenAI 계열(GPT, Codex), Gemini 계열을 고를 수 있고, **auto 모델**도 있다. auto는 GitHub가 프롬프트와 작업에 맞춰 더 저렴하거나 해당 작업에 최적화된 모델로 라우팅하는 방식이며, 선택하면 할인도 받는다.

이 목록에 없는 최신 항목이 두 가지 있다. 키노트에서 발표된 **Copilot SDK for Java**(Node.js, Python, .NET, Go에 이어 Java 추가)와 **GitHub Agentic Workflows**다. 둘 다 뒤에서 자세히 다룬다.

## IDE에서의 Copilot [04:18]

VS Code의 Copilot Chat을 기준으로 IDE 기능을 훑는다. 프롬프트를 주고, 모델과 에이전트를 고르고, 지침을 커스터마이즈할 수 있으며, 에이전트가 어떤 파일을 건드리고 무엇을 바꾸고 어디까지 진행했는지 볼 수 있다. 슬라이드 "Your AI pair programmer"의 기능 목록은 실시간 코드 제안, 주석→코드, next edit suggestions, Copilot Chat & Edits, 인라인 채팅 명령, agent mode다.

- **코드 완성**: 입력하는 동안 주변 문맥을 바탕으로 AI 인라인 제안이 뜬다. 점을 찍으면 나오는 메서드 목록 일부도 AI가 추천한다.
- **Next edit suggestions(NES)**: 한 줄을 수동으로 바꾸면, AI가 파일의 다른 줄에도 같은 변경이 필요해 보인다고 판단해 다음 줄을 하이라이트한다. Tab을 누르면 적용된다.
- **Agent mode와 커스텀 에이전트**: Javadoc을 추가하는 문서화 에이전트, 가이드라인에 따라 `@NotNull`·`@Empty` 같은 어노테이션을 붙이는 에이전트처럼 특정 작업에 특화된 에이전트를 만들 수 있다.
- **슬래시 명령**: 마크다운 파일 하나를 슬래시 명령으로 연결해 두면, "이 파일의 문서를 검토해 줘"라고 쓰는 대신 `/review-docs`처럼 호출할 수 있다. 슬라이드에는 프로젝트의 agent skill을 채팅에서 바로 쓰는 `/skill`, 작업 중인 채팅 세션을 클라우드 에이전트에 넘겨 마무리하게 하는 `/delegate`가 나온다.
- **개인화된 워크플로**: 자체 프롬프트·도구·모델을 기술한 prompt file로 반복 가능한 워크플로를 만들고, custom instructions로 시니어 엔지니어의 도메인 지식을 팀 전체에 퍼뜨리고, 계획·디버깅 같은 워크플로를 custom agent로 캡슐화한다. 커뮤니티가 공유하는 프롬프트·지침 파일은 GitHub의 공개 저장소 **Awesome Copilot**에 모여 있다.
- **모델 선택과 코드베이스 인덱싱**: 슬라이드 "Any model for any team"에 따르면 Claude Sonnet 같은 모델을 기본으로 쓰거나, 자기 키로 Azure, Anthropic, Google, Ollama, OpenAI, OpenRouter 모델에 접근할 수 있다. 코드베이스는 로컬과 원격(GitHub)에서 인덱싱되어 관련 부분을 빠르게 찾는다.
- **MCP 지원**: 슬라이드는 Figma, GitHub, Perplexity 같은 MCP 서버의 도구로 agent mode를 확장할 수 있고, VS Code가 OAuth, prompts, sampling, resources, MCP Apps까지 MCP 명세 전체를 지원하는 유일한 에디터라고 소개한다. MCP Apps는 도구가 대화 안에 직접 렌더링되는 인터랙티브 UI 컴포넌트를 돌려주는 기능이다. 키노트에서 Brian Benz의 환경에는 MCP 도구가 200개 넘게 있었는데, 도구가 많을수록 에이전트가 혼란스러워져 효율이 떨어질 수 있다. 작업마다 필요한 도구만 선택하거나 해제하며 관리하라고 조언한다.

### 어디서든 에이전트: local, background, cloud [08:32]

슬라이드 "Agents wherever you need them"은 세 가지 실행 위치를 구분한다.

- **local**: 로컬 개발에서 에이전트와 함께 작업한다.
- **background**: 다른 기능을 작업하는 동안 worktree에서 백그라운드 에이전트에 일을 맡긴다.
- **cloud**: 클라우드에서 Copilot에 작업을 할당하면 PR이 돌아온다.

VS Code, IntelliJ, Eclipse, Xcode 어디서든 예컨대 `/review-docs`를 비동기로 보내 다른 일을 계속하다가 나중에 결과를 확인할 수 있다. 세션 목록에는 클라우드에서 돌았던 에이전트와 PR까지 만든 세션이 표시된다.

### JetBrains·Eclipse 로드맵 [09:36]

![GitHub Copilot for JetBrains Roadmap](../slides/48_ojnrQBcXDik/09m50s.jpg)

지금까지 본 기능은 대부분 JetBrains에서도 쓸 수 있고, 로드맵 슬라이드는 VS Code 경험을 JetBrains IDE로 계속 가져오겠다는 의지를 보여 준다.

- **2026 Q1(1~3월)**: Copilot for JetBrains 안정성 개선, 긴 프리즈와 크래시 감소. 인라인 채팅과 NES 개선, 로그인 간소화, 컨텍스트 선택·인식 개선, 채팅 패널 신뢰성 향상. Skills와 Hooks 지원, Agents.md 지원, 첫 내장 에이전트(디버그 에이전트 등), 메모리를 통한 컨텍스트 이해 개선.
- **2026 Q2(4~5월, MS Build)**: 성능·신뢰성 지속 개선, 에이전트 실행 안정성. IDE 안의 중앙화된 에이전트 경험, Copilot CLI 기반 백그라운드 에이전트, 전용 Agent Sessions 뷰, 병렬 에이전트 실행, GitHub custom agents 도입.
- **2026 Build 이후**: 더 길고 여러 단계로 된 작업을 위한 에이전트 실행, 테스트 생성 에이전트 같은 내장 에이전트 추가.

Eclipse도 같지는 않지만 비슷한 로드맵을 따른다. 현재 NES 개선, 코드 리뷰 지원, 디버그 에이전트 같은 에이전트 기능, Copilot과 Eclipse의 통합 품질 향상을 진행 중이다. 플러그인 설치 경로, 시작 문서, 피드백용 저장소(`github.com/microsoft/copilot-intellij-feedback/issues`, `github.com/microsoft/copilot-eclipse-feedback/issues`)가 정리된 슬라이드도 함께 제시됐다.

### GitHub Copilot app modernization [10:40]

키노트에서 언급된 app modernization은 AI 에이전트와 결정론적 도구를 함께 오케스트레이션해 코드베이스를 현대화한다. Java 8 애플리케이션을 Java 21로 옮기고 싶다면 프로젝트를 평가(assess)한 뒤 OpenRewrite 레시피 등을 실행해 `pom.xml`·`build.gradle`을 갱신하고, deprecated·제거된 API를 바꾸고, 프로젝트가 동작하도록 만든다. Borges는 가장 중요한 부분이 의존성 검증이라고 강조한다. 새 Java 버전에서 Log4j나 Spring을 어떤 버전으로 써야 하는지 같은 문제다.

슬라이드("Modernize your apps in days, not months!")가 내세운 기능은 네 가지다.

- 엔드투엔드 코드 평가로 애플리케이션의 문제와 핵심 정보를 빠르게 파악
- AI 에이전트로 Java·.NET 버전과 관련 프레임워크를 업그레이드해 성능 향상
- Azure에서 돌도록 코드와 의존성을 자동 갱신해 클라우드·AI 준비
- 업계 모범 사례를 활용하고 조직 요구에 맞게 커스터마이즈

## 데모 1: Copilot CLI로 Spring Boot 앱 만들기 [11:43]

Borges의 작업 흐름은 이렇다. 아이디어가 생기면 CLI에서 시작하고, 직접 손대고 싶을 때 VS Code·IntelliJ·Eclipse를 연다. 프로젝트가 모양을 갖추면 github.com에 올리고 클라우드 코딩 에이전트에 백그라운드 작업을 맡긴다.

### YOLO 모드 [12:50]

`mkdir javaone2026`, `cd javaone2026` 후 `copilot --yolo`로 시작한다. YOLO("you only live once") 모드는 모든 권한을 에이전트에 주는 모드로, 에이전트는 "이 파일을 지워도 될까요?" 같은 질문 없이 가정을 세우고 그냥 진행한다. Borges는 Docker가 최근 발표한 Docker sandbox 안에서만 이 모드를 쓰라고 강조하면서, 본인은 무모하게 샌드박스 없이 한다고 말한다.

시작 화면에는 GitHub Copilot v1.0.7-0, experimental mode 활성화 경고, "copilot instructions가 없으니 `/init`으로 `copilot-instructions.md`를 만들라"는 안내, 그리고 플러그인 2개·skill 3개를 불러오는 환경 로딩이 표시됐다. Playwright MCP 서버는 연결이 늦어지다 결국 실패했다("Failed to connect to MCP server 'playwright'. Execute '/mcp show playwright' to inspect or check the logs").

프롬프트는 "create a java 25 spring boot todo app with a web UI"다. 보통 5~10분 걸린다고 하자 청중 사이에서 "마크다운 파일 하나면 된다", "데모 앱은 이미 백만 개 있다" 같은 말이 오갔고, Borges는 학습 데이터에서 복사해 오는 것일 수도 있다고 인정한다.

에이전트가 세운 가정은 이렇다. 먼저 `java -version 2>&1; mvn -version 2>&1 | head -3`으로 환경을 확인해 Java 25와 Maven 3.9.14가 있음을 알아내고, Java 25를 쓰고, Spring Boot 최신 버전(처음 계획에는 "Spring Boot 3.5.x (latest that supports Java 25)"), Spring Web, Spring Data JPA를 쓰며, 데이터베이스는 H2, UI는 Thymeleaf로 한다. 이후 `index.html`(+51줄), `style.css`(+196줄), `TodoApplicationTests.java`(+13줄) 등을 만들고 다음 순서로 빌드·실행·확인했다. 앱 실행은 백그라운드 작업(`/tasks`)으로 돌아간다.

```bash
cd /Users/brunoborges/javaone2026/todo-app && mvn -q clean package 2>&1
cd /Users/brunoborges/javaone2026/todo-app && mvn -q spring-boot:run 2>&1
sleep 8 && curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/
```
 사용 모델은 터미널 하단에 표시된 `claude-opus-4.6 (high) (3x)`다. Borges는 Opus가 비싼 모델이라 코드 생성만 보면 과하고 Sonnet이 더 빠를 수도 있지만, 출력 품질이 좋아 특히 유지보수 작업에서 낫다고 평가한다(Microsoft 직원이라 무료로 쓴다는 농담도 덧붙였다).

![Copilot CLI가 생성한 프로젝트 구성과 실행 결과](../slides/48_ojnrQBcXDik/16m50s.jpg)

생성 결과 요약은 다음과 같았다.

| Layer | File | Purpose |
|---|---|---|
| Entity | `Todo.java` | title, description, completed, timestamps를 가진 JPA 엔티티 |
| Repo | `TodoRepository.java` | Spring Data JPA (pending 먼저, 최신순 정렬) |
| Controller | `TodoController.java` | CRUD: list, add, toggle, delete |
| View | `index.html` | glassmorphism 다크 UI의 Thymeleaf 템플릿 |
| Style | `style.css` | 모던 그라디언트 + 블러 디자인 |
| DB | H2 in-memory | 자동 구성, `/h2-console` 제공 |

`http://localhost:8080`에서 실행되고, 선택적 설명을 가진 할 일 추가, 완료 토글, 삭제, 폼 검증, 반응형 디자인을 갖췄다. Borges는 "Finish the demo"라는 할 일을 추가하고 체크해 "데모 끝"이라고 농담했다. 생성이 진행되는 동안 프롬프트 창에 "find broken links in @README.md and suggest fixes" 같은 다음 요청을 대기열에 넣을 수 있다는 점도 화면에 보인다.

### GitHub에 푸시 [17:08]

"이 프로젝트로 내 GitHub 계정에 저장소를 만들어 푸시해 줘"라고 요청하자 에이전트는 `gh auth status`로 GitHub CLI 인증 상태를 확인하고, `.gitignore`(+18줄)를 만든 뒤 다음 명령을 실행했다.

```bash
cd /Users/brunoborges/javaone2026/todo-app && git init -q && git add -A && git commit -q -m "Initial commit: Spring Boot Todo App with Java 25
- Spring Boot 3.4.4 with Thymeleaf web UI
- JPA + H2 in-memory database..."
cd /Users/brunoborges/javaone2026/todo-app && gh repo create todo-app --public \
  --source=. --push --description "A simple Todo application with Spring Boot 3.4 and Java 25" 2>&1
```

처음 계획은 3.5.x였지만 커밋 메시지에 적힌 Spring Boot 버전은 최신이 아닌 3.4.4였다는 점도 지적했다. 세션 종료 시 CLI가 보여 준 사용량은 Premium requests 9건 추정, API 시간 2분 21초, 세션 시간 10분 45초, 코드 변경 +508/-0이었고, `claude-opus-4.6`이 입력 544.7k, 출력 8.0k, 캐시 437.3k 토큰을 썼다. `copilot --resume=<session-id>`로 세션을 이어갈 수 있다.

## 데모 2: 이슈를 클라우드 코딩 에이전트에 할당 [18:13]

생성은 쉽고 유지보수가 어렵다. Borges가 github.com을 선호하는 이유가 여기 있다. 기존 코드베이스에 아주 구체적인 이슈나 거슬리는 버그를 만들어 Copilot에 할당하면, 에이전트는 프로젝트 전체를 뒤지지 않고 그 작업만 겨냥해서 처리한다.

새 이슈 "To-do items don't have timestamp"를 만들어 Copilot에 할당했다. 이슈가 수십, 수백 개여도 모두 할당할 수 있고, 그러면 한 주 내내 PR 리뷰만 하게 될 거라는 농담이 따라왔다.

클라우드 에이전트는 GitHub Actions와 같은 환경에서 컨테이너를 띄우고 그 안에 CLI를 설치해 실행된다. 기본 MCP 서버가 몇 개 붙어 있는데, 그중 하나인 **Playwright MCP 서버**는 Selenium처럼 브라우저를 프로그래밍 방식으로 조작해 UI까지 테스트할 수 있게 해 준다. 요청하지 않아도 AI가 PR에 UI 스크린샷을 붙여 "이 디자인 괜찮은가요?"라고 묻는 경우가 있다.

github.com의 Agents 탭에서 본 세션("Implementing timestamp for todo items")은 Claude Sonnet 4.6으로 돌았고, 환경 준비 단계로 agent firewall 시작, `brunoborges/todo-app` 저장소 클론, `playwright`와 `github-mcp-server` MCP 서버 시작이 표시됐다. 이후 "저장소 구조와 기존 코드를 먼저 살펴보겠다"며 탐색을 시작했다.

에이전트 세션 로그에서 관찰한 내용은 다음과 같다.

- "Now I understand the issue clearly"로 시작해, `createdAt` 타임스탬프를 UI에 표시하는 것을 해결책으로 잡고 필드를 UI와 CSS에 추가했다. 날짜는 미국식 형식이었다.
- 테스트 실행(`mvn test -q 2>&1 | tail -20`)에서 `maven-compiler-plugin:3.13.0:compile` 단계가 "Fatal error compiling: error: release version 25 not supported"로 실패했다. 환경에는 Java 17이 있는데 프로젝트는 Java 25를 대상으로 했기 때문이다. GitHub가 제공하는 기본 컨테이너 이미지에는 Java 17이 깔려 있다. 이 환경은 YAML 파일로 커스터마이즈할 수 있어서, 새 Java 버전 같은 소프트웨어를 설치할 수 있다(뒤의 `copilot-setup-steps.yml` 참고).
- 또 다른 에이전트인 **code review agent**가 변경을 자동 리뷰해 "`.format` 호출 전에 `createdAt` null 체크가 없다. 날짜가 없는 할 일도 있을 수 있다", "타임스탬프 요소는 block으로 표시해야 한다"는 피드백을 남겼고, 코딩 에이전트가 이를 반영했다.

PR 진행 중 코멘트로 방향을 바꿀 수도 있다. 화면에서는 draft PR "[WIP] Add timestamp to todo items #2"에 "@copilot make sure the format is non-American style."이라는 코멘트를 입력해 보였다(코멘트 입력창에서도 모델을 Claude Sonnet 4.6으로 고를 수 있다). 미국식이 아닌 DD/MM/YYYY 같은 형식을 요청하는 예다. Borges는 굳이 따지자면 정렬이 가능한 형식이 가장 좋다고 덧붙였다.

![Copilot이 만든 PR: "Show creation and completion timestamps on todo items #2"](../slides/48_ojnrQBcXDik/47m55s.jpg)

완성된 PR #2의 설명에 따르면 `createdAt`과 `completedAt`은 모든 `Todo` 엔티티에 저장되고 있었지만 UI에 드러나지 않았다. `index.html`은 Thymeleaf의 `#temporals.format()`으로 `MMM d, yyyy HH:mm` 형식을 써서 두 값을 렌더링하고(둘 다 null 가드 포함), `style.css`에는 `display: block`, `0.75rem` 크기의 흐린 `.todo-timestamp`를 추가했다.

```html
<span class="todo-timestamp" th:if="${todo.createdAt != null}"
      th:text="${'Created: ' + #temporals.format(todo.createdAt, 'MMM d, yyyy HH:mm')}"></span>
<span class="todo-timestamp" th:if="${todo.completedAt != null}"
      th:text="${'Completed: ' + #temporals.format(todo.completedAt, 'MMM d, yyyy HH:mm')}"></span>
```

### PR을 로컬에서 검증 [22:35]

PR을 Ready for review로 바꾼 뒤, 브라우저에서 브랜치를 받는 대신 CLI에 "check out PR 2 and run locally"라고 요청했다. 에이전트는 `gh pr checkout 2`를 실행하고, 기존 인스턴스를 멈추고, `mvn -q spring-boot:run`으로 다시 띄운 뒤 `curl`로 `http://localhost:8080/`이 응답하는지 확인했다. 브라우저에서 타임스탬프가 보이는 것까지 확인했다. github.com에 여러 이슈를 두고 CLI로 로컬 검증을 쉽게 할 수 있으니, 소스를 직접 고칠 때가 아니면 VS Code를 열 필요도 없다는 것이 Borges의 정리다.

## 데모 3: GitHub Agentic Workflows로 effort 라벨링 [23:42]

처음에는 Java Evolved 저장소에서 보여 주려다 잘못 골랐다며, SVG→PNG 변환 라이브러리 저장소로 옮겼다(화면상 저장소는 `brunoborges/jairosvg`, 설명은 "A Java Port of CairoSVG – SVG 1.1 to PNG, PDF, PS, JPEG, and TIFF Converter"). 라이브러리와 CLI를 모두 제공하는 프로젝트다.

GitHub Actions 목록에는 CI, 문서 배포와 함께 **effort labeler**가 있다. 형태는 GitHub Action이지만, 그 환경에서 코딩 에이전트를 실행해 커스텀 프롬프트를 수행하고 어느 정도 추론을 한다.

데모 순서는 다음과 같다.

1. 이슈 "[Feature] Turn coloured SVGs into black and white PNG"(#164, `enhancement` 라벨)를 만든다. 본문은 "Make the CLI have a flag that converts to black and white."다.
2. Copilot에 할당하기 전에 노력 규모를 평가하려고 `/effort`라는 코멘트를 단다.
3. 이 코멘트가 effort labeler 워크플로를 트리거한다.

워크플로 정의는 다음 요소로 이뤄져 있다.

- **트리거**: 이슈가 열릴 때, 이슈에 코멘트가 달릴 때(`/effort` 슬래시 명령 포함), 수동 dispatch(`process all` 플래그로 저장소의 모든 이슈 처리).
- **safe outputs**: 에이전트가 저장소에서 아무것이나 할 수 있으면 저장소를 지울 수도 있다. 그래서 이 실행이 낼 수 있는 결과를 라벨 추가와 코멘트 추가로만 제한한다.
- **프롬프트**: 마크다운 파일이며 GitHub Actions 안의 Copilot CLI로 전달된다. 프로젝트 설명, effort 라벨(small, medium, large) 정의, 이슈로 트리거됐을 때(제목을 읽고 구현 복잡도를 분석해 라벨 하나를 붙이고 짧은 코멘트를 단다), `/effort`로 트리거됐을 때, 수동 실행일 때의 동작이 적혀 있다.

실제 파일은 `jairosvg/.github/workflows/effort-labeler.md`(82줄)이고, 같은 폴더에 컴파일 결과인 `effort-labeler.lock.yml`이 있다. YAML 헤더는 다음과 같다.

```yaml
---
description: Automatically estimate implementation effort for new issues and label them accordingly.
on:
  issues:
    types: [opened]
  issue_comment:
    types: [created]
  workflow_dispatch:
    inputs:
      process_all:
        description: "Process all open issues missing an effort label"
        type: boolean
        default: true
if: >
  github.event_name != 'issue_comment' ||
  startsWith(github.event.comment.body, '/effort')
permissions:
  contents: read
  issues: read
  models: read
tools:
  github:
    toolsets: [repos, issues]
safe-outputs:
  add-labels:
    allowed: ["effort: small", "effort: medium", "effort: large"]
    max: 50
    target: "*"
  add-comment:
    max: 50
    target: "*"
---
```

권한은 모두 read이고, 쓰기는 safe outputs에 허용된 라벨 세 개와 코멘트로만 가능하다. 본문 프롬프트는 "You are an AI agent that estimates the implementation effort for GitHub issues in the JairoSVG project"로 시작해 아키텍처(`Surface.java`는 `Graphics2D` 기반 중앙 렌더링 엔진, `Defs.java`는 그라디언트 등 정의 요소, `ShapeDrawer`·`PathDrawer`·`TextDrawer`는 정적 드로어, `Node.java`는 CSS cascade를 가진 SVG DOM 래퍼, `Helpers.java`는 단위·변환·경로 정규화)를 설명한다. 새 이슈로 트리거되면 제목과 본문을 읽고, 기존 Java2D API와 얼마나 맞는지, 새 알고리즘 작업량, 영향받는 파일·클래스 수, 비슷한 패턴이 코드베이스에 있는지를 따져 라벨을 정확히 하나 붙이고 2~4문장 코멘트로 근거를 설명한다. `/effort` 코멘트로 트리거되면 코멘트가 `/effort`로 시작하는지(대소문자 무시) 확인하고, 이미 effort 라벨이 있는지 본 뒤 같은 분석을 한다.

처음에는 동작하지 않는 것처럼 보였다("call security, get this guy out of stage"라는 농담). Borges는 몇 주 전 이슈 "Sub-region mask buffers in paintMask() #154"에 `effort: medium` 라벨과 코멘트("Effort estimate: `effort: medium`", "Generated by Effort Labeler for issue #154")가 붙은 결과를 대신 보여 줬다. 이슈 목록의 성능 관련 이슈들("perf: Stroke styles 3.4% slower than JSVG" 등)에도 `effort: medium`이 붙어 있었다. Agents 탭의 세션 목록(Active 56건)도 훑었다.

청중(Richard)의 지적으로 Actions를 다시 확인해 보니, 이슈 생성으로 트리거된 Effort Labeler #50은 in progress, `/effort` 코멘트로 트리거된 #51은 이전 Effort Labeler 실행이 끝나기를 기다리는 pending 상태(concurrency)였다. 실행이 끝난 뒤 job은 `pre_activation` → `activation` → `agent` → `safe_outputs` → `conclusion` 순으로 성공했고, 통계는 Turns 4, Tools 4/4 succeeded, 토큰 96,091(입력 95,156 / 출력 935)이었다. safe outputs 요약에는 메시지 2건 처리, "Add Labels – Success"(Labels: `effort: small`), "Add Comment – Success"가 찍혔다.

![Effort Labeler가 이슈 #164에 붙인 effort: small 라벨과 코멘트](../slides/48_ojnrQBcXDik/31m40s.jpg)

결국 이 이슈에는 `effort: small` 라벨(Borges는 말로 "very small"이라고 표현했다)과 코멘트가 붙었다. 코멘트 요지는 이렇다. 렌더링된 출력을 흑백으로 바꾸는 것은 렌더링이 끝난 뒤 `BufferedImage`에 Java2D의 `ColorConvertOp`와 `ColorSpace.CS_GRAY`를 적용하는 단순한 후처리이고, CLI 플래그(예: `--grayscale`) 추가와 몇 줄의 이미지 변환 코드가 필요하며 CLI 클래스와 `ConversionBuilder`만 건드릴 가능성이 높고, SVG 렌더링 파이프라인은 바꿀 필요가 없다.

이 데모는 수동 슬래시 명령으로 트리거했지만, 빌드 실패, 다른 사용자의 코멘트, 정기 cron 등 무엇으로든 트리거할 수 있다.

## 데모 4: `/fleet`로 병렬 에이전트 실행 [31:20]

`copilot` 실행 후 `/resume`으로 to-do 앱 세션을 이어받아 `/fleet`을 시연한다. fleet은 하나의 프롬프트를 받아 에이전트가 작업을 분해하고 여러 코딩 에이전트를 병렬로 돌리는 모드다(CLI 설명: "Enable fleet mode for parallel subagent execution").

배경으로 Borges의 **Java Evolved** 프로젝트(`javaevolved.github.io`, "Java has evolved. Your code can too.")를 소개한다. Java 8 이전 방식(OLD)과 현대 Java 방식(MODERN)의 코드를 나란히 보여 주는 매우 가벼운 정적 사이트로, 화면 기준 "113 modern patterns · Java 8 → Java 25"를 담고 있다. 첫 화면은 getter·`equals`·`hashCode`를 손으로 쓴 `Point` 클래스와 `public record Point(int x, int y) {}`의 비교이고, compact canonical constructor, compact source file(`void main() { IO.println("Hello, World!"); }`, JDK 25+), default interface method, anonymous class에서의 diamond, sealed class 덕분에 `default`가 필요 없는 exhaustive switch(JDK 21+), flexible constructor bodies, guarded patterns with `when` 같은 비교가 담겨 있다. 이 사이트의 다국어화에 `/fleet`을 썼다. 여러 언어로 번역하라고 하자 언어마다 하나씩 병렬 에이전트가 떠서 영어 콘텐츠를 번역했고, 현재 언어 선택 메뉴에는 English, Deutsch, Español, Português (Brasil), 中文(简体), العربية, Français, 日本語, 한국어, বাংলা, Italiano, Polski, Türkçe가 있다.

아랍어를 굳이 언급한 이유를 묻자 청중이 "right to left"라고 답했다. Borges는 몰랐지만 AI는 알고 있어서 RTL용 CSS까지 만들었다. 다만 코드 블록까지 RTL로 뒤집는 버그가 있어 "코드는 RTL로 하지 말라"고 다시 지시해야 했다. 이 작업에는 Opus 대신 더 빠르고 싼 Sonnet을 썼고, 기본적인 번역 도구로 확인했을 때 정확도가 높았다고 한다.

라이브 데모 프롬프트는 `/fleet translate the UI to Portuguese and Spanish`였다. Borges는 국제화 방식에 대한 명세를 먼저 쓰는 편이 좋았을 거라고 인정했다. 에이전트는 먼저 기존 todo 항목과 `index.html`, `src/main/resources` 디렉터리를 확인한 뒤 "(1) i18n 설정 + 메시지 번들, (2) 템플릿을 메시지 키로 수정, (3) 언어 전환기 + CSS로 나누되, 설정이 먼저 끝나야 템플릿과 전환기를 병렬로 진행할 수 있다"는 의존 관계를 정리했다. 그리고 todo 10개 항목을 만들어 작업을 다음처럼 분해했다.

- i18n 구성 추가(Spring i18n config)
- 메시지 property 파일 생성(message bundles)
- Thymeleaf 템플릿을 i18n을 쓰도록 수정
- 언어 전환기 CSS 추가
- 빌드 및 테스트

먼저 메시지 번들(`agent_id: message-bundles`)과 Spring i18n 구성을 맡은 백그라운드 에이전트 두 개가 돌고("Two agents dispatched in parallel"), 둘이 끝나면 템플릿과 CSS 업데이트를 디스패치한다. 시작할 때 `--yolo`를 빠뜨려 `messages.properties` 편집 여부를 묻는 권한 질문(Yes / 이 디렉터리에서는 다시 묻지 않기 / No)이 나오자 `/yolo`로 전환했다. 생성 중이던 `messages.properties`에는 다음과 같은 키가 보였다.

```properties
todo.add=Add
todo.empty=... No todos yet. Add one above!
todo.delete=Delete
todo.created=Created:
todo.completed=Completed:
lang.en=EN
lang.pt=PT
lang.es=ES
lang.label=Language:
```
 이후 브라우저에서 EN/PT/ES 언어 전환기가 달린 to-do 앱이 확인됐다.

## Copilot CLI와 코딩 에이전트 기능 정리 [36:40]

CLI 설치는 `npm install -g @github/copilot` 후 `copilot`을 실행하면 된다. 슬라이드에 정리된 CLI 슬래시 명령은 다음과 같다.

| 명령 | 설명 |
|---|---|
| `/agent` | 커스텀 에이전트로 전환 |
| `/model` | 사용 가능한 모델 보기·선택 |
| `/mcp` | MCP 서버 관리 |
| `/yolo` | 모든 권한 허용 |
| `/diff` | 디렉터리 내 변경 검토 |
| `/skills` | skill 관리·호출 |
| `/plan` | 코드 작성 전에 구현 계획 수립(변경 없음) |
| `/cwd` 또는 `/cd` | 세션 중 작업 디렉터리 변경 |
| `/reset-allowed-tools` | 도구 권한 초기화 |
| `/context` | 토큰 사용량과 컨텍스트 윈도 정보 |
| `/review` | 변경 분석 코드 리뷰 |
| `/plugin` | 플러그인 관리·설치 |

`/context`는 현재 세션에서 컨텍스트 윈도가 얼마나 차 있는지 알려 주므로 유용하다고 강조했다. 셸 명령을 알고 있다면 프롬프트 대신 `!`로 bash 모드에 들어가 바로 실행할 수 있다는 점은 Q&A에서 시연됐다.

github.com 쪽 코딩 에이전트 기능도 정리한다.

- **기존 PR 수정 요청**: 새 PR을 여는 데 그치지 않고, 기존 PR에서 `@copilot`을 멘션하면 해당 PR을 수정한다.
- **커스텀 에이전트 공유**: 저장소에 정의한 특화 에이전트(`agent.md`)는 VS Code, CLI, github.com 어디서든 같은 정의로 쓰인다.
- **Agent HQ**: 에이전트 세션을 한곳에서 관리·모니터링·조종·리뷰한다. 세션을 오가며 변경을 보고 진행을 추적하고 필요하면 방향을 수정한다.
- **Copilot code review**: Copilot이 코드를 리뷰하고, 그 결과를 코딩 에이전트에 넘겨 구현하게 한다.
- **`copilot-setup-steps.yml`**: `.github/workflows/copilot-setup-steps.yml`이라는 특별한 GitHub Actions 워크플로 파일로 에이전트 시작 전 환경을 미리 구성한다. 앞 데모에서 Java 17 문제를 해결하는 방법이 이것이다. 슬라이드의 예시 골격은 다음과 같다.

```yaml
name: "Copilot Setup Steps"

# Automatically run the setup steps when they are changed
# Allows for streamlined validation,
# and allow manual testing through the repository's "Actions" tab
on:
  workflow_dispatch:
  push:
    paths:
      - .github/workflows/copilot-setup-steps.yml
  pull_request:
    paths:
      - .github/workflows/copilot-setup-steps.yml

jobs:
  # The job MUST be called `copilot-setup-steps`
  # otherwise it will not be picked up by Copilot.
  copilot-setup-steps:
    runs-on: ubuntu-latest
    # Permissions set just for the setup steps
    # Copilot has permissions to its branch
    permissions:
      # To allow us to clone the repo for setup
      contents: read
    # The setup steps - install Python and our dependencies
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      - name: Set up Python
        ...
```

- **GitHub Mobile**: 모바일 앱에서 이슈를 할당하고, PR 리뷰를 요청하고, 새 프로젝트를 만들 수 있다. 모델 선택 화면에는 Auto(1x), Claude Opus 4.6(3x), Claude Sonnet 4.5(1x), GPT-5.1-Codex(1x), GPT-5.2-Codex-Max(1x)가 보인다. Borges는 한 달 전 밋업에서 자기 발표 직전에 데모 버그가 생각나 휴대폰으로 이슈를 만들어 Copilot에 할당했고, 앞 발표를 듣는 동안 고쳐졌다는 경험을 들려줬다.

### Agentic Workflows 구성 방법 [38:45]

![GitHub Agentic Workflows (Technical Preview)](../slides/48_ojnrQBcXDik/39m10s.jpg)

GitHub Agentic Workflows는 technical preview이며, GitHub Actions와 SWE 에이전트를 CLI를 통해 안전하게 결합한다. 앞선 슬라이드에 따르면 Agentic Workflows를 쓰면 CI/CD가 맥락을 이해하고(저장소, 이슈, PR 등을 읽음), 미리 정한 조건이 아니라 맥락에 따라 무엇을 할지 결정하고, GitHub 기본 요소가 아니라 개념을 이해하며 방향을 유지한다. 지원 AI 엔진으로는 Copilot, Claude, OpenAI, Gemini 계열로 보이는 아이콘 네 개가 표시됐다. 예시 화면은 "더 나은 설치 안내를 추가해 달라"는 이슈에 github-actions 봇이 "정확하고 유용한 내용을 쓰려면 몇 가지 정보가 더 필요하다"며 프로젝트 목적 등을 되묻는 코멘트다.

- 전제 조건: AI 계정(기본은 GitHub Copilot), write 권한이 있는 GitHub 저장소, GitHub Actions 활성화, GitHub CLI(`gh`) v2.0.0 이상, Linux·macOS·WSL을 쓰는 Windows
- 설치: `gh extension install github/gh-aw`
- 주요 명령

```bash
gh aw init                 # Set up a new repository
gh aw new my-workflow      # Create your first workflow
gh aw compile              # Compile all workflows
gh aw run my-workflow      # Execute a workflow
gh aw logs my-workflow     # View execution logs
gh aw audit <run-id>       # Debug a failed run
```

github.com에서도 설정할 수 있지만 CLI 쪽이 간단하다. YAML 헤더와 마크다운 프롬프트로 된 워크플로 파일을 사람이 직접 쓸 필요도 없다. "매일 밤, 또는 코멘트나 슬래시 명령이 들어올 때 이런 일을 하는 agentic workflow를 만들어 줘"라는 프롬프트를 주고, 생성된 워크플로가 의도대로인지 검토하면 된다.

그다음 `gh aw compile`이 YAML 헤더가 붙은 MD 파일을 GitHub Actions 형식의 YML 파일로 변환한다. 생성된 파일에는 코드가 많이 들어 있고, 손대지 말아야 한다. 그 안에 Copilot CLI가 해서는 안 되는 일을 못 하게 막는 보안 가드레일이 들어 있기 때문이다. safe outputs도 그 일부다. Borges는 이를 "어떤 종류의 사고, AI식 추론이 필요한 CI/CD 자동화"라고 표현한다.

## Copilot SDK for Java 발표 [40:53]

키노트에서 발표된 **공식 GitHub Copilot SDK for Java**(`aka.ms/copilot-sdk-java`)는 Copilot CLI 에이전트를 SDK로 다루는 방법이다. 프롬프트나 셸 스크립트로 Copilot CLI를 호출하는 대신, 코딩 에이전트를 자기 애플리케이션이나 도구에 통합한다. SDK도 내부적으로는 Copilot CLI와 통신하므로 CLI가 설치되어 있어야 한다. 모델을 지정할 수도 있고 auto 모델에 맡길 수도 있다. 지원 언어는 Node.js/TypeScript, Python, .NET, Go, Java다.

![When to use the Copilot SDK vs. Copilot CLI?](../slides/48_ojnrQBcXDik/41m40s.jpg)

CLI를 쓸 때:

- 터미널에서 대화형으로 작업하는 개발자
- 바로 쓸 수 있는 코딩 어시스턴트가 필요할 때
- 파일 변경·셸 명령에 사람의 승인(human-in-the-loop)이 필요할 때
- 디버깅, 코드 탐색, 간단한 수정 같은 임시 작업

SDK를 쓸 때:

- AI 에이전트 기능이 필요한 애플리케이션을 만들 때
- 세션, 이벤트, 도구 실행을 프로그래밍 방식으로 제어하고 싶을 때
- 제품·서비스에 agentic workflow를 내장할 때
- 자동화 파이프라인(CI/CD, 배치 처리, 예약 작업)을 만들 때
- 에이전트가 내 코드를 콜백하는 커스텀 도구가 필요할 때
- 대화형 프롬프트가 아닌 자체 권한 시스템과 통합할 때
- 대상: 취미 개발자, 사내 도구 팀, 앱 개발자, 플랫폼 개발자

요약하면 지금까지의 데모가 CLI의 영역이고, 특정 사용 사례를 애플리케이션·도구·프로세스의 일부로 반복 가능하게 자동화하려면 SDK를 쓴다. 예시로는 브라우저 플러그인, Office 플러그인이 있고, 한 Microsoft 엔지니어가 만든 PowerPoint용 Copilot 플러그인은 PowerPoint 자체의 Copilot 지원보다 잘 동작한다고 한다. 화면에는 저장소를 Day 1 온보딩 키트로 바꿔 주는 `repo-bootcamp` CLI와, 저장소를 AI용으로 준비시키는 TUI 도구 "Primer" 예시가 나왔다.

함께 제시된 "GitHub Copilot in your workflow" 슬라이드는 실무 적용 영역을 여섯 가지로 묶는다. 온보딩(Copilot Chat으로 코드베이스 요약), 단위 테스트(Copilot CLI로 테스트 자동 생성), CI/CD(커밋 메시지·PR 요약 자동화), 보안(취약점 탐지·수정), 코드 리뷰(PR 리뷰, 개선 제안, 잠재 문제 표시), AI 앱 구동(Copilot SDK와 CLI로 AI 기반 앱 제작)이다.

## 데모 5: JMeter용 Copilot 채팅 플러그인 [43:02]

JMeter는 부하 테스트 도구다. 예를 들어 HTTP API에 5분 동안 초당 200건의 요청을 보내 동작을 확인한다(HTTP 외에도 할 수 있는 일이 훨씬 많다). Borges는 Copilot SDK for Java로 Apache JMeter(5.6.3)에 Copilot 채팅 경험을 넣은 플러그인을 만들었는데, 오랫동안 테스트하지 않아 아마 안 될 것이고, 그러면 Copilot으로 고치면 된다고 말하며 시작했다.

먼저 수동으로 테스트 계획을 만드는 과정을 보여 준다.

1. 빈 Test Plan에 Thread Group을 추가해 사용자 10명, 루프 5회로 설정한다.
2. HTTP Request sampler를 추가해 `http://localhost:8080`, 경로 `/`(할 일 목록 조회)로 설정한다. 대상은 앞서 만든 to-do 앱이다.
3. 리스너로 View Results Tree, Aggregate Graph, Summary Report를 추가한다.
4. 실행 결과 총 50건 요청, 초당 약 57건으로 모두 정상이었다.

이 과정이 얼마나 번거로운지 보여 준 뒤 Tools > Copilot Chat을 열었다. 이 플러그인의 코드는 Copilot이 만들었고 Borges는 한 줄도 모른다고 한다. 예상대로 에러가 났다.

```
java.util.concurrent.CompletionException: java.lang.RuntimeException: SDK protocol version mismatch: SDK expects
version 2, but server reports version 3. Please update your SDK or server to ensure compatibility.
    at com.github.copilot.sdk.CopilotClient.lambda$startCore$1(CopilotClient.java:187)
    ...
Caused by: java.lang.RuntimeException: SDK protocol version mismatch: ...
    at com.github.copilot.sdk.CopilotClient.verifyProtocolVersion(CopilotClient.java:334)
```

![SDK 프로토콜 버전 불일치 에러](../slides/48_ojnrQBcXDik/46m55s.jpg)

터미널 로그에는 이 예외 직전에 `org.apache.jmeter.copilot.CopilotChatService getAvailableModels`가 "WARNING: Failed to fetch models from API, using default"를 남긴 것도 보인다. 플러그인이 오래된 Copilot SDK를 쓰고 있어 Copilot CLI(v1.0.7)의 프로토콜 버전과 맞지 않았던 것이다. `copilot-extension` 프로젝트 디렉터리에서 `copilot --yolo`를 실행하고 "update to the latest available copilot SDK version"이라고 요청했지만, Playwright MCP 서버 연결이 지연되고 남은 시간이 5분뿐이라 스크린샷으로 대체했다.

![JMeter Copilot 플러그인 README 스크린샷](../slides/48_ojnrQBcXDik/49m00s.jpg)

정상 동작 시 흐름은 이렇다. JMeter 안의 Copilot 채팅에 "이 URL에 대해 사용자 X명, 시간 X, 스레드 X로 테스트 계획을 만들어 달라"고 하면 JMX XML을 생성하고, **Load to Test Plan** 버튼으로 JMeter UI에 바로 불러온다. 스크린샷에는 "JSONPlaceholder Todos Load Test – 5 Users, 50 RPS"라는 테스트 계획 생성 메시지, `ConstantThroughputTimer`의 throughput 속성을 `doubleProp`에서 `stringProp`으로 바꿨다는 수정 설명, "Test plan loaded successfully!" 메시지가 보인다. ChatGPT 같은 곳에서 JMX 파일을 만들어 불러오는 것도 가능하지만, 핵심은 사용자가 다른 곳에 갈 필요 없이 애플리케이션 안에 그 경험을 통합하는 것이다. 플러그인은 JMeter의 파일 로드 API를 직접 호출한다.

흥미로운 일화도 있다. 처음 이 플러그인을 실행했을 때, Copilot SDK가 자기가 JMeter 설치 폴더 안에서 돌고 있다는 것을 알아채고 지시하지도 않았는데 JMeter CLI를 실행해 엔드포인트를 실제로 테스트하고 결과를 보여 줬다. 지시는 아니었지만 의도("이 엔드포인트를 테스트하고 싶다")는 맞췄던 셈이다. 그래서 코드 안의 system prompt를 "테스트를 바로 실행하지 말고 테스트 계획만 생성하라"는 식으로 더 구체적으로 바꿔야 했다.

Borges는 CLI에서 IDE, github.com, 그리고 자체 도구와 애플리케이션 커스터마이징까지 이어지는 경험이 GitHub Copilot과 github.com으로 가능하다며 발표를 마무리했다.

## Q&A [50:32]

**Q. (일주일 전에 써 봤는데) 이슈를 웹 UI 대신 CLI에서 만들고 할당할 수 있나?**
Borges는 to-do 앱 저장소에서 바로 시연했다. 먼저 `!`로 bash 모드에 들어가 `git checkout main`을 실행했지만(프롬프트로 "main 브랜치로 돌아가"라고 해도 된다), 대기 중인 변경 파일 때문에 전환되지 않았다. 이어서 "create issues for translating to Arabic, French and German, one issue each"라고 요청하자 코딩 에이전트가 GitHub CLI를 호출해 언어별로 이슈를 하나씩 만들었다. 할당도 프롬프트에 "그리고 너 자신에게 할당해" 식으로 덧붙이면 된다고 답했다.

번역 결과를 확인할 시간은 없어서, 궁금하면 Microsoft 부스로 오라는 말로 세션이 끝났다.

## 정리

- Copilot은 IDE, CLI, github.com, 모바일, CI(Agentic Workflows), 자체 애플리케이션(SDK)까지 같은 에이전트를 여러 진입점에서 쓰는 방향으로 확장되고 있다. 아이디어는 CLI에서 시작하고, 정해진 작업은 이슈로 클라우드 에이전트에 맡기는 흐름이 발표자의 실제 작업 방식이다.
- 클라우드 코딩 에이전트에는 작고 구체적인 이슈를 맡기는 편이 효과적이다. 기본 이미지는 Java 17이므로, Java 21·25 프로젝트라면 `.github/workflows/copilot-setup-steps.yml`로 JDK를 먼저 설치해야 테스트가 깨지지 않는다.
- YOLO 모드나 Agentic Workflows처럼 권한을 넓히는 기능은 Docker sandbox, safe outputs 같은 가드레일과 함께 써야 한다. `gh aw compile`이 생성한 YML은 보안 장치가 들어 있으므로 직접 수정하지 않는다.
- MCP 도구는 많을수록 좋은 것이 아니다. 작업마다 필요한 도구만 켜는 편이 에이전트 성능에 낫다. `/context`로 컨텍스트 사용량도 확인할 수 있다.
- Copilot SDK for Java는 Copilot CLI를 백엔드로 쓰므로 SDK와 CLI의 프로토콜 버전을 맞춰야 한다. 데모의 JMeter 플러그인은 버전 불일치로 실패했다.
- SDK로 도구에 에이전트를 넣을 때는 system prompt로 행동 범위를 명확히 제한해야 한다. 그렇지 않으면 JMeter 사례처럼 에이전트가 사용자의 의도를 넘어 실제 부하 테스트를 실행할 수 있다.
