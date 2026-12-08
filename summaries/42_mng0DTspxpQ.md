---
index: 42
id: mng0DTspxpQ
title: "Post-Mortem JVM Crash Analysis with jcmd"
title_ko: "jcmd로 하는 JVM 크래시 사후 분석"
speakers: ["Fairoz Matte (Oracle)"]
type: talk
category: observability
tags: ["jcmd", "JEP 528", "Core Dump", "Minidump", "Serviceability Agent", "Crash Analysis", "Process Revival", "JDK 27"]
tldr: "JEP 528은 jcmd가 살아 있는 JVM뿐 아니라 core 파일과 minidump에도 같은 진단 명령을 실행하게 해 준다. 크래시 당시와 같은 가상 주소에 libjvm과 JVM 내부 메모리를 다시 매핑하는 'revival helper' 프로세스로 죽은 JVM을 잠깐 되살려 Thread.print, GC.heap_dump, GC.class_histogram 같은 명령을 그대로 실행하는 방식이며, JDK 27 통합을 목표로 한다."
---

## 개요

발표자 Fairoz Matte는 Oracle JPG(Java Platform Group)의 JVM Sustaining Engineering 팀 Principal Member of Technical Staff다. 실제 고객의 JVM 크래시를 분석하는 일을 하는 사람으로서, 크래시 분석 과정에서 겪어 온 불편을 JEP 528 "Post-Mortem Crash Analysis with jcmd"가 어떻게 해결하는지 설명한다.

문제의식은 이렇다. jcmd, JMX, JFR 같은 serviceability 도구는 살아 있는 애플리케이션에서는 훌륭하지만, 프로세스가 크래시로 죽고 나면 쓸 수 없다. 남는 것은 `hs_err_pid` 로그와 core 파일(Windows는 minidump)인데, core 파일을 해석하는 기존 수단인 gdb·WinDbg 같은 네이티브 디버거는 Java 프레임을 이해하지 못하고, JDK에 이미 있는 Serviceability Agent(SA)는 JVM 코드를 Java로 다시 구현한 탓에 유지보수 부담과 기능 공백(ZGC 미지원 등)이 있다.

발표는 serviceability 도구 개관, 런타임 예외와 크래시의 차이, 크래시 아티팩트, 네이티브 디버거와 SA의 한계, jcmd를 core 파일로 확장하는 아이디어, 이를 가능하게 하는 process revival의 동작 원리, core 파일에서 실행한 각종 jcmd 명령 예시, 제약 사항과 부가 기능, 현재 진행 상황 순으로 이어진다. 결론은 "살아 있는 JVM과 죽은 JVM을 같은 도구, 같은 명령으로 진단하게 하자"는 것이다.

## Serviceability 도구 개관 [00:15]

슬라이드 제목은 "Serviceability Tools: The ability to monitor, observe, debug, and troubleshoot"이다. 발표자는 먼저 평소 쓰는 도구들을 정리한다.

- **`JDK/bin/jcmd`**: 로컬에서 실행 중인 애플리케이션에 attach한 뒤 모니터링·트러블슈팅 명령을 보낸다. `Thread.print`, `GC.heap_dump`, `Compiler.CodeHeap_Analytics` 등. 스레드 덤프, 힙 덤프, VM 정보를 얻는 데 많이 쓰인다.
- **JMX**: 로컬과 원격 모두 attach 가능. 통계를 수집하고 상호작용한다. 성능이나 자원 제약 문제를 볼 때 좋고, JConsole, JVisualVM, JMC가 모두 내부적으로 JMX를 쓴다.
- **"Debugging"**: JDI/JVMTI. IDE에서 브레이크포인트를 걸고 그 시점의 상태를 분석할 때 IDE 밑에서 쓰이는 인터페이스다.
- **Logging**: unified JVM logging으로 상세한 JVM 로그를 얻고, 보안 쪽은 `jdk.security` 로깅으로 어떤 핸드셰이크와 프로토콜이 쓰였는지 볼 수 있다. 애플리케이션이 예상한 경로를 따르지 않을 때 실행 경로를 추적하는 데 유용하다.
- **JFR(JDK Flight Recorder)**: 라이브 모니터링 또는 녹화. 항공기의 블랙박스처럼 문제가 생길 때까지 이벤트를 계속 기록하고, 문제가 발생하면 그 직전까지의 이벤트 이력을 열어 볼 수 있다. 오버헤드가 1% 미만이라 운영 환경용으로 설계되었고, 이벤트를 생산·소비하는 풍부한 API가 있다.

문제는 이 도구들이 소용없는 상황, 즉 애플리케이션이 아무 예고 없이 스스로 종료되는 경우다.

## 런타임 예외와 크래시 [04:12]

애플리케이션이 스스로 종료되는 경우는 두 가지다.

![왼쪽은 크래시가 아닌 런타임 예외, 오른쪽은 hs_err 로그 헤더로 보는 실제 크래시](../slides/42_mng0DTspxpQ/04m50s.jpg)

첫째는 런타임 예외다. Java 스택 트레이스가 줄 번호까지 알려 주므로 해당 줄로 가서 고치면 된다. 디버깅 관점에서 특별할 게 없어 이 발표에서는 다루지 않는다.

