---
index: 61
id: AaZIlgBVttI
title: "Java Next - Live Stream from JavaOne 2026"
title_ko: "Java Next: JavaOne 2026 라이브 스트림 (둘째 날)"
speakers: ["Nicolai Parlog (Oracle)", "Stefan Johansson (Oracle)", "Per-Åke Minborg (Oracle)", "Joe Di Pol (Oracle)", "Aurelio Garcia-Ribeyro (Oracle)", "Brian Goetz (Oracle)", "Ken Hester (NVIDIA)", "Corey Nolet (NVIDIA)", "Mikael Vidstedt (Oracle)"]
type: other
category: keynote
tags: ["JDK 26", "Structured Concurrency", "G1", "Lazy Constants", "Project Leyden", "Helidon", "Carrier Classes", "Project Detroit"]
tldr: "JavaOne 2026 둘째 날 라이브 스트림. JDK 26의 PEM API·structured concurrency·G1 처리량 개선·Lazy Constants에서 시작해 Helidon의 OpenJDK 이관, Leyden AOT cache 현황, JMS·JavaFX 지원, Brian Goetz의 carrier class 재설계, NVIDIA의 GPU 전략, 다시 시작된 Project Detroit까지 Java의 현재와 다음 단계를 다룬다."
---

## 개요

JavaOne 2026 둘째 날(3월 18일)에 Nicolai Parlog가 진행한 약 2시간 30분 분량의 "Java Next" 라이브 스트림이다. 첫날 스트림이 Java 26 출시와 오프닝 키노트, 셋째 날이 커뮤니티 키노트였다면, 둘째 날은 플랫폼 개발이 지금 어디까지 왔는지를 깊이 파고드는 날이다. Nicolai는 슬라이드 발표와 스튜디오 대담을 번갈아 진행하며 Oracle Java Platform Group 엔지니어들과 외부 게스트(NVIDIA)를 차례로 불러낸다.

흐름은 크게 셋으로 나뉜다. 앞부분은 막 출시된 JDK 26 이야기다. Nicolai가 PEM 인코딩 API와 structured concurrency를 직접 설명하고, Stefan Johansson이 G1의 write barrier 동기화를 줄여 처리량을 끌어올린 JEP 522를, Per-Åke Minborg가 IDE 데모로 Lazy Constants를 설명한다. 중간에는 생태계와 운영 이야기가 이어진다. Joe Di Pol의 Helidon 4.4와 OpenJDK 이관 계획, Nicolai의 Project Leyden 현황 정리, Aurelio Garcia-Ribeyro의 Java Management Service와 JavaFX 상용 지원 복귀 소식이다. 후반은 더 먼 미래다. 미리 녹화한 Brian Goetz와의 대담에서 Project Amber의 carrier class 제안이 왜 두 번째 안에서 "분해 가능성(deconstruction)"에 집중하게 됐는지 듣고, NVIDIA의 Ken Hester와 Corey Nolet이 Babylon·HAT 기반 GPU 가속을 설명하며, 마지막으로 Mikael Vidstedt가 V8과 CPython을 Java에서 쓰게 해 주는 Project Detroit의 재가동을 알린다.

전체를 관통하는 메시지는 두 가지다. 하나는 Java가 6개월 주기로 성능(G1, Leyden), 표현력(Amber), 안전한 추상화(Lazy Constants, structured concurrency)를 꾸준히 쌓아 가고 있다는 것이다. 다른 하나는 큰 기능일수록 preview와 커뮤니티 피드백을 거쳐 여러 번 고쳐 쓴다는 점이다. Brian Goetz는 이를 "첫 아이디어는 늘 별로고, 두 번째도 별로다"라는 말로 요약한다.

## JDK 26: PEM 인코딩 API [00:00]

![PEM이 이메일을 넘어 어디에 쓰이는지 정리한 슬라이드](../slides/61_AaZIlgBVttI/00m50s.jpg)

PEM(Privacy-Enhanced Mail)은 키나 인증서 같은 암호화 객체를 사람이 읽을 수는 없어도 전송은 가능한 텍스트로 표현하는 형식이다. 원래 이메일로 주고받으려고 만들었지만 지금은 훨씬 넓게 쓰인다. GitHub에 공개키를 붙여 넣을 때 쓰는 것도 PEM이고, 슬라이드에 따르면 인증 기관, OpenSSL 같은 암호화 라이브러리, 보안에 민감한 애플리케이션, YubiKey 같은 하드웨어 인증 장치, 그리고 일반 애플리케이션까지 다룬다. 그러니 Java가 이를 직접 처리해 주면 편하다.

예전에도 할 수는 있었다. 인코딩하려면 객체를 바이너리로 만들고, Base64로 인코딩한 뒤, 앞뒤에 맞는 BEGIN/END 블록을 붙이면 된다. 우아하지는 않아도 할 만했다. 디코딩은 더 번거롭다. 바이너리를 얻은 뒤 그게 어떤 종류의 객체인지 알아내야 하고, 객체마다 형식이 다르며 파라미터가 섞여 있기도 하다. JDK에 재료는 다 있지만 조립하기가 귀찮았다.

PEM API(JEP 524, preview)는 이 과정을 단순하게 만든다.

- **인코딩**: `PEMEncoder.of()`로 인코더를 얻고, 인증서나 키를 넣으면 PEM 문자열이 나온다.
- **디코딩**: 반대쪽에서 `PEMDecoder`를 만들어 문자열을 디코딩하면 `DEREncodable` 타입 객체가 돌아온다. 원래 객체와 디코딩 결과는 같다(equal). Nicolai는 JDK 26 기준 이름이 `DEREncodable`이지만 바뀔 수도 있다고 덧붙였다.
- 인코더와 디코더는 **불변이고 thread-safe하며 재사용할 수 있다**. HTTP Client API나 Java 8의 date-time API처럼 최근 JDK API가 기본으로 갖추는 성질이다.

인코딩 가능한 타입 목록은 대부분 암호화 객체이고, 마지막 하나만 성격이 다른 `PEM` 타입이다. 디코딩 방식은 상황에 따라 고를 수 있다.

- 기대하는 타입을 확실히 알면(예: 반드시 인증서여야 함) 문자열과 함께 클래스를 넘기는 `decode` 오버로드를 쓴다. 해당 타입 인스턴스가 바로 나오고, 다른 타입이면 예외가 난다.
- 여러 종류를 받아야 하면 `switch`나 `instanceof`를 쓴다. `DEREncodable`은 **sealed 인터페이스**라 허용된 구현 타입이 정해져 있어서 패턴 매칭 switch가 exhaustive해진다. 경우를 빠뜨리면 컴파일 에러가 난다. 처리할 수 있는 몇 가지 타입만 다루고 default 분기에서 예외를 던지는 식으로 쓸 수 있다. data-oriented programming 스타일이 여기서도 그대로 통한다.
- 보안 코드에서는 InputStream을 많이 쓰므로 문자열 대신 **InputStream을 받는 오버로드**도 있다.

JDK에 전용 타입이 없는 암호화 객체는 `PEM` 인스턴스로 돌아온다. JDK 25에서는 `PEMRecord`였던 것이 JDK 26에서 `PEM`으로 이름이 바뀌었다. 세 가지 정보를 담은 record다. 헤더 텍스트에 해당하는 type, Base64로 인코딩된 본문, 그리고 앞쪽에 있을 수 있는 leading data다.

암호화도 지원한다. char 배열에 담은 비밀번호를 인코더의 `withEncryption`, 디코더의 `withDecryption`에 넘기면 되고, 커스텀 파라미터나 커스텀 암호화 provider도 지정할 수 있다. 필요하면 꽤 깊게 설정할 수 있는 구조다.

## Structured Concurrency: 왜 이런 모양인가 [06:11]

Nicolai는 API를 보여 주기 전에 structured concurrency가 왜 지금 모양이 됐는지부터 짚는다.

**지금의 동시성 코드.** `CompletableFuture`를 예로 들면, 작업을 executor service에 제출해 future를 받고, 후속 작업은 코드 어디서든 이어 붙이며, 결과는 또 다른 곳에서 기다린다. 한 작업의 동시성이 코드베이스 곳곳에 흩어지고 API 시그니처까지 future를 받도록 오염된다. reactive stream은 파이프라인 한곳에 모인다는 점에서 조금 낫지만 다른 단점이 있다. 그러다 보니 스레드 간 관계 표현, 결과·오류 처리, 제어 흐름 정리가 어렵다. 못 하는 건 아니지만 필요 이상으로 유지보수하기 힘든 코드가 되기 쉽다.

**structured programming에서 빌려 온 이름.** 구조적 프로그래밍 이전에는 goto가 제어 흐름을 코드 곳곳으로 흩어 놓았다. 구조적 프로그래밍이 구조를 강제했고, 그 효과가 워낙 커서 지금은 메서드 중간으로 점프하는 Java 프로그램을 상상하기도 어렵다. structured concurrency는 같은 발상을 동시성에 적용한다. 원칙은 한 문장이다. **"실행 흐름이 여러 동시 흐름으로 갈라지면, 같은 코드 블록에서 다시 합쳐진다."** 이 아이디어는 OpenJDK에서 나온 게 아니라 Martin Sústrik과 Nathaniel J. Smith의 블로그 글("Structured Concurrency", "Notes on structured concurrency")에서 출발했고, OpenJDK가 좋은 접근이라 보고 실제 API로 옮겼다.

