---
index: 8
id: tx4K7RjBvmU
title: "What's Going Wrong with My JVM?! A Guide to First-Time Failure Diagnosis"
title_ko: "내 JVM에 무슨 일이?! 최초 장애 진단 가이드"
speakers: ["Sandra Payne (Oracle)"]
type: talk
category: observability
tags: ["GC Log", "G1", "Heap Dump", "Eclipse MAT", "hs_err", "OutOfMemoryError", "Troubleshooting"]
tldr: "장애가 처음 났을 때 재현 없이 원인을 찾을 수 있도록 저비용 진단 옵션을 상시 켜 두고, GC 로그·힙 덤프·HotSpot fatal error 로그를 어떤 순서로 무엇을 보며 읽는지 Java 힙 메모리 문제 예제로 따라간 세션."
---

## 개요

발표자 Sandra Payne은 Oracle Java Platform Group에서 Java 지원팀의 JVM Area Lead(메모리 담당 리드)를 맡고 있다. 발표는 "처음 겪는 장애니까 재시작하면 사라지겠지"라는 기대에서 출발한다. 그녀의 경험상 그런 장애는 대개 사라지지 않고 더 커진다. 슬라이드에는 작은 간헐천이 화산 폭발로 바뀌는 사진이 나오는데, 첫 장애 시점에 확보한 데이터만 제대로 분석해도 간헐천이 화산이 되는 것을 막을 수 있다는 비유다. 그리고 많은 경우 진단에 필요한 데이터는 이미 손에 있다. 무엇을 봐야 하는지 모를 뿐이다.

구성은 다섯 단계다. (1) JVM이 포렌식 데이터를 남기도록 준비하기, (2) 배경 정보 수집, (3) GC 로그 분석, (4) Java 힙 덤프 분석, (5) HotSpot fatal error 로그(hs_err) 분석. 시간이 한정되어 있어 예제는 Java 힙 메모리 문제로 좁혔다. 결론은 단순하다. 장애가 나기 전에 저비용 진단 옵션을 켜 두고, 각 데이터에서 어떤 신호를 봐야 하는지 미리 익혀 두면 새벽 2시 호출에도 무엇이 잘못됐는지 꽤 정확하게 짚을 수 있다.

## 최초 장애가 왜 중요한가 [00:00]

프로덕션에서 처음 발생한 장애는 이전에 본 적 없는 새로운 문제이고, 그래서 포렌식 데이터 분석이 필요하다. 목표는 빠르게 해결하는 것, 그리고 문제를 재현해야 하는 상황(혹은 더 나쁜 상황)을 피하는 것이다. 재현은 시간이 걸리고, 재현하는 사이에 장애가 다시 터질 수 있다. 따라서 첫 장애 시점에 이미 분석 가능한 데이터가 남아 있도록 JVM을 설정해 두는 것이 이 발표 전체의 전제다.

## JVM이 포렌식 데이터를 남기도록 준비하기 [01:55]

발표자는 대부분의 엔터프라이즈 Java 애플리케이션에, 프로덕션 환경까지 포함해 권장하는 "필수 always-on 진단" 네 가지를 제시했다. 성능 영향은 거의 없거나 전혀 없는데 문제가 생겼을 때의 진단 가치는 매우 크다. 미리 켜 두면 조사를 시작하기 위해 문제를 재현할 필요가 없다.

1. **JDK 버전과 JVM 설정 출력**
   ```
   $ java --show-version -XX:+PrintFlagsFinal      (JDK 8: -showversion)
   ```
2. **날짜 정보가 포함된 상세 GC 로그**
   ```
   -Xlog:gc*,gc+phases=debug::time,uptime:file=<%p-%t-gc.log>
   (JDK 8: -XX:+PrintGCDetails -XX:+PrintGCDateStamps -XX:+PrintGCTimeStamps -Xloggc:<%p-%t-gc.log>)
   ```
3. **연속 Java Flight Recorder(JFR) 기록** — 세부 설정은 Troubleshooting Guide 참고
4. **메모리 덤프 활성화**
   ```
   Java heap dump: -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=<directory name>
   Core files (Linux, JDK 11 이하의 Solaris): $ ulimit -c unlimited
   ```

## 배경 정보 수집 [02:40]

문제가 터지면 가장 먼저 배경 정보를 모으기 시작한다. 유지보수 기록을 확인하거나 관련 담당자와 연락이 닿기까지 시간이 걸리므로 즉시 시작하는 편이 좋다. 슬라이드에 정리된 "장애 맥락 구성" 질문은 다음과 같다.

- 이 앱은 무엇을 하며 어떤 목적에 쓰이는가
- 문제는 언제 시작되었나
- 이 환경에서 마지막으로 정상 동작한 때는 언제인가
- 다른 곳에서는 동작하는가, 아니면 실패하는가
- 문제는 얼마나 자주 발생하는가
- 최근 변경, 부하 증가, 특이 이벤트가 있었나

배경 정보는 진단 데이터만큼 가치가 있고, 배경 정보만으로 해결되는 이슈도 있다. 무엇보다 "배경이 포렌식 데이터 리뷰의 방향을 잡아 준다"는 것이 핵심 메시지다.

## G1 GC 로그 읽기 [03:10]