```
Exception in thread "main"
java.lang.RuntimeException: ...problem...
        at App.run(App.java:16)
        at App.main(App.java:23)
```

둘째가 이번 발표의 초점인 크래시다. 운영 환경에 배포한 애플리케이션에서 크래시가 나면 엔지니어에게는 악몽이지만, 일어날 수 있는 일이므로 디버깅 방법을 알아야 한다. 슬라이드의 크래시 예시는 일부러 C1 컴파일러에서 assert를 터뜨린 것이다.

```
#
# A fatal error has been detected by the Java Runtime Environment:
#
#  Internal Error jdk/open/src/hotspot/share/c1/c1_Compilation.cpp:618), pid=2217809, tid=2217830
#  assert(CICrashAt < 0 || (uintx)_env->compile_id() != (uintx)CICrashAt) failed: just as planned
#
# JRE version: Java(TM) SE Runtime Environment (27.0) (fastdebug build 27-internal-fmatte.open)
# Java VM: Java HotSpot(TM) 64-Bit Server VM (fastdebug 27-internal-fmatte.open, mixed mode, sharing, tiered, compressed oops, compressed class ptrs, g1 gc, linux-amd64)
# Problematic frame:
# V  [libjvm.so+0x894b43]  Compilation::~Compilation()+0x93
```

## 크래시 덤프: 무엇이 남는가 [05:16]

크래시가 나면 애플리케이션은 더 진행할 수 없는 상태에 이르러 포기하고, 크래시 덤프가 남는다. 살아 있는 애플리케이션과 비교하면 얻을 수 있는 정보가 훨씬 빈약하다.

발표자는 의사와 환자의 비유를 든다. 환자가 살아 있으면 ECG, MRI 등 온갖 검사를 해서 진단할 수 있지만, 환자가 사망하면 할 수 있는 것은 사후 부검뿐이다. 환자가 아니었던 사람의 돌연사라면 탐정처럼 원인을 추적해야 한다. 애플리케이션 크래시의 사후 분석도 같은 목적, 즉 무엇이 잘못됐는지 찾아서 고치고 같은 상황이 다시 일어나지 않게 하려는 것이다.

크래시 지점에서 수집할 수 있는 아티팩트는 두 가지다.

**`hs_err_pidXXX.log` (HotSpot error log)** [06:19]
- JVM이 직접 쓰는 텍스트 파일이다. 애플리케이션이 종료되기 직전 JVM이 시그널을 받고, 그 순간의 상태를 기록한다.
- 크래시를 일으킨 problematic frame, 받은 시그널, 스택 트레이스, 실행 중이던 다른 스레드, 전체 VM 정보, 시스템 정보, 애플리케이션에 전달된 VM 인자 등이 담긴다.
- 하지만 발표자의 표현으로는 "살인 현장의 사진"일 뿐이다. 무엇이 잘못됐는지 알기에는 충분하지 않다.

**크래시 덤프(core 파일 / minidump)** [07:22]
- 운영체제가 쓴다. Linux는 core 파일, Windows는 minidump다.
- 애플리케이션의 전체 프로세스 이미지를 파일로 덤프한 것이다.
- 이번 발표는 이 core 파일을 어떻게 분석하느냐에 초점을 맞춘다.

> "A good tool improves the way you work. A great tool improves the way you think." — Jeff Duntemann [08:27]

## 네이티브 디버거의 한계 [08:27]

core 파일 분석에는 Linux의 gdb, Windows의 WinDbg 같은 네이티브 디버거의 도움을 받는다.

![네이티브 디버거는 Java 프레임을 해석하지 못해 backtrace에 ??가 찍힌다](../slides/42_mng0DTspxpQ/09m40s.jpg)

- 네이티브 프로그램을 이해하는 도구다. core 파일을 읽고 해석하며, 라이브러리, 심볼, 주소를 이해하고 코드와 메모리를 검사할 수 있다.
- 하지만 "우리의 가상 머신은 그들이 이해하는 머신이 아니다". 네이티브 JVM은 설명할 수 있어도, 애플리케이션 상태의 Java 수준 뷰는 제공하지 못한다.

```
(gdb) backtrace
...
#12 0x00007fe1e4546735 in
oopFactory::new_objArray (...)
...
#14 0x00007fe1cbba9f5a in ?? ()
#15 0x0000000000000099 in ?? ()
#16 0x00007fe1cbba9ee2 in ?? ()
#17 0xffffffffffffffff7 in ?? ()
#18 0x00007fe19c4013fd in ?? ()
...
```

12번 프레임은 네이티브 프레임이라 gdb가 `oopFactory::new_objArray`로 해석하지만, 14~18번은 Java 프레임이다. JVM은 자체 구조를 가지고 있어 네이티브 디버거가 디코딩하지 못하고 메서드 이름 자리에 `??`를 찍는다.

