---
index: 35
id: L5d966dUfhM
title: "Intelligent JVM Monitoring: Combining JDK Flight Recorder with AI"
title_ko: "지능형 JVM 모니터링: JDK Flight Recorder와 AI의 결합"
speakers: ["Yağmur Eren (Oracle)"]
type: talk
category: observability
tags: ["JFR", "JMX", "LangChain4j", "AI Agents", "Java Agent", "Self-Healing", "MBean"]
tldr: "마이크로서비스마다 Java agent로 JFR 이벤트를 중앙 모니터링 서비스에 스트리밍하고, LangChain4j agentic 모듈로 만든 세 에이전트(JFR 데이터 처리, 이상 탐지, self-healer)가 분석·판단한 뒤 JMX MBean을 원격으로 조작해 런타임에 문제를 스스로 고치는 구조를 단계별로 구현한다."
---

## 개요

Oracle JVM sustaining engineering 팀의 Yağmur Eren이 동료 Joakim Nordström과 함께 준비한 세션이다(슬라이드에는 두 사람 이름이 올라 있고, 무대 발표는 Eren 혼자 했다). 발표는 우주 어딘가에서 외계인들이 커피를 주문하는 가상의 "Galaxy Café"를 무대로 삼는다. 이 카페는 매년 "Interplanetary Galactic Coffee Day"에 할인 행사를 하는데, 작년에는 주문이 몰리면서 대시보드가 빨갛게 물들고 고객 불만이 쏟아졌다. 올해는 같은 일이 반복되지 않도록 지능형 모니터링 시스템을 만들어 주자는 것이 발표의 이야기 줄기다.

문제의식은 단순하다. 지금까지 JFR을 쓰는 흔한 방식은 서비스 하나에서 recording을 켜 두었다가 문제가 생기면 엔지니어가 서버에 접속해 dump를 받고 JDK Mission Control(JMC)로 여는 것이다. 마이크로서비스 환경에서는 증상이 나타난 서비스와 원인이 있는 서비스가 다를 수 있어서, 이 방식으로는 원인을 찾았을 때 이미 문제가 사라져 있기 쉽다. 그래서 발표자는 세 가지 기술을 조합한다. JFR로 모든 서비스의 이벤트를 중앙으로 스트리밍하고, AI(LLM 에이전트)가 사람 대신 이벤트를 해석해 이상을 탐지하고, JMX로 런타임 설정을 바꿔 스스로 치유(self-healing)한다.

구성은 Introduction → JFR(이벤트 캡처, Java agent) → JMX(개념, 실전 적용) → AI(에이전트 설계, 프롬프트, tool, structured output, LangChain4j agentic 모듈) → 결과 → 요약 순서다. 마지막 데모에서는 주문 폭주를 합성으로 만들어 내자 에이전트들이 이상을 탐지하고, order-service의 상품 조회 방식을 SINGLE 모드에서 BATCH 모드로 원격 전환하는 과정을 로그로 보여 준다.

![작년 Interplanetary Galactic Coffee Day의 Galaxy Café 장애 대시보드](../slides/35_L5d966dUfhM/00m40s.jpg)

## Galaxy Café와 시스템 구조 [01:04]

장애 대시보드에는 분당 주문 처리량이 12,847 req/min까지 치솟고, 응답 시간이 평소 약 120ms에서 8,340ms로 늘어난 모습이 나온다. 에러율 71.9%, 실패 주문 4,860건, 큐 깊이 38.6K, DB 커넥션 풀 99.9% 사용, heap 사용률 93%, GC pause 3.8s, CPU 92% 같은 수치가 함께 표시되고, shipping-service는 timeout 상태다.

Galaxy Café는 커피와 원두를 주문하는 "above-the-cloud" 애플리케이션이고, 주문 시스템은 Java 기반 마이크로서비스로 구현되어 있다. 흐름은 다음과 같다 [02:30].

- 외계인 고객이 주문을 넣으면 **order-service**가 받는다.
- order-service는 **customer-service**에 고객 등록 여부를 검증한다.
- **product-catalog-service**에 주문한 상품이 있는지 확인한다.
- 문제가 없으면 **barista-service**가 음료를 준비하고 shipping courier가 배송한다.

각 서비스는 컨테이너 기반 클라우드 환경에서 각자의 JVM 위에 돈다.

![Galaxy Café 마이크로서비스 구조 (com.galaxycafe)](../slides/35_L5d966dUfhM/03m10s.jpg)

## 기존 JFR 사용 방식의 한계와 목표 [03:10]

JFR은 JDK, JVM, 애플리케이션 자체에서 이벤트를 내보내는 저오버헤드 모니터링 기능이다. 가장 흔한 사용법은 JVM 시작 시 `-XX:StartFlightRecording` 플래그로 recording을 켜는 것이다. order-service 성능이 떨어지면 엔지니어가 그 머신에 로그인해 JFR dump를 받고, 파일을 내려받아 JMC에서 분석한다.

![서비스마다 -XX:StartFlightRecording으로 .jfr 파일을 남기고 엔지니어가 하나씩 분석하는 기존 방식](../slides/35_L5d966dUfhM/04m30s.jpg)

발표자는 이 방식이 번거롭다고 지적한다. order-service에서 증상이 보여도 원인은 customer-service나 product-catalog-service에 있을 수 있고, 그러면 그쪽 recording도 따로 받아야 한다. 원인이 다른 서비스에 있다는 걸 알아냈을 즈음엔 실제 문제가 이미 사라졌을 수도 있다.

그래서 목표를 다음처럼 잡는다 [04:13].

1. 모든 마이크로서비스에서 JFR을 켜되, 로컬에 저장하지 않고 **중앙 모니터링 시스템으로 스트리밍**한다.
2. 모니터링 서비스 쪽에서는 엔지니어가 이벤트를 수동으로 보는 대신 **AI가 분석**한다.
3. 더 자동화하기 위해 이상이 감지되면 **JMX로 런타임에 조치**를 취해 성능 문제를 고친다.

## JFR 이벤트 캡처 [05:35]

recording을 시작하는 방법은 세 가지다.

- `-XX:StartFlightRecording`: JVM 시작과 동시에 recording 시작
- `jcmd <pid> JFR.start`: 이미 실행 중인 애플리케이션에 PID로 recording 시작
- `import jdk.jfr.*`: JFR API로 프로그램에서 직접 제어

```bash
java -XX:StartFlightRecording \
     -jar order-service-1.0.0.jar
```

