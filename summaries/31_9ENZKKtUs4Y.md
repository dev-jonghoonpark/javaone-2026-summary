---
index: 31
id: 9ENZKKtUs4Y
title: "How Agentic Coding Can Help You Migrate Java Applications Faster"
title_ko: "에이전틱 코딩으로 Java 애플리케이션 마이그레이션 가속하기"
speakers: ["Mahdi Kefayati (Oracle)", "Saoud Rizwan (Cline)"]
type: talk
category: ai
tags: ["Agentic Coding", "Cline", "Java Migration", "Skills", "Context Engineering", "Oracle Code Assist"]
tldr: "Java 버전 업그레이드는 지식 집약적인 작업이지만, 마이그레이션 지식을 skill로 캡슐화하고 조직별 규칙을 층층이 얹은 코딩 에이전트가 발견-계획-리팩터링-현대화-검증 흐름을 대신 수행할 수 있다."
---

## 한눈에 보기
Oracle Code Assist 팀의 Mahdi Kefayati와 오픈소스 코딩 에이전트 Cline의 CEO Saoud Rizwan이 함께 진행한 세션이다. Java 업그레이드는 보안·성능·단순성을 얻을 기회지만, 수백 개 의존성과 조직 고유 패턴 때문에 늘 큰 비용이 들었다. 발표자들은 LLM의 추론 능력과 agent harness의 context 관리, 특히 필요할 때만 로드되는 skill이 이 비용을 크게 낮춘다고 주장한다. JEP, 공식 블로그, 마이그레이션 가이드 같은 범용 지식에 조직·저장소 수준 규칙과 검증 도구를 더한 다층 skill을 만들어 두면 에이전트가 discover, plan, refactor, modernize, validate 단계를 수행한다.

## 주요 내용
### 왜 업그레이드가 중요하고 왜 어려운가 [01:06]
- 업그레이드는 단순한 KTLO(keep the lights on)가 아니다. 보안, 성능, 단순화, virtual threads 같은 현대적 패턴을 도입하고 기술 부채를 줄일 기회다
- 어려운 이유는 생태계 의존성이다. barebone 서비스도 500개가 넘는 의존성을 가지며, breaking change와 미지의 위험이 있다
- OCI처럼 Java로 돌아가는 대규모 조직에서는 Java 8에서 17로의 이동만 해도 막대한 엔지니어링 리소스가 들었다
- 핵심 질문은 "작업을 마쳤을 때 정말 100% 끝났다고 신뢰할 수 있는가"와 "성능 이점을 실제로 얻었는가"다

### AI 보조 개발의 변화 [05:19]
- Claude Code가 나온 지 1년밖에 안 됐을 만큼 변화 속도가 빠르다. autocomplete 수준을 넘어 코드베이스를 이해하고 추론한다
- fine-tuning 없이 코드 구조를 보고 판단한다. regex 기반의 결정 트리 대신 목표 지향 작업("테스트 커버리지를 80%로 올려라")을 맡길 수 있다
- 마이그레이션의 source of truth는 JEP(헌법)이고, Java 팀 블로그와 마이그레이션 가이드(해석)가 그 위에 있다. 이를 실제 코드베이스에 겹쳐 적용해야 한다
- 프레임워크: 여러 지식 소스 결합, context 관리, 올바른 변환 적용, 빌드와 성능 검증. 단순 호환이 아니라 새 기능의 이점을 실제로 얻는 것이 목표다

### Oracle Code Assist와 Cline [11:41]
- Oracle Code Assist는 모델 비종속(model agnostic) 내부 플랫폼이다. Fusion, Database, OCI 등이 사용하며 라이선스 검사와 prompt injection 방어 같은 거버넌스를 포함한다
- Cline은 오픈소스 에이전트로 VS Code, JetBrains, 터미널을 지원하고 v2에서 ACP를 지원한다. 맥락 관리는 rules, skills, workflow, memory의 여러 계층으로 이루어진다
- "LLM이 뇌라면 agent는 그것을 감싸는 harness"