GC 로그는 Java 힙 메모리 문제에서 특히 중요하지만 다른 많은 문제에도 쓸모가 있다. 프로덕션 장애 상황에 처하기 전에 미리 읽는 법을 익혀 두라는 조언과 함께 실제 G1 로그 앞부분을 함께 읽었다.

### 로그 머리말: VM과 GC 설정

```
[2023-09-12T18:45:47.527+0000][0.009s] Using G1
[...][0.012s] Version: 17.0.7+8-LTS-224 (release)
[...][0.012s] CPUs: 2 total, 2 available
[...][0.012s] Memory: 14978M
[...][0.012s] Large Page Support: Disabled
[...][0.012s] NUMA Support: Disabled
[...][0.012s] Compressed Oops: Enabled (Zero based)
[...][0.012s] Heap Region Size: 2M
[...][0.012s] Heap Min Capacity: 8M
[...][0.012s] Heap Initial Capacity: 236M
[...][0.012s] Heap Max Capacity: 3746M
[...][0.012s] Pre-touch: Disabled
[...][0.012s] Parallel Workers: 2
[...][0.012s] Concurrent Workers: 1
[...][0.012s] Concurrent Refinement Workers: 2
[...][0.012s] Periodic GC: Disabled
[...][0.013s] CDS archive(s) mapped at: [0x0000000800000000-...
[...][0.013s] Compressed class space mapped at: 0x0000000800c00000-...
[...][0.013s] Narrow klass base: 0x0000000800000000, Narrow klass shift: 0, ...
```

로그는 어떤 GC와 JDK 버전을 쓰는지, 사용 가능한 CPU와 메모리 등 환경 자원으로 시작한다. 이어서 힙 크기 정보(region 크기, min/initial/max capacity), GC 스레드 구성(Parallel/Concurrent/Concurrent Refinement Workers), 그리고 CDS archive나 compressed class space 같은 메모리 풀이 주소 공간 어디에 매핑되었는지가 나온다.

### G1 알고리즘 기초

컬렉션 로그를 이해하려면 G1의 기본 구조를 알아야 한다.

- G1은 힙을 region으로 나누고, 각 region을 논리적으로 young 또는 old 세대에 배정한다.
- young 세대는 Eden과 두 개의 survivor 공간으로 나뉜다. 그래서 로그에 Eden regions, Survivor regions가 따로 찍힌다.
- **young-only 컬렉션**은 young region만, **mixed 컬렉션**은 young region과 일부 old region을 수집한다. 둘 다 stop-the-world다.
- mixed 컬렉션 전에 G1은 marking cycle을 돌려 다음 mixed 컬렉션을 위해 살아 있는 객체를 표시한다.

### 첫 번째 컬렉션 GC(0) 해석 [05:23]

```
[...][0.187s] GC(0) Pause Young (Concurrent Start) (G1 Humongous Allocation)
[...][0.188s] GC(0) Using 2 workers of 2 for evacuation
[...][0.192s] GC(0)   Pre Evacuate Collection Set: 0.1ms
[...][0.192s] GC(0)   Merge Heap Roots: 0.2ms
[...][0.192s] GC(0)   Evacuate Collection Set: 3.6ms
[...][0.192s] GC(0)   Post Evacuate Collection Set: 0.6ms
[...][0.192s] GC(0)   Other: 0.5ms
[...][0.192s] GC(0) Eden regions: 1->0(4)
[...][0.192s] GC(0) Survivor regions: 0->1(1)
[...][0.192s] GC(0) Old regions: 0->0
[...][0.192s] GC(0) Archive regions: 2->2
[...][0.192s] GC(0) Humongous regions: 40->0
[...][0.192s] GC(0) Metaspace: 179K(384K)->179K(384K) NonClass: 172K(256K)->...
[...][0.192s] GC(0) Pause Young (Concurrent Start) (G1 Humongous Allocation) ...
[...][0.192s] GC(0) User=0.00s Sys=0.00s Real=0.00s
[...][0.192s] GC(1) Concurrent Undo Cycle
[...][0.192s] GC(1) Concurrent Cleanup for Next Mark
[...][0.198s] GC(1) Concurrent Cleanup for Next Mark 6.037ms
[...][0.198s] GC(1) Concurrent Undo Cycle 6.117ms
```

- 첫 줄은 GC(0)이 young-only 컬렉션이면서 동시에 concurrent marking cycle의 시작(Concurrent Start)임을 보여 준다. marking에는 pause가 필요한 작업이 일부 있어서 concurrent marking은 항상 young GC에 얹혀서(piggyback) 시작한다.
- 줄 끝의 괄호는 GC가 실행된 이유다. 여기서는 **G1 Humongous Allocation**이다.
- 다음으로 수집에 쓴 GC 스레드 수(2개)와 각 단계 소요 시간이 나온다.
- region 종류별로 수집 전 개수와 수집 후 개수가 찍힌다. 여기서 **humongous region 40개가 수집되었다**. 첫 GC치고는 꽤 많은 양이라 발표자는 여기서 이미 red flag를 본다고 했다.
- metaspace는 이번 수집에서 변화가 없으니 넘어간다.
- 마지막으로 소요 시간이 나오는데, 실제 유효 시간인 **Real** 값을 봐야 한다.

## GC 로그 시각화로 문제의 "모양" 알아보기 [07:29]

GC 로그를 직접 읽는 일은 지루하고, 새벽 2시 긴급 상황에 할 일은 아니다. 많은 사람이 스크립트로 파싱하지만, 발표자는 GC log visualizer를 권했다. 파싱은 도구가 해 주고 사람은 문제의 "모양"을 알아보는 데만 집중하면 된다.

