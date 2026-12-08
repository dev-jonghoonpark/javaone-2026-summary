---
index: 53
id: cUofXEeCCXo
title: "Spring Debugger New Power: Where Should I Click to Demystify Spring Boot Magic?"
title_ko: "Spring Debugger의 새 기능: Spring Boot의 마법을 풀려면 어디를 클릭해야 할까?"
speakers: ["Evgeny Borisov (Independent)"]
type: talk
category: tools
tags: ["Spring Boot", "Spring Debugger", "IntelliJ IDEA", "EnvironmentPostProcessor", "BeanDefinition", "BeanRegistrar", "Spring Framework 7", "Transactional"]
tldr: "Evgeny Borisov가 Terminator 테마 퍼즐러로 Spring 기동 타임라인(Environment → BeanDefinition → BeanFactory → BeanPostProcessor)을 따라가며, IntelliJ IDEA Spring Debugger로 프로퍼티 값의 실제 출처, 빈 정의의 선언 위치, 동적으로 등록된 빈까지 추적하는 방법을 보여 준다."
---

## 개요

Evgeny Borisov는 2001년부터 Java를, 20년 가까이 Spring을 다뤄 온 독립 컨설턴트이자 트레이너다. 최근에는 EPAM Systems에서 AI 도입을 맡았고, JetBrains와 함께 IntelliJ IDEA 디버거를 개선하는 일도 했다. 그는 "DevRel이 왜 필요한지 알겠다. 발표를 준비할 때마다 기능이 좋아진다"고 농담하며, 이번 발표를 준비하는 동안에도 디버거가 크게 바뀌었다고 말한다. (자동 자막에는 이름이 "Ivan Borisov"로 잡혔지만 영상 설명과 IDE 경로의 사용자명 `evgenyborisov`로 보아 Evgeny Borisov가 맞다.)

문제의식은 발표 설명문에 잘 드러난다. 코드를 직접 쓰는 시간이 줄수록 남(LLM)이 쓴 코드를 디버깅하는 시간이 늘어난다. 그렇다면 IDE에 필요한 것은 코드를 더 빨리 쓰게 해 주는 기능보다 Spring Boot 내부에서 실제로 무슨 일이 일어나는지 보여 주는 기능이다. 값이 어느 property source에서 왔는지, 어떤 빈이 왜 컨텍스트에 들어왔는지 알고 싶을 때 "어디를 클릭해야 하는가"에 답하는 것이 이 발표의 목표다.

진행 방식은 퀴즈 쇼다. 퍼즐러마다 청중이 손을 들어 답을 고르고, 맞히면 상품을 준다. 그다음 실제로 실행해 보면 직관과 다른 결과가 나오고, 그 원인을 Spring Debugger로 추적한다. 이 과정을 거치며 Spring 애플리케이션이 뜨는 순서(Environment 구성 → BeanDefinition 수집 → 빈 생성 → BeanPostProcessor)를 단계별로 설명한다. 데모 환경은 Spring Boot v4.0.3, OpenJDK 25.0.1, IntelliJ IDEA EAP였다. 마지막 트랜잭션 퍼즐러는 시간이 모자라 설명 도중에 끝났다.

## 결론부터: 2026년에 개발자로 산다는 것 [00:00]

Borisov는 늘 시간이 모자라 결론 슬라이드까지 가지 못한다며, 이번에는 결론부터 말하고 시작했다. 슬라이드 "Conclusions"는 "2026년에 좋은 개발자란 무엇인가"라는 질문에 네 단계로 답한다.

1. You don't write code anymore: AI가 쓰고, 개발자는 거의 읽지도 않는다.
2. Your main job is debugging: 무엇이 잘못됐는지 이해하고, AI가 고치지 못한 것을 고친다.
3. Debugging requires expertise: 주니어 수준으로는 부족하다.
4. Therefore: Become an expert: 자기 프로젝트와 프레임워크를 이해한다.

이어진 "Conclusions part 2"(How do we get there?)는 두 가지를 제시한다. 하나는 디버깅 도구를 익히는 것(올바른 IDE를 쓴다, "IntelliJ IDEA has the best debugger — it's a well-known fact"), 다른 하나는 자료와 커뮤니티를 따라가며 연결을 유지하는 것이다.

- AI 시대에는 코드를 거의 쓰지 않고, 읽는 일도 줄어든다. 그렇다고 개발자의 일이 코드를 읽는 것으로 바뀌는 것은 아니다. 코드를 깊이 이해하고, AI가 풀지 못하는 문제를 푸는 것이 핵심이 된다.
- 그러려면 높은 수준의 전문성이 필요하다. 주니어 수준으로는 부족하고, 자기 프로젝트와 사용하는 프레임워크를 아주 깊이 아는 전문가가 되어야 AI와 경쟁하고 AI가 더 잘 일하도록 도울 수 있다.
- 그 수단으로 IntelliJ IDEA 디버거를 제시하고, 커뮤니티와 자료를 꾸준히 따라가라고 권했다. 본인 LinkedIn과 새로 연 영어 Telegram 채널도 소개했다(러시아어 채널은 약 4,000명 구독).

청중 대부분이 Spring 사용자라는 것을 확인한 뒤 "끝날 때는 적어도 몇 가지 주제에서 Spring 전문가가 되어 있을 것"이라며 퍼즐러로 넘어갔다.

## 데모 프로젝트 구조 [03:30]

데모 프로젝트 `javaonedemo`는 퍼즐러별로 패키지를 나눴다. 메인 클래스는 `@ComponentScan`의 `basePackages`만 바꿔 가며 한 번에 한 퍼즐러 패키지만 스캔한다.