이번 시스템은 캡처한 이벤트를 모니터링 서버로 보내야 하므로 JFR API를 쓴다. `JFRStreamer` 클래스에 `captureAndSend` 메서드를 두고, 모니터링 시스템(AI 서버)과의 `ServerConnection`을 인자로 받는다. recording stream을 만들려면 먼저 JFR configuration이 필요하다. JDK에는 표준 설정 두 개가 들어 있고, OpenJDK 소스의 `src/jdk.jfr/share/conf/jfr/` 아래 `default.jfc`, `profile.jfc`로 볼 수 있다.

- **default**: 상시 켜 두는 용도. 오버헤드 1% 미만.
- **profile**: 이벤트를 더 켜서 오버헤드가 약간 늘지만 프로파일링에는 여전히 적합하다.

```java
import jdk.jfr.Configuration;
import jdk.jfr.consumer.RecordingStream;

public class JFRStreamer {
    public void captureAndSend(ServerConnection aiServer) {
        Configuration config = Configuration.getConfiguration("default");
        ...
```

configuration이 있으면 `RecordingStream`을 만들고 이벤트 핸들러를 등록한다. 핸들러는 JFR 이벤트가 올 때마다 호출되며, 가장 단순한 형태의 `handleEvent()`는 `RecordedEvent`를 문자열로 바꿔 모니터링 시스템이 읽을 수 있는 endpoint에 POST한다.

```java
public class JFRStreamer {
    public void captureAndSend(ServerConnection aiServer) {
        Configuration config = Configuration.getConfiguration("default");

        RecordingStream recording = new RecordingStream(config);

        recording.onEvent(aiServer::handleEvent);
        ...
    }
}

public class ServerConnection { // aiServer
    ...
    public void handleEvent(RecordedEvent event) {
        String data = event.toString();
        client.sendAsync(eventRequest.POST(
            HttpRequest.BodyPublishers.ofString(data)).build(),
            HttpResponse.BodyHandlers.discarding());
    }
}
```

### 모든 이벤트를 보내면 생기는 문제와 커스텀 설정 [07:22]

default 설정을 그대로 쓰고 모든 이벤트를 보내면 HTTP 호출이 지나치게 많아진다. default는 상시 사용을 전제로 설계됐지만 그래도 약 90종의 이벤트를 켠다. 이벤트마다 네트워크로 보내는 핸들러라면 트래픽이 감당하기 어렵다.

그래서 설정 파일에서 configuration을 로드하고, 이번 용도에 필요한 이벤트만 켠다. 방법은 두 가지다.

- 각 마이크로서비스에 `custom-ai.jfc` 같은 커스텀 JFR 설정 파일을 둔다.
- 모니터링 서비스 쪽에만 중앙 설정을 두고, `getConfig()`로 설정 endpoint를 노출한다. 각 마이크로서비스는 시작할 때 이를 가져온다(이 부분은 다음 절의 Java agent가 담당한다).

모니터링 서비스 쪽 `getConfig`는 요청 헤더의 서비스 이름으로 `<serviceName>.jfc`를 classpath에서 찾아 돌려주는 Spring endpoint다. 서비스마다 다른 설정을 내려줄 수 있다.

```java
// ServerConnection aiServer
@GetMapping("/configuration")
public ResponseEntity<Resource> getConfig (
            @RequestHeader("ServiceName") String serviceName) {
    Resource resource = new ClassPathResource(serviceName + ".jfc");
    return ResponseEntity.ok(resource);
}
```

받아 온 응답을 `Configuration.create`에 넘겨 recording stream을 만든다. 설정 항목은 `jdk.<EventName>#<field> <value>` 형식으로 전달된다.

```
jdk.MethodTrace#enabled    true
jdk.MethodTrace#threshold  1 ms
```

설정 항목을 순회하며 `#enabled`가 `true`인 이벤트에만 핸들러를 등록하고, 마지막에 `startAsync()`를 호출한다. 이렇게 하면 recording stream이 백그라운드에서 돌아서 애플리케이션을 블로킹하지 않는다 [09:29].

```java
public class JFRStreamer {
    public void captureAndSend(ServerConnection aiServer) {
        // Configuration config = Configuration.getConfiguration("default");
        // Configuration config = Configuration.create(Path.of("custom-ai.jfc"));
        Configuration config = Configuration.create(aiServer.getConfig());
        RecordingStream recording = new RecordingStream(config);

        for (Map.Entry<String, String> entry : config.getSettings().entrySet()) {
            if (entry.getKey().endsWith("#enabled") &&
                entry.getValue().equals("true")) {

                final String eventName = entry.getKey().split("#")[0];
                recording.onEvent(eventName, aiServer::handleEvent);
            }
        }
        recording.startAsync();
    }
}
```

## Java agent로 모든 서비스에 자동 적용 [10:25]

각 마이크로서비스가 시작할 때 위 스트리밍을 자동으로 켜기 위해 Java agent를 쓴다. 애플리케이션을 띄울 때 `-javaagent:<agent.jar>` 플래그만 붙이면 된다. agent JAR을 만들려면 두 가지가 필요하다.

- `premain` 메서드: JVM이 애플리케이션의 `main`을 실행하기 전에 호출된다.
- manifest 파일: `premain`이 있는 클래스(여기서는 `Agent`)를 `Premain-Class` 속성으로 지정한다.

```bash
java \
  -javaagent:agent.jar=... \
  -jar order-service-1.0.0.jar
```

```
# MANIFEST.MF
Manifest-Version: 1.0
Premain-Class: org.oracle.ai.agent.Agent
```

agent 인자로는 JFR 이벤트를 보낼 모니터링 서비스의 base URL과, 어느 서비스에서 온 이벤트인지 구분하기 위한 마이크로서비스 이름을 쉼표로 이어 넘긴다. `premain` 안에서는 `ServerConnection`으로 모니터링 서버에 연결하고 앞서 만든 `JFRStreamer`로 스트리밍을 시작한다.

주의할 점도 짚는다 [11:36]. `premain`에서 시간이 오래 걸리는 작업을 하거나 예외가 나면 애플리케이션 `main` 시작이 늦어진다. 그래서 `premain`에서는 새 스레드를 띄워 작업을 넘기고 애플리케이션은 정상적으로 시작되게 하는 편이 좋다. 최종 코드는 다음과 같다(슬라이드에서는 메서드 이름이 `captureJFRStream`으로 적혀 있다).

