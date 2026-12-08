---
index: 56
id: 38LLdQtxdhI
title: "How to (Re)start Your Java Journey in 2026"
title_ko: "2026년, Java 여정을 (다시) 시작하는 법"
speakers: ["Richard Fichtner (XDEV Software GmbH)"]
type: talk
category: tools
tags: ["Java Ecosystem", "Virtual Threads", "OpenRewrite", "GraalVM Native Image", "JDK Distributions", "Developer Experience", "Java User Groups"]
tldr: "Java를 처음 배우거나 복귀하는 개발자를 위해 2026년 생태계의 선택지(빌드 도구·프레임워크·JDK 배포판), 최신 언어 기능, OpenRewrite 마이그레이션, AI 연동, 개발자 경험과 팀·커뮤니티 측면까지 빠르게 훑은 입문 가이드."
---

## 한눈에 보기
XDEV Software의 Richard Fichtner는 "Java haters meetup"에서 PHP·C# 개발자들의 불만을 듣고 몇 주 뒤 현대 Java로 해결책을 보여준 경험에서 출발한다. 종교적 이유가 아닌 실제 문제 대부분은 현대 Java로 풀 수 있었고, 불만을 가진 이들은 대개 Java 8 이전에 머물러 있었다. 발표는 Maven Central, 6개월 릴리스 주기 같은 Java의 강점과 함께 빌드 도구·프레임워크·JDK 배포판의 "선택의 고통"을 짚고, 간소화된 main 메서드와 소스 직접 실행, 가상 스레드, OpenRewrite 기반 마이그레이션, Spring AI/LangChain4j 같은 AI 연동, 핫 리로드와 Leyden AOT 캐시를 소개한다. 마지막으로 "people first, technology second"를 강조하며 안전한 실험 공간, 시니어에 대한 배려, Java User Group 참여를 권한다.

## 주요 내용
### Java의 강점과 선택의 고통 [01:02]
- 정적 타입, 표준, 결정적으로 의존성을 받을 수 있는 Maven Central과 재현 가능한 빌드, 6개월마다의 릴리스(발표 당일 Java 26 출시)
- 빌드 도구(Maven, Gradle, Bazel), 클라우드 네이티브 프레임워크(Helidon, Micronaut, Spring Boot, Quarkus, Open Liberty), 다수의 Jakarta EE 구현체 등 선택지가 많음. 혼란스럽지만 서로 배우며 혁신을 이끈다는 긍정적 측면 강조

### OpenJDK 배포판과 GraalVM Native Image [05:11]
- JEP 기반 표준 위에 여러 벤더가 호환 빌드를 제공. 어떤 배포판을 쓰는지 모른다는 건 대부분 상관없다는 뜻이라 좋은 신호
- 특수 요구가 있으면 선택: 대용량 힙·특수 GC가 필요하면 Azul, Azure는 Microsoft, AWS 빌드, HotSpot이 아닌 IBM OpenJ9 등. 배포판 교체는 2시간 안에 시험해 볼 수 있음
- Oracle, IBM, SAP, Microsoft, Alibaba 등 다수 벤더가 있어 벤더 락인 위험이 낮음
- GraalVM Native Image: 같은 코드를 빌드 타임 AOT로 네이티브 실행 파일로 만들어 빠른 시작과 적은 메모리. 함수나 CLI에 적합
- AI 관련 연구(Tiago Mendes)에서 Java가 비즈니스 애플리케이션·MCP 서버 영역에서 좋은 선택으로 나타났다고 소개

### 빨라진 진화와 학습 자료 [09:24]
- 예전엔 4~5년마다 릴리스, 이제는 2년마다 LTS와 6개월마다 기능 추가. 메일링 리스트만 가입하면 누구나 프리뷰 기능에 피드백 가능. 단, 지원 계약 없이 Java 26을 운영에 쓰지 말 것
- 간소화된 Hello World(인스턴스 main 메서드)로 static, String[] 등을 설명할 필요 없이 시작. Windows와 POSIX를 아우르는 한 개의 Java 스크립트 작성 가능
- 데모: Java 25에서 컴파일 없이 소스 파일을 바로 실행
- 자료: Venkat Subramaniam의 책 "Cruising Along with Java", 버전 간 변경 사항을 비교하는 Java Almanac(Swing에도 아직 새 변경이 들어감, IntelliJ도 Swing 앱), Bruno Borges의 Java Evolved(구/신 코드 비교), JAVAPRO 매거진, dev.java와 inside.java

### 가상 스레드 [13:40]
- 청중의 약 1/3만 Java 21 이상. 리액티브 프로그래밍 없이 1995년식 블로킹 코드로 고성능 달성
- 파일, 로그, 네트워크, DB, AI 호출 같은 I/O에서 스레드가 unmount되어 다른 작업 수행. CPU를 계속 쓰는 게임보다 입력 받고 서비스·DB를 호출하는 비즈니스 앱에 적합
- 디버깅과 이해가 쉬워지고 Mono/Flux가 도메인 모델을 오염시키지 않으며 의존성과 공격 표면 감소
- 기존 Thread API와 호환되어 메서드 하나만 바꾸면 됨. Spring/Quarkus는 설정 한 줄. 20~30% 빨라질 수도 있어 같은 머신에서 더 많이 실행

