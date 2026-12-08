---
index: 28
id: WAh66mNiji8
title: "How JEPs Drive Java's Evolution [AtA] Inside Java Podcast 60"
title_ko: "JEP는 어떻게 Java의 진화를 이끄는가 (Inside Java Podcast 60)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Alex Buckley (Oracle)"]
type: podcast
category: keynote
tags: ["JEP", "OpenJDK", "JEP Process", "Deprecation", "sun.misc.Unsafe", "Preview Features"]
tldr: "JEP 프로세스의 '수호자' Alex Buckley가 JEP의 목적과 상태 전이, 리뷰 과정, 기능 제거를 알리는 역할, 문서 구조와 작성 순서를 설명하며 JEP가 OpenJDK에서 전체 Java 커뮤니티로 향하는 소통 수단임을 강조한 대담."
---

## 한눈에 보기
JavaOne 2026 현장에서 녹화된 Inside Java Podcast "Ask the Architect" 에피소드로, Nicolai Parlog가 Alex Buckley와 JDK Enhancement Proposal(JEP)에 대해 이야기한다. JEP는 언어·API·런타임뿐 아니라 개발 프로세스 변화까지 문서화·추적·평가해 JDK 피처 릴리스로 전달하는 수단이며, 추가뿐 아니라 제거와 변경의 이유를 설명하는 역할도 한다. Buckley는 거의 모든 JEP를 리뷰하며 "커뮤니티를 대신하는 서비스"로서 why를 끈질기게 묻고, Mark Reinhold는 JDK 프로젝트 리드로서 최종 정리와 판단을 맡는다. JEP는 내부 문서가 아니라 중급 Java 개발자를 대상으로 OpenJDK가 모두에게 정보를 전달하는 문서이며, 이상적인 반응은 "왜 이렇게 오래 걸렸나요?"라는 것이 핵심 메시지다.

## 주요 내용
### JEP의 목적 [01:04]
- JEP는 기능 제안을 문서화·추적·평가해 JDK 피처 릴리스에 전달하는 수단. JDK 26에는 10~12개 JEP(언어 변경, 새 도구, GC 변경, 제거 등)
- JEP 프로세스 자체도 JEP로 정의되고, 6개월 주기와 ramp down 단계를 포함한 릴리스 프로세스는 JEP 3에 정의
- 모든 언어 기능에는 JEP가 있지만 JEP가 있다고 모두 JDK에 들어가는 것은 아님. openjdk.org의 JEP 목록이 사실상 로드맵

### JEP 이전: 아이디어 검증 [03:15]
- Parlog의 가상 예시: null이면 메서드를 호출하지 않는 safe member selection 연산자("pirate Elvis")
- 30년 된 공개 버그 데이터베이스에 대부분의 아이디어가 이미 존재. 먼저 동료·JUG와 논의해 볼 것
- amber-dev 메일링 리스트에서는 아이디어가 혹독하게 비판받음(예: 지역 변수 undeclare 제안). 향후 50년간 언어의 일부가 될 기능이므로 "360,000도"로 생각해야 함
- carrier class 관련 메일, Valhalla 설계 문서처럼 문제 정의와 아이디어 공개가 JEP 이전에 진행되고, 언어 기능이라면 javac 프로토타입이 있는 것이 이상적

### JEP 상태 머신 [10:30]
- 최종 목적지는 JLS·JVMS·API 명세 변경까지 포함한 완전히 표준화된 기능(예: record와 `java.lang.Record`). JEP는 구현 세부가 아니라 기능의 핵심을 설명
- Draft → (리뷰어 확보 후) Submitted → Candidate(이때 세 자리 번호 부여) → Proposed to Target → Targeted → Integrated → Delivered
- Candidate 이후 Proposed to Target까지 몇 달에서 몇 년. 이 시점엔 구현과 명세 작업이 거의 끝나 있어야 하며, jdk-dev 리스트 논의 후 대개 다음 릴리스로 targeted되고 Amber·Valhalla 등 프로젝트 저장소에서 메인라인으로 통합
- 어느 단계에서든 Withdrawn·Closed로 빠지는 off-ramp가 있음(빈번하지는 않음)

### Alex Buckley와 Mark Reinhold의 역할 [17:50]
- Buckley는 "JEP는 거의 안 쓰지만 거의 다 리뷰한다". OpenJDK는 요구사항 주도가 아니라 코드 우선이며, 엔지니어가 기능을 구상·프로토타입한 뒤 JEP를 작성
- 리뷰는 코드가 아닌 문서만 보고 동기, 가정, 대안, 근거를 묻는 "community as a service". Reddit이나 Hacker News에서 나올 질문을 미리 대비시킴
- 사소한 기능은 없음: JDK 26 HttpClient의 HTTP/3 지원은 enum 값 하나처럼 보이지만 QUIC over UDP 구현이 필요했고, 표준 QUIC API는 왜 없는지도 설명해야 함
- 작업은 앞단에 집중(front-load)해 Candidate가 될 때 최종 형태에 가깝게 만듦. "정보는 새로울 때 한 번뿐(information is only new once)"
- Mark Reinhold는 JDK 프로젝트 리드로서 최종 정리와 공통된 문체를 입히는 역할이자 기능의 최종 결정권자. JEP의 "JDK"는 JDK 프로젝트를 의미