```java
package org.oracle.ai.agent;

public class Agent {
    public static void premain(String agentArgs) {
        String args[] = agentArgs.split(",");
        if (args.length != 2) {
            reportErrorAndReturn();
        }
        URI serverURI      = URI.create(args[0]);
        String serviceName = args[1];

        Thread t = new Thread(() -> {
            ServerConnection aiServer = new ServerConnection(serverURI, serviceName);
            JFRStreamer streamer = new JFRStreamer(aiServer);
            streamer.captureJFRStream();
        });
        t.start();
    }
}
```

![각 서비스에 붙은 agent가 JFR metrics를 모니터링 서비스로 보내는 구조](../slides/35_L5d966dUfhM/12m45s.jpg)

## JMX 기초 [12:55]

JMX(Java Management Extensions)는 2004년 Java 5에서 도입된 오래된 기능이다. 유행하는 신기술은 아니지만 강력하다. 슬라이드에 정리된 특징은 다음과 같다.

- **Key Features**: 애플리케이션 상태와 성능 모니터링, 런타임에 애플리케이션 설정·제어 변경, 로컬·원격 모두 동작
- **History**: Java 5(2004) 도입
- **Common Uses**: WebLogic, Tomcat 같은 애플리케이션 서버 관리, jconsole 같은 JVM 모니터링 도구

JMX는 `-Dcom.sun.management.jmxremote` 계열 플래그로 켠다. 포트를 지정하고, 로컬 테스트나 개발 중에는 SSL과 인증을 끌 수도 있다.

핵심 개념은 MBean(managed bean)이다. MBean server에는 기본 MBean이 이미 등록되어 있고, 직접 만든 MBean도 등록할 수 있다. JMX 클라이언트는 MBean server에 등록된 MBean과 상호작용한다. MBean은 두 가지를 노출한다.

- **Attributes**: getter/setter로 설정을 읽고 쓴다.
- **Operations**: 어떤 동작이나 작업을 수행하는 메서드다.

MBean 종류로는 두 가지를 다룬다 [14:48].

**Standard MBean**은 그냥 Java 인터페이스다. getter/setter가 attribute가 되고 나머지 메서드가 operation이 되며, MBean server가 reflection으로 이를 JMX에 노출한다.

```java
public interface FooMBean {
    int getBar();
    void setBar(int bar);
}

class FooMBeanImpl implements FooMBean {
    private int bar;
    public int getBar()
        return bar;
    public void setBar(int bar)
        this.bar = bar;
}
```

**Dynamic MBean**은 `DynamicMBean` 인터페이스를 직접 구현한다. `getAttribute`, `setAttribute`, `invoke`, `getMBeanInfo` 같은 메서드를 제공하므로 메타데이터와 동작을 모두 프로그램으로 정의할 수 있고, 메타데이터를 다루는 데 더 유연하다. 이번 시스템은 dynamic MBean을 쓴다.

## JMX 실전: 무엇을 제어할 것인가 [15:50]

병목은 주문을 넣는 경로다. order-service가 주문을 받으면 customer-service에 고객을 검증하고 product-catalog-service에서 상품을 가져온다. 여기서 제어할 수 있는 지점으로 두 가지를 예로 든다.

- **product-catalog-service의 검색 캐시**: 메모리 압박을 막기 위해 때때로 비울 수 있다.
- **order-service의 상품 조회 방식**: 평소에는 상품을 하나씩 가져오는 편이 빠르지만, 바쁜 날에는 batch로 가져오는 편이 낫다. order-service 코드에서는 상품을 가져올 때 batch가 켜져 있는지 확인하고, 꺼져 있으면 single 모드로 가져온다.

```
// order-service (슬라이드의 의사 코드)
fetchProducts(list of products)
  if batchConfig.isBatchEnabled
     Using BATCH mode to fetch {} products"
     return fetchProductsBatch(list of product IDs);
  else
     Using SINGLE mode to fetch {} products"
     return = fetchProduct(product ID);
```

### MBean 등록 [17:15]

order-service 안에서 `DynamicMBean`을 구현한 `BatchConfig` 클래스를 만든다. 먼저 platform MBean server를 얻는다. platform MBean server는 JVM에 내장된 JMX 서버로, 마이크로서비스와 같은 JVM에서 돈다. 다음으로 `ObjectName`을 만든다. 앞부분은 패키지 이름이고, 그 뒤에 key-value 쌍을 붙여 같은 서버에 등록된 다른 MBean과 구분한다. 이 MBean이 self-healing 설정에 쓰인다는 표시로 `type=SelfHealing`을 붙이고, 서비스 이름과 MBean 이름도 넣는다. 그 뒤 서버에 등록하면 포트 9011 같은 곳에서 활성 MBean이 된다.

```java
package com.galaxycafe.orders.config;

public class BatchConfig implements DynamicMBean {
  public void init() {
    MBeanServer server = ManagementFactory.getPlatformMBeanServer();

    objectName = new ObjectName(
      "com.galaxycafe:" +
      "type=SelfHealing," +
      "service=order-service," +
      "name=BatchConfig");

    server.registerMBean(this, objectName);
```

![BatchConfig MBean 등록 흐름: platform MBean server 획득 → ObjectName 생성 → 등록](../slides/35_L5d966dUfhM/18m35s.jpg)

### Operations와 Attributes [18:40]

operation은 원격으로 호출할 수 있는 메서드다. `invoke`를 override해서, 받은 action 이름이 `clearCache`면 캐시를 비운다(product-catalog 예). attribute는 JMX로 노출되는 읽기/쓰기 속성이다. `getAttribute`, `setAttribute`를 override해 `BatchEnabled` 값을 읽고 쓴다(order 예).

```java
// JMX Operations (e.g. product-catalog)
package com.galaxycafe.catalog.config;

@Override
public Object invoke(String actionName, ...) {
    if ("clearCache".equals(actionName)) {
        clearCache();  // Execute the operation
        return null; }
```

```java
// JMX Attributes (e.g. order)
package com.galaxycafe.orders.config;

@Override
public Object getAttribute(String attribute){
  if ("BatchEnabled".equals(attribute))
     return batchEnabled; }

@Override
public void setAttribute(Attribute attribute) {
  if ("BatchEnabled".equals(attribute.getName())) {
    setBatchEnabled((Boolean) attribute.getValue());}
```

### MBean 탐색 [19:25]