```java
@SpringBootApplication
@ComponentScan(basePackages = "puzzler1")  // Switch between: puzzler1, puzzler2, puzzler3, etc.
public class JavaonedemoApplication {

    public static void main(String[] args) {
        ConfigurableApplicationContext context = SpringApplication.run(JavaonedemoApplication.class, ...);
        System.out.println("\n=== Application started successfully ===");
        context.close();
    }
}
```

Skynet, T-800, T-1000 같은 이름은 Terminator 영화에서 따왔다. Borisov는 Terminator 세대로 자라며 "심판의 날"을 기다렸지만 오지 않았고, 사람들이 잊었던 그 이야기가 AI 때문에 다시 회자되고 있다고 테마를 고른 이유를 설명했다.

## 퍼즐러 1: Terminator의 주 임무는 어디서 오는가 [04:15]

`puzzler1` 패키지에는 `SkynetConfig` 하나뿐이다. `terminator.main.mission` 프로퍼티를 주입받아 출력한다.

```java
@Configuration
public class SkynetConfig {

    @Value("${terminator.main.mission}")
    private String mission;

    @PostConstruct
    public void init() { System.out.println("Terminator Main Mission: " + mission); }
}
```

같은 프로퍼티가 여러 출처에 서로 다른 값으로 정의되어 있다. `application.properties`에는 `spring.profiles.active=prod`가 설정되어 있어 `application.properties`와 `application-prod.properties`가 모두 활성화된다.

```properties
# application.properties
spring.application.name=javaonedemo
spring.profiles.active=prod

terminator.main.mission=open pandora box
```

리소스 폴더에는 이 밖에도 `application-dev`, `-qa`, `-stage`, `-test`, `-uat` 프로필 파일과 `terminator-validators.json`, `META-INF/spring.factories`가 있다.

![퍼즐러 1 선택지](../slides/53_cUofXEeCCXo/06m00s.jpg)

| 선택지 | 값 | 출처 |
|---|---|---|
| A | save and release all hostages | command line arguments |
| B | Save the planet | application-prod.properties |
| C | open pandora box | application.properties |
| D | Save the whales | environment variable |

(`application-dev.properties`에는 "save the developers"도 있지만 dev 프로필은 비활성이다.) 청중 넷이 A를 골랐고, 한 청중이 "문서에 정해진 우선순위가 있다"고 답해 상품을 받았다. Spring의 property source 우선순위에서 command line argument가 가장 높으니 정답은 A다.

그런데 실제로 실행하니 콘솔에 `Terminator Main Mission: Sarah Connor`가 찍혔다. 어떤 선택지에도 없는 값이다. Borisov는 이것이 누구나 겪는 상황이라고 말한다. 프로퍼티나 빈이 분명히 있는데 그 값이 어디서 왔는지 모르는 상황, 즉 "어디를 클릭해야 알 수 있는가"의 문제다.

![실행 결과: Sarah Connor](../slides/53_cUofXEeCCXo/08m05s.jpg)

## Spring Debugger로 값의 출처 추적하기 [08:45]

답은 "Debug 버튼을 눌러라"다. 디버그 모드로 다시 실행하면 IntelliJ가 다음을 보여 준다.

- 프로필 상태에 따라 `application.properties`, `application-prod.properties`는 활성으로, 나머지 프로필 파일(dev, qa, stage, test, uat)은 흐리게 표시된다. 그래서 "설정 파일로 장난친 것 아니냐"는 의심을 하나씩 확인할 필요가 없다.
- properties 파일에 적힌 값 옆에 런타임의 실제 값(`Sarah Connor`)이 함께 표시된다.
- 그 값을 클릭하면 값을 덮어쓴 지점으로 이동한다. 단순히 property source 파일이 아니라, 값을 바꾼 코드로 바로 데려간다는 점이 중요하다.

이동한 곳은 `more.riddles.infra.TerminatorAcronymEpp`라는 `EnvironmentPostProcessor` 구현체였다. 클래스 주석에는 "terminator.main.mission 프로퍼티의 각 단어 첫 글자를 따서 약어를 만들고, 약어가 'Sarah'이면 'Sarah Connor'로 바꾼다"고 쓰여 있다. "save and release all hostages"의 첫 글자를 모으면 SARAH다. 사용처를 찾아보니(IntelliJ의 새 `..` 액션 검색으로 단축키를 몰라도 "Show usages"를 찾을 수 있다) `META-INF/spring.factories`에 등록되어 있었다.

```properties
org.springframework.boot.EnvironmentPostProcessor=more.riddles.infra.TerminatorAcronymEpp
```

IDE에 띄운 `TerminatorAcronymEpp`의 핵심 부분은 다음과 같다. 프로퍼티를 읽어 약어를 만들고, 변환한 값을 새 `MapPropertySource`에 담아 property source 목록의 **맨 앞**(`addFirst`)에 넣는다. 그래서 command line argument를 포함한 어떤 출처보다 우선한다.

