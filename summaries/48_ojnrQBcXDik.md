---
index: 48
id: ojnrQBcXDik
title: "Copilot in Your Java Tooling: From CLI to SDK to Plugins"
title_ko: "Java 도구 속의 Copilot: CLI에서 SDK, 플러그인까지"
speakers: ["Bruno Borges (Microsoft)"]
type: talk
category: ai
tags: ["GitHub Copilot", "Copilot CLI", "Copilot SDK for Java", "Agentic Workflows", "Coding Agent", "JMeter"]
tldr: "GitHub Copilot을 IDE, CLI, github.com 클라우드 에이전트, GitHub Agentic Workflows, 그리고 새로 발표된 Copilot SDK for Java로 개발 생명주기 전반에 녹이는 방법을 라이브 데모로 보여 준다."
---

## 한눈에 보기
Microsoft의 Bruno Borges가 "prompt once, agents everywhere"라는 구호 아래 GitHub Copilot을 Java 개발 전 과정에 쓰는 방법을 소개한다. IDE의 채팅·코드 완성·agent mode에서 시작해 Copilot CLI로 Spring Boot 앱을 몇 분 만에 생성하고, github.com 이슈를 클라우드 코딩 에이전트에 할당해 PR을 받고, GitHub Actions 안에서 Copilot을 돌리는 agentic workflow를 시연한다. 마지막으로 JavaOne에서 발표된 Copilot SDK for Java로 JMeter에 Copilot 채팅 플러그인을 넣은 사례를 보여 주며, 반복 가능한 자동화가 필요할 때는 CLI보다 SDK를 쓰라고 정리한다.

## 주요 내용
### Copilot이 동작하는 곳 [00:02]
- AI는 pair programmer를 넘어 에이전트가 팀원이 되는 hybrid team으로 가고 있음
- github.com(이슈를 Copilot에 할당 → PR 생성), VS Code·Visual Studio·IntelliJ·Eclipse·Xcode, Copilot CLI(Claude Code와 유사한 경험), Slack·Teams, Azure DevOps, Linear·Jira
- Claude, OpenAI GPT/Codex, Gemini 모델을 고를 수 있고, 프롬프트에 따라 적합한 모델로 라우팅하며 할인도 주는 auto 모델 제공
- Copilot SDK는 Node.js/TypeScript, Python, .NET, Go에 이어 Java 지원. CLI가 설치돼 있어야 하며 SDK가 CLI와 통신

### IDE 경험과 커스터마이징 [04:18]
- 채팅, 코드 완성, 한 줄 수정 패턴을 파일 전체에 제안하는 next edit suggestions, agent mode
- Javadoc 작성이나 null 관련 어노테이션 추가 같은 특화 custom agent, 마크다운으로 정의하는 slash command(예: /review-docs), prompt file, custom instructions. 커뮤니티 공유 저장소 awesome-copilot
- MCP 지원. 도구가 너무 많으면 에이전트가 혼란스러워지므로 작업별로 도구를 선택적으로 켜고 끄기
- 작업을 백그라운드(로컬 또는 github.com)로 위임해 나중에 결과 검토. JetBrains, Eclipse에도 VS Code와 같은 기능을 순차 도입 중
- GitHub Copilot app modernization: OpenRewrite 레시피 같은 결정적 도구와 에이전트를 조합해 Java 8→21 마이그레이션, 빌드 파일·API 업데이트, 의존성 버전 검증

### Copilot CLI 데모 [11:43]
- 아이디어는 CLI에서 시작하고, 직접 손댈 때는 IDE, 형태가 잡히면 github.com 클라우드 에이전트로 넘기는 워크플로
- --yolo 플래그는 모든 권한을 주는 모드로, Docker sandbox 안에서 쓰라고 권고(발표자는 일부러 밖에서 실행)
- "Java 25 Spring Boot to-do 앱 만들어 줘": 설치된 Java 25 감지, H2+JPA+Thymeleaf 선택 등 가정을 스스로 세우고 몇 분 만에 앱 실행. Claude Opus 4.6 사용
- gh CLI로 저장소를 만들고 push까지 수행

### github.com 클라우드 코딩 에이전트 [18:13]
- "to-do에 timestamp가 없다" 이슈를 Copilot에 할당 → GitHub Actions와 같은 컨테이너 환경에서 작업, Playwright MCP 서버가 기본 탑재돼 UI 스크린샷까지 PR에 첨부
- 기본 이미지가 Java 17이라 Java 25 프로젝트 테스트가 실패: YAML로 환경을 커스터마이즈해 다른 JDK를 설치해야 한다는 교훈
- code review 에이전트가 createdAt null 체크 누락 등을 지적. CLI에서 "PR 2 체크아웃해서 로컬 실행"으로 바로 검증

