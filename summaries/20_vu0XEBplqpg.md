---
index: 20
id: vu0XEBplqpg
title: "The Power of JDK Flight Recorder: Efficient Profiling and Troubleshooting for Java Applications"
title_ko: "JDK Flight Recorder의 힘: Java 애플리케이션을 위한 효율적 프로파일링과 트러블슈팅"
speakers: ["Mikael Vidstedt (Oracle)"]
type: talk
category: observability
tags: ["JFR", "JDK Flight Recorder", "jcmd", "jfr view", "JDK Mission Control", "Event Streaming", "Memory Leak"]
tldr: "JFR은 기본 설정에서 오버헤드 1% 미만인 이벤트 기반 상시 기록 프레임워크다. 프로덕션에서 항상 켜 두고, 문제가 생기면 과거 데이터까지 덤프해 jfr view, jcmd, JMC, 이벤트 스트리밍 API로 CPU 과부하, GC pause, 메모리 누수, 예외 폭주 같은 문제를 진단할 수 있다는 것을 데모로 보여준다."
---

## 개요

Oracle Java Platform Group에서 JVM을 맡고 있는 Senior Director Mikael Vidstedt가 JDK Flight Recorder(JFR)를 처음부터 안내한 세션이다. 발표자는 스스로 "데모에 과하게 기울었다"고 할 만큼 터미널 시연에 시간을 많이 썼다. 앞부분에서는 JFR이 무엇이고 왜 빠른지 설명하고, 이어서 커맨드라인 `jfr` 도구와 `jcmd`로 recording을 다루는 기본 데모, 그리고 지원팀이 recording 파일을 보내오는 상황을 가정한 네 가지 장애 사례 분석을 보여준다. 마지막으로 JMX 원격 제어, JDK Mission Control, 이벤트 스트리밍 API, 대규모 fleet 운영을 정리한다.

발표 내내 반복되는 메시지는 하나다. JFR을 개발할 때만 쓰는 프로파일러로 보지 말고 **프로덕션에서 항상 켜 두라**는 것이다. 기본 설정 오버헤드가 1% 미만이므로 상시 기록이 가능하다. 장애가 난 순간에 recording을 덤프하면 그 직전까지의 이력이 함께 남기 때문에, 발표자는 JFR을 "과거로 돌아가 보는 타임머신"이라고 부른다.

## JFR의 탄생: 비행기 블랙박스에서 온 아이디어 [00:50]

JFR의 출발점은 약 25년 전이다. 발표자는 당시 지금의 HotSpot이 아닌 다른 JVM을 만들고 있었는데, 같은 사무실의 support/sustaining 엔지니어들과 커피 머신 앞에서 자주 마주쳤다. 그들이 가장 힘들어한 것은 JVM에서 정보를 꺼내는 일이었다. JVM은 실행을 최적화하려고 내부적으로 수많은 정보를 이미 수집하고 있었지만, 그 정보가 JVM 안에 갇혀 있어서 고객 문제를 디버깅할 때 쓸 수 없었다.

그래서 항공 산업의 블랙박스, 정확히는 주황색인 flight recorder를 본뜨기로 했다. 정보를 계속 수집해 두고, 필요할 때 잘 포장해서 꺼내 볼 수 있게 하자는 것이다. 이것이 JFR의 핵심 개념이다.

![JDK Flight Recorder In-a-Nutshell 슬라이드](../slides/20_vu0XEBplqpg/02m00s.jpg)

슬라이드로 정리된 JFR의 성격은 다음과 같다.

- **이벤트 기반 기록 프레임워크**: 데이터를 상시 수집해 recording으로 모은다. recording은 필요할 때만 디스크에 쓴다(개념적으로는 모두 메모리 백그라운드에서 일어난다). recording은 그 자체로 완결된 파일이라 오프라인 분석이 가능하다.
- **극히 낮은 오버헤드**: Java 런타임에 내장되어 있고, 기본 설정은 CPU 오버헤드 1% 미만을 목표로 설계됐다. 메모리 오버헤드도 조금 있지만 설정할 수 있다.
- **프로덕션용으로 설계됨**: Oracle도 프로덕션에서 켜 두고 운영한다.

[03:55] JFR은 세 종류의 API를 제공한다. 애플리케이션 수준의 커스텀 이벤트를 만드는 API, recording을 제어하는 API, 데이터를 소비하는 API다. 커스텀 이벤트는 JDK 내장 이벤트와 같은 recording에 들어가므로 시스템의 다른 상황과 연관 지어 볼 수 있다. 분석 도구로는 `$JAVA_HOME/bin/jfr` 같은 커맨드라인 도구, GUI인 JDK Mission Control(JMC), 그리고 직접 만드는 코드나 에이전트가 있다.

## JFR 이벤트의 구조 [04:50]

JFR의 중심 개념은 이벤트와 recording이다. 이벤트 하나는 다음 요소로 이루어진다.

- **타입**: 무엇을 나타내는지. 가비지 컬렉션일 수도 있고, 사용자가 정의한 데이터베이스 쿼리 이벤트일 수도 있다.
- **Event ID**: 스트림 안에서 이벤트를 식별하는 값
- **Timestamp**: 언제 발생했는지
- **Duration**: 선택 사항. 순간적인 이벤트도 있지만, 시작과 끝 사이 시간을 재야 하는 이벤트는 duration을 가진다.
- **Thread**: 이벤트가 생성될 때 실행 중이던 스레드
- **Stack Trace**: 이벤트가 생기기까지의 호출 경로
- **이벤트별 payload**: 이벤트 종류마다 다른 필드

