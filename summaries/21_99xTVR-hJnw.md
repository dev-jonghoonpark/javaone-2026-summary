---
index: 21
id: 99xTVR-hJnw
title: "Embracing Virtual Threads with Helidon [I/O] Inside Java Podcast 65"
title_ko: "Helidon이 virtual thread를 온전히 받아들인 방식 (Inside Java Podcast 65)"
speakers: ["Nicolai Parlog (Oracle)", "Joe Di Pol (Oracle)"]
type: podcast
category: tools
tags: ["Helidon", "Virtual Threads", "Netty", "LangChain4j", "MCP", "OpenJDK", "Tip-and-Tail"]
tldr: "Helidon 4는 Netty 기반 비동기 서버를 버리고 '요청 하나에 virtual thread 하나'인 웹 서버로 새로 만들었고, 그 결과 단순한 블로킹 코드로 높은 처리량과 예측 가능한 지연을 얻었다. 4.4에서는 LangChain4j agentic 지원과 MCP 서버, 소스 생성 기반 annotation을 더했고, Helidon을 OpenJDK 프로젝트로 옮겨 JDK의 tip-and-tail 릴리스 모델을 따르려 한다."
---

## 개요

Inside Java Podcast의 새 시리즈 "Input/Output" 에피소드다. OpenJDK 바깥 사람들의 관점을 듣는 쇼로, JavaOne 2026(2026년 3월) 현장에서 라이브스트림으로 녹화했다. 진행은 Nicolai Parlog, 게스트는 Oracle에서 Helidon을 맡고 있는 Lead Principal Platform Software Engineer Joe Di Pol이다(자막에는 "Joe Paul"로 나오지만 영상 설명의 표기를 따랐다). 약 14분 분량의 짧은 대담이다.

Nicolai는 Helidon이 여전히 작고 민첩하며, 그 장점을 살려 최신 Java 기능을 공격적으로 받아들인다는 점을 흥미롭게 본다. 대화는 Helidon의 기본 철학과 구조, virtual thread를 "지원"하는 것과 "전면 수용"하는 것의 차이, AI 지원, OpenJDK 이관 계획, 4.4의 새 기능 순으로 이어진다. 슬라이드 없는 스튜디오 대담이라 이미지는 한 장만 넣었다.

![JavaOne 2026 스튜디오에서 대담 중인 Nicolai Parlog와 Joe Di Pol](../slides/21_99xTVR-hJnw/01m35s.jpg)

## Helidon의 철학과 두 가지 API [00:58]

Joe에 따르면 Helidon이 다른 마이크로서비스 프레임워크와 다른 점은 두 가지다.

첫째, **두 가지 프로그래밍 스타일을 제공한다.**

- **Helidon SE**: fluent하고 명령형인 Helidon 자체 API다. Helidon의 기반이 되는 API다.
- **Helidon MP**: MicroProfile 명세를 지원하는 API다. MicroProfile은 Jakarta EE Core Profile을 바탕으로 하므로, JAX-RS 같은 EE API에 익숙하거나 CDI 런타임을 원하는 개발자가 고를 수 있다.

둘째, **JDK와 긴밀하게 맞춰 간다**는 오래된 원칙이 있다. 처음부터 JDK의 새 기능을 빠르게 채택해 왔고, 가장 좋은 예가 Helidon 4의 virtual thread다.

## virtual thread를 "지원"하는 것과 "전면 수용"하는 것 [02:16]

Nicolai가 먼저 묻는다. 많은 프레임워크가 virtual thread를 지원하는데, Helidon이 말하는 "embrace"는 무엇이 다른가.

Helidon 4를 계획할 때 virtual thread는 Java 21에서 정식 기능이 될지 막판까지 아슬아슬한 상황이었지만, 결국 정식이 되리라는 것은 알고 있었다. 지원 자체는 어느 프레임워크나 한다. Helidon 팀은 여기서 더 나아가 **웹 서버를 virtual thread 기반으로 다시 작성하는 데 "농장을 걸었다(bet the farm)"**. Joe는 당시 의미 있는 규모의 웹 서버로는 처음이었을 것이라고 말한다. Nicolai는 지인이 만든 virtual thread 기반 서버(micro HTTP로 기억)가 더 일찍 나왔지만 프로덕션급을 목표로 한 것은 아니었다고 덧붙였고, Joe도 다른 구현을 깎아내릴 생각은 없다고 했다.

이는 큰 결정이었다. Helidon 3까지는 **Netty 기반**이었기 때문이다.

### Netty 모델과 virtual thread 모델 [03:09]

두 사람은 차이를 이렇게 정리한다.