**API 구조** [09:20]
- `StructuredTaskScope`를 static factory로 열고, try-with-resources 블록으로 scope 범위를 정한다. 흐름이 갈라졌다 합쳐지는 "같은 블록"이 언어 차원에서 보이게 된다.
- scope 안에서 작업을 `fork`하고 `join`한다. `join`은 모든 작업이 끝날 때까지 블록하는 중심 지점이다. 그 뒤 결과를 조합하고, 실패는 아래쪽 예외 처리기에서 다룬다.
- fork된 스레드는 virtual thread라 싸게 만들고 버릴 수 있다. 작업이 시작될 때 생기고 끝나면 사라진다. scope를 연 스레드가 부모, fork된 스레드가 자식인 **명확한 부모-자식 관계**가 생긴다.

이점은 범위가 분명하고 제어 흐름이 한곳에 모인다는 것, 그 덕분에 오류와 결과를 묶어서 처리할 수 있다는 것이다. 스레드 관계는 thread dump에서도 보인다. 디버거는 아직 지원하지 않는데, Nicolai는 여기에 큰 기대를 건다. 지금은 IDE에서 stack frame을 클릭해 코드로 이동하는 게 당연하지만 스레드 풀 꼭대기에서 막히기 일쑤다. 디버거가 이 관계를 이해하면 "이 작업의 부모 스레드는 지금 join에서 기다리고 있구나, 형제 스레드들은 뭘 하고 있지?"처럼 **스레드 사이를 오가며** 탐색할 수 있게 된다.

**JDK 25의 Joiner** [11:23]
여기까지는 모든 preview에 공통이고, JDK 25에서 바뀐 것은 결과·오류 처리 방식이다. 결과는 어떻게 모으는가, 하위 작업은 언제 취소되는가, `join`은 무엇을 반환하고 무엇을 던지는가. 이 정책을 `Joiner`가 맡는다. JDK에 기본 joiner가 여럿 있으며 두 부류로 나뉜다.

| 부류 | 질문 | 예시 |
|---|---|---|
| 이질적 결과(subtask마다 타입이 다름) | 전부 성공해야 하나, 전부 끝나게 두고 직접 판단하나 | `awaitAll`: 무슨 일이 일어나든 끝까지 기다리고, 하위 작업마다 성공·취소·결과 없음을 직접 확인한다. 통제권은 가장 크지만 일도 가장 많다 |
| 동질적 결과(같은 타입) | 전부 성공해야 하나, 하나만 성공하면 되나 | `anySuccessful` 계열: task A, B를 fork하면 subtask를 붙잡아 둘 필요도 없이 `join`이 처음 성공한 결과를 돌려주고 나머지는 취소된다 |

**JDK 26의 변화** [12:25]
커스텀 joiner도 만들 수 있다. 인터페이스는 단순해서 subtask가 fork될 때, 완료될 때, 결과를 요구받을 때 호출되는 메서드가 있고, JDK 26에서 **`onTimeout`** 메서드가 새로 추가됐다. joiner 외에 configuration도 넘길 수 있는데 scope 이름, timeout, 꼭 필요하면 커스텀 thread factory를 지정한다. 설정은 `UnaryOperator`로 넘긴다. 기존 configuration을 받아 timeout 등을 바꿔 돌려주는 식이다. Nicolai도 왜 이 방식인지는 아직 물어보지 못했다고 한다.

joiner가 scope를 취소하는 경우는 여러 가지다. 이미 결과를 얻어 나머지가 필요 없거나, 전부 성공해야 하는데 하나가 실패해 결과가 어차피 오류로 정해졌을 때다. 취소는 **interrupt**로 전달되므로 `InterruptedException`을 제대로 처리하는 것이 중요하다.

**ScopedValue와의 조합** [14:27]
인자로 넘기기 애매한 데이터를 스레드 사이에 공유할 때 전통적으로 ThreadLocal을 썼다. 하지만 ThreadLocal은 사용성이 떨어지고, 스레드를 대량으로 만들어 값을 읽을 때 확장성도 나쁘다. ScopedValue는 ThreadLocal이 하던 일의 80%를 더 잘 해낸다. 나머지 20%, 예컨대 양방향 통신이 필요하면 ScopedValue로는 안 되지만, 기본값으로는 ScopedValue를 먼저 검토하라는 것이 Nicolai의 권고다.

ScopedValue 범위 안에서 `StructuredTaskScope`를 열면 scope가 중첩되므로 fork된 모든 스레드는 ScopedValue 범위가 끝나기 전에 반드시 끝난다. 그래서 fork된 스레드들이 그 값을 **추가 비용 없이** 읽을 수 있다. InheritableThreadLocal 같은 상속 장치를 찾을 필요가 없다는 뜻이다.

structured concurrency는 JDK 26에서 여섯 번째 preview다(자막에는 JEP 번호가 522로 들리지만 522는 아래 G1 JEP 번호와 겹친다). Nicolai는 JDK 27에서 정식화되기를 바라지만 그건 피드백에 달렸다며, 프로덕션 배포까지는 아니어도 실제 코드베이스에서 써 보고 무엇이 되고 안 되는지 알려 달라고 요청한다.

## G1 처리량 개선: Stefan Johansson [16:30]

GC 팀의 Stefan Johansson과의 대담이다.

**배경: G1이 기본 GC가 된 이유.** G1은 JDK 9에서 기본 GC가 됐다. 당시 "G1이 정말 기본이 될 준비가 됐나"라는 의문이 많았지만, 팀은 이 전환으로 Java가 지연 시간을 더 의식하게 된다고 판단했다. G1은 Parallel이 피하지 못하는 긴 최악 지연을 피할 수 있다. 대신 Parallel만큼 처리량이 안 나온다는 불만이 따라왔다. Stefan은 처리량이 전부가 아니라고 말한다. 대부분의 웹 앱은 사용자가 5초씩 기다리는 긴 pause가 없는 쪽에서 더 이득을 본다. 그 뒤 ZGC까지 나온 것도 같은 흐름이다. Parallel GC가 사라지는 건 아니어서 처리량이 중요하면 켜면 된다. 문제는 설정하지 않았을 때 기본 동작이다.

**왜 G1이 느린가: write barrier** [18:34]
G1 처리량이 떨어지는 주된 이유는 write barrier가 Parallel이나 Serial보다 무겁기 때문이다. barrier는 GC가 정상 동작하도록 힙 접근마다 끼워 넣는 코드다. 읽으면 load barrier, 쓰면 write barrier가 실행된다. write barrier의 주된 목적은 **old 세대에서 young 세대로 가는 참조를 추적해** 객체를 잃어버리지 않는 것이다.

예를 들면 이렇다. old 세대 객체의 필드에 새 객체를 쓰면, 그 참조가 young 세대 객체를 가리키는 유일한 참조일 수 있다. GC pause 때 그 메모리를 봐야 young 객체를 살려 둘 수 있다. 이를 **card marking**으로 처리한다. card table에서는 1바이트가 힙 512바이트에 대응한다(크기는 다를 수 있지만 보통 512바이트). "이 512바이트 안에서 참조가 바뀌었다"고 표시해 두면 GC는 표시된 부분만 스캔하면 되고, old 세대 전체를 훑지 않아도 된다. G1 region은 여러 card로 이뤄지고 그래서 card table이라 부른다. 비세대형 GC라면 매번 힙 전체를 수집하므로 thread stack, static field 같은 루트만 보면 되지만, 세대형 GC는 세대 간 참조를 정확히 다뤄야 한다.

G1의 barrier가 더 무거운 이유는 세 가지다.
1. **pre-barrier**: G1은 old 세대를 concurrent marking하기 때문에 이를 위한 코드가 추가로 필요하다. Parallel과 Serial에는 post write barrier만 있다.
2. **리전 필터링**: G1은 region 기반이라 같은 region 안의 참조인지 다른 region으로 가는 참조인지 확인한다. 같은 region이면 어차피 통째로 수집하니 아무것도 하지 않는다.
3. **concurrent refinement**: 가장 큰 요인이다. 표시된 card가 많으면 pause 동안 스캔할 양이 늘어 pause가 길어진다. 그래서 G1은 애플리케이션과 함께 도는 GC 스레드가 card table을 미리 스캔해 young 세대를 가리키는 참조를 찾고, 더 효율적인 자료구조인 **remembered set**에 넣어 둔다. write barrier는 이 refinement 스레드에 "새 card가 표시됐다"고 알린다.

