---
index: 12
id: MMIPCyXZDAk
title: "How To Write Great Java Apps With LLMs and Agents"
title_ko: "LLM과 에이전트로 훌륭한 Java 앱 작성하기"
speakers: ["Adam Bien (Freelancer)"]
type: talk
category: ai
tags: ["LLM", "Coding Agents", "Claude Code", "Kiro", "Spec-Driven Development", "BCE", "MicroProfile", "Jakarta EE"]
tldr: "Jakarta EE·MicroProfile 같은 공개 표준은 이미 LLM이 학습했기 때문에, 표준 API만 쓰고 BCE 구조와 짧은 skill 규칙을 더하면 서너 단어짜리 프롬프트로도 고품질 Java 코드를 만들 수 있다. 결과물은 LLM과 런타임에 관계없이 이식 가능하고, 추론 비용도 크게 줄어든다."
---

## 개요

Adam Bien은 1990년대부터 Java를 써 온 프리랜서다. 백엔드는 100% Java(현재 Java 25)로 개발하고, 1,200편이 넘는 30초짜리 Java 쇼츠를 매일 올리며 airhacks.fm 팟캐스트와 월례 Q&A를 운영한다. 이 세션은 JavaOne 2025 발표("Real World Lean Java Practices, Patterns, Hacks, and Workarounds", YouTube 조회수 약 3만 8천)의 2부다. 작년에는 표준 기반으로 단순한 Java 애플리케이션을 만드는 법을 직접 보여 줬고, 올해는 같은 일을 LLM에게 설명해 시켜 본다. 제목처럼 슬라이드는 거의 없고 대부분 라이브 코딩이다.

핵심 주장은 하나다. JSR, Jakarta EE, MicroProfile 명세는 20년 넘게 인터넷에 공개되어 있었으므로 LLM이 학습 단계에서 모두 읽었다. 그래서 LLM에게 "표준 API만 써라"라고 하면 JAX-RS의 `@Path`나 `@GET`이 무엇인지 프롬프트로 설명할 필요가 없고, 경로가 하나뿐이니 환각도 거의 없다. 여기에 BCE(Boundary-Control-Entity) 구조와 "하지 말 것" 위주의 짧은 skill 파일을 더하면 "create coffee BC" 같은 서너 단어 프롬프트로 작년에 손으로 쓴 것과 거의 같은 코드가 나온다. Bien은 이것이 Java만 가능한 일이라고 본다.

데모에서는 Claude Code(Opus 4.6), Mistral Vibe(Devstral 2), Kiro(Claude Sonnet 4.6) 세 에이전트를 같은 프로젝트에서 동시에 돌렸고, 세 에이전트 모두 비슷한 코드를 만들었다. 마지막에는 에이전트에게 BCE와 표준이 추론 비용을 얼마나 줄이는지 직접 추산하게 했고, Quarkus에서 Helidon으로 옮길 때 무엇이 바뀌는지도 물었다.

## 왜 Java인가: 속도와 LLM 적합성 [02:08]

Bien은 작년 세션 이후 BCE 자료를 묻는 질문이 많아 규칙을 최대한 짧게 정리한 사이트 `bce.design`을 만들었다. 오늘은 그 규칙을 LLM에게 주고 일을 시킨다.

본론에 앞서 슬라이드 두 장을 보여 줬다.

- 언어별 성능 비교에서 Java는 Ruby, Perl, Python, Lua보다 약 35배 빠르다. 속도는 곧 비용 절감이고, 그가 백엔드를 100% Java로 만드는 이유 중 하나다.
- Tencent의 최근 연구는 언어별로 LLM이 오류 없이 푸는 문제의 비율을 비교했다. Java가 78.7%로 JavaScript(59%), Python(60%)보다 높았다. 별다른 장치 없이 언어만 봐도 "LLM은 Java를 좋아한다"고 할 수 있다는 것이 그의 결론이다.

그는 LLM을 좋아하든 싫어하든 사라지지 않고 매일 좋아진다고 했다. 그리고 Java 개발자에게는 지금이 황금기이며, 오늘 보여 줄 것은 Java만 할 수 있다고 강조했다. 세션 내내 질문을 환영했는데, 뮌헨 JUG에서 같은 발표를 했을 때는 3시간 반이 지나도 질문이 끝나지 않았다고 한다. 인터넷이 앞서 끊겼다가 복구됐다며 "LLM에는 인터넷이 첫 번째 요구 사항"이라는 농담도 했다.

## 전제: 소스 코드는 여전히 중요하다 [05:16]

이 세션은 LLM 시대에도 소스 코드가 중요하다는 전제에서 출발한다. 슬라이드 문구로는 "...assuming midterm / longterm maintainability still matters"다.

- **바이브 코딩의 극단.** 소스 코드 품질을 신경 쓰지 않는다면 소스가 왜 필요한가. Bien은 만우절 쇼츠에서 LLM으로 바이트코드를 직접 생성했고, 실제로 동작했다. 소스 코드를 정말 신경 쓰지 않는 하드코어 바이브 코더라면 결국 바이너리를 바로 쓰게 될 것이고, 그는 그 길이 문제라고 본다.
- **MDA의 교훈.** 20년 전 MDA(Model Driven Architecture, PIM과 PSM)와 오프쇼어 프로젝트에서도 "비즈니스 지식을 어떤 언어로 팀에 전달해야 환각 없이 구현될까"가 문제였다. UML과 여러 명세를 반복한 끝에 그가 간단한 Java 코드를 보여 주자 관리자가 "명세가 필요 없겠다"고 했다. 자작 의사(pseudo) 언어보다 단순한 코드가 나았다. LLM도 같은 문제를 안고 있다. 프롬프트에 정보를 얼마나 담아야 LLM이 맥락 전체를 정확히 이해하는가.
- **유지보수성.** JDK 11 시절 바이브 코딩으로 만든 시스템을 20년 뒤 Java 26으로 옮겨야 한다고 해 보자. 시스템이 무엇을 하는지 알려면 프롬프트를 읽어야 하는데, 구조 없는 프롬프트는 getter/setter Javadoc보다 나쁠 수 있다.