슬라이드("The Anatomy of a JFR Event")의 예시는 사용자 정의 데이터베이스 쿼리 이벤트다. `query`와 `queryResult`가 이 이벤트만의 payload다.

```
com.example.DatabaseQuery {
  startTime = 09:19:52.339 (2026-03-12)
  duration = 0.00742 ms
  query = "SELECT * FROM orders"
  queryResult = "SUCCESS"
  eventThread = "main" (javaThreadId = 3)
  stackTrace = [
    com.example.demo.Database.executeQueryEventWrapper(Query) line: 31
    com.example.demo.Database.executeQuery(Query) line: 7
  ]
}
```

슬라이드의 GC 이벤트 예시는 다음과 같다. `sumOfPauses`, `longestPause`가 이 이벤트에만 있는 필드다.

```
jdk.GarbageCollection {
    startTime = 20:55:24.554 (2026-03-09)
    duration = 2.37 ms
    gcId = 34
    name = "ZGC Minor"
    cause = "Allocation Rate"
    sumOfPauses = 0.00642 ms
    longestPause = 0.00325 ms
    eventThread = "ZDriverMinor" (osThreadId = 17667)
}
```

발표자는 stack trace가 JFR의 핵심 가치라고 강조한다. 무언가가 일어났다는 사실만으로는 부족하고, 왜 일어났는지 추적하려면 거기까지 이어진 호출 경로가 필요하다. stack trace는 원래 수집과 저장 비용이 큰 데이터지만, JVM 자신이기 때문에 이를 매우 효율적으로 처리하는 방법을 찾아냈다고 한다.

## JDK 내장 이벤트 [07:15]

![JDK Built-In Events 슬라이드](../slides/20_vu0XEBplqpg/07m15s.jpg)

JDK는 이미 많은 이벤트를 만들어 낸다. 슬라이드는 발표자가 좋아하는 예시만 모은 것이고 전체 목록은 아니다.

- **Environment**: 운영체제와 CPU 정보, JDK 버전, 애플리케이션을 띄운 command line
- **Libraries**: 스레드 샘플링과 thread dump, 파일 및 네트워크 I/O, 보안 관련 이벤트
  - 보안 쪽에서는 사용 중인 crypto 프로토콜, TLS handshake, X.509 인증서를 기록한다. 예를 들어 "한 달 뒤 만료되는 인증서를 이 애플리케이션이 쓰고 있었다"는 사실이나 벗어나야 할 프로토콜을 쓰고 있다는 사실을 recording에서 찾아낼 수 있다. 이 목록은 계속 늘어나는 중이다.
- **JVM**: 가비지 컬렉션, JIT 컴파일, 클래스 로딩, 예외, 스레드 동기화 등

이만큼 기록하고도 오버헤드가 1% 미만이다.

## 필터링과 설정 [08:55]

낮은 오버헤드를 유지하는 비결 중 하나는 강력한 내장 필터링이다. 모든 이벤트가 항상 중요한 것은 아니다. 락을 잡으려 했는데 바로 잡혔다면 기록할 가치가 거의 없다. 다른 스레드가 락을 쥐고 있어서 기다려야 했다면 기록할 만하다. 그래서 JFR은 다음 기준으로 거른다.

- **이벤트 타입/이름**
- **Threshold/duration**: 예를 들어 락 획득에 20ms 이상 걸렸을 때만 기록
- **Throttling**: 초당 수백만 개 나올 수 있는 이벤트를 "초당 1개"처럼 샘플링

recording 자체에 대한 설정도 있다.

- **Duration**
- **Max size, max age**: 메모리와 디스크 양쪽의 크기
- **File/recording rotation**: 예를 들어 최근 7개 recording만 남기고 계속 순환
- **Stack trace depth**: stack trace는 성능에 영향을 주는 대표 요소라 기록할 프레임 수를 조절할 수 있다. 발표자는 기본값이 64였는지 32였는지 확실히 기억하지 못했다. 애플리케이션에 따라 충분할 수도, 부족할 수도 있다. 깊이를 늘리면 정보는 많아지지만 오버헤드도 올라간다.

[10:27] 발표자는 stack trace 수집 코드를 크게 개선하는 작업이 진행 중이라고 덧붙였다. 특정 릴리스를 약속하지는 않았고, 앞으로 몇 년 안에 상당히 빨라질 것이라고만 했다.

### 설정 방법 [11:35]

가장 기본적인 방법은 애플리케이션을 시작할 때 커맨드라인으로 켜는 것이다. 발표자는 이 방법을 적극 권했다.

```
-XX:StartFlightRecording:<options>
```

옵션이 길어지면 설정 파일(`*.jfc`)로 묶어서 가리킬 수 있다.

```
-XX:StartFlightRecording:settings=<settings file>
```

JDK에는 두 가지 설정 파일이 들어 있다.

- `default` (`default.jfc`): 활성화할 이벤트와 관련 설정을 담은 기본 구성
- `profile` (`profile.jfc`): 프로파일링 정보를 더 수집하는 구성

"오늘의 팁"도 두 가지 있었다.

- **JDK 안에 있는 설정 파일을 직접 수정하지 말 것.** 나중에 누군가 놀라게 되는데, 그게 본인일 수도 있다. 복사해서 쓰면 된다.
- 처음부터 만들고 싶다면 `$JAVA_HOME/bin/jfr configure`로 대화형으로 설정 파일을 만들 수 있다.

## 왜 효율적인가 [13:45]

JFR이 빠른 이유는 크게 세 가지다.