**스크립팅으로 메우기** [09:32]
- 메서드 이름이나 심볼을 뽑는 정도는 괜찮다. 심볼 파일 위치를 gdb에 알려 주면 메서드를 디코딩할 수 있다.
- 힙 덤프는 어떨까? 힙에 문제가 있다고 의심해 core 파일에서 전체 힙 덤프를 뽑고 싶다면, sustaining 엔지니어들은 스크립트를 짠다. young/old generation의 시작·끝 주소를 알아내서 core 파일의 그 범위를 읽어 힙 덤프로 만든다.
- 이런 스크립트는 "영웅적인 노력"이 필요하다. Parallel GC처럼 메모리가 연속적이면 그나마 단순하지만, G1처럼 리전 기반이면 수많은 리전을 모두 읽어야 한다.
- 유지보수도 문제다. JVM 코드가 바뀔 때마다 스크립트도 맞춰 고쳐야 하고, VM 쪽 변경을 놓치면 스크립트가 조용히 잘못된 결과를 내고 있는데도 모를 수 있다.

## Serviceability Agent(SA)의 한계 [11:36]

"이런 도움은 이미 있지 않나?"라는 물음에 대한 답은 JDK에 이미 들어 있는 Serviceability Agent(SA)다.

![SA는 Java 컨텍스트를 노출하지만, 호출 방법이 복잡하고 JVM 코드를 Java로 중복 구현한다](../slides/42_mng0DTspxpQ/13m35s.jpg)

장점:
- 네이티브 디버거가 못 하는 Java 컨텍스트를 노출한다.
- 라이브 프로세스와 core 파일 모두 지원한다. 스레드 덤프, 객체 검사, 힙 덤프, VM 정보 등.

문제점:
- **틈새 도구가 되었다.** 호출 방법이 수년간 크게 바뀌었다. 런처 스크립트, 바이너리, 또는 `sa-jdi.jar`를 직접 찾아서 실행하는 방식이 있고, CLHSDB, HSDB 등 경로도 여러 갈래다. `jstack`에 SA 옵션을 줄 수도 있고 `jhsdb`에 jstack 옵션을 줄 수도 있어, 같은 일을 하는 코드베이스가 중복된다.
- **JVM이 네이티브로 하는 일을 Java로 다시 구현한다.** SA는 디버거에게 Java 수준 뷰를 주기 위해 JVM 구조를 Java로 재작성한다. 예를 들어 `src/hotspot/share/runtime/thread.hpp`의 `class Thread`가 `src/jdk.hotspot.agent/.../Thread.java`의 `public class Thread`로 다시 쓰여 있다. JVM이 바뀔 때마다 SA도 맞춰야 하는데, SA는 이미 13만 줄이 넘는다.
- **ZGC를 지원하지 않는다.** 지금은 G1이 기본 GC지만, ZGC 성능이 좋아 앞으로 기본값이 바뀔 수도 있다. 그때 SA는 ZGC 문제를 디버깅하는 데 병목이 된다.

## 도구 중복과 "core 파일용 jcmd" [14:48]

라이브 JVM에서는 jcmd와 SA의 기능이 겹친다. 예를 들어 라이브 스레드 덤프를 jcmd(네이티브 VM)로도, SA로도 뽑을 수 있다. 그렇다면 무엇을 권장하고 무엇을 유지보수할 것인가. 두 도구가 같은 일을 하니 이런 질문이 생긴다.

한편 jcmd는 지난 몇 년간 사실상 표준 도구가 되었다. `jstack`, `jmap` 같은 런처들의 역할을 jcmd가 대부분 대체했다. 그래서 나온 아이디어가 "jcmd 자체를 core 파일로 확장하자"이다 [15:30].

- 라이브: `jcmd PID Thread.print`
- 크래시: `jcmd corefile Thread.print`

형식이 단순해 라이브에서 쓰던 방식 그대로다. 스레드 덤프, 스택 트레이스, 클래스 정보 등 대부분의 jcmd 명령은 크래시 덤프에서도 의미가 있다. 라이브에는 없고 core 파일에만 필요한 명령이 생기면 추가하기도 쉽다. 이렇게 하면 라이브와 core 파일 디버깅을 jcmd 하나로 할 수 있고, JVM 동기화 유지보수와 코드 중복 문제도 피할 수 있다.

## Process Revival: 죽은 JVM을 잠깐 되살리기 [16:55]

네이티브 디버거는 core 파일을 "열거나" "해석"할 뿐이다. jcmd를 라이브와 core 파일 모두에서 쓰려면 다른 접근이 필요하다.

- 기존 네이티브 JVM 코드를 core 파일 위에서 **그대로** 실행하고 싶다. JVM 네이티브 코드는 바꾸지 않는다.
- 크래시 순간 운영체제는 프로세스 이미지 전체를 남긴다. jcmd가 core 파일에서 동작하려면 크래시 당시와 같은 상태를 제공해야 하므로, 죽은 프로세스에 약간의 생명을 불어넣어 명령을 실행할 수 있는 상태로 만든다.
- 필요한 것은 세 가지다.
  - JVM 코드 로드
  - JVM 메모리 로드. Java 힙이 아니라 JVM이 자체 자료구조를 위해 관리하는 메모리다. 스택, 힙 등 모든 것의 주소가 여기 들어 있다.
  - 진단 코드를 찾아 실행
- 프로세스에서 데이터가 복원되면 모든 것이 맞아떨어진다.

![Process revival로 core 파일에 jcmd Thread.print를 실행한 결과](../slides/42_mng0DTspxpQ/18m40s.jpg)

