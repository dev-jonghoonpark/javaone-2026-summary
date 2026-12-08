---
index: 50
id: ucJTPda_zx0
title: "How Netflix Uses Java - 2026 Edition"
title_ko: "Netflix는 Java를 어떻게 쓰는가 - 2026년판"
speakers: ["Paul Bakker (Netflix)"]
type: talk
category: case-study
tags: ["Netflix", "Spring Boot", "DGS", "GraphQL", "Generational ZGC", "Virtual Threads", "Spring AI", "Claude Code"]
tldr: "3,000~4,000개 Java 서비스를 Spring Boot 기반 paved road로 운영하는 Netflix가 Claude Code 헤드리스 배치를 이용한 Spring Boot 4 마이그레이션, Generational ZGC 기본 적용으로 얻은 오류율 감소, JDK 25 이후 virtual threads 재도입과 context propagation 문제, Spring AI 기반 agentic workflow를 공유한다."
---

## 개요

Paul Bakker는 Netflix Java Platform 팀에서 9년째 일하고 있으며, Netflix가 오픈소스로 공개한 GraphQL 프레임워크 DGS의 저자다. 『Java 9 Modularity』(Sander Mak 공저), 『Building Modular Cloud Apps with OSGi』도 썼다. 매년 같은 제목으로 하는 발표지만 Java도, Netflix도 계속 바뀌기 때문에 내용은 해마다 다르다. 1년 전 JavaOne 키노트에서 그가 "Netflix는 전부 Java로 만든다"고 말한 장면이 X(트위터)에서 100만 뷰를 넘기며 "왜 Rust가 아니냐" 같은 반응을 잔뜩 불러왔는데, 이번 발표는 그 말이 실제로 어디까지 사실인지, 그리고 왜 Java인지를 구체적으로 보여주는 자리다.

구성은 다섯 갈래다. Netflix 아키텍처에서 Java가 쓰이는 위치, 표준 개발 플랫폼인 Spring Boot Netflix, 수천 개 서비스의 버전 마이그레이션 전략(이번에는 Claude Code 배치 포함), JDK 신기능 도입(Generational ZGC, virtual threads, structured concurrency), 마지막으로 Java 서비스 안에 GenAI를 넣는 agentic workflow다.

결론은 이렇다. 백엔드는 사실상 전부 JVM 위에서 돌고, 외부 생태계를 따라가는 비용은 피할 수 없으니 플랫폼 팀이 도구로 흡수한다. JDK 업그레이드는 GC 개선 같은 공짜 이득을 주며, GenAI 활용에서도 이제 Java가 Python에 밀리지 않는다.

## Netflix 아키텍처: 어디에 Java가 쓰이나 [02:37]

Netflix에는 성격이 전혀 다른 두 종류의 애플리케이션이 있다.

![Netflix streaming과 사내 엔터프라이즈/스튜디오 앱의 특성 비교](../slides/50_ucJTPda_zx0/03m05s.jpg)

| Netflix streaming | 사내 엔터프라이즈/스튜디오 앱 |
|---|---|
| High RPS | Low RPS |
| Multi Region | Single region |
| 백엔드 서비스로의 큰 fan-out | Relational data stores |
| 실패 시 retry | 실패를 허용하지 않음 |
| Non-relational data stores | |

스트리밍 쪽은 전 세계 수백만 사용자의 요청을 받고, 지연을 줄이고 장애 시 failover하기 위해 멀티 리전으로 운영된다. 이 특성이 마이크로서비스 생태계의 설계를 결정한다. 반대편에는 UI와 데이터 사이에 백엔드가 있는 전형적인 엔터프라이즈 앱이 아주 많다. 사용자와 요청 수가 적어 단일 리전과 관계형 DB로 충분하다. 기술적으로는 "조금 지루한" 앱이지만, Netflix는 세계 최대급 영화 스튜디오이기도 해서 제작 과정을 지원하는 소프트웨어가 매우 많고 비즈니스상 중요도도 높다.

흥미로운 점은 두 유형의 아키텍처가 똑같다는 것이다.

![Netflix 전체 아키텍처: Federated GraphQL 게이트웨이, DGS, 백엔드 서비스, Open Connect](../slides/50_ucJTPda_zx0/07m45s.jpg)

- TV, 휴대폰, 노트북의 Netflix 앱이 홈 화면을 탐색할 때마다 federated GraphQL 게이트웨이로 하나의 큰 GraphQL 쿼리를 보낸다.
- 게이트웨이는 federation 스펙에 따라 쿼리의 각 부분을 어느 마이크로서비스가 처리할지 판단하고, 여러 GraphQL 서비스로 1차 fan-out을 한다. Netflix는 이 서비스들을 DGS(Domain Graph Service)라고 부르는데, 실체는 GraphQL을 처리하는 Java 마이크로서비스다.
- 스트리밍 쪽에서는 DGS가 다시 아주 구체적인 역할을 맡은 백엔드 서비스들(예: Top 10 서비스)로 fan-out한다.
- 백엔드 서비스는 Spring Boot에 보통 gRPC API를 갖고, DGS도 Spring Boot이며, federated gateway 자체도 Spring Boot다. 다이어그램에는 캐시(EVCache)와 Cassandra 같은 저장소도 보인다.