결론은 Java 코드 자체가 비즈니스 정보와 제약을 담는 언어라는 것이다. 좋은 코드를 버릴 이유가 없다. 가능한 많은 것을 플랫폼과 코드에 담고 프롬프트는 짧게 쓴다. 사람도 기계도 읽을 수 있는 좋은 코드를 쓰는 것이 오늘의 목표다.

## The Java Trick: 지루하고 크롤링 가능한 표준 [08:27]

Bien은 오늘 마법은 없고 25년째 써 온 "Java 트릭" 하나뿐이라고 했다. 표준에 집중하는 것이다. 표준은 느리게 움직이니 새 프레임워크를 쫓아다닐 필요가 없었고, 덕분에 휴가도 더 많이 갔다. 그런데 이것이 우연히도 LLM이 가장 좋아하는 방식이었다.

- JSR과 각종 명세는 20년 동안 인터넷에 공개되어 있었다. OpenAI, Anthropic 같은 회사는 학습 단계에서 가능한 많은 데이터를 모으므로, 모든 LLM은 프롬프트 없이도 이 표준을 안다.
- 명세는 아주 정밀한 언어로 쓰였다. RFC 2119(1997)는 MUST, MUST NOT, REQUIRED, SHALL, SHOULD, MAY, OPTIONAL 같은 키워드의 의미를 정의하는데, LLM은 이런 정밀한 기술을 좋아한다.

![RFC 2119: Normative Language](../slides/12_MMIPCyXZDAk/10m10s.jpg)

- JAX-RS(Jakarta RESTful Web Services 4.0) 명세는 "1.4 Conventions"에서 RFC 2119를 따른다고 명시한다. Bien은 JAX-RS를 "모두가 좋아하는 API"라서 예로 골랐다. JPA가 필요한지 JDBC로 충분한지는 논쟁할 수 있어도 JAX-RS에 불만을 들은 적은 없다고 한다.

- 애플리케이션을 만들 때는 API만 알면 된다. 그래서 변형이 거의 없다. Open Liberty 튜토리얼도, Helidon 문서도, Quarkus도 같은 JAX-RS API를 가리킨다. 각 런타임이 더하는 가치는 SPI 쪽에 있고, 개발자가 쓰는 코드는 API다. JDBC도 마찬가지로 Oracle, DB2, H2 어느 드라이버든 같은 API로 귀결된다.

![Helidon 문서: SPI와 API](../slides/12_MMIPCyXZDAk/11m30s.jpg)

그래서 LLM이 학습한 자료는 모두 결국 같은 JAX-RS로 수렴한다. Bien은 이런 명세를 가진 언어는 Java뿐이라고 말한다. 오늘의 트릭은 LLM에게 "API만 써라, Quarkus나 Micronaut의 존재는 잊어라"라고 지시하는 것이다. JAX-RS에는 경로가 하나, 애너테이션이 하나뿐이니 환각할 여지가 없다. 표준은 느리게 움직이고 하위 호환을 지키므로 버전을 명시할 필요도 거의 없고, 모델의 학습 cut-off 날짜도 상관없다.

마지막 이점은 비용이다. LLM이 Jakarta EE, MicroProfile, JDBC, JSR, JEP를 다 알고 있으니 `@Path`, `@GET`, `@POST`, `@Entity`의 의미를 설명할 필요가 없다. 프롬프트가 짧아지고 추론 비용이 크게 준다. 이 부분은 "Standards and Context Size"라는 슬라이드로 정리했다.

- LLM은 이미 Java, Jakarta EE, MicroProfile을 안다.
- BCE 구조는 아키텍처 설명 없이도 알려져 있다.
- 프롬프트는 표준인 것이 아니라 고유한 것에 집중한다.
- "표준" 선택 자체가 컨텍스트 절약 전략이다.
- 프롬프트가 짧아지면 도메인 지시에 쓸 자리가 늘어난다.
- 결과적으로 추론 비용이 대폭 절감된다(massive inference cost savings).

## 라이브 코딩 1: Claude Code로 프로젝트 파악하기 [12:47]

출발점은 Quarkus + MicroProfile 기반의 brownfield 프로젝트 `quarkus-microprofile`이다. 작년에는 더 복잡한 ebank 예제를 썼지만 이번에는 health check 정도만 있는 hello world 수준이다. 구조는 `service`(애플리케이션)와 `service-st`(시스템 테스트) 두 모듈이고, 루트에 `AGENTS.md`가 있다.

VS Code 터미널에서 Claude Code를 띄우고 "what is it?"이라고 물었다. 에이전트는 프로젝트와 `AGENTS.md`를 읽고 BCE 패턴을 쓰는 Quarkus MicroProfile 프로젝트라고 답했다. 이어서 BCE가 무엇이고 코드 생성에 도움이 되는지 묻자 다음과 같이 답했다.

- Predictable dependencies: Boundary → Control → Entity. 순환 의존을 만들거나 entity에 JAX-RS 애너테이션을 붙이지 않는다.
- Composable business components: 새 기능은 항상 같은 모양이다. 최대 세 개의 하위 패키지를 가진 새 패키지 하나.
- `AGENTS.md`는 사실상 "architecture-as-prompt"이고, 아키텍처가 단순하고 일관될수록 생성 코드가 좋아진다.
- 요약하면 "BCE는 모호함을 줄이고, 모호함이 줄면 코드 생성이 좋아진다."

