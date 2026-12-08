---
index: 2
id: ELaciPXACYw
title: "Transforming JVM Memory Troubleshooting: AI Agents and LangChain4j in Action"
title_ko: "JVM 메모리 트러블슈팅의 변화: AI 에이전트와 LangChain4j 실전"
speakers: ["Poonam Parhar (Oracle)"]
type: talk
category: observability
tags: ["JVM Memory", "Troubleshooting", "GC Logs", "Heap Dump", "NMT", "LangChain4j", "Multi-Agent", "OCI GenAI"]
tldr: "Java 프로세스 메모리 구조와 메모리 문제의 증상·원인, GC 로그·힙 덤프·NMT·pmap 같은 진단 데이터를 정리한 뒤, LangChain4j agentic 모듈로 데이터 종류별 전문 에이전트와 supervisor 에이전트를 묶어 진단 데이터를 자동 분석하는 JVM 트러블슈팅 어시스턴트를 만들고 시연한다."
---

## 개요

발표자 Poonam Parhar는 Oracle Java Platform Group의 senior product manager다. PM이 되기 전에는 여러 해 동안 JVM sustaining engineer로 일했고, JVM 트러블슈팅과 serviceability, observability에 깊은 관심을 갖고 있다. 발표의 출발점은 메모리 문제 진단이 어렵다는 현실이다. 메모리 누수, OutOfMemoryError, 잘못된 설정은 프로덕션 장애로 이어지는데, JVM이 내놓는 진단 데이터는 종류가 많고 각각을 읽는 데 깊은 전문성이 필요하다. 여러 종류의 파일을 시간축에 맞춰 상관 분석하는 일은 전문가에게도 몇 시간씩 걸린다.

발표는 다섯 부분으로 구성된다. 1) Java 프로세스 메모리 구조, 2) 메모리 문제(증상과 원인, OOM 예시), 3) 유용한 진단 데이터, 4) Java + LangChain4j + OCI GenAI로 만든 JVM 트러블슈팅 에이전트 어시스턴트, 5) 데모. 앞의 세 부분이 AI 도구가 무엇을 분석해야 하는지에 대한 배경 지식이고, 뒤의 두 부분이 그 지식을 에이전트에 담는 방법이다.

결론적으로 진단 데이터를 넣으면 핵심 지표, 심각도별 이슈, 우선순위가 붙은 권고를 돌려주는 멀티 에이전트 시스템을 Java만으로 만들 수 있다. 다만 컨텍스트 윈도 크기, supervisor 에이전트의 라우팅 오류, 수동에 가까운 디버깅 같은 한계도 Q&A에서 솔직하게 드러난다. 프로젝트는 GitHub(`poonamparhar/jvm-troubleshooting-agentic-assistant`)에 공개되어 있다.

## Java 프로세스의 메모리 구성 [01:07]

![Java Process Memory: GC 관리 영역과 비관리 영역](../slides/02_ELaciPXACYw/02m25s.jpg)

Java 프로세스의 메모리는 크게 GC가 관리하는 영역과 그렇지 않은 영역으로 나뉜다.

**GC 관리 영역**
- **Java Heap**: Java 프로그램이 만든 객체가 저장되는 곳.
- **Metaspace & Compressed Class Space**: 클래스와 클래스 메타데이터를 저장한다. 리플렉션으로 동적 생성된 클래스도 포함된다. JDK 8 이전에는 PermGen이라 불렸다.

**GC 비관리 영역**
- **CodeCache**: JIT 컴파일러가 생성한 컴파일된 코드를 저장한다.
- **Internal JVM Allocations**: GC, 컴파일러, 런타임 같은 JVM 서브시스템이 내부 동작에 쓰는 메모리. 로드된 jar와 네이티브 라이브러리, 스레드 스택과 thread-local storage 등도 여기서 할당된다.
- **Native Memory**: JNI, JVM TI 관련 할당이 이뤄지는 영역이다. Java 코드에서도 JNI·JVM TI를 쓰거나 NIO의 direct byte buffer 같은 Java API를 통해 네이티브 메모리를 할당할 수 있다.

주의할 점은 Java 힙의 객체가 네이티브 메모리 할당을 참조할 수 있다는 것이다. 그 참조를 정리하는 것은 개발자 책임이며, 그러지 않으면 네이티브 메모리 할당을 의도치 않게 계속 붙잡게 된다.

## 메모리 문제의 증상과 원인 [03:17]

증상은 세 가지 형태로 나타난다.

- **애플리케이션 실패: `OutOfMemoryError`** — 가장 명백한 증상이다. 애플리케이션이나 JVM 메모리 풀에 지정한 크기가 부족하다는 뜻이다.
- **예상치 못한 메모리 증가**
- **성능 저하** — 가장 미묘한 형태다. 애플리케이션이 기대만큼 성능을 내지 못한다면 그 밑에 메모리 문제가 있을 수 있다.

가장 흔한 원인은 네 가지다.

1. 메모리 풀의 잘못된 설정(너무 작게 잡힘)
2. 메모리 누수
3. 명시적 GC 호출 — Java 코드에서 직접 호출하거나, 애플리케이션에 붙은 디버깅 도구가 호출하는 경우
4. finalizer의 과도한 사용 — finalizer가 객체를 붙잡아 제때 해제되지 못하게 한다

## OutOfMemoryError의 종류 [05:22]