여기까지가 다음 볼 작품을 고르는 "discovery" 경로다. 재생 버튼을 누르면 완전히 다른 코드 경로인 Open Connect로 넘어간다. Netflix는 인터넷 사업자 랙에 물리 하드웨어를 두고 거기서 영상 비트를 보낸다. 사용자 집 가까운 곳에서 전송되니 지연이 줄고, ISP는 대역폭 비용을, Netflix도 대역폭 비용을 아낀다. 이 장비는 Linux 기반 스택과 커스텀 하드웨어로 이뤄져 있지만 관리 소프트웨어는 Java와 Spring Boot다. 그밖에 인코딩 파이프라인, Spark 같은 stream processing, Java로 만든 여러 데이터 스토어도 있다. 이들은 Spring Boot는 아니어도 모두 JVM에서 돈다.

## 왜 Java인가 [08:03]

"왜 Rust가 아니냐"는 질문에 대한 답은 트레이드오프다. Bakker는 Java가 런타임 성능, 개발 생산성, 유지보수성 사이에서 가장 좋은 균형점이라고 본다.

- **Python**: 시작이 쉽고 빌드 도구도 거의 필요 없어 생산성은 좋다. 대신 런타임 성능이 떨어지고, 타입이 없어 유지보수성도 불리하다.
- **C/C++/Rust**: 빠르지만 Java보다 반드시 빠른 것도 아니다. 직전 세션(GC·메모리 관리 발표)을 들었다면 Java가 C/C++보다 빠를 수도 있는 이유를 알 것이라고 덧붙였다. 성능은 비슷한데 생산성과 유지보수성은 Java가 훨씬 낫다.

그렇다고 모든 것이 Java는 아니다.

- TV 앱은 TV에서 돌 수 있는 고도로 최적화된 JavaScript, Android는 "Java 같지만 Java는 아닌" Android, iOS는 그 플랫폼에 맞는 언어를 쓴다. UI는 기기에 맞는 언어를 고른다.
- 아주 저수준의 플랫폼 구성 요소 일부는 Kubernetes 등 주변 생태계와 맞추기 위해 Go로 작성한다. 비중은 매우 작다.
- 데이터 사이언스와 머신러닝은 Python이다. 그쪽은 트레이드오프가 다르고 Python이 좋은 선택이다.
- 백엔드와 마이크로서비스는 전부 Java다. 정확히는 JVM이라는 의미이고 Kotlin도 꽤 쓰지만 상호운용성이 좋아 같은 범주로 본다. 대부분은 Java 언어로 작성된다.

## Spring Boot Netflix: 표준 개발 플랫폼 [11:31]

Netflix에서는 "paved road"라는 말을 많이 쓴다. 표준 도구, 프레임워크, 라이브러리를 정해두고 개발자가 Netflix 생태계(서비스 연동, 보안 등)에 바로 붙을 수 있게 하는 것이다. 팀이 많으니 플랫폼 관점에서 변경을 롤아웃하기도 쉬워진다. 세는 방법에 따라 3,000~4,000개인 Java 애플리케이션이 모두 Spring Boot로 표준화되어 있다. 오픈소스 Spring Boot 최신 버전에 최대한 가깝게 붙어 있고, 그 위에 Netflix 생태계와 통합하는 모듈들을 얹는다.

![Spring Boot Netflix 구성: Spring Boot 4.0 / Spring Framework 7.0 위에 BOM과 feature starter들](../slides/50_ucJTPda_zx0/13m20s.jpg)

슬라이드의 구성은 아래부터 Spring Boot 4.0 / Spring Framework 7.0, 그 위에 Dependency Management(BOM), 다시 그 위에 Caching, AWS, Zookeeper, Spring AI, gRPC, IPC clients, Web server, Test Slices, Observability, Discovery, Security, Configuration 같은 모듈이 Feature Starters로 묶여 있다.

- **보안**: Netflix 자체 인증·인가 시스템이 있고, Spring Security 기반으로 별도 설정 없이 연동된다.
- **동적 설정**: 개발자는 평범한 Spring properties를 쓰지만 뒤에는 복잡한 동적 설정 시스템이 붙어 있다.
- **IPC**: gRPC 지원이 내장되어 있고, observability와 보안을 처리하는 HTTP 클라이언트 등 다른 IPC 클라이언트도 제공한다.
- **Observability**: 시장에 Netflix 규모를 감당할 제품이 없어 분산 로깅, 트레이싱, 메트릭을 모두 사내에서 만들었다. Java 스택이 이와 통합되어야 하고, 이것도 Spring Boot Netflix가 기본 제공한다.

구현 방식도 Spring Boot 자체와 같다.

- AutoConfiguration으로 추가 bean을 제공하거나 오픈소스 기본 bean을 Netflix 동작으로 override한다.
- 기본 설정은 EnvironmentPostProcessor로 넣는다.
- `@GrpcSpringClient` 같은 복잡한 기능에만 BeanFactoryProcessor를 조금 쓴다.
- 모든 통합은 feature starter 형태다. 필요한 모듈은 빌드 파일에 의존성 하나를 추가하면 된다.
- 제공하는 모든 컴포넌트에 test slice도 함께 제공한다.

그래서 개발자 입장에서는 다른 사람들이 쓰는 Spring Boot와 똑같아 보이고, 추가 기능은 모두 기본으로 따라온다.

## Spring Boot로 테스트하기 [15:42]

