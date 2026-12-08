---
index: 35
id: L5d966dUfhM
title: "Intelligent JVM Monitoring: Combining JDK Flight Recorder with AI"
title_ko: "지능형 JVM 모니터링: JDK Flight Recorder와 AI의 결합"
speakers: ["Yagmur Eren (Oracle)"]
type: talk
category: observability
tags: ["JFR", "JMX", "LangChain4j", "AI Agents", "Java Agent", "Self-Healing"]
tldr: "각 마이크로서비스의 JFR 이벤트를 Java agent로 중앙 서버에 스트리밍하고, LangChain4j 에이전트들(데이터 처리, 이상 탐지, self-healer)이 분석한 뒤 JMX로 런타임 설정을 바꿔 스스로 치유하는 모니터링 시스템을 만든다."
---

## 한눈에 보기
Oracle JVM sustaining 엔지니어 Yagmur Eren이 가상의 "Galaxy Cafe" 마이크로서비스 주문 시스템을 예로 들어, JFR, JMX, AI를 결합한 지능형 모니터링 구조를 단계별로 구현한다. 문제가 생길 때마다 서버에 접속해 JFR을 dump하고 JMC로 분석하는 방식은 원인이 다른 서비스에 있을 때 너무 늦다. 그래서 모든 서비스의 JFR 이벤트를 중앙으로 스트리밍하고, 분석은 AI 에이전트에게 맡기며, 조치는 JMX MBean으로 런타임에 적용한다. 데모에서는 주문이 폭주하자 에이전트가 이상을 탐지하고 상품 조회를 batch 모드로 자동 전환한다.

## 주요 내용
### 문제 상황과 목표 아키텍처 [00:00]
- Order, Customer, Product Catalog, Barista 서비스로 구성된 컨테이너 기반 마이크로서비스이며, 모두 JVM에서 동작한다
- 기존 방식(`-XX:StartFlightRecording`, `jcmd` dump, JMC 분석)은 서비스마다 수동으로 해야 하고, 원인을 찾았을 때는 문제가 이미 사라졌을 수 있다
- 목표: 각 서비스의 JFR을 중앙 모니터링 서비스로 스트리밍하고, AI가 분석하며, JMX로 런타임 self-healing을 한다

### JFR 이벤트 스트리밍 [05:18]
- 프로그램 방식으로 `RecordingStream`을 만들고 이벤트 핸들러에서 문자열로 변환해 모니터링 endpoint에 POST한다
- 기본 설정 두 가지: default(상시 사용, 오버헤드 1% 미만, 약 90개 이벤트)와 profile(이벤트가 더 많다)
- 모든 이벤트를 보내면 네트워크 트래픽이 커지므로 `custom-ai.jfc` 같은 커스텀 설정을 둔다. 모니터링 서버가 설정을 중앙에서 endpoint로 제공하고 각 서비스는 시작할 때 이를 가져온다
- 설정 항목 형식은 `jdk.EventName#field=value`. enabled=true인 이벤트에만 핸들러를 등록하고 `startAsync()`로 백그라운드에서 실행한다

### Java agent로 자동 적용 [10:31]
- `-javaagent:agent.jar`와 `premain` 메서드, manifest의 `Premain-Class`를 사용한다
- agent 인자로 모니터링 서버 URL과 서비스 이름을 전달한다
- premain이 느리거나 실패하면 애플리케이션 main이 지연되므로 별도 스레드에서 스트리밍을 시작하는 것이 좋다

### JMX와 self-healing MBean [12:39]
- JMX는 Java 5(2004)부터 있던 기능으로 모니터링과 동적 제어를 지원한다. `-Dcom.sun.management.jmxremote` 플래그로 활성화한다
- Standard MBean(인터페이스의 getter/setter가 attribute가 됨)과 Dynamic MBean(`getAttribute`, `setAttribute`, `invoke`, `getMBeanInfo`를 직접 구현)
- 예시 제어점: Product Catalog의 검색 캐시 비우기(operation), Order Service의 batch 조회 토글(attribute)
- platform MBean server에 `type=self-healing` ObjectName으로 등록한다. 모니터링 측은 `JMXConnector`와 `queryNames`로 해당 type만 골라 발견한다