Bien은 주니어 이야기도 했다. 호기심 많은 주니어가 이런 질문을 2,000개쯤 하면 어떤 시니어든 따라잡을 수 있다. 필요한 것은 호기심과 배고픔뿐이다. "LLM을 믿느냐"는 질문에는 "전혀 아니다"라고 답했다. 생성된 코드는 반드시 리뷰하고 소유권을 가져야 한다. 너무 잘 동작해서 오히려 그 규율을 지키기가 어렵다는 것이 문제라고 했다.

## Skill: "하지 말 것" 목록 [16:01]

LLM은 Stack Overflow로도 학습했기 때문에 초기에는 나쁜 습관을 보였다. getter/setter마다 Javadoc을 달고, 클래스 이름에 `Impl`을 붙이고, 간단한 메서드 하나에 단위 테스트를 20개씩 만들었다. 그래서 그는 "이거 하지 마"를 모은 skill을 만들었다. 이번에는 `/microprofile-server` skill을 명시적으로 로드했다. GitHub에 공개되어 있고, 내용은 BCE 규칙과 비슷하다.

그는 skill에서 규칙을 계속 지워 나간다. skill이 짧을수록 추론 비용이 줄기 때문이다. 마지막에 공개한 skill 전체는 150줄 정도였고, 주요 규칙은 다음과 같다(54:22에 화면으로 보여 줬다).

- 클래스 이름에 Service, Manager, Handler, `Impl` 같은 무의미한 이름을 쓰지 않는다. 그래야 LLM이 생각해서 더 나은 이름을 짓는다.
- 단위 테스트는 세 개까지만 만든다.
- JSON 직렬화는 JSON-P, HTTP 호출은 `HttpClient`를 쓴다.
- 테스트 메서드 이름을 `test`나 `should`로 시작하지 않는다.
- 코드를 그대로 다시 말하는 뻔한 Javadoc을 쓰지 않는다. ("20년 동안 프로젝트에서 봤던 getter/setter 주석을, 토큰 값으로 거금을 치르는 Opus가 똑같이 만든다.")
- 커스텀 예외는 견고성이나 유지보수성을 크게 높일 때만 만든다.
- 예제 데이터를 만들 때는 무의미한 값 대신 "멋진 Java 예제"를 쓴다.

skill이 없어도 동작은 같다. 다만 코드가 마음에 들지 않을 뿐이다. 발표 모드에서 테스트 생성을 막는 `showtime`이라는 skill도 따로 있다. 이번에는 늦게 켜서 이미 테스트가 만들어진 뒤였다.

## 라이브 코딩 2: coffee, speakers, sessions BC [17:04]

### create coffee BC

첫 프롬프트는 `create coffee BC`였다. Bien은 `service`에 `coffees` 패키지가 생기고, boundary에 GET/POST를 가진 `CoffeesResource`, control에 `CoffeeStore`나 `CoffeeProcessor` 같은 이름으로 주입되는 클래스, entity에 Java record `Coffee`가 만들어질 것으로 예상했다. 커피에는 아무 정보도 없으니 속성은 어느 정도 지어낼 것이다. 결과는 작년에 손으로 쓴 코드와 "거의 같거나 동일했다". 처음 생성된 boundary는 다음과 같았다(에이전트가 이후 쓰지 않는 `JsonObject` import를 지웠다).

```java
@Path("coffees")
@Produces(MediaType.APPLICATION_JSON)
@ApplicationScoped
public class CoffeesResource {

    @GET
    public Response coffees() {
        var coffee = Json.createObjectBuilder()
                .add("name", "Espresso")
                .add("strength", 5)
                .build();
        return Response.ok(coffee).build();
    }
}
```

시스템 테스트 모듈에는 MicroProfile REST Client 인터페이스와 AssertJ 테스트도 생겼다.

```java
package airhacks.qmp.coffee.boundary;

import org.eclipse.microprofile.rest.client.inject.RegisterRestClient;
import jakarta.json.JsonObject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;

@Path("coffees")
@RegisterRestClient(configKey = "base_uri")
public interface CoffeesResourceClient {

    @GET
    @Produces(MediaType.APPLICATION_JSON)
    JsonObject coffees();
}
```

청중이 "학습 데이터에 당신 코드가 있으니 불공정하지 않냐"고 물었다. Bien은 ebank 예제는 있었지만 coffee 예제는 없었고, 이것이 실제 프로젝트에서 하는 방식 그대로라 현실적이라고 답했다.

이어서 모델을 Opus 4.6(1M context)으로 지정하고, 회의장 밖 커피 머신을 찍은 사진(Hatch Espresso Blend 메뉴)을 첨부해 `use the coffees from the image to structure the entity`라고 시켰다. 그러자 미리 정의된 커피 enum `Coffee`와 Jakarta JSON-P로 쓴 `toJSON`이 생겼다.

```java
public enum Coffee {
    Espresso("Hedge Espresso Blend", "1:2 Double Shot"),
    Americano("Espresso + Hot Water", "8 oz"),
    Cortado("Espresso + Steamed Milk", "4 oz"),
    FlatWhite("Espresso + Steamed Milk", "6 oz"),
    Latte("Espresso + Steamed Milk", "8 oz"),
    VanillaLatte("Espresso + Steamed Milk + Vanilla Bean Syrup", "8 oz"),
    Mocha("Bitter Sweet Chocolate + Espresso + Steamed Milk", "10 oz");

    String ingredients;
    String size;
    ...
    public JsonObject toJSON() { ... }
}
```

에이전트는 이어서 리소스가 enum의 커피 전체를 돌려주도록 바꿨다. 첫 수정은 다음과 같았는데, 진단 오류 두 개가 나오자 에이전트가 "collector와 시스템 테스트 client가 `JsonArray`를 반환하도록 고치겠다"며 스스로 수정에 들어갔다.