문제는 애플리케이션 스레드가 card를 표시하고 GC 스레드가 card를 읽는다는 점이다. card를 하나라도 놓치면, 즉 업데이트가 GC 스레드에 아직 보이지 않으면 참조를 잃고 객체를 잃어 크래시가 난다. 그래서 지금까지는 write barrier 안에 **아주 세밀한 메모리 동기화**가 있었다. synchronized 블록보다는 훨씬 싼 memory barrier지만 공짜는 아니다. barrier 코드 크기가 커지는 것도 문제다.

**JEP 522의 해법: card table 두 개** [26:52]
- card table을 두 개 둔다. 애플리케이션 스레드는 한쪽 table에만 표시한다.
- table이 꽤 찼다고 판단되면, 나중 GC pause를 줄이기 위해 concurrent refinement를 시작해야 한다. 이때 비어 있는 다른 table과 **역할을 바꾼다**. refinement는 방금까지 쓰던 table을 스캔하고, 애플리케이션 스레드는 새 table에 표시한다.
- 서로 다른 table을 쓰므로 세밀한 동기화가 필요 없다. 동기화는 table을 바꾸는 순간에만 필요하고, 이는 **handshake**로 처리한다. GC pause 없이 모든 Java 스레드가 교체를 확인한 뒤 진행하게 해 GC 스레드와 애플리케이션 스레드가 같은 그림을 보게 한다.

(Nicolai가 "결국 두 table을 OR하면 되는 거 아니냐"고 묻자 Stefan은 "대략 그렇다, 하지만 왜 틀렸는지 설명할 시간은 없다"고 웃으며 넘어갔다.)

**메모리 비용** [28:57]
추가 table은 힙 512바이트당 1바이트, 약 **0.2%**다. 2.5% 정도인 marking bitmap에 비하면 작다. 게다가 table을 여럿 두면서 refinement 스레드에 card를 알리던 큐 구조를 없앨 수 있어서, 경우에 따라서는 native memory가 오히려 줄어든다. 약간의 footprint를 주고 훨씬 나은 처리량을 얻는 거래이고, 팀은 기꺼이 이를 택했다. JDK 26에서는 **아무 설정 없이** G1 처리량이 좋아진다.

**JEP 523: G1을 "진짜" 기본으로** [29:58]
지금도 CPU가 하나뿐이거나 힙이 아주 작은 환경에서는 Serial이 기본 GC로 선택된다. JDK 9 전환 당시 작은 구성에서 G1이 처리량과 native memory 모두 Serial보다 훨씬 무거웠기 때문이다. Parallel이 기본이던 시절에도 아주 작은 시스템에서는 Serial을 썼으니 오래된 규칙이다. 이후 G1은 marking bitmap을 하나 없애고 remembered set 오버헤드를 줄이는 등 많이 개선됐고, 남은 약점인 처리량은 JEP 522가 다룬다. 그래서 JEP 523은 모든 환경에서 G1을 기본으로 만드는 작업이며, 회귀가 없도록 다양한 애플리케이션에서 테스트하고 벤치마크하는 중이다. 언제 나올지는 정해지지 않았다.

Serial과 Parallel이 사라지느냐는 질문에 Stefan은 결정된 바 없고 당분간 계속 있을 것이라고 답했다. 여러 collector를 유지하는 부담은 있으니 언젠가 필요 없다고 판단되면 결정할 수도 있다. 몇 년 전 CMS가 그렇게 제거됐다.

## Lazy Constants: Per-Åke Minborg [33:30]

Per-Åke Minborg가 IntelliJ에서 직접 코드를 보여 주며 설명한다.

**문제: final과 mutable 사이의 긴장.** mutable 필드는 언제든 바뀔 수 있어 VM이 최적화하지 못한다. final 필드는 최적화되지만 생성자나 클래스 초기화에서 값을 정해야 하니 계산이 앞당겨지고 시작이 느려진다. Lazy Constants는 두 장점을 모두 얻는 것을 목표로 한다.

첫 데모 코드(`TheProblem`)는 이 긴장을 보여 준다.

```java
public final class TheProblem {
    ...
    static final long STATIC_VALUE = expensiveOperation();

    record Immutable(@Override long getAsLong) implements LongSupplier {}

    static final class Mutable implements LongSupplier {

        final LongSupplier supplier;
        long value;

        public Mutable(LongSupplier supplier) {
            this.supplier = supplier;
        }

        @Override
        public long getAsLong() {
            long v = value;
            if (v == 0) {
                return value = supplier.getAsLong();
            }
            return v;
        }
    }
    ...
}
```

- `STATIC_VALUE`는 최적화되지만 클래스가 로드될 때 비싼 계산이 실행돼 시작이 느려지고, 하나밖에 둘 수 없다.
- `Immutable` record는 두 가지 꼼수를 쓴다. 컴포넌트 이름을 `getAsLong`으로 지어 accessor가 곧 `LongSupplier` 구현이 되게 하고, 이를 드러내려고 `@Override`를 붙였다. 값은 여전히 미리 계산해야 한다.
- `Mutable`은 supplier를 저장해 두고 값이 0이면 그때 계산한다. 시작에는 좋지만 그냥 mutable 필드라 JVM은 값이 변하지 않는다는 걸 모른다. 다른 메서드나 reflection으로 바뀔 수도 있다. 게다가 race가 있고, 결과가 정말 0이면 매번 다시 계산하며, 일반적으로 thread-safe하지 않다.

**직접 만든 lazy의 함정** [36:12]
더 일반적인 `Lazy implements Supplier`를 double-checked locking으로 만들면 race는 사라지지만 문제가 줄줄이 남는다.
- 값 필드를 반드시 `volatile`로 선언해야 한다. 빠뜨리면 VM의 재배치로 아주 고약한 버그가 생긴다. volatile은 일부 플랫폼(Per-Åke의 Mac 등)에서 x64보다 느리기도 하다.
- supplier가 `null`을 반환하면 매번 다시 호출한다.
- hot path는 단순한데 메서드 전체가 커서 **inlining budget**을 낭비한다.
- supplier가 재귀적으로 자기 자신을 호출하면 어떻게 되나?
- 다 쓴 supplier를 계속 strong reference로 쥐고 있다.
- supplier가 예외를 던지면 재시도할지 오류 상태로 넘어갈지 정책이 없다. 보통 복구할 게 없으니 오류 상태가 맞다.
- 무엇보다 VM이 volatile 필드가 상수라는 걸 모르니 **constant folding이 불가능하다**.

**해법: `LazyConstant.of(...)`** [38:17]
람다 앞에 `LazyConstant.of`만 붙이면 위 문제가 모두 풀린다. 커스텀 클래스가 필요 없다.
- **null을 허용하지 않는다.** 그래서 추가 최적화가 가능하다. null이 필요하면 `Optional`로 감싼다.
- **supplier가 예외를 던지면 오류 상태로 전환**하고 supplier를 두 번 다시 호출하지 않는다. Nicolai는 JDK 26에서는 이 동작이 문서화되지 않아 직접 확인해 보니 "성공은 최대 한 번"이었다고 하자, Per-Åke는 이제는 진짜 "호출 자체가 최대 한 번"이 되도록 고쳤다고 답했다. 보안상 전체 스택 트레이스는 저장하지 않는다. 예외가 있었다는 사실만 알려 준다.
- **acquire/release 의미론**을 써서 Mac이나 ARM처럼 메모리 모델이 약한 플랫폼에서 더 효율적이다.
- inlining budget을 아끼고, 재귀 호출을 감지하고, 성공적으로 쓴 supplier는 놓아 주어 GC될 수 있게 한다. supplier가 많은 컨텍스트를 캡처한 큰 람다일 수 있으니 의미가 있다.
- 무엇보다 **진짜 상수**로 취급된다.

**구현 내부** [41:25]
비밀 재료는 JDK 내부 어노테이션 `@Stable`이다. VM에 "이 필드는 한 번 설정되면 바뀌지 않는다"고 약속하는 장치다(정확히는 동등하게 대체 가능한 값이면 괜찮다는 식으로 조금 더 복잡하다). 다만 일반 개발자가 `@Stable`을 붙여도 효과가 없다. 무결성과 보안 때문에 부트스트랩 클래스 로더가 로드한 클래스에만 적용된다. 실수하기 쉬운 도구이기 때문이고, `LazyConstant`는 이를 감싼 안전한 래퍼다. 구현을 보면 `get`은 강제로 인라인되는 fast path만 갖고, fast path가 아니면 느린 메서드로 위임해 inlining budget을 아낀다. 재진입(재귀) 검사와 예외 처리도 그쪽에서 한다.

