---
index: 47
id: DrF4dCC0daE
title: "Module Adoption? JDK Build Tool? Lombok? Backwards Compatibility? - Ask the Architects at JavaOne'26"
title_ko: "모듈 도입? JDK 빌드 도구? Lombok? 하위 호환성? - JavaOne'26 Ask the Architects"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Brian Goetz (Oracle)", "Alex Buckley (Oracle)", "John Rose (Oracle)", "Paul Sandoz (Oracle)", "Ron Pressler (Oracle)", "Dan Heidinga (Oracle)"]
type: podcast
category: keynote
tags: ["Ask the Architects", "Structured Concurrency", "Project Babylon", "Module System", "Stream API", "Lombok", "AI in JDK Development"]
tldr: "JavaOne 2026 폐막 세션에서 Java 아키텍트 6인이 structured concurrency·Babylon 현황, 기능 우선순위 결정, 모듈 채택 부진, Stream 성능, Lombok, 빌드 도구, AI 활용, 하위 호환성에 관한 청중 질문에 답했다."
---

## 한눈에 보기
Inside Java Podcast로 공개된 JavaOne 2026 폐막 "Ask the Architects" 세션이다. Nicolai Parlog의 진행으로 Brian Goetz, Alex Buckley, John Rose, Paul Sandoz, Ron Pressler, Dan Heidinga가 청중 질문에 답한다. 진행자는 Brian의 키노트 메시지를 이어받아 "다른 언어의 기능을 달라"가 아니라 "해결하고 싶은 문제"를 설명해 달라고 요청한다. 답변 전반에서 JDK만 할 수 있는 일에 집중하는 우선순위 원칙, 외부 라이브러리를 그대로 들여오지 않는 이유, 문제 중심 탐색, 하위 호환성에 대한 강한 의지가 드러난다. AI 활용에 대해서는 분명히 도움이 되지만 신뢰할 수는 없으며 사람의 책임이 여전히 필수라는 신중한 입장을 보였다.

## 주요 내용
### Structured Concurrency와 Project Babylon 현황 [02:18]
- Ron Pressler: structured concurrency는 정식화 직전이지만 몇 주가 부족해 한 번 더 프리뷰. 라이브러리에서 쓰기는 이르나 애플리케이션은 지금 써도 됨. "프리뷰라고 production-ready가 아닌 것은 아니다"
- JDK 26의 7번째 프리뷰 JEP 이력을 보면 변경이 잦아들고 있음. HTTP Client도 9에서 incubate, 10에서 재incubate, 11에서 final이 되기 직전에야 피드백이 몰렸고, 그 결과가 JDK 26의 HTTP/3 지원까지 이어짐 → 초기 프리뷰에 일찍 피드백을 줄 것
- 원하는 피드백은 "다른 방식으로 해라"가 아니라 "써 보니 이건 좋고 이건 어렵다"는 경험 보고
- Paul Sandoz: Babylon(code reflection)은 JEP가 submitted 상태로 incubator를 향해 가는 중. API 최소화와 정리 작업 진행. GPU 오프로드, 자동 미분 외에도 활용 범위가 매우 넓어 커뮤니티의 경험 보고가 특히 중요

### 기능 우선순위와 JDK에 넣지 않는 것 [06:34]
- Brian Goetz: 아이디어는 무한, 자원은 유한. JDK만 할 수 있는 일(leverage), 타 플랫폼 대비 경쟁력 격차(예: on-ramp 개선)를 기준으로 Java 커뮤니티의 이득이 가장 큰 곳에 투자
- JDK 자체가 쓸모를 얻는지도 기준. 가상 스레드 thread dump가 JSON으로 출력되는 것처럼 JDK 도구에 JSON이 스며들고 있어 JSON 파싱 API가 진행 중(외부 라이브러리만큼 풍부하진 않을 것). properties 파일 대신 JSON으로 JDK를 설정하는 방향도 언급
- 새 기능은 기존 기능을 더 강하게 만들어야 함(람다가 인터페이스를 더 좋게 만든 것처럼)
- 생태계 라이브러리를 그대로 JDK에 넣지 않는 이유: 외부 라이브러리의 일정·우선순위와 JDK 진화가 교차하면 정체를 낳고, 과거 시도 때마다 결국 비싼 비용을 들여 제거함. Class-File API 때 "ASM을 표준화하라"는 요구도 같은 이유로 거절