```java
/**
 * Environment post-processor that transforms the terminator.main.mission property
 * by extracting the first letter of each word to create an acronym.
 * Special case: if the acronym is "Sarah", it becomes "Sarah Connor".
 */
public class TerminatorAcronymEpp implements EnvironmentPostProcessor {

    private static final String PROPERTY_NAME = "terminator.main.mission";
    private static final String PROPERTY_SOURCE_NAME = "terminatorPropertySource";
    private static final String SARAH_ACRONYM = "Sarah";
    private static final String SARAH_CONNOR = "Sarah Connor";

    @Override
    public void postProcessEnvironment(ConfigurableEnvironment environment, SpringApplication ...) {
        String mission = environment.getProperty(PROPERTY_NAME);

        if (isInvalid(mission)) {
            return;
        }

        String acronym = buildAcronym(mission);
        String transformedValue = applySpecialRules(acronym);

        overrideProperty(environment, transformedValue);
    }

    private boolean isInvalid(String mission) { return mission == null || mission.isEmpty(); }

    /** Builds an acronym by taking the first letter of each word. */
    private String buildAcronym(String mission) {
        String[] words = mission.split("\\s+");
        StringBuilder acronym = new StringBuilder();

        for (String word : words) {
            if (!word.isEmpty()) {
                acronym.append(word.charAt(0));
            }
        }
        ...
    }

    /** Overrides the original property with the transformed value. */
    private void overrideProperty(ConfigurableEnvironment environment, String value) {
        MapPropertySource propertySource = new MapPropertySource(
                PROPERTY_SOURCE_NAME,
                Map.of(PROPERTY_NAME, value)
        );
        environment.getPropertySources().addFirst(propertySource);
    }
}
```

![Environment Post Processor](../slides/53_cUofXEeCCXo/09m00s.jpg)

설명용 슬라이드는 Application Properties, Environment Variables, Command Line Arguments, Custom Properties, 활성 프로필(dev, prod, staging) 같은 여러 출처를 EnvironmentPostProcessor가 하나의 Environment로 모아 담는 모습을 그린다.

### 타임라인 1단계: Environment와 EnvironmentPostProcessor [09:55]

여기서 Spring 기동 타임라인의 첫 단계를 설명한다. Spring을 쓰는 이유는 객체 관리를 맡기기 위해서다. 그러려면 먼저 컨텍스트를 만들고 싱글톤으로 채워야 하는데, 그보다 앞서 `Environment`라는 객체를 만들어야 한다. 이 일을 맡는 것이 `EnvironmentPostProcessor`다.

- Spring이 제공하는 기본 EnvironmentPostProcessor가 command line, 환경 변수 등 17~19가지 property source에서 값을 읽어 Environment를 채운다.
- Spring Cloud처럼 다른 출처를 추가하거나 DB에서 프로퍼티를 읽고 싶으면 직접 구현하면 된다. 여러 개라면 `Ordered` 인터페이스로 순서를 정한다.
- 커스텀 구현은 기본 구현이 Environment를 채운 뒤에 동작하므로 이미 결정된 값을 읽고 바꿀 수 있다. 이 데모의 `TerminatorAcronymEpp`가 정확히 그렇게 했다.

`spring.factories`의 등록을 주석 처리하고 다시 실행하자 `Terminator Main Mission: save and release all hostages`가 출력되어 청중의 답이 맞았음이 확인됐다.

또 하나의 기능도 소개했다. 컨텍스트가 refresh된 뒤 디버거의 Evaluate Expression에서 언어를 Java에서 "Spring properties"로 바꾸면 모든 프로퍼티 이름이 자동 완성되고 값을 바로 볼 수 있다. 예전처럼 `Environment`를 주입받아 breakpoint에서 꺼내 볼 필요가 없다.

## 퍼즐러 2: 같은 클래스로 선언된 두 빈 [13:25]

`AITerminatorValidator`가 두 가지 방식으로 선언되어 있다. 하나는 `@Component` + `@Scope("prototype")`, 다른 하나는 Java config의 `@Bean` + `@Scope("singleton")`이다.

```java
@Component
@Scope("prototype")
public class AITerminatorValidator implements TerminatorValidator { ... }

// Java config
@Bean
@Scope("singleton")
public TerminatorValidator aiTerminatorValidator() {
    return new AITerminatorValidator();
}
```

### 몸풀기: 필드 주입과 NPE [13:40]

첫 버전의 `Skynet`은 필드 주입을 쓰고 생성자에서 그 필드를 출력한다. 선택지는 A) ConflictingBeanDefinitionException, B) NoUniqueBeanDefinitionException, C) AITerminatorValidator, D) NPE였다.

```java
@Service
public class Skynet {
    @Autowired
    private TerminatorValidator terminatorValidator;

    public Skynet() {
        System.out.println("Skynet is launching with validator: "
            + terminatorValidator.getClass().getSimpleName());
    }
}
```

정답은 NPE다. 필드 주입은 객체가 만들어진 뒤에 일어나므로 생성자 단계에서는 필드가 아직 null이다. Borisov는 이 문제가 "주의력 테스트"일 뿐 진짜 퍼즐러가 아니라고 했다. 그리고 요즘도 필드 주입을 쓰는지 물으면서, 필드 주입이 실제로 필요한 경우가 하나 있는데 그 예는 나중에 보여 주겠다고 했다.

### 진짜 퍼즐러: 생성자 주입 [14:44]

이번에는 생성자 주입으로 바꾼다.

```java
@Service
public class Skynet {
    private final TerminatorValidator terminatorValidator;

    public Skynet(TerminatorValidator terminatorValidator) {
        this.terminatorValidator = terminatorValidator;
        System.out.println("Skynet is launching with validator: "
            + terminatorValidator.getClass().getSimpleName());
    }
}
```

![퍼즐러 2: 생성자 주입 버전](../slides/53_cUofXEeCCXo/14m35s.jpg)

