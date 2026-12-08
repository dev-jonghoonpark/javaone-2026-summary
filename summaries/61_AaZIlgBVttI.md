---
index: 61
id: AaZIlgBVttI
title: "Java Next - Live Stream from JavaOne 2026"
title_ko: "Java Next: JavaOne 2026 라이브 스트림 (둘째 날)"
speakers: ["Nicolai Parlog (Oracle)", "Stefan Johansson (Oracle)", "Per-Åke Minborg (Oracle)", "Joe Di Pol (Oracle)", "Aurelio Garcia-Ribeyro (Oracle)", "Brian Goetz (Oracle)", "Ken Hester (NVIDIA)", "Corey Nolet (NVIDIA)", "Mikael Vidstedt (Oracle)"]
type: other
category: keynote
tags: ["JDK 26", "PEM Encoding", "Structured Concurrency", "G1", "Lazy Constants", "Helidon", "Project Leyden", "Java Management Service", "JavaFX", "Carrier Classes", "Project Amber", "HAT", "Project Detroit"]
tldr: "JavaOne 2026 둘째 날 라이브 스트림으로, JDK 26의 PEM API·structured concurrency·G1 처리량 개선·Lazy Constants부터 Helidon의 OpenJDK 이관, Leyden 현황, JMS·JavaFX 지원, Brian Goetz의 carrier class 구상, NVIDIA의 GPU 전략, 재가동된 Project Detroit까지 Java의 현재와 다음을 훑는다."
---

## 한눈에 보기
Nicolai Parlog가 진행한 약 2시간 30분짜리 "Java Next" 라이브 스트림이다. 앞부분은 JDK 26 기능 설명(PEM 인코딩, structured concurrency)과 G1, Lazy Constants 담당 엔지니어 인터뷰로 지금 막 출시된 Java를 다루고, 중반에는 Helidon 4.4와 OpenJDK 이관 계획, Project Leyden의 AOT cache 현황, Java Management Service와 JavaFX 상용 지원을 소개한다. 후반은 더 먼 미래 이야기로, Brian Goetz가 Project Amber의 carrier class 두 번째 제안이 왜 "분해 가능성"에만 집중하게 됐는지 설명하고, NVIDIA 엔지니어들이 Babylon/HAT 기반 GPU 가속을 이야기하며, Mikael Vidstedt가 V8과 CPython을 Java에서 쓰게 해 주는 Project Detroit의 재가동을 알린다. 전체적으로 플랫폼은 6개월 주기로 꾸준히 개선되고 있고, 큰 기능일수록 preview와 피드백으로 반복해 다듬는다는 메시지가 일관되게 흐른다.

## 주요 내용
### JDK 26 기능: PEM 인코딩과 structured concurrency [00:00]
- PEM API(JEP 524, preview): PEMEncoder.of()로 인증서·키를 PEM 문자열로, PEMDecoder로 역변환. 불변·thread-safe·재사용 가능
- 디코딩 결과 타입 DEREncodable은 sealed 인터페이스라 switch 패턴 매칭으로 전부 처리 가능. 기대 타입을 클래스로 지정하는 decode 오버로드, InputStream 오버로드, 암호화/복호화, 커스텀 provider 지원. JDK에 전용 타입이 없는 객체는 JDK 25의 PEMRecord에서 이름이 바뀐 PEM 레코드(type, Base64 내용, leading data)로 반환
- Structured concurrency(JDK 26에서 6번째 preview): "실행 흐름이 갈라지면 같은 코드 블록에서 다시 합쳐진다"는 원칙. Martin Sústrik과 Nathaniel J. Smith의 블로그 글에서 나온 아이디어
- StructuredTaskScope를 try-with-resources로 열고 fork → join. virtual thread가 부모-자식 관계를 가져 thread dump에 드러나고, 향후 디버거에서도 스레드 간 탐색이 가능해지기를 기대
- JDK 25에서 결과·오류 정책을 담당하는 Joiner 도입(allSuccessful, awaitAll, anySuccessful 등). JDK 26에서는 커스텀 joiner에 onTimeout이 추가됨. 설정은 UnaryOperator로 이름·timeout·thread factory 지정. 취소는 interrupt로 전달되므로 InterruptedException 처리가 중요
- ScopedValue 범위 안에서 scope를 열면 fork된 모든 스레드가 값을 그대로 읽을 수 있음. JDK 27 정식화를 위해 실사용 피드백 요청