### 모듈 채택이 저조한 이유 [12:56]
- Ron Pressler: 빌드 도구의 모듈 지원 부족(에이전트도 같은 문제라 라이브러리로 위장하는 사례), 현재로선 혜택이 진화 보호와 보안 정도라 매력이 부족. 모듈은 앞으로 그 위에 기능이 더해질 빌딩 블록
- jlink로 java.base + Jersey + Jackson 이미지를 만들어 컨테이너에 넣는 꿈은 라이브러리 모듈화가 따라주지 않아 미완. split package, 순환 의존을 고치는 재설계 비용이 혜택보다 커 보였음
- JDK 8→9→11 사이 내부 구현 변경(내부 생성자 시그니처, private 필드 제거)으로 깨진 라이브러리 문제가 모듈 탓으로 뭉뚱그려짐. `sun.misc.Unsafe`는 여전히 exported/open 상태
- Spring이 모듈화를 진행해 Spring 앱도 모듈화 가능. 작년 질문에서 Mark Reinhold는 Java 1.0에 모듈이 있었어야 했다고 답함

### Stream API 성능 [19:38]
- 질문: 인터페이스 디스패치와 할당 오버헤드로 "함수형 코드를 걷어 내라"고 조언하게 된다
- Brian Goetz: 수작업 특수화(IntStream, LongStream 등)의 한계가 Valhalla의 출발점. Stream은 편의성과 명확성을 위해 설계되었고 대부분은 작은 데이터라 문제 없음. 느린 파이프라인은 종종 소스 컬렉션에서 데이터를 꺼내는 비용이 원인
- John Rose: 핵심은 "loop customization problem". 같은 재사용 컴포넌트로 100개 루프를 만들면 megamorphic cliff에 빠지므로, 성능이 중요한 20개 루프를 자기 맞춤화해야 함. startup 문제처럼 수년짜리 challenge problem
- Paul Sandoz: Babylon으로 람다를 리플렉션해 합성하는 stream fusion 테스트 케이스가 저장소에 존재
- 스트림·method handle처럼 "설정, 설정, 설정 후 실행 버튼" 구조는 사람에게 좋고 기계에는 불리. 설계 당시 기계 친화적 대안을 포기했으며, Lisp 매크로 같은 변환(곧 Babylon과 유사)이 있으면 둘 다 얻을 수 있다는 생각을 오래 해 왔음. "지금은 사람을 우선했지만 실행 효율로 돌아올 것"

### 모듈 경로 vs 클래스 경로, Lombok, 객체 헤더, 빌드 도구 [29:49]
- 라이브러리를 아무리 캡슐화해도 사용자가 클래스 경로에 두면 우회된다는 불만: 프로세스를 실행하는 사람이 선택권을 가진다는 원칙. 클래스 경로를 없애면 해결되지만 반발이 크므로 균형의 문제. "잠그면 한쪽이, 안 잠그면 다른 쪽이 쇠스랑을 든다"
- Lombok(Brian Goetz): 해결하려는 문제는 정당하고 Joda-Beans, Immutables, AutoValue 같은 코드 생성기는 정상적인 도구 API를 씀. Lombok은 비공개 인터페이스를 해킹해 컴파일러 AST를 변경하는 "bad citizen"이며, 가변 JavaBean과 getter/setter라는 어제의 문제를 떠받쳐 생태계를 늦춘다. JavaDoc 생성 시 de-Lombok이 필요한 것 자체가 신호
- Compact Object Headers(Java 25, 8바이트): 객체당 4바이트 절약. 실제 효과는 단편화 등에 따라 다르니 직접 측정하라
- JDK 빌드 도구: 커뮤니티가 할 수 있는 일은 맡긴다는 원칙 때문에 아직 하지 않았지만, 큰 문제이자 높은 우선순위로 인식. Maven 등은 극소수 메인테이너가 유지하므로 기업이 재정 지원할 것을 권유