```java
var coffees = Stream.of(Coffee.values())
        .map(Coffee::toJSON)
        .collect(Json.createArrayBuilder()::add, (a, b) -> {}, (a, b) -> {})
        .build();
return Response.ok(coffees).build();
```
 package-info도 요구했는데 처음에는 빠졌다. 지적하자 "Hedge Coffee menu — specialty coffee offerings" 같은 설명이 든 `package-info.java`를 만들었다. Bien은 모든 BC에 무엇을 담은 컴포넌트인지 설명하는 package-info를 둔다.

### create speakers BC [21:23]

README에 "JavaOne management system"이라는 한 줄을 추가한 뒤 `create speakers BC`를 시켰다. BC가 BCE의 business component라는 것을 LLM이 이미 알고 있으니 boundary, control, entity에 무엇을 넣을지 설명할 필요가 없다. 프롬프트가 이렇게 짧아도 되는 이유가 이것이다.

![Speakers BC 생성 결과](../slides/12_MMIPCyXZDAk/22m55s.jpg)

결과는 `Speaker` enum(JamesGosling, VenkatSubramaniam, AdamBien, topic + bio), `GET /speakers`로 전체를 JSON 배열로 돌려주는 `SpeakersResource`, 크기 3을 검증하는 시스템 테스트, package-info였다.

```java
JamesGosling("Java", "Father of Java"),
VenkatSubramaniam("Java", "Agile Developer"),
AdamBien("Jakarta EE", "Java Champion");
```

Venkat Subramaniam이 객석에 앉아 있어서 Bien은 "이건 환각이 아니다"라며 웃었다. skill에 "예제는 멋진 Java 예제로"라고 써 둔 덕분이다. JSON 변환도 skill대로 JSON-P만 썼다.

### create session BC와 수정 [23:35]

`create session BC`를 실행하자 `Session` enum이 생겼다: `JavaAfterThirty`("Java After Thirty", Keynote, JamesGosling), `FunctionalJava`("Functional Programming in Java 25", Deep Dive, VenkatSubramaniam), `CloudNativeJakarta`("Cloud Native Jakarta EE", Session, AdamBien). Bien은 이 세션 제목들이 환각이라고 짚었다.

`but session should be mutable`이라고 하자 에이전트는 처음에 일반 class와 `@POST add(JsonObject)`를 만들었다. Bien이 원한 것은 record였다. 다시 지시하자 immutable record entity와 boundary의 immutable 컬렉션으로 바뀌었다. 영속성은 skill에서 "JPA를 만들지 말고 메모리에 두라"고 했다. PoC 단계이고 나중에 JDBC나 JPA로 바꿀 것이다. 청중이 "왜 CopyOnWriteArrayList냐"고 묻자 "메모리에만 두라고 했고 PoC라 상관없다"고 답했다. 그래도 같은 질문을 에이전트에게 던져 보니, `SessionsResource`가 `@ApplicationScoped`(싱글턴)라 여러 요청이 동시에 리스트를 읽고 쓸 수 있고 평범한 `ArrayList`는 `ConcurrentModificationException` 위험이 있어 thread-safe한 `CopyOnWriteArrayList`를 골랐다고 답했다. 데모·PoC에는 과할 수 있으니 `ArrayList`로 단순화할지도 되물었다.

```java
@Path("sessions")
@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
@ApplicationScoped
public class SessionsResource {

    List<Session> sessions = new CopyOnWriteArrayList<>();

    @GET
    public Response sessions() {
        var builder = Json.createArrayBuilder();
        this.sessions.stream()
                .map(Session::toJSON)
                .forEach(builder::add);
        return Response.ok(builder.build()).build();
    }

    @POST
    public Response add(JsonObject json) {
        var session = Session.fromJSON(json);
        this.sessions.add(session);
        return Response.status(Response.Status.CREATED)
                .entity(session.toJSON())
                .build();
    }
}
``` 이 과정에서 커피 이미지가 LLM을 조금 혼란스럽게 했다고 덧붙였다.

이어 `speaker has sessions`라는 짧은 프롬프트를 줬다. JPA였다면 one-to-many 같은 관계를 기대했을 것이다.

## 라이브 코딩 3: 에이전트 셋을 동시에 [26:47]

### Mistral Vibe (Devstral 2) [26:47]

모두가 Claude나 GPT를 좋아하는 것은 아니고, 유럽에서는 Mistral이 인기라며 같은 폴더에서 Mistral Vibe(v2.5.0, 모델 devstral-2, 로컬 실행도 가능)를 열었다. "what is it?"에 Vibe는 BCE 패턴의 Quarkus MicroProfile 프로젝트라고 답했다. "Do you like BCE?"에는 개인적 선호는 없지만 관심사 분리에 효과적인 패턴이라고 했다. "Is it a good idea?"에는 관심사 분리, 명확한 경계, 격리된 계층 덕분의 테스트 용이성, 확장성을 들어 좋다고 답했다.

![Mistral Vibe의 답변](../slides/12_MMIPCyXZDAk/28m45s.jpg)

Vibe에게 컨퍼런스 관리 시스템의 BC 아이디어를 묻자 BCE 모양 그대로 제안했다.

```
conference-management/
├── sessions/      boundary/SessionResource.java, control/SessionService.java, entity/Session.java
├── speakers/      boundary/SpeakerResource.java, control/SpeakerService.java, entity/Speaker.java
├── attendees/     boundary/AttendeeResource.java, control/AttendeeService.java, entity/Attendee.java
├── registration/  boundary/RegistrationResource.java, control/RegistrationService.java, entity/Registration.java
└── schedule/      boundary/ScheduleResource.java, control/ScheduleService.java, entity/ScheduleSlot.java
```