**1:N 관계: lazy map, list, set** [42:27]
- **Lazy map**: HTML 에러 페이지가 파일 시스템에 있고 매번 읽기 싫다면, 에러 코드(Integer)에서 HTML(String)로 가는 맵을 만든다. 키는 전부 미리 선언하고 값은 "레시피"만 준다. 사실상 제거되지 않는(non-evicting) 캐시다. 람다를 만드는 비용도 모든 항목에 나눠진다. `404`처럼 상수 키로 조회하면 VM이 조회 과정을 통째로 constant fold해서 해시 계산과 맵 탐색을 없애고 문자열을 코드에 바로 넣을 수 있다.
- **왜 키 집합을 미리 정해야 하나?** Nicolai가 이론상 함수만 주면 무한한 키도 가능하지 않냐고 묻자, Per-Åke는 "unbounded" 구조가 매우 복잡하다고 답한다. 제거를 허용하면 안정성 가정이 깨지니 추가만 가능해야 하는데, 배열 크기를 무한히 잡을 수도 작게 잡을 수도 없어 rehash 같은 처리가 필요하다. rehash 없이 하는 방법도 있지만 constant folding이 안 될 때 느려진다. constant folding은 보장되지 않으므로 안 될 때도 성능이 좋아야 한다. 그래도 검토는 계속하고 있다.
- **Lazy list**: Fibonacci 함수가 리스트 자신을 다시 참조하는 의존 그래프를 만든다. 단일 `LazyConstant`에서 `get`을 재귀 호출하면 해결할 수 없으니 `IllegalStateException`이 나지만, 리스트는 원소마다 독립된 lazy constant처럼 동작한다. 같은 인덱스로 재귀할 때만 오류가 나고 이전 인덱스를 참조하는 건 괜찮다. 덕분에 Fibonacci가 지수 시간에서 **선형 시간**이 되고 inlining과 constant folding도 된다. 데모 터미널에는 `fib(12) = 144`가 찍혔다.
- **Lazy set(최신 JDK 개발 버전에 추가)**: 멤버십을 lazy하게 평가한다. 후보 집합과 `isPrime` 판정 함수를 주면 판정은 한 번만 일어나고, `7`처럼 상수로 물으면 그 결과까지 constant fold된다. `if (isPrime(7))`의 else 분기가 제거되는 식으로 효과가 전이된다. Per-Åke는 값을 얻는 것보다 이 전이 효과가 더 중요할 수 있다고 본다. 데모 출력은 `7 is a prime`, `8 is not a prime`이었다.

Nicolai는 대부분의 개발자는 constant folding이나 분기 제거까지 신경 쓸 필요가 없다고 균형을 잡는다. Per-Åke도 그건 기대할 수는 있어도 의존할 수는 없는 부수 효과라고 인정하며, 그만큼 중요한 것이 **의미론의 정확성**이라고 강조한다. 함수가 한 번만 호출되고, 누수나 보안 문제가 없으며, 곳곳에 흩어진 double-checked locking 코드를 대체할 수 있다. 유지보수 측면도 있다. 직접 짠 코드는 항상 필드 대신 `get`을 호출해야 한다는 걸 모두가 알아야 하고, 필드가 non-final인 순간 누구나 값을 바꿀 수 있다.

**일정** [49:46]
Stable Values에서 Lazy Constants로 이름이 바뀌며 preview가 이어지고 있다. 리스트와 맵은 잘 다듬어져 일부가 먼저 정식화될 수 있다. 한편 지금 API는 supplier를 미리 선언하는 함수형 스타일이라, 파라미터를 호출 시점에야 아는 명령형 사용(예: 파라미터 10개로 무언가 계산)에는 맞지 않는다. Stable Values는 이를 지원했는데, 팀은 "더 나은 것"을 준비하고 있으며 별도 JEP가 될 수도 있다고 예고만 했다.

## Helidon 4.4와 OpenJDK 이관: Joe Di Pol [50:47]

Joe Di Pol은 Spring Boot나 Quarkus 같은 오픈소스 마이크로서비스 프레임워크인 Helidon을 맡고 있다.

**Helidon의 특징**
- 두 가지 프로그래밍 스타일을 제공한다. **Helidon SE**는 fluent한 명령형 API로 Helidon의 기반 API다. **Helidon MP**는 Jakarta EE Core Profile 위에 선 MicroProfile 사양을 지원해 JAX-RS나 CDI 런타임에 익숙한 개발자를 위한 선택지다.
- 오랜 원칙은 **JDK와 긴밀하게 맞추고 JDK 기능을 빨리 채택하는 것**이다.

**virtual thread를 "지원"하는 것과 "받아들이는" 것** [52:52]
Helidon 4를 계획할 때 virtual thread가 Java 21에서 정식화될 것이 보였다. 지원은 다들 하지만 Helidon은 "bet the farm", 즉 모든 걸 걸고 **웹 서버를 virtual thread 기반으로 다시 썼다.** 당시로서는 처음 나온 본격적인 사례 중 하나였다. Helidon 3까지는 Netty 기반이었다.

Netty 같은 비동기 이벤트 기반 서버는 Java에서 성능을 내려면 그렇게 만들 수밖에 없었다. Helidon 3에서 엔드포인트 핸들러를 실행하는 스레드는 Netty 워커 스레드였고 "절대 블록하지 말라"가 제1 규칙이었다. 그래서 SE API도 비동기였고 CompletableFuture를 다뤄야 했다. Helidon 4는 소켓부터 virtual thread다. 연결이 들어오면 virtual thread를 하나 할당해 요청을 읽고, 그 스레드가 핸들러까지 실행하며, 그 요청 전용이다. 블록해도 다른 것에 영향이 없고 플랫폼 스레드 스케줄링은 JVM에 맡긴다. 결과는 팀 발표에서 나온 표현대로 "**No drama**", 즉 확장성이 높고 처리량이 좋으며 지연 시간이 예측 가능하다.

Nicolai는 장점 두 가지를 덧붙인다. Loom이 정식화된 이상 virtual thread 스케줄링 개선은 JDK의 일상적인 성능 작업이 되어 프레임워크가 자동으로 이득을 본다. 또 structured concurrency와 합치면 스레드 트리를 따라 웹 소켓부터 DB 요청까지 tracing ID 없이 거슬러 올라갈 수 있다. IDE 지원은 아직인데, Nicolai는 JDK가 그 정보를 아직 노출하지 않는 것도 원인일 수 있다고 본다.

**AI 지원** [58:06]
- **LangChain4j 통합**: LangChain4j의 fluent builder를 직접 쓰는 대신 provider와 모델을 설정만으로 정의하면 Helidon이 객체를 만들어 준다. 또 LangChain4j의 비동기 API를 블로킹 친화적으로 바꿔, 메시지를 받을 때 Java Stream API를 쓰면 되게 했다.
- 4.4에서는 최신 LangChain4j로 올리고 **agentic API 지원**을 추가해 Helidon으로 AI 에이전트를 만들 수 있다.
- **Helidon MCP**로 MCP 서버를 작성할 수 있다.

**OpenJDK 이관 발표** [60:13]
키노트에서 Helidon을 **OpenJDK 산하로 옮기겠다는 의향(intent)**과 **JDK의 tip-and-tail 릴리스 모델을 채택하겠다는 계획**을 발표했다. Nicolai는 이것이 Helidon을 JDK의 일부로 만드는 게 아니라고 분명히 한다. OpenJDK에는 jextract처럼 JDK 코드베이스 밖의 프로젝트도 있고, Helidon은 같은 거버넌스를 따르며 더 넓은 기여자를 모으게 된다. OpenJDK는 독립 커뮤니티라 누구도 밀어붙일 수 없으니 "의향"이라는 단어가 중요하고, 세부 사항은 미정이다. 의도는 JDK 릴리스 주기를 따르고, tip-and-tail에 맞춰 최소 JDK 요구 버전도 앞당기는 것이다.

preview 기능은 쓰기 어렵다. Helidon은 모듈화가 잘 돼 있어 독립 기능이라면 "Java 26이면 이 모듈을 추가하라"는 식이 가능하지만, structured concurrency처럼 전반에 스며드는 기능은 안 된다. preview는 의도적으로 컴파일한 JDK 버전에서만 실행되게 만들어져서, JDK 29로 컴파일한 Helidon jar는 Java 30에서 돌지 않는다. 대규모 프로젝트에는 치명적인 제약이다.

**어노테이션 지원** [63:18]
4.4에서도 SE API 위에 어노테이션을 preview로 계속 추가하고 있다. fluent builder 대신 어노테이션을 쓸 수 있고, 어노테이션은 컴파일 시점(정확히는 컴파일 전)에 처리돼 **소스 코드를 생성한다.** 바이트코드 조작이나 런타임 처리는 없다. Nicolai는 이것이 다음 주제로 넘어가는 다리라고 말한다. 런타임 바이트코드 조작 대신 소스를 생성하면 그 결과가 평범한 class 파일이 되어 AOT 최적화 대상이 되기 때문이다.

## Project Leyden 현황 [1:05:23]

![Project Leyden 개요 슬라이드](../slides/61_AaZIlgBVttI/65m50s.jpg)

Nicolai가 다시 슬라이드로 Leyden을 정리한다. 미션은 "**더 빠른 시작, 최고 성능까지 더 짧은 시간, 더 작은 footprint**"다. 2022년 5월에 시작해 Mark Reinhold와 John Rose가 이끌고, 프로젝트 페이지·메일링 리스트·early access 빌드가 있다. 시작한 지 4년도 안 돼 여러 결과물을 내놓아 Java 프로젝트 중 손꼽히게 빠르다고 Nicolai는 평가한다.