![GC log visualizer로 본 네 가지 Java 힙 OOM 패턴](../slides/08_tx4K7RjBvmU/08m05s.jpg)

이 시각화 도구에서 초록색은 GC 직전 힙 사용량, 주황색은 GC 직후 힙 사용량, 파란색은 힙 크기다. GC 직전에는 사용량이 높아서 GC가 트리거되고, GC가 객체를 회수하고 나면 사용량이 훨씬 낮아질 것으로 기대한다. 그러니 **초록이 위, 주황이 아래**가 정상 패턴이다. 위쪽 두 예시는 갑작스러운 할당 급증(sudden spike in allocations), 아래쪽은 시간이 지나며 live set이 늘어나는 경우다.

### 사례 1: 할당 급증으로 즉시 OOM [08:34]

![Sudden spike in allocations — 6GB 힙에서 끝부분에 할당이 폭증하며 OOM](../slides/08_tx4K7RjBvmU/08m35s.jpg)

초록이 위, 주황이 아래인 정상 패턴이 계속되다가 끝부분에서 갑자기 엄청난 양의 객체가 할당되고, 약 6GB 힙으로는 감당하지 못해 곧바로 out of memory가 난다.

### 사례 2: 급증 후 회복했지만 성능 저하 [09:00]

두 번째 사례도 대체로 정상 패턴을 보이다가 활동이 많아지고 할당이 급증한다. 이번에는 JVM이 회복했지만 심각하게 저하된 상태였다. young 세대가 50MB로 줄어든 뒤 다시 늘어나지 못했다. 이 건에서는 애플리케이션이 일으킨 할당 급증과 별개로, young 세대가 회복하지 못하는 G1 버그도 실제로 수정했다고 한다.

### 사례 3: 빠른 메모리 누수 (severe live set growth) [09:38]

![Severe live set growth — mixed GC 후 사용량이 계속 증가하다 max heap에 부딪힘](../slides/08_tx4K7RjBvmU/09m50s.jpg)

빠른 메모리 누수 패턴은 mixed GC 이후의 힙 사용량(주황)이 계속 올라가는 것으로 알아볼 수 있다. 중간에 활동이 뚝 끊긴 것처럼 보이는 부분은 max heap에 부딪혀 긴 Full GC를 시작한 지점이다. 그래프상 GC와 GC 사이의 간격은 애플리케이션 실행 시간이 아니라 **Full GC 시간**이다. GC 사이에 애플리케이션이 실행될 시간이 거의 없으므로 성능은 처참했을 것이다.

### 사례 4: 느린 누수처럼 보였지만 humongous 할당 과다 [10:12]

![Humongous 할당만 따로 표시 — HeapRegionSize를 키우라는 결론](../slides/08_tx4K7RjBvmU/10m45s.jpg)

네 번째는 언뜻 느린 메모리 누수처럼 보인다. 하지만 GC가 매우 잦고 max heap 근처에서 계속 바쁘게 돌고 있어서 다른 각도로 봤다. humongous 할당만 분리해 보니 그 수가 매우 많았다. 발표자는 heap region 크기가 이 워크로드에 비해 너무 작다고 판단했다. **HeapRegionSize를 키우면** 큰 객체들이 일반 region에 들어가게 되어 humongous 할당이 줄어든다.

## Java 힙 덤프: 무엇이 들어 있고 언제 쓰나 [11:15]

힙 덤프에는 꽤 많은 정보가 들어 있다.

![Java 힙 덤프에 담긴 정보 — Objects, Classes, Threads, System Info](../slides/08_tx4K7RjBvmU/11m30s.jpg)

- **Objects**: 클래스, 참조, primitive 값, 필드
- **Classes**: 이름, 클래스 로더, super class, static 필드
- **Threads**: 스택, 지역 변수
- **System Info**: 프로세스 ID, Java 버전, OS 버전, classpath

힙 덤프는 스냅샷이라 특정 순간의 힙 상태만 보여 준다. 할당 급증처럼 한순간에 일어나는 문제는 덤프 하나로 충분하다. 하지만 live set이 시간에 따라 늘어나는 문제에는 "이야기"가 있으므로, 문제 기간 동안 여러 번 덤프를 떠야 무엇이 자라는지 분석할 수 있다.

### 용도와 던져야 할 질문 [11:45]

슬라이드의 use case는 다음과 같다.

- Java 힙 메모리 문제
  - 힙 사용량 급증: 큰 쿼리? 큰 배치 잡?
  - 시간에 따른 live set 증가: 유지되는 사용자 세션? finalizer 누적?
- 클래스/클래스 로더 누수
- 스택 프레임별 지역 변수 값
- 이 순간 객체들의 상태
- 참조 체인 — GC root까지 참조를 따라가 코드를 디버깅

두 유형에는 서로 다른 질문을 던져야 한다. 급증형은 "무엇이 내 메모리를 다 쓰고 있나", 누수형은 "무엇이 내 객체들을 살려 두고 있나"다. 후자는 "GC가 왜 일을 안 하나"의 문제가 아니다. 객체의 참조가 끊기면 GC는 기꺼이 수집한다. 애플리케이션의 무엇이 참조를 붙들고 있는지 생각해야 한다.

### 힙 덤프 수집 도구 [13:35]