### G1 처리량 개선 (Stefan Johansson) [16:30]
- JDK 9에서 G1이 기본 GC가 된 것은 Java를 지연 시간 중심으로 옮긴 결정. 약점은 Parallel 대비 처리량이고, 원인은 더 무거운 write barrier
- 카드 테이블: 512바이트당 1바이트로 old → young 참조를 기록해 전체 old 영역 스캔을 피함. G1은 리전 간 참조 필터링과 concurrent refinement(remembered set 갱신) 때문에 barrier가 더 큼
- JEP 522(JDK 26): 애플리케이션 스레드와 refinement 스레드 간의 세밀한 동기화를 없애고 카드 테이블을 두 개로 운용. 하나가 차면 handshake로 테이블을 교체. 추가 메모리는 힙의 약 0.2%이고 큐 구조가 사라져 오히려 줄기도 함. 설정 없이 처리량 향상
- JEP 523: 단일 CPU나 작은 힙처럼 지금은 Serial이 선택되는 환경에서도 G1을 기본으로 만드는 작업. Serial/Parallel 제거는 결정된 바 없음

### Lazy Constants (Per-Åke Minborg) [33:30]
- final 필드는 최적화되지만 초기화를 앞당겨 시작이 느려지고, mutable 필드는 늦출 수 있지만 JVM이 상수로 다룰 수 없다는 긴장을 해소하는 것이 목표
- 직접 만든 double-checked locking 기반 lazy 구현의 문제: volatile 누락 위험, null 반환 시 재계산, 인라이닝 예산 낭비, 재귀 호출, supplier가 계속 참조됨, 예외 처리 정책 부재, constant folding 불가
- LazyConstant.of(supplier): null 비허용(필요하면 Optional), 예외 시 오류 상태로 전환해 "최대 한 번"만 호출(JDK 26 이후 개선, 보안상 전체 스택 트레이스는 저장하지 않음), acquire/release 의미론, 재귀 감지, 사용한 supplier 해제, 진짜 상수로 constant folding
- 내부는 부트스트랩 클래스 로더 클래스에만 효과가 있는 @Stable 기반
- lazy map(키를 미리 선언, 값은 레시피만), lazy list(Fibonacci를 선형 시간으로), 다음 JDK용 lazy set(소수 판정 결과까지 constant fold). 키를 미리 정해야 하는 이유는 무한·가변 구조의 복잡도
- Stable Values에서 이름이 바뀌며 preview 중이며, 리스트·맵은 정식화될 수 있음. 명령형 사용을 위한 새 API도 준비 중

### Helidon 4.4 (Joe Di Pol) [51:00]
- Helidon SE(fluent 명령형 API)와 Helidon MP(MicroProfile, Jakarta EE Core Profile 기반) 두 스타일 제공. JDK 기능을 빠르게 채택하는 것이 원칙
- Helidon 4에서 Netty 기반 비동기 서버를 버리고 virtual thread 기반 웹 서버를 새로 작성. 요청 하나에 virtual thread 하나로 블로킹해도 됨. "No drama" — 높은 처리량과 예측 가능한 지연
- LangChain4j 통합: 설정만으로 provider·모델 정의, 비동기 API를 Java Stream 기반 블로킹 API로 변환. 4.4에서 agentic API 지원과 MCP 서버 작성 지원 추가
- 키노트에서 Helidon을 OpenJDK 산하 프로젝트로 옮기고 tip-and-tail 릴리스 모델을 채택하겠다는 의향 발표(JDK에 포함되는 것은 아님). preview 기능은 컴파일한 JDK 버전에서만 실행되는 제약 때문에 채택이 어려움
- SE API 위에 컴파일 타임 소스 생성 방식 어노테이션을 preview로 추가 중(바이트코드 조작 없음)