1. **이미 하고 있는 작업에 올라탄다(piggy-back).** JIT 컴파일을 예로 들면, 무엇을 어떻게 컴파일할지 결정하는 정보는 JVM이 원래 갖고 있다. 25년 전의 깨달음도 "이미 있는 정보를 효율적으로 인코딩해서 내보내기만 하면 지원팀에 큰 가치가 된다"는 것이었다.
2. **애플리케이션 스레드의 경로를 최적화했다.** 스레드가 이벤트를 만들 때는 모두 thread-local 버퍼에 쓰고 동기화가 없다. 몇 번의 striding write가 전부이고 보통 캐시에 잘 맞는다. 이후 JVM의 백그라운드 스레드가 이를 모아 recording으로 만들고, 필요하면 디스크에 쓴다. 애플리케이션의 critical path에는 사실상 아무것도 추가되지 않는다.
3. **recording 포맷이 매우 조밀하다.** 문자열이 잔뜩 들어간 JSON 같은 형식이 아니라 바이너리 포맷이다. 많은 정수가 0이거나 64비트를 다 쓰지 않는다는 점까지 활용한다. 그래서 빠르게 생성할 수 있고, 동료에게 보내 오프라인으로 분석하기도 쉽다.

또 recording은 **self-describing**이다. 이벤트 이름, 필드 구성, annotation 같은 메타데이터가 recording 안에 들어 있어서 별도의 스키마 정보를 같이 들고 다닐 필요가 없다. "이 이벤트가 garbage collection이라는 건 알겠는데 정확히 무슨 뜻이지?"라는 질문에 답하는 설명 메타데이터도 함께 들어 있다.

## 데모 1: 기본 사용법 - jfr 도구 [15:43]

데모는 JDK 26(`java version "26" 2026-03-17`, build 26+35-2893) 환경에서 진행됐다. 먼저 고전적인 Hello World를 recording과 함께 실행한다.

```
java -XX:StartFlightRecording:filename=hello.jfr HelloWorld.java
```

실행하면 JFR이 recording을 시작했다는 로그를 남긴다. 따로 지정하지 않았으므로 최대 크기는 기본값 250MB가 된다. Hello World는 금방 끝나므로 곧바로 `hello.jfr` 파일이 생긴다.

이 파일은 `$JAVA_HOME/bin`의 `jfr` 도구로 살펴본다. `jfr` 또는 `jfr help`로 서브커맨드 목록을 볼 수 있다. 화면에 나온 도움말에는 `print`, `view`, `summary` 외에도 recording에서 이벤트·카테고리·스레드를 걸러 내는 `scrub`, 디스크 repository에 남은 chunk를 recording 파일로 합치는 `assemble`, recording을 작은 파일/chunk로 쪼개는 `disassemble`(`--max-chunks`, `--max-size`), `version`이 있었다.

- `jfr summary hello.jfr`: recording 파일 포맷 버전(2.1, JDK 버전이 아님), chunk 수(데이터를 다루기 위해 chunk 단위로 나눈다), 포함된 이벤트 종류와 개수 같은 개요를 보여준다. Hello World의 경우 Chunks 1, Duration 0s였고, 이벤트 수 상위는 `jdk.NativeLibrary` 842개, `jdk.SystemProcess` 799개, `jdk.BooleanFlag` 474개, `jdk.ActiveSetting` 380개 순이었다.
- `jfr print hello.jfr`: 이벤트를 원시 형태로 모두 출력한다. 첫 이벤트는 `jdk.ActiveRecording`, 즉 recording 자신에 대한 정보다(`destination = ".../hello.jfr"`, `disk = true`, `maxAge = Forever`, `flushInterval = 1.00 s`, `recordingDuration = Forever` 등). 그 뒤로 각 이벤트 설정을 나타내는 `jdk.ActiveSetting`(예: `name = "stackTrace"`, `value = "true"`)이 이어진다. 수천 개 이벤트가 나온다. `--json` 옵션으로 JSON 출력도 된다.
- `jfr print --events JVMInformation hello.jfr`: 특정 타입만 거른다.

마지막 명령의 출력은 다음과 같았다.

```
jdk.JVMInformation {
  startTime = 15:16:24.294 (2026-03-17)
  jvmName = "Java HotSpot(TM) 64-Bit Server VM"
  jvmVersion = "Java HotSpot(TM) 64-Bit Server VM (26+35-2893) for bsd-aarch64 JRE (26+35-2893), ..."
  jvmArguments = "-XX:StartFlightRecording:filename=hello.jfr --add-modules=ALL-DEFAULT"
  jvmFlags = N/A
  javaArguments = "jdk.compiler/com.sun.tools.javac.launcher.SourceLauncher HelloWorld.java"
  jvmStartTime = 15:16:24.089 (2026-03-17)
  pid = 38206
}
```

이것이 가장 낮은 수준의 사용법이다. 더 높은 수준의 view는 뒤의 장애 사례에서 나온다.

## 데모 2: 실행 중인 프로세스에 jcmd로 붙기 [18:55]

시작할 때 JFR을 켜는 것을 잊었어도 괜찮다. 발표자는 무한 루프를 도는 `HelloLoop`을 백그라운드로 띄웠다.

```java
public static void main(String[] args) {
    new HelloLoop().doIt();
}

public void doIt() {
    while (true) {
        doItInner();
    }
}

public volatile int sink;

public void doItInner() {
    for (int i = 0; i < 1000; i++) {
        if (sink == i) {
            sink = i + 1;
        }
    }
}
```

예전에는 `jstack`, `jinfo`, `jmap` 같은 도구가 따로 있었지만, 지금은 점점 `jcmd` 하나로 모으고 있다. `jcmd`를 인자 없이 실행하면 로컬 Java 프로세스 목록(JMC, IntelliJ, HelloLoop 등)이 나온다. PID를 주면 해당 JVM이 지원하는 명령 목록이 나오고, `jcmd <pid> VM.info`를 실행하면 OS, CPU(Apple M1 Pro), 메모리, VM 버전 같은 시스템 정보를 받아 온다. 명령 목록에는 JFR 관련 명령도 있다.