```
# OutOfMemoryError 발생 시 런타임에 힙 덤프
$ java -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=<directory/file>

# jcmd (권장)
$ jcmd <pid/main class> GC.heap_dump -all <file>     (dead object 포함)
$ jcmd <pid/main class> GC.heap_dump <file>          (미포함)

# jmap
$ jmap -dump:format=b,file=<file> <pid>              (dead object 포함)
$ jmap -dump:live,format=b,file=<file> <pid>         (미포함)

# gcore + jmap (core 파일에서 추출)
$ jmap -dump:format=b,file=<file> <corefile>

# jconsole
$ jconsole
```

그 밖에 Java Monitoring and Management(JMX)로 MBean을 프로그래밍해 특정 조건에서 힙을 덤프할 수 있다. 오픈소스 도구로는 Java VisualVM, JDK Mission Control(JMC), Eclipse MAT가 있다.

힙 덤프는 stop-the-world 이벤트다. 덤프를 여러 번 뜨는 것이 성능상 부담된다면, **클래스 히스토그램을 몇 번 수집하고 힙 덤프는 한 번만** 뜨는 방법이 있다. 히스토그램으로 시간에 따라 무엇이 자라는지 보고, 힙 덤프로 그 객체를 GC root까지 추적해 코드를 디버깅한다.

### 분석 도구와 주의사항 [14:45]

`.hprof` 포맷을 분석할 수 있는 도구는 다음과 같다. hprof 호환 메모리 프로파일러라면 무엇이든 쓸 수 있다.

- Eclipse Memory Analyzer Tool(MAT) — 오픈소스
- Java VisualVM — 현재 오픈소스 (`jvisualvm`은 JDK 8까지 포함)
- Java Heap Analysis Tool (`jhat`은 JDK 8까지 포함)
- JOverflow — JDK Mission Control용 오픈소스 플러그인

파일 형식은 `file` 명령으로 확인할 수 있다.

```
$ file myheapdump.dmp
myheapdump.dmp: Java HPROF dump, created Thu Sep  4 20:48:35 2025
```

염두에 둘 점도 있다. 힙 덤프에는 민감 정보가 들어 있으므로 보호된 저장소와 제한된 접근 권한이 필요하다. 매우 큰 덤프는 다루기 번거롭고, 덤프는 stop-the-world이며, 경우에 따라 core 파일이 대신 필요할 수 있다. 컨테이너가 너무 작거나 조직 정책이 금지하거나 프로덕션 성능 우려 때문에 힙 덤프를 아예 못 뜨는 경우도 있다.

## Eclipse MAT로 힙 덤프 분석하기 [15:25]

### MAT 실행과 주의점

```
Windows: $MAT_INSTALL_DIR\mat\MemoryAnalyzer.exe -vm <java installation to use>
Linux:   $MAT_INSTALL_DIR/mat/MemoryAnalyzer -vm <java installation to use>
```

덤프는 File > Open Heap Dump... 메뉴로 연다.

- MAT는 Java로 동작하므로 자체 힙이 있다. 분석 대상 애플리케이션의 힙이 크면 기본 힙 크기로는 부족할 수 있어 `*.ini` 설정 파일에서 MAT의 힙을 늘려야 한다.
- 덤프를 적재할 만큼 메모리가 큰 시스템이 필요할 수 있다. 큰 힙을 인덱싱·파싱하려면 사양이 넉넉한 시스템이 필요하고, 인덱싱에는 객체당 64바이트가 든다. 다만 한 번 적재하면 MAT가 index 파일을 만들어 주므로, 덤프와 index 파일을 더 작은 시스템으로 옮겨 다시 열 수 있다.
- 기본 한계는 약 20억 개 객체다(2^31 배열 크기 제한). 최후의 수단으로 객체 일부를 비율로 버리고(discard) 적재할 수도 있다.

### Leak Suspects 리포트 [16:40]

![MAT Leak Suspects — main 스레드가 99.27%를 점유](../slides/08_tx4K7RjBvmU/16m40s.jpg)

MAT는 덤프를 파싱·인덱싱·적재한 뒤 기본으로 Leak Suspects 리포트를 낸다. 다만 MAT는 과거를 보는 마법 상자가 아니다. 덤프는 한 순간의 스냅샷이므로 MAT도 그 순간의 상태만 보고한다. 그래서 MAT는 leak suspect를 "전체 힙의 최소 10%를 차지하는 누적"으로 정의하며, 결국 힙의 최대 소비자를 알려 주는 셈이다.

예제에서는 총 127.1MB 중 126.2MB가 Problem Suspect 1이었다. 내용은 `java.lang.Thread @ 0xf8061ae8 main` 스레드가 지역 변수로 132,278,064바이트(99.27%)를 붙들고 있다는 것이다. 주요 스택 프레임은 `OOM.main([Ljava/lang/String;)V (OOM.java:15)`이고, 그 안에서 세 개의 ArrayList가 각각 48,692,552바이트(36.54%), 34,892,688바이트(26.19%), 48,692,576바이트(36.54%)를 retain하고 있다. 더 파고들기 위해 Details 링크로 들어간다.

### GC root로부터의 경로 [17:50]

Details 페이지 첫 항목은 GC root에서 누적 지점(accumulation point)까지의 최단 경로다. 참조 체인은 무엇이 객체를 살려 두는지 알려 주므로 중요하다. 다만 이를 활용하려면 코드에 어느 정도 익숙해야 한다.

