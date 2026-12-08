---
index: 42
id: mng0DTspxpQ
title: "Post-Mortem JVM Crash Analysis with jcmd"
title_ko: "jcmd로 하는 JVM 크래시 사후 분석"
speakers: ["Fairoz Matte (Oracle)"]
type: talk
category: observability
tags: ["jcmd", "JEP 528", "Core Dump", "Minidump", "Serviceability Agent", "Crash Analysis", "JDK 27"]
tldr: "JEP 528은 jcmd가 살아 있는 JVM뿐 아니라 core 파일과 minidump에도 같은 진단 명령을 실행하게 해 준다. 'revival' 헬퍼 프로세스로 죽은 JVM 상태를 되살려 thread dump, heap dump, class histogram 등을 뽑는 방식이다."
---

## 한눈에 보기
Oracle JVM sustaining 팀의 Fairoz Matte가 JEP 528(Post-Mortem Crash Analysis with jcmd)을 소개한다. 크래시가 나면 hs_err 로그는 "사건 현장 사진" 정도만 주고, core 파일은 GDB나 WinDbg 같은 네이티브 디버거로는 Java 프레임을 해석하지 못한다. Serviceability Agent(SA)는 JVM 코드를 Java로 다시 쓴 13만 줄 이상의 중복 코드라 유지보수 부담이 크고 ZGC도 지원하지 않는다. 그래서 이미 표준 도구로 자리 잡은 jcmd를 확장해, 크래시 당시 libjvm을 같은 가상 주소에 다시 로드하는 revival 프로세스에서 기존 진단 명령을 그대로 실행한다. 라이브 진단과 사후 진단을 하나의 도구로 통일하는 것이 목표다.

## 주요 내용
### 기존 서비스성 도구와 그 한계 [00:00]
- jcmd(로컬 attach 후 thread dump, heap dump, VM 정보), JMX(JConsole, VisualVM, JMC의 기반), JDI/JVMTI(IDE 디버깅), Unified JVM Logging, 보안 로깅, JFR(오버헤드 1% 미만의 "블랙박스")이 있다.
- 이 도구들은 모두 살아 있는 프로세스를 전제로 한다. 런타임 예외는 스택 트레이스로 원인을 찾을 수 있지만 JVM 크래시는 프로덕션에서 "악몽"이다.
- Fairoz의 비유: 살아 있는 환자에게는 ECG나 MRI를 할 수 있지만 죽은 뒤에는 부검만 가능하다.

### 크래시 산출물: hs_err와 core 파일 [06:19]
- hs_err 로그: JVM이 시그널을 받아 직접 기록한다. 문제 프레임, 시그널, 스택, 다른 스레드, VM과 시스템 정보, VM 인자가 담기지만 그것만으로는 원인을 알기 부족하다.
- core 파일(Linux)과 minidump(Windows): OS가 프로세스 전체 이미지를 덤프한 것이다.
- GDB나 WinDbg는 네이티브 프레임은 해석하지만 Java 프레임은 `??`로 나온다. 크래시 시점의 heap dump를 얻으려면 sustaining 엔지니어가 GC 영역 주소를 읽는 스크립트를 직접 써야 했다. G1처럼 region 기반이면 훨씬 어렵고, JVM이 바뀔 때마다 스크립트도 고쳐야 한다.

### Serviceability Agent의 문제 [11:36]
- SA는 live와 core 모두에서 thread dump, 객체 검사, heap dump를 제공한다. 하지만 launcher 스크립트, CLHSDB, HSDB, jhsdb 등 실행 경로가 여럿이고 jstack 같은 도구와 코드가 중복된다.
- `thread.cpp`를 `Thread.java`로 다시 쓰는 식으로 JVM 구조를 Java로 복제해 13만 줄이 넘고, 항상 JVM과 동기화해야 한다.
- ZGC를 지원하지 않는다. 앞으로 ZGC가 기본 GC가 될 수 있다는 점에서 큰 병목이다.