```
$ jcmd 38226 JFR.start
Started recording 1. No limit specified, using maxsize=250MB as default.
Use jcmd 38226 JFR.dump name=1 filename=FILEPATH to copy recording data to file.

$ jcmd 38226 JFR.check
Recording 1: name=1 maxsize=250.0MB (running)

$ jcmd 38226 JFR.dump name=1 filename=helloloop.jfr
Dumped recording "1", 398.1 kB written to: /Users/mikael/j1/jfr/0-getting-started/helloloop.jfr

$ jcmd 38226 JFR.stop name=1
Stopped recording "1".

$ jcmd 38226 JFR.check
No available recordings.
```

애플리케이션이 끝날 때까지 기다리지 않고, 그때까지 모인 이벤트를 파일로 내보낼 수 있다는 점이 핵심이다.

### 중간 질의응답 [22:07]

데모 중간에 질문이 많이 나왔다.

- **recording 이름은 무엇인가?** recording을 시작할 때마다 순번 이름이 붙고, 여러 recording이 동시에 돌 수 있다. 다만 실제로 수집되는 데이터는 한 벌뿐이다. 설정이 다른 recording 여러 개가 돌면 설정의 합집합이 수집된다. 설정별로 데이터를 따로 나누는 것은 비용이 너무 크기 때문이다.
- **duration을 최소 20분으로 잡으라는 글을 봤는데 적절한가?** 애플리케이션에 따라 다르다. Oracle 안에서도 서비스 팀마다 기준이 다르다. 문제가 났을 때 되돌아볼 과거 데이터가 충분해야 하므로, 메모리나 디스크에 얼마나 보관할 수 있는지에 따라 정해야 한다.
- **safepoint bias가 있나?** 예전에는 있었지만 고쳤다. JDK 25 무렵 들어간 **cooperative sampling** 덕분이다. JVM은 stack을 걷기 위해 필요한 정보가 있는 지점, 즉 safepoint에서 스레드를 멈춰야 한다. safepoint에서만 샘플을 얻으면 대표성 없는 정보가 된다. 이제는 safepoint가 아닌 곳에서 스레드를 멈추면 필요한 최소한의 정보만 잡고 스레드를 계속 진행시킨 뒤, 나중에 상태를 재구성해서 stack을 걷는다. 오버헤드는 있지만 신경 쓸 수준은 아니라고 한다. 사용자 입장에서는 그 지점의 정확한 샘플이 그대로 나온다.
- **기록은 비동기인가?** 이벤트 데이터는 thread-local 버퍼에 쌓이고 백그라운드에서 정리된다. JFR이 이벤트에 반응해 동작하는 구조는 아니다. 메모리 버퍼가 차거나 약 1초마다 디스크로 내려간다.
- **profile 설정의 오버헤드는?** 정보를 더 많이 모으므로 오버헤드도 더 크지만, 애플리케이션을 무릎 꿇릴 수준은 아니다. default의 1% 미만은 "soft guarantee"다. 2% 정도냐는 질문에는 숫자를 모르니 직접 측정해서 알려 달라고 답했다.
- **할당 샘플링이 큰 객체 쪽으로 편향되지 않나?** 구체적인 답은 없었다. 편향을 피하려 노력하고 있고 실제 사용 사례에서는 충분히 쓸 만하다고 본다. 정확도와 성능 사이에는 늘 균형이 필요하다고 했다.
- **virtual thread에서도 stack trace가 되나?** 된다. Loom 설계 단계부터 반영되어 함께 구현됐다.
- **AsyncGetCallTrace와 비교하면?** AsyncGetCallTrace는 지원되지 않는 HotSpot 내부 C 함수인데, 많은 프로파일러가 이를 쓴다. 발표자는 JFR의 stack trace 수집이 항상 더 빠를 것이고, 특히 안전성 면에서 차이가 크다고 답했다. AsyncGetCallTrace를 쓰면 VM에 원치 않는 일을 할 수 있으니 "알아서 책임져야" 한다. 이를 대체할 로직을 점진적으로 구현하고 있다고 덧붙였다.

## 데모 3: 장애 사례 분석 - jfr view [28:24]

후반 데모는 팀원 Erik Gahlin이 준비한 가상의 지원 사례 네 개다(자막의 "Eric Galen"은 JFR 개발자 Erik Gahlin으로 추정). 지원팀이나 고객이 "뭔가 이상하다, 도와 달라"며 JFR recording을 보내온 상황을 가정한다. 여기서는 `jfr print` 대신 **`jfr view`**를 쓴다. view는 이벤트 데이터를 집계해서 사람이 읽기 쉬운 형태로 보여준다.

### 사례 1: 원인 모를 느림 - CPU 과부하 [29:27]

"애플리케이션이 느린데 이유를 모르겠다"며 `few-requests-per-minute.jfr`이 도착했다. 먼저 `jfr view cpu-load`로 CPU 사용률을 본다.

| 항목 | Minimum | Average | Maximum |
|---|---|---|---|
| JVM User | 82.55% | 86.06% | 87.94% |
| JVM System | 1.62% | 1.70% | 1.82% |
| Machine Total | 96.37% | 97.04% | 97.82% |

머신이 CPU를 거의 다 쓰고 있고, 그 대부분이 JVM의 user 시간이다.

![jfr view hot-methods 결과](../slides/20_vu0XEBplqpg/30m35s.jpg)