OOM은 앞에서 본 메모리 공간 각각에 대해 발생할 수 있다.

- **Java Heap**: 지정한 힙이 가득 차서 더 이상 Java 객체를 할당할 수 없을 때
- **PermGen / Metaspace / Compressed Class Space**: 해당 공간이 가득 차서 더 이상 클래스를 로드할 수 없을 때
- **Native Memory**: JVM 내부 할당이나 네이티브 메모리 할당이 실패할 때

Java 힙 OOM의 예로, `ArrayList`에 객체를 추가하다가 배열 확장을 위한 할당이 실패한 스택 트레이스를 보여준다.

```text
Exception in thread "main" java.lang.OutOfMemoryError: Java heap space
at java.base/java.util.Arrays.copyOf(Arrays.java:3512)
at java.base/java.util.Arrays.copyOf(Arrays.java:3481)
at java.base/java.util.ArrayList.grow(ArrayList.java:238)
at java.base/java.util.ArrayList.grow(ArrayList.java:245)
at java.base/java.util.ArrayList.add(ArrayList.java:484)
at java.base/java.util.ArrayList.add(ArrayList.java:497)
at OOM.main(OOM.java:14)
```

## 진단 데이터 개관 [06:25]

복잡한 메모리 문제를 이해하고 진단하는 데 쓰이는 핵심 데이터는 다음과 같다.

- GC 로그
- 힙 덤프
- 힙 히스토그램
- Java Flight Recording(JFR)
- NMT(Native Memory Tracking) 출력
- OS 모니터링 도구 출력: `ps`, `top`, `pmap`
- 코어 파일

이 중 OS 도구 출력과 코어 파일은 주로 네이티브 메모리 문제를 진단할 때 쓴다. Poonam은 각 데이터에 어떤 정보가 있는지, 어떤 도구로 분석하는지, 어떤 문제에 도움이 되는지를 하나씩 짚는다.

### GC 로그 [07:27]

GC 로그에는 가비지 컬렉션 활동과 애플리케이션 메모리 사용에 관한 정보가 담겨 있다.

- 힙과 metaspace 사용량을 보여준다.
- 애플리케이션의 메모리 요구량을 파악하고 JVM 메모리 풀 크기를 적절히 설정하는 데 쓴다.
- GC가 너무 자주 일어나는지 볼 수 있다. 잦은 GC는 성능에 직접 영향을 준다.
- 긴 GC pause가 있는지 볼 수 있다. 긴 pause는 지연 증가로 이어지고 트랜잭션이 떨어질 수도 있다.

슬라이드 예시는 G1의 Full GC(G1 Compaction Pause) 로그다. 힙 총량 16777216K 중 16765020K를 쓰는 상태에서 Full GC가 돌았고, 그 결과 `16372M->6001M(16384M)`으로 줄었으며 1068.286ms가 걸렸다. Metaspace와 class space 사용량, `User=23.43s Sys=0.64s Real=1.07s` 같은 CPU 시간도 함께 찍힌다.

```text
[121647.177s][info ][gc,start ] GC(61261) Pause Full (G1 Compaction Pause)
[121647.177s][debug][gc,heap  ] GC(61261) garbage-first heap total 16777216K, used 16765020K ...
[121647.177s][debug][gc,heap  ] GC(61261) Metaspace used 135360K, committed 136640K, reserved 1179648K
[121647.177s][debug][gc,heap  ] GC(61261) class space used 13827K, committed 14656K, reserved 1048576K
...
[121648.245s][info ][gc       ] GC(61261) Pause Full (G1 Compaction Pause) 16372M->6001M(16384M) 1068.286ms
[121648.246s][info ][gc,cpu   ] GC(61261) User=23.43s Sys=0.64s Real=1.07s
```

### 힙 덤프 [09:20]

![Eclipse Memory Analyzer의 Histogram 뷰](../slides/02_ELaciPXACYw/09m30s.jpg)

힙 덤프는 메모리 누수를 잡아내는 데 가장 중요한 데이터 중 하나다. Eclipse Memory Analyzer(MAT)로 분석한다.

- **Histogram 뷰**: 로드된 클래스별 인스턴스 수와 shallow/retained heap 크기를 보여준다. 어떤 타입이 가장 많이 늘고 메모리를 가장 많이 차지하는지 알 수 있다.
- 특정 타입의 모든 인스턴스로 들어가 볼 수 있다.
- 특정 인스턴스에 대해 GC root에서 그 인스턴스까지의 **참조 경로**를 볼 수 있다. 누수 원인으로 의심되는 객체를 누가 붙잡고 있는지 알아내는 데 핵심이다.

![MAT merge_shortest_paths 뷰: GC root에서 누수 객체까지의 참조 경로](../slides/02_ELaciPXACYw/10m20s.jpg)

슬라이드의 참조 경로 예시는 `main` 스레드(`java.lang.Thread`) → Java Local `MemoryLeak` → `longLivedObjects`(`java.util.Vector`) → `elementData`(`java.lang.Object[320]`) → `[163] MemoryLeak$HeapObject` → `byte[1024]` 순이다. 1KB짜리 바이트 배열 하나가 로컬 변수에 붙잡힌 `Vector`를 통해 살아 있다는 것을 따라갈 수 있다.

### 힙 히스토그램 [10:42]

