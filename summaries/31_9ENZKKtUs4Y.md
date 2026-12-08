---
index: 31
id: 9ENZKKtUs4Y
title: "How Agentic Coding Can Help You Migrate Java Applications Faster"
title_ko: "에이전틱 코딩으로 Java 애플리케이션 마이그레이션 가속하기"
speakers: ["Mahdi Kefayati (Oracle)", "Saoud Rizwan (Cline)"]
type: talk
category: ai
tags: ["Agentic Coding", "Cline", "Java Migration", "Skills", "Context Engineering", "Oracle Code Assist"]
tldr: "Java 업그레이드는 지식 집약적인 작업이지만, 마이그레이션 지식을 필요할 때만 로드되는 skill로 캡슐화하고 조직·저장소 수준 규칙을 층층이 얹으면 코딩 에이전트가 발견-계획-영향 분석-리팩터링-현대화-검증 흐름을 대신 수행할 수 있다."
---

## 개요

발표는 두 사람이 나눠 진행했다. 앞부분과 뒷부분은 Oracle Cloud Infrastructure(OCI) 산하 Oracle Code Assist 팀의 Consulting Member of Technical Staff인 Mahdi Kefayati가 맡았다. 그는 약 2년째 Oracle 내부용 코딩 어시스턴트를 만들어 왔다. 중간 부분은 오픈소스 코딩 에이전트 Cline의 CEO Saoud Rizwan이 맡아 Cline이 context를 다루는 방식과 skill 개념을 설명했다. 슬라이드 제목은 "AI-Assisted Java Upgrade"다.

문제의식은 단순하다. Java 업그레이드가 보안·성능·단순성 측면에서 이득이라는 건 누구나 알지만, 수백 개의 의존성과 조직마다 쌓인 고유 패턴 때문에 비용이 너무 크다. OCI 규모에서는 Java 8에서 17로 옮기는 데만 엄청난 엔지니어링 시간이 들었다. 그런데 엔지니어가 그 일을 대부분 하지 않아도 된다면 이야기가 달라진다. 발표자들은 LLM의 추론 능력과 agent harness의 context 관리, 특히 필요할 때만 로드되는 skill이 이 비용을 크게 낮춘다고 주장한다.

구성은 다음과 같다. 업그레이드가 왜 중요하고 왜 어려운지, 무엇이 바뀌었는지, 마이그레이션 지식의 출처가 어디인지 짚은 뒤 Oracle Code Assist 구조를 소개한다. 이어 Cline의 context engineering과 rules에서 skills로 넘어온 과정을 설명하고, 다시 Mahdi가 계층형 Java Migration Skill과 Discover→Plan→Impact Analysis→Refactor→Modernize→Validate 워크플로를 설명한다. 결론은 "업그레이드는 지식 집약적인 일이지만 그 지식을 에이전트에게 넘길 수 있다"이다.

## 왜 업그레이드가 중요한가 [00:55]

첫 슬라이드 "Why This Matters"는 네 가지를 든다.

- 코딩 에이전트가 있는 지금, Java 업그레이드는 더 이상 선택 사항이 아니다
- 오래된 JDK에는 보안 위험이 있다
- 성능 향상을 그대로 버려 두게 된다(performance left on the table)
- 운영 복잡도는 시간이 갈수록 커진다

Mahdi의 논리는 이렇다. 레거시 코드를 업그레이드할지 말지 고민할 수는 있다. 하지만 비용이 거의 들지 않고 성능 이득이 확실하다면 하지 않을 이유가 없다. 핵심 질문은 늘 "오래된 버전으로 만든 시스템에서 virtual threads 같은 새 기능의 이득을 얻으려면 얼마나 드는가"였다. 여러 버전을 동시에 관리하고 레거시와 함께 사는 것 자체가 운영 부담이 되어 팀을 지치게 만든다.

### Upgrade = Opportunity [02:05]

업그레이드는 KTLO(keep the lights on) 차원의 유지보수에 그치지 않는다.

- 단순 유지보수가 아니다
- 보안, 성능, 단순성을 개선한다
- 현대적인 Java 기능을 도입한다
- 장기 기술 부채를 줄인다

모든 애플리케이션은 결국 고객에게 가치를 전달하려고 존재한다. 기술 부채를 갚으면 엔지니어가 더 생산적이고 흥미로운 일에 시간을 쓸 수 있다.

### 왜 업그레이드는 어려운가 [03:05]

![업그레이드가 어려운 네 가지 이유](../slides/31_9ENZKKtUs4Y/03m05s.jpg)