이어서 `jfr view hot-methods`로 실행이 집중된 메서드를 정렬해 본다.

| Method | Samples | Percent |
|---|---|---|
| spec.jbb.DeliveryTransaction.preprocess() | 93 | 28.01% |
| java.util.HashMap.getNode(Object) | 47 | 14.16% |
| java.util.TreeMap.successor(TreeMap$Entry) | 29 | 8.73% |
| spec.jbb.CustomerReportTransaction.process() | 28 | 8.43% |
| spec.jbb.infra.Util.XMLTransactionLog.clear() | 14 | 4.22% |

`DeliveryTransaction.preprocess()`가 CPU의 약 30%를 차지하므로 여기서부터 보면 된다. 발표자는 `getNode`나 `successor`도 이 메서드와 가까운 관계일 것이라고 짐작했다.

### 사례 2: 지연에 민감한 서비스의 느린 요청 - GC pause [30:31]

한 자릿수 밀리초 응답이 중요한 업무 애플리케이션에서 일부 요청이 느리다는 사례다. `jfr view cpu-load some-slow-requests.jfr`을 보면 CPU는 별로 바쁘지 않다. JVM User 평균 9.06%(8.91~9.18%), JVM System 평균 0.02%, Machine Total 평균 20.59%(17.03~35.32%)다. 그래서 `jfr view gc-pauses`로 GC를 보니 P99, P99.9와 함께 **Maximum Pause Time이 206ms**다. 목표가 한 자릿수 ms라면 분명한 문제다.

![jfr view jvm-information으로 Serial GC 사용 확인](../slides/20_vu0XEBplqpg/32m30s.jpg)

원인을 찾으려고 `jfr view jvm-information`을 실행하면 VM 인자가 보인다.

```
VM Arguments: -Xms3g -Xmx3g -XX:+UseSerialGC -XX:StartFlightRecording=filename=
              some-slow-requests.jfr --add-modules=ALL-DEFAULT
```

누군가 Serial GC를 지정해 두었다. Serial GC는 pause time을 줄이려는 GC가 아니고, 작은 머신에서 효율적으로 돌기 위한 GC다. (발표자는 이 recording이 JDK 26이 아니라 25.0.2였던 점을 사과했다.) 팀에 ZGC로 바꾸게 하고 새 recording `zgc-requests.jfr`을 받아 같은 명령을 돌리면, 최대 pause가 0.00825ms, 즉 마이크로초 단위로 떨어진다.

![jfr view gc로 본 ZGC 개별 컬렉션](../slides/20_vu0XEBplqpg/33m50s.jpg)

`jfr view gc`는 개별 컬렉션 목록을 보여준다. ZGC Major/Minor 컬렉션마다 GC 전후 힙 크기와 longest pause가 표시되는데, 모두 0.003~0.008ms 수준이다.

### 사례 3: 메모리 누수 - Old Object Sample [33:41]

가장 복잡한 사례다. 운영팀이 "수백만 요청 뒤에 서비스가 메모리 부족으로 죽는다"고 보고한다. 미리 다음 옵션으로 실행하게 해 두었다.

```
java -XX:StartFlightRecording:settings=profile,filename=memory-leak.jfr,path-to-gc-roots=true
```

`path-to-gc-roots=true`는 힙 위 객체들의 참조 관계를 더 수집해서, 객체가 어디에 붙잡혀 있는지 따질 수 있게 해 준다.

누수를 찾는 논리는 이렇다. JFR은 객체를 샘플링해서 얼마나 오래 살아 있는지 추적한다. recording 직전에 할당된 객체는 아직 누수라고 볼 수 없다. 다음 GC에 치워질 수도 있다. 애플리케이션 시작 직후 할당된 객체도 대개 원래 살아 있어야 할 객체다. 그러니 **시작 후 몇 분 뒤부터 recording 몇 분 전 사이**에 할당되어 아직 살아 있는 객체가 의심 대상이다.

1. `jfr view recording memory-leak.jfr`로 recording 길이를 확인한다. Event Count 1,519,818, First Recorded Event 06:42:24, Last Recorded Event 07:03:55, Length of Recorded Events 21m 31s, Dump Reason "Shutdown requested from Java"였다.
2. `jfr print --events OldObjectSample memory-leak.jfr`로 오래 살아남은 객체 샘플을 본다.
3. `objectAge`가 5분 이상 15분 이하인 것을 찾는다. `objectAge = 9 m 23 s`(lastKnownHeapUsage 133.7 MB)인 객체 하나를 골랐다.

이 이벤트에는 stack trace와 함께 **힙 위의 참조 체인**이 나온다. 화면의 출력은 다음과 같다.

```
objectAge = 9 m 23 s
lastKnownHeapUsage = 133.7 MB
object = [
  byte[36]
  value : java.lang.String
  id : com.example.login.Login$LoginWork
  key : java.util.HashMap$Node
  [465452] : java.util.HashMap$Node[2097152]
  table : java.util.HashMap Size: 1000332
  map : java.util.HashSet
  c : java.util.Collections$SynchronizedSet
  currentLogins : java.lang.Class Class Name: com.example.login.Login
  [1] : java.lang.Object[10]
  elementData : java.util.ArrayList Size: 8
  classes : com.sun.tools.javac.launcher.MemoryClassLoader
  contextClassLoader : java.lang.Thread Thread Name: helidon-shutdown-thread
]
arrayElements = 36
root = {
  description = N/A
  system = "Thread OopStorage"
}
```