힙 덤프보다 가볍게 어떤 클래스의 인스턴스가 몇 개이고 무엇이 늘고 있는지 훑어보고 싶을 때 쓴다. `jmap -histo`나 `jcmd`(`GC.class_histogram`)로 얻는다. 슬라이드 예시(`jmap -histo 72746`)에서는 `java.lang.String`, `java.lang.Double`, `java.lang.Integer` 인스턴스가 각각 약 6천만 개, 1.4GB 안팎을 차지하고 있다.

### Java Flight Recording [11:43]

JFR에는 JVM과 Java 애플리케이션 수준에서 일어나는 활동이 이벤트 형태로 기록된다. **Old Object Sample** 이벤트를 켜고 기록했다면 JDK Mission Control(JMC)의 Memory → Live Objects 뷰에서 오래 살아 있는 객체들을 볼 수 있다. 이 객체들이 메모리 누수의 잠재적 용의자다. 각 인스턴스의 **할당 경로(stack trace)**도 볼 수 있어서, 용의자가 코드의 어디서 어떻게 할당됐는지 바로 찾아갈 수 있다. 슬라이드 예시에서는 `AllocateObjects$HeapObject`가 `Vector` 안의 `Object[]`에 쌓여 있고, 할당 경로는 `AllocateObjects.main` → `createLongLivedObjects` → `HeapObject.<init>`이다.

### NMT 출력 [12:45]

NMT는 JVM이 내부적으로 수행한 네이티브 할당을 추적한다. 반대로 JVM 바깥에서 할당된 메모리나 네이티브 라이브러리가 할당한 메모리는 추적하지 못한다.

![jcmd VM.native_memory summary.diff 출력: Class 카테고리의 급증](../slides/02_ELaciPXACYw/13m05s.jpg)

슬라이드는 `jcmd 39057 VM.native_memory summary.diff`로 얻은 summary diff, 즉 미리 찍어 둔 baseline과 현재 스냅숏의 차이다. **Class** 카테고리가 reserved +47579KB, committed +89963KB로 크게 늘었고 클래스 수도 `classes #68532 +58527`로 급증했다. 애플리케이션이 클래스를 계속 로드하는데 언로드되지 않고 있다는 단서이므로 추가 조사가 필요하다.

### OS 모니터링 도구와 코어 파일 [13:51]

`ps`, `top`, `pmap` 출력과 코어 파일도 유용하다. 예시는 애플리케이션 실행 중 서로 다른 시점에 찍은 `pmap` 두 개의 diff다.

```text
poonam:~/native_leaks$ diff pmap.1 pmap.2
66,67c66,67
< 00007f8d34000000  23872K rw---   [ anon ]
< 00007f8d35750000  41664K -----   [ anon ]
---
> 00007f8d34000000  30948K rw---   [ anon ]
> 00007f8d35e39000  34588K -----   [ anon ]
```

약 64MB짜리 메모리 세그먼트에서 사용 중인 부분(rw)은 23872K에서 30948K로 늘고, 남은 부분은 약 42MB에서 약 35MB로 줄었다. 두 스냅숏 사이에 이 주소에 무언가가 할당됐다는 뜻이다. 이제 코어 파일을 열어 해당 주소에 무엇이 할당됐는지 확인하면 된다.

## 왜 JVM 트러블슈팅에 AI인가 [14:56]

지금까지 본 것처럼 진단 데이터는 종류가 다양하고, 각 데이터에 어떤 정보가 있고 어떤 도구로 분석하는지 알려면 오랜 경험이 필요하다. 슬라이드가 정리한 문제는 다음과 같다.

- 메모리 누수, OOM, 최적이 아닌 설정이 프로덕션 장애로 이어진다.
- Java 애플리케이션은 다양한 종류의 진단 데이터를 만든다.
- 수동 분석은 시간이 많이 들고 깊은 전문성이 필요하다.
- 분석의 어려움: 몇 시간씩 걸리는 파싱, 비전문가에게는 오류가 잦음, 여러 파일에서 인사이트를 끌어내기 어려움

예를 들어 애플리케이션이 OOM으로 죽었고 GC 로그, NMT 출력, pmap 출력이 있다고 하자. 텍스트 파일을 하나씩 파싱하고, 타임스탬프를 맞추고, 서로 다른 파일의 정보를 상관 분석하는 데 엄청난 시간이 든다. 그래서 진단 데이터를 넣으면 "이런 문제가 보이고, 설정을 바꾸거나 이 부분의 메모리 누수를 의심해 보라"고 말해 주는 어시스턴트를 만들자는 것이 발표의 제안이다.

## AI 에이전트와 멀티 에이전트 구조 [17:00]

만들 시스템은 여러 에이전트가 함께 일하는 멀티 에이전트 시스템이다. 먼저 AI 에이전트를 정의한다. AI 에이전트는 **역할과 달성할 목적**을 가진 소프트웨어 시스템이다. 그 목적을 위해 콘텐츠를 생성할 LLM에 접근하고, 대화와 컨텍스트를 저장할 메모리를 가지며, 목표 달성에 필요한 행동을 수행하는 도구에 접근할 수 있다.

어시스턴트에 넣을 에이전트는 다음과 같다.

- **GC Log Agent**: GC 로그에 어떤 정보가 있는지, 무엇을 해야 하는지, 어떤 출력을 내야 하는지 아는 에이전트
- **Heap Histogram Agent**
- **NMT Agent**
- 그 밖의 데이터 종류별 에이전트(hs_err 크래시 로그, pmap 등)
- **Supervisor(Orchestrator) Agent**: 전문 에이전트들과 상호작용하며 조율하고, 한 종류의 데이터든 여러 종류의 파일이든 하나로 통합된 응답을 만든다.