슬라이드는 네 가지를 든다. breaking change와 알 수 없는 위험, 의존성과 프레임워크 호환성, 많은 수작업, 그리고 자신감 부족이다. 애플리케이션은 고립된 조각이 아니라 거대한 생태계 위에서 돌아간다. Mahdi에 따르면 Dropwizard는 아무것도 없는 barebone 서비스에도 의존성이 500개가 넘는다. 이걸 사람이 추적하기는 어렵다.

그는 OCI가 Java 위에서 돌아가고, AWS나 Azure도 사정이 크게 다르지 않을 것이라며 "거의 모든 클라우드는 Linux + Java로 돌아간다"고 했다. 그만큼 시스템을 안정적으로 유지하는 데만 엄청난 노력이 든다. OCI 전체를 Java 8에서 17 정도로 옮기는 데도 막대한 엔지니어링 시간이 들었다(구체적인 수치는 밝히지 않았다).

리더 입장에서는 코드 수정만이 문제가 아니다. 작업이 끝났을 때 정말 100% 끝났다고 얼마나 믿을 수 있는지가 중요하다. 예를 들어 자체 구현을 virtual threads로 바꾸면 성능에는 어떤 영향이 있는지 같은 질문에 답할 수 있어야 한다.

## 무엇이 바뀌었나 [05:10]

슬라이드 "What's Changed"는 AI-assisted development, 코드베이스에 대한 더 나은 이해, Java 진화에 대한 추론 능력, 복잡한 워크플로 자동화를 든다.

Mahdi는 업계 속도부터 강조했다. Claude Code는 나온 지 1년 남짓이고 Cline 같은 에이전트도 Java의 역사에 비하면 아주 새롭다. 1년에 한 번 컨퍼런스에 오는 사이에 핵심 사건이 다섯 개쯤 지나갔을 수 있다. Copilot식 자동완성이 아니라 에이전트가 코드를 쓰는 방식을 아직 경험하지 않았다면, 그리고 에이전트가 쓴 코드를 여전히 한 줄씩 읽고 있다면 속도를 올려야 한다는 것이다.

달라진 점은 세 가지로 정리된다.

- **코드베이스 이해**: fine-tuning이나 학습 파이프라인 없이 그냥 동작한다. 예전 머신러닝처럼 코드를 가져와 학습시키는 단계가 필요 없다.
- **추론**: LLM은 결국 토큰을 생성할 뿐이지만, 다음에 할 일을 토큰으로 "생각"하면서 코드베이스에서 관찰한 구조를 근거로 판단한다. 정해진 decision tree가 없으니 사람처럼 "이 패턴이 보이니 여기에 맞춰야겠다"고 적응한다. 조직마다 다른 snowflake를 일일이 처리할 필요가 없다.
- **유연한 워크플로 자동화**: 예전처럼 정규식으로 모든 변형을 매칭할 필요가 없다. 그래서 단계별로 지시하는 대신 목표를 줄 수 있다. 예를 들어 "테스트 커버리지 80%를 만들어. branch coverage든 method coverage든 상관없으니 커버리지가 없는 곳을 찾아서 끝내"라고 엔지니어에게 하듯 맡기면 된다.

## 마이그레이션 지식의 출처 [08:05]

![Sources of Truth](../slides/31_9ENZKKtUs4Y/08m05s.jpg)

Java 마이그레이션에는 진실의 원천이 여러 개 있다.

- **JEPs(공식 명세)**: 커뮤니티가 Java에 무엇을 넣을지 결정하는 과정이고, 가장 유용한 명세다. 하지만 모든 것이 거기 담겨 있지는 않다. Mahdi는 JEP를 "헌법"에, 나머지를 해석과 행정명령에 비유했다.
- **inside.java(큐레이션된 인사이트)**: 기능의 의도를 설명한다.
- **Java 팀 블로그**: 새 버전이 나올 때마다 무엇이 새로운지, 어떻게 업그레이드하는지 현장 전문가들이 쓴 실전 가이드다.
- **마이그레이션 가이드**: 실행 가능한 단계를 준다.

다음 슬라이드 "Complementary Knowledge"는 이 넷이 함께 있어야 전체 그림이 완성된다고 정리한다. 다만 이런 계획은 결국 "엔지니어링의 녹(patina)"이 잔뜩 쌓인 실제 코드베이스와 만나야 한다. AI의 좋은 점은 이 문서들을 읽고, skill 형태로 그 지식을 기존 코드 위에 얹을 수 있다는 것이다.

### 진짜 어려운 부분 [09:25]

"The Real Challenge" 슬라이드는 Mahdi가 정리한 상위 프레임워크다.