- **Netty(Helidon 3 이전)**: 들어오는 연결을 받아 platform thread에 나눠 주는 정교한 과정이 있고, 중간에 큐가 있다. Netty는 비동기 이벤트 기반 서버이고, Java에서 성능을 내려면 그래야 했다. 그래서 endpoint handler를 실행하는 스레드가 Netty worker thread였고, **그 스레드를 블로킹하면 안 된다**는 것이 규칙 1번이었다. 그 결과 Helidon 3의 SE API는 비동기였고, 사용자는 `CompletableFuture`를 다루며 비동기 프로그래밍을 해야 했다.
- **virtual thread(Helidon 4)**: Helidon 팀의 표현으로는 "소켓부터 위로(from the socket up)" virtual thread다. 연결이 들어오면 virtual thread 하나를 할당해 소켓에서 요청을 읽는다. 바로 그 virtual thread가 사용자 handler를 실행하고, 그 요청 전용으로 쓰인다. 그래서 다른 것에 영향을 주지 않고 블로킹해도 된다. platform thread 스케줄링은 모두 JVM에 맡긴다.

덕분에 웹 서버 구현이 매우 단순해졌고, 결과도 "spectacular"했다. 팀의 Ryan은 발표에서 이를 "no drama"라고 표현했다. 확장성과 처리량이 높고 지연이 매우 예측 가능하다는 뜻이다. Joe는 이 도박이 성공했다고 본다.

### Nicolai가 짚은 추가 이점 [05:17]

Nicolai는 여기에 이점 두 가지를 더한다.

1. **JDK 개선을 공짜로 얻는다.** Loom이 완성된 지금, virtual thread 스케줄링 등의 개선은 JDK의 일상적인 유지보수와 성능 작업의 일부가 됐다. Helidon은 아무것도 하지 않아도 그 개선을 자동으로 누린다. 직접 유지해야 했을 복잡성도 사라진다.
2. **structured concurrency와 디버깅.** structured concurrency로 작업을 동시에 나누면 생성된 스레드 사이에 부모-자식 관계가 생긴다. 애플리케이션 어디선가 breakpoint를 걸거나 thread dump를 떴을 때 "이 스레드는 이 structured task scope의 자식이고, 다른 스레드들은 이런 일을 하고 있다"를 따라갈 수 있다. 웹 프레임워크까지 포함해 웹소켓에서 DB 요청까지 위아래로 전부 탐색할 수 있고, 스레드를 서로 연결하려고 tracing ID 같은 것을 쓸 필요가 없다. 그냥 스레드 트리가 된다.

Nicolai는 IDE에서 스택 프레임을 클릭해 오가는 것이 지금 디버깅의 일상이듯, 앞으로는 형제 스레드, 부모 스레드로 이동하는 것도 당연해질 것이라고 본다. 다만 아직 IDE 디버거가 이를 잘 지원하지 않는데, 주로 JDK가 이 정보를 아직 노출하지 않기 때문일 것이라고 했다. 양쪽 모두 해야 할 일이 있다는 점에서 IDE 탓만 할 일은 아니라고 덧붙였다.

## Helidon의 AI 지원 [07:29]

어느 라이브러리든 다른 라이브러리와 함께 쓸 수는 있지만, Helidon은 그 이상의 AI 지원을 제공한다. 마침 4.4가 나왔고 Java 26 지원도 당연히 포함됐다.

**LangChain4j 통합**

- **설정 기반 구성**: LangChain4j의 fluent builder를 직접 쓰지 않고 provider와 model을 모두 설정으로 정의할 수 있다. Helidon 통합이 그 설정으로 LangChain4j 객체를 만든다.
- **블로킹 API로 변환**: Helidon은 블로킹 API를 선호한다. 순수 LangChain4j에서는 메시지를 받을 때 비동기 API를 써야 할 수 있지만, Helidon은 이를 Java Stream으로 바꿔 준다. stream API만 쓰면 되고 비동기 프로그래밍을 신경 쓸 필요가 없다.
- **4.4 변경점**: 최신 LangChain4j 릴리스로 올렸다(Joe는 "이번 주에 또 새 버전이 나왔을 것"이라며 LangChain4j의 빠른 릴리스 주기를 언급했다). 또 LangChain4j의 Agentic API를 지원해서 Helidon으로 AI 에이전트를 작성할 수 있게 됐다.

**MCP 지원**

Helidon MCP로 MCP(Model Context Protocol) 서버를 Helidon에서 작성할 수 있다.

## Helidon의 OpenJDK 이관 계획 [09:35]