![JVM Troubleshooting Assistant의 멀티 에이전트 구조](../slides/02_ELaciPXACYw/34m25s.jpg)

### 목표하는 출력 [20:10]

GC 로그 파일을 넣고 `analyze gc.log`라고 하면 다음과 같은 분석이 나와야 한다.

- **핵심 지표**: 힙 설정(예: 최대 1GB), 평균 pause 시간 등
- **심각도별 이슈**: 예를 들어 Full GC pause가 과도하고, 그 Full GC들이 힙에서 메모리를 거의 회수하지 못한다
- **우선순위별 권고**: live set이 지정한 힙에 맞지 않으니 힙을 늘려라, pause 시간을 임계값 아래로 유지하도록 GC pause time 목표를 조정하라

![analyze gc.log 결과: 핵심 지표와 심각도별 이슈](../slides/02_ELaciPXACYw/20m20s.jpg)

슬라이드의 분석 예시에는 다음 내용이 담겨 있다. 힙 최대 1G(1024M), 초기 512M, region 1M에 Full GC 이후에도 1023M-1024M으로 거의 가득 참. Young GC pause는 8~10ms에서 30~40ms로 늘고 Full GC(G1 Compaction Pause)는 평균 400~600ms, 최대 681ms. 마지막 5초 동안 처리량은 50%를 크게 밑돎. 이슈로는 과도한 Full GC pause(HIGH), 거의 0에 가까운 힙 회수(HIGH), 낮은 처리량(HIGH), 잦은 evacuation failure(MEDIUM)를 들었다. 권고는 `-Xmx`를 최소 2G 이상으로 늘리고 `-XX:InitialHeapSize`도 맞추기(HIGH), `-XX:MaxGCPauseMillis`(예: 200ms) 설정(HIGH), VisualVM·Eclipse MAT·`-XX:+HeapDumpOnOutOfMemoryError`로 메모리 누수나 객체 보유 조사(HIGH), `-XX:G1HeapRegionSize`를 2M 또는 4M으로 키워 보기(MEDIUM)다. 로그의 완결성을 근거로 한 분석 신뢰도(90%)도 함께 나온다.

### CLI 명령 [21:12]

어시스턴트는 `java -jar target/jvm-troubleshooting-agentic-assistant-1.0.0-SNAPSHOT.jar`로 띄우는 Java 프로그램이고, 다음 명령을 지원한다.

```text
load <file> [--type <type>]   - Load a single diagnostic data file
analyze [<file>]              - Analyze loaded diagnostic data or specified single file
compare <file1> <file2>       - Compare two data files for analysis
correlate <files...>          - Correlate multiple diagnostic files across types
ask <question>                - Ask a question about the loaded data
config set provider <oci|ollama> - Switch AI model provider
status                        - Show current status
help                          - Show this help
quit                          - Exit the application
```

진단 데이터를 로드한 뒤 무엇이 보이는지, 어떤 문제가 있는지, 어떻게 고쳐야 하는지 대화하듯 묻거나, 전체 리포트를 요청하거나, 같은 종류의 스냅숏 두 개를 비교하거나, 한 문제에 대한 서로 다른 종류의 파일을 상관 분석할 수 있다.

## 데모 [22:16]

데모는 `mvn exec:java`로 어시스턴트를 띄우고, 백엔드 LLM으로 OCI(Oracle Cloud Infrastructure) Generative AI를 사용했다. 세션 전에 연결해 뒀지만 타임아웃이 나서 다시 인증해야 했다. 실행할 명령은 VS Code의 `tests.txt`에 미리 적어 두었고, 프로젝트 구조에는 `agents` 패키지 아래 `CorrelationAgent`, `GCLogAgent`, `GCTools`, `HeapHistogramAgent`, `HeapHistogramTools`, `HSErrLogAgent`, `NMTAgent`, `NMTTools`, `PmapAgent`, `PmapTools`가 보인다.

**1) GC 로그 분석** — 일부러 힙을 작게 잡은 `samples/g1_21_smallheap_fullgcs.log`를 분석했다. 결과는 다음과 같다.
- 요약: 1GB 힙(`-Xmx1024M`)에서 빠르게 힙이 고갈된다. Young GC pause는 9~42ms로 시작하지만 old gen region이 69개에서 1024개로 불어나고, GC(19)부터 evacuation failure가 시작되어 Full compaction이 반복된다. Full GC 평균 450~600ms(최대 681ms), 실패 이후 GC가 로그 시간의 약 70%를 차지하고 처리량은 30% 미만이다.
- 핵심 지표: 총 GC 55회, young pause 9~42ms(평균 약 20ms), Full GC pause 403~681ms(평균 약 500ms, 8초 동안 20회 이상), metaspace는 안정적.
- 이슈: 힙 고갈과 evacuation failure(HIGH), 과도한 Full GC pause(HIGH), 높은 할당·승격률(MEDIUM), 중단된 concurrent cycle(LOW).
- 권고: `-Xmx4096m -Xms4096m`으로 힙 4배 확대(HIGH), `-XX:InitiatingHeapOccupancyPercent=30`, `-XX:G1ReservePercent=20`, `-XX:MaxGCPauseMillis=100`으로 evacuation failure 예방(HIGH), `-XX:MaxTenuringThreshold=1`, `-XX:SurvivorRatio=8`로 승격 줄이기(MEDIUM), `-Xlog:gc*:file=gc.log:time,uptime:filecount=10,filesize=10M` 등으로 로깅 강화(MEDIUM), 지연이 중요하면 Shenandoah/ZGC 검토(LOW). 신뢰도 90%.