| 단계 | 내용 |
|---|---|
| Combine | 개발자는 여러 출처를 조합해야 한다 |
| Understand | 코드베이스 맥락을 이해한다 |
| Apply | 올바른 변환을 적용한다 |
| Ensure | 안전한 업그레이드를 보장한다 |

여러 출처를 LLM 호출 한 번에 다 넣을 수는 없으니 필요한 것을 들여오는 방법이 있어야 한다. 코드베이스도 전부 넣을 수 없으니 context 관리가 필요하다. 변환은 예컨대 새로 나온 record 형태로 바꾸거나, 멀티스레드 시스템을 Loom 플랫폼에 맞게 고치는 일이다. 마지막으로 코드를 고쳤으면 빌드되는지, 빌드된다면 성능이 실제로 좋아졌는지 확인해야 한다. 올바른 패턴을 쓰지 않으면 변환 후 성능이 오히려 나빠질 수도 있다. if-else 묶음을 switch로 바꾸는 일은 쉽다. 하지만 진짜 목표는 호환성 확보가 아니라 새 버전의 이득을 실제로 얻는 것이다.

### Java의 진화 [10:40]

- Java 8 → 11 → 17 → 21 → 25
- 더 빨라진 릴리스 주기
- 지속적인 혁신
- 업그레이드 효과는 누적된다

릴리스 주기는 앞으로도 빨라질 것이므로 이 지속적인 혁신을 흡수하는 능력도 따라 올라가야 한다. GC 성능처럼 코드를 건드리지 않아도 얻는 이득도 있지만, 그것을 자기 애플리케이션에 맞게 튜닝하는 건 만만치 않다. OCI도 서비스 설계 방식과 어떤 GC가 맞는지를 놓고 꽤 많은 시간을 들였다고 한다.

## Oracle Code Assist의 구조 [11:40]

![Code Assist – Agentic, Oracle-aware 아키텍처](../slides/31_9ENZKKtUs4Y/11m40s.jpg)

Oracle Code Assist는 Oracle 내부에서 AI 보조 개발에 쓰는 도구다. 슬라이드 구성은 다음과 같다.

- 왼쪽: Oracle Apps, Oracle Databases, OCI 같은 사내 조직이 사용자다.
- 가운데: Oracle 직원이 Codex, Cline, Kilo, Aider 등 여러 agent client 위에서 Oracle Code Assist를 쓴다.
- 오른쪽: OCI Gen AI가 OpenAI, xAI, Meta 등의 LLM을 제공한다.
- 아래: guardrail 계층이 License Scanning, Prompt Injection, Toxic Language를 검사한다.

model agnostic 방식이라 목표 달성에 도움이 되는 모델은 거의 다 쓴다. 예전에는 비 agent형 자체 클라이언트와 자체 모델도 있었지만, 몇몇 선두 연구소가 사실상 그 경쟁에서 이겼으니 바퀴를 다시 발명하지 않기로 했다. 대기업답게 라이선스, prompt injection 같은 governance가 핵심이다.

### Oracle Code Assist + Cline [12:50]

슬라이드는 AI 기반 Java 현대화, 코드베이스 이해, end-to-end 업그레이드 가이드, Java 생태계 지식에 기반한 동작을 든다. Mahdi는 Cline을 "최초이자 어느 정도는 최고의 agentic 개발 에이전트"라고 소개했다. 오픈소스라 Oracle과 잘 맞는다. 에이전트는 목표 지향적이라 "이 메서드를 완성해"가 아니라 "이 클래스를 리팩터링하고 싶다"고 하면 해야 할 일을 스스로 찾는다. 리팩터링으로는 부족해서 재설계가 필요하다고 판단하면 그렇게 제안하기도 한다.

"What Makes This Different" 슬라이드:

- 단순한 자동완성이 아니다
- end-to-end 워크플로 지원
- rules, skills, workflow, memory를 이용한 context 관리
- 지식 기반 계획(knowledge-aware planning)
- 자동화된 리팩터링

여기서 설명하는 개념은 Codex를 쓰는 조직에도 똑같이 적용된다. AI 에이전트는 원래 이렇게 동작한다. LLM이 두뇌라면 에이전트는 그 두뇌가 일을 하게 만드는 harness이고, 그 핵심은 context 관리다.

## Cline의 Context Engineering [14:40]

Saoud Rizwan이 바통을 이어받았다. 그는 IDE에서 ChatGPT로 코드를 복사해 붙여 넣고, 답을 다시 IDE로 옮기던 시절을 기억하느냐고 청중에게 물었다. 당시 모델은 질문하면 답하는 Q&A 형식으로 학습되어 스스로 일을 진행하지 못했다. Claude 3.5 Sonnet이 나오면서 상황이 바뀌었다. 이 모델은 손을 덜 잡아 줘도 스스로 일할 수 있다는 걸 이해했고, 요청을 연속으로 이어 가며 작업을 단계별로 쪼개 처리하도록 학습되어 있었다. Cline은 바로 그 시점에 나왔다.