이제 모니터링 서비스 쪽이다. 모니터링 서비스는 어떤 마이크로서비스가 있고 어떤 MBean이 있는지 모른다. 그래서 `MBeanDiscoveryService`를 만들어 탐색한다. `JMXServiceURL`로 포트 9011 등에 `JMXConnector`를 연결해 원격 MBean server와 연결을 맺고, `queryNames`로 등록된 MBean 목록 전체를 받는다. 관심 있는 것은 self-healing용 MBean뿐이므로 `type` 속성이 `SelfHealing`인 것만 걸러 낸다.

```java
package org.oracle.ai;

public class MBeanDiscoveryService {
  discoverMBeans() {
    JMXConnector connector = JMXConnectorFactory.connect(new
        JMXServiceURL("service:jmx:rmi:///jndi/rmi://server:9011/jmxrmi"));
    MBeanServerConnection connection =
        connector.getMBeanServerConnection();
    mbeans = connection.queryNames(null, null);
    for (ObjectName mbean : mbeans) {
      if ("SelfHealing".equals(mbean.getKeyProperty("type"))) {
        ...
```

## AI 파트: 단일 LLM에서 에이전트 팀으로 [20:40]

발표자는 처음엔 LLM 하나에 모든 일을 맡기는 기본적인 접근을 썼다고 한다. 그러다 책임을 여러 LLM으로 나누는 편이 더 효율적이라는 걸 알고 agentic 방식으로 옮겼고, 발표에서는 이 버전을 설명한다.

먼저 JFR 이벤트가 AI 서비스까지 가는 경로다. Java agent가 시작한 recording이 캡처한 이벤트를 endpoint에 POST하면, 모니터링 서비스의 `JfrEventService`가 이를 받아 DB에 저장한다. AI Service는 scheduled task로 주기적으로 실행되며 DB에서 최근 JFR 이벤트를 읽는다. 구현에는 LangChain4j를 쓴다.

![모니터링 서비스 내부: JfrEventService → DB → scheduled task → AI Service](../slides/35_L5d966dUfhM/22m10s.jpg)

### 엔지니어 팀에 비유한 에이전트 설계 [22:25]

문제를 나누기 위해 JFR 데이터를 해석하는 작은 엔지니어 팀을 상상해 보자고 한다.

- **노란 엔지니어**: 원시 JFR 데이터를 받아 해석하고 요약을 쓴다. 모든 JFR 이벤트와 그 필드·단위 설명이 담긴 문서에 접근할 수 있고, 이 맥락을 이용해 가공된 데이터를 만든다.
- **파란 엔지니어**: 가공된 데이터를 보고 문제가 있는지 판단한다. 확신하려면 데이터가 더 필요할 경우 노란 엔지니어에게 더 요청한다. 두 사람은 **loop workflow**로 협업한다.
- **초록 엔지니어**: 파란 엔지니어의 결과를 받아 조치 계획을 세운다. 마이크로서비스에 접근·제어 권한이 있어서 런타임에 설정을 바꾼다.

한 걸음 물러서 보면 loop workflow와 초록 엔지니어가 **sequential workflow**를 이룬다. 이 엔지니어들을 AI 에이전트로 바꾸면 노랑은 JFR data processor, 파랑은 anomaly detector, 초록은 self-healer가 된다.

![AI 에이전트 구성: JFR data → (data processor ⇄ anomaly detector loop) → self-healer](../slides/35_L5d966dUfhM/24m25s.jpg)

## 에이전트별 시스템 프롬프트와 tool [25:25]

세 에이전트의 구현은 거의 같아서, 시스템 프롬프트를 중심으로 보고 각 에이전트의 특이점만 짚는다. 시스템 프롬프트는 `[ROLE]`, `[TOOL]`, `[CONTEXT]`, `[OUTPUT FORMAT]`으로 구조화한다.

### JFR data processor

```java
String JFR_DATA_PROCESSOR_SYSTEM_PROMPT = """

[ROLE]      You are JfrDataProcessor.

[TOOL]      You have two tools:
            -readJfrDocumentation: call it when you need to understand what
JFR event types measure.
            -fetchOlderEvents: call it only when you are being invoked again
after a previous processing attempt, you see the same events already in your
conversation history.

[CONTEXT]   Transform raw JFR events (including any older events you fetch)
into compact, structured context.
            Focus on signal over noise; keep metric names stable.
            Include concrete evidence lines.
            Do not recommend healing actions.

[OUTPUT FORMAT]  Return valid JSON matching ProcessedJfrContext. """
```

### Tool(function) calling [26:22]

Tool calling은 LLM이 구조화된 방식으로 함수를 호출하게 해 준다. LLM이 쓸 메서드에 `@Tool`을 붙이기만 하면 된다. 에이전트는 여러 tool 중 그때 맞는 것을 골라 인자를 채워 호출하고, 결과는 다시 모델에 들어가 응답을 이어 가거나 마무리하는 데 쓰인다.

```java
class JfrDataProcessorTools {

    @Tool("Read the JFR event documentation to understand what JFR events
measure. Use this when you need context about event types you're analyzing.")
    public String readJfrDocumentation() {

        load "JfrEventDescriptions.md" from classpath
        if missing → return "Documentation file not found."
        else → return full file content
    }
}
```

`readJfrDocumentation`은 특별할 게 없다. 문서를 읽어 에이전트에 돌려준다. 예를 들어 원시 데이터에 `jdk.ObjectAllocationSample`이 있으면 에이전트가 문서를 참조해 의미를 파악하고, 해석된 요약을 만든다. 두 번째 tool `fetchOlderEvents`도 구조가 같다. 서비스의 더 오래된 이벤트를 가져와(시간 창을 늘려) JSON 문자열로 돌려주며, 결과는 에이전트가 가공해 다음 에이전트에 넘긴다.

### Anomaly detector: 확신도 가이드라인 [28:40]

anomaly detector에는 tool이 없다. 눈여겨볼 부분은 context에 넣은 짧은 가이드라인이다. heap 사용량이 한 번 튀었다는 이유만으로 "이상 감지"를 선언하지 않도록, 근거를 쌓아 확신도 점수를 내게 한다.

```java
String ANOMALY_DETECTOR_SYSTEM_PROMPT = """

[ROLE]     You are AnomalyDetector.
           Analyze JFR context to assess system health. Report findings only.
[CONTEXT]  Set moreDataRequired=true if the historical window is still insufficient
for a confident assessment.

       Confidence guidelines:

        0.90+       Sustained anomaly across multiple data points
        0.80-0.89   Clear evidence in current window
        0.50-0.79   Possible issue; set moreDataRequired=true to request more history
        Below 0.50  Insufficient evidence; set moreDataRequired=true

[OUTPUT FORMAT] Return ONLY valid JSON matching DetectionOutput. Do not wrap in XML
tags or markdown code blocks.
```

