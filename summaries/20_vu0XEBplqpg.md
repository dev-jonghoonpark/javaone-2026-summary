---
index: 20
id: vu0XEBplqpg
title: "The Power of JDK Flight Recorder: Efficient Profiling and Troubleshooting for Java Applications"
title_ko: "JDK Flight Recorder의 힘: Java 애플리케이션을 위한 효율적 프로파일링과 트러블슈팅"
speakers: ["Mikael Vidstedt (Oracle)"]
type: talk
category: observability
tags: ["JFR", "JDK Flight Recorder", "jcmd", "JDK Mission Control", "Event Streaming", "Memory Leak", "Profiling"]
tldr: "JFR은 오버헤드 1% 미만의 이벤트 기반 상시 기록 프레임워크로, 프로덕션에서 항상 켜 두고 jfr view, jcmd, 이벤트 스트리밍 API로 CPU, GC, 메모리 누수, 예외 문제를 진단할 수 있다는 것을 데모 중심으로 보여준다."
---

## 한눈에 보기
Oracle의 Mikael Vidstedt가 JDK Flight Recorder(JFR)의 개념과 사용법을 데모 중심으로 안내한 세션이다. 약 25년 전 JVM 내부에 이미 있는 정보를 지원팀이 꺼내 쓸 수 없다는 문제에서 출발해, 항공기 블랙박스처럼 정보를 상시 수집하고 필요할 때 덤프하는 구조로 만들어졌다. 핵심 메시지는 "프로덕션에서 켜 두라"는 것이다. 기본 설정에서 오버헤드가 1% 미만이고, 문제가 생긴 순간 과거로 돌아가 원인을 볼 수 있는 타임머신 역할을 한다. 커맨드라인 jfr 도구의 view 기능으로 CPU 과부하, GC pause, 메모리 누수, 예외 폭주 사례를 진단하는 과정을 보여주고, 이벤트 스트리밍 API와 원격 제어 방법도 소개한다.

## 주요 내용
### JFR의 탄생과 기본 개념 [00:00]
- 이벤트 기반 기록 프레임워크이며, 데이터를 상시 메모리에 수집하다가 필요할 때 디스크에 recording 파일로 덤프한다. recording은 독립적이라 오프라인 분석이 가능하다.
- 기본 설정 기준 CPU 오버헤드 1% 미만, 메모리 오버헤드는 설정 가능하다. 개발용 프로파일러로만 보기 쉽지만 진가는 프로덕션 진단에서 발휘된다.
- 이벤트 생산 API(커스텀 이벤트), recording 제어 API, 소비·분석 API가 있으며, 분석 도구로 CLI와 GUI인 JDK Mission Control이 있다.

### 이벤트와 내장 이벤트 [04:09]
- 이벤트는 타입, ID, 타임스탬프, 선택적 duration, 스레드, stack trace, 이벤트별 필드(예: GC 이벤트의 sum of pauses, longest pause)로 구성된다.
- stack trace는 JFR의 핵심 가치이며, 일반적으로 비싼 수집·저장을 JVM이 매우 효율적으로 처리한다.
- 내장 이벤트: OS/CPU, JDK 버전, 커맨드라인, 스레드 샘플링, 파일·소켓 IO, 보안(사용 중인 crypto 프로토콜, TLS handshake, 인증서 만료 확인 가능), GC, JIT, 클래스 로딩, 예외, 동기화 등.
- 필터링: 이벤트 타입별, duration 임계값별(예: 락 획득이 20ms 이상일 때만 기록), throttling(초당 1건 등).
- 설정: 커맨드라인, 파일, API로 가능하다. recording 크기, 파일 로테이션, stack depth(기본 64 정도)를 조정할 수 있다. stack trace 수집 성능은 앞으로 크게 개선될 예정이다.

### 시작 방법과 설정 파일 [11:31]
- `-XX:StartFlightRecording`으로 시작 시 활성화한다. 내장 설정 파일은 `default.jfc`와 더 많은 정보를 담는 `profile.jfc` 두 가지다.
- 내장 파일을 직접 수정하지 말고 복사해서 쓰자. `jfr configure`로 대화형으로 설정 파일을 만들 수 있다.
- 효율의 비결: JIT 등 JVM이 이미 수집하는 정보를 재활용하고, 이벤트는 동기화 없이 thread-local 버퍼에 기록한 뒤 백그라운드 스레드가 처리한다. 파일 포맷은 조밀한 바이너리이며 메타데이터를 포함한 self-describing 형식이다.