**startup과 warm-up** [66:25]
Java는 최고 성능은 좋지만 시작과 warm-up이 느리다. Leyden은 두 용어를 구체적으로 정의한다.
- **startup**: `java` 명령에서 엔터를 친 순간부터 첫 번째 유용한 작업까지. hello world라면 출력, 웹 서버라면 첫 요청에 대한 응답이다.
- **warm-up**: 거기서부터 최고 성능까지. 최고 성능은 JVM이 "도달했다"고 선언하지 않으니 "보면 안다" 식으로 모호하다.

그 사이에 JVM은 클래스 로딩, call site 링크, constant pool 엔트리 해석, 인터프리트하며 profile 수집, C1 JIT 컴파일과 추가 profiling, C2 컴파일을 거친다. 애플리케이션에 따라 수 초에서 수 분이 걸린다.

![Java는 이미 계산을 옮기고 있다는 슬라이드](../slides/61_AaZIlgBVttI/68m40s.jpg)

**계산 옮기기.** Java는 이미 많은 작업을 시점을 옮겨 처리한다. 컴파일 타임 constant folding은 참조를 한 번 따라가 두고 계속 이득을 본다. 클래스 로딩은 실행 시점에 class path 전체를 올리지 않고 필요할 때로 미룬다. GC는 필요할 때 쓰레기를 치우고, JIT는 결과가 같다면 명령을 순서와 다르게 실행한다. Leyden은 이 방향을 이어서 **더 많은 계산을 ahead-of-time으로 옮기자**고 제안한다.

![동적인 Java 때문에 AOT가 어렵다는 슬라이드](../slides/61_AaZIlgBVttI/69m40s.jpg)

**왜 간단하지 않은가.** 초기 작업은 class/module path 내용, 명령줄 옵션(특히 모듈 옵션), 런타임 하드웨어와 애플리케이션 동작에 따라 달라진다. 예를 들어 JIT는 "이 if는 항상 참"이라고 보고 다른 분기를 아주 비싸게 만드는 대신 이 분기를 분기 아닌 것처럼 최적화한다. 이런 정보는 실행해야만 안다. 빌드 시점에 미래를 보는 수정 구슬이 있으면 좋겠지만 "John Rose가 아직 그 기술을 만들고 있으니" 지금은 **training run**을 쓴다.

![AOTCache 개념 슬라이드](../slides/61_AaZIlgBVttI/71m00s.jpg)

**AOTCache.** JVM을 관찰해 내린 결정을 AOTCache(CDS archive의 확장)에 담고, 이후 실행에서 "초기 상태"로 쓰며, 필요하고 가능하면 실시간 관찰·최적화로 돌아간다. 중요한 점은 캐시가 런타임 결정을 **덮어쓰지 않는다**는 것이다. 런타임이 같은 결정을 다시 내릴 때 답을 꺼내 줄 뿐이므로, 캐시 내용이 맞지 않으면 JVM은 원래 동작으로 돌아가 정확성을 보장한다.

**워크플로** [70:35]
개념상 세 단계다. training run에서 애플리케이션을 실제로 실행해 설정을 모으고, assembly 단계에서 그 설정으로 캐시를 만들고, production run에서 캐시를 가리킨다. 사용성을 위해 앞 두 단계를 합친 단축 방식이 있다.

```bash
# training run (→ AOTCache)
$ java -XX:AOTCacheOutput=app.aot
       -cp app.jar com.example.App ...
# production run (AOTCache → performance)
$ java -XX:AOTCache=app.aot
       -cp app.jar com.example.App ...
```

슬라이드에는 "(Open to further improvements.)"라고 적혀 있다. 예를 들어 예전 CDS archive에는 평소처럼 실행하되 종료 시 캐시를 쓰게 하는 모드가 있었다. 그러면 실행 명령이 항상 같고 첫 실행만 이득을 못 본다. AOT cache에는 아직 없지만 가능한 개선 방향이다.

**지금 AOT로 처리되는 것** [72:40]
- **AOT class loading & linking (JDK 25)**: HotSpot이 시작할 때 애플리케이션 클래스가 이미 로드·링크된 상태로 준비된다. Spring PetClinic에서 **시작 시간 최대 40% 단축**, 캐시 크기는 약 **130MB**였다. 둘 다 애플리케이션마다 크게 다르니 감을 잡는 용도로만 보면 된다.
- **AOT method profiling (JDK 25)**: 이전 실행의 메서드 실행 profile을 시작 시점에 제공해 warm-up을 줄인다. JIT가 profile을 원하면 캐시를 보고 곧바로 컴파일을 시작할 수 있다. 같은 벤치마크에서 **약 20% 추가 단축**이 있었고 캐시는 조금 더 커진다.

![JDK 26의 캐시 객체 streaming 슬라이드](../slides/61_AaZIlgBVttI/75m40s.jpg)

**JDK 26: Streaming Cached Objects** [73:44]
캐시에는 **애플리케이션 데이터가 들어가지 않는다.** training run의 데이터는 인위적이어도 되고, 실제 프로덕션(예: canary 배포)을 관찰해도 프로덕션 데이터는 캐시에 남지 않는다. 들어가는 것은 메타 정보, 예컨대 각 클래스에 대응하는 `Class` 인스턴스 같은 힙 객체다. 문제는 GC마다 객체를 배치하는 방식이 다르다는 점이다. 기존 형식은 Serial과 Parallel에 맞춰 파일을 memory map할 수 있었지만 ZGC에는 맞지 않았다. JDK 26은 객체를 GC 중립 형식에서 **순차적으로 streaming**하는 옵션을 추가했다. GC가 원하는 대로 배치할 기회를 얻는다. 트레이드오프는 이렇다.
- 어떤 GC든 쓸 수 있다. training run과 production run의 GC가 달라도 된다.
- 힙 초기화 때 블록하지 않는다. 뜨거운 파일의 memory map은 즉시 끝나지만 디스크가 차가우면 오래 걸릴 수 있다.
- 대신 warm start에서는 더 느리고 CPU 코어 하나가 필요하다.

**기대 효과와 제약** [75:50]
슬라이드의 벤치마크 차트(이 글의 프레임에는 없음)는 여러 웹 프레임워크의 첫 응답 시간을 1000으로 정규화하고 세 막대를 비교했다. JDK 25 mainline, JDK 25/26의 AOT cache, Leyden early access 2 빌드의 AOT cache다. 프레임워크끼리의 비교가 아니라 기대할 수 있는 개선 폭을 보여 주는 차트이고, hello world보다 Spring PetClinic처럼 현실적인 애플리케이션에서 막대 간격이 더 벌어진다. EA 빌드는 최대 약 **70%** 개선을 보인다. EA 빌드는 constant resolution, 코드 컴파일, dynamic proxy까지 더 많이 AOT로 처리한다.

현재 제약은 다음과 같다.
- 특정 GC가 필요하다는 제약은 JDK 26에서 사라졌다.
- 같은 JDK 릴리스, 같은 아키텍처, 같은 OS여야 한다.
- class path와 module path가 일관돼야 한다.
- 로딩 중 바이트코드를 다시 쓰는 JVMTI agent는 쓸 수 없다. 프레임워크가 흔히 하는 일인데, 앞서 본 Helidon은 그렇게 하지 않는다. 이 경우 캐시는 **무시될 뿐** 런타임에 문제가 생기지는 않는다.

**타임라인과 다음 작업** [77:58]
- JDK 25: class loading & linking, method profiling
- JDK 26: ZGC를 포함한 모든 GC에서 AOT cache 사용
- 진행 중: **AOT 코드 컴파일**(JEP 초안 존재). JIT 컴파일한 기계어를 캐시에 넣는다. 가장 최적화된 코드를 넣으면 같은 프로세서, 적어도 같은 계열에 묶이므로 "모든 64비트 CPU에서 돌아야 한다"처럼 공격성을 조절하는 방법이 필요할 수 있다.
- 아이디어: **iterative training**. 웹 프레임워크가 자기 부분의 캐시를 제공하고 애플리케이션 캐시가 그 위에 쌓이는 방식이다. training 데이터가 지금은 텍스트 파일이지만 곧 바뀔 예정이라 캐시 내용을 **들여다보는 도구**도 필요하다.
- 장기적으로는 더 엄격한 제약을 받아들이는 대신 더 공격적으로 최적화하는 방향도 탐색할 수 있다.

## Java Management Service와 JavaFX: Aurelio Garcia-Ribeyro [1:20:01]

