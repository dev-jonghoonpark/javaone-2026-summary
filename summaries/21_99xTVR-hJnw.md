---
index: 21
id: 99xTVR-hJnw
title: "Embracing Virtual Threads with Helidon [I/O] Inside Java Podcast 65"
title_ko: "Helidon이 virtual thread를 온전히 받아들인 방식 (Inside Java Podcast 65)"
speakers: ["Nicolai Parlog (Oracle)", "Joe Di Pol (Oracle)"]
type: podcast
category: tools
tags: ["Helidon", "Virtual Threads", "LangChain4j", "MCP", "OpenJDK", "Tip-and-Tail"]
tldr: "Helidon 4가 Netty를 버리고 virtual thread 기반 웹 서버로 다시 만든 배경과 효과, Helidon 4.4의 LangChain4j·MCP 지원, Helidon을 OpenJDK 프로젝트로 옮기고 JDK의 tip-and-tail 릴리스 모델을 따르려는 계획을 소개한다."
---

## 한눈에 보기
JavaOne 2026 현장 라이브 스트림에서 Nicolai Parlog가 Oracle에서 Helidon을 맡고 있는 Joe Di Pol과 나눈 짧은 대화다. Helidon은 작고 민첩하다는 장점을 살려 새 JDK 기능을 빠르게 도입해 왔다. 대표 사례가 Helidon 4에서 웹 서버를 virtual thread 기반으로 완전히 다시 쓴 일이다. "요청 하나에 virtual thread 하나" 구조로 바꾸면서 비동기 프로그래밍 부담이 사라졌고, 확장성과 예측 가능한 지연 시간을 얻었다. 이어서 4.4의 AI 지원(LangChain4j 통합, agentic, MCP)과 OpenJDK 이관 계획을 다룬다.

## 주요 내용
### Helidon의 철학과 구조 [00:58]
- 두 가지 API를 제공한다. Helidon SE는 fluent한 명령형 API로 Helidon의 기반이고, Helidon MP는 Jakarta EE Core Profile 기반 MicroProfile 구현이다. JAX-RS나 CDI에 익숙한 개발자를 위한 선택지다.
- 처음부터 JDK와 긴밀히 맞추고 JDK 기능을 빠르게 도입하는 것을 원칙으로 삼았다.

### "지원"이 아닌 "수용": virtual thread 기반 웹 서버 [02:08]
- Java 21에서 virtual thread가 정식 기능이 될 무렵, 단순히 지원하는 데 그치지 않고 웹 서버를 virtual thread 기반으로 다시 쓰는 "bet the farm" 결정을 내렸다. 당시로서는 처음 나온 본격적인 프로덕션급 서버였다.
- Helidon 3까지는 Netty 기반이었다. 엔드포인트 핸들러가 Netty worker thread에서 돌기 때문에 블로킹이 금지되었고, SE API도 CompletableFuture 중심의 비동기 방식이었다.
- Helidon 4는 "from the socket up" 구조다. 커넥션이 들어오면 virtual thread가 요청을 읽고 그 스레드가 그대로 핸들러를 실행하며, 해당 요청 전용이라 블로킹해도 된다. 플랫폼 스레드 스케줄링은 JVM에 맡긴다.
- 결과는 "no drama"였다. 확장성과 처리량이 높고 지연 시간이 예측 가능하다.
- Nicolai가 덧붙인 장점: JDK의 virtual thread 개선을 자동으로 누리고, 복잡한 비동기 코드를 유지할 필요가 없으며, structured concurrency와 결합하면 웹 소켓부터 DB 요청까지 스레드 관계를 따라 디버깅할 수 있다. 다만 IDE 디버거 지원은 JDK가 정보를 노출해야 해서 아직 부족하다.

### AI 지원: LangChain4j와 MCP [07:22]
- LangChain4j 통합으로 provider와 모델을 fluent builder 대신 설정 파일로 정의할 수 있다.
- LangChain4j의 비동기 API를 블로킹 방식으로 바꿔 제공한다. 메시지 스트림은 Java Stream으로 받을 수 있다.
- 4.4에서 최신 LangChain4j로 올리면서 agentic API를 지원해 Helidon으로 AI 에이전트를 작성할 수 있다.
- Helidon MCP로 MCP 서버도 작성할 수 있다.

### OpenJDK 프로젝트로의 이관 [09:30]
- JavaOne 키노트에서 Helidon을 OpenJDK 우산 아래로 옮기겠다는 의향을 발표했다. JDK에 포함되는 것이 아니라 OpenJDK의 거버넌스 아래 독립 프로젝트가 된다는 뜻이다.
- JDK의 tip-and-tail 릴리스 모델과 6개월 주기를 따르고, 최소 JDK 요구 버전도 계속 올릴 계획이다. 세부 사항은 미정이며 OpenJDK 커뮤니티 절차를 거쳐야 한다.
- preview 기능 사용은 어렵다. preview로 컴파일하면 같은 JDK 버전에서만 실행된다. 독립 모듈로 분리할 수 있는 기능이면 가능하지만, structured concurrency처럼 전체에 퍼지는 기능은 쓰기 힘들다.

### Helidon 4.4의 기타 변경 [12:35]
- Java 26 지원.
- Helidon SE API 위에 annotation 방식 API를 preview로 계속 늘리고 있다. annotation은 컴파일 시점(또는 그 이전)에 처리되어 소스 코드를 생성하며, 바이트코드 조작이나 런타임 처리는 하지 않는다.

## 인상적인 포인트
- "No drama": virtual thread 기반 서버로 바꾼 뒤의 운영 경험을 Joe가 한 단어로 요약한 표현이다.
- Netty 기반 비동기 서버에서 virtual thread 기반 서버로 다시 쓴 것은 Helidon 스스로 "bet the farm"이라 부른 큰 결정이었고, 결과적으로 성공했다고 본다.
- Helidon의 OpenJDK 이관은 JDK에 포함된다는 뜻이 아니라는 점을 Nicolai가 분명히 했다.

## 실무 적용 포인트
- 블로킹 코드를 그대로 쓰면서 높은 동시성이 필요하다면 virtual thread를 처음부터 전제로 설계된 서버(Helidon 4 SE 등)를 검토한다.
- LangChain4j를 쓴다면 Helidon 통합으로 모델 설정을 외부 설정으로 빼고 스트리밍 응답을 Java Stream으로 다룰 수 있다.
- 프레임워크나 라이브러리에서 preview 기능을 쓰면 JDK 버전에 묶인다는 점을 기억하고, 써야 한다면 독립 모듈로 분리한다.
