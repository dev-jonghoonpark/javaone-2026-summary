---
index: 19
id: _49LxL6QqlI
title: "Keeping Up with the Java Release Train [I/O] Inside Java Podcast 67"
title_ko: "Java 릴리스 열차에 올라타기 (Input/Output, Inside Java Podcast 67)"
speakers: ["Billy Korando (Oracle)", "Danish Nawab (SIXT)"]
type: podcast
category: case-study
tags: ["Release Cadence", "JDK Upgrade", "SIXT", "Dependency Management", "Class-File API", "DevOps"]
tldr: "렌터카 회사 SIXT는 Java 14부터 6개월마다 최신 JDK로 올리는 습관을 들여, 지금은 새 Java 출시 며칠 만에 프로덕션에 적용할 만큼 업그레이드를 '사건이 아닌 일'로 만들었다."
---

## 한눈에 보기
Inside Java Podcast의 새 시리즈 "Input/Output"에서 Billy Korando가 SIXT의 Senior Staff Engineer Danish Nawab과 6개월 릴리스 주기를 따라가는 방법을 이야기한다. SIXT는 Java 24를 출시 당일, Java 26을 출시 며칠 만에 일부 프로덕션에 올렸다. Java 8에 머물다 Java 9 업그레이드에서 한 번 좌절한 뒤 개인 실험으로 Java 14로 올리면서 CPU·메모리 개선을 확인했고, 이후 "you build it, you run it" 조직 문화와 탄탄한 자동화 테스트, 의존성 선별을 바탕으로 업그레이드를 근육처럼 단련했다. 결론은 업그레이드 비용을 6개월마다 나눠 내면 몇 년에 한 번 치르는 대형 이벤트보다 훨씬 싸다는 것이다.

## 주요 내용
### 100년 넘은 회사의 현대화 [00:58]
- SIXT는 100년 넘은 독일 렌터카 회사로, 100개 이상 국가에서 영업. COBOL, PHP를 거쳐 2010년대 초 클라우드 네이티브 마이크로서비스로 전환
- 비독점·오픈소스, 충분한 성능, 리소스 효율, 생태계·채용 가능성 같은 기준으로 Java와 Go를 선택. 현재 마이크로서비스는 Java 약 60%, Go 약 40%
- 약 10년 전 Java 8로 시작했으나 Java 9의 파괴적 변화 때문에 Java 8에 머무름

### 6개월 릴리스 주기 따라잡기 [04:58]
- 버전이 계속 지나가는 것을 보며 머무를수록 기술 부채가 쌓인다는 것을 깨달음. Netflix의 JavaOne 발표에서 말한 "반창고 떼듯이"에 공감
- 혼자 Java 14로 컴파일러 버전만 바꿔 시도: 컴파일은 문제없었고, 런타임 문제는 대부분 JDK 내부 API에 의존하던 서드파티 의존성 때문. JDK와 함께 모든 의존성을 최신으로 올려 해결했고, 일부는 메인테이너와 협력해 빠르게 패치
- 8→14 전환 후 Grafana 대시보드에서 CPU 사용량이 안정되고 10~15% 감소, 메모리 사용량도 안정
- 개발자를 사로잡은 것은 성능보다 records, text blocks 같은 새 기능. 사내 커뮤니티가 생기고 JEP를 읽는 문화가 자리 잡음
- 오픈소스 JDK 빌드를 쓰면 사실상 LTS가 없다는 라이선스 모델 이해가 결정적. 하위 버전 패치는 누군가의 선의에 기대는 것이고 OpenJDK는 한 번에 한 릴리스에 집중함
- Java 14 이후 12번째 업그레이드를 앞두고 있으며, 지금은 대부분 사소한 작업

### 성숙한 배포 파이프라인 [14:33]
- JDK 업그레이드 습관이 다른 의존성으로 번지는 선순환: Dependabot으로 Maven/Gradle 의존성을 매주 업데이트하고 PostgreSQL도 새 버전마다 따라감
- 팀별 자율성 때문에 14, 15, 16, 17이 섞이는 파편화가 생기자 빌드 팀이 정리를 요구했고, 특정 버전에 머무는 대신 최신을 따라가기로 결정
- Spring의 JDK 17 baseline과 Go의 goroutine에 대응하는 virtual threads(JDK 21)가 계기. JDK 21 이후 6개월 롤링 업그레이드를 기준으로 삼고, 기한을 놓친 앱은 구버전 JDK가 제거돼 빌드가 안 되게 하는 "채찍"도 사용
- 자동화 테스트는 중앙 조직이 아닌 각 팀의 엔지니어링 책임. "빌드가 green이면 merge"할 수 있을 정도의 테스트가 JDK 26 조기 적용의 근거