이 대담이 OpenJDK와 이어지는 지점은 JavaOne 키노트 발표다. Helidon 팀은 **Helidon 오픈소스 프로젝트를 OpenJDK 우산 아래로 옮기겠다는 의향**을 발표했고, 함께 **JDK의 tip-and-tail 릴리스 모델을 채택**하겠다고 밝혔다.

Nicolai는 오해가 없도록 몇 가지를 분명히 했다.

- **Helidon이 JDK의 일부가 된다는 뜻이 아니다.** OpenJDK 커뮤니티는 JDK 코드베이스 개발로 가장 잘 알려져 있지만, 그 밖의 프로젝트도 이미 여럿 있다. Helidon을 JDK에 넣을 계획은 아마 없을 것이다. Helidon은 OpenJDK와 같은 거버넌스 구조를 따르게 되고, 더 넓은 오픈소스 기여자를 모으기를 기대한다.
- **"의향(intent)"이라는 점이 중요하다.** OpenJDK는 독립된 커뮤니티라 누구도 일방적으로 밀어붙일 수 없다. 세부 사항은 모두 미정이다.

릴리스 주기에 대해 Joe는 JDK 릴리스 주기를 따르고, tip-and-tail을 하면서 **최소 JDK 요구 버전도 함께 올려 갈 것**이라고 답했다. Nicolai는 새 기능을 정말 일찍 채택하겠다는 뜻이라고 받았다.

### preview 기능은 쓸 수 있을까 [11:34]

Nicolai가 preview 기능을 쓰는 버전도 낼 계획인지 묻자 Joe는 "복잡하다"고 답한다. Helidon은 모듈화가 잘 되어 있으니, 독립적인 기능이라면 "Java 26을 쓴다면 Java 26에서만 동작하는 이 모듈을 추가하라"는 식으로 할 수 있다. 하지만 structured concurrency처럼 흥미로운 기능의 상당수는 코드 전반에 퍼지는 성격이라 그렇게 떼어 내기 어렵다.

Nicolai는 preview의 제약도 설명한다. preview 기능은 의도적으로 컴파일한 버전과 같은 버전에서만 실행되게 만들어졌다. 예를 들어 미래에 JDK 29와 함께 나온 Helidon이 preview 기능을 쓴다면, 그 Helidon jar는 Java 30에서 돌릴 수 없다. 이 제약 때문에 큰 프로젝트는 preview 기능을 채택하기 어렵다. Nicolai 자신의 프로젝트는 사용자가 한 명뿐이라 늘 preview를 쓴다며 웃었다.

## Helidon 4.4의 annotation 지원 [12:50]

마지막으로 Joe가 4.4의 변화를 하나 더 소개한다. Helidon SE API 위에 **annotation**을 계속 추가하고 있고, 현재는 Helidon의 preview 기능이다. fluent builder 대신 annotation으로 코드를 쓸 수 있다.

구현 방식이 특징이다. annotation은 컴파일 시점, 또는 컴파일 전에 처리되어 **소스 코드를 생성**한다. 바이트코드 조작이나 런타임 처리는 없다. Joe의 표현으로는 "bytecode malarkey" 없이 아주 단순하다. 4.4에서 이 부분을 계속 다듬고 있다.

## 정리

- Helidon 4는 virtual thread를 단순히 지원하는 데 그치지 않고, Netty 기반 비동기 서버를 버리고 "요청 하나에 virtual thread 하나"인 웹 서버로 새로 만들었다. 그 결과 handler에서 마음 놓고 블로킹해도 되는 단순한 프로그래밍 모델과 예측 가능한 지연을 얻었다.
- 스케줄링을 JVM에 맡기면 JDK의 virtual thread 개선을 자동으로 누리고, structured concurrency의 스레드 트리 덕분에 tracing ID 없이도 요청 흐름 전체를 디버깅할 수 있는 기반이 생긴다.
- 4.4는 Java 26 지원, 설정 기반 LangChain4j 통합(블로킹 Stream API 변환, agentic 지원), Helidon MCP 서버 지원, 소스 생성 방식의 SE annotation(preview)을 담았다.
- Helidon은 OpenJDK 프로젝트로 이관할 의향을 밝혔고, tip-and-tail 모델로 JDK 주기에 맞춰 최소 JDK 버전을 올려 갈 계획이다. JDK의 일부가 되는 것은 아니며, 세부 사항은 아직 정해지지 않았다.
- preview 기능은 컴파일한 버전과 실행 버전이 같아야 하는 제약 때문에 대형 프레임워크가 채택하기 어렵다. 독립적인 기능이라면 버전 전용 모듈로 분리하는 방식이 가능하다.