위에서부터 읽으면 Java `String`이 내부 byte 배열을 갖고, 이 문자열이 `LoginWork` 객체의 `id` 필드이며, 그 객체가 `HashSet`(내부적으로 `HashMap`)의 키로 들어 있다. 이 HashSet은 `Login` 클래스의 static 필드 `currentLogins`다. HashMap 내부의 node 배열 길이는 **약 200만(2,097,152)**, 맵 크기는 1,000,332였다. 맞는 경우도 있겠지만 이 애플리케이션에서는 그럴 리가 없으니 결정적 단서다. 함께 나온 stack trace는 다음과 같다.

![OldObjectSample 이벤트의 stack trace](../slides/20_vu0XEBplqpg/37m45s.jpg)

```
stackTrace = [
  java.util.UUID.toString() line: 464
  com.example.login.Login.handle(ServerRequest, ServerResponse) line: 33
  io.helidon.webserver.http.HttpRoutingImpl$RoutingExecutor.doRoute(...) line: 165
  ...
]
```

`Login` 클래스 33번째 줄을 보면 된다. 코드는 일부러 단순하게 만든 예제다.

```java
public final class Login {
  private static final System.Logger LOG = System.getLogger(Login.class.getName());
  private static final Set<LoginWork> currentLogins = Collections.synchronizedSet(new HashSet<>());

  static final class LoginWork {
    final String id;
    final String username;

    LoginWork(String id, String username) {
      this.id = id;
      this.username = username;
    }
  }

  public static void handle(ServerRequest req, ServerResponse res) {
    String username = null;
    String id = UUID.randomUUID().toString();
    try {
      Parameters params = req.content().as(Parameters.class);
      username = params.first("username").orElseThrow();
      String password = params.first("password").orElseThrow();

      currentLogins.add(new LoginWork(id, username));

      Database.checkValidUser(username, password);
      res.status(200).send("OK id=" + id + " user=" + username);
      LOG.log(Level.DEBUG, "Login complete id=" + id + " user=" + username + " simultaneous logins: " + currentLogins.size());
    } catch (Exception e) {
      res.status(401).send("Unauthorized");
    } finally {
      currentLogins.remove(new LoginWork(id, username));
    }
  }
}
```

로그인 서비스가 진행 중인 로그인을 추적하려고 `new LoginWork(id, username)`을 `HashSet`에 넣고, 끝나면 **새 `LoginWork` 인스턴스를 만들어** 제거하려 한다. 그런데 `LoginWork`가 `hashCode`와 `equals`를 구현하지 않았으므로 제거가 아무 효과도 없고, 맵은 계속 커진다. 해결책은 세 가지다.

- `hashCode`/`equals`를 구현한다.
- 넣었던 같은 객체로 제거한다.
- `LoginWork`를 **record**로 바꾼다. record는 `hashCode`와 `equals`를 자동으로 갖는다.

비교를 위해 정상 버전 `no-memory-leak.jfr`도 준비되어 있었다.

청중 질문: 클래스에 HashMap이 10~15개 있다면 어느 맵인지 어떻게 아나? 참조 체인은 객체가 어떻게 참조되는지 거꾸로 추적해 주지만 필드 단위 줄 번호는 없다. stack trace를 보면 해당 줄이 어느 맵을 건드리는지 알 수 있을 것이라고 답했다.

### 사례 4: 응답 없음 - 예외 폭주 [39:52]

DevOps 팀이 애플리케이션이 전혀 응답하지 않는다며 `no-response.jfr`을 보낸다. 발표자는 감으로 예외부터 본다. `jfr view exception-by-type no-response.jfr`로 예외 타입별 집계를 보면 가장 많이 던져진 예외가 `java.sql.SQLException`이다.

| Class | Count |
|---|---|
| java.sql.SQLException | 380 |
| java.lang.NoSuchMethodError | 42 |
| com.sun.tools.javac.code.Types$FunctionDescriptorLookupError | 19 |
| java.lang.ClassNotFoundException | 6 |
| java.lang.IncompatibleClassChangeError | 5 |
| java.net.SocketException | 2 |
| 기타(UncheckedIOException, IOException, Helidon 관련 예외 등) | 각 1 |

SQL 예외가 이렇게 많다는 것부터 수상하다.

![jfr view exception-by-message 결과](../slides/20_vu0XEBplqpg/40m35s.jpg)

`jfr view exception-by-message`로 메시지별로 묶어 보면 원인이 바로 보인다.

```
No suitable driver found for jjdbc:oracle:thin:@//dbhost.example.com:1521/ORCLPDB1   380
```

JDBC URL이 `jjdbc:`로 잘못 적혀 있어서 데이터베이스 드라이버를 찾지 못하고 있다. 원시 이벤트를 직접 보는 것보다 view로 집계하면 사람이 훨씬 빨리 소화할 수 있다는 것이 이 데모의 요점이다.

### 보너스: health-report 에이전트 [40:54]

마지막으로 JFR로 만든 Java 에이전트 `health-report`를 보여준다(`java -javaagent:health-report.jar HelloLoop.java`). 첫 시도에서는 jar 경로를 잘못 줘서 실패했지만 다시 실행해 성공했다. 애플리케이션용 `top` 같은 도구로, 화면이 계속 갱신된다.

![health-report 에이전트 출력](../slides/20_vu0XEBplqpg/41m35s.jpg)

화면 상단에는 GC 종류(G1Old/G1New), Old/Young 컬렉션 횟수와 pause 평균/최대, 힙(초기/사용/커밋), 할당률, CPU(머신/JVM user/system), 스레드 수, 클래스 수, safepoint, 최대 컴파일 시간이 나온다. 아래에는 Top Allocation Methods(`ArrayList.iterator()` 14.04% 등)와 Hot Methods(`HelloLoop.doItInner()` 98.48%)가 표시된다. 앞의 HelloLoop 코드에서 예상한 그대로다.