### Context engineering과 skill [14:50]
- Claude 3.5 Sonnet 이후 모델이 Q&A 형식을 넘어 자율적인 단계별 작업을 할 수 있게 됐다. Cline은 IDE, 터미널 출력, linter 오류, OS 정보 같은 "이야기"를 모델에게 들려주는 방식이다
- 사용자들이 rules markdown에 마이그레이션, QA, 배포 지침까지 몰아넣으면서 context가 희석됐다. 이를 해결한 것이 on-demand로 로드되는 skill이다
- GPT-5.4에 대한 OpenAI 자체 벤치마크: 8~10K 토큰에서는 약 97% 성능이지만 50만~100만 토큰에서는 약 37%로 떨어진다
- 요청 구조: system prompt, tools schema, 사용 가능한 skill 목록과 설명. "Java 11에서 21로 마이그레이션" 요청이 오면 모델이 load skill 도구로 Java migration skill을 불러온다
- skill은 특정 에이전트에 묶이지 않는 공통 primitive라서 다른 코딩 에이전트에서도 재사용할 수 있다

### 다층 마이그레이션 skill 설계 [25:18]
- 기반: Java 팀 관점의 API, 의존성, 설정 변경 지식과 단계별 가이드
- 그 위에 조직 규칙(Spring Boot, Helidon 등 사내 사용 방식), 저장소 단위 규칙("이 모듈은 건드리지 말 것"), 자체 검증 도구를 얹는다
- NetSuite처럼 자체 빌드·검증 CLI가 있다면 runbook처럼 자연어로 skill에 적어 두면 된다. 별도 DSL은 필요 없다
- 빌드 환경에 대한 가정(리전, CI/CD 환경)도 명시해야 한다

### 실행 흐름: Discover → Plan → Refactor → Modernize → Validate [30:36]
- Discover: Java 버전 감지, 의존성 파악, 웹에서 호환 버전 검색, deprecated 클래스 사용처 탐색
- Plan: JEP 정보를 바탕으로 파일 단위의 상세 계획을 사전에 보여 준다. 사람은 시니어 엔지니어처럼 검토하고 조정한다
- Refactor: 몇 개 파일을 고치든 diff 검토가 핵심이다. 먼저 의존성을 업그레이드해 깨지지 않음을 확인하고, 그다음 새 언어 기능으로 현대화한다
- Validate: 빌드 실패 시 에이전트가 오류를 보고 스스로 고친다. 테스트 통과와 동작 검증까지 하고, 통합 테스트 커버리지가 부족하면 에이전트로 보강한다. 하위 환경 배포까지 맡길 수도 있다

### Q&A: 도구와 의존성 관리 [35:49]
- 내부 skill은 대부분 markdown이다. JFR 등 기존 Java 도구는 LLM이 이미 잘 다룬다
- 의존성은 중앙 팀이 버전별 BOM을 발행하고, 에이전트는 호환 BOM을 찾아 쓰는 방식으로 운영한다
- "MCP is dead, long live bash" 논쟁에 대해서는, 신뢰할 신호를 주는 결정적 도구가 있으면 쓰되 모든 것에 MCP나 skill을 억지로 씌우지 말라고 답했다

## 인상적인 포인트
- 컨텍스트 길이에 따른 성능 저하 수치(약 97%에서 37%)를 근거로, rules 파일에 모든 걸 넣지 말고 skill로 분리하라고 강조했다
- "If the LLM is the brain, the agent is the harness around it."
- 스킬은 엔지니어에게 주는 매뉴얼과 같다. 다른 점은 그 엔지니어가 GPU로 토큰을 생성한다는 것뿐이다
- 빌드가 깨지면 에이전트가 오류를 읽고 다시 고치기 때문에, 모델 품질이 다소 떨어져도 결과는 쓸모 있는 쪽으로 수렴한다

## 실무 적용 포인트
- 사내 업그레이드 runbook을 그대로 마이그레이션 skill로 옮기고, 조직·저장소별 규칙과 검증 명령을 별도 계층으로 추가한다
- 항상 필요한 규칙만 rules에 두고 마이그레이션처럼 가끔 쓰는 지식은 skill로 분리해 context를 작게 유지한다
- 의존성 업그레이드와 언어 기능 현대화를 단계로 나누고, 단계마다 빌드와 테스트를 통과시킨다
- 마이그레이션 전에 에이전트로 통합 테스트 커버리지부터 높여 동작 검증의 안전망을 확보한다