### 제거를 알리는 수단으로서의 JEP [27:19]
- 언어에서는 거의 제거하지 않지만, 90~2000년대에 크게 불어난 표준 라이브러리에서는 제거가 필요. JDK 26은 Applet API 제거 JEP를 포함(일련의 deprecation JEP 이후)
- 제거 작업 자체보다 "왜"를 설명하는 것이 핵심. `sun.misc.Unsafe`는 Java 9에서 제거되지 않았고 대안이 없어 export/open 상태로 유지됨
- Java 22에서 FFM API(`java.lang.foreign`)가 표준으로 자리 잡자 Unsafe 메모리 접근은 deprecate → disable → remove 경로로 감. 런타임 최적화를 막는 위험한 기능이며 두 API를 영원히 유지할 수 없기 때문
- 호환성(소스, 바이너리, 마이그레이션 등)을 중시하지만 30년 전의 것이 향후 50년을 막게 둘 수는 없음. "100년 뒤에도 class 파일은 실행되고 있을 것"

### JEP의 문체와 James Gosling의 전통 [34:40]
- 90년대 Gosling의 "The Java Language Environment" 백서는 JEP라 불리지 않았지만 모든 JEP가 지향하는 모범. 서술형 논증은 공유와 전달이 쉬움
- 독자는 초보자도 20년차 전문가도 아닌 중급 개발자. 버스를 기다리며 읽을 수 있도록 작성
- 예제는 JShell에 바로 붙여 넣을 수 있게 작성: virtual threads JEP는 10,000개 스레드 예제 후 1,000만 개로 바꿔 보라고 안내. JEP는 튜토리얼·사용자 가이드·레퍼런스의 성격을 함께 지님
- JEP는 OpenJDK 기여자 간 정보 전달이 아니라 "그들로부터 모두에게" 가는 정보 전달

### JEP의 구조와 작성 순서 [43:54]
- 읽는 순서: Summary, Goals, Non-Goals, Motivation, Description, Risks and Assumptions, Alternatives, Future Work(Testing 선택)
- 쓰는 순서: Motivation → Description → Risks → Summary → Goals. 동기와 설명이 JEP의 핵심이며, 요약과 목표는 나머지를 다 쓴 뒤에야 잘 쓸 수 있음
- Goals는 기능 설명이 아니라 기능이 달성하려는 것(예: null 체크 보일러플레이트 감소, null 처리 지점 집중화). 2~4개가 적당
- Non-Goals는 "이것까지 바꾸지는 않는다"는 경계 조건 역할
- 헤더 필드: State(본문은 채택된 것처럼 쓰여 있으므로 실제 상태 확인 필수), 저자, 리뷰어, 릴리스, Scope(SE / JDK / Implementation), Type(Feature / Infrastructure — 예: Mercurial에서 GitHub 이전 / Process — 예: JEP 12 Preview Features)

### JEP 프로세스의 수호자 [53:55]
- Buckley는 오랫동안 JLS·JVMS 명세 리드였고, 그 수준의 품질과 명확성을 모든 신기능에 적용하려 함
- Reddit, OpenJDK dev 리스트의 질문에 맞춰 JEP를 계속 수정해 같은 질문이 반복되지 않게 함

## 인상적인 포인트
- "I write very few JEPs, but I review almost all of them" — 커뮤니티 대리인으로서 why를 묻는 리뷰어의 역할
- "There will be class files running 100 years from now" — Java가 바라보는 시간 척도
- 새 기능 JEP에 대한 이상적인 반응은 "What took you guys so long?", 제거 JEP에는 "Yeah, that makes sense"
- JEP는 쓰는 순서와 읽는 순서가 다르다: 동기와 설명부터 쓰고 요약과 목표는 마지막에

## 실무 적용 포인트
- 새 Java 기능을 익힐 때 JEP 원문을 1차 자료로 읽고, 예제를 JShell에 붙여 넣어 직접 실험한다
- JEP를 읽을 때 본문보다 헤더의 State와 릴리스를 먼저 확인해 실제 도입 여부를 판단한다
- `sun.misc.Unsafe`를 쓰는 코드나 의존성은 FFM API(`java.lang.foreign`)로의 이전 계획을 세운다
- 사내 설계 문서도 JEP 구조(Motivation → Description → Risks → Alternatives, Goals와 Non-Goals 분리)를 본떠 작성하면 의사결정 근거를 남기기 좋다