첫 번째 권고가 슬라이드 예시처럼 "live set이 지정한 힙에 맞지 않으니 힙을 늘려라"였다는 점이 핵심이다.

**2) 힙 히스토그램 비교** [23:20] — 메모리 누수로 사용량이 계속 늘던 프로세스에서 찍은 `heap_histogram_1.txt`와 `heap_histogram_2.txt`를 `compare`했다.
- 힙 사용량은 약 144MB(28.5만 인스턴스)에서 232MB(46.5만 인스턴스)로 61% 증가했다.
- `java.util.HashMap$Entry`가 25,000개에서 125,000개(+400%)로 가장 크게 늘었고, `java.util.ArrayList`도 15,000개에서 75,000개(+400%)로 늘었다.
- `com.example.MyCacheEntry`가 2,000개에서 15,000개(+650%)로 늘어 캐시 누적의 강한 신호로 지목됐다.
- `java.util.HashMap` 인스턴스 수는 10,000개로 그대로라서, 새 맵이 생기는 게 아니라 기존 맵이 계속 커지고 있다는 해석이 나왔다.
- 권고: 힙 덤프를 떠 MAT로 `HashMap$Entry`, `ArrayList`, `MyCacheEntry`의 retainer를 추적하고, `MyCacheEntry`에 eviction(예: Guava `CacheBuilder`의 maxSize/expireAfter)을 구현하라.

Poonam은 `MyCacheEntry` 객체가 의도치 않게 HashMap이나 ArrayList에 저장되고 있을 가능성이 크니, 코드로 돌아가 왜 이 객체들을 만들어 HashMap에 넣는지 확인해야 한다고 설명한다.

**3) 여러 종류의 데이터 상관 분석** [24:25] — 같은 프로세스에서 얻은 GC 로그(`gclog_metaspace.log`), NMT diff, pmap 세 파일을 `correlate`했다. 어시스턴트는 먼저 파일별로 관찰한 내용을 정리한 뒤, 타임스탬프를 맞춰 통합된 결론을 냈다.

![correlate 결과: GC 로그·NMT·pmap을 묶은 metaspace 누수 진단](../slides/02_ELaciPXACYw/25m25s.jpg)

- GC 로그: metaspace가 42MB에 이른 뒤 back-to-back Full GC가 이어지고, 53.03초에 metaspace OOM 발생.
- NMT: Class 카테고리가 committed +28MB, 클래스 +28K로 가장 크게 늘고 Metaspace도 증가.
- pmap: 메타스페이스 영역의 anon RSS가 높음.
- 통합 해석: GC 53초 시점의 OOM과 NMT/pmap의 시점이 일치한다. 폭발적인 클래스 로딩(NMT 기준 +28K)이 30초 만에 metaspace를 17MB에서 42MB로 키웠고, 50MB 한도의 85%에 이르렀다. 네이티브 쪽 누수는 따로 없으며, 클래스로더 누수(언로드되지 않는 동적 클래스)가 원인일 가능성이 크다.
- 우선순위 권고: HIGH — `jcmd GC.class_histogram`, `-XX:+TraceClassLoading/Unloading`으로 클래스로더를 프로파일링하고, 의심 앱 `MetaspaceMemoryLeak`의 retaining loader를 조사, 임시로 `-XX:MaxMetaspaceSize`와 `CompressedClassSpaceSize`를 늘려 OOM 회피. MEDIUM — metaspace GC 튜닝(`-XX:MetaspaceReclaimPolicy=aggressive`, `-XX:MinMetaspaceExpansion=4m` 등). LOW — 주기적인 NMT diff로 네이티브 모니터링. 신뢰도 95%.

실제로 이 데이터는 metaspace 누수를 일부러 넣은 애플리케이션에서 만든 것이었고, 어시스턴트는 클래스로더 관련 누수를 정확히 짚어냈다.

**4) 로드 후 질문** [25:31] — `load`로 GC 로그를 올린 뒤 `ask "what are the key issues"`라고 물으면, 로드된 데이터를 컨텍스트로 삼아 짧게 핵심 이슈만 답한다. 1GB 힙의 고갈, GC(19)부터 시작된 evacuation failure, 반복되는 Full GC, 낮은 처리량 등을 요약해 돌려줬다.

## LangChain4j로 구현하기 [26:37]

### 의존성 [26:45]

Maven 프로젝트이며 `pom.xml`에 LangChain4j 본체와 agentic 모듈을 추가한다.

```xml
<dependency>
  <groupId>dev.langchain4j</groupId>
  <artifactId>langchain4j</artifactId>
  <version>1.11.0</version>
</dependency>

<dependency>
  <groupId>dev.langchain4j</groupId>
  <artifactId>langchain4j-agentic</artifactId>
  <version>1.11.0-beta19</version>
</dependency>
```

LangChain4j는 여러 LLM 제공자와의 통합을 단순하게 만들어 준다. 이 프로젝트는 OCI GenAI를 쓰고, 원격 LLM 제공자에 접근할 수 없을 때를 위해 Ollama로 로컬 모델도 지원한다.