```
$ jcmd core.734636 Thread.print
...
"Reference Handler" #15 [734649] daemon prio=10 os_prio=0 cpu=-0.00ms elapsed=26.31s tid=0x00007fd72816e410 nid=734649 waiting on condition  [0x00007fd6f71f0000]
   java.lang.Thread.State: RUNNABLE
Thread: 0x00007fd72816e410  [0xb35b9] State: _running _at_poll_safepoint 0
   JavaThread state: _thread_blocked
        at java.lang.ref.Reference.waitForReferencePendingList(java.base@26-internal/Native Method)
        at java.lang.ref.Reference.processPendingReferences(java.base@26-internal/Reference.java:241)
        at java.lang.ref.Reference$ReferenceHandler.run(java.base@26-internal/Reference.java:203)
```

### 라이브 jcmd와 revival의 비교 [18:58]

![라이브에서는 attach API로 프로세스 안의 진단 명령을 호출하고, core 파일에서는 revival helper 프로세스가 JVM과 메모리를 매핑해 같은 진단 명령을 실행한다](../slides/42_mng0DTspxpQ/20m15s.jpg)

**라이브**: jcmd는 attach API로 로컬에서 실행 중인 애플리케이션에 붙은 뒤, 실행할 명령을 대상 애플리케이션에 보낸다. 내부적으로는 JVM을 "찔러" 진단 클래스 `DCmd`의 `parse_and_execute` 메서드(`DCmd::parse_and_execute`)를 시작하고, jcmd에서 받은 명령(예: `Thread.print`)을 넘겨 실행해 결과를 돌려받는다.

**core 파일**: 인터페이스는 같다. jcmd는 core 파일과 상호작용하는데, 그 사이에 **revival helper process**가 있다. 이 프로세스가 죽은 프로세스에 약간의 생명을 불어넣어 JVM 상태를 복원하고, 진단 명령을 실행하는 `parse_and_execute`를 호출해 `Thread.print`, `GC.heap_dump` 같은 jcmd 명령을 넘긴다. revival helper 안에서 JVM이 core 파일의 메모리와 JVM을 매핑(map memory and JVM)한다.

### 메모리 맵 스케치 [20:00]

![원래 프로세스(core)와 revival helper 프로세스의 메모리 맵 비교: libjvm.so와 JVM 데이터는 같은 주소에 복제되고, 나머지는 core 파일을 참조한다](../slides/42_mng0DTspxpQ/20m55s.jpg)

원래 프로세스(core 파일에 기록된 것)와 되살린 helper 프로세스의 메모리 맵은 다음과 같다.

| 주소 | 크기 | 원래 프로세스(core) | 주소 | 크기 | revival helper |
|---|---|---|---|---|---|
| 611c00000 | 672M | Java Heap... | 611c00000 | 672M | core |
| 55b52ccec000 | 4K | java | 55d3d546d000 | 160K | revivalhelper |
| | | Other data, native heap, mmap regions, ... | | | Other data replicated at same addresses |
| 7f08942ca000 | 1M | stack thr 0x3bd683 | 7f08942ca000 | 1M | core |
| 7f08cc509000 | 34.96M | libjvm.so | 7f08cc509000 | 34.96M | libjvm.so |
| 7f08cea2f000 | 160K | libc.so.6 | 7f3dc4d06000 | 160K | libc.so.6 |
| 7f08cec55000 | 8K | ld-linux-x86-64.so.2 | 7f3dc5005000 | 8K | ld-linux-x86-64.so.2 |
| 7ffdc4a97000 | 136K | stack thr 0x3bd59d | 7ffdc4a97000 | 136K | core |

- **Java 힙**: revival helper로 로드하지 않고 core 파일을 그대로 참조한다(같은 주소 611c00000).
- **`java` 실행 파일**: 원래 프로세스는 이미 죽었으므로 쓰지 않는다. 대신 새 프로세스인 `revivalhelper`가 있다.
- **기타 데이터, 네이티브 힙, mmap 영역, 스레드 스택**: 복사하지 않고 core 파일에서 참조하되, 같은 주소에 놓인다.
- **`libjvm.so`**: 꼭 필요한 것은 이것이다. 크래시 당시 실행되던 JVM이므로 같은 주소(7f08cc509000)에 로드한다. JVM 내부 메모리 주소도 함께 복원한다.
- **`libc.so.6`, `ld-linux` 같은 시스템 라이브러리**: 프로세스가 로컬이므로 로컬 시스템의 것을 쓴다(주소가 다르다). 다른 서버에서 가져온 core 파일이라면 이런 로컬 파일들에 대한 매핑이 일어난다.

### Thread.print: 라이브 vs core [22:07]

revival 프로세스가 돌면 진단 명령 클래스를 시작하고 `parse_and_execute`를 호출할 수 있으니 이제 dcmd 명령을 넘길 준비가 된 것이다. 같은 스레드를 라이브와 core 파일에서 각각 출력하면 다음과 같다.

