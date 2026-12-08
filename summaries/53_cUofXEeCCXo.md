---
index: 53
id: cUofXEeCCXo
title: "Spring Debugger New Power: Where Should I Click to Demystify Spring Boot Magic?"
title_ko: "Spring Debugger의 새 기능: Spring Boot의 마법을 풀려면 어디를 클릭해야 할까?"
speakers: ["Evgeny Borisov (Independent)"]
type: talk
category: tools
tags: ["Spring Boot", "Spring Debugger", "IntelliJ IDEA", "EnvironmentPostProcessor", "BeanDefinition", "BeanRegistrar", "Spring Framework 7", "Transactional"]
tldr: "Evgeny Borisov가 Terminator 테마 퍼즐러로 Spring 애플리케이션 기동 순서(environment → bean definition → bean 생성 → post processor)를 따라가며, IntelliJ IDEA의 Spring Debugger로 프로퍼티 출처와 빈 정의, 동적 등록 빈, 프록시 동작을 확인하는 방법을 보여 준다."
---

## 한눈에 보기
Spring을 20년 가까이 써 온 Evgeny Borisov는 AI가 코드를 대신 쓰는 시대에 개발자의 일은 코드를 읽는 것이 아니라 깊이 이해하고 AI가 못 푸는 문제를 푸는 것이며, 그러려면 프레임워크 전문가가 되어야 한다고 말한다. 발표는 결론부터 시작해 청중 투표와 상품을 곁들인 Terminator 테마 퍼즐러로 이어진다. 퍼즐마다 "직관대로라면 이렇게 동작해야 하는데 실제로는 다르다"는 상황을 만들고, IntelliJ IDEA의 Spring Debugger로 값과 빈이 어디서 왔는지 따라간다. 이 과정에서 Spring 기동 타임라인(EnvironmentPostProcessor → BeanDefinition → BeanFactory → BeanPostProcessor)을 함께 설명한다.

## 주요 내용
### 결론부터: AI 시대 개발자의 역할 [00:00]
- 코드를 거의 쓰지 않고 읽지도 않는 시대에 개발자의 핵심 역량은 프로젝트와 프레임워크를 깊이 이해하는 것이다. 그래야 AI와 경쟁하고 AI를 더 잘 쓰게 도울 수 있다.
- 도구는 IntelliJ IDEA 디버거다. Borisov는 JetBrains와 함께 일하며 발표를 준비하는 동안 디버거 기능이 많이 개선되었다고 말한다.

### 퍼즐 1: 프로퍼티는 어디서 왔나 (EnvironmentPostProcessor) [03:10]
- `terminator.main-mission`이 커맨드라인 인자, 환경 변수, `application.properties`, `application-prod.properties`(prod 활성)에 모두 있다. 정답은 우선순위가 가장 높은 커맨드라인 인자인데, 실제로는 "Sarah Connor"가 주입된다.
- 디버그 모드에서 Spring Debugger는 각 property source의 활성 여부와 실제 값을 보여 주고, 값을 덮어쓴 코드 위치로 바로 이동시킨다.
- 원인은 `spring.factories`에 등록된 커스텀 `EnvironmentPostProcessor`였다. "Save And Release All Hostages"의 머리글자로 "SARAH"를 만들고 있었다.
- 기동 1단계는 Environment 구성이다. 기본 post processor가 17~19종의 property source를 채우고, Spring Cloud나 DB 설정처럼 커스텀 소스도 추가할 수 있다(`Ordered`로 순서 지정).
- 컨텍스트가 refresh된 뒤에는 디버거에서 어떤 프로퍼티든 자동 완성으로 값을 조회할 수 있다. `Environment`를 주입할 필요가 없다.

### 퍼즐 2: 이름 충돌과 숨은 빈 (BeanDefinition) [12:37]
- 필드 주입한 빈을 생성자에서 쓰면 NPE가 난다(워밍업 문제).
- 같은 클래스를 `@Component`와 `@Bean`으로 두 번 선언했을 때: 클래스 이름이 대문자 두 개 이상으로 시작하면(`AITerminatorValidator`) 빈 이름 생성기가 decapitalize하지 않는다. 그래서 `@Bean` 메서드 이름과 다른 이름의 빈 두 개가 생기고, 주입 시 모호성 오류가 나야 한다.
- 그런데 실제로는 조건(`@Conditional`, profile)이 false인 다른 빈이 주입되었다. 디버거에서 Skynet 빈의 정의와 depends-on을 따라가니 `@ImportResource`로 불러온 레거시 XML에 `primary`로 선언된 정의가 있었다.
- 예전에는 브레이크포인트에서 `ConfigurableListableBeanFactory`를 직접 뒤져야 했다. 이제는 evaluate expression이나 코드의 인레이 표시에서 bean definition(primary, scope, 정의 위치와 유형: XML, scanned, annotated, Java config, Groovy, Kotlin, programmatic)을 바로 볼 수 있다.