### 에이전트 정의: GCLogAgent [27:40]

agentic 모듈의 `AgenticServices`와 service 패키지의 어노테이션을 쓴다.

```java
import dev.langchain4j.agentic.Agent;
import dev.langchain4j.agentic.AgenticServices;
import dev.langchain4j.service.SystemMessage;
import dev.langchain4j.service.UserMessage;
import dev.langchain4j.service.V;
```

에이전트는 인터페이스로 정의한다.

- `@Agent`: 에이전트 이름과 무엇을 할 수 있는지에 대한 간단한 설명
- `@SystemMessage`: 에이전트의 역할과 달성할 목표, 즉 에이전트의 "성격"
- `@UserMessage`: 플레이스홀더가 있는 프롬프트 템플릿. 메서드가 호출되면 `logContent` 파라미터 값이 `{{logContent}}` 자리에 들어가고, 시스템 프롬프트와 함께 LLM에 전달된다.

```java
public interface GCLogAgent {

    @Agent(name = "gcLogAgent", description = "Analyze GC logs to identify JVM garbage collection issues and provide recommendations.")
    @SystemMessage("""
        You are an expert in JVM garbage collection GC Logs analysis. Your role is to analyze only GC logs to identify
        performance issues, such as long pause times, low throughput, inappropriate collector choice, or memory
        configuration problems. Use the provided tools to extract key metrics from the log. Based on the analysis,
        identify specific issues with severity levels (HIGH, MEDIUM, LOW) and provide actionable recommendations with
        priority (HIGH, MEDIUM, LOW). Be precise and base your conclusions on standard JVM GC best practices.
        """)
    @UserMessage("""
        Analyze the following GC log content:
        {{logContent}}

        Steps:
        1. Use available tools to extract key metrics such as pause times, frequency, throughput, heap usage. If you
        don't find a relevant tool, read and interpret the log file yourself.
        2. Identify any issues like excessive pauses (>200ms), low throughput (<90%), heap sizing problems.
        3. Suggest specific tuning recommendations, e.g., adjust -XX:MaxGCPauseMillis, change collector if available in
        the JDK version used.
        4. Rate your confidence in the analysis based on log completeness.
        5. Respond in plain English, no markdown, no extra text before or after the text response.
        """)
    ...
}
```

### 메모리와 도구 [29:49]

GCLogAgent에 메모리를 붙이려면 `@ChatMemoryProviderSupplier`로 `ChatMemory`를 공급한다. 여기서는 최근 메시지 20개를 유지하는 윈도 메모리를 쓴다.

```java
public interface GCLogAgent {

    @ChatMemoryProviderSupplier
    static ChatMemory chatMemory(Object memoryId) {
        return MessageWindowChatMemory.withMaxMessages(20);
    }
    ...
}
```

도구는 `@Tool` 어노테이션으로 추가한다. 예로 든 도구는 GC 로그 내용을 받아 **GC throughput**을 계산하는 함수다.

```java
public class GCTools {

    @Tool("Calculate GC throughput as percentage (app time / total time * 100)")
    public double calculateThroughput(@P("gc log content") String log) {
        if (log == null || log.isEmpty()) return 0.0;

        double first = Double.NaN, last = Double.NaN;
        Matcher uptime = Pattern.compile("\\[(\\d+\\.\\d+)s\\]").matcher(log);
        while (uptime.find()) {
            double ts = Double.parseDouble(uptime.group(1));
            if (Double.isNaN(first)) first = ts;
            last = ts;
        }
        double total = Math.max(0, last - first);

        Pattern pausePattern = Pattern.compile(
                "(?:Pause [^\\n]*|GC\\(\\d+\\) Pause[^\\n]*?)(\\d+(?:\\.\\d+)?)(ms|s|secs?|seconds)",
                Pattern.CASE_INSENSITIVE);
        double gcTime = pausePattern.matcher(log).results()
                .mapToDouble(match -> convertToSeconds(match.group(1), match.group(2)))
                .sum();
        double appTime = Math.max(0, total - gcTime);
        ...
```

로그의 `[123.456s]` 형태 uptime 타임스탬프에서 처음과 마지막 값을 잡아 전체 시간을 구하고, `Pause ... 12.3ms` 형태의 pause 시간을 모두 더해 GC 시간으로 삼는다. 애플리케이션 전체 실행 시간을 구하고, GC 스레드가 돈 시간을 빼서 애플리케이션 스레드가 실제로 일한 시간을 얻은 뒤, 이를 전체 경과 시간으로 나눠 throughput을 낸다. 에이전트는 LLM이 로그를 직접 해석하는 대신 이런 결정적 계산을 도구로 호출할 수 있다(프롬프트의 "Use available tools to extract key metrics"가 이 부분이다).

### 에이전트 인스턴스와 Supervisor [30:51]

`AgenticServices`의 agent builder로 GCLogAgent 인스턴스를 만들고, 같은 방식으로 hs_err 로그 에이전트, NMT 에이전트, 힙 히스토그램 에이전트, pmap 에이전트를 만든다. 도구가 있는 에이전트는 `.tools()`로 도구 클래스를 붙이고, hs_err 로그 에이전트처럼 도구 없이 LLM만 쓰는 에이전트도 있다.