예제에서는 누적 지점 자체가 GC root(main 스레드, shallow 104, retained 132,278,064)라 참조 체인이 없다. 체인이 있다면 어떤 모습인지 보여 주려고 다른 이슈의 사례를 함께 제시했다.

![참조 체인 예시 — Thread 19의 지역 변수 StringBuilder가 약 1.2GB char 배열을 참조](../slides/08_tx4K7RjBvmU/18m25s.jpg)

이 사례에서 누적 지점은 약 1.2GB(1,207,959,568바이트)짜리 char 배열이고, 이를 `java.lang.StringBuilder`의 `value` 필드가 참조하며, 그 StringBuilder는 GC root인 Thread 19의 지역 변수(`<Java Local>`)다.

### Dominator tree로 누적 객체 보기 [18:40]

![Accumulated Objects in Dominator Tree — main 스레드 아래 ArrayList 세 개가 대부분을 retain](../slides/08_tx4K7RjBvmU/18m40s.jpg)

다음은 dominator tree 상의 누적 객체다. dominator는 다른 객체를 살려 두는 객체를 말한다. 무엇이 쌓이고 있는지(쿼리, 문자열, 이벤트, 사용자 세션 등)를 보여 준다. main 스레드가 약 126MB, 즉 힙의 99%를 retain하고 있으며, 거의 전부가 ArrayList 세 개에서 나온다.

여기서 **shallow heap**은 객체 하나가 직접 쓰는 힙 크기이고, **retained heap**은 그 객체가 참조하는 모든 메모리다. 즉 해당 객체가 참조 해제되어 수집되면 retained heap만큼이 함께 회수된다.

### list_objects로 드릴다운 [19:45]

최상위 dominator인 main 스레드 줄을 클릭하고 List objects → with outgoing references를 고르면 스레드의 객체들이 나온다. 의심하던 ArrayList 세 개는 `<Java Local>`, 즉 스레드 지역 변수였고, 각각 shallow heap은 24바이트지만 retained heap은 수십 MB다. 앞서 GC root까지의 최단 경로가 main 스레드 하나뿐이었던 이유가 여기서 설명된다. retain된 객체가 스레드 지역 변수라면 별도 참조 체인이 없는 게 당연하다.

발표자는 이런 분석을 할 때 눈에 띄는 것, 흥미로운 것, 서로 어떻게 연결되는지를 계속 메모하라고 권했다. MAT에는 주소를 복사해 두고 메모할 수 있는 Notes 탭이 있다.

세 번째 ArrayList를 펼치면 `elementData`(`java.lang.Object[1823230]`, shallow 7,292,936) 아래에 24바이트짜리 `java.lang.String` 객체가 1,724,984개 들어 있다. 이 지점에서는 각 String의 shallow heap과 retained heap이 같다. 예제에서는 목록에 값 "hello"가 바로 보이지만, 실제로는 더 파고들어야 값을 볼 수 있는 경우가 많다. String을 펼치면 `value byte[5] @ 0xf8557db0 hello`, 즉 "hello"를 담은 byte 배열이 나온다.

MAT의 object explorer도 편리하다. 돋보기 아이콘을 눌러 주소(예: `0xf8557db0`)를 입력하면 해당 객체로 바로 이동한다. byte 배열에는 클래스 외에 특별한 것이 없었다.

두 번째(작은) ArrayList에는 값이 1인 `java.lang.Integer` 객체(각 16바이트)가, 마지막 ArrayList에는 값이 0.0인 Double 객체가 가득했다.

### 코드 확인 [23:15]

분석 결과를 들고 코드를 보면 문제가 명확하다.

```java
import java.util.*;

public class OOM {
    public static void main(String[] args) {
        ArrayList a0 = new ArrayList();
        ArrayList a1 = new ArrayList();
        ArrayList a2 = new ArrayList();
        ArrayList a3 = new ArrayList();
        int i=0;

        String s = "hello";

        while (true) {
            a0.add(new Double(0.0));
            a1.add(new Integer(1));
            a2.add(new String(s));
            i++;
        }
    }
}
```

무한 while 루프가 Double, Integer, String 객체를 ArrayList에 계속 쌓고 있으니 이 루프를 고치면 된다.

## HotSpot fatal error 로그(hs_err) 1차 검토 [23:30]

`OutOfMemoryError: Java heap space`에서는 보통 hs_err 로그가 생성되지 않는다. 대개 할당을 요청하는 쪽이 애플리케이션 Java 코드이고, 이때는 프로그램이나 스레드가 정상적으로 종료되기 때문이다. 하지만 가끔 JVM 자신이 할당을 요청했다가 메모리를 얻지 못하면 크래시가 나면서 hs_err 로그가 남는다. `-XX:+CrashOnOutOfMemoryError` 플래그를 주면 OOM 시 hs_err 로그를 강제로 남길 수 있고, 이번 예제 로그도 이 방법으로 만들었다.

hs_err 로그는 기본적으로 애플리케이션 작업 디렉터리에 `hs_err_pid<pid>.log`로 생긴다. 1차 검토에서 최소한 확인할 항목은 다음과 같다.

- 에러 내용
- 프로세스 ID와 타임스탬프
- JDK 버전, `java` 명령 플래그
- OS 버전, CPU, 메모리
- 크래시한 스레드와 스택 트레이스
- 힙 세대별 크기와 사용량
- 이벤트 — GC 이벤트
- 그 밖에 흥미로운 것