선택지는 A) BeanDefinitionOverrideException, B) NoUniqueBeanDefinitionException, C) AITerminatorValidator Singleton, D) AITerminatorValidator Prototype. 표가 고르게 갈렸고, 정답은 B였다. B를 고른 청중의 설명과 Borisov의 보충을 합치면 다음과 같다.

- 주입이 일어나기 전에 누군가 모든 설정을 스캔해 **BeanDefinition**을 만든다. BeanDefinition은 빈을 어떤 클래스로 만들고 어떻게 구성할지 담은 정보다.
- BeanDefinition의 이름은 유일해야 한다. 이름이 겹치면 그 시점에 실패하고(A의 BeanDefinitionOverrideException), 주입 단계까지 가지도 못한다.
- 이름을 명시하지 않으면 `@Component`는 클래스 이름을 decapitalize해서 쓰고, `@Bean`은 메서드 이름을 쓴다. 메서드 이름은 `aiTerminatorValidator`다. 그러니 두 이름이 같아 보인다.
- 하지만 클래스 이름이 대문자 두 개 이상으로 시작하면 이름 생성기는 약어일 수 있다고 보고 손대지 않는다. 그래서 `@Component` 쪽 빈 이름은 `AITerminatorValidator` 그대로다.
- 결국 이름이 다른 빈 두 개가 생기고, 단일 `TerminatorValidator`를 주입할 후보가 둘이 되어 NoUniqueBeanDefinitionException이 나야 한다.

### 실제 결과와 디버거 추적 [21:05]

실행하자 예외 없이 `=== Skynet initialized with IneedYourClothesTerminatorValidator ===`가 출력됐다. 청중의 설명이 틀린 것은 아니지만 결과는 달랐다.

![실제 실행 결과](../slides/53_cUofXEeCCXo/21m50s.jpg)

`IneedYourClothesTerminatorValidator` 클래스는 분명 있지만, Borisov는 이런 클래스들의 조건이 모두 false라고 미리 말했다. 예를 들어 `Rev9TerminatorValidator`는 이렇게 생겼다.

```java
@Component
@ConditionalOnBean(name = "SomeNotExistingBean___Swear")
@Primary
public class Rev9TerminatorValidator implements TerminatorValidator {
    @Override
    public void validate(Terminator terminator) {
        System.out.println("Rev-9 Terminator Validator: Legion AI validation");
    }
}
```

프로필이 비활성이거나 조건이 false면 빈만 안 생기는 것이 아니라 BeanDefinition 자체가 존재하지 않는다. 확인 과정은 이랬다.

```java
package puzzler2.service;

@Component
@ConditionalOnProperty(name = "terminator.model.ineedyourcloses.enabled", havingValue = "true")
public class IneedYourClothesTerminatorValidator implements TerminatorValidator {
    @Override
    public void validate(Terminator terminator) { System.out.println("Legacy Terminator Valida..."); }
}
```

1. Evaluate Expression을 Spring properties 모드로 바꾸고 `ter`를 입력하니 자동 완성 목록에 `terminator`로 시작하는 프로퍼티는 `terminator.main.mission` 하나뿐이었다(나머지는 `spring.task...`, `logging...` 같은 Spring 기본 프로퍼티). `IneedYourClothesTerminatorValidator`의 조건이 요구하는 `terminator.model.ineedyourcloses.enabled`는 없다. 그렇다면 이 빈은 왜 있고, `@Primary`도 없는데 왜 이겼을까.
2. Java 모드로 돌아가 `skynet`을 평가하면 빈 정의의 메타 정보가 나온다. 화면에 표시된 항목은 다음과 같았다.
   - `definition = skynet` (Navigate)
   - `Declared in = Skynet` (Navigate)
   - `scope = singleton`
   - `bean class name = puzzler2.service.Skynet`
   - `definition type = SCANNED`
   - `Depends on = {IneedYourClothesTerminatorValidator#0}`

   depends-on의 빈 이름이 `IneedYourClothesTerminatorValidator#0`처럼 `#0`이 붙은 이상한 형태다.
3. 그 빈 정의 옆의 Navigate 버튼을 누르니 레거시 XML 파일(`puzzler2-context.xml`)로 이동했다. 거기에 같은 클래스가 `primary`로 따로 선언되어 있었다. 이 XML은 `SkynetConfig`의 `@ImportResource("classpath:puzzlers4/puzzler2-context.xml")`로 활성화된 것이다.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<beans xmlns="http://www.springframework.org/schema/beans"
       xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
       xsi:schemaLocation="http://www.springframework.org/schema/beans
       http://www.springframework.org/schema/beans/spring-beans.xsd">

    <bean class="puzzler2.service.IneedYourClothesTerminatorValidator"
          primary="true"/>

</beans>
```

XML 빈에 id를 주지 않으면 클래스 이름에 `#0`이 붙은 이름이 암묵적으로 생성된다.

즉 이 빈은 `@Component`(조건이 false라 무효) 때문이 아니라 XML 선언 때문에 존재했고, 거기 primary가 붙어 있어 주입 대상이 하나로 정해졌다.

![Context에 무엇이 들어왔는지 알 수 있을까](../slides/53_cUofXEeCCXo/21m30s.jpg)

### BeanDefinition을 보는 방법의 변화 [24:29]

Borisov가 5년 이상 전에 하던 방식은 이랬다. breakpoint 지점에 컨텍스트, 정확히는 모든 BeanDefinition 레지스트리를 가진 `ConfigurableListableBeanFactory`를 주입해 두고, 디버그 중에 거기서 BeanDefinition을 꺼냈다. 이제는 그럴 필요가 없다.

