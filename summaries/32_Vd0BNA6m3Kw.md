---
index: 32
id: Vd0BNA6m3Kw
title: "Do You Really Need Hibernate?"
title_ko: "정말 Hibernate가 필요한가?"
speakers: ["Simon Martinelli (Martinelli LLC)"]
type: talk
category: tools
tags: ["jOOQ", "Hibernate", "JPA", "SQL", "Java Records", "MULTISET", "Testcontainers", "Persistence"]
tldr: "데이터 중심 CRUD 애플리케이션에는 Hibernate 같은 완전한 ORM 대신 jOOQ와 Java record로 타입 안전한 SQL을 쓰는 편이 단순하며, MULTISET으로 중첩 데이터도 SQL 한 번에 가져와 N+1 문제를 피할 수 있다고 주장한다."
---

## 한눈에 보기
Java Champion이자 2008년부터 JPA/Hibernate를 가르쳐 온 Simon Martinelli가 "제목에 물음표가 있으면 답은 항상 No"라는 Betteridge의 법칙으로 시작해, ORM이 정말 필요한지 묻는 세션이다. JPA/Hibernate의 entity state transition 모델과 jOOQ의 data set transformation 모델을 대비하고, 대부분의 비즈니스 애플리케이션(그리드와 편집 화면 중심의 CRUD)에는 객체 그래프가 필요 없다고 주장한다. 직접 만든 육상 경기 관리 애플리케이션을 예로 jOOQ의 코드 생성, 타입 안전 DSL, Java record 매핑, 그리고 MULTISET을 이용한 5단계 중첩 순위표 조회를 시연한다. AI가 SQL을 잘 쓰는 시대에는 추상화 계층의 가치가 더 줄어든다는 의견도 덧붙인다.

## 주요 내용
### jOOQ 소개와 철학 [01:07]
- jOOQ는 DB에서 Java 코드를 생성하고, fluent API로 SQL을 작성하는 database-first 라이브러리다. 스키마 형태에 어떤 가정도 하지 않는다. Sakila 스키마 기반 데모 프로젝트를 제공한다.
- 구성은 SQL처럼 보이는 Java DSL과 DB에서 클래스를 만드는 code generator다. JPA metamodel과 비슷하지만 소스가 어노테이션이 아니라 DB다. .NET LINQ 같은 언어 통합은 Java에서 불가능하다.
- JPA는 객체 상태를 바꾸면 트랜잭션 종료 시 저장되는 entity state transition 방식, jOOQ는 레코드를 읽고 바꿔 다시 보내는 data set transformation 방식이다.
- AI 시대에는 코드를 직접 쓰지 않으니 추상화가 덜 필요하다. AI는 SQL 작성과 결과 매핑을 잘한다는 것이 발표자의 견해다.

### 왜 Hibernate를 쓰지 않는가 [05:20]
- 객체-관계 불일치라는 어려운 문제 때문에 Hibernate는 점점 복잡해졌고, lazy loading 설정 실수로 생기는 N+1 select 문제를 현장에서 자주 본다.
- "jOOQ는 확장되는가?"보다 "Hibernate는 확장되는가?"가 진짜 질문이다. 약 1,000개 엔티티가 서로 매핑된 ERP 현대화 사례를 언급했다. SQL은 FK로 느슨하게 결합되어 원하는 대로 join할 수 있다.
- jOOQ는 스위스 은행에서 수천 개 테이블과 stored procedure를 다루던 Lukas Eder가 만들었다. 오픈소스 DB(PostgreSQL, MariaDB)는 무료, 상용 DB는 유료인 듀얼 라이선스다. QueryDSL은 사실상 유지보수가 끊겼다.
- 발표자가 다룬 최대 규모는 테이블/뷰 2,000개, stored procedure/function 5,000개 ERP였다. 프로시저마다 클래스가 생성되어 인스턴스화 후 execute만 하면 된다.

### 애플리케이션 특성과 데이터 구조 [08:30]
- 대부분의 업무 앱은 그리드와 편집 폼 중심이며 단일 레코드나 projection만 다룬다. UI는 헤더와 테이블을 비동기로 따로 로드하므로 중첩 구조가 거의 필요 없다.
- 예외는 순위표로, competition → category → athlete → event → result의 5단계 트리가 필요하다. 공개 API도 중첩 구조가 필요할 수 있다.

### 코드 생성 전략 [12:45]
- 방법 세 가지: 참조 DB에 JDBC로 직접 연결, Flyway/Liquibase DDL 스크립트 파싱(DB가 자동 생성하는 인덱스 등을 놓칠 수 있어 비추천), Testcontainers로 실제 DB를 띄워 마이그레이션 적용 후 생성(추천).
- 대형 스키마는 약 11,000개 클래스가 생성되며 생성은 빠르지만 컴파일에 5분가량 걸린다. 대형 프로젝트는 별도 프로젝트에서 메타데이터 라이브러리를 만들어 배포하고 Renovate로 반영한다.
- 테이블별 메타 클래스(타입 안전 쿼리용)와 active record 패턴의 Record 클래스(`store()`가 insert/update 결정)가 생성된다. 관계 매핑은 없고 FK만 있다.
- 메타데이터에서 이름, 타입, nullable, 기본값, PK/FK 여부를 알 수 있어 동적 UI 구성에 유용하다. DB 주석도 Javadoc으로 옮겨진다.