주의할 점으로, hs_err 로그의 섹션 구성과 데이터 위치는 JDK 버전에 따라 달라진다. 이번 예제는 JDK 17 기준이다.

### 헤더: 에러, PID, 시간, 버전 [24:55]

```
# A fatal error has been detected by the Java Runtime Environment:
#
#  Internal Error (debug.cpp:362), pid=2989493, tid=2989494
#  fatal error: OutOfMemory encountered: Java heap space
#
# JRE version: Java(TM) SE Runtime Environment (17.0.10+11) (build 17.0.10+11-LTS-240)
# Java VM: Java HotSpot(TM) 64-Bit Server VM (17.0.10+11-LTS-240, mixed mode, sharing, tiered,
#   compressed oops, compressed class ptrs, g1 gc, linux-amd64)
# Core dump will be written. Default location: Core dumps may be processed with "/usr/share/apport/apport -p%p -s%s -c%c -d%d -P%P -u%u -g%g
#   (or dumping to /home/.../core.2989493)
...
---------------  S U M M A R Y ------------
Command Line: -XX:+CrashOnOutOfMemoryError MemoryUsage
Host: Intel(R) Xeon(R) Platinum 8167M CPU @ 2.00GHz, 2 cores, 14G, Ubuntu 20.04.6 LTS
Time: Thu Jan 23 06:31:23 2025 UTC elapsed time: 4.609163 seconds (0d 0h 0m 4s)
```

- 가장 먼저 에러, 프로세스 ID, 타임스탬프를 본다. 날짜와 시간이 보고된 장애 시간대와 맞는가? GC 로그, 애플리케이션 로그, 힙 덤프 등 함께 수집한 다른 데이터와 일치하는가? 엉뚱한 파일을 집어 오기 쉬우므로 중요하다. 오늘 크래시 리포트와 이틀 전 GC 로그를 같이 분석하면서 같은 문제가 보이길 기대할 수는 없다.
- 타임스탬프에서 크래시까지 애플리케이션이 얼마나 실행됐는지도 기록한다. 이번 예제는 4초였다.
- Java 버전, 주요 플래그, 환경 정보가 보고된 내용과 맞는지 확인한다. JDK 8에서 돌아야 할 애플리케이션이 로그상 JDK 17이라면 반드시 짚어야 한다. 실제로 유지보수 기간에 다른 JDK 버전을 테스트하다가 프로덕션을 다시 띄울 때 설정 파일을 원래대로 돌려놓지 않은 사례를 본 적이 있다고 한다.
- 커맨드라인 파라미터와 애플리케이션 이름이 예상대로인지, core 파일이 덤프되었는지도 본다. Java 힙 메모리 문제에는 보통 core 파일이 필요 없지만, `HeapDumpOnOutOfMemoryError`가 꺼져 있었다면 core 파일에서 힙 덤프를 추출할 수 있다.

### Thread 섹션 [27:37]

```
---------------  T H R E A D  ---------------

Current thread (0x00007f2ba8025360):  JavaThread "main" [_thread_in_vm, id=2989494, stack(0x00007f2bace2f000,0x00007f2bacf30000)]

Stack: [0x00007f2bace2f000,0x00007f2bacf30000],  sp=0x00007f2bacf2e460,  free space=1021k
Native frames: (J=compiled Java code, j=interpreted, Vv=VM code, C=native code)
V  [libjvm.so+0xe2e991]  VMError::report_and_die(int, char const*, char const*, __va_list_tag*, Thread*, unsigned char*, void*, void*, int, unsigned long)+0x1a1
V  [libjvm.so+0x5dfb2b]  report_fatal(VMErrorType, char const*, int, char const*, ...)+0x12b
V  [libjvm.so+0x5dfddd]  report_java_out_of_memory(char const*)+0xed
V  [libjvm.so+0xb5db05]  MemAllocator::Allocation::check_out_of_memory()+0x75
V  [libjvm.so+0xb5e685]  MemAllocator::allocate() const+0xb5
V  [libjvm.so+0xdd3ec7]  TypeArrayKlass::allocate_common(int, bool, JavaThread*)+0xb7
V  [libjvm.so+0xca7ea7]  OptoRuntime::new_array_C(Klass*, int, JavaThread*)+0x37

Java frames: (J=compiled Java code, j=interpreted, Vv=VM code)
v  ~RuntimeStub::_new_array_Java
J 10 c2 MemoryUsage.createLongLivedObjects()V (19 bytes) @ 0x00007f2b9918a944 [0x00007f2b9918a4c0+0x0000000000000484]
j  MemoryUsage.main([Ljava/lang/String;)V+13
```

실패한 스레드와 남은 스택 공간(여기서는 free space 1021k)을 기록한다. native frame은 크래시 직전에 호출된 JVM 라이브러리 함수들인데, 예상대로 메모리 할당 실패가 보인다. Java frame은 애플리케이션 코드에서 무엇이 호출됐는지 알려 준다. `MemoryUsage` 클래스의 `createLongLivedObjects` 메서드였고, 여러 번 실행되어 C2 컴파일러가 최적화한 상태였다.

### Process 섹션 [28:40]