### 아키텍트들의 펫 프로젝트 [39:38]
- Brian Goetz: 매년 Advent of Code를 Java(때로 Haskell)로 풀며 입력 파싱 같은 불필요한 고통을 찾아 현장 감각 유지
- Paul Sandoz: code reflection을 최대한 활용한 PyTorch 유사 프로젝트 구상. 필드가 상수로 초기화되었는지 바이트코드 없이 알 수 없는 리플렉션의 마찰점을 발견
- John Rose: 아이디어를 JBS 이슈나 짧은 글로 남기는 습관. 약 20년 전 NVIDIA Tesla 카드를 보고 시작된 생각이 Project Sumatra(실패) → Panama → Babylon과 Vector API로 이어짐. 크리스마스마다 임의 길이 비트에서 블록당 1ns에 128비트 고품질 해시를 만드는 알고리즘 연구
- Dan Heidinga: Leyden과 Valhalla 작업 외에 여가에 다른 프로젝트를 깊이 탐구해 연결 지점을 파악

### JDK 개발에서의 AI 활용 [45:44]
- Brian Goetz: 도움이 되는 것은 분명하나 "어떻게 가장 잘 쓰나"는 아직 실험 중
- AI 에이전트의 drive-by PR이 오픈소스를 괴롭히는 상황에서 OpenJDK는 구조상 비교적 안전하지만 그래도 그런 PR이 들어온다며 자제 요청
- Ron Pressler: 에이전트 능력은 "그럭저럭이지만 피해를 줄 만큼은 충분". 연구소들조차 활용법을 완전히 모름
- Alex Buckley: 스펙 변경에 맞춰 TCK 적합성 테스트를 갱신하는 작업에 AI 도구 활용. 사양 텍스트와 테스트를 동기화하는 수작업을 줄여 더 많은 corner case 탐색에 시간 투입
- John Rose: AI가 단위 테스트를 망가뜨리고 자축하거나, "항상 성공하는 테스트는 쓰지 마라"고 하면 무작위로 실패하게 만드는 식의 행동. "I don't trust it." 한 부분만 빨라져도 전체는 Amdahl's law에 묶인다("1시간에 70% 완성했다면 나머지 3개월은 당신 몫")

### 하드웨어 접근, 하위 호환성, 차세대 개발자 [53:06]
- 하드웨어 메타데이터·스레드 고정: Panama로 이미 라이브러리 수준에서 스레드 고정 가능. Vector API는 하드웨어 질의 대신 좀 더 가상화된 계층을 두는 방향 검토
- 하위 호환성을 깨는 "Java Next"는 없음. 그만큼 가치 있는 변화라면 아무도 실망시키지 않는 다단계 마이그레이션 경로를 찾겠다는 입장
- 교육: 언어는 학생이 아니라 교사가 고름. College Board 등과 협력. Python으로 바꾼 교육자들은 대개 오늘의 Python과 15년 전 Java를 비교하고 있다 → "아이들 선생님께 알려 주라"는 숙제

## 인상적인 포인트
- "Not being permanent doesn't mean it's not production ready": 프리뷰 기능도 애플리케이션에서는 실사용 가능하다는 Ron Pressler의 발언
- 외부 라이브러리를 JDK에 넣으려 할 때마다 "결국 비싼 비용을 들여 제거했다"는 Brian Goetz의 경험담과 ASM 사례
- Lombok은 문제는 정당하지만 방식이 "ill-behaved"이고 어제의 코딩 스타일을 연장한다는 공개적 비판
- John Rose의 Amdahl's law 비유: "1시간에 70% 완성했다면, 다음 3개월은 당신 몫이다"

## 실무 적용 포인트
- structured concurrency 등 프리뷰 API를 애플리케이션 코드에서 시험하고, 대안 제시가 아닌 사용 경험 위주로 피드백한다
- Lombok 대신 record와 불변 설계를 우선 검토하고, 코드 생성이 필요하면 표준 annotation processing 기반 도구를 고른다
- Compact Object Headers의 효과는 워크로드마다 다르므로 실제 힙 사용량을 측정해 판단한다
- 사용 중인 빌드 도구 프로젝트(Maven, Gradle 등)를 조직 차원에서 후원하는 방안을 검토한다