### Structured output과 "답보다 추론을 먼저" [29:32]

출력 형식은 LangChain4j의 structured output 패키지에 있는 `@Description`으로 정의한다. 이 annotation은 각 필드가 무엇을 뜻하는지 모델에 알려 준다.

```java
import dev.langchain4j.model.output.structured.Description;

public static class DetectionOutput {
    @Description("What is wrong, or confirmation the system is healthy")
    public String reasoning;

    @Description("Service name")
    public String serviceName;

    @Description("Key metrics that influenced the assessment")
    public Map<String, Object> keyMetrics = Map.of();

    @Description("Trend observed in the data")
    public String trendAnalysis;

    @Description("True if an anomaly is detected")
    public boolean anomalyDetected;

    @Description("Confidence in the assessment, 0.0 to 1.0")
    public double confidence;

    @Description("True if more historical data is needed to make a confident assessment")
    public boolean moreDataRequired;
}
```

필드 순서에는 의도가 있다. `reasoning`이 맨 앞이다. LLM은 앞선 토큰을 바탕으로 왼쪽에서 오른쪽으로 텍스트를 생성한다. 답을 먼저 요구하면 모델은 문제를 끝까지 따져 보기 전에 답을 정해 버린다. 추론을 먼저 쓰게 하면 그 중간 단계가 뒤에 올 토큰의 확률 분포를 바꿔서 올바른 답이 나올 가능성이 높아진다. 설명 가능성만이 아니라 실제 성능도 좋아진다는 것이 발표자의 설명이다.

### Self-healer: 가능한 조치를 JMX에서 받아 프롬프트에 주입 [30:37]

self-healer도 같은 구조(role, tool, context, output format)다. 다른 점은 이 에이전트가 어떤 마이크로서비스에서 어떤 조치가 가능한지 모른다는 것이다. 그래서 `[AVAILABLE ACTIONS <- RECEIVE VIA JMX]` 자리에 JMX에서 받은 정보를 주입한다.

```java
String JFR_DATA_PROCESSOR_SYSTEM_PROMPT = """
[ROLE]      You are SelfHealer.
[TOOL]      You have a tool (processDecision) — call it only when action is
clearly justified. Prefer no action (NONE) when confidence is weak.

            [AVAILABLE ACTIONS <- RECEIVE VIA JMX]

[CONTEXT]   Based on AnomalyDetector insights, decide whether to execute a
healing action.

[OUTPUT FORMAT] Return valid JSON matching HealingOutput."""
```

(슬라이드의 변수명은 `JFR_DATA_PROCESSOR_SYSTEM_PROMPT`로 되어 있지만 내용은 self-healer 프롬프트다.)

## JMX 메타데이터로 조치 목록 만들기 [31:41]

조치 목록을 만들기 위해 JMX로 돌아간다. 앞서 만든 operation과 attribute에 메타데이터를 붙이려고 `getMBeanInfo`를 override한다. JMX API의 `Descriptor`로 필드를 만든다.

- `ai.action`: 조치 이름
- `ai.confirmation`: true/false. 위험한 조치라면 true로 두어 실행 전에 사람의 확인을 받도록 표시한다.

operation 메타데이터는 `MBeanOperationInfo`로 붙인다. 이름, 텍스트 설명(LLM에 그대로 전달되므로 중요하다), 파라미터, 반환 타입을 넣는다. `MBeanOperationInfo.ACTION`은 이 operation이 MBean 상태를 바꾸지만 아무것도 반환하지 않는다는 뜻이다(다른 종류는 문서 참고). attribute는 `MBeanAttributeInfo`로 이름, 타입, 설명, 쓰기 가능 여부를 지정한다.

```java
// product-catalog
@Override
public MBeanInfo getMBeanInfo() {
    Descriptor descriptor = new DescriptorSupport();
    descriptor.setField("ai.action", "CLEAR_CACHE");
    descriptor.setField("ai.confirmation", TRUE);

    MBeanOperationInfo[] operations = new MBeanOperationInfo[] {
        new MBeanOperationInfo(
            "clearCache",                // operation name
            "Clears all cache...",       // description
            null,                        // parameters (null if none)
            "void",                      // return type
            MBeanOperationInfo.ACTION,
            descriptor)};

    return new MBeanInfo(operations);
}
```

```java
// order
@Override
public MBeanInfo getMBeanInfo() {
  Descriptor descriptor = new DescriptorSupport();
  descriptor.setField("ai.action", "ENABLE_BATCH");
  descriptor.setField("ai.confirmation", FALSE);

  MBeanAttributeInfo[] attributes = new MBeanAttributeInfo[] {
    new MBeanAttributeInfo(
      "BatchEnabled",          // attribute name
      "boolean",               // type
      "Enable or disable...",  // description
      true,                    // readable, writable
      true,
      descriptor)};
  return new MBeanInfo(attributes);}
```

모니터링 서비스의 `MBeanDiscoveryService`는 `type=SelfHealing`으로 거른 MBean마다 방금 override한 `getMBeanInfo`를 호출해 메타데이터를 얻는다 [33:50]. 이를 self-healer 시스템 프롬프트에 주입하면, 에이전트는 어느 서비스에서 어떤 조치가 가능한지 알게 된다. 주입된 프롬프트는 다음과 같다.

```
You are SelfHealer.
Based on AnomalyDetector insights, decide whether to execute a healing action.
You have a tool (processDecision) — call it only when action is clearly justified.
Prefer no action (NONE) when confidence is weak.

 SERVICE:      product-catalog-service
 ACTION:       CLEAR_CACHE
 DESCRIPTION:  Cache Management - Controls the product search cache.
The cache stores search results by origin to improve performance but can grow
unbounded causing memory pressure.

 SERVICE:      order-service
 ACTION:       ENABLE_BATCH
 DESCRIPTION:  Batch Mode Configuration - Controls whether order-service uses
batch fetching (1 request) or individual fetching (N requests) for products.
Use action when detecting N+1 HTTP call patterns.

 ...

Return valid JSON matching HealingOutput.
```

## LangChain4j agentic 모듈로 조립하기 [34:55]