### 의존성 선택 [20:06]
- 정기적으로 업데이트되는 의존성을 쓰고, 이슈 대응 방식과 활동성을 미리 확인. 의존성은 나중에 수갑이 될 수 있음
- Spring은 baseline이 17이어도 리플렉션으로 virtual threads를 지원하는 등 새 Java 지원에 적극적
- OpenJDK가 권장하는 tip-and-tail 모델을 따르지 않는 라이브러리는 교체. integrity by default 작업도 이런 문제를 줄여 줄 것으로 기대
- 사례: JDK 24에서 Security Manager가 영구 비활성화되자, Spring을 통해 전이적으로 들어온 인기 라이브러리가 다음 메이저 버전에서만 수정됨. 포크 유지 대신 JDK 24에서 정식화된 Class-File API로 작은 Java agent를 작성해, 해당 클래스 로딩 시점에 Subject 관련 코드를 런타임 패치해 업그레이드를 진행
- Byte Buddy처럼 최신 JDK를 빠르게 지원하는 라이브러리는 업그레이드의 병목이 되지 않음

### 새 Java 기능 활용과 앞으로 기대하는 것 [25:30]
- Leyden이 클라우드 네이티브 환경에서 어떻게 전개될지 주목. 기본은 G1, 저지연이 필요한 곳은 ZGC를 사용하며, Netflix가 ZGC를 기본으로 쓴다는 발표를 보고 확대 시도 예정
- 이미 records와 sealed classes로 pattern matching을 많이 쓰고 있어 constant patterns(아직 preview)와 Brian Goetz가 다시 제안한 records 재구성(reconstruction) 기능을 기대. 코드 생성 라이브러리를 대체할 수 있음
- virtual threads를 이미 많이 쓰고 있어 structured concurrency의 정식화도 기대

### 미래 Java 버전에 대비하는 조언 [30:00]
- "6개월마다 새 차를 받을 수 있다면 왜 녹슨 차를 타겠나"라는 렌터카 비유
- 경영진 설득 근거는 GC·JIT 개선에 따른 런타임 이득과 클라우드 비용 절감, 그리고 업그레이드 비용 분할 상환
- 지금은 빌드 파일 몇 줄 수정으로 새 Java를 적용하는 "non-event"가 됨
- 중앙 운영팀에 의존하는 조직이라면 로컬에 새 JDK를 설치해 빌드해 보고 문제를 기록하며 조금씩 해결. 6개월이 어렵다면 최소한 LTS 단위로는 올려야 함
- 비용을 내지 않으면서 Java 8을 쓰는 것은 보안상 위험하므로 CTO·보안팀과 IT 전략으로 논의할 것

## 인상적인 포인트
- Java 8에서 14로 올린 것만으로 CPU 사용량이 10~15% 줄었다는 실측 경험
- "If you're doing that, there's actually no such thing as LTS" — 오픈소스 빌드 사용자에게 LTS는 사실상 없다는 지적
- Security Manager 비활성화로 막힌 의존성을 Class-File API 기반 agent로 런타임 패치해 우회한 사례
- 기한 안에 업그레이드하지 않으면 빌드가 깨지도록 구버전 JDK를 제거하는 정책

## 실무 적용 포인트
- 브랜치 하나에서 컴파일러 버전과 모든 의존성을 최신으로 올려 보고, 런타임 실패 원인이 되는 의존성 목록부터 만들기
- Dependabot 등으로 의존성을 매주 갱신하고 "green이면 merge"할 수 있을 수준의 자동화 테스트에 투자
- 새 의존성을 들이기 전 업데이트 빈도, 새 JDK 대응, 이슈 응답 속도를 점검하고 tip-and-tail을 따르지 않는 라이브러리는 교체 검토
- 업그레이드 전후 CPU·메모리 지표를 비교해 경영진 설득 자료로 활용