**JMS란.** Java Module System도 Java Messaging Service도 아닌 **Java Management Service**다. Java 런타임 포트폴리오를 최신으로 유지하도록 돕는다. 기계가 몇 대면 어떤 런타임이 어디 깔려 무엇에 쓰이는지 파악하고 CPU(Critical Patch Update)마다 업데이트하는 게 점심시간 일거리지만, 수백·수천·수십만 대면 전업이 된다. 실제로 모두 Java 17로 옮겼는데 아무도 안 쓰는 Java 8을 "깔려 있으니까" 계속 패치하던 고객도 있었다. 서드파티 의존성 추적 같은 상식적인 권고도 규모가 커지면 어렵다. JVM이 라이브러리를 로드하면서 목록을 만들고, 그 목록을 NIST의 알려진 취약점 목록과 대조해 경고해 준다면 편할 것이다. JMS의 목표가 이것이다.

**기능 구성** [83:08]
- **기본 기능(누구나 무료, 고객이 아니어도 됨)**: 런타임 발견, 어떤 런타임이 무엇에 쓰이며 업데이트가 필요한지 보여 준다. 모니터링할 기계에 에이전트를 설치하면 OCI 백엔드로 데이터가 가고 콘솔에서 본다.
- **고급 기능**: 로드된 라이브러리 스캔, JDK 마이그레이션 지원. 예를 들어 17에서 25로 갈 때 25에 없어서 반드시 바꿔야 하는 API 목록과, 아직 동작하지만 deprecated라 정리할 만한 목록을 알려 준다. OCI에서 Java 워크로드를 돌리면 구독 없이 쓸 수 있고, 다른 클라우드나 온프레미스라면 Java SE 구독자가 쓸 수 있다.

**JDK는 스스로 통신하지 않는다** [85:14]
Reddit 등에서 JDK가 몰래 데이터를 보낸다고 믿는 사람이 있지만 JDK는 그럴 능력이 없다. 그래서 에이전트를 따로 설치해야 한다. JMS는 JDK의 기존 기능을 활용할 뿐이다. 어떤 런타임이 어떤 애플리케이션을 띄웠는지는 **usage tracker**가 로컬에 남긴 기록을 에이전트가 수집해 보낸다. 어떤 암호화 알고리즘을 쓰는지는 **JFR의 암호화 이벤트**로 안다. 구독자라면 직접 켜고 수집할 수도 있지만 그 수집과 대조를 대신해 주는 게 JMS다.

**OCI free tier** [86:16]
OCI 가입 시 신용카드를 묻는 건 봇이 무료 컴퓨팅을 노리는 걸 막으려는 것이고 청구되지 않는다. 30일 체험 후 유료로 바꾸려면 카드를 다시 입력해야 한다(저장하지 않는다). 그렇지 않으면 free tier 계정으로 돌아가고, JMS는 free tier에서도 잘 동작한다. 그냥 체험이 아니라 **프로덕션에서도 사실상 무기한 무료**로 쓸 수 있다. 일부 고급 기능은 object storage가 필요해 free tier 한도를 넘으면 유료가 필요하지만, JMS만 쓴다면 지우지 않아도 몇 년은 버틸 양이다. 구독 고객 중에도 OCI에서는 free tier로 쓰는 대형 고객이 많다. Aurelio는 런타임을 최신으로 유지하는 건 좋은 자물쇠를 다는 것과 같지만, 코딩 가이드라인을 지키지 않으면 문을 열어 두는 것과 같다고 덧붙인다.

**에이전트 없이 쓰는 기능: 다운로드** [88:21]
permissive license 기간의 Oracle JDK는 다운로드 URL이 고정이라(25를 받는 URL이 25.0.1, 25.0.2로 자동 갱신) Dockerfile에 하드코딩할 수 있다. LTS는 다음 LTS가 나온 뒤 1년까지 무료라 약 3년이다. 그 기간이 끝나면 라이선스 동의가 필요해 curl로 받을 수 없는데, JMS에서 라이선스에 동의하면 이를 나타내는 **토큰이 담긴 curl 명령**을 받을 수 있다. 에이전트는 필요 없다. ("우리가 만든 문제를 우리가 해결했다"는 Nicolai의 농담이 이어졌다.)

**JavaFX의 상용 지원 복귀** [89:21]
JavaFX는 JDK 8까지는 JDK에 포함돼 있었지만 이후 JDK에서 분리됐다. Java SE의 일부가 아니었기 때문이다. 그 뒤에도 Oracle은 OpenJFX에 기여했고 최신 JDK용 독립 JavaFX 라이브러리를 jdk.java.net에서 제공했다. 하지만 고객들은 JDK 8에서처럼 **지원받는 JavaFX**, 특히 데이터 시각화용으로 최신 릴리스보다 긴 지원 기간을 원했다.

키노트 발표 내용은 이렇다. Java SE 구독자에게 JavaFX를 **지원 컴포넌트**로 다시 제공한다. 이는 **Java Verified Portfolio**의 일부다. JDK에 포함되지 않아 JDK와 같은 지원 일정을 따르지 않는 것들의 묶음으로, 모든 JDK 릴리스에 걸쳐 쓰는 Timezone Updater가 오래된 예이고 Helidon 지원도 이렇게 제공한다.
- JDK 26 출시와 함께 첫 **Oracle JavaFX 26**을 냈고, 25에서도 쓸 수 있도록 **JavaFX 25**도 제공한다.
- JDK는 premier support 5년, 그 뒤 extended support 3년이다. JavaFX는 그보다 짧게 premier 기간 동안 지원한다. 즉 JDK 25와 JavaFX 25를 5년간 쓸 수 있고, 그 뒤에는 다음 LTS로 옮기기를 기대한다.

기능 개발도 기대할 수 있냐는 질문에 Aurelio는 진공 상태에서 결정하지 않는다고 답했다. JavaFX를 다시 지원하는 것도 요청이 있었기 때문이고, 고객 요구가 바뀌면 그에 맞추겠다는 것이다. 오픈소스 기여에 상용 약속을 다시 더한 셈이다. 그는 오픈소스에서 새 기능을 만드는 데는 다들 열심이지만 오래된 것을 5~6년 유지하는 데는 영광이 없다며, 오래된 차를 고치는 데 비유했다. 처음엔 오일만 갈면 되지만 나중엔 엔진을 바꿔야 하고 비싸진다. 그래서 처음 3년은 permissive license, 그 뒤 장기 지원은 유료라는 모델이다. JDK 8 지원은 현재 2030년까지로 되어 있지만 여러 번 연장됐고, Aurelio에 따르면 어떤 릴리스든 "아직도 그걸 지원해?"라는 사람과 "Java 4 지원을 끊는다고?"라는 사람이 늘 공존한다.

## Carrier classes와 Amber의 다음 단계: Brian Goetz [1:38:41]

![Brian Goetz와 Nicolai Parlog의 대담 장면](../slides/61_AaZIlgBVttI/100m40s.jpg)

미리 녹화한 대담의 중간 부분이다. 전체는 Inside Java Podcast로 공개될 예정이다. 배경을 보면, Brian은 1월에 amber-dev 메일링 리스트에 carrier class 제안을 올렸고 곧 수정안을 냈다. 둘 다 JEP가 아닌 아주 초기 단계다. 패턴 매칭 기본 흐름이 사실상 완성되어 Amber는 다음 과제로 넘어가는 중이고, carrier class가 그 중심이다.

**"클래스도 레코드 헤더를 가질 수 있나?"** [1:39:44]
레코드를 본 사람이 가장 먼저 묻는 질문이다. Brian은 되묻는다. "그게 무슨 뜻인가?" 해석이 예닐곱 가지다. 의외였지만 결론은 가장 자연스러운 의미가 "**나는 이 component(속성)들로 분해될 수 있다**"라는 것이었다. "이 모양으로 생성도 된다"까지 약속하면 레코드의 중력장에 끌려 들어가 레코드만큼 제약이 강한 "거의 레코드"를 재발명하게 된다.

예전의 "선언된 deconstructor" 모델은 채택되지 않았는데, 이 모델로는 분해 가능하다는 것과 그에 맞는 accessor가 API에 있어야 한다는 요구만 생길 뿐이다. 분해는 마법 없이 메서드를 거쳐야 하므로 컴파일러가 accessor를 만들어 주지도 않고, equals/hashCode, backing field, 이름 있는 생성 같은 건 따라오지 않는다. 그것들도 제공하고 싶지만 헤더에서 한꺼번에 파생되면 "거의 레코드"가 된다.

**첫 번째 제안: 너무 많은 계약** [1:41:49]
첫 제안은 클래스 헤더의 component 목록이 외부 계약을 강제했다. "이 모양으로 분해 가능하고, 이 모양으로 생성 가능하며, 이 모양이 내 상태의 완전하고 canonical하며 nominal한 기술이다." 그러면 equals, hashCode, toString도 파생할 수 있다. 내부 표현이 외부 API와 조금 다를 때도 있지만 대부분의 필드는 같으므로, 필드에 "이 필드 x는 component x와 같다"는 modifier를 붙여 accessor와 compact constructor 배선을 일부 자동화했다. 팀은 이것이 **Lombok 영역으로 너무 넘어갔다**고 판단했다. 마법이 너무 많고, 의미적 계약보다 보일러플레이트 감소에 치우쳤다.