## JFR 제어 방법 정리 [41:55]

데모에서 본 제어 방법을 슬라이드로 정리했다.

```
# At JVM process start-up, on the command line
java -XX:StartFlightRecording:<jfr options> ...

# After-the-fact, using jcmd
jcmd <pid> JFR.start
jcmd <pid> JFR.dump filename=recording.jfr name=<id>
jcmd <pid> JFR.stop name=<id>
```

여기에 **JMX** 경로가 하나 더 있다. `jdk.management.jfr.FlightRecorderMXBean`(ObjectName `jdk.management.jfr:type=FlightRecorder`)을 쓰면 JMX 연결만 확보해도 원격에서 recording을 시작하고, 데이터를 가져오고, 분석할 수 있다. 슬라이드에 나온 주요 메서드는 `cloneRecording`, `closeRecording`, `closeStream`, `copyTo`, `getConfigurations`, `getEventTypes`, `getRecordingOptions`, `getRecordings`, `getRecordingSettings`, `newRecording`, `openStream`, `readStream` 등이다.

## JDK Mission Control [42:58]

![JDK Mission Control 화면](../slides/20_vu0XEBplqpg/43m05s.jpg)

GUI 도구인 JDK Mission Control(JMC)에서도 앞에서 커맨드라인으로 한 작업을 대부분 할 수 있다. 1:1로 똑같지는 않고 JMC만의 view도 있다. 스레드 목록, CPU 사용률, 힙, method profiling, 할당, throttle 타임라인과 stack trace별 샘플 비율을 그래픽으로 보여 주어 더 친숙하게 볼 수 있다.

## 이벤트 스트리밍 API [43:35]

분석은 커맨드라인 도구 말고 API로도 할 수 있다. 이를 event streaming API라고 부른다(JEP 349). 세 가지 형태가 있다.

**같은 프로세스 안에서 처리**: 애플리케이션 자신이 JFR 이벤트를 처리한다. 콜백은 이벤트를 출력하는 메서드 참조지만, 다른 이벤트를 켜거나 recording을 덤프하는 등 무엇이든 할 수 있다. `start()`가 처리 스레드를 실제로 시작한다.

```java
Configuration config = Configuration.getConfiguration("default");
try (var stream = new RecordingStream(config)) {
    stream.onEvent("jdk.GarbageCollection", System.out::println);
    stream.start();
}
```

**같은 머신의 다른 프로세스에서 처리**: 파일 시스템의 repository를 통해 같은 API를 쓴다. (발표자는 슬라이드에서 괄호 하나가 빠졌다고 지적했다.)

```java
try (var stream = EventStream.openRepository(path)) {
    stream.onEvent("jdk.GarbageCollection", System.out::println);
    stream.start();
}
```

**JMX로 원격 처리**: JMX 연결을 얻는 부분만 다르고 나머지 모양은 거의 같다.

```java
var url = "service:jmx:rmi:///jndi/rmi://" + host + ":" + port + "/jmxrmi";
var connection = JMXConnectorFactory.connect(new JMXServiceURL(url))
    .getMBeanServerConnection();

try (var stream = new RemoteRecordingStream(connection)) {
    stream.onEvent("jdk.GarbageCollection", System.out::println);
    stream.start();
}
```

시간이 부족해 건너뛴 슬라이드 중에는 이 API를 **단위 테스트**에 쓰는 예가 있었다(Q&A 중 화면에 잠깐 나왔다). JEP 421(Deprecate Finalization for Removal)에 맞춰 새 finalizer가 추가되지 않았는지 검증하는 코드다.

```java
try (var stream = new RecordingStream()) {
    stream.enable("jdk.FinalizerStatistics");
    stream.onEvent("jdk.FinalizerStatistics", event -> {
        classesWithFinalizers.add(event.getClass("finalizableClass").getName());
    });

    stream.startAsync();

    // execute application code

    stream.stop();

    assertTrue(classesWithFinalizers.isEmpty());
}
```

## 대규모 환경에서의 JFR과 JMS [45:06]

JFR은 JVM 하나가 아니라 수만 대 규모의 fleet을 염두에 두고 설계됐다. 인스턴스당 오버헤드가 작으므로 다음 패턴이 가능하다.

- 모든 서비스에서 JFR을 켜고 데이터를 계속 수집한다. 단, 반드시 저장할 필요는 없다.
- SLA 위반이나 latency spike 같은 이상을 감시하다가, 감지되면 **과거 데이터까지 포함해** recording을 덤프한다.
- `jfr` 도구, JMC, 커스텀 도구로 오프라인 심층 분석을 한다.

이렇게 하면 "쿼리가 오래 걸렸는데, 같은 시각에 GC가 있었나, 아니면 DB 연결 문제였나" 같은 질문에 답할 수 있다.

![Java Management Service 워크플로](../slides/20_vu0XEBplqpg/46m30s.jpg)

Oracle의 OCI 네이티브 서비스인 **Java Management Service(JMS)**는 대규모 JVM fleet을 모니터링하며, JFR이 핵심 구성 요소다. 머신에 접속하지 않고 fleet 전체의 recording을 관리한다. 흐름은 네 단계다.

1. **Select App**: JMS fleet inventory에서 대상 선택
2. **Start JFR**: 콘솔이나 CLI로 원격에서 recording 시작
3. **Auto-Collect**: JFR 파일을 Object Storage로 업로드
4. **Analyze**: JMS가 recording을 처리해 성능이나 crypto 관련 인사이트 제공