```
# 라이브
"Thread-2" #37 [3912886] prio=5 os_prio=0 cpu=0.95ms elapsed=21.44s tid=0x00007fe1141b5a30 nid=3912886 waiting for monitor entry  [0x00007fe0b668b000]
   java.lang.Thread.State: BLOCKED (on object monitor)
Thread: 0x00007fe1141b5a30  [0x3bb4b6] State: _at_safepoint _at_poll_safepoint 0
   JavaThread state: _thread_blocked
        at Threads$ThreadRunnable.runnableMethod2(Threads.java:25)
        - waiting to lock <0x00000006158188e8> (a java.lang.Object)
        at Threads$ThreadRunnable.runnableMethod1(Threads.java:19)...

# core 파일
"Thread-2" #37 [3912886] prio=5 os_prio=0 cpu=-0.00ms elapsed=29.62s tid=0x00007fe1141b5a30 nid=3912886 waiting for monitor entry  [0x00007fe0b668b000]
   java.lang.Thread.State: BLOCKED (on object monitor)
Thread: 0x00007fe1141b5a30  [0x3bb4b6] State: _running _at_poll_safepoint 0
   JavaThread state: _thread_blocked
        at Threads$ThreadRunnable.runnableMethod2(Threads.java:25)
        - waiting to lock <0x00000006158188e8> (a java.lang.Object)
        at Threads$ThreadRunnable.runnableMethod1(Threads.java:19)...
```

거의 같다. 발표자가 강조한 차이는 **CPU time**이다. 스레드가 소비한 CPU 시간은 이미 죽은 프로세스의 core 파일에서는 의미가 없으므로 수집하지 않고 0ms(`cpu=-0.00ms`)로 표시한다. 슬라이드를 보면 elapsed 값과 safepoint 상태 문자열도 조금 다르다.

## core 파일에서 실행한 jcmd 명령들 [23:11]

이후는 core 파일에 각종 jcmd 명령을 실행한 결과를 차례로 보여 준다. 모두 명령 하나로 결과가 나온다는 점이 핵심이다.

### GC.heap_info와 GC.heap_dump [23:11]

어떤 GC를 쓰고 메모리를 얼마나 쓰는지, 리전 구성이 어떤지 알고 싶을 때, 예전에는 SA를 쓰더라도 간단하지 않았다. hs_err 로그에서 힙이 있는 주소를 찾고 core 파일의 그 주소 매핑을 뒤져야 했다. 이제는 명령 하나다.

```
$ jcmd core.3921309 GC.heap_info
Opening dump file 'core.3921309'...
garbage-first heap   total reserved 8097792K, committed 692224K, used 411258K [0x0000000611c00000, 0x0000000800000000)
 region size 4M, 1 eden (4M), 0 survivor (0M), 1 old (4M), 100 humongous (400M), 67 free (268M)
```

힙 덤프도 라이브와 같은 형식이다. 프로세스 ID나 이름 대신 core 파일을 지정한다는 점만 다르다. 결과 파일은 나중에 힙 분석기로 살펴볼 수 있다. 앞서 말한 유지보수 부담이 큰 힙 덤프 스크립트가 더는 필요 없다 [24:14].

```
$ jcmd core.1852094 GC.heap_dump dump1.hprof
core.1852094:
Dumping heap to dump1.hprof ...
Heap dump file created [3829397 bytes in 0.043 secs]
```

### GC.class_histogram [24:14]

메모리 누수 문제를 다룰 때 특히 좋다. 어떤 객체의 인스턴스가 몇 개 만들어졌고 메모리를 얼마나 잡고 있는지를, 크래시 순간의 스냅샷으로 보여 준다(슬라이드는 첫 페이지만).

```
$ jcmd core.1852094 GC.class_histogram
core.1852094:
 num     #instances         #bytes  class name (module)
-------------------------------------------------------
   1:          8802         392760  [B (java.base@27-internal)
   2:          1701         225216  java.lang.Class (java.base@27-internal)
   3:          8700         208800  java.lang.String (java.base@27-internal)
   4:          1033         137248  [Ljava.lang.Object; (java.base@27-internal)
   5:          1891          51608  [I (java.base@27-internal)
   ...
  18:           138           4416  java.lang.module.ModuleDescriptor$Requires (java.base@27-internal)
...
```

### Compiler.codecache [25:17]

코드 캐시 상태: 각 code heap(non-profiled nmethods, profiled nmethods, non-nmethods)의 크기와 경계, 전체 blob 수, 컴파일 활성화 여부까지 한 번에 나온다.

```
$ jcmd core.1852094 Compiler.codecache
core.1852094:
CodeHeap 'non-profiled nmethods': size=118880Kb used=2Kb max_used=2Kb free=118877Kb
 bounds [0x00007fd20ff1b000, 0x00007fd21018b000, 0x00007fd217333000]
CodeHeap 'profiled nmethods': size=118880Kb used=1Kb max_used=1Kb free=118878Kb
 bounds [0x00007fd208332000, 0x00007fd2085a2000, 0x00007fd20f74a000]
CodeHeap 'non-nmethods': size=8004Kb used=1265Kb max_used=1278Kb free=6738Kb
 bounds [0x00007fd20f74a000, 0x00007fd20f9ba000, 0x00007fd20ff1b000]
CodeCache: size=245764Kb, used=1268Kb, max_used=1281Kb, free=244493Kb
 total_blobs=288, nmethods=4, adapters=199, full_count=0
Compilation: enabled, stopped_count=0, restarted_count=0...
```

### VM 명령들 [26:20]

- **`VM.classes`**: 크래시 순간 각 클래스가 완전히 초기화되었는지(`fully_initialized`, `linked` 등) 확인할 수 있다.

  ```
  $ jcmd core.1852094 VM.classes
  KlassAddr           Size  State              Flags  ClassName
  0x000000004a40d178    67  fully_initialized  WS     java.lang.Shutdown$Lock
  0x000000004b000820    65                            [Ljava.lang.Runnable;
  0x000000004a28a9d0    66  linked             WS     java.lang.Readable
  ...
  ```