### OpenRewrite로 마이그레이션 [19:56]
- 결정적인 대규모 코드 변환 도구. 예: JUnit 4의 `@Test(expected=...)`를 JUnit 5의 람다 기반 assertThrows로 변환하는 recipe
- 공백·포맷까지 보존하는 AST보다 풍부한 트리(LST) 사용. 많은 AI 도구도 먼저 OpenRewrite를 돌림
- Java 17 → 25 업그레이드, Spring Boot 3 → 4, Spring Boot ↔ Helidon 같은 프레임워크 이전 recipe 제공. 컴파일된다고 런타임 특성이 같은 것은 아니므로 테스트 필수
- 방법: 체크아웃 → OpenRewrite 실행 → Git diff 확인 → 테스트 → 결정. 약 1시간이면 업그레이드 비용에 대한 두려움을 줄일 수 있음

### AI와 Java [25:09]
- AI 호출: Spring AI, LangChain4j(Quarkus LangChain4j). 설정 방식이 비슷하고 모델 교체가 쉬움. 12시간 비행 중 로컬 모델로 작업한 경험
- RAG: Eclipse Store로 Java 메모리 안에서 벡터 임베딩과 유사도 검색
- 학습: Python 없이 Java로 모델을 학습하는 Deep Netts(키노트에서 소개)
- 코드 생성: GitHub Copilot, IBM Bob 등. AI는 표준과 스펙을 좋아하므로 Java가 유리하다는 Adam Bien 세션 언급

### 개발자 즐거움: 흐름 유지 [28:15]
- 2000년대 초 Visual Basic의 UI 빌더, PHP의 "저장 후 새로고침" 경험이 Java엔 없었음
- Vaadin dev mode(순수 Java 웹 UI, 저장 즉시 반영), Quarkus/Spring Boot의 재시작 최소화, JetBrains Runtime의 확장된 class redefinition(일반 hot swap보다 더 많은 변경 허용)
- Project Leyden AOT 캐시로 시작 시간을 줄여 재시작이 체감되지 않는 방향

### 사람과 커뮤니티 [30:20]
- "People first, technology second." 스택 현대화는 기존 지식이 쓸모없어질 것이라는 두려움을 낳으므로 실패해도 괜찮은 안전한 실험 공간 제공
- 가장 신경 써야 할 대상은 시니어: 실패와 주말 근무를 겪어 봤기에 변화에 더 큰 부담
- "No system starts out as a legacy system. It becomes one by surviving." 새 주방을 위해 집을 태울 필요는 없음. 예: 백엔드를 유지한 채 Swing UI를 Vaadin 웹으로 전환
- 실천: 빠른 빌드(fast Maven builds), 로컬 개발 환경(AI도 로컬 모델로), 빌드 방법 정도의 최소 문서(README를 AGENTS.md로 이름 바꿔도 됨), buddy 두기
- 컨퍼런스, 블로그(Markus Eisele의 Substack, inside.java, dev.java), 그리고 Java User Group 참여 권장. dev.java에 전 세계 JUG 지도가 있으며 없으면 직접 시작

### Q&A [38:46]
- JUG는 학생·교육자 모두 환영
- 컨설팅 현장: AI 코드 생성을 못 쓰는 기업도 많음. "AI를 해야 한다"는 압박 속에서 실제 목적과 비용, 6개월 뒤 API 변화까지 고려하도록 돕는 일. 주력은 여전히 최신 Java 버전으로의 이전(인재 유지, 성능, 기능)
- 커뮤니티 칼리지의 Python 의무화: Python은 Java와 비슷한 연배이며, 쉬운 문법 문제는 현대 Java로 해소됨. 비즈니스 애플리케이션 일자리 측면에서 Java가 유리하다는 의견. Jupyter Notebook의 Java 지원도 진전 중

## 인상적인 포인트
- Java haters meetup에서 불만을 들어 보니 대부분 Java 8 이전 세상에 멈춰 있었다는 관찰
- 어떤 JDK 배포판을 쓰는지 모른다는 것은 "상관없을 만큼 모두 잘 동작한다"는 좋은 신호라는 해석
- "No system starts out as a legacy system. It becomes one by surviving."
- 변화에 가장 취약한 그룹은 신입이 아니라 시니어라는 지적

## 실무 적용 포인트
- Java 21 이상으로 올린 뒤 프레임워크 설정 한 줄로 가상 스레드를 켜고 처리량을 측정해 본다
- OpenRewrite recipe로 JDK·JUnit·Spring Boot 업그레이드를 브랜치에서 돌려 보고 diff와 테스트로 비용을 가늠한다
- 다른 JDK 배포판(OpenJ9 등)으로 애플리케이션을 실행해 메트릭을 비교해 본다
- 단일 소스 파일 실행 기능으로 플랫폼별 셸 스크립트를 하나의 Java 스크립트로 대체한다
