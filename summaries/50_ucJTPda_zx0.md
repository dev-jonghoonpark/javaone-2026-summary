---
index: 50
id: ucJTPda_zx0
title: "How Netflix Uses Java - 2026 Edition"
title_ko: "Netflix는 Java를 어떻게 쓰는가 - 2026년판"
speakers: ["Paul Bakker (Netflix)"]
type: talk
category: case-study
tags: ["Netflix", "Spring Boot", "DGS", "GraphQL", "Generational ZGC", "Virtual Threads", "Structured Concurrency", "Spring AI", "Claude Code"]
tldr: "3,000~4,000개 Java 서비스를 운영하는 Netflix가 Spring Boot 기반 paved road, 대규모 버전 업그레이드 자동화(Claude Code 배치 포함), Generational ZGC 기본 적용, JDK 25 이후 virtual threads 재도입, Spring AI 기반 agentic workflow 경험을 공유한 세션."
---

## 한눈에 보기
Netflix Java Platform 팀의 Paul Bakker(DGS 프레임워크 저자)는 스트리밍 discovery, 스튜디오용 엔터프라이즈 앱, Open Connect 관리 소프트웨어까지 Netflix 백엔드 전체가 Java(일부 Kotlin 포함, JVM 기반)로 돌아간다고 설명한다. Java를 고른 이유는 런타임 성능, 개발 생산성, 유지보수성 사이의 최적 균형이다. 핵심 주제는 Spring Boot Netflix라는 표준 플랫폼, 끊임없는 버전 추종과 이를 위한 자동화(Gradle 바이트코드 변환, OpenRewrite, 이번엔 Claude Code 헤드리스 배치), Generational ZGC 기본화로 얻은 오류율 감소, JDK 25의 pinning 해결 후 virtual threads 재도입과 context propagation 문제, Spring AI로 만드는 agentic workflow다. GenAI 활용 측면에서 Java는 이제 Python에 뒤지지 않는다는 결론이다.

## 주요 내용
### Netflix 아키텍처 [02:37]
- 스트리밍(수백만 사용자, 높은 RPS, 멀티 리전)과 스튜디오 업무용 엔터프라이즈 앱(단일 리전, RDB)이 공존하지만 아키텍처는 동일
- 클라이언트 → Federated GraphQL 게이트웨이 → 도메인별 GraphQL 서비스(DGS) → gRPC 백엔드 서비스로 fan-out. 게이트웨이, DGS, 백엔드 모두 Spring Boot
- 재생 시에는 ISP 랙에 설치된 Open Connect 하드웨어에서 영상 전송. 그 관리 소프트웨어도 Java/Spring Boot. 인코딩 파이프라인, Spark 스트림 처리, 데이터 스토어도 Java 기반

### 왜 Java인가 [08:03]
- Python은 생산성은 좋지만 성능·유지보수성에서 손해, C/C++/Rust는 빠르지만 생산성과 유지보수성이 떨어짐. Java는 세 가지 모두에서 좋은 균형점
- UI는 기기별 최적 언어(TV는 최적화된 JavaScript, 모바일은 Android/iOS 네이티브), 일부 저수준 플랫폼은 Go, 데이터 사이언스·ML은 Python. 백엔드 마이크로서비스는 모두 Java(일부 Kotlin)

### Spring Boot Netflix와 테스트 [11:31]
- paved road: 표준 도구·프레임워크로 3,000~4,000개 Java 앱을 표준화. 오픈소스 Spring Boot 최신 버전을 최대한 따라감
- 자체 인증/인가, 동적 설정, gRPC, 관측성(로깅·트레이싱·메트릭은 규모 때문에 모두 내부 구축) 통합을 starter + auto-configuration, environment post processor, 일부 bean factory processor로 제공. 개발자 입장에선 일반 Spring Boot와 동일한 경험
- 테스트는 `@SpringBootTest`로 GraphQL 레이어부터 DB까지 한 기능을 관통하되, 테스트할 클래스만 지정하고 `@EnableDgsTest`, `@EnableSsoTest` 같은 test slice로 필요한 부분만 부팅해 빠르게 유지

### 버전 업그레이드 전략 [17:40]
- Spring Boot 2→3의 javax→jakarta 전환: 라이브러리와 앱이 서로를 기다리는 닭과 달걀 문제를 Gradle transform으로 아티팩트 해석 시 바이트코드를 jakarta로 재작성해 해결(오픈소스 공개). 그 외 API 변경은 OpenRewrite와 Gradle Lint로 자동화. 약 2년 걸려 전부 Spring Boot 3로 이전
- Spring Boot 4 마이그레이션은 Claude Code를 헤드리스 배치로 구동. 업그레이드 단계마다 별도 프롬프트와 서브 에이전트를 쓰는 워크플로 엔진 구축, 실패 시 Git 상태와 대화 이력을 체크포인트로 남겨 사람이 분석. 막 롤아웃 시작 단계
- 왜 계속 업그레이드하나: 주변 라이브러리(JPA, Jackson, Spring AI 등)가 움직이면 결국 피할 수 없음. 여러 버전을 한 번에 건너뛰는 것보다 자주 작게 하는 편이 낫고, 플랫폼 팀이 개발자 개입 없이 롤아웃할 수 있도록 도구화
- Q&A: OpenRewrite 레시피는 모든 corner case를 다루기 어렵고 작성 비용이 큼. 에이전트가 비효율적인 부분은 스크립트나 프로그램으로 대체해 결합