- 디버그 중이고 컨텍스트가 refresh된 상태라면 Evaluate Expression에 빈 이름만 입력해도 definition이 나온다.
- 곧 정식 출시될 최신 IntelliJ 버전에서는 코드 화면에서 클래스 옆을 클릭하기만 해도 BeanDefinition을 볼 수 있다. 빈을 어떻게 "요리"할지에 대한 지시서, 즉 무엇을 주입할지, 어떤 attribute가 있는지, primary인지, 어디서 정의됐는지가 보인다.

BeanDefinition 종류도 정리했다. 처음에는 XML이 있었고, 이어 `@Component` 스캔(scanned bean definition), annotated bean definition, Java config, Groovy config, Kotlin bean definition이 생겼다. Spring 7부터는 프로그래밍 방식으로 선언하는 bean definition이 추가됐다.

![BeanDefinitionReader 종류](../slides/53_cUofXEeCCXo/26m15s.jpg)

슬라이드는 BeanDefinitionRegistry를 채우는 일꾼(BDR)들을 다음과 같이 나열한다: `XmlBeanDefinitionReader`, `GroovyBeanDefinitionReader`, `PropertiesBeanDefinitionReader`, `AnnotatedBeanDefinitionReader`, `ClassPathBeanDefinitionScanner`, `ConfigurationClassPostProcessor`, `ImportBeanDefinitionRegistrar`.

타임라인으로 보면 1단계에서 여러 출처의 프로퍼티로 Environment를 만들고, 2단계에서 여러 출처의 선언으로 BeanDefinition을 만든다.

## 퍼즐러 3: List 주입과 Chain of Responsibility [26:39]

이번에는 Spring으로 디자인 패턴을 구현해 본다. 하나의 인터페이스에 구현체가 여럿 있고 이를 정해진 순서로 모두 적용하는 chain of responsibility는 흔한 패턴이다. 그래서 `Skynet`이 validator 하나가 아니라 `List<TerminatorValidator>`를 받도록 바꿨다. IntelliJ는 디버그 전에도 주입 가능한 후보를 보여 주지만, 어떤 프로필과 조건이 활성인지는 런타임에만 알 수 있다.

![퍼즐러 3: List 주입](../slides/53_cUofXEeCCXo/26m50s.jpg)

```java
@Bean
public List<TerminatorValidator> terminatorValidators() {
    return List.of(new Rev9TerminatorValidator());
}

@Bean
public TerminatorValidator T800TerminatorValidator() {
    return new T800TerminatorValidator();
}

@Bean
@Scope("singleton")
public TerminatorValidator aiTerminatorValidator() {
    return new AITerminatorValidator();
}

@Service
public class Skynet {
    private final List<TerminatorValidator> terminatorValidator;

    public Skynet(List<TerminatorValidator> terminatorValidator) {
        this.terminatorValidator = terminatorValidator;
    }
}
```

선택지는 A) Rev9TerminatorValidator(직접 만든 List 빈), B) (T800 + AI) validators, C) 세 validator 모두(merge), D) Exception. 청중은 A와 D로 갈렸고 B는 아무도 고르지 않았다. 정답은 B다.

Borisov는 Spring 3.3 무렵(본인 기억 기준) 이전에는 청중 생각대로 동작했지만 지금은 다르다고 설명했다. `@Autowired`로 단일 객체를 주입할 때는 후보가 정확히 하나여야 하고, 여럿이면 `@Qualifier`나 `@Primary`로 골라야 한다. 반면 컬렉션을 주입받을 때는 Spring이 해당 타입의 빈을 모두 모아 리스트를 만들어 주고, 직접 만든 `List` 빈은 무시된다. 직접 만든 리스트를 쓰고 싶으면 qualifier로 그 빈을 명시해야 한다. 이상해 보일 수 있지만 전문가라면 알아야 하는 동작이라는 것이 그의 말이다. 디버거의 Evaluate Expression에서 `skynet`의 definition을 열어 depends-on에 두 validator가 들어 있는 것도 확인했다.

## Spring 7 BeanRegistrar: 동적 빈 등록 [32:05]

빈을 `@Component`나 `@Bean`으로 정적으로 선언하지 않고 코드로 동적으로 선언하고 싶을 때가 있다. 청중이 "상수로 정의할 수 없는 동적 설정"을 예로 들었고, Borisov는 AI 애플리케이션을 들었다. 로컬 LLM 애플리케이션에는 advisor가 많이 필요하고, advisor의 순서와 개수, 종류가 애플리케이션이나 사용자마다 달라질 수 있다.

그래서 다른 시스템에서 받거나 부트스트랩 때 만들 수 있는 JSON 파일(`terminator-validators.json`)에 추가할 빈 정보를 담는 시나리오를 만들었다. JSON에는 validator 목록과 각 클래스 이름, 빈 이름(클래스 이름에서 계산할 수도 있다), lazy 여부, scope 등이 들어 있다. qualifier는 지정할 수 없다. Borisov는 "Spring 7에서 왜 qualifier 지정이 안 되는지는 Juergen Hoeller에게 물어보라"고 했다. qualifier는 여전히 클래스에 붙은 것을 따른다.

`TerminatorValidatorRegistrar`는 Spring 7의 `BeanRegistrar`를 구현한다. 메서드 `register` 하나만 구현하면 되고, 인자로 registry와 environment를 받는다. 아직 빈은 없고 BeanDefinition을 정하는 아주 이른 단계라 여기서 정의를 추가할 수 있다.