이 제안에는 `...Service`라는 이름이 붙어 있었지만, 실제 생성 단계에서는 프로젝트의 skill 규칙을 따랐다. Bien은 `create registration BC`를 시켰다. 요즘 "쿨한 사람들"은 에이전트를 최소 다섯 개는 쓴다는 농담과 함께, 이제 같은 프로젝트에서 LLM 두 개가 일하고 있다.

Vibe는 기존 코드베이스를 학습해 같은 패턴(record, JSON-P)으로 registration을 만들었다. `RegistrationsResource`, control의 `Registrations`(skill에서 RegistrationManager, RegistrationService를 금지했으므로), package-info까지 생겼다. Vibe의 요약은 "Entity: 불변 `Registration` record와 JSON 직렬화, Control: 조회 메서드를 가진 thread-safe 등록 관리, Boundary: path parameter를 쓰는 CRUD REST 엔드포인트"였고, 엔드포인트는 다음 네 개였다.

- `GET /registrations` — 전체 등록 조회
- `POST /registrations` — 새 등록 생성
- `GET /registrations/session/{title}` — 세션별 등록 조회
- `GET /registrations/attendee/{email}` — 참가자별 등록 조회 Bien의 결론은 이렇다. 좋은 코드를 쓰면 그 코드가 LLM 사이에서 이식 가능해진다. 독일 기업들은 추론 비용을 주시하고 있고, 조심하지 않으면 하루에 수백~수천 달러가 나간다. 그래서 회사가 ChatGPT에서 Anthropic으로, 혹은 그 반대로 갈아탈 가능성이 높다. 코드가 에이전트마다 완전히 같지는 않지만, 같은 과제를 개발자에게 세 번 시켜도 매번 조금씩 다르니 다를 바 없다.

`list BCs`로 확인하니 greetings, health, registration, sessions, speakers가 있었다. Vibe는 end-to-end 테스트도 많이 만들었는데, 시간을 아끼려고 막으려 했던 것이다.

### Kiro: Spec-Driven Development [28:57]

세 번째로 spec-driven development 도구 Kiro를 열었다(모델 Claude Sonnet 4.6). 모든 모델이 같은 데이터로 학습했으니 결과도 비슷할 것이라고 했다. `create an attendee BC`를 입력하자 Kiro는 이것을 새 기능으로 판단하고 steering 문서로 `AGENTS.md`를 포함했다. 그리고 Requirements부터 시작할지 Technical Design부터 시작할지 물었다. 흐름은 spec(요구사항) → design → task 생성 → 코드 생성이다. spec은 PO/PM과 소통하는 데 쓰고, design 단계에서 코드 모양을 정한다.

![Kiro가 생성한 requirements.md](../slides/12_MMIPCyXZDAk/34m05s.jpg)

생성된 `requirements.md`에는 Introduction, Glossary(AttendeesResource, Attendees control, Attendee record, AttendeesResourceClient 등), Requirements가 있었다. 요구사항 문장은 RFC 2119 키워드로 쓰였다.

- User Story: "As a developer, I want an immutable Attendee record, so that attendee data is represented consistently and safely across the BC."
- Acceptance Criteria: Attendee SHALL be a Java record with fields `name`, `email`, `company` / SHALL provide a static `fromJSON(JsonObject)` / SHALL provide `toJSON()` / `fromJSON(toJSON())` 왕복 시 같은 값 / 필수 키가 빠진 JsonObject가 들어오면 `NullPointerException` 또는 `JsonException`을 호출자에게 전달.

Bien은 spec이나 코드를 수정하면 Kiro가 코드를 읽고 spec에 맞춰 조정하는 점, markdown이라 GitHub이나 Jira에 넣어 PM/PO와 소통하기 쉬운 점을 장점으로 꼽았다. Kiro는 spec에서 property-based Java 테스트를 많이 만들 수도 있다. 다만 그건 표준 바깥 이야기라 넘어갔다. 그는 Claude Code, Kiro, GitHub Copilot 모두 결과가 비슷하다고 했다. 그리고 에이전트끼리 서로 교차 리뷰시키지는 않는다. 어차피 결정적이지 않기 때문이다. 결정적으로 할 수 있는 일은 좋은 테스트를 쓰고 그 테스트를 리뷰하는 것뿐이다.

나중에 돌아가 보니 Kiro는 design 단계까지 진행해 BCE와 JSON 직렬화를 쓰는 attendee 컴포넌트 설계를 내놓았다. Bien이 continue를 누르자 task를 실행해 코드를 생성했다. JAX-RS 리소스가 모두 제대로 RESTful한 것도 JAX-RS 명세에서 배웠기 때문이라고 했다. 이렇게 단순한 컴포넌트에는 오버헤드가 크지만, 복잡해질수록 PM/PO와 긴밀하게 반복하는 데 유용하다는 평가였다.

### 실행 확인 [35:15]

Quarkus dev 모드에서 엔드포인트를 확인했다. `GET /speakers`가 Adam Bien 등을 반환했고 coffees도 동작했다. attendees는 아직 없었다. Kiro가 spec에 대해 대화를 기다리고 있었기 때문이다.

## Java 25 스크립트로 health check [36:26]

Java 25는 스크립트 지원이 좋다. Bien은 `curl localhost:8080/q/health` 같은 셸 스크립트 대신 Java를 쓰는 일이 늘고 있다고 했다. Java 스크립트는 무엇을 하는지 읽기 쉽고, 보안을 평가하기 쉽고, 반복 실행할 수 있다.

`create a java 25 script to check the health`라고 시키자 에이전트는 health BC를 알고 있으므로 boundary 클래스(`ApplicationLiveness.java`)에서 경로를 읽었다. 그리고 shebang과 `HttpClient`를 쓰는 Java 25 스크립트를 만들었다. 처음 결과에 `--enable-preview`가 들어 있어 마음에 들지 않았지만 스크립트는 동작했다. 실행 결과는 `UP`과 함께 application-live, application-ready 두 check가 모두 `UP`인 JSON이었다.