```java
gcLogAgent = AgenticServices.agentBuilder(GCLogAgent.class)
    .chatModel(currentChatModel)
    .tools(new GCTools())
    .build();

hsErrLogAgent = AgenticServices.agentBuilder(HSErrLogAgent.class)
    .chatModel(currentChatModel)
    .build();

nmtAgent = AgenticServices.agentBuilder(NMTAgent.class)
    .chatModel(currentChatModel)
    .tools(new NMTTools())
    .build();
```

그다음 `AgenticServices.supervisorBuilder()`로 supervisor 에이전트를 만든다. chat model을 지정하고, 사용할 하위 에이전트를 등록하고, 역할과 책임을 context로 준다.

```java
// Build the Supervisor agent using the existing agent instances
SupervisorAgent troubleshootingAgent = AgenticServices.supervisorBuilder()
    .chatModel(currentChatModel)
    .subAgents(gcLogAgent, hsErrLogAgent, nmtAgent, heapHistogramAgent, pmapAgent)
    .supervisorContext("""
        You are the JVM troubleshooting supervisor. For every diagnostic input,
        determine its type and delegate analysis to the matching specialist agent
        before responding yourself.
        Routing rules (inspect file extensions, headers, and content markers):
        - GC logs (gc.log, unified logging streams, pause summaries) -> route to the garbage collection log specialist
        - Crash logs / hs_err_pid crash reports -> route to the hotspot crash specialist
        - Native Memory Tracking (NMT) summaries and diffs -> route to the native memory specialist
        - Heap histograms (jmap -histo, jcmd GC.class_histogram output) -> route to the heap histogram specialist
        - PMAP / process memory maps -> route to the process memory map specialist
        When correlating multiple files, have each specialist produce findings, interact with them to resolve
        conflicts or fill gaps, then coordinate and synthesize a unified response that highlights cross-file
        relationships.
        Always orchestrate the interaction between specialists, collecting their outputs, asking clarifying follow-
        ups if needed, and delivering a concise, actionable summary in plain English.
        """)
    .maxAgentsInvocations(3)
    .build();
```

supervisor는 주어진 데이터를 보고 어떤 에이전트를 호출할지 결정하고, 응답을 받아 오며, 여러 파일이 주어져 여러 에이전트를 썼다면 응답들을 모아 사용자용 통합 응답을 만든다.

### LLM 제공자 연결 [31:54]

OCI GenAI는 LangChain4j community 패키지의 `OciGenAiChatModel`로 연결한다. OCI 설정 파일과 인증 정보를 넘겨 chat model 인스턴스를 만든다.

```java
import dev.langchain4j.model.chat.ChatModel;
import dev.langchain4j.community.model.oracle.oci.genai.OciGenAiChatModel;

ConfigFileReader.ConfigFile configFile = ConfigFileReader.parse("~/.oci/config", profile);

// Configure the OCI Chat Model
ChatModel model = OciGenAiChatModel.builder()
        .compartmentId(ociCompartmentId)
        // use SessionTokenAuthenticationDetailsProvider for token based auth
        // or change to ConfigFileAuthenticationDetailsProvider for config file based auth
        .authProvider(new SessionTokenAuthenticationDetailsProvider(configFile))
        .modelName(modelName)
        .temperature(0.7)
        .maxTokens(131072)
        .build();
```

이 chat model을 전문 에이전트나 supervisor에 넘기면 된다. 모든 에이전트가 같은 chat model을 쓸 필요는 없다. 어떤 에이전트는 OCI GenAI, 다른 에이전트는 또 다른 LLM 제공자, 세 번째 에이전트는 로컬 모델을 쓰는 식으로 섞을 수 있다.

로컬 모델은 Ollama chat model로 연결하며, Ollama는 기본 URL(`http://localhost:11434`)에서 실행된다. 발표자는 자기 머신에 Llama 3.2를 받아 두고 로컬에서 LLM 기능을 사용했다.

```java
import dev.langchain4j.model.chat.ChatModel;
import dev.langchain4j.model.ollama.OllamaChatModel;

String DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434";
String DEFAULT_MODEL_NAME = "llama3.2";

// Configure the Ollama Chat Model
ChatModel model = OllamaChatModel.builder()
        .baseUrl(baseUrl)
        .modelName(modelName)
        .temperature(0.7)
        .logRequests(true)
        .build();
```

CLI의 `config set provider <oci|ollama>` 명령이 이 둘 사이를 전환한다.

## 요약 [34:03]

슬라이드 요약은 네 줄이다. Java 프로세스 메모리, 증상(OutOfMemoryError, 메모리 사용 증가, 성능 저하), 진단 데이터(GC 로그, 힙 히스토그램, 힙 덤프, JFR, NMT, 코어 파일, OS 도구 출력), 그리고 JVM 트러블슈팅 에이전트 어시스턴트(GitHub 링크). Poonam은 프로젝트를 살펴보고 에이전트를 더 기여해 달라고 요청했다.

## Q&A [35:09]