### Project Leyden 업데이트 [1:05:23]
- 목표는 빠른 시작, 짧은 warm-up, 작은 footprint. startup은 실행부터 첫 유용한 작업까지, warm-up은 그 이후 최고 성능 도달까지
- training run → assembly → production run의 3단계(앞 두 단계를 합친 단축 옵션 존재). 캐시는 런타임 결정을 대체하지 않고 같은 결정을 미리 준비해 두며, 애플리케이션 데이터는 담기지 않음
- JDK 25: AOT class loading & linking(Spring PetClinic에서 시작 시간 최대 40% 단축, 캐시 약 130MB), method profiling(추가로 약 20% 단축)
- JDK 26: 캐시 객체 streaming으로 ZGC를 포함한 모든 GC에서 AOT cache 사용 가능. 콜드 디스크에서도 힙 초기화가 막히지 않지만 warm start는 느려지고 CPU 코어가 필요한 트레이드오프
- Leyden EA 빌드는 최대 약 70% 개선. 제약: 같은 JDK·아키텍처·OS, 일관된 class path/module path, 바이트코드를 바꾸는 JVMTI agent 사용 시 캐시 무시(오류는 아님)
- 다음 작업: AOT 코드 컴파일(JEP 초안, 최적화 수준과 이식성 트레이드오프), 프레임워크가 제공하는 캐시 위에 쌓는 iterative training, 캐시 내용 검사성 개선

### Java Management Service와 JavaFX (Aurelio Garcia-Ribeyro) [1:20:01]
- JMS는 대규모 환경에서 어떤 Java 런타임이 어디서 무엇에 쓰이는지 파악하고 업데이트를 돕는 서비스. 아무도 안 쓰는 Java 8을 계속 패치하던 고객 사례
- 기본 기능(런타임 발견, 업데이트 필요 여부)은 누구나 무료. 에이전트를 설치하면 OCI 백엔드로 데이터 전송, OCI free tier로 프로덕션 사용 가능
- 고급 기능: 로드된 서드파티 라이브러리를 NIST 취약점 목록과 대조, JDK 17→25 같은 마이그레이션 시 제거·deprecated API 분석. OCI 사용자 또는 Java SE 구독자 대상
- JDK가 스스로 외부와 통신하지는 않음. usage tracker, JFR 암호화 이벤트 같은 기존 기능의 결과를 에이전트가 수집
- 무료 라이선스 기간이 끝난 Oracle JDK도 JMS 토큰으로 curl 다운로드 가능
- 키노트 발표: JavaFX를 Java SE 구독자 대상 지원 컴포넌트로 복귀(Java Verified Portfolio). Oracle JavaFX 26과 25 제공, premier support 기간(5년) 동안 지원

### Carrier classes와 Amber의 미래 (Brian Goetz) [1:38:41]
- 패턴 매칭 흐름이 사실상 완성되어 Amber는 다음 과제로 이동. 1월 amber-dev 메일링 리스트에 carrier class 제안을 올렸고 곧 수정안을 냈으며, 아직 JEP 단계는 아님
- "클래스도 레코드 헤더를 가질 수 있나"라는 질문에는 해석이 6~7가지. 생성 가능성까지 약속하면 레코드만큼 제약이 강한 "거의 레코드"를 재발명하게 됨
- 첫 제안: 외부 계약(분해·생성·완전한 상태 기술)에 필드 연결 modifier까지 넣었으나 Lombok식 마법과 보일러플레이트 감소에 치우친다는 판단
- 두 번째 제안: 클래스(및 인터페이스) 헤더의 component 목록은 "이 형태로 분해 가능하다"는 API 선언. 같은 이름·타입·순서의 생성자가 있으면 canonical constructor로 간주해 reconstruction과 marshalling(직렬화 2.0)을 가능하게 함
- 레코드에서 클래스로 바꿀 때의 두 절벽 중 의미론적 절벽(패턴 매칭 불가)을 먼저 해결하고, 보일러플레이트 절벽(equals/hashCode, 필드 매핑)은 나중에 별도 기능으로 처리. 해결 못 해도 "minor sadness"
- 레코드 reconstruction(JEP 468)을 미뤄 온 이유는 클래스로 확장할 경로에 대한 확신이 필요했기 때문. 현재 생성자 호출에 가까운 문법과 with 블록에서 지역 변수를 바꾸는 문법 두 가지를 놓고 논의 중