### 퍼즐 3: List 주입과 Spring 7 BeanRegistrar [26:39]
- chain of responsibility를 위해 직접 만든 `List<TerminatorValidator>` 빈과 개별 validator 빈이 함께 있으면, `List` 주입 시 Spring이 모은 컬렉션이 들어가고 직접 만든 List는 무시된다. 직접 만든 것을 쓰려면 `@Qualifier`가 필요하다.
- Spring 7의 `BeanRegistrar`로 JSON 파일(클래스명, 빈 이름, lazy, scope 등)을 읽어 빈을 동적으로 등록하는 예제를 보였다. 사용자나 애플리케이션마다 AI advisor 구성이 다른 경우를 상정했다. qualifier는 아직 지정할 수 없다.
- 디버거는 동적으로 등록된 빈도 인식하고, definition type을 "programmatic"이나 "XML"로 표시한다.

### 디자인 패턴 활용: Map 주입과 자기 등록 [38:11]
- switch 대신 `Map<String, Handler>`를 주입하면 키가 빈 이름인 맵이 만들어진다. 비즈니스 키가 필요하면 `@PostConstruct`에서 재구성한다.
- Java 8 default method를 활용한 자기 등록(observer/registry) 패턴: 인터페이스의 default 메서드에 `@Autowired`를 붙이면 setter 주입처럼 동작해 각 빈이 중앙 레지스트리에 스스로 등록한다.
- 함정: 같은 메서드에 `@PostConstruct`를 붙이면 안 된다. Jakarta 명세상 파라미터가 있는 메서드에는 쓸 수 없고, `@Autowired`만으로 충분하다.

### 퍼즐 4: prototype 빈과 @PreDestroy [42:25]
- `@PostConstruct`는 singleton(T-3000)과 prototype(T-800) 모두에서 호출되지만, `@PreDestroy`는 singleton에서만 호출된다.
- 이유: Spring이 prototype 빈의 참조를 보관하지 않으므로 컨텍스트를 닫을 때 그 빈을 찾을 수 없다.

### 퍼즐 5: 트랜잭션 프록시와 self-invocation [44:31]
- 기동 타임라인의 마지막은 BeanPostProcessor다. init 메서드 전후의 두 메서드가 각각 주입과 프록시 생성을 담당한다.
- `@Service`와 `@Transactional(timeout)`을 합친 커스텀 메타 애너테이션이 붙은 클래스에서 `saveAll()`이 `REQUIRES_NEW`가 붙은 `save()`를 내부 호출하는 경우: 잘못된 레코드 하나 때문에 아무것도 저장되지 않는다.
- 외부 호출만 프록시와 invocation handler를 거쳐 트랜잭션을 연다. 같은 객체 안의 메서드 호출은 프록시를 우회하므로 `REQUIRES_NEW`가 무시된다. 시간이 부족해 디버거 시연은 여기서 끝났다.

## 인상적인 포인트
- Borisov는 JetBrains DevRel이 필요한 이유를 발표 준비 때마다 디버거 기능이 개선되기 때문이라고 농담했다.
- 퍼즐마다 청중 다수가 맞힌 "교과서 정답"이 실제 실행 결과와 달랐다. 커스텀 EnvironmentPostProcessor나 레거시 XML의 primary 빈처럼 보이지 않는 설정을 디버거가 한 번의 클릭으로 찾아냈다.
- 빈 이름 규칙의 함정: `AITerminatorValidator`처럼 대문자로 시작하는 약어가 있으면 빈 이름이 decapitalize되지 않는다.
- prototype 빈의 `@PreDestroy`가 호출되지 않는 이유를 Terminator의 "I cannot self-terminate"에 빗대었지만, 실제 이유는 Spring이 참조를 보관하지 않기 때문이라고 설명했다.

## 실무 적용 포인트
- "이 값과 빈이 어디서 왔지?"가 궁금하면 IntelliJ IDEA Spring Debugger로 디버그 실행해 property source별 값, 덮어쓴 위치, bean definition의 출처와 유형을 확인한다.
- 동일 타입 빈이 여러 개일 때 `List`나 `Map` 주입은 Spring이 수집한 빈으로 채워진다. 직접 만든 컬렉션 빈을 쓰려면 `@Qualifier`를 명시한다.
- prototype 빈에 정리 로직이 필요하면 `@PreDestroy`에 의존하지 말고 직접 수명을 관리한다.
- 같은 클래스 안에서 `@Transactional(propagation = REQUIRES_NEW)` 메서드를 호출하면 프록시를 우회한다는 점을 기억하고, 별도 빈으로 분리하거나 프록시를 거쳐 호출한다.