- **Q. 데이터를 수집한 뒤에만 돌 수 있나, 실행 중인 애플리케이션을 주기적으로 샘플링하며 문제를 판단할 수도 있나?** — 현재는 데이터를 수집해 넘겨주는 방식이다. 애플리케이션에 연결해 주기적으로 진단 데이터를 수집하고 분석하도록 바꿀 수 있다.
- **Q. 로그 파일이 에이전트의 컨텍스트보다 크면 어떻게 하나?** — 지금은 컨텍스트 윈도가 매우 큰 모델을 쓴다. 그래도 넘치면 파일을 잘라 여러 번 나눠 넘긴다. 다른 방법으로는 청크별로 요약한 뒤 요약본을 다시 에이전트에 넘기거나, 데이터의 앞부분과 마지막 줄들만 잘라 넘기는 방법이 있다.
- **Q. 멀티 에이전트 대신 하나의 에이전트에 MCP로 도구를 노출해 동적으로 고르게 하는 구조는 검토했나?** — 전문 에이전트마다 역할과 목적을 정의하면 "나는 GC 로그 분석 전문가"처럼 지식과 범위가 좁혀진다. 범용 에이전트 하나는 다른 것과 혼동할 수 있어서 이 구조를 택했다.
- **Q. 멀티 에이전트가 효과적이지 않거나 환각이 늘어난다는 연구도 있는데 평가해 봤나?** — 실제로 겪은 문제가 있다. supervisor가 GC 로그나 hs_err 로그임을 알아채고도 엉뚱한 하위 에이전트를 부르거나, 하나를 부른 뒤 부르지 말아야 할 다른 에이전트를 또 부르는 경우가 있었다. 데이터 타입을 먼저 결정적으로 판별한 뒤 해당 에이전트를 호출하는 조건 분기를 두면 더 결정적으로 만들 수 있다. 또 supervisor는 데이터와 함께 모든 에이전트 정보를 넘기기 때문에 LLM 사용량과 컨텍스트 윈도 소모가 커진다.
- **Q. 프로파일링 도구들은 수십 GB(예: 60GB)짜리 대형 애플리케이션을 잘 지원하지 못하는데, 에이전트가 대안이 될 수 있나?** — 컨텍스트 윈도 한계 때문에 큰 크기는 여전히 문제다. 프로파일 데이터를 먼저 추출·요약한 뒤 LLM에 넘기는 것이 우회책이 될 수 있다.
- **Q. 파일 이름이나 스냅숏 이름이 에이전트의 판단에 영향을 주나?** — 여러 방법을 시도했다. 이름, 확장자, 파일 내용의 특정 키워드를 함께 보고 데이터 타입과 호출할 에이전트를 정하게 했는데, 될 때도 있고 헷갈릴 때도 있다.
- **Q. 프로덕션에 배포하면 분석 결과에 따라 조치까지 할 수 있나?** — 붙이는 도구에 달렸다. 권고에 따라 조치를 취하는 도구를 추가하면 가능하지만, 현재는 권고만 제공한다.
- **Q. 시스템 프롬프트와 사용자 프롬프트, 컨텍스트 문제는 어떻게 디버깅했나?** — 에이전트가 남기는 로그를 분석했다. 에이전트에 어떤 정보가 전달되고 무엇이 돌아오는지 볼 수 있고, supervisor의 경우 "이런 내용을 발견해서 이 에이전트를 호출하고, 이런 응답을 받아, 이제 다른 에이전트를 호출한다"는 흐름이 trace와 로그로 남는다. 에이전트는 자율적이지만 디버깅은 수동이다.
- **Q. 에이전트가 많은 데이터를 소비하는데, 무엇이 실행 가능한 정보인지는 어떤 기준으로 정하나?** — 시스템 프롬프트와 사용자 프롬프트로 조절한다. 간결하게 답하라고 하거나, 핵심 지표만 원하는지, 권고만 원하는지, 이슈도 원하는지 지정할 수 있다. 이 프로토타입은 출력을 문자열로 받지만, LangChain4j에서는 출력을 객체로 감쌀 수 있어서 예를 들어 analysis result 객체로 돌려받을 수 있다.

## 정리

- 메모리 문제는 OOM뿐 아니라 예상치 못한 메모리 증가와 성능 저하로도 나타난다. 원인은 주로 메모리 풀 설정 오류, 누수, 명시적 GC 호출, finalizer 남용이다.
- 진단 데이터마다 쓰임이 다르다. GC 로그는 사이징과 pause, 힙 덤프(MAT)는 참조 경로, 히스토그램은 빠른 증가 추세, JFR Old Object Sample은 할당 경로, NMT summary.diff는 JVM 내부 네이티브 할당, pmap diff와 코어 파일은 JVM 밖 네이티브 메모리를 본다.
- LangChain4j agentic 모듈만으로 `@Agent` + `@SystemMessage` + `@UserMessage` 인터페이스, 메모리(`MessageWindowChatMemory`), 도구(`@Tool`), `supervisorBuilder()`를 조합해 데이터 종류별 전문 에이전트와 supervisor를 Java로 만들 수 있다.
- 에이전트마다 다른 LLM을 붙일 수 있어서 원격(OCI GenAI)과 로컬(Ollama) 모델을 섞을 수 있다. 처리량 계산처럼 결정적인 부분은 도구로 빼는 것이 좋다.
- 실무에서는 supervisor의 라우팅 오류와 컨텍스트 윈도 한계가 걸림돌이다. 데이터 타입 판별과 라우팅은 결정적 코드로 처리하고, 큰 파일은 요약하거나 청크로 나눠 넘기는 방식이 현실적이다.
- 출력은 프롬프트로 형식을 지정하고, 필요하면 객체로 구조화해 후속 자동화(알림, 조치)로 이어 붙일 수 있다.