Process 섹션에는 크래시 시점의 모든 스레드와 상태가 나온다. 현재 스레드(`=>` 표시)가 크래시가 난 곳이며, 여기서는 `"main" [_thread_in_vm]`, 즉 main 스레드가 VM 코드 안에 있었다. 그 밖에 Reference Handler, Finalizer, Signal Dispatcher, C2/C1 CompilerThread 등 데몬 스레드와 VM Thread, GC Thread, G1 Main Marker, G1 Conc, G1 Refine, G1 Service 같은 다른 스레드가 나열된다.

### Heap 섹션 [29:00]

```
Heap:
 garbage-first heap   total 3835904K, used 3656863K [0x0000000715e00000, 0x0000000800000000)
  region size 2048K, 0 young (0K), 0 survivors (0K)
 Metaspace       used 104K, committed 320K, reserved 1114112K
  class space    used 5K, committed 128K, reserved 1048576K

Heap Regions: E=young(eden), S=young(survivor), O=old, HS=humongous(starts), HC=humongous(continues),
CA=closed archive, TAMS=top-at-mark-start (previous, next)
|   0|0x0000000715e00000, 0x0000000715fe85c0, 0x0000000716000000| 95%| O|  |TAMS ...
|   1|0x0000000716000000, 0x00000007161ff060, 0x0000000716200000| 99%| O|  |TAMS ...
|   2|0x0000000716200000, 0x00000007163e85c0, 0x0000000716400000| 95%| O|  |TAMS ...
...
```

- 힙 주소가 주소 공간에서 너무 낮은 곳에 잡히지 않았는지 확인한다. 이번에는 30GB 지점 부근이라 문제없다.
- 힙 크기와 capacity를 비교한다. size가 capacity에 도달해 더는 커질 수 없는 상태였다. region 크기 같은 설정도 기록한다. 약 3.5GB 힙이 capacity에 도달했다.
- used와 total을 비교하면 거의 가득 찼다.
- **young region이 0개**라는 점도 기록한다.
- 하단 region 목록에서는 거의 빈 region, 대부분 꽉 찬 region, 많은 humongous region 같은 특이점을 찾는다. 여기서는 **old region만 있고 모두 95~99% 차 있다**.

에러 종류에 따라 보는 곳이 달라진다. class data sharing 문제라면 CDS 정보를, `OutOfMemoryError: Compressed class space`라면 metaspace 상세를 더 봐야 한다.

### Events 섹션: GC 힙 이력 [30:47]

```
GC Heap History (20 events):
Event: 4.397 GC heap before
{Heap before GC invocations=48 (full 0):
 garbage-first heap   total 3835904K, used 3825549K [0x0000000715e00000, ...
  region size 2048K, 6 young (12288K), 5 survivors (10240K)
 ...
}
Event: 4.398 GC heap after
{Heap after GC invocations=49 (full 0):
 garbage-first heap   total 3835904K, used 3831693K [0x0000000715e00000, ...
  region size 2048K, 3 young (6144K), 3 survivors (6144K)
 ...
}
Event: 4.398 GC heap before
{Heap before GC invocations=49 (full 0):
 garbage-first heap   total 3835904K, used 3831693K [0x0000000715e00000, ...
  region size 2048K, 4 young (8192K), 3 survivors (6144K)
 Metaspace       used 104K, committed 320K, reserved 1114112K
  class space    used 5K, committed 128K, reserved 1048576K
}
Event: 4.399 GC heap after
{Heap after GC invocations=50 (full 0):
 garbage-first heap   total 3835904K, used 3833694K [0x0000000715e00000, ...
  region size 2048K, 0 young (0K), 0 survivors (0K)
 ...
}
```

GC 이벤트는 각 컬렉션에서 수집된 양과 남은 양, region의 개수·종류·크기를 보여 준다. 수집량이 많지 않을 것이라 예상했는데, 실제로는 **GC 후 사용량(3,831,693K)이 GC 전(3,825,549K)보다 크다**. 다음 이벤트도 마찬가지로, 4.398초 GC 전 3,831,693K가 4.399초 GC 후 3,833,694K로 늘었고 young region은 4개에서 0개가 됐다. 사용량은 전체 힙에 근접해 있고 young region은 0으로 줄어드는데, 앞의 Heap 섹션과 일치한다.

### Events 섹션: VM Operations와 기타 이벤트 [31:54]

```
VM Operations (20 events):
Event: 4.386 Executing VM operation: G1CollectForAllocation
Event: 4.389 Executing VM operation: G1CollectForAllocation done
Event: 4.389 Executing VM operation: G1CollectForAllocation
Event: 4.392 Executing VM operation: G1CollectForAllocation done
...
Event: 4.491 Executing VM operation: G1CollectForAllocation
Event: 4.608 Executing VM operation: G1CollectForAllocation done
```

Java 지원 엔지니어로서 발표자는 내부 이벤트와 VM operation을 특히 본다고 했다. 4.386초에 컬렉션이 시작해 몇 ms 뒤 끝나고, 곧바로 다음 컬렉션이 시작된다. 이 패턴이 크래시까지 이어진다. 즉 크래시 직전에 쉬지 않고 GC를 하고 있었다. 기타 Events에서는 마지막으로 로드된 클래스가 `java/util/Vector`(0.081초)였다는 점을 기록했다.

### VM 인자와 Global flags [32:56]