- **`VM.classloader_stats`**: 어떤 클래스 로더가 쓰였고 클래스를 몇 개 로드했는지, chunk 크기는 얼마인지. 여러 클래스 로더를 쓰는 환경에서 유용하다. 예제는 외부 클래스 로더가 없는 단순한 경우다.

  ```
  $ jcmd core.1852094 VM.classloader_stats
  ClassLoader         Parent              CLD*                Classes   ChunkSz   BlockSz  Type
  0x000000004a223730  0x000000004a223cb8  0x00007fd2201ace60        0         0         0  jdk.internal.loader.ClassLoaders$AppClassLoader
  0x0000000000000000  0x0000000000000000  0x00007fd2200fcbc0      497   4456448     74592  <boot class loader>
  0x000000004a223cb8  0x0000000000000000  0x00007fd220119690        0         0         0  jdk.internal.loader.ClassLoaders$PlatformClassLoader
  Total = 3                                                       497   4456448     74592
  ChunkSz: Total size of all allocated metaspace chunks
  BlockSz: Total size of all allocated metaspace blocks (each chunk has several blocks)
  ```

- **`VM.class_hierarchy`**: VM 클래스 계층 구조(`java.lang.Object/null` 아래 `java.lang.ref.Reference`, `PhantomReference`, `FinalReference` 등이 트리로 표시).
- **`VM.command_line`**: 죽은 프로세스에 전달된 커맨드라인 인자. hs_err 로그에서도 얻을 수 있는 정보다. 예제의 인자를 보면 이 데모 크래시를 어떻게 일부러 일으켰는지도 알 수 있다.

  ```
  $ jcmd core.1852094 VM.command_line
  core.1852094:
  VM Arguments:
  jvm_args: -XX:+CreateCoredumpOnCrash -Xmx128m -XX:CICrashAt=1 -XX:CompileThreshold=1
  java_command: <unknown>
  java_class_path (initial): <not set>
  Launcher Type: SUN_STANDARD
  ```

- **`VM.metaspace`**: metaspace 관련 문제를 다룰 때 유용하다. metaspace와 class space에 무엇이 있는지, 전체 용량과 사용량이 얼마인지.

  ```
  $ jcmd core.1852094 VM.metaspace
  Metaspace        used 72K, committed 192K, reserved 1114112K
   class space     used 2K, committed 64K, reserved 1048576K

  Total Usage - 1 loader, 497 classes (492 shared):
    Non-Class:    1 chunk,    4.00 MB capacity,  128.00 KB (  3%) committed,  70.30 KB (  2%) used, ...
        Class:    1 chunk,  256.00 KB capacity,   64.00 KB ( 25%) committed, ...
         Both:    2 chunks,   4.25 MB capacity,  192.00 KB (  4%) committed, ...

  Virtual space:
    Non-class space:   64.00 MB reserved,  128.00 KB ( <1%) committed,  1 nodes.
        Class space:    1.00 GB reserved,   64.00 KB ( <1%) committed,  1 nodes.
               Both:    1.06 GB reserved,  192.00 KB ( <1%) committed.
  ```

- **`VM.version`**: 크래시를 다룰 때 매우 중요한 정보다. hs_err 로그에서도 확인할 수 있다.

  ```
  $ jcmd core.1852094 VM.version
  core.1852094:
  Java HotSpot(TM) 64-Bit Server VM version 27-internal-fmatte.open
  JDK 27.0.0
  ```

## 제약 사항 [27:23]

![Limitations: 같은 JVM 바이너리 필수, JVM은 로드되었지만 실행 중이 아니므로 GC.run, JFR, ManagementAgent 등은 미지원](../slides/42_mng0DTspxpQ/29m05s.jpg)

- JVM 코드는 정상 동작한다. JVM 자신을 검사하고 Java 힙도 볼 수 있다.
- 크래시 당시와 **정확히 같은 JVM 바이너리**를 써야 한다. 일반적인 core 파일 분석과 마찬가지이고, SA를 쓸 때도 같은 조건이다.
- JVM은 살아 있는 프로세스에 로드되지만 "실행 중"은 아니다. 죽은 프로세스에 약간의 생명을 줬을 뿐, 애플리케이션 스레드도, GC 스레드도, 컴파일러 스레드도 OS 수준에서 존재하지 않는다. JVM을 로드해 진단 명령만 실행할 뿐 그 밖에는 아무것도 돌지 않는다.
- jcmd에는 대상 애플리케이션에 동작을 지시하는 명령(명시적 GC 호출, JFR 시작·중지 등)이 있는데, core 파일에는 돌아가는 애플리케이션이 없으므로 이런 명령은 의미가 없다. 지원하지 않는 명령의 예:
  - `GC.run` / `GC.run_finalization`
  - `Compiler.directives_add` / `Compiler.directives_remove` (컴파일러 스레드가 없음)
  - JFR start/stop 및 관련 명령(JFR dump, JFR check 등)
  - `ManagementAgent.start/stop` 및 관련 명령

## 부가 기능과 새 옵션 [29:27]