### LangChain4j 에이전트 설계 [20:05]
- 처음에는 LLM 하나로 모든 일을 했지만 책임을 나눈 agentic 구조로 바꿨다. JFR 이벤트는 DB에 저장하고 스케줄 작업이 최근 이벤트를 읽는다
- JFR Data Processor: JFR 이벤트 문서를 읽는 도구와 이전 이벤트를 가져오는 도구(`@Tool`)로 raw 데이터를 구조화된 요약으로 만든다
- Anomaly Detector: 도구 없이 confidence score와 추가 데이터 필요 여부를 출력한다. 힙 스파이크 하나만 보고 단정하지 않게 한다
- Self-Healer: JMX에서 발견한 가능한 액션 목록을 system prompt에 주입한다. `getMBeanInfo`에 Descriptor로 action 이름과 `confirmation` 필드(사람 승인 필요 여부)를 붙이고 `MBeanOperationInfo`, `MBeanAttributeInfo`에 설명을 단다
- system prompt는 role, tools, context, output format 구조로 통일한다. 구조화 출력에서는 reasoning 필드를 앞에 둔다

### 워크플로 조립 [34:57]
- 모델은 Anthropic Haiku 4.5를 썼다(빠르고 tool calling에 강함). 세 에이전트가 하나의 chat model을 공유한다
- `@Agent` 인터페이스에 `@MemoryId` 서비스 이름과 `@V` context를 넘긴다. 서비스별로 메모리를 분리하고 최근 10개 메시지를 유지해 추세를 본다
- `outputKey("detection")`로 AgenticScope의 공유 변수에 결과를 쓴다. loop workflow(최대 5회)는 confidence와 moreDataRequired 조건으로 종료한다
- detection loop(processor와 detector)와 self-healer를 sequence workflow로 묶은 UntypedAgent를 `invoke`로 실행한다. 결정이 나면 JMX `setAttribute`로 원격 적용한다

### 데모 결과 [44:27]
- 평상시: 이상 없음. 주문이 폭주하자 detector가 confidence 72%로 추가 데이터를 요청하고, processor가 fetch older events를 호출한 뒤 confidence 90%로 이상을 확정한다
- self-healer가 enable batch를 결정해 `process decision` 도구로 실행하고, Order Service가 batch 모드로 전환된다. 치명적 액션이라면 이 지점에서 human-in-the-loop 승인을 받는다

## 인상적인 포인트
- LLM은 왼쪽에서 오른쪽으로 토큰을 생성하므로 결론보다 reasoning을 먼저 출력하게 하면 설명 가능성뿐 아니라 정확도도 올라간다는 설계 근거
- JMX Descriptor의 `confirmation` 필드로 액션의 위험도를 메타데이터로 표현하고 사람 승인 단계를 연결하는 아이디어
- 단일 LLM보다 역할을 나눈 에이전트와 루프·순차 workflow가 더 효율적이었다는 경험

## 실무 적용 포인트
- 커스텀 `.jfc`로 필요한 이벤트만 고른 뒤 `RecordingStream`과 `startAsync`로 중앙 수집 파이프라인을 만든다. agent의 premain에서는 별도 스레드를 쓴다
- 운영 중 바꾸고 싶은 설정(캐시 비우기, batch 토글 등)을 Dynamic MBean으로 노출하고 설명 메타데이터를 충실히 단다
- LangChain4j agentic 모듈의 loop/sequence workflow와 AgenticScope로 다단계 분석 파이프라인을 구성한다
- 자동 조치에는 confidence 임계값과 사람 승인 플래그를 반드시 둔다