LangChain4j 문서는 `ChatModel`, `ChatMessage`, `ChatMemory`, `UserMessage` 같은 것을 low-level 컴포넌트로 분류한다. 이것들을 직접 엮으려면 신경 쓸 게 많다. agentic 모듈은 그 위의 추상화 계층이라 각 컴포넌트를 어떻게 오케스트레이션할지 고민하지 않아도 되고, tool 연동과 에이전트별 메모리 제공도 간편하다.

### Chat model [35:59]

모델 선택은 늘 까다롭고 판단 기준도 여러 가지다. 이 시스템에서는 빠르고 tool calling에 강한 Anthropic의 Haiku 4.5를 골랐고, 세 에이전트가 같은 모델을 쓰므로 chat model은 하나만 만든다. temperature 같은 파라미터도 조정할 수 있다.

```java
chatModel = AnthropicChatModel.builder()
        .apiKey(anthropicApiKey)
        .modelName("haiku4.5")
        .temperature(0.7)
        .timeout(Duration.ofSeconds(timeoutSeconds))
        .logResponses(true)
        .build();
```

### 에이전트 인터페이스 [37:03]

에이전트마다 인터페이스를 정의하고 `@Agent`와 `@UserMessage`를 붙인다. 메서드 인자는 두 개다.

- `@MemoryId String serviceName`: 마이크로서비스들은 각자 다른 JVM에서 돌므로 따로 분석해야 한다. 그래서 에이전트가 서비스별로 메모리를 따로 갖게 한다.
- `@V("context") String context`: `V`는 variable의 약자로 보이며, 프롬프트 템플릿 변수가 된다. 이 값이 user message의 `{{context}}` 자리에 주입된다.

```java
public interface JfrDataProcessor {
    @Agent(value = "Process raw JFR events into concise LLM-ready context")
    @UserMessage("""
        Analyze the following JFR events for service: {{serviceName}}
        {{context}}
        Extract key metrics, identify event types, and provide evidence of system behavior. """)
    ProcessedJfrContext process(@MemoryId String serviceName, @V("context") String context);
}

public interface AnomalyDetector {
    @Agent(value = "Detect anomalies from processed context")
    @UserMessage("""
        Assess system health for service: {{serviceName}}
        Processed JFR Context:
         {{context}}
        Determine if anomalies exist, provide confidence score, and explain your reasoning.""")
    DetectionOutput detect(@MemoryId String serviceName, @V("context") String context);
}

public interface SelfHealer {
    @Agent(value = "Choose final healing action from detection output")
    @UserMessage("""
        Review anomaly detection results for service: {{serviceName}}
        Detection Output:
         {{context}}
        Decide if a healing action is warranted. Only recommend action if confidence is high
        and evidence is clear.""")
    HealingOutput heal(@MemoryId String serviceName, @V("context") String context);
}
```

### agentBuilder [38:07]

`AgenticServices.agentBuilder`에 인터페이스를 넘기고 chat model, chat memory, 시스템 프롬프트, tool 클래스를 지정해 인스턴스를 만든다. chat memory는 한 줄로 최근 10개 메시지를 유지하게 했다. 지난 몇 분간의 추세를 보라고 요구하기 때문에 메모리가 중요하다. anomaly detector에는 tool이 없고, self-healer의 시스템 프롬프트는 JMX 정보를 주입해 만드는 `buildSelfHealerPrompt()`에서 온다.

```java
JfrDataProcessor dataProcessor = AgenticServices.agentBuilder(JfrDataProcessor.class)
        .chatModel(chatModel)
        .chatMemoryProvider(memoryId -> MessageWindowChatMemory.withMaxMessages(10))
        .systemMessageProvider(id -> JFR_DATA_PROCESSOR_SYSTEM_PROMPT)
        .tools(new JfrDataProcessorTools())
        .build();

AnomalyDetector anomalyDetector = AgenticServices.agentBuilder(AnomalyDetector.class)
        .chatModel(chatModel)
        .chatMemoryProvider(memoryId -> MessageWindowChatMemory.withMaxMessages(10))
        .systemMessageProvider(id -> ANOMALY_DETECTOR_SYSTEM_PROMPT)
        // No tool available
        .outputKey("detection")
        .build();

SelfHealer selfHealer = AgenticServices.agentBuilder(SelfHealer.class)
        .chatModel(chatModel)
        .chatMemoryProvider(memoryId -> MessageWindowChatMemory.withMaxMessages(10))
        .systemMessageProvider(id -> buildSelfHealerPrompt())
        .tools(new HealingTools())
        .build();
```

(anomaly detector의 `.outputKey("detection")`은 다음 절의 AgenticScope에서 쓰인다.)

### AgenticScope와 loop workflow [40:13]

남은 질문은 data processor가 anomaly detector의 추가 데이터 요청을 어떻게 아느냐다. 직접 알 방법은 없다. 그래서 LangChain4j의 **AgenticScope**를 쓴다. anomaly detector에 `outputKey`로 출력 이름(예: `detection`)을 붙이면 그 출력이 시스템의 다른 에이전트들과 공유되는 변수가 된다. 문서의 정의대로, agentic scope는 에이전트들이 공유 변수로 데이터를 저장하고 읽으며 협업하는 공유 컨텍스트다. 한 에이전트가 결과를 써서 공개하면 다른 에이전트가 읽어 자기 작업에 쓴다.

이 공유 변수는 data processor가 직접 읽지 않고 loop workflow에서 쓴다. `loopBuilder`로 detection loop를 만들고, 이름과 최대 반복 횟수(5)를 지정한다. 그대로 두면 루프가 끝나지 않을 수 있으니 exit condition을 준다. scope에서 `detection` 상태를 읽어 null이면 빠져나가지 않고, `moreDataRequired`가 false이거나 confidence가 0.75 이상이면 루프를 끝낸다.

```java
detectionLoop = AgenticServices.loopBuilder()
            .name("detection-loop")
            .maxIterations(5)
            .exitCondition((AgenticScope scope) -> {
              DetectionOutput detection = scope.readState("detection", null);
              if (detection == null) return false;
              return !detection.moreDataRequired || detection.confidence >= 0.75;})
            })
            .subAgents(dataProcessor, anomalyDetector)
            .build();
```

### Sequential workflow와 실행 [42:20]

detection loop는 따로 인터페이스를 만들지 않았으므로 타입이 없다. LangChain4j에서는 이런 범용 에이전트를 `UntypedAgent`로 다룬다. detection loop를 self-healer와 함께 sequential workflow에 넣는다. `sequenceBuilder`에 이름과 sub-agent(detection loop, self-healer)를 넘기면 decision sequence가 만들어진다. `UntypedAgent`에는 `invoke` 메서드가 있어서, 서비스 이름과 원시 JFR 데이터를 Map으로 넘기면 결과를 받는다.