### 쿼리 DSL과 타입 안전성 [21:15]
- Spring Boot의 `@JooqTest` 슬라이스로 `DSLContext`만 구성해 테스트한다. `DSLContext`는 EntityManager에 해당한다.
- `selectFrom`, insert, `newRecord()` 후 `store()`, delete 등을 지원한다. 컬럼명이나 타입이 바뀌면 컴파일 에러가 나므로 문자열 SQL보다 AI 생성 코드 검증에 유리하다("shift left").
- projection 결과는 `Record1`~`Record22` 타입이다(Scala 튜플 한계 22에서 유래). 읽기 전용에는 Java record DTO가 최적이다. jOOQ의 `Record`와 `java.lang.Record` 이름 충돌에 주의한다.
- FK 정보를 이용한 implicit join으로 `athlete.club().name()`처럼 경로 탐색이 가능하다.
- insert의 returning으로 DB가 생성한 키를 바로 받는다. 감사 컬럼은 entity listener 대신 trigger로 처리하고, UpdatableRecord가 computed 컬럼을 자동으로 다시 읽어 온다.

### 중첩 데이터와 MULTISET [29:46]
- Hibernate는 엔티티만 로드할 수 있고 중첩 projection을 반환할 수 없다. Spring 인터페이스 projection은 내부적으로 엔티티를 로드해 N+1이 생길 수 있고, Spring Data JDBC는 1단계 중첩만 지원한다.
- 단일 행 중첩은 row value constructor로 처리한다.
- jOOQ 로거를 debug로 켜면 tip of the day, prepared statement와 파라미터가 inline된 SQL(SQL 도구에 바로 붙여넣기 가능), 최대 5건의 결과 샘플을 볼 수 있다.
- MULTISET은 SQL 표준에 아직 없지만, DB의 JSON 집계 함수로 중첩 결과를 만든 뒤 역직렬화한다. 순위표 전체를 SQL 한 번으로 가져오고, 하위 결과를 동적으로 정렬할 수 있다(Hibernate `@OrderBy`는 정적). `convertFrom`에 record 생성자 참조, `Records.mapping`을 사용한다.
- MariaDB는 일정 깊이 이상의 중첩 derived table을 지원하지 않아 라이브 웨비나에서 실패한 경험이 있다. PostgreSQL과 Oracle은 문제없다.

### 성능, 비교, Q&A [40:31]
- 스키마 변경 시 메타데이터 재생성 전까지 시간차가 있다. jOOQ는 Hibernate의 validate 같은 런타임 검증이 없으며, 건드리지 않는 컬럼 변경은 문제없다.
- H2 대신 Testcontainers로 실제 DB를 쓰라고 권한다. Oracle DB팀 Gerald Venzl의 컨테이너는 15~20초 만에 뜬다.
- JSON 방식 성능: Oracle과 PostgreSQL의 JSON 기능은 빠르지만, 데이터 크기와 중첩 정도에 따라 Hibernate join fetch의 카테시안 곱보다 느릴 수 있다. Oracle 23 이상의 JSON Relational Duality View도 살펴볼 만하다.
- jOOQ가 유리한 경우: 조회와 projection, 중첩 구조, stored procedure, bulk/batch 처리. JPA가 유리한 경우: 풍부한 도메인 모델을 갖춘 DDD. cascade는 DB의 cascading delete로도 해결된다.
- batch insert 크기 지정, savepoint 기반의 진짜 nested transaction도 지원한다.

## 인상적인 포인트
- "I'm teaching JPA and Hibernate since 2008... I know it very well and that's the reason why I don't use it." 오래 가르친 사람이 오히려 쓰지 않는다는 고백.
- 5단계 순위표를 MULTISET 기반 SQL 한 번으로 Java record 트리에 매핑한 데모. 발표자는 이를 jOOQ의 "superpower"라 불렀다.
- 생성된 코드 덕에 스키마와 어긋난 쿼리는 컴파일조차 되지 않는다. 그래서 AI가 생성한 데이터 접근 코드에 특히 잘 맞는다는 주장.

## 실무 적용 포인트
- CRUD 위주 화면이나 조회 중심 서비스라면 JPA 기본 채택을 재검토하고, jOOQ와 Java record DTO 조합을 고려하자.
- jOOQ 코드 생성은 Testcontainers로 실제 DB에 마이그레이션을 적용한 뒤 수행하고, 대형 스키마는 별도 라이브러리로 분리하자.
- 개발 환경에서 jOOQ 로거를 debug로 켜서 inline SQL과 결과 샘플을 확인하자.
- 중첩 API 응답이 필요하면 MULTISET 기반 단일 쿼리로 N+1을 피하되, 사용하는 DB의 JSON/중첩 derived table 지원 여부와 성능을 미리 검증하자.