Bien은 timeout이 없다는 점도 지적했다. 이런 경우 보통 skill을 고치지만 health check 전용 규칙은 너무 구체적이다. 그래서 정확한 방법을 지시하지 않고 "timeout을 생각해 봐"라고만 했다. Java 26, 27에서는 다른 timeout 방식이 생길 수 있기 때문이다. 결과로 5초 timeout이 들어간 스크립트가 나왔다.

```java
#!/usr/bin/java --enable-preview --source 25

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

void main(String... args) {
    var base = args.length > 0 ? args[0] : "http://localhost:8080";
    var uri = URI.create(base + "/q/health");
    var request = HttpRequest.newBuilder(uri).timeout(Duration.ofSeconds(5)).GET().build();
    try (var client = HttpClient.newHttpClient()) {
        var response = client.send(request, HttpResponse.BodyHandlers.ofString());
        System.out.println(response.statusCode() == 200 ? "UP" : "DOWN");
        System.out.println(response.body());
    } catch (Exception e) {
        System.out.println("DOWN: " + e.getMessage());
    }
}
```

이어 "컬러 로깅을 넣어라, ZCL을 써라"라고 요청했다. ZCL(Zero Dependency Colour Logger)은 Solarized 색을 정의한 enum 하나로 된 그의 라이브러리이고, skill에도 넣어 두었다. 처음에는 ANSI 코드를 직접 넣어 UP은 초록, DOWN은 빨강으로 찍는 `System.out.println(RED + ...)` 형태가 나왔다. ZCL을 쓰라고 하자 에이전트는 수작업 ANSI 코드를 Solarized 색의 축약된 `Log` enum으로 바꿨다. 레벨은 `Log.info`(green, health 확인 메시지), `Log.success`(magenta, UP 상태), `Log.error`(red, DOWN 상태), `Log.health`(cyan, 응답 본문용 도메인 전용 레벨)이다.

```java
void main(String... args) {
    var base = args.length > 0 ? args[0] : "http://localhost:8080";
    var uri = URI.create(base + "/q/health");
    var request = HttpRequest.newBuilder(uri).timeout(Duration.ofSeconds(5)).GET().build();
    Log.info("Checking health: " + uri);
    try (var client = HttpClient.newHttpClient()) {
        var response = client.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() == 200) {
            Log.success("UP");
        } else {
            Log.error("DOWN (status: " + response.statusCode() + ")");
        }
        Log.health(response.body());
    } catch (Exception e) {
        Log.error("DOWN", e);
    }
}
```

출력이 Solarized 색으로 바뀌었다.

## 라이브 코딩 4: 관계 추가와 BC 다이어그램 [41:42]

speaker에 아직 session이 연결되지 않아 `speaker should have a relation to sessions`라고 했다. Bien은 일부러 극단적으로 짧게 쓰는 것이고 실제로는 더 써도 된다고 했다. 눈여겨볼 것은 에이전트의 탐색 방식이었다. 에이전트는 곧장 speakers와 sessions 컴포넌트 폴더로 가서 필요한 것만 읽었다.

대규모 프로젝트에서 LLM이 잘 동작하느냐는 질문을 가장 자주 받는데, 그의 답이 바로 이것이다. BCE에서는 기능 하나를 고치려면 폴더 하나만 보면 된다. 기능 중심 구조가 없으면 LLM이 전체를 읽고 이어 붙여 거대한 프롬프트로 보내야 하고, 그러면 느리고 부정확하고 비싸다.

결과로 `Sessions` control이 분리되어 `all()`, `add()`, `bySpeaker()`를 갖게 됐다. `SessionsResource`는 이 control에 위임하고, `SpeakersResource`는 `Sessions`를 주입받아 각 speaker의 JSON에 sessions 배열을 붙였다. `GET /speakers`는 `[{"name":"AdamBien","topic":"Jakarta EE","bio":"Java Champion","sessions":[...]}]`를 반환한다. 이어 Session이 문자열 대신 `Speaker` enum을 직접 참조하도록 바뀌었다.

![Session이 Speaker enum을 참조하도록 변경](../slides/12_MMIPCyXZDAk/44m00s.jpg)

```java
public record Session(String title, String type, Speaker speaker) {

    public static Session fromJSON(JsonObject json) {
        return new Session(
                json.getString("title"),
                json.getString("type"),
                Speaker.valueOf(json.getString("speaker"))
        );
    }

    public JsonObject toJSON() {
        return Json.createObjectBuilder()
                .add("title", this.title)
                .add("type", this.type)
                .add("speaker", this.speaker.name())
                .build();
    }
}
```

control의 `Sessions.bySpeaker()`도 문자열 비교에서 enum identity 비교로 바뀌었다.

```diff
- public List<Session> bySpeaker(String speaker) {
+ public List<Session> bySpeaker(Speaker speaker) {
      return this.sessions.stream()
-             .filter(s -> s.speaker().equals(speaker))
+             .filter(s -> s.speaker() == speaker)
              .toList();
  }
```

에이전트 요약은 "Session now references Speaker enum directly instead of a plain String — type-safe relationship. Sessions.bySpeaker() accepts Speaker and uses identity comparison (==)."였다.

다음은 `create a BC overview diagram`이다. BC는 비즈니스 이름을 가진 Java 패키지, 즉 기능이므로 BC 사이의 관계를 그린 상자 그림을 기대했다. 에이전트는 `bce-diagrams` skill을 로드하고 BC 간 상호작용을 분석했다(Explore: 19 tool uses, 32.5k tokens). 그 결과 coffees, speakers, sessions, greetings, health, attendee, registration 일곱 개 BC를 찾았다. 상세 수준(컴포넌트 사이만 볼지 내부까지 볼지)을 묻자 Bien은 "사이만, GitHub README에서 보이도록 Mermaid로"라고 답했다.