```java
private UntypedAgent detectionLoop;
private UntypedAgent decisionSequence;

detectionLoop = AgenticServices.loopBuilder()
            ...
            .build();

decisionSequence = AgenticServices.sequenceBuilder()
            .name("decision-sequence")
            .subAgents(detectionLoop, selfHealer)
            .build();
...
Object result = decisionSequence.invoke(input);
```

(슬라이드 전환 화면에서 `input`이 `"memoryId", serviceName`과 `"context", "Events (JSON):\n" + eventsJson`으로 구성되는 부분이 흐릿하게 보인다.)

세 에이전트를 정리한 표는 다음과 같다 [43:15].

| Agent | Context | @Tool | Output format |
|---|---|---|---|
| JfrDataProcessor | 원시 JFR 데이터 처리 | readJfrDocumentation, fetchOlderEvents | ProcessedJfrContext {serviceName, summary, evidence, eventTypes, processedMetrics} |
| AnomalyDetector | 시스템 상태 평가 | 없음 | DetectionOutput {reasoning, serviceName, keyMetrics, anomalyDetected, confidence, moreDataRequired} |
| SelfHealer | 필요하면 healing action 결정·실행 | processDecision | HealingOutput {reasoning, trendAnalysis, action, confidence} |

## 전체 흐름 완성 [43:50]

처음의 모니터링 서비스 다이어그램을 완성하면 다음과 같다.

1. 각 마이크로서비스의 Java agent가 JFR recording을 시작하고, 캡처한 이벤트를 `JfrEventService`에 POST한다.
2. 이벤트는 DB에 저장되고, scheduled task가 AI Service를 주기적으로 실행한다.
3. `MBeanDiscovery`가 사용 가능한 조치 목록을 AI Service에 넘기고, AI Service는 이를 넣어 self-healer 프롬프트를 만든다.
4. 에이전트들이 협업해 결정을 내린다(예: `ENABLE_BATCH`).
5. AI Service가 `invoke(action, serviceName)`을 호출하면, `JMXClient`가 `JMXConnectorFactory.connect()` 후 `connection.setAttribute` 또는 `connection.invoke()`로 원격 서비스에 적용한다.
6. order-service에 batch 처리가 켜지고, 호출 성공 결과가 돌아온다.

![Analysis and Execution: 모니터링 서비스 전체 흐름](../slides/35_L5d966dUfhM/45m10s.jpg)

## 결과: 에이전트 출력과 데모 로그 [45:20]

각 에이전트의 출력은 요청한 형식 그대로 나온다.

- **JfrDataProcessor**: service name, summary, event types, evidence, processed metrics
- **AnomalyDetector**: reasoning을 먼저 쓰고, service name, key metrics, trend analysis, `anomalyDetected: false`, confidence 72%, 추가 데이터 요청 여부
- **SelfHealer**: 어떤 조치를 할지 결정하므로 역시 reasoning을 먼저 요구했고, trend analysis, `action: NONE`, confidence

슬라이드에 나온 실제 출력(평상시 order-service 분석)은 다음과 같다. data processor는 `jdk.ThreadCPULoad`, `jdk.ObjectAllocationSample`, `jdk.ExceptionStatistics` 세 이벤트 타입을 근거 문장과 함께 요약한다.

```
monitoring-service.log - JfrDataProcessor: {
  serviceName: "order-service",
  summary: "JFR profiling snapshot from order-service showing normal operational behavior with
    moderate CPU activity across multiple thread pools. ... CPU load is minimal across most threads
    with the exception of C2 compiler thread showing elevated activity (user: 0.0205, system: 0.0011). ...",
  eventTypes: ["jdk.ThreadCPULoad", "jdk.ObjectAllocationSample", "jdk.ExceptionStatistics"],
  evidence: [
    "C2 CompilerThread0 shows elevated CPU usage: user=0.0205 (2.05%), system=0.0011 (0.11%) - indicates active JIT compilation activity",
    "HttpClient worker threads (89, 24, 76, 84, 67, 34, 25) show minimal CPU load (system: 5.0e-5 to 1.5e-4), typical for I/O-bound operations",
    "HikariPool-1:housekeeper thread shows system CPU: 1.2e-4 (0.012%) - normal connection pool maintenance",
    ...
    "ExceptionStatistics: 10,547 throwables recorded during sampling period - indicates active exception handling",
    ...],
  processedMetrics: {
    "thread_cpu_load_max_user_percent": 0.0205,
    ...
    "active_threads_sampled": 17,
    "object_allocation_samples": 3,
    "total_bytes_allocated_sampled": 280040
    ... }
}
```

anomaly detector는 이 데이터를 받아 "CPU 사용률이 낮고 할당 패턴과 thread pool 구성이 건강하며 resource contention, thread starvation, memory pressure의 증거가 없다"는 reasoning을 쓰고, `keyMetrics`에 `maxUserCPULoad: 0.0205`, `objectAllocationSamples: 3`, `totalAllocationWeight: 281040`, `avgAllocationSize: 93680`, `activeThreadCount: 18`, `c2CompilerActivity: "present"`, `threadPoolHealth: "diverse and active"`를 담는다.

self-healer의 reasoning은 조치를 하지 않는 이유를 설명한다. HttpClient worker 스레드가 여럿 돌고 있지만 N+1 HTTP 호출 패턴의 뚜렷한 증거가 없고, 예외 수(10547)는 눈에 띄지만 기준값이나 예외 종류에 대한 맥락이 없어 `ENABLE_BATCH`를 정당화하기에 부족하다는 것이다. 앞서 MBean description에 "N+1 HTTP 호출 패턴이 보이면 쓰라"고 적어 둔 내용을 그대로 판단 기준으로 쓰고 있다.

이어서 최종 결과 로그를 보여 준다 [46:35]. 위쪽은 order-service 로그, 아래쪽은 monitoring-service 로그다.