### 데모: jfr 도구와 jcmd [15:43]
- Hello World를 `-XX:StartFlightRecording:filename=hello.jfr`로 실행하면 기본 최대 파일 크기 250MB로 기록된다.
- `jfr summary`(파일 버전 2.1, chunk, 이벤트별 개수), `jfr print`(원시 이벤트, `--json`, `--events jdk.JVMInformation` 필터).
- JStack, JInfo, JMap 등은 점점 jcmd로 통합되고 있다. 실행 중 프로세스에 `JFR.start`, `JFR.check`, `JFR.dump`, `JFR.stop`을 사용할 수 있다.
- Q&A: 여러 recording을 동시에 돌리면 설정의 합집합이 수집된다. 보관 기간은 애플리케이션과 허용 저장량에 따라 다르다. safepoint bias는 JDK 25의 cooperative sampling으로 해결됐다(safepoint가 아닌 지점에서 최소 정보만 잡고 이후 재구성). virtual thread의 stack trace도 지원하며, 비공식 내부 API인 AsyncGetCallTrace보다 빠르고 안전하다.

### 데모: 실전 진단 시나리오 [28:24]
- 팀원 Erik Gahlin이 준비한 가상 사례를 `jfr view`로 분석했다. view는 이벤트를 집계해 사람이 읽기 쉬운 형태로 보여준다.
- 느린 애플리케이션: `cpu-load`로 머신 전체 CPU가 높음을 확인하고, `hot-methods`로 특정 메서드가 CPU의 약 30%를 쓰는 것을 찾았다.
- 지연 민감 서비스: CPU는 여유롭지만 `gc-pauses`에서 최대 pause가 206ms였다. `jvm-information`으로 Serial GC를 쓰고 있음을 확인했고, ZGC로 바꾸자 pause가 마이크로초 단위로 줄었다.
- 메모리 누수: `path-to-gc-roots=true`로 기록한 파일에서 `jdk.OldObjectSample` 이벤트 중 수명이 5~15분인 객체를 찾았다. 참조 체인에서 약 200만 엔트리를 가진 HashMap 노드 배열을 발견했고, 원인은 `LoginWork` 클래스가 equals/hashCode를 구현하지 않아 remove가 동작하지 않는 것이었다. 같은 인스턴스를 쓰거나 record로 바꾸면 해결된다.
- 무응답: `exceptions`에서 SQLException이 최다였고, `exception-by-message`로 "No suitable driver found"를 확인했다.
- JFR 기반 Java agent로 top처럼 GC, CPU, 할당 상위 메서드, hot method를 실시간 표시하는 health report도 시연했다.

### 원격 제어, Mission Control, 이벤트 스트리밍 [41:55]
- `FlightRecorderMXBean`으로 JMX를 통해 원격으로 recording을 시작하고 데이터를 받을 수 있다.
- JDK Mission Control은 CLI와 거의 같은 데이터를 GUI로 보여준다.
- 이벤트 스트리밍 API: 같은 프로세스 안의 `RecordingStream`(예: `jdk.GarbageCollection` 이벤트 구독), 같은 머신에서의 `EventStream.openRepository()`, JMX를 통한 `RemoteRecordingStream`. 형태가 거의 같다.

### 대규모 운영과 Q&A [45:06]
- 수만 개 JVM 규모의 fleet에서도 사용 가능하도록 설계됐다. 항상 켜 두고 latency spike나 에러 발생 시에만 덤프하면 그 시점의 GC, DB 연결 등을 함께 볼 수 있다. Oracle Java Management Service(OCI)가 fleet 단위 JFR 제어를 제공한다.
- recording은 heap dump보다 훨씬 작다. stack frame은 문자열 대신 ID로 상수 풀을 참조한다.
- OOM 시점 덤프 같은 조건부 동작은 이벤트 스트리밍으로 이벤트를 구독해 조건에 따라 dump하도록 구현할 수 있다. JFR 자체에 오버헤드 측정 기능은 없다.

## 인상적인 포인트
- 발표 내내 반복된 메시지 "use it in production". JFR은 처음부터 프로덕션 상시 사용을 전제로 설계됐다.
- safepoint bias 문제는 JDK 25의 cooperative sampling으로 해결됐다는 답변.
- 메모리 누수 데모에서 equals/hashCode를 빠뜨린 클래스 하나가 200만 엔트리짜리 HashMap을 만든 과정을 참조 체인과 stack trace로 라인 단위까지 추적했다.
- 기본 jfc 파일을 수정하지 말라는 팁: "Chances are that that will surprise somebody later and that somebody may be you."

## 실무 적용 포인트
- 프로덕션 JVM에 `-XX:StartFlightRecording`을 기본으로 켜 두고, 미처 켜지 못한 프로세스는 `jcmd <pid> JFR.start`로 즉시 기록을 시작하자.
- 문제 분석은 `jfr view`(cpu-load, hot-methods, gc-pauses, exceptions, exception-by-message 등)부터 시작하면 원시 이벤트보다 빠르게 원인에 접근할 수 있다.
- 메모리 누수가 의심되면 `path-to-gc-roots=true`로 기록하고 `jdk.OldObjectSample`의 object age와 참조 체인을 확인하자.
- 이벤트 스트리밍 API로 특정 조건(지연 급증, 에러)에서 자동으로 recording을 덤프하는 경보 체계를 만들 수 있다.