**두 번째 제안과 설계의 반복** [1:43:55]
Brian은 5년을 기다려 첫 제안을 냈는데 곧바로 다시 생각하게 됐다고 웃는다. 레코드를 시작할 때부터 이 문제를 고민해 왔고, 첫 제안 때는 다 맞아떨어지는 것 같았다. 사람들도 반겼는데 "농담이었어요"라고 한 셈이지만 괜찮다고 한다. 과정은 본질적으로 반복적이다.

> "Your first idea always sucks. Your second idea also sucks." 다섯 번째, 여섯 번째쯤 되면 꽤 괜찮아 보이고, 처음보다 훨씬 나으니 다 왔다고 착각하기 쉽다. 그런데 내놓고 보면 아직 아니다. 몇 번을 더 해야 할지는 모른다. 한 번일 수도, 다섯 번일 수도 있다.

도착한 지점은 이렇다. **클래스나 인터페이스의 헤더는 API에 대한 선언이고, 어떻게 분해되는지를 말한다.** 첫 제안에 있던 나머지는 더 좁은 기능들로 나중에 다룬다.

**canonical constructor와 reconstruction** [1:46:00]
record의 "withers"는 이제 **reconstruction**이라고 부른다. 객체를 분해해 값 한두 개를 바꾼 뒤 새 인스턴스로 조립하는 기능으로, 대칭적인 분해·생성 프로토콜이 필요하다. 두 번째 제안에서는 component와 **이름, 타입, 순서가 같은 생성자**가 있으면, canonical이라는 modifier가 없어도 그 생성자를 canonical constructor로 본다. "그 모양은 분명 이 클래스에게 특별하다"고 보는, Brian 표현으로 "약간 뻔뻔한, 약간의 마법"이다. 이것이 레코드가 아닌 클래스에서도 reconstruction과 **marshalling**(직렬화 2.0)을 가능하게 한다. 분해하고 다시 조립하는 잘 정의된 프로토콜이 있으면 그 사이가 Java 코드일 필요가 없다. JSON으로 바꿔 네트워크로 보내고 반대편에서 다시 만들 수 있다.

**미뤄 둔 것들과 "두 개의 절벽"** [1:47:02]
빠진 것은 equals/hashCode와 필드 매핑이다. 필드가 component에 대응한다는 걸 알면 accessor와 compact constructor 보일러플레이트를 줄일 수 있지만, 이는 단계적으로 다룬다. 예전에 generics나 lambda를 할 때처럼 큰 JEP 여러 개를 한 번에 낼 필요가 없으니, 가장 가치 있는 것부터 한다. 클래스뿐 아니라 인터페이스의 **deconstruction**이 그것이다.

Nicolai는 이를 레코드에서 클래스로 리팩터링할 때의 "두 절벽"으로 정리한다.
- **보일러플레이트 절벽**: 갑자기 모든 보일러플레이트를 직접 써야 한다. 그 타입 안에서 끝나는 문제다.
- **의미론적 절벽**: 레코드로는 되던 일(패턴 매칭 분해 등)이 클래스로는 안 된다. 그 타입을 쓰는 곳 전부에 영향을 준다.

두 번째 제안은 의미론적 절벽을 고친다. 보일러플레이트 문제를 끝내 못 풀면 어떻게 되냐는 질문에 Brian은 "충분히 자신 있다, 별표 하나 붙여서"라고 답한다. 레코드는 분해되는데 클래스는 안 되는 건 언어의 진짜 구멍이지만, 손으로 코드를 더 써야 하는 건 "**minor sadness**"라는 것이다. 후보 해법이 여러 개 있으니 하나는 통할 가능성이 높고, 안 되거나 더 중요한 일이 생겨도 괜찮다.

**reconstruction(JEP 468)을 미뤄 온 이유** [1:49:07]
레코드를 만들 때부터 reconstruction을 알았고 JEP도 몇 년째 있었다. 미룬 건 기능에 문제가 있어서가 아니라, **레코드에 도입할 때 클래스로 확장할 경로가 있다는 확신**이 필요했기 때문이다. 클래스의 선언된 deconstructor를 탐색하던 동안에는 답이 분명하지 않았다. deconstruction을 멤버 수준이 아니라 클래스 수준에서 다루기로 정하자 단단한 기반이 생겼고, 그 덕에 레코드의 reconstruction도 풀렸다.

현재 amber-spec-experts에서는 문법 논의가 한창이다. 두 접근은 문법 차이라기보다 개념 차이다.
- reconstruction의 핵심이 생성이라는 점을 강조해 **생성자 호출에 설탕을 얹은 형태**
- `with` 뒤 블록에서 레코드가 잠시 mutable한 것처럼 **지역 변수를 바꾸면** 닫는 중괄호에서 새 객체로 "얼어붙는" 형태. 영리하고 멋지지만 지나치게 영리할 수도 있다.

carrier class를 preview할 때 reconstruction도 함께 preview하냐는 질문에는 모른다고 답했다. 이제 여러 작업이 풀려서 순서를 자유롭게 정할 수 있다. 레코드의 reconstruction을 먼저 하고 carrier class(component class, deconstructible class 등 이름 미정)가 나중에 자동으로 얻게 할 수도 있다. "살라미를 원하는 만큼 얇게 썰 수 있다."

## NVIDIA가 보는 Java와 GPU: Ken Hester, Corey Nolet [1:55:24]

NVIDIA HPC 솔루션 아키텍트 팀을 이끄는 Ken Hester와, 비정형 데이터 처리·데이터베이스 가속 라이브러리 엔지니어링을 이끄는 distinguished engineer Corey Nolet이 출연했다.

**Ken: Java에서 직접 GPU로** [1:55:24]
NVIDIA는 약 3년 동안 Java 아키텍트들과 협력해 Java 프레임워크와 OpenJDK를 통해 GPU 가속을 가져오는 작업을 해 왔다. 메모리 구조와 코드 주입 모두를 다루며, 최종 목표는 **Babylon**에서 함께 만든 결과를 바탕으로 Java 아키텍트들이 만든 하드웨어 가속 계층 **HAT**로 Java 코드를 직접 GPU 가속하는 것이다. 이유는 무어의 법칙이 한계에 닿았기 때문이다. CPU 오케스트레이션도 다시 주목받지만 대규모 연산을 CPU로 확장하는 데는 한계가 있고, 데이터가 커질수록 GPU의 가치가 커진다. GPU는 스레드 수십 개가 아니라 수만 개로 실행하는 다른 패러다임이라, 이를 Java로 가져와 차세대 대규모 클러스터 배포에 맞추려 한다.

**Corey: 정형과 비정형 데이터** [1:57:29]
- **정형 데이터**: 데이터베이스 테이블, 데이터 프레임처럼 이름·나이 같은 컬럼 구조가 정해진 데이터. NVIDIA는 몇 년간 Apache Spark 가속 등 Java 생태계에 크게 투자했다. 핵심 라이브러리 **cuDF**(CUDA DataFrames)를 Spark, 데이터 레이크 배치 분석·ETL용 Presto 등에 통합한다.
- **비정형 데이터**: PDF 텍스트, 오디오, 비디오, 이미지, 자유 텍스트처럼 구조를 먼저 이해해야 하는 데이터. 예전엔 다양한 방법이 있었지만 지금은 딥러닝으로 수렴했다. 벡터 표현을 만들어 의미 검색, 유사도 검색, 클러스터링을 한다. 라이브러리 **cuVS**(CUDA Vector Search)를 여러 벡터 데이터베이스에 통합하고, 벡터 타입을 들이기 시작한 데이터 레이크 플랫폼도 검토 중이다. Oracle, MySQL, Postgres 같은 데이터베이스가 벡터 타입을 넣는 만큼 그 경험을 좋게 만드는 게 목표다.
- 둘은 합쳐진다. 생성형 AI의 RAG나 에이전트 워크로드에서는 **정형 검색으로 먼저 거른 뒤 의미 검색**을 하는 경우가 많다.

Nicolai는 이것이 ML이 배포되는 방식의 변화를 보여 준다고 해석한다. 예전에는 ChatGPT처럼 기능 하나가 제품이 됐다면, 이제는 이미 존재하는 제품과 서비스에 기능이 녹아든다. 프로덕션에서 Java로 도는 서비스는 다른 언어로 다시 쓸 생각이 없으니 새 기능도 Java로 구현되기를 원한다. Ken의 표현대로 "**개발자가 있는 곳으로 찾아간다**"는 전략이다.

**zero-copy, 메모리 계층, 지터** [2:02:42]
GTC가 같은 시기에 열려 Oracle과 NVIDIA의 협업 발표가 많았다. Ken은 이번 발표에서 code reflection을 깊이 다루지 못했다며 앞으로를 지켜봐 달라고 한다. 깊은 Java 스택을 뚫고 **zero data copy 지원**을 넣는 게 쉽지 않았는데, 이는 이전 JavaOne 발표에서 자세히 다뤘다고 한다.