**운반된(transported) core 파일**: 크래시는 운영 서버에서 나지만, 그 core 파일을 로컬 서버로 가져와 분석할 수 있다. jcmd를 운영 서버에서 실행할 필요가 없다. 대신 jcmd에 올바른 JVM 라이브러리(크래시 당시와 정확히 같은 바이너리)를 알려 줘야 하며, 이를 `-L` 옵션으로 지정한다.

**요구 사항이 적다**: revival 프로세스는 일반 네이티브 디버거보다 요구 사항이 적다. 하지만 gdb나 WinDbg를 직접 대체하는 것은 아니다. 목표는 라이브에서 하던 것을 core 파일에서도 하는 것이며, gdb가 하는 일을 jcmd가 똑같이 하려는 것은 아니다. 그런 기능이 필요하면 여전히 gdb나 WinDbg를 쓰면 된다.

**명령 탐색** [30:29]: `jcmd help`로 사용 가능한 옵션을 볼 수 있고, `jcmd <core 파일> help`를 실행하면 core 파일 디버깅에서 쓸 수 있는 명령만 나열된다. 앞서 말한 `GC.run`, run finalization, JFR start/stop 같은 명령은 이 목록에 나오지 않는다.

**새 jcmd 옵션** [31:32]
- `-L`: 크래시 당시 사용한 것과 같은 JVM 라이브러리(`libjvm.so` 또는 `jvm.dll`)를 지정한다. 다른 곳에서 가져온 core 파일을 분석할 때 쓴다.
- `-c`: core 파일임을 명시한다. 이제 jcmd는 라이브 애플리케이션의 PID나 이름, 또는 core 파일 이름을 받을 수 있다. core 파일 이름과 애플리케이션 이름이 겹칠 수 있는데, 이름이 충돌하지 않으면 core 파일 이름을 바로 써도 된다. 충돌하면 jcmd는 애플리케이션 이름 쪽으로 해석한다. 확실히 core 파일을 가리키고 싶다면 `-c`를 쓴다.

## 현재 진행 상황 [32:36]

![JEP 528 현재 작업: Linux x64/aarch64, Windows x64 지원, 코드 리뷰 단계, JDK 27 통합 목표(약속은 아님)](../slides/42_mng0DTspxpQ/34m15s.jpg)

- **JEP 528: Post-Mortem Crash Analysis with jcmd**
  - core 파일에서 jcmd를 실행하는 기능을 Linux x64, Linux aarch64, Windows x64에 도입한다. macOS 지원 계획도 있지만 이번 릴리스에는 들어가지 않는다.
  - 폭넓은 jcmd 명령에 이 기법을 적용한다.
  - 크래시 덤프에서 원할 만한 핵심 도구를 제공한다.
- 기술 작업은 코드 리뷰 단계로 넘어가고 있다.
- JDK 27 통합을 목표로 하지만 약속은 아니다. 코드 리뷰 과정에서 변경이 생기거나 일정이 늦어질 수 있다.

**추가 예정 명령: `VM.inspect`** [33:40]: gdb 같은 네이티브 디버거에서는 특정 메모리 주소나 객체 주소를 검사할 수 있다. jcmd에는 라이브에서 그런 필요가 없었기 때문에 메모리나 객체 참조를 검사하는 인터페이스가 없다. 하지만 core 파일에서는 이런 정보가 필요할 수 있어 core 파일 전용 `VM.inspect` 명령을 계획하고 있다. 아직 작업 중이며, JEP 528이 통합될 릴리스(JDK 27)에는 포함되지 않는다.