Netflix 테스트의 대부분은 `@SpringBootTest`다. `@JdbcTest`, `@DataJpaTest`, `@WebMvcTest` 같은 Spring의 특화 어노테이션은 한 레이어에만 집중하게 만든다. Netflix는 보통 GraphQL 레이어에서 DB까지 모든 레이어를 관통하되 서비스의 기능 하나에만 집중하는 테스트를 원하고, 이런 테스트는 범용 `@SpringBootTest`로만 쓸 수 있다.

문제는 그대로 쓰면 테스트마다 애플리케이션 전체가 부팅되어 매우 느려진다는 점이다. 그래서 테스트할 클래스만 `classes`로 명시해 그 컴포넌트만 부트스트랩하고, `@EnableDgsTest`, `@EnableSsoTest` 같은 test slice로 필요한 프레임워크 일부만 띄운다. 실제 동작을 검증할 만큼 강력하면서도 빠른 테스트가 된다.

```java
@SpringBootTest(classes = {IncidentsDatafetcher.class, JooqRepository.class})
@EnableDgsTest
@EnableJooqTest
@EnableSsoTest
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class IncidentsDatafetcherTest {

    @Autowired
    DgsQueryExecutor queryExecutor;
    ...
```

슬라이드 요점은 다음과 같다.

- 대부분의 테스트는 `@SpringBootTest`
- test slice로 전체 컨텍스트를 띄우지 않음
- DB, AWS 리소스 등은 Testcontainers 사용
- 보통 GraphQL datafetcher부터 DB까지 테스트