```
[Global flags]
     intx CICompilerCount              = 2            {product} {ergonomic}
     uint ConcGCThreads                = 1            {product} {ergonomic}
     bool CrashOnOutOfMemoryError      = true         {product} {command line}
     uint G1ConcRefinementThreads      = 2            {product} {ergonomic}
   size_t G1HeapRegionSize             = 2097152      {product} {ergonomic}
   ...
   size_t MaxHeapSize                  = 3927965696   {product} {ergonomic}
   ...
     bool UseG1GC                      = true         {product} {ergonomic}
```

`CrashOnOutOfMemoryError`만 command line으로 지정되었고 나머지는 모두 ergonomic으로 설정되었다. 나머지 섹션(signal handler, 시스템 정보, 컨테이너·하이퍼바이저 정보)은 Java 힙 OOM과는 관련이 적지만, 트러블슈팅 단계로 힙을 늘릴 계획이라면 시스템 메모리는 확인해야 한다.

### 1차 검토로 알아낸 것 [33:55]

- `-XX:+CrashOnOutOfMemoryError`를 쓴 JDK 17.0.10 프로세스가 4초 만에 core를 남기고 크래시했다.
- 새 배열에 메모리를 할당하려다 OOME가 발생했다.
- 실패한 스레드는 C2로 컴파일된 `MemoryUsage` 클래스의 `createLongLivedObjects()`를 실행 중이었다.
- 약 3.5GB 힙이 거의 가득 찼다. young region 0개, 모두 old region이며 95~99% 차 있다.
- 매 컬렉션마다 GC 후 사용량이 GC 전보다 크다. 즉 live set이 증가하는 메모리 누수 패턴이다.
- OOME/크래시 직전에 GC를 몰아서 했다(0.2초 남짓 동안 20회).
- 마지막으로 로드된 클래스는 `java.util.Vector`였다(OOME/크래시 4초 전이긴 하다).

### 코드 확인 [35:05]

```java
import java.util.*;

public class MemoryUsage {
    Vector longLivedObjects = new Vector();

    void createShortLivedObjects() {
        HeapObject ho = new HeapObject();
    }

    void createLongLivedObjects() {
        HeapObject ho = new HeapObject();
        longLivedObjects.add(ho);
    }

    class HeapObject {
        byte[] b;
        public HeapObject() {
            b = new byte[1000];
        }
    }

    public static void main(String args[]) {
        MemoryUsage mem = new MemoryUsage();

        while(true) {
            try {
                mem.createShortLivedObjects();
                mem.createLongLivedObjects();
                Thread.sleep(1000);
            } catch (Exception e) {}
        }
    }
}
```

두 메서드 모두 `HeapObject`를 만들고, `HeapObject`는 생성될 때 새 byte 배열을 할당한다. `createLongLivedObjects`는 그 객체를 `longLivedObjects` Vector에 계속 추가하고, main은 무한 while 루프로 두 메서드를 반복 호출한다. 누수 지점을 찾았으니 고치면 된다.

## 정리와 참고 자료 [36:10]

발표자가 정리한 내용은 최초 장애 대응의 중요성, 저비용 포렌식 데이터를 남기도록 JVM을 미리 설정하기, Java 힙 관련 문제 인식, 리뷰할 핵심 데이터 파악, GC log visualizer로 GC 패턴 인식, MAT로 힙 덤프 분석, hs_err 로그 1차 검토다. 참고 자료로 "Troubleshooting Memory Issues in Java Applications", JDK Troubleshooting Guides, Java VisualVM, JDK Mission Control, Eclipse MAT를 소개했다.

## Q&A [36:55]

**Q. 클라우드 환경에 배포한 애플리케이션은 자체 관측성 도구가 있는데, 이 도구들도 그대로 쓸 수 있나?**
A. 클라우드 쪽 도구 상당수가 실제로는 내부에서 이런 데이터를 사용한다. 환경과 설정에 따라 다르지만 대부분의 도구는 동작할 것이다. 다만 클라우드에서의 구체적인 제약은 잘 모르므로 그 부분은 직접 확인해야 한다.

## 정리

- 버전·플래그 출력, 상세 GC 로그, 연속 JFR, OOM 시 힙 덤프와 core 파일. 이 네 가지 always-on 진단은 비용이 거의 없으니 프로덕션에도 미리 켜 두어야 최초 장애를 재현 없이 분석할 수 있다.
- 데이터를 보기 전에 배경 정보(언제부터, 무엇이 바뀌었나, 어디서 재현되나)를 바로 모으기 시작한다. 이것만으로 해결되는 경우도 있다.
- GC 로그는 시각화 도구로 "모양"을 본다. 초록(GC 전)이 위, 주황(GC 후)이 아래가 정상이다. GC 후 사용량이 계속 오르면 누수, 순간 폭증은 할당 급증, humongous 할당이 많으면 region 크기 조정을 검토한다.
- 힙 덤프에서는 급증형이면 "무엇이 메모리를 쓰나", 누수형이면 "무엇이 객체를 살려 두나"를 묻는다. MAT의 Leak Suspects, GC root 경로, dominator tree, shallow/retained heap 차이를 활용하고, 덤프가 부담되면 히스토그램 여러 번에 덤프 한 번으로 대신한다.
- hs_err 로그는 먼저 PID·시간·JDK 버전이 다른 데이터와 맞는지 검증하고, 스레드·힙 region·GC 이벤트·VM operation 순으로 훑으며 메모를 남긴다.