![Context Engineering: 수동 context와 Cline 비교](../slides/31_9ENZKKtUs4Y/15m20s.jpg)

| Before: Manual Context | After: Cline |
|---|---|
| IDE에서 ChatGPT로 코드 복사 | 프로젝트 파일을 자동으로 읽음 |
| 응답을 코드베이스에 다시 붙여 넣음 | 터미널 출력과 오류를 수집 |
| 터미널 출력·오류를 수동으로 모음 | linter 경고를 실시간 추적 |
| 매 교환마다 context를 잃음 | 모델을 위한 서사(narrative) 구성 |
| 반복할 때마다 처음부터 | 반복 간 context 유지 |

Saoud의 설명에 따르면 모델은 본질적으로 자동완성이다. 이야기의 앞부분을 주면 뒷부분을 완성한다. 그래서 Cline은 모델에게 이야기를 들려준다. "여기 개발자가 있고, 보고 있는 코드가 이것이고, 터미널 출력과 디버거·linter 오류가 이것이고, 운영체제는 이것이다." 이렇게 서사를 만들어 주면 모델은 질문에 답하거나 작업을 끝내는 식으로 이야기를 완성한다. 슬라이드 하단 문구도 같은 내용이다. "Cline tells a story to the model: here's the developer, the project, the task, the errors, the output."

### Rules에서 Skills로 [17:05]

![From Rules to Skills](../slides/31_9ENZKKtUs4Y/17m05s.jpg)

초기 Cline은 입력창 하나만 있는 아주 범용적인 에이전트였다. 사용자가 무엇을 시키는지, 에이전트가 어떤 도구를 호출하는지를 관찰하면서 사용자 워크플로를 제품에 반영했다. 그 과정은 세 단계로 정리된다.

1. **Rules Files**: 사용자들이 프로젝트에 마크다운 파일을 두고 작업을 시작할 때마다 에이전트가 읽게 했다. 아키텍처 가이드라인, 코딩 표준, 프로젝트 컨벤션을 매번 첫 프롬프트에 다시 쓰지 않으려는 것이었다. 이 파일은 항상 system prompt에 실려 갔다.
2. **Context Overload**: 사람들이 마이그레이션 방법, QA 체크리스트, 배포 절차까지 rules에 몰아넣기 시작했다. 유용한 내용이긴 하지만 모든 작업에 필요하지는 않다. 무관한 context가 결과를 희석시키고, 시끄러운 프롬프트는 나쁜 출력으로 이어지며, 모든 경우에 맞추려는 방식은 확장되지 않는다.
3. **Skills**: 생태계는 결국 skill 개념으로 수렴했다. 작업에 관련 있을 때만 로드하는 마크다운 지시 묶음이다. 작업마다 동적으로 로드되어 적절한 시점에 적절한 context를 제공하며, Java migration skill이 그 예다.

skill마다 "사용자가 Java 코드를 마이그레이션하려 할 때 이 skill을 사용하라" 같은 설명이 붙는다. 모델은 이 설명을 읽고 대화에 필요하다고 판단하면 해당 지시 묶음을 불러온다. 수동 프롬프트 엔지니어링은 필요 없다.

### context가 왜 중요한가 [19:05]

![context 길이에 따른 모델 정확도 하락](../slides/31_9ENZKKtUs4Y/19m05s.jpg)

Saoud는 OpenAI가 직접 공개한 GPT-5.4 벤치마크 결과를 보여 줬다. context window가 찰수록 정확도가 떨어진다는 내용이다. 차트에서 읽히는 값은 대략 다음과 같다.

| context 구간 | 정확도 |
|---|---|
| 4–8K | 97% |
| 8–16K | 91% |
| 16–32K | 97% |
| 32–64K | 91% |
| 64–128K | 86% |
| 128–256K | 79% |
| 256–512K | 58% |
| 512K–1M | 37% |

128K 이후는 "Danger zone"으로 표시되어 있다. 8,000~10,000 토큰 부근에서는 97%에 가깝지만 50,000 토큰을 넘으면서 떨어지기 시작하고, 50만~100만 토큰에서는 37%까지 내려간다. 조금만 신경 써서 context를 줘도 얻을 수 있는 성능의 3분의 1 수준이다.

슬라이드의 결론은 세 가지다.