1. 평소에는 order-service가 "Processing order for customer: Galaxy Traveler Andor", "Using SINGLE mode to fetch 4 products"처럼 single 모드로 상품을 가져온다. 모니터링 쪽 anomaly detector는 `anomalyDetected: false, confidence: 0.70, moreDataRequired: false`를 낸다.
2. 주문을 합성으로 대량 발생시킨다. data processor는 계속 데이터를 처리하고, anomaly detector가 confidence 72%로 이상 가능성을 보고하면서 추가 데이터를 요청한다.
3. data processor가 `fetchOlderEvents` tool을 호출해 과거 이벤트까지 가공한 뒤 anomaly detector에 다시 넘긴다.
4. 이번에는 anomaly detector가 confidence 90%로 이상을 확정하고 추가 데이터는 필요 없다고 답한다 [47:38].
5. self-healer가 이를 바탕으로 batch 활성화를 결정한다. `ENABLE_BATCH`는 위험하지 않은 조치로 정의했으므로 바로 실행한다. 운영 환경에서 위험한 조치라면 human-in-the-loop로 사람이 제안된 조치를 승인하거나 거절하게 하는 편이 좋다. self-healer가 호출하는 `processDecision` tool이 바로 그런 사람 확인 절차를 넣을 자리다.
6. JMX로 batch가 원격 적용되고(로그에 "Attribute set via JMX successfully"), order-service는 이후 batch 모드로 상품을 가져온다.

슬라이드의 로그를 옮기면 다음과 같다(타임스탬프는 시각만 남김).

```
order-service.log
19:34:13.946  INFO --- OrderService : Processing order for customer: Galaxy Traveler Andor (andor@galaxycafe.com)
19:34:13.946  INFO --- OrderService : Using SINGLE mode to fetch 4 products
19:34:15.129  INFO --- OrderService : Processing order for customer: Captain Orion (orion@galaxycafe.com)
19:34:15.130  INFO --- OrderService : Using SINGLE mode to fetch 6 products
......
19:34:16.357  INFO --- OrderService : Processing order for customer: Lord Titan (titan@galaxycafe.com)
19:34:16.358  INFO --- OrderService : Using SINGLE mode to fetch 10 products
19:34:18.609  INFO --- BatchConfig  : Batch mode changed: false -> true
19:34:18.655  INFO --- OrderService : Processing order for customer: Admiral Nova (nova@galaxycafe.com)

monitoring-service.log
19:33:46.402  INFO --- AgentWorkflowService : anomalyDetector: anomalyDetected: false, confidence: 0.70, moreDataRequired: false
......  (Tons of orders are being placed)
19:33:57.369  INFO --- AgentWorkflowService : dataProcessor: serviceName: "order-service", summary: ..., eventTypes: ...
19:34:02.806  INFO --- AgentWorkflowService : anomalyDetector: anomalyDetected: true, confidence: 0.72, moreDataRequired: true
[TOOL call]: "fetchOlderEvents"
19:34:10.369  INFO --- AgentWorkflowService : dataProcessor: serviceName: "order-service", summary: ..., eventTypes: ...
19:34:15.296  INFO --- AgentWorkflowService : anomalyDetector: anomalyDetected: true, confidence: 0.90, moreDataRequired: false
19:34:18.583  INFO --- AgentWorkflowService : selfHealer: action: "ENABLE_BATCH", confidence: 0.90,
[TOOL call]: "processDecision","input":{"serviceName":"order-service","action":"ENABLE_BATCH"}
19:34:18.611  INFO --- JmxOperationsClient  : Attribute set via JMX successfully
19:34:18.614  INFO --- AgentWorkflowService : ✓ Executed ENABLE_BATCH on order-service
```

이상 탐지(0.72, 추가 데이터 요청)부터 batch 전환(`Batch mode changed: false -> true`)까지 약 16초가 걸렸다.

![데모 로그: SINGLE 모드로 주문 처리 중 주문 폭주가 시작되는 시점](../slides/35_L5d966dUfhM/47m15s.jpg)

## 요약 [48:50]

전체 그림은 이렇다. 각 마이크로서비스는 Java agent로 JFR recording을 시작해 이벤트를 모니터링 서비스로 스트리밍하고, 모니터링 서비스의 AI 에이전트들이 분석·판단한 뒤 JMX로 마이크로서비스 설정을 런타임에 바꾼다. 마지막 대시보드는 "ALL SYSTEMS NOMINAL · INCIDENT RESOLVED"로 바뀐다. 에러율 0.02%, 처리된 주문 24,642건, 큐 깊이 142, DB 커넥션 풀 18%, 응답 시간 약 110ms 수준이다. 발표자는 "프로그래머에게 초록색은 좋은 색"이라는 말로 마무리했다. 별도 Q&A는 없었다.

![요약 아키텍처: agent → JFR metrics → AI → JMX로 서비스 제어](../slides/35_L5d966dUfhM/48m55s.jpg)

![장애가 해결된 올해의 Galaxy Café 대시보드](../slides/35_L5d966dUfhM/49m20s.jpg)

## 정리

- JFR Streaming API(`RecordingStream` + `onEvent` + `startAsync`)를 쓰면 recording 파일을 dump할 필요 없이 이벤트를 실시간으로 중앙 시스템에 보낼 수 있다. default 설정도 약 90종 이벤트를 켜므로, 네트워크로 보낼 때는 필요한 이벤트만 켠 커스텀 `.jfc`를 중앙에서 배포하는 편이 낫다.
- `-javaagent`와 `premain`으로 애플리케이션 코드를 건드리지 않고 모든 서비스에 스트리밍을 적용할 수 있다. `premain`의 작업은 별도 스레드로 넘겨 애플리케이션 시작을 늦추지 않게 한다.
- JMX dynamic MBean에 `type=SelfHealing` 같은 ObjectName 속성과 `ai.action`, `ai.confirmation` 같은 Descriptor 메타데이터를 붙이면, 모니터링 쪽이 사용 가능한 조치를 자동으로 탐색해 LLM 프롬프트에 넣을 수 있다.
- LLM 하나에 모든 일을 맡기기보다 역할을 나눈 에이전트(가공, 탐지, 조치)를 loop + sequential workflow로 묶는 편이 효과적이었다. LangChain4j agentic 모듈의 `AgenticScope`, `outputKey`, `exitCondition`으로 에이전트 간 상태 공유와 반복 종료 조건을 표현한다.
- 이상 탐지 프롬프트에는 확신도 가이드라인과 "확신이 낮으면 데이터를 더 요청하라"는 규칙을 두고, structured output에서는 `reasoning` 필드를 맨 앞에 두어 모델이 답보다 추론을 먼저 쓰게 한다.
- 자동 조치는 위험도에 따라 나눈다. 가벼운 조치는 바로 실행하고, 위험한 조치는 `ai.confirmation=true`로 표시해 사람의 승인을 거치게 한다.