![Mermaid BC overview 결과 요약](../slides/12_MMIPCyXZDAk/47m25s.jpg)

README에 추가된 Mermaid 다이어그램은 다음과 같다. 소스는 `graph LR` 아래 `subgraph Conference`로 시작하며, `Speakers([Speakers]) <-->|Speaker ⇔ Session| Sessions([Sessions])`, `Registration([Registration]) -.->|references| Sessions` 같은 줄과 `classDef bc fill:#dae8fc,stroke:#6c8ebf,color:#000` 스타일 정의가 들어갔다. README 미리보기로 렌더링한 결과는 아래와 같다.

![README 미리보기로 렌더링한 BC Overview Mermaid 다이어그램](../slides/12_MMIPCyXZDAk/48m55s.jpg)

- Conference 서브그래프: Speakers, Sessions, Registration, Attendee
- Speakers ↔ Sessions 양방향 의존을 명시
- Registration은 Sessions, Attendee를 느슨하게 참조(점선)
- Infrastructure 서브그래프: Health, Greetings
- Coffee는 독립

Bien은 이번 데모가 "최악의 경우"였다고 했다. IDE 없이 터미널만 썼고, speakers는 무엇을 할지 설명조차 하지 않았으니 "스테로이드 맞은 환각"이다. 실제 금융 프로젝트에서는 README에 참고 자료를 모두 넣고 명세에서 데이터와 구조를 가져오게 해서 훨씬 정확했다고 한다.

## 비용 추산: BCE와 표준은 얼마나 아끼나 [48:07]

마지막으로 에이전트에게 "BCE와 표준이 비용(토큰) 절감에 도움이 되나?"라고 물었다. Bien은 답을 그대로 믿지 않는다. 이유를 물어서 추론을 이해하면 믿는다. 에이전트가 든 근거는 다음과 같다.

- Less context needed: BC의 예측 가능한 구조 덕분에 코드베이스를 탐색하지 않아도 무엇이 어디 있는지 안다. Bien도 대형 프로젝트에서 지금처럼 빠르게 동작한다고 확인했다.
- Smaller prompts, predictable output, concise instructions
- 토큰을 많이 쓰는 것은 탐색(exploration)과 수정 반복이다.

200개 BC(테이블 약 2,000개 규모)의 대형 프로젝트를 가정해 추산하게 했다(Opus 4.6, Mistral도 같은 답).

![BCE 유무에 따른 토큰 추산](../slides/12_MMIPCyXZDAk/53m45s.jpg)

| 항목 | Without | With BCE |
|---|---|---|
| Per BC | 15,000 | 3,000 |
| 200 BCs | 3,000,000 | 600,000 |
| Fixed overhead | 0 | 3,000 |
| Total | 3,000,000 | ~603,000 |
| Savings | | ~80% |

- BCE 쪽 BC당 3,000 토큰은 대부분 코드 생성(첫 시도에 정답, 약 2,500)이다.
- 고정 비용은 skill 파일과 AGENTS.md를 대화당 한 번 로드하는 약 3,000 토큰이다.
- 절감 요인은 탐색 없음(패턴이 늘 같음), 수정 반복 없음(표준이 학습 데이터에 있어 첫 시도에 동작), 설명 문단 대신 서너 단어 프롬프트다.

Bien은 80%는 조금 높다고 보고, 표준과 명확한 구조를 쓰면 실제로 50~60% 정도 추론 비용을 줄일 수 있다고 정리했다.

프런트엔드에서도 같은 경험을 했다. Web Components도 웹 표준으로 학습됐기 때문에 의존성도 빌드 스크립트도 없이 비슷한 결과가 나온다. LLM 시대에는 표준이 점점 더 중요해진다. Java 표준은 원래 하나의 API를 여러 제품이 구현하도록 하려고 만들어졌다. 그런데 많은 애플리케이션이 API만으로 구현됐다는 점이 지금 Java 개발자를 독특한 위치에 놓았다.

## Skill 공개: airails.dev [51:15]

![airails.dev](../slides/12_MMIPCyXZDAk/54m40s.jpg)

오늘 쓴 skill은 `airails.dev`("Put your AI on rails." BCE architecture · Java · Web standards)에 공개되어 있다.

- skill.md (에이전트의 skills 디렉터리에 둔다)
  - `microprofile-server`: BCE 아키텍처의 MicroProfile 서비스
  - `java-cli-app`: source-file 모드의 Java 25 CLI 애플리케이션
  - `java-cli-script`: PATH로 시스템 전역에서 쓰는 실행형 Java 25 스크립트
  - `static-web`: 시맨틱 HTML과 CSS로 만드는 정적 웹
  - `web-components`: web components, lit-html, Redux Toolkit, BCE 계층을 쓰는 SPA
- agents.md: `zb`(외부 의존성 없이 Java를 빌드하는 서브에이전트 정의)

`github.com/adambien/z`에는 외부 의존성 없이 순수 Java SE API만 쓰는 "z(zero)" 프로젝트 모음이 있다. zb(빌드 도구), zcfg(설정 로더), zcl(컬러 로거), zeeds(Java 25+ 소스 파일 블루프린트), Claude 에이전트 프레임워크 등이다.

## Q&A [15:00 ~ 55:26]

질문은 세션 중간중간 받았다.