- **The Evidence**: context window가 찰수록 정확도가 97%에서 37%로 떨어진다. 토큰이 많다고 결과가 좋아지지 않는다.
- **The Problem**: rules에 모든 걸 몰아넣는 건 정확히 이 상황, 즉 무관한 지시로 context를 채워 중요한 내용을 희석시키는 일이다.
- **Why Skills Work**: skill은 필요할 때 관련 context만 로드하므로 signal-to-noise 비율을 높게 유지한다.

rules 파일에 지시를 잔뜩 넣으면 늘 79~37% 구간에서 일하게 되고, skill을 필요할 때만 로드하면 훨씬 작은 context로 더 좋은 결과를 얻는다.

### Cline 요청의 구조 [20:25]

![Anatomy of a Cline Request](../slides/31_9ENZKKtUs4Y/20m25s.jpg)

슬라이드는 모델에 가는 API 요청을 세 블록으로 보여 준다.

```text
SYSTEM PROMPT
You are Cline, a coding assistant...

# Tools
edit_file, run_terminal, read_file, load_skill

# Available Skills
java-migration - Guides Java upgrades (8→21).
  Covers deprecated APIs, new language features,
  build config, and dependency updates.

USER
Migrate this project from Java 11 to 21

ASSISTANT
Tool call: load_skill("java-migration")
✓ Skill loaded: 847 lines of instructions
Now working with: API changes, deprecated APIs,
records, sealed classes, virtual threads,
Maven/Gradle config, Jakarta EE namespace...
Analyzing project structure...
```

흐름을 따라가면 이렇다.

1. **System Prompt**: "You are Cline, a coding assistant"로 시작해 IDE 환경과 운영체제 정보를 담고, 사용 가능한 도구 목록과 skill 레지스트리(이름과 설명)를 넣는다. 모델은 어떤 skill이 있고 각각 언제 쓰는지 안다.
2. **Task Recognition**: 사용자가 "이 프로젝트를 Java 11에서 21로 마이그레이션해"라고 요청하면 모델이 작업과 skill을 자동으로 연결한다.
3. **On-Demand Context**: 모델이 `load_skill` 도구로 java-migration skill을 부른다. agent 애플리케이션이 skill 본문(예시에서는 847줄의 지시)과 스크립트·추가 마크다운 참조를 돌려주면, 모델은 사용자 요청과 마이그레이션 지시를 함께 놓고 작업을 시작한다.

랜딩 페이지를 만드는 작업에 Java 마이그레이션 지시가 실려 있다면 낭비일 뿐이다. skill은 필요한 때만 들어오기 때문에 다른 작업을 오염시키지 않는다. Saoud는 skill이 Cline만의 것이 아니라는 점도 덧붙였다. 하나의 primitive이자 사실상의 표준이어서 Cline에서 만든 skill을 다른 코딩 에이전트에서도 쓸 수 있다.

### 중간 질의응답 [22:15]

Saoud의 파트가 끝난 뒤 짧은 질문이 이어졌다.

- **Cline에 skill을 위한 인터페이스가 있나?** Cline은 VS Code 확장, JetBrains 플러그인, 터미널 애플리케이션으로 제공되니 어디서 일하든 쓸 수 있다. "IDE 안의 ChatGPT" 정도로 생각하면 된다. 조직 안에서 skill을 만들고 관리하고 강제하는 인터페이스도 있다.
- **최소 요구사항은?** VS Code나 JetBrains가 돌아가는 머신이면 된다. Mahdi는 Oracle처럼 SSH로 원격 박스에 붙어 일하는 환경에서도 그대로 동작한다고 덧붙였다. Cline은 VS Code에서 출발했지만 지금은 IntelliJ까지 지원하고, 최근 나온 V2는 ACP(Agent Client Protocol)와 호환된다. agent 부분과 IDE 연동 부분이 분리되어 있어 Zed 같은 다른 IDE와도 결합할 수 있다.
- **여러 코딩 에이전트는 무엇이 다른가?** Saoud의 답은 내부적으로는 대부분 같다는 것이다. 모두 모델이 context를 지능적으로 로드하고 복잡한 작업을 하도록 돕는 agent harness다. Cline은 오픈소스이고 MCP marketplace가 있으며, skills marketplace도 준비 중이다. 대규모 팀이 쓸 때 에이전트가 특정 rules와 skills를 따르도록 강제하는 엔터프라이즈 guardrail에도 많은 공을 들였다. Mahdi는 harness마다 모델 진화를 바라보는 관점이 조금씩 다르고(어떤 모델은 first principles 지향, 어떤 모델은 데이터 지향) 그 차이가 드러나기는 한다고 했다. 그래도 이 새로운 AI 보조 개발 세계의 구조를 이해하는 건 이제 소프트웨어 업계 사람에게 기본 소양이라고 강조했다.