### jcmd 확장과 revival 메커니즘 [14:48]
- jstack, jmap 등이 이미 jcmd로 대체되었으니, 형식을 `jcmd <core file> <command>`로 넓히면 live와 core에서 같은 인터페이스를 쓸 수 있다.
- live에서 jcmd는 attach한 뒤 DCmd 클래스의 parse-and-execute를 호출한다. core에서는 revival helper 프로세스가 이 역할을 대신한다.
- revival 프로세스는 libjvm과 JVM 내부 메모리(자체 자료구조)만 크래시 당시와 같은 가상 주소에 매핑한다. Java heap과 스레드 스택은 core 파일을 그대로 참조하고, libc 같은 시스템 라이브러리는 로컬 것을 쓴다. JVM이 같은 주소에 있으니 나머지 주소도 모두 유효하다.

### core 파일에서 쓸 수 있는 명령 [22:07]
- `Thread.print`: live 결과와 거의 같고, CPU 시간만 0ms로 표시된다.
- `GC.heap_info`, `GC.heap_dump`(core 파일에서 heap dump를 추출해 기존 분석 도구로 열 수 있다), `GC.class_histogram`(크래시 시점의 인스턴스 수와 메모리, 메모리 누수 분석).
- `Compiler.codecache`, VM 클래스 목록과 초기화 상태, `VM.classloader_stats`, `VM.class_hierarchy`, 커맨드라인 인자, `VM.metaspace`, `VM.version`.

### 제약과 새 옵션 [27:23]
- 크래시 당시와 같은 JVM 바이너리가 필요하다(`-L` 옵션으로 지정). 애플리케이션, GC, 컴파일러 스레드가 실제로 돌지 않으므로 `GC.run`, `GC.run_finalization`, compiler directive 추가·삭제, `JFR.start/stop/dump/check`, `ManagementAgent.start/stop`은 쓸 수 없다. `jcmd <core> help`를 실행하면 가능한 명령만 나온다.
- `-c` 옵션: core 파일 이름과 프로세스 이름이 겹칠 때 core 파일임을 명시한다.
- 프로덕션 core 파일을 로컬로 가져와 분석할 수 있지만, libc 등 시스템 파일도 매핑하므로 같은 OS 구성의 머신(예: 같은 OL9/RHEL9)이어야 한다. Linux core를 Windows에서 여는 것은 불가능하다. jcmd 자체는 다른 Java 버전이어도 된다.
- GDB를 대체하려는 것은 아니며, live에서 하던 진단을 core에서도 하게 하는 것이 목표다.

### 현황과 로드맵 [32:36]
- 지원 플랫폼: Linux x64, Linux AArch64, Windows x64. macOS는 이번 릴리스에서 제외된다.
- JEP 528은 Candidate 상태이고 코드 리뷰 중이다. JDK 27 통합을 목표로 하지만 확정은 아니다. LTS 백포트는 메인라인에서 안정화된 뒤 검토한다.
- 메모리나 객체 주소를 들여다보는 `VM.inspect` 명령을 추가할 계획이다(JDK 27에는 들어가지 않음).
- JDK sandbox 저장소의 `JCMD_core_process_revival` 브랜치를 빌드하면 바로 써 볼 수 있다.

## 인상적인 포인트
- "A good tool improves the way you work, a great tool improves the way you think": 크래시 분석을 스크립트 작업에서 명령 한 줄로 바꾸려는 동기를 보여 주는 인용이다.
- SA는 JVM을 Java로 복제한 13만 줄 이상의 코드이고 ZGC를 지원하지 않는다. jcmd 방식은 실제 JVM 코드를 실행하므로 이런 동기화 문제가 없다.
- revival의 핵심은 libjvm을 크래시 당시와 같은 가상 주소에 로드하는 것이다. 그러면 heap과 스택 주소가 모두 그대로 유효해진다.

## 실무 적용 포인트
- 프로덕션에서 core dump 생성을 켜 두고(ulimit 등), 크래시가 난 JVM 바이너리를 함께 보관한다. 분석은 같은 OS 구성의 머신에서 `jcmd -L <libjvm> <core> <command>`로 한다.
- 크래시 직후 `GC.class_histogram`과 `GC.heap_dump`로 메모리 상태를 확인하면 메모리 누수나 heap 손상 원인을 추적하기 쉽다.
- ZGC 환경에서는 SA 기반 사후 분석이 안 되므로 JEP 528 진행 상황(JDK 27 목표)을 지켜보고, 필요하면 sandbox 브랜치로 미리 시험해 본다.