더 자세한 내용은 2년 전 SpringOne 발표 "Learnings from Netflix to Effective Testing with Spring Boot"(https://youtu.be/2bTAb-2vhBk)에 있다.

## Spring Boot 버전 업그레이드: 2에서 3으로 [17:40]

오픈소스 프레임워크 위에 서비스를 만들면 메이저 버전이 바뀔 때마다 수천 개 서비스를 옮겨야 한다. 처음 크게 부딪힌 것이 Spring Boot 2에서 3으로 가는 업그레이드였고, 가장 큰 변화는 servlet, JPA 등 스펙의 패키지가 `javax`에서 `jakarta`로 바뀐 것이었다.

애플리케이션 코드만 보면 `javax`를 `jakarta`로 찾아 바꾸면 끝이다. 하지만 라이브러리가 끼면 문제가 된다. `javax.servlet`을 쓰는 라이브러리를 Spring Boot 3과도, 아직 업그레이드하지 않은 Spring Boot 2 앱과도 호환되게 만들 방법이 없다. 애플리케이션은 라이브러리가 업그레이드되기를 기다리고, 라이브러리는 모든 애플리케이션이 업그레이드되기를 기다리는 닭과 달걀 문제다.

Netflix의 해법은 **artifact resolution 시점에 바이트코드를 조작하는 Gradle transform**이었다. 라이브러리를 내려받을 때 바이트코드를 다시 써서 `javax` 대신 `jakarta` 네임스페이스를 쓰게 만든다. 이번 변경은 구현은 그대로이고 패키지 이름만 바뀌었기 때문에 안전하게 바꿔치기할 수 있었다. 다른 메이저 변경에는 통하지 않는 방법이다. 이 플러그인은 오픈소스로 공개되어 있어 아직 Spring Boot 2에 묶여 있다면 써볼 수 있다.

- Gradle transform: https://github.com/nebula-plugins/gradle-jakartaee-migration-plugin
- 코드 변경(API 변경 등): OpenRewrite
- 빌드 파일·의존성 변경: Gradle Lint

이 조합으로 업그레이드 작업 대부분을 자동화했다. "대부분"인 이유는 도구를 실행하고 도구가 잡지 못하는 corner case를 처리할 사람이 여전히 필요했기 때문이다. 약 2년에 걸쳐 진행해 이제 전부 Spring Boot 3으로 옮겼고, 마침 Spring Boot 4를 걱정할 때가 됐다.

## Spring Boot 3에서 4로: Claude Code 헤드리스 배치 [20:59]

조직이 크면 Java 버전, Spring Boot 버전, 의존하는 모든 라이브러리를 계속 쫓아가야 한다. Spring Boot 4 마이그레이션은 전부 Claude Code로 진행하기로 했다.

![Spring Boot 3 -> 4 업그레이드 전략](../slides/50_ucJTPda_zx0/21m20s.jpg)

- 모든 개발자에게 "Claude Code를 돌려서 직접 업그레이드하라"고 하면 많은 사람의 시간을 낭비한다. 그래서 Claude Code를 **헤드리스 배치 작업**으로 돌려 플랫폼 팀이 전사 애플리케이션을 직접 업그레이드한다.
- Claude Code 위에 **워크플로 엔진**을 만들었다. 업그레이드의 각 단계가 별도 프롬프트이고 별도 서브 에이전트에서 실행된다. 작은 변경이 각자의 컨텍스트에서 일어나고, 이를 이어 붙이면 완전히 마이그레이션된 Spring Boot 앱이 나온다.
- **체크포인팅**: 중간에 실패하면 프로젝트의 Git 상태와 함께 Claude가 거친 대화 이력 전체를 남긴다. 사람이 실패한 프로젝트를 열면 Claude와 소스 코드가 실패 시점에 어떤 상태였는지 정확히 볼 수 있고, 놓친 corner case를 분석할 수 있다.
- 슬라이드에 따르면 이번 업그레이드에서 가장 큰 변화는 Spring Boot의 autoconfiguration 재구성이다.

막 롤아웃을 시작한 단계라 아직 성공 사례라고 말하기는 이르고, "내년쯤"이라고 했다. 다만 전망은 밝아서, 잘 되면 라이브러리, 프레임워크, JDK 버전 등 모든 큰 업그레이드에 이 방식을 쓸 계획이다. 플랫폼 팀이 마이크로서비스 생태계 전체에 변경을 밀어 넣을 수 있는 유연성이 크게 늘어나기 때문이다.

## 애초에 왜 업그레이드하는가 [23:38]

Spring Boot 2에서도 잘 돌아갔는데 왜 계속 버전을 쫓을까. 농담 삼아 "적어도 우리 팀을 바쁘게 해준다"고 한 뒤 진짜 이유를 설명했다.

![Why upgrade at all?](../slides/50_ucJTPda_zx0/25m10s.jpg)

새 Spring Boot 버전에 당장 탐나는 기능이 없을 수도 있다. 하지만 주변 라이브러리도 계속 바뀐다. 뒤처져 있다 보면 어느 날 새 JPA, 새 Jackson, Spring AI의 새 기능을 쓰고 싶은데 지금 Spring Boot 버전과 호환되지 않아 못 쓰는 상황이 온다. 그러면 혁신하고 빠르게 움직일 능력을 잃는다.

그래서 경험칙은 다음과 같다.

- 변경이 **외부**(신경 쓰는 오픈소스 라이브러리·프레임워크)에서 오면 결국 피할 수 없다. 숨길 수 없으니 반창고는 빨리 떼는 편이 낫다.
- Spring Boot 2에서 4, 5, 6으로 한 번에 건너뛰는 것은 한 버전씩 올리는 것보다 훨씬 어렵다. 일찍 하는 대신 자주 해야 한다.
- 대신 고통을 최소화할 수 있는 일은 다 한다. 플랫폼 팀의 목표는 다른 팀이 새 버전을 최대한 고통 없이 받아들이게 하는 것이고, 그래서 개별 개발자의 개입 없이 롤아웃할 수 있는 업그레이드 도구를 만든다.

## DGS와 GraphQL, gRPC, 그리고 REST [26:23]

![DGS - GraphQL: GraphQL, gRPC, REST의 역할 구분](../slides/50_ucJTPda_zx0/26m20s.jpg)

Netflix API의 대부분은 DGS 프레임워크로 만든 GraphQL이다.

- **GraphQL**: 스키마가 있어 프론트엔드와 백엔드 개발자의 협업이 쉬워진다. 스키마는 어떤 데이터가 있는지만 정의하고, 각 클라이언트는 필요한 데이터만 골라 질의한다. GraphQL Federation 덕분에 모든 데이터를 담은 거대한 스키마 하나를 두면서도, 실제 구현은 스키마의 작은 부분씩을 맡는 마이크로서비스들로 나뉜다. GraphQL에서는 "메서드가 아니라 데이터로 생각"한다. 다른 서비스의 메서드를 호출하는 것이 아니라 그 서비스가 제공하는 데이터를 다룬다.
- **gRPC**: 서버 간 통신에서는 유연한 데이터 모양보다 최고 성능이 중요하다. 매번 거의 같은 것을 원하기 때문이다. 여기서는 매우 효율적인 프로토콜인 gRPC를 쓰고 "데이터가 아니라 메서드로 생각"한다.
- **REST**: 거의 모든 경우 GraphQL이나 gRPC가 더 낫기 때문에 사실상 필요 없어졌다. 데이터를 빨리 노출해야 하는 아주 단순한 경우라면 써도 되지만, 오래 유지할 제대로 된 API에는 쓰지 않는다. 슬라이드에는 "REST IN PEACE" 묘비 그림이 붙어 있다.

DGS 프레임워크에서는 GraphQL 스키마를 두고 data fetcher를 어노테이션으로 구현한다. Spring Boot의 일반적인 프로그래밍 방식과 잘 맞는다. 테스트 프레임워크에서는 DGS 프레임워크만 띄워 프로덕션과 똑같은 프레임워크 스택으로 GraphQL 쿼리를 실행할 수 있다. 스프링 애플리케이션 전체를 띄우지 않으니 테스트 하나가 1초 안팎이면 끝난다.

## JDK: 업그레이드만으로 얻은 것 [29:33]

![모든 서비스가 JDK 17 이상, JDK 8에서 17로 가며 GC CPU 20% 감소](../slides/50_ucJTPda_zx0/29m45s.jpg)

오래된 이야기부터 시작했다. Java 8에서 17로 옮기면서 G1 GC가 크게 좋아져 GC에 쓰는 CPU가 20% 줄었다. 튜닝도, 추가 작업도 필요 없었다. 지금은 Java 8을 완전히 벗어나 최소 17, 대부분 21이나 25를 쓴다.

## Generational ZGC를 기본값으로 [30:05]

![Generational ZGC: The new default](../slides/50_ucJTPda_zx0/30m05s.jpg)

JDK 21이 나왔을 때 Generational ZGC를 실험하기 시작했다. 처음 예상은 일부 특정 워크로드에만 좋을 것이라는 쪽이었다. ZGC는 CPU를 더 써서 GC pause를 줄이는 GC이고, pause가 줄어드는 것은 좋지만 CPU가 늘어나는 것은 나쁘다. 대부분의 서비스에서는 이 트레이드오프가 맞지 않을 거라 봤지만 일단 시도했다. 결과는 거의 모든 워크로드에서 좋았고, 그래서 기본값이 됐다.

이유는 G1의 stop-the-world pause였다.

- Netflix 머신은 메모리가 크다. 메모리가 크면 G1의 stop-the-world GC가 꽤 오래 걸리고, 약 1.5초짜리 pause가 자주 발생했다.
- Netflix 앱의 낮은 지연을 지키기 위해 모든 RPC 호출에 매우 공격적인 타임아웃을 건다. 그래서 1초만 멈춰도 그 서비스로 가는 요청이 전부 타임아웃으로 실패한다.
- 실패한 요청은 retry되어 클러스터의 다른 노드에 부하를 더한다. 사용자는 공격적인 타임아웃과 retry 덕분에 눈치채지 못하지만, 내부적으로는 끝내지도 못하고 버려지는 요청 처리에 많은 사이클을 낭비한다.

ZGC로 바꾸자 pause가 사라졌고, 그에 따라 IPC 클라이언트 오류도 크게 줄었다. 발표에서는 최대 GC pause 그래프를 보여줬다. G1 시절에는 1초 이상, 가끔 2초까지 치솟는 이벤트가 잦았는데 ZGC로 바꾼 시점부터 그래프가 0으로 떨어졌다. ZGC는 원래 stop-the-world pause가 없게 설계된 GC이니 놀랄 일은 아니다. 다만 그 대가로 GC에 CPU를 더 쓰므로 여기까지만 보면 "꼭 더 낫다"고 할 수는 없다.

결정적인 것은 IPC 오류율 그래프였다. 같은 시점에 IPC 오류율도 크게 떨어졌다. IPC 오류는 다른 이유로도 생기니 0이 되지는 않았다.

![More predictable GC -> lower error rates: 위는 Max GC pause, 아래는 엔드포인트별 IPC 오류. 빨간 상자가 ZGC 전환 이후 구간](../slides/50_ucJTPda_zx0/33m30s.jpg)

이것이 중요한 이유는 다음과 같다.

- 클라이언트 오류가 줄면 retry가 줄고, 클러스터 부하가 줄어든다.
- retry로 인한 추가 지연이 없어져 호출하는 쪽의 지연도 낮아진다.
- 서비스를 조금 더 "뜨겁게" 돌릴 수 있다. 부하가 튀지 않고 편하게 쓸 수 있는 CPU 상한이 올라간다.

결국 서비스를 더 빠르게 돌릴 수 있게 됐다는 뜻이고, 그래서 Generational ZGC를 기본으로 채택했다. 배치 작업처럼 성격이 다른 워크로드에 대한 질문은 발표 중간에 답했다. 아래 Q&A에 정리했다.

## Virtual threads 재도입 [34:39]

Bakker는 virtual threads를 최근 몇 년간 JDK에 추가된 가장 흥미로운 기능 중 하나로 꼽는다. 하지만 JDK 21에서는 출발이 좋지 않았다. `synchronized` 등으로 인한 thread pinning이 남아 있어 서비스에서 데드락이 발생했다. 일부 용도에는 안전했지만 Netflix에는 안전하지 않아 virtual threads 사용 대부분을 롤백했다.

pinning 문제는 JDK 25에서 해결되었고, 그래서 다시 롤아웃하고 있다. 최근에 재개해서 "이만큼 빨라졌다" 같은 데이터는 아직 없다.

먼저 적용하는 곳은 프레임워크다.

- Spring의 Tomcat 커넥터
- Spring에서 기본 제공하는 스레드 풀 (슬라이드 표기는 `@DefaultExecutor` thread "pool")
- 사용자 코드의 스레드 풀 교체
- DGS data fetcher

모두 프레임워크 안에서 일어나는 일이라 개발자는 코드를 바꾸지 않고 이점을 얻는다. 같은 슬라이드에는 "Experimental Structured Concurrency support (still in preview) — Needs context propagation!"이라는 항목이 이어지는데, 다음 섹션의 내용이다.

## Structured concurrency와 ThreadLocal 문제 [35:38]

다음 단계는 애플리케이션 코드에서 직접 virtual threads를 쓰는 것이고, 그러려면 structured concurrency가 필요하다. 이것 없이는 프로그램 차원에서 virtual threads를 깔끔하게 활용할 방법이 마땅치 않다. structured concurrency는 아직 preview지만 6번째 preview까지 왔으니 꽤 안전하게 쓸 만하다고 봤다.

문제는 전형적인 structured concurrency 예제 코드가 "멀쩡해 보이지만 실제로는 깨져 있다"는 점이다. 슬라이드 예제는 두 하위 작업에서 각각 `restClient`로 echo 엔드포인트를 호출하고 결과를 합친다.

```java
try (var scope = StructuredTaskScope.open()) {
    var task1 = scope.fork(() -> restClient
            .get()
            .uri("/rest/echo?message={message}", "Hello")
            .retrieve()
            .body(String.class));

    var task2 = scope.fork(() -> restClient
            .get()
            .uri("/rest/echo?message={message}", "World")
            .retrieve()
            .body(String.class));

    scope.join();
    return "This is your message: %s %s".formatted(task1.get(), task2.get());
}
```

- `StructuredTaskScope.open()`으로 scope를 만들고 `scope.fork()`를 호출하면 새 virtual thread가 생긴다. 여기까지는 좋다.
- 하지만 새 스레드다. Spring, Spring Security, Micrometer 등 대부분의 프레임워크는 컨텍스트를 ThreadLocal에 저장하고, ThreadLocal은 새 스레드로 자동 복사되지 않는다.
- 그래서 fork 안에서 하는 REST 클라이언트 호출이 보안 컨텍스트가 없어 실패한다. 트레이싱 컨텍스트도 없으니 원인을 디버깅하기도 어렵다.

슬라이드("Context Propagation")는 문제를 세 줄로 정리한다.

- Micrometer Context, Spring Web, Spring Security, 그리고 사내 라이브러리가 ThreadLocal을 쓴다
- structured concurrency는 새 (virtual) 스레드를 fork하므로 컨텍스트를 전파해야 한다
- ScopedValues는 현재 프레임워크들과 통합되지 않는다

이것은 virtual threads 고유의 문제가 아니라 context propagation이라는 오래된 문제다. 다만 이 코드에서는 거의 보이지 않는다는 점이 위험하다. 문제는 `open()`이 아무 처리 없이 새 스레드를 만든다는 데 있다.

이상적인 답은 scoped values다. 기술적으로는 아주 깔끔하지만, 기존 ThreadLocal 기반에서 옮겨 갈 다리가 없다. 기존 프레임워크와 라이브러리가 그대로 동작하게 해주는 브리지가 없으니 채택이 어렵고, 스택 깊은 곳을 대거 고치지 않고 scoped values를 도입할 방법은 Bakker도 아직 모른다고 했다.

대신 쓸 만한 우회책이 있다. `StructuredTaskScope.open()`에 아무 인자도 주지 않으면 앞의 문제가 생기지만, **thread factory를 넘길 수 있다.** 그 thread factory 안에서 Micrometer context propagation 같은 기존 라이브러리를 몇 번 호출해 ThreadLocal을 복사하면 새 virtual thread도 컨텍스트를 갖게 된다. scoped values만큼 효율적이지는 않지만 동작하고, 기존 라이브러리와 프레임워크를 버리지 않고 structured concurrency를 도입할 수 있다.

슬라이드의 구현은 다음과 같다. `ContextSnapshotFactory`로 현재 스레드의 컨텍스트를 모두 캡처해 `Runnable`을 감싼 뒤, 그것으로 virtual thread를 만든다. 그리고 scope를 열 때 configuration에 이 thread factory를 지정한다.

```java
public class ContextAwareThreadFactory implements ThreadFactory {

    private final ContextSnapshotFactory contextSnapshotFactory;

    public ContextAwareThreadFactory(ContextSnapshotFactory contextSnapshotFactory) {
        this.contextSnapshotFactory = contextSnapshotFactory;
    }

    @Override
    public Thread newThread(Runnable r) {
        var contextSnapshot = contextSnapshotFactory.captureAll();
        var wrapped = contextSnapshot.wrap(r);
        return Thread.ofVirtual().unstarted(wrapped);
    }
}
```

```java
var joiner = StructuredTaskScope.Joiner.<String>allSuccessfulOrThrow();

try (var scope = StructuredTaskScope.open(joiner, configuration -> {
    configuration.withThreadFactory(contextAwareThreadFactory);
    return configuration;
})) {
```

## Project Leyden(AOT) [39:49]

![Leyden 관련 동료 세션 안내: 시작 시간 8s -> 1s](../slides/50_ucJTPda_zx0/39m55s.jpg)

Netflix가 크게 기대하는 JDK 기능이 하나 더 있다. AOT를 다루는 Project Leyden이다. 다음 날 동료 Martin Chalupa와 Ian Brown이 "Draw the Rest of the Owl: Leyden in Production and the Infrastructure Needed to Get It There"(Core Java, Expert) 세션에서 Netflix의 Leyden 도입 과정과 이를 위해 만든 인프라를 다룬다며 상세 내용은 넘겼다. 슬라이드 그림에는 "Startup Time 8s → 1s"라는 문구가 있다.

## Java 서비스에 agentic workflow 넣기 [40:52]

완전히 새로 시작한 영역이 agentic workflow, 즉 Java 서비스에 LLM과 GenAI를 넣는 일이다. 코드 작성을 돕는 도구 도입도 하고 있지만 그것은 Java와 무관하다. 여기서 말하는 것은 마이크로서비스에 GenAI를 넣어 특정 작업을 더 똑똑하고 효율적으로 만드는 일이다.

개념은 Anthropic의 "Building effective agents" 글(https://www.anthropic.com/engineering/building-effective-agents)에서 가져왔다. agentic workflow에서는 개발자가 워크플로를 통제한다. 각 단계를 개발자가 정하고, GenAI가 필요한 부분에만 LLM을 쓴다. 통제력과 결정성을 유지하면서 AI를 더하는 방식이다.

![Chat Completion, Agentic Workflow, Agent의 스펙트럼](../slides/50_ucJTPda_zx0/42m30s.jpg)

슬라이드는 왼쪽 "More control, more transparency"부터 오른쪽 "More agentic, more black box"까지 세 유형을 나열한다.

1. **Chat Completion**: 가장 단순한 경우다. 기존 Spring 앱에 LLM 호출 하나를 추가한다. GraphQL/gRPC API와 DB는 그대로이고, 특정 기능에서 LLM을 불러 요약 같은 것을 만든다. 다이어그램 흐름은 API → 관련 데이터 로드 → (LLM으로) 리포트 생성 → DB 저장이다.
2. **Agentic Workflow**: 여러 LLM 호출을 더 복잡한 워크플로로 엮는다. 라우팅에 LLM을 쓸 수도 있다. 예를 들어 사용자의 자연어 입력을 LLM으로 분류해 질문 유형별로 다른 코드 경로로 보낸다. LLM을 체이닝하거나, 작업의 여러 부분에 병렬로 돌리기도 한다. 다이어그램에는 Routing → Prompt A/Prompt B를 쓰는 LLM, 결과 처리, Tool call → MCP, 결과 저장이 그려져 있다. 중요한 것은 전체 워크플로와 agentic loop를 여전히 개발자가 통제한다는 점이다. 또 채팅 인터페이스일 필요가 없다. 대개 GraphQL API를 가진 서비스이고, 다른 시스템이 트리거하거나 배치 작업으로 돈다.
3. **Agent**: Claude Code나 Codex 같은 블랙박스다. 에이전트에게 말을 걸면 에이전트가 무엇을 어떤 순서로 할지 스스로 정하고 필요하면 사용자에게 되묻는다. 개발자는 MCP, skills, 파일 시스템 같은 것을 쥐여줄 뿐이고 어떤 단계를 밟을지는 에이전트가 통제한다.

앞의 두 유형, 특히 agentic workflow는 Java 서비스로 만들고 Spring AI를 쓴다. Spring AI는 agentic workflow를 만드는 데 필요한 스택 전체를 제공하며(슬라이드 "Building Agentic Workflows" 기준: 워크플로를 조율하는 코드, LLM 연동, tool call, MCP, memory, tests/evals), Netflix는 이런 서비스를 꽤 많이 만들기 시작했다.

### 사례: Spring 앱 시작 성능 분석 서비스 [45:03]

사내 개발자를 위한 서비스 하나를 맛보기로 소개했다. Spring 코드베이스가 복잡해지면 초기화에 오래 걸리는 라이브러리가 끼어들기 마련이고, 그러면 테스트를 돌리거나 개발 중 애플리케이션을 띄울 때마다 기다려야 한다.

- 몇 년 전 만든 원래 서비스는 "이 Spring bean이 시작할 때 몇 초 걸린다"는 프로파일링 데이터를 보여줬다.
- 유용했지만 실행 가능한 정보는 아니었다. 목록에 나오는 bean은 내가 소유하지 않은 라이브러리에서 온 경우가 많아, 그 라이브러리 소스를 찾아 읽고 문제 지점을 찾은 뒤 개선할 수 있는지까지 고민해야 했다.
- 여기에 agentic workflow를 추가했다. 이제 같은 UI에서 "특정 Spring bean들에 심각한 문제가 있다. 초기화가 오래 걸리고 데이터를 로딩하는 것 같다"는 요약을 보여주고, 클릭해 들어가면 "이 라이브러리의 이 클래스가 원인이니 비동기로 처리하는 것을 고려하라" 같은 구체적인 권고가 나온다.
- 서비스 이름은 SBN(Spring Boot Netflix) Dev Metrics다. 화면에는 애플리케이션별 "Application Startup" 기록 목록 위에 AI가 만든 Summary가 있고, "Startup Analysis Report"를 열면 "Top Recurring Bean Bottlenecks (Application Starts)" 아래에 문제 bean별로 라이브러리, 카테고리, 전형적 소요 시간(typical duration), 등장 빈도, 그리고 "What it does" 원인 설명이 나열된다. 예시 화면의 1위는 생성자에서 동기적으로 구독을 시작하고 메타데이터 전체를 메모리에 캐시하는 `evoMetadataCachedClient`(12~58초, 이상치 197초), 2위는 생성자에서 `.buildAsync().join()`으로 호출 스레드를 막고 Hollow 데이터셋 전체를 내려받는 asset arrival dates 클라이언트 bean(13~88초, 이상치 465초)이다.

![SBN Dev Metrics의 Startup Analysis Report 화면](../slides/50_ucJTPda_zx0/47m00s.jpg)

- 구현은 앞 슬라이드의 agentic workflow 그대로다. DB에 이미 있는 프로파일링 데이터를 LLM에 넘겨 분석하게 하고, 해당 라이브러리의 소스 코드를 찾아 다시 LLM으로 분석한 뒤 결과를 엮는다. 기존 Spring 스택과 Spring AI가 있으니 어렵지 않았다.
- 앞으로는 에이전트가 그 코드를 직접 고치는 단계까지 갈 수도 있다.

## GenAI에서 Java vs Python [48:05]

2년쯤 전에는 GenAI 작업에서 Python이 훨씬 앞서 있었다. 언어 때문이 아니라 라이브러리 때문이었다. 지금은 Java가 완전히 따라잡았고, Spring AI나 LangChain(LangChain4j) 같은 프레임워크는 Python 생태계와 같거나 더 낫다.

여기서 말하는 것은 모델 학습이 아니라 기존 모델을 서비스에 활용하는 일이다. 라이브러리 측면이 동등해졌다면 질문은 예전과 같아진다. 팀이 가장 익숙한 플랫폼은 무엇인가(여기 모인 사람들에게는 Java), 그리고 얼마나 빨라야 하는가(대규모 워크로드에서 Java는 Python보다 훨씬 빠르다). 그래서 JVM은 이런 새 유형의 애플리케이션을 돌리기에도 좋은 위치에 있다는 것이 결론이다. 마지막 슬라이드에는 "You're absolutely right. I should just use Java - Some Agent"라는 농담이 적혀 있다.

## Q&A [49:49]

**Q. 배치 작업 같은 다른 워크로드에도 ZGC가 최선인가?** (발표 중간 [39:49])
일반적인 답은 없고 직접 테스트하고 프로파일링해야 한다. 배치 작업은 GC를 덜 신경 써도 되는 경우가 많다. 작업이 끝날 때까지 메모리가 남는다면 굳이 수거할 이유가 없고, GC를 아예 하지 않는 편이 더 쌀 수도 있다. 대부분의 마이크로서비스에서 ZGC가 맞는 이유는 GC에 쓰는 추가 CPU와 오류 감소 사이의 트레이드오프가 유리하기 때문이다.

**Q. ZGC가 모든 서비스의 기본이라면, 지연이 덜 중요하고 데이터를 쌓아 처리하는 백엔드 작업은 어떻게 하나?** [49:12]
성능 테스트를 많이 한다. 기본값은 대부분의 서비스에 가장 좋은 선택이라는 뜻일 뿐 유일한 선택지는 아니다. 특히 큰 서비스들은 별도로 성능 튜닝을 하고 이것이 정말 최선인지 분석한다.

**Q. Spring Boot 2→3은 결정적(deterministic) 방식으로 했는데 이번엔 왜 Claude인가? 결정적 도구와 AI를 섞지 않는 이유는?** [50:13]
OpenRewrite 규칙을 모든 corner case를 처리하도록 쓰기가 매우 어렵다. 에이전트가 훨씬 유연하고 작성 비용도 훨씬 낮다.
질문자가 다시 "결정적 방식이 더 쌀 수 있으니 AI에게 패턴을 찾아 OpenRewrite 레시피를 쓰게 하면 어떤가"라고 묻자, 그것도 조금 실험해봤지만 불필요해 보여 채택하지 않았다고 답했다. 대신 프롬프트로 시작한 뒤 Claude가 시간을 많이 쓰거나 비효율적으로 일하는 지점을 찾고, 그 부분은 필요한 데이터를 모으거나 작업을 수행하는 스크립트·프로그램으로 만들어 다시 Claude에 연결한다. 프롬프트만이 아니라 결정적 도구와 조합하는 방식이다.

**Q. structured concurrency에 wrapper 방식을 쓰던데, Java agent로 ThreadPoolExecutor나 ForkJoinTask 클래스 자체를 수정하면 되지 않나?** [51:15]
조금 실험해봤지만 제대로 하기가 매우 어렵고 위험하다고 답했다. 질문자는 자신들은(Uber로 들리는 회사에서) 그렇게 했고 잘 동작한다고 했고, 이야기는 발표 후로 미뤄졌다.

## 정리

- Netflix 백엔드는 streaming이든 사내 스튜디오 앱이든 같은 구조(Federated GraphQL 게이트웨이 → DGS → gRPC 백엔드, 모두 Spring Boot)를 쓰고, 표준화된 paved road가 3,000~4,000개 서비스를 관리 가능하게 만든다.
- 사내 공통 기능은 Spring Boot와 똑같은 방식(auto-configuration, EnvironmentPostProcessor, feature starter, test slice)으로 제공하면 개발자에게 낯설지 않고, `@SpringBootTest(classes=...)`와 test slice 조합으로 레이어를 관통하면서도 빠른 테스트를 쓸 수 있다.
- 외부에서 오는 변경은 결국 피할 수 없으니 업그레이드는 작게, 자주 한다. 플랫폼 팀이 Gradle transform, OpenRewrite, 그리고 이제 헤드리스 Claude Code 워크플로(단계별 서브 에이전트와 체크포인팅)로 일괄 처리하는 방향이다.
- 큰 힙과 공격적인 타임아웃을 쓰는 서비스에서는 G1의 1.5초 pause가 타임아웃, retry, 부하 증가로 번진다. Generational ZGC를 시험할 때는 GC pause뿐 아니라 IPC 오류율과 retry 지표도 함께 봐야 한다.
- virtual threads는 JDK 25 이상에서 Tomcat 커넥터와 스레드 풀 같은 프레임워크 레벨부터 켠다. `StructuredTaskScope`를 직접 쓸 때는 thread factory와 Micrometer context propagation으로 ThreadLocal 컨텍스트를 넘기지 않으면 보안·트레이싱 컨텍스트가 조용히 사라진다.
- GenAI 활용(학습이 아닌 활용)에서 Java는 Spring AI 덕분에 Python과 대등하다. 채팅 UI가 아닌 기존 API나 배치 안에서 개발자가 흐름을 통제하는 agentic workflow가 실무에서 바로 쓰기 좋은 형태다.