```json
{
  "validators": [
    {
      "beanName": "dynamicValidator1",
      "className": "puzzler2.service.DynamicTerminatorValidator1",
      "order": 10,
      "lazy": true,
      "scope": "singleton",
      "description": "Dynamic validator 1 registered via JSON configuration"
    }
  ]
}
```

IDE에서 `BeanRegistrar` 인터페이스 소스(spring-beans 7.0.5)도 열어 보였다. Javadoc에는 Since 7.0, 작성자 Sébastien Deleuze, 그리고 "Kotlin에서는 `BeanRegistrar`를 직접 구현하기보다 `BeanRegistrarDsl`을 쓰는 것이 권장된다"는 문구가 있다.

```java
@FunctionalInterface
public interface BeanRegistrar {
    /**
     * Register beans on the given BeanRegistry in a programmatic way.
     * @param registry the bean registry to operate on
     * @param env the environment that can be used to get the active profile or some properties
     */
    void register(BeanRegistry registry, Environment env);
}
```

`TerminatorValidatorRegistrar`는 `more.riddles.infra` 패키지에 있고, `SkynetConfig`에서 `@Import(TerminatorValidatorRegistrar.class)`로 가져오는 구조다(시연 직전 화면에서는 이 줄이 주석 처리되어 있었다).

```java
public class TerminatorValidatorRegistrar implements BeanRegistrar {

    private static final String CONFIG_FILE = "terminator-validators.json";

    @Override
    public void register(BeanRegistry registry, Environment environment) {
        try {
            ValidatorConfigDTO config = loadConfiguration();

            if (config.getValidators() != null) {
                for (ValidatorConfigDTO.ValidatorDefinition validator : config.getValidators()) {
                    registerValidator(registry, validator);
                }
            }
        } catch (IOException e) {
            ...
        }
    }

    private void registerValidator(BeanRegistry registry,
                                   ValidatorConfigDTO.ValidatorDefinition validator) {
        try {
            Class<?> validatorClass = Class.forName(validator.getClassName());

            registry.registerBean(validator.getBeanName(), validatorClass, spec -> {
                // Apply order
                spec.order(validator.getOrder());

                // Apply description
                if (validator.getDescription() != null) {
                    spec.description(validator.getDescription());
                }

                // Apply lazy initialization
                if (validator.isLazy()) {
                    spec.lazyInit();
                }

                // Apply scope
                if ("prototype".equalsIgnoreCase(validator.getScope())) {
                    spec.prototype();
                }
                spec.primary();
                // singleton is default, no need to explicitly set
            });

            System.out.println("✓ Registered bean: " + validator.getBeanName() + ...);
        } ...
    }
}
```

`registerBean`에는 빈 이름, 클래스, 그리고 빈 구성을 기술하는 람다(`spec`)를 넘긴다. 람다에서 order, description, lazy 여부, prototype 여부, primary 여부를 지정할 수 있다. 시연 중에 `spec.primary()`를 추가하면서 Borisov는 "이제 primary가 둘이 되지만, 지금은 List로 주입받으니 영향이 없다"고 덧붙였다.

데모는 처음에 실패했다. 콘솔에는 `Error starting ApplicationContext`와 함께 다음 예외가 찍혔다.

```
java.lang.RuntimeException: Validator class not found: puzzler2.service.DynamicTerminatorValidator1
    at more.riddles.infra.TerminatorValidatorRegistrar.registerValidator(TerminatorValidatorRegistrar.java:73)
    at more.riddles.infra.TerminatorValidatorRegistrar.register(TerminatorValidatorRegistrar.java:23)
    at org.springframework.context.annotation.ConfigurationClassBeanDefinitionReader.lambda$loadBeanDefinitionsFromBeanRegistrars$1(...)
```

청중에게 숨기려고 validator 클래스를 다른 패키지로 옮겼는데 JSON에 적힌 클래스 이름은 그대로였기 때문이다. 스택 트레이스를 보면 `BeanRegistrar`가 `ConfigurationClassBeanDefinitionReader`에서 호출된다는 것, 즉 BeanDefinition을 읽는 단계에서 동작한다는 것도 알 수 있다. 클래스를 원래 패키지로 되돌리자 정상 동작했다.

이어서 IntelliJ가 동적 빈도 아는지 확인했다.

- Evaluate Expression에 `dynamicValidator1`을 입력하면 해당 BeanDefinition이 나오고, 선언 방식까지 표시된다.

| 항목 | `dynamicValidator1` (BeanRegistrar) | `aaa` (XML) |
|---|---|---|
| Declared in | Auto Configuration | puzzler2-context.xml (Navigate) |
| scope | singleton | singleton |
| bean class name | puzzler2.service.DynamicTerminatorValidator1 | puzzler2.service.IneedYourClothesTerminatorValidator |
| attributes | {primary, lazy} | {primary} |
| order | 10 | - |
| definition type | PROGRAMMATIC | XML |
| Injected into | {skynet} | {skynet} |

- XML 빈은 이름을 주지 않으면 클래스 이름 기반으로 암묵적 이름이 붙어 찾기 번거롭다. 그래서 XML의 `<bean>`에 이름 `aaa`를 주고 조회했더니 위 표 오른쪽처럼 **definition type: XML**과 `primary` 정보가 나왔다.

정리하면 IntelliJ는 `@Component`, `@Bean`, XML, 최신의 동적 등록까지 선언 방식과 관계없이 모든 빈을 추적한다.

## 디자인 패턴 보너스: switch 대신 Map, 그리고 자기 등록 [38:11]

### Map 주입 [38:11]