### DGS와 GraphQL, gRPC [26:23]
- GraphQL: 스키마 기반으로 프론트·백엔드 협업, 클라이언트가 필요한 데이터만 질의, Federation으로 거대한 스키마를 여러 마이크로서비스가 나눠 구현. "메서드가 아니라 데이터로 생각"
- 서버 간 통신은 고성능 gRPC("메서드로 생각"). REST는 간단한 경우 외에는 사실상 사용하지 않음
- DGS: 어노테이션 기반 data fetcher, 프레임워크만 부팅해 실제와 같은 스택으로 1초 내외에 도는 GraphQL 쿼리 테스트

### JDK: Generational ZGC 기본화 [29:33]
- Java 8→17 전환 시 G1 개선만으로 CPU 사용량이 크게 개선. 현재 최소 17, 대부분 21 또는 25
- 큰 메모리 머신에서 G1의 stop-the-world가 약 1.5초(가끔 2초)에 달해, 공격적인 RPC 타임아웃 때문에 해당 시간의 요청이 모두 실패하고 재시도로 클러스터 부하 증가
- Generational ZGC 적용 후 최대 GC pause가 사실상 0으로, IPC 오류율도 크게 감소. 재시도 감소, 지연 감소, CPU를 더 높게 써도 안정적이라 기본값으로 채택
- 배치 작업 등은 워크로드별로 직접 테스트·프로파일링 필요. 대형 서비스는 별도 튜닝

### Virtual threads와 structured concurrency [34:39]
- JDK 21 시절 synchronized로 인한 thread pinning으로 데드락이 발생해 대부분 롤백. JDK 25에서 pinning 문제가 해결되어 재도입 중
- Tomcat 커넥터, Spring 기본 스레드 풀, DGS data fetcher 등 프레임워크 수준에서 적용해 코드 변경 없이 이점 제공
- 코드에서 직접 쓰려면 structured concurrency(6번째 preview)가 필요하지만, `StructuredTaskScope.open()`의 `fork()`가 만드는 새 스레드에는 ThreadLocal(Spring Security, 트레이싱 등 컨텍스트)이 복사되지 않아 조용히 실패
- Scoped values는 이상적이지만 기존 ThreadLocal 기반 생태계와의 브리지가 없음. 해결책으로 `open()`에 thread factory를 넘기고 Micrometer context propagation으로 ThreadLocal을 복사
- Project Leyden(AOT) 도입은 동료들의 별도 세션에서 다룸

### Agentic workflow와 Java vs Python [41:27]
- Anthropic 블로그의 분류를 인용: 단순 chat completion → 개발자가 흐름을 통제하는 agentic workflow(LLM 라우팅, 체이닝, 병렬) → 스스로 단계를 정하는 블랙박스 에이전트(Claude Code, Codex 등)
- 앞의 두 유형은 Spring AI(LLM 호출, tool calling, MCP)로 Java 서비스에 구축. 채팅 UI가 아니라 GraphQL API나 배치로 트리거되는 경우가 많음
- 사례: Spring 앱 시작 성능 프로파일링 서비스에 agentic workflow를 추가해, 느린 bean을 찾고 해당 라이브러리 소스를 LLM으로 분석해 "이 클래스가 원인이니 비동기화를 고려하라"는 실행 가능한 권고 제공
- 2년 전에는 라이브러리 측면에서 Python이 앞섰지만 이제 Spring AI, LangChain4j 등으로 대등 이상. 모델 학습이 아닌 활용이라면 팀의 숙련도와 성능 측면에서 JVM이 좋은 선택

## 인상적인 포인트
- G1의 약 1.5초 pause가 공격적 타임아웃과 맞물려 요청 실패·재시도를 낳았고, Generational ZGC 전환 후 pause 그래프가 0으로 떨어지며 IPC 오류율도 함께 감소
- javax→jakarta 문제를 라이브러리 다운로드 시 바이트코드를 재작성하는 Gradle transform으로 푼 실용적 해법
- Spring Boot 4 마이그레이션을 Claude Code 헤드리스 배치 + 서브 에이전트 + 체크포인트 구조로 수천 개 서비스에 적용하려는 시도
- structured concurrency 예제 코드가 "멀쩡해 보이지만 깨져 있다" — fork된 virtual thread에 ThreadLocal 컨텍스트가 없어 보안·트레이싱이 사라짐

## 실무 적용 포인트
- 큰 힙과 짧은 타임아웃을 쓰는 서비스라면 Generational ZGC를 시험하고 GC pause와 함께 클라이언트 오류율·재시도 지표를 비교한다
- virtual threads는 JDK 25 이상에서 Tomcat·스레드 풀 등 프레임워크 수준부터 켜고, `StructuredTaskScope`를 쓸 때는 thread factory와 Micrometer context propagation으로 ThreadLocal 컨텍스트를 전달한다
- 사내 공통 기능은 Spring Boot starter·auto-configuration·test slice 형태로 제공하고, `@SpringBootTest`에서는 필요한 클래스만 지정해 테스트 속도를 유지한다
- 프레임워크 메이저 업그레이드는 자주 작게 하고, OpenRewrite 같은 결정적 도구와 코딩 에이전트 배치를 조합해 플랫폼 팀이 일괄 수행하는 방식을 검토한다