## 계층형 Java Migration Skill [26:15]

![Java Migration Skill 슬라이드](../slides/31_9ENZKKtUs4Y/22m15s.jpg)

다시 Mahdi가 Oracle이 skill을 어떻게 만들었는지 설명했다. 슬라이드 내용은 다음과 같다.

- 마이그레이션 지식을 캡슐화한다
- API, 의존성, 설정을 다룬다
- 업그레이드를 단계별로 안내한다
- 수작업을 줄인다
- 계층형 접근(Layered Approach)
  - 범용 skill 구조
  - 도메인 수준 커스터마이징
    - 의존성 관리에 관한 내부 규칙
    - 검증에 쓰는 특정 도구
    - 빌드 환경에 대한 가정

첫 번째 진실의 원천은 Java 팀이 생각하는 마이그레이션 대상과 방법이다. 어떤 언어 구조와 기능부터 시작해야 하는지가 여기서 정해진다. 사람이 업그레이드할 때처럼 "25로 가자. 그런데 우리 의존성이 전부 25 지원 버전을 갖고 있나?"가 첫 질문이 된다. Mahdi는 앞으로 AI 에이전트가 의존성 업그레이드를 맡으면서 이 문제가 점점 줄어들 것으로 본다. 오래된 의존성 때문에 옛 버전에 묶이는 일이 적어진다는 것이다.

**범용 계층.** 어느 시점에는 Java 팀이 Oracle 내부에 있는 것과 비슷한, 일반 Java 애플리케이션용 범용 업그레이드 skill을 공개할 수도 있다. 그걸 내려받아 그대로 써도 된다. skill은 결국 마크다운 파일 묶음이다. 엔지니어에게 읽으라고 건네는 매뉴얼과 같은데, 이 엔지니어는 토큰을 생성할 GPU만 있으면 되고 더 빨리 일한다는 점이 다르다.

**조직·도메인 계층.** 조직은 Dropwizard, Spring Boot, Helidon 같은 표준 프레임워크를 쓰더라도 저마다 독특한 사용 방식을 만들어 왔다. 그 내용을 범용 skill 위에 추가 rule로 얹으면 된다.

**저장소 계층.** Cline처럼 저장소 단위로 skill과 rule을 둘 수도 있다. "이 모듈은 건드리지 마라. 누가 만들어 놨는데 아무도 손대고 싶어 하지 않는다" 같은 규칙도 그대로 적어 두면 된다.

**검증 도구.** NetSuite 팀은 Java 위에 스택을 아주 두텁게 쌓아서 거의 독자적인 시스템처럼 보인다. 그 팀의 요구는 "에이전트에게 업그레이드를 시킬 때 빌드 성공 여부를 vanilla 방식으로 판단하지 않는다. 우리만의 도구가 있다"였다. 그 저장소에서 일한다면 이미 머신에 있을 CLI를 skill에 "이게 우리가 검증하는 방법이고, 이 출력이 통과면 이 단계는 끝"이라고 적어 두면 된다. 핵심은 이 모든 게 자연어라는 점이다. 새 언어나 DSL을 배울 필요 없이 runbook에 쓰듯 설명하면 된다. Mahdi는 runbook이 이미 있기를 바란다고 덧붙였다.

**빌드 환경 가정.** Oracle이 특히 많이 쓰는 것은 빌드 환경에 대한 가정이다. OCI라면 어느 리전, 어느 환경이라는 식의 전제가 있다. 에이전트의 시야는 코드를 빌드하는 로컬 환경에 국한되므로 이런 정보를 주지 않으면 알 길이 없다. CI/CD에 배포해 테스트할 때는 이 가정이 깨질 수 있으니 skill에 명시해야 한다.

## End-to-End 워크플로 [30:20]

전체 흐름은 "현재 상태 발견 → 업그레이드 경로 계획 → 영향 분석 → 리팩터링과 검증"이다. 에이전트는 현재 버전이 X임을 발견하고, "Java X에서 Y로" 같은 구체적인 skill이 있는지, 아니면 더 일반적인 skill로 경로를 세워야 하는지 판단한다. Cline 같은 에이전트는 실행하기 전에 "이렇게 하려는데 괜찮은가?"를 먼저 보여 준다. 그러면 개발자는 주니어 엔지니어의 계획을 검토하는 시니어 엔지니어 입장이 된다.

