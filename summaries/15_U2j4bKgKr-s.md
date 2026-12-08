---
index: 15
id: U2j4bKgKr-s
title: "AOT Caching - Netflix' Practice vs OpenJDK's Theory [I/O] Inside Java Podcast 70"
title_ko: "AOT 캐싱: Netflix의 실전과 OpenJDK의 이론 (Inside Java Podcast 70)"
speakers: ["Nicolai Parlog (Oracle)", "Martin Chalupa (Netflix)", "John Rose (Oracle)"]
type: podcast
category: runtime
tags: ["Project Leyden", "AOT Cache", "Training Run", "Canary Deployment", "Netflix", "AOT Code Compilation", "CDS"]
tldr: "Leyden 리드 John Rose와 Netflix 성능 엔지니어 Martin Chalupa가 canary 배포를 training run으로 쓰는 Netflix의 AOT 캐시 운용 방식과, 체크포인트·캐시 관리·내부 들여다보기·AOT 코드 컴파일의 이식성 같은 과제를 개발자와 사용자 양쪽 시각에서 이야기한다."
---

## 한눈에 보기
Inside Java Podcast의 새 쇼 "Input/Output" 특별편으로, Nicolai Parlog가 Project Leyden 리드 John Rose와 Netflix 시니어 성능 엔지니어 Martin Chalupa를 함께 인터뷰한다. Netflix는 라이브 스트리밍을 시작하면서 시작 시간이 엔지니어링 전체의 핵심 과제가 되었고, 개발 경험을 바꾸지 않고도 효과를 내는 Leyden의 AOT 캐시를 택했다. 몇 시간에서 길게는 10시간 넘게 실제 트래픽을 받는 canary 배포가 training run이 되고, 거기서 만든 캐시를 S3로 프로덕션에 배포한다. John은 이것이 Leyden 팀이 기대한 이상적인 training 방식이라고 평가한다. 대화는 training의 time scale, 체크포인트 신호, 단계별 캐시(linear workflow), 캐시 내부 확인, 하드웨어 이식성을 포함한 AOT 코드 컴파일로 이어진다.

## 주요 내용
### Leyden의 역사와 현재 [01:05]
- Java는 동적이라 애플리케이션이 시작될 때마다 스스로를 구성하고, 그동안 JIT 컴파일 등 warm-up 작업을 한다. John은 이를 Java 전체의 "grand challenge"라 부른다.
- Mark Reinhold가 시작한 Leyden은 계산을 AOT로 앞당기거나 나중으로 미뤄 시작 경로에서 빼내는 것이 목표다. CDS(Class Data Sharing) 위에 쌓은 기술을 이제 "AOT"라는 이름으로 내세운다.
- 단계적으로 클래스 로딩 → 링킹 → 일부 클래스 초기화 → method profile 캐싱을 넣었고, Vladimir Kozlov가 "엄청나게 복잡한" AOT 코드 캐싱을 마무리하고 있다. 프로파일만으로도 독립적인 가치가 있다.

### Netflix의 동기와 canary 기반 training [06:17]
- 녹화 콘텐츠만 스트리밍하던 시절에는 부하 패턴이 예측 가능해서 시작 시간이 큰 문제가 아니었다. 라이브 스트리밍을 시작하면서 상황이 달라졌다.
- CDS는 일부 팀만 썼고, GraalVM native image는 성능은 좋지만 개발 경험이 달라 "더 이상 Java가 아니다". AOT 캐시는 개발 경험을 유지하면서 효과를 준다.
- training은 실제 고객 트래픽을 받는 후반 단계 canary에서 수행하고, 결과 캐시는 S3에 저장해 프로덕션으로 전달한다.
- John: 테스트 스위트는 프로덕션 동작을 정확히 예측하지 못한다. Rice's theorem에 따라 충분히 동적인 프로그램은 정적 분석으로 예측할 수 없으니 직접 돌려 봐야 한다("cats, not sheep"). 장기적인 목표는 VM이 스스로 canary를 돌리는 auto training이다.

### Time scale과 피크 성능 [15:43]
- Netflix canary는 비즈니스 측면의 안전성 검증 때문에 몇 시간, 길게는 10시간 넘게 돈다. AOT는 이 시간을 그대로 활용해 안정 상태에서 녹화한다.
- 애플리케이션마다 time scale이 1초부터 몇 시간까지 다르다. 그래서 Leyden은 고정 타이머를 쓰지 않고 클래스 초기화 속도(startup)와 JIT 작업량(warm-up)을 관찰해 휴리스틱을 맞춘다.
- 클래스 로딩·링킹 효과는 엔드포인트를 한 번씩만 호출해도 대부분 얻을 수 있다. 다만 profile과 코드 캐싱처럼 뒤 단계 최적화가 늘어날수록 긴 training run의 상대적 이점이 커진다.
- javac 같은 앱은 1만 번 반복해도 계속 빨라진다. 그 끝은 알 수 없고, 다른 작업으로 바뀌면 phase change로 일부 최적화가 버려진다.

