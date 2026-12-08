---
index: 32
id: Vd0BNA6m3Kw
title: "Do You Really Need Hibernate?"
title_ko: "정말 Hibernate가 필요한가?"
speakers: ["Simon Martinelli (Martinelli LLC)"]
type: talk
category: tools
tags: ["jOOQ", "Hibernate", "JPA", "SQL", "Java Records", "MULTISET", "Testcontainers", "Persistence"]
tldr: "그리드와 편집 화면 중심의 데이터 위주 애플리케이션에는 Hibernate 같은 완전한 ORM이 필요 없고, jOOQ의 코드 생성과 타입 안전 DSL, Java record 매핑만으로 충분하다. MULTISET을 쓰면 5단계 중첩 데이터도 SQL 한 번으로 가져와 N+1 문제를 피할 수 있다."
---

## 개요

Simon Martinelli는 스위스 출신의 Java Champion이다. 소프트웨어 엔지니어링 경력 30년, Java 경력 25년이고 2009년부터 독립 컨설턴트로 일하고 있다. 대학에서 18년째 강의하며 2008년 무렵부터 JPA와 Hibernate를 가르쳐 왔고, JUG Berne에서도 활동한다. 발표는 제목의 물음표로 시작한다. 영국 언론인 Ian Betteridge의 법칙에 따르면 "제목이 물음표로 끝나면 답은 항상 No"이니 점심 먹으러 갈 사람은 지금 가도 된다는 농담이다. 그러면서 Hibernate를 아주 잘 알기 때문에 오히려 더는 쓰지 않는다고 말한다.

발표의 문제의식은 이렇다. 많은 프로젝트가 별 고민 없이 JPA, 사실상 Hibernate를 기본으로 쓴다. 그런데 모든 애플리케이션에 갖가지 기능을 다 갖춘 ORM과 객체 그래프가 필요한가? 발표자는 직접 만들어 운영하는 육상 경기 관리 애플리케이션 JTAF를 예로 들어, 대부분의 비즈니스 애플리케이션은 단일 레코드를 다루는 CRUD이며 중첩 구조가 필요한 곳은 드물다는 점을 보여 준다. 이어서 jOOQ의 코드 생성, 타입 안전 DSL, Java record 매핑, 그리고 MULTISET으로 5단계 중첩 순위표를 SQL 한 번에 가져오는 과정을 라이브 데모로 시연한다.

결론은 조회, 중첩 데이터 읽기, stored procedure 호출, 대량 갱신에서는 jOOQ가 낫고, rich domain model 위에서 entity state transition과 cascading이 실제로 이득이 되는 DDD 환경에서는 JPA가 낫다는 것이다. 발표자는 AI가 SQL을 잘 쓰는 지금은 추상화 계층의 가치가 더 줄었다는 의견도 덧붙인다.

## 발표자의 예제: 육상 경기 소프트웨어 [00:00]