**Discover.** Java 버전을 감지하고 의존성을 식별하고, 웹 검색으로 더 적절한 버전이 있는지 찾고, 프레임워크를 파악한다. 파일을 훑으며 업그레이드 후에는 존재하면 안 되는 오래된 구조나 deprecated 클래스를 찾아내고, 해당 코드를 고치는 diff도 만든다.

**Plan** [31:30]: JEP와 생태계 지식을 사용하고, breaking change를 식별하고, 업그레이드 경로를 정의하고, 미래 버전까지 대비한다. 여기서 말하는 계획은 상위 수준 요약이 아니라 "이 파일을 건드리고 이 부분을 수정한다" 수준의 상세 계획이다.

**Impact Analysis** [32:15]: deprecated API, 제거된 기능, 의존성 충돌, 프레임워크 호환성을 본다. 계획 결과물을 보면서 각 변경이 어떤 항목에 해당하는지 확인할 수 있다.

**Refactor.** 예전에는 가장 어려웠지만 지금은 가장 쉬워진 부분이다. Cursor가 처음 multi-file edit을 내놨을 때 다들 놀랐지만, 지금은 몇 개 파일을 고쳤는지 아무도 세지 않는다. 파일이 하나든 500개든 diff만 리뷰하면 된다. 여기서 리팩터링은 코드 구조 개선이라기보다 계획을 코드 수준에서 실행하는 일이다. 이 줄을 바꾸고, 이 의존성을 올린다.

**Modernize** [33:30]: record 도입, pattern matching 사용, virtual threads 도입, 코드 명료성 개선. Oracle이 만든 워크플로는 순서가 정해져 있다. 먼저 의존성 업그레이드만 해서 아무것도 깨지지 않았는지 확인하고, 그다음에 새 언어 기능을 적용해 현대화의 이득을 챙긴다.

## 검증 [33:35]

![Validation 4단계](../slides/31_9ENZKKtUs4Y/33m35s.jpg)

검증은 1) 빌드 성공, 2) 테스트 실행, 3) 동작 검증, 4) 안정성 확보의 네 단계다.

코드를 바꾸고 나면 첫 Maven 빌드는 보통 실패한다. 평범한 엔지니어가 해도 마찬가지다. 예전 LLM은 문법 오류가 있는 코드를 내놓기도 했지만, agentic 방식에서는 실패하면 에이전트가 오류를 보고 고친다. LLM 자체가 부족해도 결과물이 결국 쓸 만한 상태로 수렴한다는 뜻이다.

빌드가 성공하고 테스트가 통과한 다음에는 동작을 검증해야 한다. 테스트 커버리지, 특히 통합 테스트가 부족하면 바로 도움이 되지는 않는다. 하지만 마이그레이션 자체에 에이전트를 쓰는 김에 통합 테스트 커버리지를 늘리는 데도 쓸 수 있다. 마지막은 안정성이다. Oracle은 코딩 에이전트가 하위 환경(lower environment)에 직접 배포하도록 구성해 두었다. Cline 같은 에이전트는 bash를 실행할 수 있으니 OCI 명령어를 쓸 줄만 알면 할 수 있는 일에 한계가 거의 없다.

## 얻는 것과 협업 구도 [34:50]

"What You Gain" 슬라이드는 더 빠른 업그레이드, 더 높은 확신, 더 나은 코드 품질, 미래에 대비된 애플리케이션을 든다. 이어지는 "Why This Matters" 슬라이드는 기술 부채 감소, Java 진화와 보조 맞추기, 큰 폭의 업그레이드 점프 피하기, 개발자 생산성 향상이다. Java 커뮤니티는 모두가 최신 Java를 쓰기를 바라고, 이 방식이 그 장애물을 없애 준다는 것이다.

협업 구도는 다음과 같다.

- Java 팀 → 생태계 지식
- Cline → context와 워크플로
- Oracle Code Assist → 실행과 확장

Oracle Code Assist는 내부용만이 아니며, 시험해 보고 싶은 팀을 위한 beta 버전이 있다고 한다. 핵심 메시지는 업그레이드가 지식 집약적이지만 엔지니어가 새 명세를 따라잡을 때까지 기다릴 필요 없이 코딩 에이전트에게 맡길 수 있다는 것이다.

## Q&A [35:49]