- **LLM을 신뢰하나?** [15:00] 전혀 아니다. 생성 후 반드시 코드를 리뷰하고 소유권을 가져야 한다. 너무 잘 동작해서 규율을 지키기 어렵다는 것이 진짜 과제다.
- **학습 데이터에 당신 코드가 있으니 불공정하지 않나?** [18:08] ebank 예제는 있어도 coffee 같은 예제는 없었다. 지금 하는 방식이 실제 프로젝트에서 하는 그대로다.
- **왜 CopyOnWriteArrayList인가?** [25:45] 메모리에만 두라고 했고 PoC라 신경 쓰지 않는다. 나중에 JDBC나 JPA로 바뀐다.
- **레거시 프로젝트에도 쓸 수 있나?** [44:52] 10년 전쯤 루마니아의 한 컨퍼런스에서 GlassFish·Java EE 6 시절 앱으로 무대에서 해 본 적이 있다. 방법은 새 skill을 로드하고 plan 모드에서 "어떤 컴포넌트를 제안하나"처럼 명령보다 질문을 많이 하는 것이다. 제안이 맞으면 기존 코드를 새 구조로 리팩터링하게 한다. 의외로 잘 되지만 조심해야 한다. 한 번은 "sessions"를 컨퍼런스 세션이 아니라 인증(auth) 세션으로 오해했다. 주니어도 질문할 의지가 있고 압박받지 않으면 할 수 있다. 이틀 동안 질문하고 사흘째에 마이그레이션하라. 빅뱅이 아니라 작은 반복으로 해야 한다.
- **(발언) 에이전트 방식과의 차이** [47:01] 에이전트 20개를 띄워 하나가 이기게 하는 "진짜 agentic" 방식은 토큰을 엄청나게 태우고 무슨 일이 일어나는지도 모르게 된다. 그는 LLM으로 완벽한 코드를 쓰되, LLM이 사라져도 직접 쓸 수 있는 코드를 지향한다. LLM이 잘못하면 skill을 고친다. 지루한 코드는 생성하면 되고, 플랫폼 덕분에 생성할 코드 자체가 적다.
- **왜 단위 테스트를 세 개로 제한하나?** [52:18] 제한하지 않으면 BC 하나에 15개쯤 만들고, 그걸 다 리뷰해야 한다. 생성 코드가 적을수록 좋다. 한 번에 수천 클래스를 받기보다 짧은 프롬프트로 반복하는 편이 낫다. 실제 프로젝트에서는 GitHub issue가 프롬프트가 되고, 파이프라인에서 시스템 테스트가 돈다. Quarkus 확장이 아닌 표준 기반이라 외부 의존성이 적고 보안 문제도 줄어든다.
- **Helidon으로 옮기기는 얼마나 어렵나?** [53:20] 프라하 JUG에서 무대에서 실제로 한 적이 있다. 에이전트에게 물으니 답은 다음과 같았다.

![Helidon 마이그레이션 분석](../slides/12_MMIPCyXZDAk/54m25s.jpg)

  - 그대로인 것: BCE 구조와 패키지 전체, JAX-RS 리소스(`@Path`, `@GET`, `@POST`), CDI(`@ApplicationScoped`, `@Inject`), MicroProfile Config(`@ConfigProperty`), MicroProfile Health(`@Liveness`, `@Readiness`), JSON-P(`Json.createObjectBuilder`), 모든 entity 클래스와 record, 모든 시스템 테스트(MicroProfile REST Client)
  - 바뀌는 것: `pom.xml`(Quarkus BOM·플러그인 → Helidon), `application.properties` → `microprofile-config.properties`(형식 같음, 파일명만 다름), Quarkus 전용 테스트 애너테이션(`@QuarkusTest`) 제거
  - 쉬운 이유: Java 파일에 Quarkus 전용 import가 없고, Dev Services나 MicroProfile 밖의 Quarkus 확장을 쓰지 않으며, service 모듈에 `@QuarkusTest`가 없다. 에이전트의 말로는 "BC, 비즈니스 로직, REST 엔드포인트는 변경 0. pom.xml 교체뿐"이다.

  Bien은 표준을 썼으니 완전히 이식 가능하고, 고객이 언제든 Quarkus에서 Helidon으로 옮길 수 있다고 했다. 그리고 이 모든 이야기를 작년에는 LLM 없이 똑같이 했다고 덧붙였다.

## 정리

- LLM은 공개된 Java 표준(JAX-RS, CDI, JSON-P, MicroProfile, JDBC)을 이미 학습했다. "API만 써라"라고 제한하면 경로가 하나로 좁혀져 환각이 줄고 프롬프트가 짧아진다.
- BCE처럼 예측 가능한 기능 단위 구조는 에이전트가 폴더 하나만 읽게 해 준다. 탐색과 수정 반복이 줄어 추론 비용이 크게 내려간다(에이전트 추산 약 80%, Bien의 실제 체감 50~60%).
- skill 파일은 길게 설명하지 말고 "하지 말 것"(Impl, Manager, Service 같은 이름, 뻔한 Javadoc, 과도한 테스트와 예외) 위주로 짧게 유지한다. LLM이 잘못하면 skill을 고치는 루프를 돌린다.
- 좋은 코드는 LLM 사이에서도 이식된다. Claude Code, Mistral Vibe, Kiro가 같은 코드베이스에서 거의 같은 패턴을 만들었고, 표준 기반 코드는 Quarkus에서 Helidon으로 `pom.xml`만 바꿔 옮길 수 있다.
- 생성된 코드는 믿지 말고 리뷰하며 소유권을 가진다. 결정적인 안전장치는 좋은 테스트와 그 테스트에 대한 리뷰다. 레거시 마이그레이션은 plan 모드에서 질문을 먼저 하고 작은 단위로 반복한다.
- 단순한 기능에는 짧은 프롬프트가 효율적이다. Kiro 같은 spec-driven 도구는 RFC 2119 스타일의 요구사항을 만들어 주므로, 복잡한 기능에서 PM/PO와 소통할 때 쓸모가 있다.