### 체크포인트 신호와 jcmd [25:11]
- 새 jcmd 명령으로 training 인스턴스를 종료하지 않고 녹화를 끝내 AOT 캐시를 얻을 수 있다. 시간당 요청이 10건 정도인 스튜디오 애플리케이션처럼 canary가 어려운 경우나 테스트 환경 training에 특히 유용하다.
- Martin은 JVM이 "충분히 최적화됐다"고 판단하는 내부 지표를 볼 수 있기를 원한다. John은 -Xlog 옵션, JFR 이벤트, 특히 JIT 큐 길이를 언급했다.
- 체크포인트 기능은 Microsoft의 Matt Carter가 프로토타입을 만들어 기여했다(jcmd와 MXBean 두 방식). Spring Boot 쪽 요청이 계기가 된 "beautiful open source story"다. MXBean을 쓰면 프로세스 스스로 체크포인트 시점을 판단할 수 있다. John의 비유로는 종료 시점 체크포인트가 "부검"이고 이것은 "살아 있는 환자의 MRI"다.

### 단계형(linear) 워크플로와 캐시 관리 [34:36]
- 체크포인트를 더하는 "algebra"는 아직 없다. 대신 이전 체크포인트에서 출발해 다시 training하는 linear workflow를 연구 중이다. 현재 권장 방식은 이전 캐시를 버리고 처음부터 새로 training하는 것이다.
- Netflix는 원격 에이전트에서 하루 10만 개 JVM을 띄워 통합 테스트를 돌린다. Spring Boot 플랫폼 기본 캐시를 거쳐 CI용 캐시, 테스트 환경 캐시로 단계별로 쌓으면 곳곳에서 시간을 조금씩 줄일 수 있다.
- AOT 캐시를 jar, 소스, Javadoc처럼 Maven 저장소 아티팩트 옆에 함께 게시하는 아이디어가 나왔다.
- Netflix 프로덕션 흐름: 패키지는 불변으로 두고, 클러스터 이름으로 canary 여부를 판단해 캐시를 만들어 S3에 업로드한다. 시작할 때 클러스터 정보와 classpath가 맞는 캐시가 있으면 내려받아 쓴다.

### 캐시 들여다보기 [48:09]
- JDK 25부터 training 결과(AOT configuration)는 텍스트가 아니라 binary다. Martin은 JDK 버그 의심을 확인하려고 JDK 코드를 보고 바이너리 필드를 직접 세어야 했다.
- 포맷은 CDS 원저자 Ioi Lam이 10년 넘게 발전시켜 왔다. Red Hat의 Andrew Dinn 등이 AOT 캐시를 읽기만 하는 JVM을 띄워 -Xlog로 내용을 출력하는 도구를 만들고 있다.

### AOT 코드 컴파일과 하드웨어 이식성 [53:20]
- Netflix canary는 프로덕션과 구성이 같은 "쌍둥이"라 문제가 없지만, 테스트와 프로덕션 인스턴스 사양이 다른 애플리케이션에서는 이식성이 필요하다.
- John이 걱정하는 상황: AVX-512가 있는 큰 빌드 머신에서 training하고 1코어·1GB 저가 인스턴스에 배포하는 경우.
- 첫 구현은 machine sensing 인터록을 둔다. 다른 머신이면 캐시 전체나 코드 부분을 거부한다. 사실 JDK 25에서 stub(배열 복사 등 작은 어셈블리 코드)을 AOT 캐싱하면서 머신 호환성 감지를 미리 익혀 두었다. Andrew Dinn과 Ashu가 프로토타입을 만들었다.
- 장기적으로는 C 컴파일러의 `-march=native` 같은 방식과, AVX2나 AVX10 같은 표준 수준을 겨냥한 "portable" 모드 사이의 선택이 될 것이다. assembly phase에서 하드웨어 정보를 속이면 클래스 초기화 등 실제 코드가 돌다가 크래시가 나므로, 컴파일러만 속이는 cross compilation이 필요하다. JIT이 여러 API로 CPU 정보를 얻고 있어 이를 막기가 어렵다.

## 인상적인 포인트
- John은 Martin의 JavaOne 발표 "Drawing the rest of the owl"을 두고 Leyden 팀이 "dancing in the aisles" 했다며 실전 적용 사례를 반겼다.
- "These things are cats, not sheep": 동적인 Java 애플리케이션은 예측할 수 없으니 실제로 돌려 보고 관찰하는 수밖에 없다는 Leyden의 기본 철학이다.
- AOT 코드 캐싱은 JDK 25의 stub 캐싱으로 사실상 "0.00001 버전"이 이미 출시되어 있다. John은 이를 Leyden 팀 자체의 canary라고 표현했다.
- Netflix는 원격 통합 테스트에서만 하루 약 10만 개 JVM을 띄운다. 짧게 사는 JVM에서도 조금씩 줄인 시간이 큰 규모로 쌓인다.

## 실무 적용 포인트
- 가능하면 canary처럼 실제 트래픽을 받는 환경을 training run으로 쓰고, 그렇지 않다면 모든 엔드포인트를 한 번씩 호출하는 것만으로도 클래스 로딩·링킹 이득의 상당 부분을 얻을 수 있다.
- 새 jcmd 명령이나 MXBean으로 프로세스를 종료하지 않고 원하는 시점에 AOT 캐시를 뽑을 수 있다. 녹화 시점은 JFR이나 -Xlog의 JIT 큐 길이를 참고한다.
- 캐시를 불변 패키지 밖에 두고 클러스터 이름과 classpath를 키로 저장·조회하는 Netflix 방식(S3 등)을 참고한다.
- 빌드·training 머신과 배포 머신의 CPU 사양이 다르면 앞으로 나올 AOT 코드 캐시가 거부될 수 있다. 가능하면 배포 환경과 같은 사양에서 training한다.