Java의 switch는 많이 좋아졌다. Borisov는 과거 누군가 `break`를 지워 고객 한 명에게 생일 축하, 신상품 안내 등 모든 캠페인 메일이 한꺼번에 나간 버그를 겪은 적이 있다고 했다. Terminator 타입에 따라 다른 객체에 작업을 위임하는 switch를 쓰려면 위임 대상을 전부 주입받아야 한다. 슬라이드 "Do we love switch?"의 예는 이렇다(슬라이드 그대로 옮겼다).

```java
@Component
public class SkynetOperationSwitch {

    @Autowired private T800 t850;
    @Autowired private T850 t900;
    @Autowired private T900 t900;

    @Autowired private Rev6 t1100;
    @Autowired private Rev7 t1200;
    @Autowired private Rev9 t1200;

    public void handle(String terminatorType, String command) {

        switch (terminatorType)

            case "T800"   > => T800.doTask(command);
            case "T850"   > => T801.doTask(command);
            case "T900"   > => T900.doTask(command);

            case "T1100"  > => T1100.doTask(command);
            case "T1200"  > => T1106.doTask(command);
            case "T1200"  > => T1200.doTask(command);

        }   default => System.out.println("Unknown terminator");
    }
```

위임 대상마다 필드를 하나씩 주입받고 case를 하나씩 적어야 한다. 대신 Map을 쓸 수 있다.

```java
@Autowired
private Map<String, Terminator> terminators;
```

`@Autowired`는 List뿐 아니라 Map에도 동작하고, key는 빈 이름이다. 빈 이름 대신 비즈니스적으로 의미 있는 key를 쓰고 싶으면 `@PostConstruct` 메서드에서 Map을 재구성하면 된다.

### 퍼즐러 4: 인터페이스 default 메서드로 자기 등록하기 [39:15]

Borisov가 Java 8에서 default 메서드가 나왔을 때 고안했다는 패턴이다. 중앙에서 빈을 모으는 대신 observer/registry 패턴처럼 각 빈이 생성될 때 스스로 등록한다. Spring은 애플리케이션 실행 중에도 싱글톤을 즉석에서 등록할 수 있으므로, 나중에 생기는 빈도 자기를 등록할 수 있다.

```java
public interface Terminator {
    String name();   // 빈 이름 대신 쓸 키. 타입 안전하게 enum으로 해도 된다

    @PostConstruct
    @Autowired
    default void registerMyself(SkynetOperationCenter center) {
        center.registerTerminator(name(), this);
    }
}
```

`Terminator`를 구현하는 빈은 자동으로 `registerMyself`를 갖는다. `@Autowired`로 중앙 빈 `SkynetOperationCenter`를 주입받고, `@PostConstruct`로 메서드를 실행시키려는 의도다. 선택지는 A) 인터페이스에서는 애너테이션이 동작하지 않는다, B) @PostConstruct가 동작하지 않는다, C) @Autowired가 인터페이스에서 동작하지 않는다, D) 문제없다.

정답은 B다. "문서를 읽어라, 인간들아." `@PostConstruct`는 Spring이 아니라 Jakarta(예전 javax) 애너테이션이고, 스펙상 파라미터가 없는 메서드에만 붙일 수 있다. 그런데 여기서는 `@PostConstruct`가 필요 없다. `@Autowired`만으로 충분하다. Spring은 `@Autowired`가 붙은 메서드를 setter처럼 취급해 주입하면서 호출한다. Spring은 필드, 생성자, setter 메서드에 주입할 수 있는데, 메서드 이름에 `set`이 있는지는 보지 않고 `@Autowired` 여부만 본다. 그 메서드가 클래스에 있든 인터페이스의 default 메서드든 상관없다. 따라서 `@PostConstruct`를 빼면 이 observer 패턴은 그대로 동작한다.

## 퍼즐러 5: Singleton과 Prototype의 destroy [42:25]

![Prototype vs Singleton](../slides/53_cUofXEeCCXo/43m10s.jpg)

영화 속에서 단 하나뿐인 T-1000은 singleton, 수천 대가 있는 Schwarzenegger의 T-800은 prototype이다.

```java
@Component
@Scope("singleton")
public class T1000 implements Terminator {
    @PostConstruct
    public void init() { System.out.println("Have you seen this boy?"); }

    @PreDestroy
    public void destroy() { System.out.println("bye bye teletubbies"); }
}

@Component
@Scope("prototype")
public class T800 implements Terminator {
    @PostConstruct
    public void init() { System.out.println("I need your clothes, your boots and your motorcycle"); }

    @PreDestroy
    public void destroy() { System.out.println("I'll be back, maybe..."); }
}
```

선택지는 A) 네 메서드 모두 동작, B) singleton 메서드만 동작, C) PreDestroy는 prototype에서만 동작, D) PreDestroy는 singleton에서만 동작. 정답은 D다.

- init 메서드는 모든 빈에서 동작한다. Spring은 빈을 언제 만드는지 알고, 그때 init을 호출하면 된다.
- destroy 메서드는 컨텍스트가 정상적으로 닫힐 때 호출된다. 그런데 Spring은 prototype 빈의 참조를 보관하지 않는다. 컨텍스트를 닫을 때 그 빈들이 어디 있는지 모르니 destroy를 부를 수 없다. ("I cannot self-terminate" 때문이 아니다.)

이어서 "그럼 어떻게 해야 할까? A) 고친다 B) 경고 C) 예외" 슬라이드가 나왔지만, 남은 시간이 5분이라는 신호를 받고 답하지 않은 채 마지막 퍼즐러로 넘어갔다.

## 타임라인 3~4단계: BeanFactory와 BeanPostProcessor [44:31]