**참고 자료** [34:44]
- JEP 528 (https://openjdk.org/jeps/528): Owner Kevin Walls, Type Feature, Scope JDK, Status Candidate, Component core-svc/tools, Discussion serviceability-dev, Effort M, Duration M, Reviewed by Alan Bateman, Alex Buckley, Created 2024/03/18, Updated 2025/10/16, Issue 8328351. Summary: "jcmd 도구는 실행 중인 HotSpot JVM의 모니터링과 트러블슈팅을 지원한다. jcmd를 확장해 크래시한 JVM 진단에도 쓸 수 있게 한다. 이로써 라이브 환경과 사후 분석 환경에서 일관된 경험을 제공한다."
- 직접 써 보려면 jdk-sandbox 저장소의 `jcmd_cores_process_revival` 브랜치를 체크아웃해 JDK를 빌드하고, jcmd에 디버깅할 core 파일을 넘기면 된다(https://github.com/openjdk/jdk-sandbox/tree/jcmd_cores_process_revival). 문제가 있으면 피드백을 달라고 요청했다.

## Q&A [35:48]

**Q. jcmd도 크래시한 JVM과 같은 버전이어야 하나?**
A. 아니다. jcmd 자체는 다른 Java 버전에서 실행해도 된다. 다만 `-L` 옵션으로 넘기는 것은 core 파일에서 실행되던 것과 같은 JVM 바이너리여야 한다. 크래시 순간의 이미지는 core 파일에 있지만, 그 코드로 JVM을 시작하려면 바이너리를 로드해야 하기 때문이다.

**Q. (core 파일을 다른 OS나 다른 종류의 머신에서 열 수 있는지에 관한 질문으로 보인다.)**
A. 그렇지 않다. Linux core 파일을 분석하려면 같은 종류의 머신을 써야 한다. JVM 바이너리뿐 아니라 `libc.so` 같은 시스템 파일도 JVM 내부적으로 쓰이므로 매핑되어야 한다. 의도는 운영 환경과 같은 머신, 예를 들어 운영이 Oracle Linux 9나 RHEL 9라면 같은 OS의 개발 머신에서 분석하는 것이다. Windows에서 Linux core 파일을 여는 식은 아니다.

**Q. (LTS 등 이전 릴리스로 백포트할 계획이 있는지에 관한 질문으로 보인다.)**
A. 지금은 없다. 메인라인에 들어가 안정화되는 것을 먼저 보고, 문제를 고친 뒤 백포트를 시도할 수 있다. JVM 엔지니어로서 본인도 LTS 릴리스에서 쓰고 싶다고 했다.

**Q. 두 번째 JVM을 띄우는 것인가?**
A. 그렇다. revival 프로세스가 그 두 번째 JVM이다. 라이브에서도 jcmd는 하나의 JVM에서 돌면서 대상 JVM에 attach하는데, 여기서는 대상 JVM 대신 revival 프로세스에 연결한다. revival 프로세스는 이미지를 복사해 오고, 진단 명령 클래스의 `parse_and_execute`를 시작해 명령을 실행하는 새 실행 파일이다. 같은 JVM 라이브러리로 만든 JVM이다.

**Q. 메모리 영역을 어떻게 매핑하나?**
A. 크래시 당시 프로세스에서 JVM 바이너리가 있던 **같은 가상 주소**에 JVM을 로드한다. 스택 주소, 힙 주소 등 나머지는 모두 JVM 주소에 묶여 있으므로, JVM을 같은 가상 주소에 올리면 나머지 주소도 그대로 유효하다. revival 프로세스 자체는 자기 주소 공간을 가지지만 그건 상관없다. 프로세스 시작점일 뿐이고, JVM을 올릴 가상 주소만 원래와 같게 맞춘다. 무언가를 덮어쓰는 것이 아니라, 크래시 당시와 같은 메모리 이미지를 새 프로세스에 만드는 것이다.

**Q. 컨테이너에서 쓰려면 메모리가 얼마나 필요한가?**
A. 상황에 따라 다르다. revival 프로세스 자체는 많은 메모리가 필요하지 않다. 다만 core 파일이 20GB 이상일 수도 있고 몇 MB일 수도 있으니, 컨테이너 메모리 제한이 있다면 큰 core 파일은 같은 컨테이너에서 로드하지 못할 수 있다. 같은 컨테이너에서 실행할지 다른 방식을 쓸지는 요구 사항에 달렸다.

**Q. 힙 덤프는 GC가 만드는 것인가?**
A. 아니다. core 파일에 이미 정보가 들어 있다. 필요한 것은 young/old generation이나 리전의 주소인데, JVM 내부 메모리를 로드했으므로 JVM이 어디에 무엇이 있는지 안다. GC 코드를 실행하는 것이 아니라 core 파일에서 읽어 파일로 덤프할 뿐이다.

## 정리

- 크래시는 hs_err 로그(현장 사진)와 core 파일/minidump(전체 프로세스 이미지)를 남긴다. 근본 원인을 찾으려면 core 파일에서 Java 수준 정보를 뽑아야 한다.
- 네이티브 디버거는 Java 프레임을 `??`로만 보여 주고, SA는 JVM 구조를 Java로 13만 줄 넘게 중복 구현해 유지보수 부담이 크며 ZGC도 지원하지 않는다. 힙 덤프용 사내 스크립트는 GC 구조가 바뀔 때마다 깨진다.
- JEP 528은 `jcmd <core 파일> <명령>`이라는 익숙한 형식으로 core 파일을 진단하게 한다. revival helper 프로세스가 libjvm.so를 크래시 당시와 같은 가상 주소에 올리고 JVM 내부 메모리를 복원한 뒤, 라이브와 같은 `DCmd::parse_and_execute` 경로로 명령을 실행한다. 새 진단 로직을 따로 만들지 않고 JVM 코드를 그대로 재사용하는 것이 핵심이다.
- `Thread.print`, `GC.heap_info`, `GC.heap_dump`, `GC.class_histogram`, `Compiler.codecache`, `VM.classes`, `VM.classloader_stats`, `VM.metaspace`, `VM.command_line`, `VM.version` 등을 core 파일에서 쓸 수 있다. 실행 중인 스레드가 필요한 `GC.run`, JFR, `ManagementAgent` 계열은 지원하지 않는다.
- 운영 서버의 core 파일은 같은 OS 계열 머신으로 옮겨 `-L`로 크래시 당시 JVM 바이너리를 지정해 분석한다. 이름이 겹칠 때는 `-c`로 core 파일임을 명시한다. 운영 환경에서는 `-XX:+CreateCoredumpOnCrash`로 core 파일이 남게 하고, 해당 JDK 바이너리를 보관해 두는 습관이 중요하다.
- 지원 플랫폼은 Linux x64/aarch64, Windows x64이며 JDK 27 통합을 목표로 코드 리뷰 중이다. jdk-sandbox의 `jcmd_cores_process_revival` 브랜치로 미리 써 볼 수 있다.