**skill에 스크립트나 도구가 필요한가, 마크다운만으로 충분한가?** (질문은 녹음에 잡히지 않았고 답변으로 추정했다.) Java 업그레이드라면 지금 Oracle 내부 skill은 대부분 마크다운이다. 나머지는 이미 Java 생태계에 있다. JFR을 비롯해 익숙한 Java 도구는 LLM이 다 쓸 줄 알고, Mahdi보다 더 잘 쓸 수도 있다. 그러니 별도 도구나 스크립트가 필요하지 않다. 다만 자체 의식(ritual)을 셸 스크립트로 만들어 둔 조직이라면 "우리는 이렇게 검증한다"를 마크다운에 적어야 한다. 그러지 않으면 에이전트는 기본값대로 `mvn validate`를 돌린다. 조금 더 똑똑하면 Maven인지 Gradle인지 보고 적절한 명령을 실행한다. 셸 권한을 주면 에이전트가 명령을 실행하고 결과를 보고 성공 여부를 추적한다. 남의 명령을 대신 실행하게 하는 게 좋은 생각인지는 따져 볼 문제라는 단서도 달았다.

첫 마이그레이션 skill 구현은 사람용 runbook과 비슷하다. 셸 스크립트처럼 정밀할 필요 없이 "1단계: 의존성을 본다, 2단계: 이걸 한다" 수준이다. 에이전트는 웹에 접근할 수 있으니 Maven 저장소에 원하는 의존성 버전이 있는지 직접 검색한다.

Oracle은 계층형 구조 덕분에 의존성을 하나하나 관리하지 않는다. BOM을 퍼블리시하는 전담 팀이 있어서 에이전트에게 "업그레이드할 버전과 호환되는 BOM을 찾아라"라고 지시하면 된다. 그 팀도 버전 세트를 올릴 때 코딩 에이전트를 쓴다. 엔터프라이즈에서는 조직이 의존성을 어떻게 관리하는지(중앙 팀이 관리하고 모두가 혜택을 보는지, 그 반대인지)에 따라 조금 복잡해질 수 있지만, 대략 90%는 마크다운 파일만으로 된다.

**OpenRewrite 같은 결정적(deterministic) 도구를 쓰는 건 어떤가?** (질문이 "tools like open..."에서 끊겨 OpenRewrite로 추정했다.) "정확히 그렇지는 않다"는 답이었다. Mahdi는 "MCP is dead, long live bash"라는 말을 꺼내며 이것들이 모두 도구 상자 안의 도구라고 했다. 좋은 신호를 주는 결정적 도구, 특히 LLM이 출력을 완벽히 이해하는 오픈소스 도구가 있다면 당연히 써야 한다. 하지만 이미 잘 알려진 것 위에 MCP나 skill을 억지로 씌우는 건 생산적이지 않다. 모든 것에 skill이 필요하지는 않고, skill이 새 플러그인 체계도 아니다. "API는 죽었다, MCP 만세" 같은 구호도 사실이 아니다.

그가 제안한 원칙은 Java 클래스를 설계하듯 skill과 관련 구성 요소를 설계하는 것이다. 클래스의 목적과 메서드를 나누듯 생각하면 된다.

- 결정적인 작업은 **tool**로
- 어디에나 적용되는 원칙은 **rule**로
- 가끔 쓰는 특정 목적 절차는 **skill이나 workflow**로

마지막으로 청중에게 손을 들게 해 보니 Cline 사용자는 꽤 있었지만 agentic coding 전반의 경험은 아직 적었다. Mahdi는 다음 발표 때는 모두가 써 봤기를 바란다며, Gas Town을 모른다면 찾아보라는 말로 마무리했다.

## 정리

- Java 업그레이드의 본질적인 어려움은 지식 조합이다. JEP, inside.java, 블로그, 마이그레이션 가이드를 실제 코드베이스 맥락과 엮는 일을 에이전트가 맡을 수 있다.
- context는 많을수록 좋은 게 아니다. GPT-5.4 벤치마크에서 context가 차면 정확도가 97%에서 37%로 떨어진다. 항상 로드되는 rules 파일에 모든 걸 넣지 말고, 필요할 때만 로드되는 skill로 나눠야 한다.
- Migration skill은 범용 → 조직·도메인(의존성 규칙, 검증 도구, 빌드 환경 가정) → 저장소 순으로 계층을 쌓는다. 모두 runbook 같은 자연어 마크다운이면 된다.
- 워크플로는 Discover → Plan → Impact Analysis → Refactor → Modernize → Validate 순이다. 의존성 업그레이드를 먼저 끝내 안정성을 확인한 다음 records, pattern matching, virtual threads 같은 현대화를 적용한다.
- 검증은 빌드, 테스트, 동작, 안정성 4단계다. 통합 테스트가 부족하면 에이전트로 커버리지부터 늘리는 것도 방법이다.
- 결정적인 도구는 tool로, 범용 원칙은 rule로, 특수 절차는 skill로 나눠 클래스 설계하듯 구성한다. 모든 것에 skill이나 MCP를 씌울 필요는 없다.