Nicolai는 code reflection을 보충 설명한다. Java 코드를 code model로 반영해 GPU 같은 비Java 실행 환경으로 변환하는 기술이고, GPU가 지금 가장 주목받는 대상일 뿐 SQL 생성 등에도 쓸 수 있다. John Rose에 따르면 예전에는 "AArch64나 AMD64처럼 GPU용 Java 런타임을 만들 수 없나"를 시도했지만 아키텍처 차이 때문에 불가능했고, code reflection은 "여기서 돌릴 코드는 이것"이라고 특정하는 두 번째 시도다.

Ken은 개발자의 사고방식도 달라져야 한다고 말한다. 호스트 메모리와 GPU 메모리라는 계층형 메모리를 이해해야 한다. 캐싱 세부는 Java 개발자보다 드라이버 작성자의 영역이라 intrinsic과 API로 최대한 감추지만, 존재는 알아야 한다. 실제 사례로 Java 프레임워크 안에서 스레드를 띄울 때 서로 다른 CPU에 배치돼 **지터**가 생기는 문제를 찾아 **affinity를 재설정**해 해결했다. GPU를 붙였는데 실행이 매번 다르다면, 예컨대 GPU 여러 개로 페타바이트급 데이터를 처리할 때 왜 그런지를 코드 샘플로 보여 준다는 것이다.

소통 방식도 코드다. "50쪽짜리 문서는 잘 안 읽히지만 500줄 코드는 실제로 읽고 파고든다." 그리고 NVIDIA는 이제 소프트웨어 회사로, **소프트웨어 엔지니어가 하드웨어 쪽 인력의 두 배**라고 한다.

## Project Detroit: Mikael Vidstedt [2:12:04]

Oracle JVM 팀을 이끄는 Mikael Vidstedt와 갓 다시 시작된 Project Detroit를 이야기한다.

**역사와 이름** [2:12:04]
Detroit는 2018년 무렵 OpenJDK에서 시작했다가 우선순위가 바뀌며 멈췄던 프로젝트다. 약 2주 전 프로젝트 재개 투표(call for votes)가 있었고, JavaOne에서 공식 발표됐다. 목표는 **Java에서 JavaScript, Python 같은 외부 스크립트 엔진을 실행하는 것**이다. 별도 프로세스나 서비스로 돌릴 수도 있지만 Java 안에서 돌리면 상호 운용과 데이터 전달이 쉬워진다. 이름은 사실상 표준 JavaScript 엔진인 **V8**이 자동차를 떠올리게 하고, 디트로이트가 자동차 도시라서 붙었다. John Rose가 알려 준 유래라고 한다.

**왜 Nashorn이 아니라 V8인가** [2:14:09]
Java에는 Rhino, 이어서 Nashorn이라는 Java로 구현한 JavaScript 엔진이 있었다. 하지만 최신 JavaScript 표준을 따라가는 데 많은 시간이 들었고, 그건 Java에도 엔진에도 부가가치가 없었다. 그래서 2018년 Detroit의 발상은 "업계 표준 엔진이 있는데 그걸 쓰면 안 되나"였고, 지금도 같다.

**구현 방식** [2:16:16]
- Java SE에는 `java.scripting` 모듈과 `javax.script` 패키지가 있다. 특정 엔진에 묶이지 않는 스크립트 엔진 API다. Detroit는 **이 API의 백엔드를 구현**한다(지금 코드 기준이며 바뀔 수 있다).
- V8은 C++ 헤더로 기능을 노출하므로 Java와 그 사이를 잇는 브리지 코드를 만든다. Panama를 직접 쓰지는 않지만 간접적으로 활용하며, Python 쪽은 더 직접적이다. 원칙은 브리지를 **최소화하고 마법이나 정교함은 피하는 것**이다.
- API는 단순하다. 이름으로 엔진을 찾아 만들고, **bindings**로 키-값 변수를 넘긴다. binding `foo = 42`를 주면 JavaScript 코드에 전역 변수 `foo`가 42로 생긴다. 변수에 Java 메서드 콜백을 넣으면 JavaScript에서 호출할 때 Java로 돌아오므로 양방향이다.
- 성능은 각자 영역에 머무는 동안 좋다. Java 쪽은 Java대로, V8 쪽은 고성능 엔진대로다. 경계를 자주 넘나드는 건 트레이드오프가 있다. Mikael은 들인 시간에 비해 잘 동작한다는 점에 만족하며, 이미 Oracle 내부 여러 팀이 써 보고 잘 된다고 보고했다고 전한다.

**Python 지원** [2:19:25]
쉬운 점은 CPython이 C 인터페이스를 가진다는 것이다. Panama의 **jextract**가 C 인터페이스를 순수 Java 코드로 뽑아 준다. 어려운 점은 C API가 V8보다 불안정해 버전마다 다르다는 것이다. 또 Python은 OS 수준에서 설치하고 패키지도 OS 수준에서 관리하는 경우가 많아, Detroit는 **OS에 설치된 Python**을 쓴다. 그래서 지금은 **Python 3.12, 3.13, 3.14별로 서로 다른 Detroit 아티팩트**가 필요하다. `javax.script` API 자체는 엔진에 중립이라 차이를 드러내지 않지만, V8과 Python 각각에 특화된 추가 API도 당분간 함께 노출한다.

**버전 독립성과 배포** [2:21:29]
JDK 버전이 V8 버전을 정하면 Java 의존성 트리와 JavaScript 의존성을 한 JDK 버전에 묶어야 하는 문제가 생긴다. 현재 생각은 Detroit를 **JDK에 포함하지 않고** Maven 아티팩트 같은 **별도 번들**로 내는 것이다. 스크립팅 API를 통해 노출되지만 생명주기는 따로라 JDK 버전과 독립적으로 고를 수 있다. JavaScript는 **V8을 Detroit 번들에 포함**할 계획이고, Python은 OS의 CPython을 쓴다. Node를 OS에서 가져다 쓰는 프로토타입도 초기에 있었지만 포함하지 않았고, 가치와 유지 비용을 보고 결정할 예정이다.

**2026년 기대와 참여 방법** [2:24:39]
Detroit는 OpenJDK에 오픈소스로 공개됐다. 메일링 리스트가 생겼고 GitHub 저장소에 첫 버전이 올라가 있다. 프로덕션 준비가 된 건 아니지만 검증된 엔진을 재사용하고 브리지 코드가 작은 덕분에 많은 것이 이미 잘 동작한다. 앞으로 문서와 설계를 갖추고 본격적인 오픈소스 개발을 진행할 예정이다. Oracle은 언젠가 **EA 바이너리**를 낼 계획이고, 그 전에도 저장소를 clone해 README대로 직접 빌드할 수 있다. JavaScript 쪽 빌드가 특히 까다로울 수 있다. 문제가 있으면 알려 주고, 잘 동작할 때도 알려 달라고 Mikael은 부탁한다.

스트림은 다음 날 아침 8시 커뮤니티 키노트 프리쇼 예고로 끝난다.

## 정리

- **JDK 26은 업그레이드만으로 얻는 게 많다.** G1은 card table을 두 개로 나눠 write barrier의 세밀한 동기화를 없앴고(JEP 522), 힙의 약 0.2% 메모리로 설정 없이 처리량이 오른다. AOT cache는 객체 streaming 덕분에 ZGC를 포함한 모든 GC에서 쓸 수 있다.
- **직접 만든 동시성·지연 초기화 코드를 표준 추상화로 바꿀 때다.** double-checked locking 기반 lazy 필드는 `LazyConstant`로, ThreadLocal과 흩어진 CompletableFuture는 ScopedValue와 `StructuredTaskScope`로 대체를 검토하고, preview 단계에서 피드백을 주는 것이 정식화를 앞당긴다.
- **Leyden은 지금 바로 써 볼 수 있다.** `-XX:AOTCacheOutput`으로 training run을 하고 `-XX:AOTCache`로 실행하면 된다. 같은 JDK·OS·아키텍처, 일관된 class path가 필요하고, 바이트코드를 다시 쓰는 agent가 있으면 캐시는 조용히 무시된다는 점을 알고 써야 한다. 런타임 바이트코드 조작 대신 소스 생성을 택한 Helidon의 방향은 AOT와 궁합이 좋다.
- **Amber의 다음 축은 클래스 수준의 deconstruction이다.** 클래스 헤더의 component 목록은 "이렇게 분해된다"는 API 선언이고, 같은 모양의 생성자가 있으면 reconstruction과 marshalling까지 열린다. 레코드에서 클래스로 옮길 때의 의미론적 절벽부터 메우고 보일러플레이트는 나중에 다룬다.
- **Java 생태계의 범위가 넓어지고 있다.** Helidon은 OpenJDK로 옮기려 하고, JavaFX는 다시 상용 지원을 받으며, NVIDIA는 Babylon·HAT로 Java에서 직접 GPU를 쓰는 길을 닦고, Detroit는 V8과 CPython을 `javax.script` 뒤에 붙인다. 대규모 런타임 관리가 필요하면 JMS 무료 기능으로 인벤토리부터 파악해 볼 만하다.