발표자는 직접 육상을 했고 지금도 스포츠 클럽 회원이다. 첫 화면은 2025년 9월 도쿄 세계선수권 100m 허들에서 금메달을 딴 스위스 선수 Ditaji Kambundji의 기사다. 이 사진을 보여 준 이유는 그가 취미로 육상 경기 운영 소프트웨어를 만들기 때문이다. 1997년 무렵부터 여러 버전을 거쳐 온 개인 프로젝트로, 지금 이름은 JTAF(Track and Field, https://jtaf.ch)다. 작년에는 참가자가 10만 명이 넘는 대형 스포츠 행사용 애플리케이션에도 참여했다고 한다. 개념을 설명하기에 딱 좋은 예제라서 이번 발표 전체에 이 도메인을 쓴다.

## jOOQ란 무엇인가 [01:07]

슬라이드의 정의는 한 문장이다. "jOOQ는 데이터베이스에서 Java 코드를 생성하고, fluent API로 타입 안전한 SQL 쿼리를 만들 수 있게 해 준다." 시작하기 위한 자료는 다음과 같다.

- 예제 프로젝트: https://github.com/simasch/jooq-examples
- 문서: https://jooq.org
- 공식 데모: https://github.com/jOOQ/demo. 예전 MySQL의 Sakila 스키마(비디오 대여점 스키마)를 바탕으로 주요 데이터베이스별 데모가 모두 들어 있다.

jOOQ는 **Database First**다. 데이터베이스가 어떤 형태로든 이미 존재한다고 가정하지만, 그 데이터베이스가 jOOQ가 정한 설계 규칙을 따른다고는 가정하지 않는다. 스키마를 어떻게 만들든 자유롭다.

![jOOQ의 동작 구조: DB → jOOQ Generator → Java Classes, 그리고 그 위의 jOOQ DSL](../slides/32_Vd0BNA6m3Kw/02m45s.jpg)

jOOQ는 두 부분으로 이뤄진다.

- **jOOQ DSL**: SQL처럼 보이는 Java DSL이다. .NET에는 LINQ(Language Integrated Query)가 있어서 언어 차원에서 쿼리를 통합하지만, Java에는 그런 언어 기능이 없으므로 DSL로 구현한다.
- **jOOQ Generator**: 데이터베이스에서 Java 클래스를 생성한다. JPA의 metamodel API가 엔티티 어노테이션을 보고 클래스를 생성하는 것과 비슷하지만, jOOQ는 어노테이션이 아니라 데이터베이스 자체가 소스다.

## JPA vs jOOQ: 두 가지 사고방식 [03:14]

![JPA vs jOOQ 슬라이드: entity state transition과 data set transformation](../slides/32_Vd0BNA6m3Kw/03m35s.jpg)

발표자는 "JPA를 쓸까 jOOQ를 쓸까"는 사실 올바른 질문이 아니라고 본다. 개념상의 차이는 기술 문제가 아니라 데이터베이스와의 상호작용을 어떻게 생각하느냐의 문제다.

- **Entity state transition (JPA/Hibernate)**: 데이터베이스에서 객체(또는 객체 그래프, 트리)를 읽어 상태를 바꾼다. 개발자가 따로 저장을 호출하지 않아도 트랜잭션에 묶여 있어서 끝날 때 데이터베이스에 반영된다.
- **Data set transformation (jOOQ)**: 레코드를 읽고, 레코드를 바꾸고, 다시 데이터베이스로 보낸다. 여기서 말하는 레코드는 Java record가 아니라 데이터베이스 레코드다.

슬라이드에는 "어느 쪽도 최선은 아니다. 각자 더 잘 맞는 use case가 있다"고 적혀 있다. 다만 발표자는 AI가 등장한 뒤로 생각이 더 분명해졌다고 한다. 코드를 사람이 직접 쓰지 않는다면 추상화가 필요 없다. AI는 SQL을 잘 쓰고, result set을 클래스로 바로 변환하는 코드도 잘 쓴다. 그래서 그는 더는 JPA를 쓰지 않는다. 2008년부터 JPA와 Hibernate를 가르쳐 왔으니 잘 알고, 잘 알기 때문에 쓰지 않는다는 것이다.

Hibernate가 복잡한 이유는 풀려는 문제 자체가 복잡해서다. 객체·클래스와 테이블 사이의 mismatch는 쉽게 풀리지 않고, Hibernate는 기능을 계속 더하며 점점 복잡해졌다. 그만큼 실패할 지점도 많다. 대표적인 예가 lazy loading 설정을 잘못해 SQL이 수천 개 실행되는 N+1 select 문제로, 현업에서 자주 본다고 한다. 그래서 처음부터 SQL로 시작하는 편이 쉽다는 것이 그의 주장이다.

## jOOQ는 확장되는가 [05:59]

![Does jOOQ scale? 슬라이드](../slides/32_Vd0BNA6m3Kw/06m10s.jpg)

다른 컨퍼런스에서 "jOOQ는 scale하느냐"는 질문을 받았을 때 발표자는 질문 자체가 이상하다고 느꼈다. 오히려 Hibernate가 scale하는지를 물어야 한다는 것이다. 그는 지난 10년간 소프트웨어 현대화 프로젝트를 해 왔는데, 흔히 보는 것은 엔티티가 잔뜩 있는 모놀리스다. 지금 맡은 스위스 도매업체 ERP 현대화 프로젝트에는 엔티티가 약 1,000개 있고 모두 서로 매핑돼 있어서 "보고 싶지 않은 코드"가 됐다. 반면 SQL은 아무것도 매핑하지 않으니 그냥 확장된다. foreign key는 있지만 느슨하게 결합돼 있어서 원하는 대로 join하면 된다.

- jOOQ는 규모와 상관없이 쓸 수 있다.
- jOOQ는 수천 개의 테이블, 뷰, stored procedure를 가진 소프트웨어의 요구에서 출발했다. 그곳의 쿼리는 Oracle 실행 계획이 최대 500줄에 이를 만큼 복잡했다. 만든 사람은 역시 스위스 사람인 Lukas Eder로, 스위스 은행에서 일하며 수많은 테이블과 그보다 더 많은 stored procedure에 효율적으로 접근할 방법이 필요해서 jOOQ를 만들었다.
- 발표자가 jOOQ를 쓴 가장 큰 프로젝트는 테이블과 뷰 약 2,000개, stored procedure와 function 약 5,000개를 가진 ERP 제품이었다.

비슷한 도구로 QueryDSL이 있지만 지금은 사실상 지원되지 않는다. jOOQ는 이중 라이선스다. MariaDB나 PostgreSQL 같은 오픈소스 DB에 쓰면 무료이고, Oracle이나 Microsoft SQL Server 같은 상용 DB에 쓰면 비용을 낸다. 그 수익으로 팀이 계속 개발하니 지속 가능하다. 모든 DB를 통합하다 보니 Lukas Eder는 아마 존재하는 모든 관계형 데이터베이스에 버그 리포트를 낸 유일한 사람일 것이라는 이야기도 했다.

Stored procedure는 jOOQ로 쓰면 특히 편하다. JDBC로 직접 호출하는 건 즐겁지 않지만, jOOQ는 procedure, package, function마다 클래스를 하나씩 생성한다. 인스턴스를 만들고 `execute`를 호출하면 끝이라서 stored procedure를 쓴다는 느낌 없이 일반 Java 코드처럼 다룰 수 있다.

## 데이터 중심 애플리케이션에는 객체 그래프가 필요 없다 [08:30]

발표자는 JTAF 화면을 보여 주며 논지를 편다. 대시보드에는 대회(Jugendmeisterschaft 2025, CIS 2025 등)별로 Series Ranking, Club Ranking, Competition Ranking, Diploma, Event Ranking, Enter Results 버튼이 있고, 조직 목록, 선수 목록, 카테고리 편집 화면이 있다.

![JTAF의 Category 편집 화면: 카테고리 정보와 그 아래 event 그리드](../slides/32_Vd0BNA6m3Kw/09m20s.jpg)

그가 일해 온 도매, 소매, 철도, 보험 회사의 비즈니스 애플리케이션은 대부분 이런 모양이다. 데이터가 많고 UI가 많은, 전형적인 CRUD다. 미래의 UI는 채팅이 될 거라는 예측도 많지만, 당분간은 그리드와 편집기 스타일이 남는다. 이런 화면에서 다루는 것은 단일 레코드다. 카테고리 목록은 category 테이블의 projection일 뿐이고, 편집할 때도 그 레코드만 편집한다. 아래쪽 event 그리드는 스스로 데이터를 로딩하므로 한 번에 같이 가져오지 않는다. UI는 보통 비동기로 헤더 데이터를 먼저 불러오고 테이블은 lazy load로 나중에 채운다. 그래서 중첩 구조를 클라이언트에 보낼 일이 거의 없다.

중첩 구조가 의미 있는 경우는 public API처럼 카테고리와 그 event, 점수 계산 공식을 한 번에 보내야 할 때다. JTAF에서 중첩 구조가 필요한 곳은 **순위표(ranking list)** 하나다.

![44. Jugendmeisterschaft 순위표 PDF: 카테고리별 선수와 종목별 기록·점수](../slides/32_Vd0BNA6m3Kw/11m30s.jpg)

순위표는 트리 구조다. competition 아래 category(예: "A Knaben 0 - 2011"), 그 아래 athlete, 그 아래 event(80m, 멀리뛰기 weit, 포환던지기 kugel4)와 result(기록과 환산 점수)가 붙는다. competition, category, athlete, event, result까지 5단계다. 발표자는 뒤에서 이 트리를 다시 다룰 테니 기억해 두라고 한다.

데모의 데이터 모델은 다음과 같다.

![JTAF 데이터 모델: Organization, Series, Club, Athlete, Result, Competition, Category, Event](../slides/32_Vd0BNA6m3Kw/11m45s.jpg)

- 맨 위의 **Organization**은 애플리케이션이 multi-tenant라서 있다. JTAF는 오픈소스이고 클라우드에서 무료로 쓸 수 있으니, 주변에 육상 클럽 관계자가 있으면 알려 달라는 홍보도 했다.
- **Series**는 여러 competition을 묶어 최종 결과표를 만드는 단위다.
- **Club**에 athlete가 속하고, athlete는 category와 result를 가진다. category는 1~10개의 event를 가진다.

## 코드 생성 전략 [12:45]

라이브 데모(밈 슬라이드 "Demo time / what could go wrong") 전에 발표자는 메타데이터 클래스를 어떤 데이터베이스에서 생성할지를 설명한다. 선택지는 세 가지다.

1. **기준 데이터베이스에 직접 연결**: 어딘가에 돌아가는 reference DB가 있으면 JDBC URL을 Maven이나 Gradle 플러그인에 설정해 생성한다.
2. **Flyway나 Liquibase 마이그레이션 스크립트(DDL)를 입력으로 쓰기**: 가장 덜 좋은 방법이다. DDL로 객체를 만들면 데이터베이스가 추가 객체를 알아서 만들 수 있다. 예를 들어 primary key를 만들면 인덱스가 자동으로 생기는데, 그런 정보가 필요할 수 있다.
3. **Testcontainers 사용(권장)**: 컨테이너로 실제 DB를 띄우고 마이그레이션 스크립트를 적용한 뒤 거기서 코드를 생성한다.

세 번째 방법도 DB가 커지면 한계가 있다. 앞서 말한 테이블·뷰 2,000개와 stored procedure 5,000개짜리 DB에서는 Java 클래스가 약 11,000개 생성된다. 생성 자체는 빠르지만 11,000개 클래스를 컴파일하는 데 5분쯤 걸린다. 빌드할 때마다나 DB가 바뀔 때마다 하고 싶은 일은 아니다.

생성된 클래스를 버전 관리에 넣을지도 고민거리다. 발표자는 작은 프로젝트에서는 넣지 않고 큰 프로젝트에서는 넣는다. 큰 프로젝트에서는 메타데이터 클래스만 생성하는 별도 프로젝트를 두고, 그 결과를 라이브러리로 Maven 저장소에 배포해 메인 프로젝트에서 가져다 쓴다.

데모 프로젝트는 데모용이라 H2와 DDL 방식을 쓴다. 프로덕션이라면 이렇게 하지 않는다고 덧붙였다. `pom.xml`에서 `jooq-codegen-maven` 플러그인을 `generate-sources` phase에 묶고, DDLDatabase가 Flyway 스크립트를 읽도록 설정한다.

```xml
<plugin>
    <groupId>org.jooq</groupId>
    <artifactId>jooq-codegen-maven</artifactId>
    <version>${jooq.version}</version>

    <!-- The jOOQ code generation plugin is also executed in the generate-... -->
    <executions>
        <execution>
            <phase>generate-sources</phase>
            <goals>
                <goal>generate</goal>
            </goals>
        </execution>
    </executions>
    <configuration>
        <generator>
            ...
                <properties>
                    <property>
                        <key>scripts</key>
                        <value>src/main/resources/db/migration/*.sql</value>
                    </property>
                    <property>
                        <key>sort</key>
                        <value>flyway</value>
                    </property>
                </properties>
            </database>
            <target>
                <packageName>ch.martinelli.demo.jooq.database</packageName>
            </target>
        </generator>
    </configuration>
    <dependencies>
        <dependency>
            <groupId>org.jooq</groupId>
            <artifactId>jooq-meta-extensions</artifactId>
            ...
```

생성 결과는 `target/generated-sources/jooq`에 들어간다. `src/main`에 생성하면 버전 관리에 넣을 수 있다. 설정으로 DAO나 POJO 생성, include/exclude 필터, 스키마 선택 등 많은 것을 조정할 수 있다.

## 생성되는 코드: 메타모델과 active record [16:20]

Flyway 마이그레이션 스크립트 `V0001__initial.sql`은 sequence와 테이블을 만든다. PostgreSQL이었다면 `serial`을 써도 결과는 같다.

```sql
CREATE SEQUENCE athlete_seq;

CREATE TABLE athlete
(
    id              bigint       NOT NULL DEFAULT NEXTVAL('athlete_seq') PRIMARY KEY,

    first_name      varchar(100) NOT NULL,
    last_name       varchar(100) NOT NULL,
    gender          char(1)      NOT NULL,
    year_of_birth   int          NOT NULL,

    club_id         bigint                DEFAULT NULL,
    organization_id bigint                DEFAULT NULL
);
```

jOOQ가 생성하는 것은 크게 세 종류다.

- **전체 메타데이터**: 모든 테이블을 모은 `Tables`, 모든 sequence를 모은 `Sequences`, `Keys` 등.
- **테이블별 클래스**(`Athlete extends TableImpl<AthleteRecord>`): Hibernate의 metamodel처럼 타입 안전한 쿼리를 쓰는 데 쓴다. 각 컬럼은 `TableField<AthleteRecord, String> FIRST_NAME`, `TableField<AthleteRecord, Integer> YEAR_OF_BIRTH`, `TableField<AthleteRecord, Long> CLUB_ID`처럼 타입을 가진 필드로 생성된다. ID 필드에는 `NEXT VALUE FOR "PUBLIC"."ATHLETE_SEQ"` 같은 기본값 정보도 들어간다.
- **Record 클래스**(`AthleteRecord extends UpdatableRecordImpl<AthleteRecord>`): active record 패턴의 구현이다. Martin Fowler 웹사이트에 설명된 오래된 패턴으로 Ruby on Rails가 쓰는 방식이다. 모든 필드의 getter와 setter가 있고, `store()`를 호출하면 레코드 상태에 따라 insert 또는 update를 실행한다.

Record 클래스는 테이블 전체 컬럼을 표현하므로 데이터를 생성할 때는 유용하지만, 평소에는 projection을 하니 모든 컬럼이 필요한 경우는 드물다.

Hibernate와 크게 다른 점은 **관계가 없다**는 것이다. athlete는 club과 organization에 속하고 category와는 N:M 관계지만, jOOQ는 foreign key 컬럼만 생성한다. one-to-one, many-to-one 같은 관계를 선언해서 자동으로 저장하는 일은 없고 foreign key는 직접 관리해야 한다. 발표자는 이게 별 문제가 되지 않는다고 말한다. JTAF의 선수 편집 화면에서 club은 select box이고, 사용자가 고르면 foreign key만 설정된다. club 객체를 세팅하지 않으며, 화면 표시를 위해 club 데이터를 로딩할 필요조차 없는 경우가 많다.

생성된 메타데이터는 동적 UI를 만들 때도 쓸모가 있다. 컬럼 이름과 타입뿐 아니라 nullable 여부, 기본값, primary key나 foreign key 여부까지 담겨 있어서 DB에 가지 않고 스키마를 introspect할 수 있다. JDBC의 `ResultSetMetaData`는 다루기 어렵지만 이 클래스들은 쓰기 편하다. 발표자가 현대화한 시스템 중에는 UI 정의를 DB에 저장하고 고객이 제품을 직접 바꾸는 제품이 있었는데, 거기서 이 메타데이터를 많이 활용했다.

## 쿼리 작성 기초: select, insert, active record [21:15]

테스트 클래스 `QueryTest`로 기본 쿼리를 보여 준다. Spring Boot 프로젝트이고, Spring Boot의 test slice 중 jOOQ용인 `@JooqTest`를 쓴다. 이 slice는 서비스나 리포지토리 없이 `DSLContext`만 구성하므로 쿼리 테스트에 적합하다.

```java
@JooqTest
class QueryTest {

    @Autowired
    private DSLContext dsl;

    @Test
    void find_competitions() {...}
    ...
}
```

`DSLContext`가 jOOQ의 출발점이다. JPA의 `EntityManager`, Hibernate의 `Session`에 해당한다. `dsl.selectFrom(COMPETITION).fetch()`처럼 생성된 상수를 넘겨 조회하면 `Result`가 돌아오는데, 이건 사실상 리스트다. DB 결과는 `order by`를 주든 DB가 정하든 항상 순서가 있기 때문이다. 테이블의 모든 컬럼을 select했으니 원소는 `CompetitionRecord`이고, 순회하면서 값을 바꾸고 `store()`를 호출하면 저장된다.

insert는 다음과 같다. 넣는 이름은 앞에서 소개한 허들 금메달리스트의 언니이자 역시 스프린터인 Mujinga Kambundji다.

```java
@Test
void insert_athlete() {
    Long id = dsl.insertInto(ATHLETE)
            .columns(ATHLETE.FIRST_NAME, ATHLETE.LAST_NAME, ATHLETE.GENDER, ATHLETE.YEAR_OF_BIRTH, ATHLETE.CLU...)
            .values("Mujinga", "Kambundji", "f", 1992, 1L, 1L)
            .returningResult(ATHLETE.ID)
            .fetchOneInto(Long.class);

    assertThat(id).isEqualTo(1);
}
```

JPA metamodel처럼 DB가 바뀌면(예: `last_name` 컬럼 이름이 바뀌면) 코드가 컴파일되지 않는다. 문자열 컬럼에 정수를 넣는 식으로 타입이 안 맞아도 컴파일 오류가 난다. 발표자는 이 점이 AI와 특히 잘 맞는다고 본다. Spring Data JDBC에서 text block으로 SQL을 쓰면 IntelliJ가 자동완성은 해 주지만 컴파일 타임 안전성은 없어서 런타임에야 문제를 알 수 있다. jOOQ는 문제를 훨씬 앞단에서 잡는(shift left) 방식이다. DSL 덕분에 SQL 문법이 맞고 참조하는 객체가 DB에 실제로 존재하니 쿼리 테스트가 필요 없다고까지 주장할 수 있다고 한다.

`insert`가 값을 반환할 수 있다는 점도 강조한다. 위 예처럼 DB에서 자동 생성된 primary key를 `returningResult`로 바로 받는다. Hibernate나 JPA에서는 `@PrePersist`, `@PreUpdate` 같은 entity listener로 `created_at`, `created_user` 같은 감사 컬럼을 채우곤 하지만, 발표자는 jOOQ를 쓸 때 DB trigger로 처리한다. trigger를 쓰면 생성된 값을 다시 받아와야 하는데, jOOQ는 메타데이터로 어떤 컬럼이 DB에서 계산되는지 알고 있어서 그 값을 돌려준다.

Active record 방식은 이렇다.

```java
@Test
void updatable_record() {
    AthleteRecord athlete = dsl.newRecord(ATHLETE);
    athlete.setFirstName("Mujinga");
    athlete.setLastName("Kambundji");
    athlete.setGender("f");
    athlete.setYear...
    athlete.setCl...
    athlete.setOr...

    athlete.store();

    assertThat(athlete.getId()).isNotNull();
}
```

`dsl.newRecord(ATHLETE)`로 레코드를 만든다. JPA에서 `persist`나 `merge`로 엔티티를 세션에 넣어야 하듯, jOOQ에는 세션이 없고 DB 커넥션만 있으므로 이렇게 레코드를 DSL에 붙여야 한다. `store()` 뒤에는 DB에서 생성된 값(ID, `updated_at` 같은 trigger 값)이 레코드에 바로 채워진다. 단순 CRUD 애플리케이션이라면 이 레코드만으로 충분하다.

삭제도 DSL로 바로 할 수 있다.

## Projection과 Java record [24:24]

대부분은 테이블의 모든 행과 컬럼이 아니라 일부만 가져오는 projection을 한다.

```java
@Test
void projection() {
    // Fetches projected athlete-club data via explicit join
    Result<Record3<String, String, String>> athletes = dsl
            .select(ATHLETE.FIRST_NAME, ATHLETE.LAST_NAME, CLUB.NAME)
            .from(ATHLETE)
            .join(CLUB).on(CLUB.ID.eq(ATHLETE.CLUB_ID))
            .where(ATHLETE.ID.eq(1000L))
            ...
}
```

결과 타입은 `Record3<String, String, String>`이다. jOOQ에는 `Record1`부터 `Record22`까지 있다. jOOQ는 Java뿐 아니라 Kotlin과 Scala용으로도 나오는데, 예전 Scala의 tuple이 최대 22개 요소까지만 지원해서 22까지 있다. 이것도 타입이 있으므로 맞지 않으면 컴파일 오류가 난다. 값은 `get(ATHLETE.FIRST_NAME)`처럼 컬럼을 넘겨 타입 안전하게 꺼낸다.

그래도 `Record3`, `Record17` 같은 타입을 직접 다루는 건 불편하다. 그래서 DTO를 만드는데, 읽기 전용 데이터에는 **Java record가 완벽하다**고 발표자는 말한다. 읽은 데이터를 바꿀 일이 없고 바꿀 수도 없기 때문이다. 한 가지 주의점은 jOOQ에 DB 레코드를 뜻하는 `org.jooq.Record` 클래스가 있어서 `java.lang.Record`와 이름이 겹친다는 것이다. import를 잘 확인해야 한다.

데모의 DTO와 테스트는 다음과 같다 [27:10~27:50]. `fetchInto(AthleteDTO.class)`가 select한 컬럼을 record 생성자 순서대로 채운다.

```java
package ch.martinelli.demo.jooq.projection;

public record AthleteDTO(String firstName, String lastName, String clubName) {
}
```

```java
@Test
void projection_using_java_record() {
    // Fetches projected athlete-club data into DTO records
    List<AthleteDTO> athletes = dsl
            .select(ATHLETE.FIRST_NAME, ATHLETE.LAST_NAME, CLUB.NAME)
            .from(ATHLETE)
            .join(CLUB).on(CLUB.ID.eq(ATHLETE.CLUB_ID))
            .where(ATHLETE.ID.eq(1000L))
            .fetchInto(AthleteDTO.class);

    // Verifies single DTO record matches expected values
    assertThat(athletes)
            .hasSize(1)
            .first()
            .satisfies(athlete -> {
                assertThat(athlete.firstName()).isEqualTo("Armand");
                assertThat(athlete.lastName()).isEqualTo("Duplantis");
                assertThat(athlete.clubName()).isEqualTo("Louisiana State University");
            });
}
```

명시적 join도 생략할 수 있다. jOOQ는 DB를 분석해 모든 foreign key를 알기 때문에 **implicit join**용 경로 메서드를 생성한다. athlete에서 club으로 가는 관계가 있으면 JPQL의 점 연산자처럼 `ATHLETE.club().NAME`으로 club 컬럼을 바로 쓸 수 있다.

## Row value constructor로 한 단계 중첩 [29:46]

이제 중첩 데이터다. Hibernate에서도 관계를 통해 중첩 데이터를 로딩할 수 있지만 **엔티티만** 로딩할 수 있다. 중첩된 projection을 반환하는 방법이 없으니, DB에서 일부 데이터만 필요해도 항상 엔티티 전체를 다뤄야 한다. 발표자가 jOOQ의 "superpower"라고 부르는 기능을 쓰면 순위표 전체를 SQL 한 번으로 만들 수 있다.

먼저 간단한 예로, club 이름뿐 아니라 약어까지 함께 담는 DTO를 만든다.

```java
package ch.martinelli.demo.jooq.projection;

public record AthleteWithClubDTO(String firstName, String lastName, ClubDTO club) {
}
```

여기에 **row value constructor**를 쓴다. jOOQ가 만든 기능이 아니라 DB가 원래 지원하는 기능으로, 여러 행이 아닌 단일 행 단위의 중첩 데이터를 가져올 수 있다.

개발할 때는 `org.jooq` 로거를 debug로 켜 두라고 권한다.

```properties
logging.level.org.jooq=debug
```

그러면 Hibernate에서는 볼 수 없는 정보가 많이 나온다.

- **Tip of the day**: 실행할 때마다 개선 팁과 문서 링크를 보여 준다(데모에서는 "카디널리티 추정을 개선하려면 bind variable을 auto-inline하는 것이 도움이 될 수 있다"는 팁이 떴다). 발표자는 매번 읽으라고 권한다. 로그 시작 부분에는 jOOQ 로고 ASCII art와 "Thank you for using jOOQ 3.20.11" 메시지가 나온다.
- **SQL을 두 번 로깅**: 두 번 실행한다는 뜻이 아니다. jOOQ는 항상 prepared statement를 쓰므로 SQL injection이 불가능하다. 검색 조건을 문자열로 이어 붙여 쿼리를 만들다 문제가 생기는 일도 없다. 그런데 prepared statement를 로깅하면 파라미터가 물음표로만 나온다. jOOQ는 물음표 버전 한 번, 파라미터를 inline한 버전 한 번을 찍는다. 두 번째 것은 실행되지 않는 로그용 SQL이지만 SQL Developer 같은 도구에 그대로 붙여 실행할 수 있다.
- **결과 샘플**: 보통 최대 5건까지 결과를 표로 보여 줘서 문제를 찾을 때 유용하다. 데모 로그에는 `Executing query`와 `-> with bind values` 두 줄의 SQL, `Database version is supported by dialect SQLDialect.H2: 2.4.240 (2025-09-22)`, 그리고 다음과 같은 결과 표가 찍혔다 [32:45].

```text
+----------+---------+------------------------------------------------+
|FIRST_NAME|LAST_NAME|nested                                          |
+----------+---------+------------------------------------------------+
|Armand    |Duplantis|ClubDTO[abbreviation=LSU, name=Louisiana State ...|
```

생성된 SQL은 이렇다. derived table을 만들고 projection에서 거기서 값을 가져온다.

```sql
select "ATHLETE"."FIRST_NAME",
       "ATHLETE"."LAST_NAME",
       "alias_45179019"."ABBREVIATION" "nested.ABBREVIATION",
       "alias_45179019"."NAME"         "nested.NAME"
from ("ATHLETE" left outer join "CLUB" "alias_45179019" on "ATHLETE"."CLUB_ID" = "alias_45179019"."ID")
where "ATHLETE"."ID" = cast(? as bigint)
```

청중 한 명이 Spring Data의 projection은 어떠냐고 묻자, 발표자는 interface projection을 쓰면 뒤에서 엔티티를 로딩해 채우므로 SQL 한 번으로 끝나지 않고 N+1 문제에 빠질 수 있다고 답했다. Spring Data JDBC도 중첩 데이터를 로딩할 수 있지만 한 단계까지만 된다.

## MULTISET: 5단계 순위표를 SQL 한 번으로 [35:08]

목표는 순위표다. 데이터는 최상위에 competition(이름, 날짜 등)이 있고, 그 아래 category 리스트, category마다 athlete 리스트, athlete마다 result 리스트가 있는 구조다. 이를 로딩하는 쿼리가 `CompetitionRankingService`에 있다. 중첩 구조라 간단하지는 않아서 몇 년 전 처음 작성할 때는 이해하는 데 시간이 꽤 걸렸지만, 지금은 AI에게 부탁하면 된다고 한다.

```java
// @formatter:off
@Service
public class CompetitionRankingService {

    private final DSLContext dslContext;

    public CompetitionRankingService(DSLContext dslContext) {
        this.dslContext = dslContext;
    }

    public Optional<CompetitionRankingData> getCompetitionRanking(Long competitionId) {
        return dslContext
            .select(
                COMPETITION.NAME,
                COMPETITION.COMPETITION_DATE,
                COMPETITION.ALWAYS_FIRST_THREE_MEDALS,
                COMPETITION.MEDAL_PERCENTAGE,
                multiset(
                    select(
                        CATEGORY.ABBREVIATION,
                        CATEGORY.NAME,
                        CATEGORY.YEAR_FROM,
                        CATEGORY.YEAR_TO,
                        multiset(
                            select(
                                CATEGORY_ATHLETE.athlete().FIRST_NAME,
                                CATEGORY_ATHLETE.athlete().LAST_NAME,
                                CATEGORY_ATHLETE.athlete().YEAR_OF_BIRTH,
                                CATEGORY_ATHLETE.athlete().club().NAME,
                                multiset(
                                    select(
                                        RESULT.event().ABBREVIATION,
                                        RESULT.RESULT_,
                                        RESULT.POINTS
                                    )
                                    .from(RESULT)
                                    .where(RESULT.ATHLETE_ID.eq(CATEGORY_ATHLETE.athlete().ID))
                                    .and(RESULT.COMPETITION_ID.eq(COMPETITION.ID))
                                    .and(RESULT.CATEGORY_ID.eq(CATEGORY.ID))
                                    .orderBy(RESULT.POSITION)
                                ).convertFrom(r -> r.map(mapping(CompetitionRankingData.Category.Athlete.Result::new)))
                            )
                            .from(CATEGORY_ATHLETE)
                            .where(CATEGORY_ATHLETE.CATEGORY_ID.eq(CATEGORY.ID))
                        ).convertFrom(r -> r.map(mapping(CompetitionRankingData.Category.Athlete::new)))
                    )
                    .from(CATEGORY)
                    .where(CATEGORY.SERIES_ID.eq(COMPETITION.SERIES_ID))
                    .orderBy(CATEGORY.ABBREVIATION)
                ).convertFrom(r -> r.map(mapping(CompetitionRankingData.Category::new)))
            )
            .from(COMPETITION)
            .where(COMPETITION.ID.eq(competitionId))
            .fetchOptional(mapping(CompetitionRankingData::new));
    }
}
```

핵심은 `multiset`이다. MULTISET은 DB에 존재하는 기능이 아니다. SQL 표준 위원회는 중첩 데이터를 돌려받는 방법을 오래 논의해 왔지만 아직 결론이 없다. 우회하는 요령은 1990년대부터 있었다. 당시 DB에 XML 기능이 들어오면서 XML로 중첩 구조를 반환할 수 있었고, 지금은 DB의 JSON 기능으로 JSON을 반환할 수 있다. jOOQ가 바로 이렇게 한다. JSON을 만드는 쿼리를 생성하고, 결과 JSON을 객체로 역직렬화한다. REST API에서 JSON이 필요하면 DB에서 바로 JSON을 만들어도 되지만, 그 경우에도 타입 안전성을 위해 jOOQ를 쓰겠다고 했다.

코드에서 볼 점은 다음과 같다.

- 중첩된 `select`마다 `CATEGORY_ATHLETE.athlete().club().NAME`, `RESULT.event().ABBREVIATION`처럼 implicit join을 쓴다. join을 직접 쓸 필요가 없다.
- `RESULT.RESULT_` 끝의 밑줄은 테이블 이름과 컬럼 이름이 둘 다 `result`라서 jOOQ가 구분하려고 붙인 것이다. 다시 설계한다면 테이블이나 컬럼 이름을 바꾸겠다고 했다.
- 하위 결과마다 `orderBy`로 **동적으로 정렬**할 수 있다. Hibernate에도 `@OrderBy` 어노테이션이 있지만 엔티티에 정적으로 붙어서 그 기준으로만 정렬된다.
- MULTISET 값 생성자에는 `convertFrom` 메서드가 있다. 결과가 Java record 생성자와 그대로 대응하므로 생성자 참조(`Result::new`)를 넘기면 된다. 이 작업을 모든 단계에서 하고, 최상위에서는 `org.jooq.Records`의 정적 메서드 `mapping`으로 `fetchOptional`에 매핑을 넘긴다.

**주의: 모든 DB에서 되지는 않는다.** 발표자는 MariaDB 회사(클라우드 DB SkySQL)의 비디오캐스트에 초대받아 이 예제를 썼는데, 평소 PostgreSQL이나 Oracle만 써서 미리 테스트하지 않았다. MariaDB는 일정 깊이 이상 중첩된 derived table을 지원하지 않아서 라이브 데모가 실패했다. MySQL은 Oracle이 관리하면서 Oracle DB의 기능을 많이 들여와 지금은 될 것이라고 했다.

`CompetitionRankingServiceTest`는 `@SpringBootTest`로 결과를 검증한다. 카테고리 약어가 `"MAN"`, 이름이 `"Maenner"`, 연도가 1900~2010이고, 선수 `Duplantis`(Armand, club "Louisiana State University", result 2건, 첫 종목 점수 850)와 `Martinelli`(Simon)가 들어 있는지 확인한다. 테스트 두 개가 통과했다(386 ms).

## 생성된 SQL과 성능 [41:34]

생성된 SQL을 보면 jOOQ가 JSON 기능을 어떻게 쓰는지 알 수 있다. H2에서도 다행히 동작한다.

![MULTISET이 생성한 SQL: json_arrayagg와 json_array를 중첩한 서브쿼리](../slides/32_Vd0BNA6m3Kw/42m15s.jpg)

```sql
select "COMPETITION"."NAME",
       "COMPETITION"."COMPETITION_DATE",
       "COMPETITION"."ALWAYS_FIRST_THREE_MEDALS",
       "COMPETITION"."MEDAL_PERCENTAGE",
       (select coalesce(json_arrayagg(json_array("CATEGORY"."ABBREVIATION", "CATEGORY"."NAME", "CATEGORY"."YEAR_FRO...
               "CATEGORY"."YEAR_TO", (select coalesce(json_arrayagg(json_array(
                 "alias_36111360"."FIRST_NAME", "alias_36111360"."LAST_NAME", "alias_36111360"."YEAR_OF_BIRTH...
                 "alias_97955992"."NAME", (select coalesce(json_arrayagg(json_array(
                     "alias_121665927"."ABBREVIATION", "RESULT"."RESULT",
                     "RESULT"."POINTS" null on null) order by "RESULT"."POSITION"), json_array(null on null))
                   from ("RESULT" join "EVENT" "alias_121665927" on "RESULT"."EVENT_ID" = ...)
                   where ("RESULT"."ATHLETE_ID" = "alias_36111360"."ID" and
                          "RESULT"."COMPETITION_ID" = "COMPETITION"."ID" and
                          "RESULT"."CATEGORY_ID" = "CATEGORY"."ID")) null on null)),
                 json_array(null on null))
               from ("CATEGORY_ATHLETE" join ("ATHLETE" ...
               where "CATEGORY_ATHLETE"."CATEGORY_ID" = "CATEGORY"."ID" ...
        json_array(null on null))
        from "CATEGORY"
        where "CATEGORY"."SERIES_ID" = "COMPETITION"."SERIES_ID")
from "COMPETITION"
where "COMPETITION"."ID" = 1
```

발표자는 이 기회에 H2는 더 이상 쓰지 않겠다고 말한다. Testcontainers로 실제 DB를 컨테이너로 띄우면 되기 때문이다. 그의 고객 대부분은 무거운 Oracle DB를 쓰는데, Oracle DB 팀의 Gerald Venzl이 15~20초 만에 뜨는 Oracle Docker 컨테이너를 만들어서 그 정도면 쓸 만하다고 한다.

"이렇게 하면 많이 느리지 않냐"는 질문에는 상황에 따라 다르다고 답했다. Oracle DB 팀에 물으면 아주 빠르다고 할 것이다. 발표자가 PostgreSQL에서 측정해 보니 중첩 깊이와 데이터셋 크기에 따라 느려질 수 있었다. Hibernate에서 entity graph나 `join fetch`를 쓰면 cartesian product를 가져와 메모리에서 중복을 제거하는데, 그쪽이 더 빠를 수도 있다. MULTISET은 중복 제거가 필요 없는 대신 실행 자체가 느릴 수 있다. 다만 PostgreSQL과 Oracle의 JSON 기능은 매우 빠르고, 요즘 대부분의 DB에서 JSON 인덱스도 만들 수 있다. Oracle 23 이상을 쓴다면 **JSON Relational Duality View**도 찾아보라고 권했다.

## 결론: 어느 쪽을 쓸 것인가 [43:42]

![And now? Which one to use? 슬라이드: jOOQ의 superpower와 JPA의 superpower](../slides/32_Vd0BNA6m3Kw/44m20s.jpg)

발표자는 자신은 jOOQ를 항상 쓰겠다고 하면서도 공정하게 비교한다.

**jOOQ의 superpower**
- 조회(querying): Hibernate보다 훨씬 낫고 projection도 훨씬 낫다.
- 중첩 객체 읽기: MULTISET으로 중첩 구조를 바로 만든다.
- function과 stored procedure 호출: package까지 포함해 아주 간단하다.
- 대량 갱신과 삭제(bulk update, batch 처리): "젊을 때는 Hibernate로 했지만 지금은 절대 하지 않는다."

**JPA의 superpower**
- Entity state transition: DDD 환경에서 rich domain model을 다룰 때 좋다. 주문(order)을 만들고 place하면 많은 일이 일어나고, DB 저장은 마지막 단계일 뿐이다. 이런 경우에는 JPA가 실제로 이득이 된다.
- Cascading insert, update, delete와 orphan removal: delete 문을 여러 번 실행하지 않아도 되는 점은 좋다. 하지만 DB에도 cascading delete가 있으니 그쪽으로도 해결할 수 있다.

CRUD 애플리케이션이라면 JPA는 이득 없이 오버헤드만 더한다는 것이 그의 최종 판단이다.

## Q&A [44:46]

- **DB를 바꾸면 컴파일이 깨지나?** (데모 도중 질문) 그렇다. 그래서 메타데이터 생성이 빌드 프로세스에 들어가 있어야 한다. 데모에서는 Flyway 스크립트를 바꾸면 메타데이터를 다시 생성하고 컴파일한다. 큰 DB를 쓰는 고객사는 DB 변경 스크립트도 버전 관리에 넣는다. 변경이 CI/CD 파이프라인을 돌려 새 메타데이터 라이브러리를 만들고, Renovate로 알림을 받거나 프로젝트에 바로 반영한다. 다만 DB를 바꾼 뒤 반영되기까지 코드가 깨질 수 있는 시간대는 생긴다.
- **내 코드가 쓰지 않는 부분만 DB에서 바뀌면 그대로 동작하나?** 그렇다. Hibernate에는 매핑이 DB와 맞는지 검사하는 DDL 생성 모드 `validate`가 있지만 jOOQ는 그런 검사를 하지 않는다. 한 DB에서 메타데이터를 생성할 뿐이라, 런타임에 DB가 바뀌어도 바뀐 테이블이나 컬럼을 건드리는 쿼리가 없으면 아무 문제가 없다.
- **소스 대신 class 파일을 바로 생성하는 게 낫지 않나?** 그럴 수도 있지만 소스를 생성해 컴파일하는 편이 단순하다. 큰 DB처럼 별도 프로세스로 돌리면 결국 class 파일(라이브러리)만 쓰게 된다. 그래도 소스는 보고 싶을 때가 있다. DB의 테이블과 컬럼 등 모든 객체에 단 comment를 jOOQ가 Java 클래스에 넣어 주므로 DB를 들여다보지 않아도 된다.
- **부모·자식 관계, 예를 들어 상속이 있으면?** 상속은 DB에 없는 개념이다. 객체 상속을 테이블로 매핑하는 전략이 여러 가지 있지만 모두 trade-off가 있고 좋은 방법은 없다. 그보다 정말 상속이 필요한지 물어야 한다. 상속은 본래 상태가 아니라 기능, 즉 메서드를 물려받으려고 만든 것이다. 매핑하려면 할 수는 있다.
- **Bulk insert에도 적합한가?** 그렇다. insert 문을 batch로 실행하도록 지정하고 Hibernate처럼 batch 크기를 정할 수 있다. insert를 하나씩 보내면 오버헤드가 커서 오래 걸리니 batch로 보내야 한다. SQL로 할 수 있는 건 모두 jOOQ로 할 수 있고, `store` 방식으로도 batch insert가 된다.
- **기타**: jOOQ는 Java에 없는 진짜 nested transaction을 지원한다. 한 트랜잭션을 멈추고 다른 트랜잭션을 진행하는 방식이 아니라 checkpoint와 savepoint를 갖춘 중첩이다. JTA나 Spring transaction으로는 현재 불가능하다. 청중이 권장되지 않는 방식이라고 하자 하려는 일에 따라 다르다고 답했다.

## 정리

- 그리드와 편집 화면 중심의 CRUD 애플리케이션은 대부분 단일 레코드를 다루므로 객체 그래프와 entity state transition이 주는 이득이 거의 없다. 이런 경우 JPA는 오버헤드다.
- jOOQ는 DB에서 메타모델을 생성하므로 스키마가 바뀌거나 타입이 맞지 않으면 컴파일 타임에 잡힌다. SQL 문자열보다 안전하고, AI가 생성한 코드를 검증하기에도 좋다.
- 코드 생성 입력은 Testcontainers로 띄운 실제 DB에 마이그레이션을 적용한 상태가 가장 좋다. 스키마가 크면 메타데이터 클래스를 별도 라이브러리로 분리해 배포한다.
- 읽기용 DTO는 Java record로 만들고, implicit join과 `mapping`/`convertFrom`으로 결과를 바로 record에 매핑한다.
- MULTISET은 DB의 JSON 집계 기능으로 여러 단계의 중첩 데이터를 SQL 한 번에 가져와 N+1을 피한다. 단, DB별 지원 범위(MariaDB의 중첩 derived table 제한 등)와 데이터 규모에 따른 성능은 직접 확인해야 한다.
- 개발 중에는 `logging.level.org.jooq=debug`를 켜서 inline된 SQL, 결과 샘플, tip of the day를 활용한다.