분석 엔진은 두 가지다. Performance Analysis는 GC 튜닝, 힙 크기, 스레드 최적화, JIT 권고를 제공한다. Crypto Event Analysis는 약한 알고리즘, 만료 예정 인증서, 로드맵 준수 여부를 다룬다. 다음 슬라이드는 장점을 정리한다. 머신 접근 불필요, 프로덕션에서 안전한 상시 모니터링, 약한 암호와 만료 인증서의 사전 탐지, JFR 파일을 직접 파싱할 필요 없는 자동 분석, GC/힙/스레드/시작 최적화에 대한 파라미터 권고, Object Storage 중앙 보관이다(oracle.com/java/jms).

## 요약과 참고 자료 [46:55]

마지막 요약 슬라이드는 다섯 줄이다. 이벤트 기록 프레임워크, 강력하고 유연한 설정, 필요할 때 디스크에 쓰고 오프라인 분석 가능, 극히 낮은 오버헤드, 그리고 "Designed for use in production!" 발표자는 "프로덕션에서 쓰라"는 말을 마지막으로 한 번 더 했다.

참고 자료로 소개한 링크는 다음과 같다.

- dev.java: https://dev.java/learn/jvm/jfr/
- inside.java: https://inside.java/tag/jfr
- 문서: https://docs.oracle.com/en/java/javase/26/jfapi
- javadoc: https://docs.oracle.com/en/java/javase/26/docs/api/jdk.jfr/jdk/jfr/package-summary.html
- JEP 328 Flight Recorder: https://openjdk.org/jeps/328
- 데모와 샘플: https://github.com/flight-recorder, https://github.com/jaokim/inside-java-dumpster
- JMC: https://www.oracle.com/java/technologies/jdk-mission-control.html
- JMS: https://oracle.com/java/jms

## Q&A [47:10]

**Q. 프로덕션에서 상시 기록하다가 latency 증가 같은 문제가 생길 때만 덤프하라고 했는데, profile 설정으로 따로 처리해야 하나?**
그렇지 않다. default 설정에 분석에 중요한 정보가 이미 많이 들어 있고, 프로덕션에서 켜 둘 만큼 오버헤드도 낮다. 문제 종류에 따라 정보를 더 켜면 된다. 예를 들어 실제 현장에서는 stack frame이 수천 개이고 맨 아래에 원인이 있는 경우도 있어서, 그럴 때는 stack depth를 늘린다. 시작점으로는 default가 좋다.

**Q. 정보를 많이 켜면 파일이 heap dump처럼 커지지 않나?**
heap dump는 힙 전체를 쓰고 인코딩도 조밀하지 않아서 크다. JFR recording은 담긴 정보에 비하면 매우 작다. 예를 들어 stack trace를 문자열로 이벤트마다 넣는 순진한 방식 대신, 프레임마다 stack frame string pool을 가리키는 ID만 둔다. 이벤트 자체는 작고, 메타데이터는 조금 크지만 모든 이벤트가 재사용한다.

**Q. GC 로그처럼 OutOfMemory가 났을 때 자동으로 덤프하는 설정이 있나?**
이벤트 스트리밍 API로 구현할 수 있다. 앞의 코드에서 `jdk.GarbageCollection` 대신 원하는 조건의 이벤트를 구독하고, `System.out::println` 대신 recording을 디스크에 덤프하는 동작을 넣으면 된다. 이벤트에 반응하는 방식은 자유롭게 짤 수 있다.

**Q. 프로덕션에서 JFR을 켰을 때(특히 profile 설정) 성능이 얼마나 떨어지는지 실시간으로 추정해 주나?**
성능 요구 수준은 각 배포 환경이 정할 일이라 JFR이 알 수 없다. default 설정은 많은 애플리케이션에서 측정해 오버헤드가 낮음을 확인했지만, 오버헤드를 보여주는 내장 기능은 없다.

## 정리

- JFR은 JVM이 원래 갖고 있던 정보를 thread-local 버퍼와 조밀한 self-describing 바이너리 포맷으로 내보내는 이벤트 기록 프레임워크다. 기본 설정 오버헤드는 1% 미만이며 프로덕션 상시 사용을 전제로 설계됐다.
- 시작할 때 `-XX:StartFlightRecording`으로 켜는 것이 기본이다. 잊었다면 `jcmd <pid> JFR.start/dump/stop`으로 실행 중에도 다룰 수 있다. 설정은 `default.jfc`를 직접 고치지 말고 복사하거나 `jfr configure`로 만든다.
- 원시 이벤트(`jfr print`)보다 `jfr view`가 진단에 훨씬 빠르다. `cpu-load`, `hot-methods`, `gc-pauses`, `gc`, `jvm-information`, `exception-by-type`, `exception-by-message`만으로도 CPU 과부하, 잘못된 GC 선택, 잘못된 JDBC URL을 바로 찾았다.
- 메모리 누수는 `path-to-gc-roots=true`로 기록하고, `OldObjectSample` 이벤트에서 적당히 오래 살아남은 객체의 참조 체인과 stack trace를 따라가면 찾을 수 있다. `hashCode`/`equals`가 없는 키를 맵에 넣는 실수는 record로 막을 수 있다.
- 이벤트 스트리밍 API(`RecordingStream`, `EventStream.openRepository`, `RemoteRecordingStream`)를 쓰면 이상 감지 시 자동 덤프, 커스텀 모니터링 에이전트, finalizer 금지 같은 단위 테스트까지 만들 수 있다.
- 대규모 환경에서는 "항상 수집하고, 이상이 생기면 과거 데이터까지 덤프하고, 오프라인으로 분석한다"는 패턴이 핵심이다. Oracle JMS가 이를 fleet 단위로 자동화한다.