### NVIDIA의 Java GPU 비전 (Ken Hester, Corey Nolet) [1:55:24]
- 약 3년간 Java 아키텍트들과 협력해 Babylon code reflection과 HAT로 Java 코드를 직접 GPU 가속. 무어의 법칙 한계 이후 대규모 연산은 GPU로
- 정형 데이터는 cuDF(Apache Spark, Presto 가속), 비정형 데이터는 cuVS(벡터 검색)를 각 데이터베이스와 벡터 DB에 통합. RAG에서는 정형 필터 후 의미 검색을 하는 경우가 많음
- Java 스택에 zero-copy 데이터 지원을 넣었고, CPU 간 스레드 배치로 생기는 지터를 affinity 재설정으로 해결. 호스트/GPU 메모리 계층은 API로 추상화하되 개발자도 알아야 함
- 50쪽 문서보다 500줄 코드 샘플로 소통. NVIDIA는 이제 하드웨어보다 소프트웨어 엔지니어가 두 배 많은 회사

### Project Detroit (Mikael Vidstedt) [2:12:04]
- 2018년경 OpenJDK에 있다가 중단된 프로젝트를 재가동(최근 프로젝트 재개 투표). Java에서 JavaScript, Python 같은 외부 스크립트를 실행하는 것이 목표. 이름은 V8 엔진에서 연상한 자동차 도시
- Nashorn처럼 JavaScript 엔진을 직접 구현하면 표준을 따라가는 데 큰 비용이 들어, 업계 표준 엔진(V8, CPython)을 재사용하고 브리지는 최소한으로 유지
- javax.script(java.scripting 모듈) API의 백엔드로 구현. bindings로 변수를 넘기고 Java 콜백도 호출 가능. V8은 C++ 헤더를 브리징하고, CPython은 C 인터페이스라 Panama jextract 활용
- Python은 버전마다 C API가 달라 3.12/3.13/3.14별 아티팩트가 필요하고 OS에 설치된 Python을 사용. V8은 번들 예정. JDK에 포함하지 않고 별도 아티팩트(예: Maven)로 배포해 JDK 버전과 독립
- 코드는 OpenJDK GitHub에 공개되어 직접 빌드 가능하며, Oracle 내부 팀들이 써 보고 잘 동작한다고 보고. 향후 EA 바이너리 예정

## 인상적인 포인트
- Stefan Johansson: G1의 새 카드 테이블은 힙의 약 0.2% 메모리로 동기화를 없애 처리량을 올린다는 트레이드오프
- Brian Goetz: "Your first idea always sucks... your second idea also sucks" — 언어 설계는 대여섯 번 반복해야 겨우 괜찮아진다는 고백
- Joe Di Pol: virtual thread 기반 웹 서버 재작성은 "bet the farm" 결정이었고 결과는 "no drama"
- Leyden: Spring PetClinic에서 class loading & linking만으로 시작 시간 최대 40% 단축, EA 빌드에서는 최대 약 70%

## 실무 적용 포인트
- JDK 26으로 올리면 설정 변경 없이 G1 처리량 개선(JEP 522)을 얻고, ZGC를 쓰는 서비스도 AOT cache를 적용해 볼 수 있음
- 직접 짠 double-checked locking lazy 초기화는 LazyConstant(preview)로 대체를 검토하고, ThreadLocal 대신 ScopedValue와 structured concurrency 조합을 실험해 피드백하기
- 인증서·키 PEM 처리를 직접 Base64로 하고 있다면 PEMEncoder/PEMDecoder와 sealed 타입 switch로 정리
- 대규모 Java 런타임 관리가 필요하면 JMS 무료 기능으로 런타임 인벤토리부터 파악하고, Java 안에서 JavaScript/Python을 써야 한다면 Project Detroit를 빌드해 평가