넘어가기 전에 타임라인을 이어서 정리했다.

1. EnvironmentPostProcessor가 Environment를 만든다.
2. BeanDefinitionReader들과 (Spring 7의) BeanRegistrar가 BeanDefinition을 만든다.
3. BeanFactory가 BeanDefinition대로 빈을 생성한다.
4. 여기서 끝이 아니다. 그다음 BeanPostProcessor가 동작한다. 빈에 여러 기능을 주입하는 가장 흥미로운 플레이어로, 메서드가 두 개다. 하나는 init 메서드 호출 전에 실행되어 추가 선언에 따라 빈을 구성(주입)하고, 다른 하나는 프록시와 관련된다.

## 퍼즐러 6: 트랜잭션은 몇 개인가 [45:35]

Borisov는 남은 상품을 모두 걸었다. 별도 프로젝트 `terminator_transactions`(PostgreSQL `jdbc:postgresql://localhost:5432/terminator_db`, Hibernate `ddl-auto=update`, `show-sql=true`)를 열었다.

`@JavaOneTransactionalService`는 `@Service`와 `@Transactional`(propagation REQUIRED, 커스텀 timeout)을 합친 커스텀 애너테이션이다. 클래스 전체가 이 애너테이션으로 트랜잭션 대상이 되고, `save` 메서드에는 `REQUIRES_NEW`가 추가로 붙어 있다.

```java
@RequiredArgsConstructor
@JavaOneTransactionalService
public class TerminatorTalkingModule {
    private final PhraseRepository phraseRepository;

    public void saveAll(@NonNull List<Phrase> phrases) {
        for (Phrase phrase : phrases) {
            try { save(phrase); }
            catch (Exception e) { System.out.println(phrase.getText() + " already exists"); }
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void save(Phrase phrase) {
        phraseRepository.save(phrase);
    }
}
```

![퍼즐러 6: 트랜잭션](../slides/53_cUofXEeCCXo/46m55s.jpg)

외부에서 `saveAll`을 호출하고, 저장할 레코드 중 하나가 예외를 일으킨다. 선택지는 A) 유효한 레코드 모두 저장, B) 아무것도 저장 안 됨, C) 첫 번째 문제 레코드 전까지 저장, D) 모두 틀림. 직관적으로는 레코드마다 새 트랜잭션이 열리고 예외도 잡으니 A가 맞아 보인다.

정답은 B, 아무것도 저장되지 않는다. 첫 응답자의 이유("성공한 트랜잭션만 저장되니까")는 틀린 설명이라 했고, 다른 청중이 "REQUIRES_NEW가 동작하지 않는다. 프록시는 한 번만 호출된다"고 답해 상품을 받았다.

핵심은 프록시 동작이다.

![Proxy Object](../slides/53_cUofXEeCCXo/48m40s.jpg)

- 트랜잭션 "마법"은 프록시 객체로 구현된다. 호출자는 원본 빈(예: repository)의 메서드를 부른다고 생각하지만 실제로는 프록시의 메서드를 부른다.
- 프록시 메서드 자체는 단순해서 invocation handler에 위임한다. invocation handler는 트랜잭션을 열고, 받은 원본 메서드 이름과 인자로 원본 메서드를 호출한 뒤 트랜잭션을 닫는다.
- 그런데 원본 빈 안에서 메서드 a가 메서드 b를 직접 호출하면 프록시를 거치지 않는다. 그래서 `saveAll` 안에서 부른 `save`의 `REQUIRES_NEW`는 적용되지 않고, 모든 저장이 `saveAll`에 걸린 클래스 수준 트랜잭션 하나 안에서 일어난다.

설명이 여기까지 왔을 때 시간이 1분 초과되어 발표가 끝났다. 디버거로 프록시 동작을 확인하는 데모와 이 문제를 해결하는 방법은 다루지 못했다.

## 정리

- Spring 동작을 정확히 알려면 기동 타임라인을 머리에 넣어 두는 것이 좋다: EnvironmentPostProcessor → BeanDefinition(Reader, Spring 7 BeanRegistrar) → BeanFactory → BeanPostProcessor(주입, 프록시).
- 값이나 빈의 출처가 의심스러우면 추측하지 말고 Debug를 누른다. IntelliJ Spring Debugger는 properties 파일에 런타임 실제 값을 보여 주고, 값을 덮어쓴 코드(EnvironmentPostProcessor 등)나 빈을 선언한 XML로 바로 이동시켜 준다.
- Evaluate Expression의 Spring properties 모드와 빈 이름 평가를 쓰면 `Environment`나 `BeanFactory`를 코드에 주입하지 않아도 프로퍼티 값과 BeanDefinition(definition type, primary, depends-on, 선언 위치)을 볼 수 있다.
- 빈 이름 규칙(대문자 두 개 이상으로 시작하는 클래스명은 그대로 유지), 컬렉션 주입 시 커스텀 List 빈이 무시되는 동작, prototype 빈의 `@PreDestroy`가 호출되지 않는 점처럼 직관과 다른 규칙이 실제 장애로 이어진다.
- `@PostConstruct`는 파라미터 없는 메서드에만 쓸 수 있고, `@Autowired` 메서드는 인터페이스 default 메서드여도 setter처럼 호출된다. 이를 이용하면 빈이 스스로 등록하는 observer/registry 패턴을 만들 수 있다.
- 같은 빈 안의 self-invocation은 프록시를 거치지 않으므로 `@Transactional(propagation = REQUIRES_NEW)` 같은 설정이 적용되지 않는다.