### GitHub Agentic Workflows [24:50]
- GitHub Actions 안에서 Copilot CLI에 프롬프트를 실행시키는 워크플로. 예: 이슈 생성이나 /effort 댓글에 반응해 small/medium/large 라벨과 코멘트를 다는 effort labeler
- safe outputs로 에이전트가 할 수 있는 일을 라벨·코멘트 추가로 제한
- gh CLI의 aw 확장 사용: 워크플로도 프롬프트로 생성하고, YAML 헤더가 있는 마크다운을 gh aw compile로 보안 가드레일이 포함된 Actions YAML로 변환(생성 파일은 직접 수정하지 않음)
- 데모가 처음엔 안 도는 듯했지만 실제로는 큐에서 실행 중이었고 결과적으로 라벨이 붙음

### /fleet과 병렬 에이전트 [31:20]
- /fleet은 작업을 분해해 여러 서브 에이전트를 병렬 실행. Java Evolved 사이트(Java 8 이전과 최신 Java 코드 비교) 번역에 활용
- 아랍어 번역 시 RTL CSS까지 알아서 처리했지만 코드 블록까지 RTL로 만드는 버그가 있었음. 번역에는 빠르고 저렴한 Sonnet 사용
- 라이브로 to-do 앱 i18n을 /fleet으로 실행: 메시지 번들과 Spring i18n 설정을 백그라운드 에이전트 2개가 병렬 처리
- 기타 CLI 명령: /mcp, /context(컨텍스트 창 사용량), /plan(변경 없이 계획만). agent.md로 정의한 에이전트는 IDE·CLI·github.com 어디서나 동일하게 사용

### Copilot SDK for Java와 JMeter 플러그인 [40:53]
- CLI는 대화형 작업용, SDK는 특정 유스케이스를 애플리케이션·도구 안에서 반복 가능하게 자동화할 때 사용. 예: 브라우저·Office 플러그인(PowerPoint용 Copilot 플러그인 사례)
- JMeter로 수동 테스트 플랜(스레드 그룹, HTTP 샘플러, 리스너)을 만드는 번거로움을 보여 준 뒤, Copilot SDK로 만든 JMeter 내 Copilot 채팅 플러그인 시연
- 오래된 SDK 버전 탓에 CLI 프로토콜 버전 불일치로 실패해 스크린샷으로 대체. 정상 동작 시 자연어로 JMX 테스트 플랜을 생성해 UI에 바로 로드
- 처음엔 에이전트가 JMeter CLI로 테스트를 직접 실행해 버려, 시스템 프롬프트에 "실행하지 말고 플랜만 생성"을 명시해야 했음
- Q&A: CLI에서 gh로 언어별 이슈를 만들고 Copilot에 할당하는 것까지 프롬프트로 가능. !로 bash 명령 직접 실행

## 인상적인 포인트
- "Write once, run anywhere"를 빗댄 "prompt once, agents everywhere"
- 클라우드 에이전트 기본 이미지가 Java 17이라 Java 25 프로젝트 테스트가 실패한 장면 — 에이전트 실행 환경 설정의 중요성
- JMeter 플러그인 코드를 한 줄도 직접 쓰지 않았지만, 에이전트가 의도를 넘어 테스트를 실행해 버려 프롬프트를 조정해야 했다는 경험담
- "Writing and generating code is easy. Maintaining code is the hard part" — 그래서 좁고 구체적인 이슈 단위로 에이전트에 맡긴다는 접근

## 실무 적용 포인트
- 반복 프롬프트는 slash command·prompt file·custom agent로 저장소에 두고 팀과 공유. awesome-copilot을 참고
- 클라우드 코딩 에이전트를 쓴다면 프로젝트의 JDK 버전에 맞게 실행 환경 YAML을 먼저 설정
- 이슈 분류, 라벨링 같은 판단이 필요한 CI 작업은 safe outputs로 권한을 제한한 agentic workflow로 자동화
- 사내 Java 도구에 AI 기능을 넣고 싶다면 Copilot SDK for Java를 검토하되, 에이전트의 행동 범위를 시스템 프롬프트로 분명히 제한
