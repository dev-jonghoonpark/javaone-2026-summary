---
index: 29
id: pq2ZO3tQXW8
title: "Java Memory Management Best Practices"
title_ko: "Java 메모리 관리 모범 사례"
speakers: ["Andrzej Grzesik (Datalinks)"]
type: talk
category: runtime
tags: ["Memory", "Heap Sizing", "Containers", "Heap Dump", "Compact Object Headers", "Native Memory", "GC Logging", "String Deduplication"]
tldr: "메모리 대역폭의 한계에서 출발해 JVM ergonomics와 컨테이너 환경의 힙·CPU 설정, 클라우드에서 힙 덤프를 뜰 때의 함정과 분석 도구, 힙 밖의 메모리 영역(metaspace, off-heap, 스레드 스택, code cache), GC 로그와 플래그, 그리고 문자열·래퍼 타입이라는 흔한 느림의 원인까지 Java 메모리 관리의 실전 체크리스트를 훑는다."
---

## 개요

발표자 Andrzej Grzesik("Axe"라고 불러 달라고 한다)은 AI 분야의 컨텍스트 문제를 다루는 스타트업 Datalinks의 공동 창업자다. Java Champion이자 Moscone 시절부터의 JavaOne Rockstar이고, Polish Java User Group과 GeeCON 컨퍼런스 등에 관여하며 런던에 산다. 발표 원제는 "Scooby RAM, where art thou?"로, 슬라이드가 필요하면 이메일로 요청하라고 했다.

문제의식은 세션 설명에 그대로 드러난다. Java 메모리 문제는 "마법"도 아니고 "GC 튜닝만이 살길"도 아니다. 이 발표는 한 주제를 깊게 파기보다 메모리와 관련해 잘못될 수 있는 것들을 넓게 훑는다. 메모리 대역폭이라는 하드웨어 한계에서 출발해 JVM 기본값과 컨테이너 환경의 힙·CPU 설정, 힙 덤프를 뜨고 분석하는 법, 힙 바깥의 메모리 영역들, GC 로그와 플래그, 마지막으로 애플리케이션을 느리게 만드는 흔한 원인(문자열, 래퍼 타입)을 차례로 다룬다.

결론은 단순하다. `-Xmx`를 명확한 값으로 정하고, 힙 바깥 메모리까지 계산에 넣어 컨테이너 한도를 잡고, 힙 분석 도구로 실제로 무엇이 메모리를 채우고 있는지 확인한 다음 워크로드별로 측정하라는 것이다.

## 바이트는 어디에 사는가: 메모리 대역폭의 한계 [01:04]

1바이트를 읽는 일은 생각보다 복잡하다. 메모리는 바이트 단위로 읽히지 않는다. CPU는 cache line 단위로 덩어리를 읽은 다음 마스킹해서 원하는 바이트만 꺼낸다. 슬라이드의 예시(AMD EPYC 7313)에서 cache line은 64바이트다. 발표자의 표현으로 "바이트는 사실상 환상"이다.

이것이 왜 중요한지 오래된 Intel Xeon 두 개의 사양을 비교해 보여준다. 일부러 오래된 Intel을 고른 이유는 뒤에 나온다.

| CPU | 출시 | 코어/스레드 | 메모리 | 최대 메모리 대역폭 | 코어당 대역폭 |
|---|---|---|---|---|---|
| Xeon E5-2690 v2 | Q3'13 | 10 / 20 | DDR3, 4채널 | 59.7 GB/s | 약 6 GB/s |
| Xeon E5-2697 v3 | Q3'14 | 14 / 28 | DDR4, 4채널 | 68 GB/s | 약 4.8 GB/s |

![Intel Xeon 두 세대의 코어 수와 메모리 대역폭 비교](../slides/29_pq2ZO3tQXW8/02m20s.jpg)

코어는 늘었는데 코어당 대역폭은 오히려 줄었다. 이후 세대를 봐도 비슷한 숫자가 이어진다. 이것이 processor-memory performance gap이다. 프로세서 성능은 최적화와 코어 추가로 연 60%씩 오르는 동안 DRAM은 연 7% 정도만 개선되어, 그 격차가 해마다 약 50%씩 벌어진다.

![Processor-Memory Performance Gap 그래프 (CPU 60%/년, DRAM 7%/년)](../slides/29_pq2ZO3tQXW8/03m20s.jpg)

업계는 새 DDR 세대(대역폭 증가, 전력 감소)와 메모리 채널 추가 같은 우회책으로 대응하고 있다. 그런데 Intel 문서 페이지는 이제 신형 CPU의 메모리 대역폭을 공개하지 않는다. 오래된 Intel을 예로 든 이유가 이것이다. 최근에는 DDR 가격까지 올랐다. 슬라이드의 DDR5-6000 2x32GB 평균 가격(파운드 기준, 최근 18개월) 그래프는 오랫동안 평평하다가 막바지에 가파르게 치솟는다. 128개 코어가 모두 100%로 돌고 있는 htop 화면은 코어가 아무리 많아도 메모리에서 데이터를 가져오는 속도는 그만큼 늘지 않는다는 점을 상기시킨다.

Java에는 GC가 있다. 슬라이드의 정의대로 GC는 힙 메모리를 살펴 사용 중인 객체와 아닌 객체를 구분하고 쓰이지 않는 객체를 지우는 자동화된 과정이다. 앞선 JavaOne 발표의 표현을 빌리면 "무한한 메모리라는 환상"을 준다. 덕분에 손으로 메모리를 관리할 필요가 없지만, 그 편리함 때문에 많은 사람이 기본값이 무엇인지 모른 채 쓴다.

## OutOfMemoryError와 JVM ergonomics [05:14]

가장 유명한 문제는 `java.lang.OutOfMemoryError: Java heap space`다. 힙에 공간이 부족하거나 누군가 너무 큰 것을 할당하려 했을 때 난다. 그리고 힙에는 크기 제한이 있다. 문제는 이 크기를 설정하지 않는 사람이 많다는 것이다. 그러면 JVM은 기본값으로 행복하게 돌아가는데, 정작 사용자는 그 기본값이 무엇인지 모른다.

JVM ergonomics는 사용 가능한 하드웨어에 따라 GC와 메모리 설정을 고르는 기능이다. JDK 25 문서 기준 기본 선택은 다음과 같다.

- server-class 머신이면 G1, 아니면 Serial Collector
- GC 스레드 최대 수는 힙 크기와 사용 가능한 CPU 자원으로 제한
- 초기 힙은 물리 메모리의 1/64
- 최대 힙은 물리 메모리의 1/4
- C1과 C2를 모두 쓰는 tiered compiler
- VM이 프로세서 2개 이상, 물리 메모리 1792MB 이상을 감지하면 server-class로 간주

![JDK 25 JVM ergonomics 기본값 문서](../slides/29_pq2ZO3tQXW8/06m20s.jpg)

이 기본값이 함정이다. 클라우드에서 X GB짜리 VM을 받아 Java 프로세스 하나만 띄우고 힙 크기를 설정하지 않으면 JVM은 그중 1/4만 쓴다. 나머지 3/4는 놀게 된다. 원하던 결과가 아닐 가능성이 높다.

## 컨테이너에서 "코어"란 무엇인가 [07:20]

HotSpot 소스(`src/hotspot/share/runtime/os.cpp`) 기준으로 JDK 11 이상은 RAM이 1792MB를 넘고 코어가 2개 이상이면 G1을 쓴다. 그런데 컨테이너에서 코어는 무엇인가. JVM은 `Runtime.availableProcessors()`, 그리고 cgroup의 `cpu-quota`, `cpu-period`, `cpu_share`로 판단한다. 0.001~1.0 코어(millicore)는 1 코어로 취급된다.

Kubernetes에서 millicore를 받는다면 계산은 쉽다. 1,000 millicore가 1코어이고, 2코어로 보일 만큼 받으면 2코어다. 하지만 이것이 물리 코어에 자연스럽게 대응된다고 생각하면 안 된다.

- 일부 클라우드는 기본적으로 물리 코어 1개당 vCPU 2개를 준다(GCP 문서 인용). 메모리는 기대한 대로 매핑되지만 코어는 그렇지 않을 수 있으니 플랫폼을 확인해야 한다.
- millicore는 CPU 시간에 대한 quota다. 단위 시간당 얼마의 CPU 시간을 쓸 수 있는지만 정할 뿐 어떻게 쓰는지는 정하지 않는다. 짧은 순간 물리 코어 8개를 쓸 수도, 전 구간 동안 1개를 쓸 수도 있다.
- Java 프로세스에는 JIT 컴파일러 스레드, GC 스레드, finalizer 등 지원 스레드가 많다. `jstack`으로 보면 꽤 많다. 이들을 애플리케이션 스레드와 구분해 관리하려면 손이 많이 간다. 결국 중요한 것은 애플리케이션 스레드가 실행될 수 있느냐다. 실행되지 못하면 애플리케이션은 죽은 것처럼 보인다.

컨테이너 지원 자체는 이제 해결된 문제다. 이번 컨퍼런스에서 Java 8을 쓴다는 사람은 만나지 못했다고 한다. 컨테이너 인식은 `-XX:+UseContainerSupport`(JDK 10부터, 8에서는 1.8u191부터)가 맡는다. 이 옵션은 기본 힙 크기와 JVM이 보는 CPU 수(곧 스레드 풀 크기)에 영향을 준다. 함께 쓸 수 있는 플래그는 `-XX:InitialRAMPercentage`, `-XX:MaxRAMPercentage`, `-XX:MinRAMPercentage`, `-XX:ActiveProcessorCount`인데, 슬라이드 각주대로 고정 오버헤드는 이 비율에 맞춰 늘어나지 않는다는 점에 주의해야 한다.

JVM이 무엇을 보고 있는지는 `-XshowSettings:system`(JDK 15부터, 8u372부터)으로 확인할 수 있고, cgroup v2도 인식한다.

```
java -XshowSettings:system

Operating System Metrics:
    Provider: cgroupv2
    Effective CPU Count: 3
    CPU Period: 100000us
    CPU Quota: 300000us
    CPU Shares: -1
    List of Processors: N/A
    List of Effective Processors, 12 total:
    0 1 2 3 4 5 6 7 8 9 10 11
    List of Memory Nodes: N/A
    List of Available Memory Nodes, 1 total:
    0
    Memory Limit: Unlimited
    Memory Soft Limit: 0.00K
    Memory & Swap Limit: Unlimited
```

컨테이너용 플래그로는 메모리를 백분율로 지정하는 `MaxRAMPercentage`와, JVM이 인식할 프로세서 수를 지정하는 `-XX:ActiveProcessorCount`가 있다. 프로세서 수가 중요한 이유는 스레드 풀 크기가 이 값을 입력으로 쓰기 때문이다. ForkJoinPool, virtual thread를 실행하는 풀, 그 밖의 풀들이 그렇고, 많은 개발자가 `Runtime.getRuntime().availableProcessors()`로 스레드 풀의 초기·목표 크기를 정한다.

```java
public class AvailableProcessors {
    public static void main(String[] args) {
        System.out.println(Runtime.getRuntime().availableProcessors());
    }
}
```

```
$ java pl.container.AvailableProcessors
12
$ java -XX:ActiveProcessorCount=48 AvailableProcessors
48
```

컨테이너에서도 마찬가지다. `--cpus 3`으로 띄우면 3이 나오고, 같은 조건에서 `-XX:ActiveProcessorCount=4`를 주면 플래그 값인 4가 우선한다.

```
$ docker run -v $PWD:/opt --cpus 3 -ti --rm openjdk:17 java -classpath "/opt" AvailableProcessors
3
$ docker run -v $PWD:/opt --cpus 3 -ti --rm openjdk:17 java -XX:ActiveProcessorCount=4 -classpath "/opt" AvailableProcessors
4
```

이렇게 JVM이 실제와 다른 코어 수를 믿게 만들 수 있다.

## 관찰 0: Xmx를 설정하라 [11:31]

첫 번째 권고는 "`-Xmx`(또는 `MaxRAMPercentage`)를 설정하라"다. 기본값은 원하는 값이 아닐 가능성이 높다. 발표자는 백분율 플래그보다 구체적인 `-Xmx` 값을 선호한다.

- 클라우드의 모든 인스턴스 크기와 머신 형태를 쓰지는 않을 것이다. 쓰는 형태가 몇 가지로 정해져 있으니 미리 계산해 정확한 값을 두면 무엇을 기대할지 안다.
- "가용 메모리의 60%"보다 "2,000MB를 쓸 수 있다"가 사람이 추론하기 훨씬 쉽다. 백분율이면 매번 계산해야 한다.
- 한도를 넘었을 때 넘은 값이 구체적인 숫자이니 계산하고 걱정할 일이 줄어든다.

여기에 몇 가지 관찰이 덧붙는다.

- **Java는 CPU 1개보다 많은 것을 좋아한다.** 지원 스레드 때문이다. 50 millicore(0.05 CPU)를 주면 주기적으로 도는 GC와 컴파일러 스레드가 그 적은 CPU를 놓고 애플리케이션과 경쟁한다. 작은 런타임 여러 개보다 큰 런타임 몇 개가 낫다.
- **Java는 넉넉한 RAM을 좋아한다.** 64MB짜리 프로세스가 필요하다면 Java도 돌긴 하겠지만 흥미로운 동작을 보게 된다. 그런 영역이라면 GraalVM을 검토한다. 반대로 요즘처럼 큰 VM을 받는다면 Java 프로세스에 메모리를 주면 행복하게 돈다. 발표자의 표현으로 "이미 돈을 낸 RAM을 안 쓴다고 주는 상은 없다". CPU를 사려면 RAM도 함께 사야 하는 것이 클라우드 요금 구조이기도 하다.

`-XX:+PrintFlagsFinal`도 반드시 알아야 할 플래그다. JVM이 사용하는 모든 플래그의 최종 값을 출력한다. "나는 이것과 저것만 설정했다"고 해도 플래그에는 의존 관계가 있고 서로 덮어쓰기도 하며 호환되지 않는 조합도 있다. 해석과 설정이 끝난 최종 집합을 이 옵션으로 확인할 수 있다.

## Xms = Xmx만으로는 부족하다 [14:38]

안정적인 힙 크기를 얻으려고 `-Xms`를 `-Xmx`와 같게 두는 사람이 많다. 직관은 맞지만 그것만으로는 부족하다. Linux는 게으르다. 프로세스가 실제로 페이지를 쓰려고 할 때 비로소 내준다. Java가 "2TB 줘도 될까?"라고 물으면 OS는 "물론, 필요할 때 줄게"라고 답하고, 실제로 쓰지 않으면 할당되지 않는다. 그 결과 문제가 뒤로 미뤄질 수 있다.

```
-Xmx == -Xms
-XX:+AlwaysPreTouch
-XX:-UseAdaptiveSizePolicy
```

`AlwaysPreTouch`는 시작 시 모든 페이지를 건드리므로 프로세스 시작이 조금 느려진다. adaptive size policy는 꺼야 한다. 켜져 있으면 기본값 `-XX:MinHeapFreeRatio=40`, `-XX:MaxHeapFreeRatio=70`(`src/hotspot/share/runtime/globals.hpp`)에 따라 Java가 예상치 못하게 메모리를 OS에 돌려주려 할 수 있다.

## 클라우드와 컨테이너가 만드는 새로운 문제 [15:41]

"알려진 문제도 쉽게 완전히 새로운 문제가 될 수 있다." Java에 클라우드와 클라우드 런타임이 더해지면 특히 그렇다.

- **이미지 베이스**: 발표자는 glibc 기반 이미지를 선호한다. glibc에서는 되는데 Alpine에서는 안 되는 것들을 겪었다. Alpine에서 못 할 일은 아니지만 몇 MB 아끼려고 시간을 쓰고 싶지 않다. 이상한 문제를 겪고 있거나 게을러질 핑계가 필요하다면 glibc로 충분하다.
- **OOMKilled**: 파드나 컨테이너 상태가 OOMKilled로 뜨는 경험을 많이들 했을 것이다. 컨테이너가 메모리 한도를 넘어 종료됐다는 뜻이고, 하이퍼바이저와 런타임과 그 안의 프로세스 사이의 계산이 맞지 않는다는 뜻이다. 구체적인 값을 선호하는 이유가 여기에 있다. 구체적인 `-Xmx`에 다른 값들을 더하는 계산이 훨씬 쉽다.

흔한 실수는 컨테이너 한도가 2GB인데 힙도 2GB로 잡고, 프로세스가 죽으면 놀라는 것이다. 놀랄 일이 아니다. Java 프로세스가 메모리를 쓰는 공간은 힙만이 아니다.

![Java 프로세스의 메모리 영역: Heap, GC Overhead, Metaspace, Off Heap, Code cache, Symbols, Thread stacks](../slides/29_pq2ZO3tQXW8/18m00s.jpg)

그림의 크기는 아무 의미가 없다. Symbols는 언급만 하고 넘어가며, 나머지 영역을 차례로 다룬다.

## 힙과 GC 오버헤드 [17:47]

객체가 사는 곳이 힙이다. 그런데 모든 힙에는 약간의 오버헤드가 있다. 발표자는 경험칙을 제시하지 않고 지난해 JavaOne 발표 슬라이드를 보여준다. 16GB 힙으로 SPECjbb 2015를 돌렸을 때 GC별·JDK별 최대 네이티브 메모리 오버헤드다.

![16GB 힙에서 GC·JDK 버전별 네이티브 메모리 오버헤드 (JavaOne 2025 슬라이드)](../slides/29_pq2ZO3tQXW8/18m25s.jpg)

Parallel과 G1은 JDK 8 → 17 → 24로 갈수록 오버헤드가 줄었고(G1은 약 1.3GB에서 0.5GB 아래로), ZGC는 JDK 24에서 오히려 늘었다. 오버헤드는 고정값이 아니고 GC 종류와 Java 버전에 따라 달라진다. 보통 업그레이드하면 오버헤드가 줄지만 항상 그런 것은 아니다.

## 힙 덤프 뜨기와 클라우드의 함정 [18:50]

힙에 문제가 있으면 힙 덤프를 뜬다. 방법은 여럿이다.

- `-XX:+HeapDumpOnOutOfMemoryError`: OOM이 나면 덤프를 뜨게 한다.
- 덤프를 gzip으로 압축하게 할 수 있다. 네트워크 스토리지 용량을 아낄 때 편하다.
- `jcmd`로 뜨는 것이 요즘 가장 흔한 방법이다.

노트북이나 VM에서는 잘 되지만 클라우드에서는 문제가 생긴다.

1. **덤프를 어디에 둘 것인가.** 컨테이너라면 덤프를 내보낼 volume이 필요하다. SRE나 운영팀과 미리 이야기해 설정을 바꿔야 한다.
2. **health check.** 일정 시간 안에 반복적으로 응답해야 하는 health check나 heartbeat가 있으면 힙 덤프가 이를 방해한다. 힙이 크면 덤프를 모아 쓰는 데 시간이 걸리고, 그동안 health check를 너무 많이 놓치면 프로세스가 kill된다. 덤프도 못 건지는 셈이다. 해당 인스턴스를 health check 그룹에서 빼거나 health 관리 설정을 조정해야 한다.
3. **개인정보.** 비밀번호까지는 아니어도 개인정보가 힙에 돌아다닐 수 있다. 메모리 문제를 디버깅하려고 이를 들여다보는 것은 바람직하지 않다.

개인정보 문제에는 도구가 있다. 하나는 PayPal의 `heap-dump-tool`로, 실행 데이터와 메타데이터(클래스 구조)는 그대로 두고 동적 데이터(실제 값)를 0으로 덮어쓴 sanitized 힙 덤프를 만든다. 메모리 구조는 분석할 수 있으면서 이름·주소 같은 값은 보이지 않는다. 감사 담당자도 더 행복해진다.

![원본 힙 덤프와 동적 데이터를 마스킹한 sanitized 힙 덤프 비교 (PayPal heap-dump-tool)](../slides/29_pq2ZO3tQXW8/21m30s.jpg)

다른 하나는 최근 알게 된 개인 프로젝트 `hprof-redact`(parttimenerd)다. CLI 도구라는 점이 마음에 든다고 한다. CLI 도구는 에이전트에 skill로 노출해 AI가 힙 분석을 돕게 하거나 작업을 자동화하기 쉽다.

```
java -jar hprof-redact.jar input.hprof output.hprof
# 또는 JBang
jbang hprof-redact@parttimenerd/hprof-redact
```

## 힙 덤프와 대화하는 법: 분석 도구 [21:58]

분석 도구는 많다. JProfiler, YourKit, jfluid(NetBeans / VisualVM), Eclipse MAT, JDK Mission Control, IntelliJ IDEA, JOL, Microsoft GC Toolkit 등이다. 처음이라면 무료 오픈소스인 Eclipse Memory Analyzer를 출발점으로 추천한다. 도구를 여럿 언급하는 데는 이유가 있다.

- `-Xmx16G`로 뜬 `.hprof` 파일은 16GB보다 클 수 있다. 덤프가 의미를 가지려면 다른 영역의 정보도 담겨야 하기 때문이다.
- 분석 도구 자체의 힙도 그에 맞게 늘려야 한다.
- 어떤 도구는 어떤 힙에서 가끔 실패한다. 한 도구가 늘 된다고 기대하지 말고 여러 개를 써 보고 맞는 것을 고른다. 어떤 문제는 특정 도구로 풀기가 더 쉽다.
- 큰 덤프를 여는 데 몇 분, 아주 크면 몇 시간이 걸릴 수 있다.

Eclipse MAT로 덤프를 열면 개요 화면에서 크기, 클래스 수, 객체 수와 retained size 기준 큰 객체 파이 차트를 보여준다. 주요 기능은 다음과 같다.

- **Histogram**: 클래스별 인스턴스 수
- **Dominator Tree**: 가장 큰 객체와 그것이 살려 두고 있는 것
- **Top Consumers**: 클래스·패키지별로 묶은 가장 비싼 객체
- **Duplicate Classes**: 여러 클래스 로더에 중복 로드된 클래스
- **Leak Suspects**: 누수 의심과 시스템 개요
- **Top Components**: 전체 힙의 1% 이상을 차지하는 컴포넌트

![Eclipse MAT의 dominator tree. java.lang.Thread가 2,466만 개의 String을 붙잡고 힙의 99.58%를 차지](../slides/29_pq2ZO3tQXW8/24m25s.jpg)

어느 도구를 써도 보이는 것은 비슷하다. 위 화면에서는 `java.lang.Thread` 아래 `java.lang.String` 24,663,226개가 retained heap 1.3GB, 전체의 99.58%를 차지한다.

CLI 도구로는 Java Object Layout(JOL)이 있다. CLI라서 AI 도구에 연결하기 쉽고, 클라우드에서 크래시가 났을 때 미리 전처리를 돌려 분석을 빠르게 할 수도 있다.

```
java -jar jol-cli-latest.jar heapdump-strings

=== Duplicate Strings
  DUPS: Number of duplicated String instances
  SIZE (V): Savings due to String.value dedup (automatic by GC)
  SIZE (S+V): Savings due to entire String dedup (manual)

      DUPS     SIZE (V)   SIZE (S+V)   VALUE
   315,107   10,083,424   17,645,992   scala-tests
   315,108    7,562,592   15,125,184   prod
   315,105    7,562,520   15,125,040   articles
   212,144    5,091,456   10,182,912   0
   165,206    3,964,944    7,929,888   false
    ...
```

중복 문자열 수, 같은 결과, 같은 문제다. 이 외에도 흔히 보는 보고서는 길이 0 배열, 중복 객체, 중복 문자열, 누수 가능성, 비효율적인 primitive 타입 사용, HashMap hashCode 분포 등이다. VisualVM 계열 도구의 Inspections 화면에서는 이런 항목(Memory waste, Possible leaks, Serialization problems, Inefficient primitive data type usage, Hash map hash code distribution 등)을 골라 실행하고, 결과에서 GC root까지의 경로를 계산할 수 있다.

![힙 분석 도구의 Inspections 화면. 중복 문자열 검사 후 GC root 경로 계산](../slides/29_pq2ZO3tQXW8/25m10s.jpg)

JOL이 제공하는 모드는 다음과 같다.

```
$ java -jar jol-cli.jar -h
Usage: jol-cli.jar <mode> [optional arguments]*

Available operations:
          externals: Show object externals: objects reachable from a given instance
          footprint: Show the footprint of all objects reachable from a sample instance
     heapdump-boxes: Read a heap dump and look for duplicate primitive boxes
heapdump-duplicates: Read a heap dump and look for probable duplicates
 heapdump-estimates: Read a heap dump and estimate footprint in different VM modes
     heapdump-stats: Read a heap dump and print simple statistics
   heapdump-strings: Read a heap dump and look for duplicate Strings
          internals: Show object internals: field layout, default contents, object header
internals-estimates: Same as 'internals', but simulate class layout in different VM modes
```

`heapdump-stats`는 클래스 히스토그램을 보여준다. 예시에서는 `byte[326768429]` 하나가 약 327MB, `java.lang.String` 780만 개가 187MB, `scala.collection.immutable.BitmapIndexedMapNode` 340만 개가 136MB를 차지했다.

## 퀴즈: 누수가 보이는가 [25:50]

평범한 Java 코드베이스라면 여기까지로 충분하다. 하지만 때로는 이런 문제가 생긴다. 문자열이 엄청나게 많고, 그것을 만드는 코드는 다음과 같다.

```cpp
void Api::configureEventsRecording(bool enabled, const char path[], const char p_start[], const char p_end[]) {
    auto jPath = env->NewStringUTF(path);
    auto start = env->NewStringUTF(p_start);
    auto end = env->NewStringUTF(p_end);

    env->CallStaticVoidMethod(cls, java_configure_eventRecording, enabled, jPath, start, end);
}
```

JVM과 상호작용하는 네이티브 쪽이 해제를 잊었다. JNI로 만든 문자열의 참조가 풀리지 않아 이 객체들은 영원히 남고, 결국 메모리가 바닥난다. MAT 화면에서 GC root가 "System Class, JNI Global"로 표시된 것이 단서다. 발표자가 겪은 가장 의외의 메모리 문제 중 하나였고, 이런 경우는 힙만 봐서는 출처를 찾기 어려워 코드와 상관 분석을 해야 한다.

## Compact Object Headers [26:15]

최근 JDK, 정확히는 24와 25에서 매우 반가운 기능이 들어왔다. 힙의 모든 객체에는 헤더가 있다. 클래스 포인터와 플래그 등을 담는 일종의 관료적 비용으로, 객체마다 고정으로 치르는 값이다. Compact object headers는 이 크기를 줄인다.

```
# JEP 450 (JDK 24)
-XX:+UnlockExperimentalVMOptions
-XX:+UseCompactObjectHeaders

# JEP 519 (JDK 25+)
-XX:+UseCompactObjectHeaders
```

얼마나 이득일지는 관점에 따라 다르지만 전체적으로 이득이 크다. 메모리 크기 외에 가장 제한된 자원이 메모리 대역폭이라는 점을 떠올리면, 옮겨야 할 메모리가 줄어드는 것은 언제나 이득이다. 주의할 점은 기본으로 켜져 있지 않아 최신 JDK에서 직접 켜야 한다는 것이다. 발표자는 프로덕션에서 쓰고 있고, 한 자릿수 퍼센트지만 성능이 좋아지는 것을 확인했다.

청중이 단점을 묻자 "찾지 못했다"고 답했다. 기본값이 되었으면 좋겠지만 언제 될지는 JDK 팀에 물어야 한다고 했다.

## Metaspace와 Off-heap [28:50]

**Metaspace**는 클래스가 사는 곳이다. OOMKilled를 당했다면 metaspace가 원인일 수 있다. 기본값이 무제한이기 때문이다(`-XX:MaxMetaspaceSize=[max_uintx]`). 값을 지정해 두길 권한다. 넘으면 강한 신호를 받고, 그때 값을 올리면 된다. 무엇으로 돌고 있는지 알고, 폭주하지 않거나 폭주하면 크래시로 드러난다.

**Off-heap**은 GC 대상이 아닌 메모리다. 이번 컨퍼런스에도 off-heap 애호가가 꽤 있다. 대표적인 것이 direct byte buffer다. 한도가 있다는 점은 좋은데, 그 한도가 기본적으로 `-Xmx`와 같다. 그것을 기대했는지는 사람마다 다르겠지만, direct byte buffer 한도는 `-XX:MaxDirectMemorySize`로 따로 지정할 수 있다. 현재 사용량은 `BufferPoolMXBean`으로 볼 수 있다. 슬라이드의 MBeans 브라우저 화면에서는 `java.nio:type=BufferPool,name=direct`의 Count 517, MemoryUsed와 TotalCapacity가 약 508MB(508,238,197 / 508,238,196바이트)로 나타난다.

어떻게 추적할까.

- **Native Memory Tracking(NMT)**: `-XX:NativeMemoryTracking=[summary | details]`로 켠다. JVM 안의 할당을 추적하는 훌륭한 기능이지만, JVM 코드의 할당만 추적한다. JNI나 네이티브 라이브러리를 쓰면 놓친다. 약간의 성능 비용도 든다.
- **async-profiler**(github.com/async-profiler/async-profiler): 오픈소스이고 무료이며 JVM, JDK, 서드파티 JNI 할당까지 모두 기록한다. 가장 추천하는 방법이다.
- **커스텀 할당자**: jemalloc 같은 할당자를 쓰고 프로파일 로그를 남기게 하면 네이티브 메모리 문제를 찾을 수 있다. 슬라이드의 설정 예는 다음과 같다.

```
export \
MALLOC_CONF=prof:true,lg_prof_interval:15,prof_prefix:jeprof.out
export \
LD_PRELOAD=${JEMALLOC_PATH}/lib/libjemalloc.so.2
```

네이티브 메모리와 관련해 `-XX:TrimNativeHeapInterval=[millis]`도 있다. JVM이 몇 밀리초마다 네이티브 힙 trim을 시도할지 정한다. 값이 작을수록 오버헤드를 대가로 메모리를 더 적극적으로 회수하고, 기본값 0은 trim을 끈다. trim은 전용 스레드에서 수행된다. 단 Linux의 GNU C 라이브러리(glibc)에서만 지원된다. 발표자가 Alpine보다 glibc를 선호하는 이유 중 하나다. 수동으로 trim하고 싶으면 `jcmd` 옵션으로도 할 수 있다.

## 스레드 스택과 Code cache [31:27]

**스레드 스택**: 네이티브 스레드마다 스택이 필요하다. "스레드가 X개이니 스레드당 2MB로 계산한다"는 사람이 있는데 문제가 있다. 스택 크기는 설정할 수 있고, Linux는 여기서도 게으르다. 스택이 실제로 그만큼 깊어져야 메모리를 쓴다. 그러니 계산보다 적게 쓸 수 있다. 반대로 스택이 매우 깊은 프레임워크(일부는 확실히 그렇다)는 더 많이 쓴다. Loom의 virtual thread는 이렇게 나타나지 않는다. 상태를 힙에 저장하고, 실행될 때 쓰는 carrier thread가 네이티브 스레드다.

**Code cache**: JIT 컴파일러가 결과물을 저장하는 공간이다. `-XX:+PrintCodeCache`를 주면 프로세스 종료 시 code cache 사용량을 출력하고, 주기적으로 내보내게 할 수도 있다. 초기값은 `InitialCodeCacheSize`, 상한은 `ReservedCodeCacheSize`로 정하며, 슬라이드 기준 JDK 26의 기본값은 각각 160KB와 32MB다(`src/hotspot/share/compiler/compilerDefinitions.cpp`). 코드베이스가 크고 라이브러리를 많이 로드하며 프로세스가 아주 오래 돈다면 32MB는 부족할 수 있으니 통계를 확인하라. code cache 사용량은 JVM 버전에 따라서도 달라진다. JDK 25에는 code cache 관련 버그가 있었고 25.0.2에서 수정되었다. 25를 쓴다면 업그레이드하고, 26은 아마 문제가 없을 것이다.

## GC overhead limit과 GC 로그 [33:31]

크기 다음은 처리량이다. 애플리케이션 처리량은 GC 등이 아닌 애플리케이션 코드를 실행하는 데 쓴 시간이다. 슬라이드의 예시 그래프에서는 GC CPU 시간(GC Execution과 G1 Young Generation)이 대체로 약 0.5~1.5% 사이를 오간다. 여기서 "또 하나의 고전" 에러가 나온다.

```
java.lang.OutOfMemoryError: GC overhead limit exceeded
```

GC가 애플리케이션 시간 대비 너무 많은 시간을 썼다는 뜻이다. 함정은 기본 한도가 98이라는 것이다.

```
$ java -XX:+PrintFlagsFinal | grep GCTimeLimit
 uintx GCTimeLimit                          = 98          {product}
```

GC가 98%를 넘게 돌아 애플리케이션이 2%만 실행될 때가 되어서야 이 에러가 난다. 애플리케이션 생존성이 중요하다면 더 일찍 실패하도록 조정하는 편이 낫다. 반대로 벽시계 시간이 상관없고 끝나기만 하면 되는 장시간 배치라면 `-XX:-UseGCOverheadLimit`(기본값 true)으로 이 검사를 끌 수도 있다.

그 밖의 권고는 다음과 같다.

- **프로덕션에서 GC 로깅을 켠다.** JDK 8의 옵션은 더 이상 소개하지 않는다.
- **`-XX:+DisableExplicitGC`**: 코드베이스에 `System.gc()`를 넣는 사람이 있다면 그 호출을 무력화한다. GC를 앞서려는 시도 중 일부는 타당하고 일부는 아니니 판단은 각자의 몫이다.
- **어떤 플래그를 쓸지**는 Monica Beckwith의 책 『JVM Performance Engineering: Inside OpenJDK and the HotSpot Java Virtual Machine』을 최고의 레퍼런스 중 하나로 추천했다.
- **GC 로그를 느린 디바이스에 쓰지 않는다.** 아주 불쾌한 일을 여러 번 겪었다. 쓰기 권한이 없는 경로나 IOPS 한도를 넘는 디스크에 GC 로그를 쓰면 예상치 못한 일이 생기고 크래시까지 날 수 있다.

GC 로그는 직접 읽지 말라. "인생은 짧다." 분석기는 많고, 무료도 유료도 있다.

- gceasy.io
- HPJMeter
- Apple GCGC (github.com/apple/GCGC)
- GCViewer (github.com/chewiebug/GCViewer)
- Microsoft GCToolkit (github.com/microsoft/gctoolkit)
- 벤더별 도구 등

어느 것을 써도 GC가 어떻게 동작하는지, 도움이 필요한지 비슷하게 보여준다.

## 플래그 레퍼런스 찾기 [37:42]

GC 플래그를 만지기 시작하면 흥미로운 플래그의 세계에 들어선다. 플래그는 릴리스마다 바뀐다. 전체 목록을 찾는 방법은 JDK 소스, 모든 플래그를 외우는 동료(있다면), 그리고 Chris Newland의 VM Options Explorer(chriswhocodes.com)다. 발표자가 자주 쓰는 레퍼런스로, OpenJDK HotSpot과 Corretto, Zulu, Liberica, Temurin, GraalVM, OpenJ9 등 배포판별·버전별로 플래그의 설명, 기본값, 적용 버전을 찾을 수 있다.

예를 들어 "OnOutOfMemoryError"를 검색하면 `CrashOnOutOfMemoryError`, `ExitOnOutOfMemoryError`, `HeapDumpOnOutOfMemoryError`, `HeapDumpPath`, `OnOutOfMemoryError`, `ZStallOnOutOfMemory`가 나온다. `OnOutOfMemoryError`에 스크립트 경로를 주면 OOM이 났을 때 원하는 작업을 실행할 수 있다.

```
java -XX:OnOutOfMemoryError=/path/to/script.sh
```

## 애플리케이션이 느린 이유 1: 문자열 [38:47]

플래그를 정리했고, 더 이상 OOMKilled도 나지 않고, 모두 행복하다. 그런데 애플리케이션은 왜 느릴까. 힙에서 자주 원인이 되는 두 가지가 있다.

첫째는 엄청난 양의 문자열이다. JSON 때문일 수도, LLM 때문일 수도 있다. Java에는 `-XX:+UseStringDeduplication`이 있어 GC가 문자열 중복 제거를 도울 수 있다. LLM에 물으면 완전히 정확하지 않은 답을 주기도 하는데, 충분히 최신 버전이라면 모든 GC가 이 기능을 지원한다. 슬라이드 기준 지원 시작 버전은 G1(8u20), Shenandoah(17), ZGC·ParallelGC·SerialGC(18)다.

만능은 아니다. 발표자는 이 옵션이 훌륭해서 반드시 켜야 하는 애플리케이션도, 지연만 늘리고 GC 일만 늘리고 효과는 없는 경우도 모두 봤다. 이유는 동작 방식에 있다.

- 문자열의 내부 배열만 중복 제거한다. GC가 비교를 해서 같은 문자열임을 확인해야 한다.
- `-XX:StringDeduplicationAgeThreshold`(기본 3, 단위는 GC epoch)를 넘긴 객체만 대상이다.
- 내부 배열이 같아도 String 객체 자체는 여전히 많고 헤더 비용은 그대로 치른다.

이런 상황이라면 해법은 다르다. 문자열을 pooling해서 개수 자체를 줄이는 것이다. 어떤 문자열을 줄여야 하는지는 앞서 본 대로 어느 힙 분석기로든 알 수 있다. JOL의 `heapdump-strings` 출력처럼 어떤 문자열이 얼마나 자주 나오는지 보고, 왜 그렇게 많은지, 줄일 수 있는지, 줄여야 하는지를 판단한다. 애플리케이션마다 다르지만 좋은 결과를 얻을 수 있다. 다만 특정 코드 경로에 들어올 때마다 문자열을 새로 할당하는 구조라면 할당 자체가 처리량을 쓰므로 pooling해도 얻는 것이 없다.

## 애플리케이션이 느린 이유 2: 래퍼 타입 [41:57]

둘째는 래퍼 타입이다. `Double`, `Long`, `Float`처럼 primitive를 감싼 객체, 특히 컬렉션 안의 래퍼다. 힙에 `Long`이나 `Double` 객체가 잔뜩 있다면 느림의 원인일 수 있다. "ArrayList<Long>을 쓰고 있는가?"

샘플 워크로드에서 `ArrayList<Long>`을 특화 컬렉션으로 바꾸자 할당이 시간 구간당 수백 MB 줄었다. 처음에 본 메모리 처리량 수치에 비하면 많지 않다. 하지만 간접 참조가 줄어 실행 시간에는 큰 차이가 날 수 있다. 객체 헤더를 거쳐 값으로 점프할 필요 없이 primitive를 직접 쓰기 때문이다.

![long 집약 프로그램의 실행 시간 비교: ArrayList<Long> vs LongArrayList](../slides/29_pq2ZO3tQXW8/42m35s.jpg)

| 입력 크기 | ArrayList<Long> (초) | LongArrayList (초) |
|---|---|---|
| 5 | 46 | 31 |
| 8 | 85 | 61 |
| 10 | 121 | 89 |
| 15 | 245 | 166 |
| 20 | 769 | 513 |

반대로 아무 영향이 없을 수도 있다. 워크로드에 따라 다르니 테스트해야 한다. primitive가 많은 컬렉션을 쓴다면 특화 컬렉션을 추천하며, 로고가 예쁜 Eclipse Collections를 예로 들었다. 다른 선택지도 있고 어느 것이 최선인지는 워크로드에 달렸다. 코딩을 좋아하면 직접 만들어도 된다. 래퍼 타입을 피하니 큰 향상을 얻을 수 있지만 보장은 없다.

## Epsilon GC면 더 빠를까 [43:05]

어떤 사람은 2TB 메모리를 받아 Epsilon GC(GC를 해야 할 때 아무것도 하지 않는 GC)를 돌리면 모든 것이 빨라지지 않겠냐고 한다. Gunnar Morling의 1BRC(One Billion Row Challenge) 저장소를 "epsilongc"로 검색한 화면을 보여준다. 한 참가자의 스크립트에는 ZGC 설정 옆에 Epsilon GC 테스트가 주석 처리되어 있고, "heap space가 소진되어 지금은 동작하지 않는다"는 메모가 붙어 있다.

```bash
# ZGC test - Time (measured by evaluate2.sh): 00:22.813
JAVA_OPTS="--enable-preview -XX:+UseZGC -XX:+UseTransparentHugePages"

# EpsilonGC test - for now doesnt work because heap space gets exhausted
#JAVA_OPTS="--enable-preview -XX:+UnlockExperimentalVMOptions -XX:+UseEpsilonGC -XX:+AlwaysPreTouch"
```

Epsilon GC가 실제로 유용한 경우도 있다. 하지만 항상 더 빠른가 하면 경우에 따라 다르다. 이것이 Java의 자동 메모리 회수가 얼마나 유용한지 보여준다. GC가 쓰레기를 치우므로 힙이 아주 클 때 순회할 메모리가 줄어든다. 쓰레기와 유용한 객체가 번갈아 놓인 힙에서는 훨씬 넓은 공간을 지나가야 한다.

## Q&A [44:30]

**Q. `ActiveProcessorCount`를 굳이 설정해야 하는가? 이점이 있는가?**
기본값은 주어진 자원을 보고 정해진다. 기본값이 마음에 들지 않거나, 너무 크거나, 워크로드를 위해 풀을 더 키우고 싶어서 모든 스레드 풀을 특정 크기로 맞추고 싶다면 덮어쓰는 것이 좋다. 플래그로 넘긴 값은 실제로 반영되며, 어느 쪽이 우선하는지는 슬라이드의 예시(`ActiveProcessorCount=48` → 48 출력)에서 볼 수 있다. 길어질 수 있는 주제라 나머지는 밖에서 이야기하자고 했다.

**Q. 메모리 문제의 가장 흔한 원인은?**
경험상 대부분 문자열이다. 특히 문자열을 변형하면 그 배열들이 모두 메모리에 남아 고갈과 과도한 메모리 압박으로 이어진다. JSON 처리도 결국 문자열이다. 물론 무엇이든 원인이 될 수 있다. 색깔 사각형들로 보여주고 싶었던 것은 메모리 문제가 단순하면서도 살펴볼 지점이 아주 많은 표면이라는 점이다. 네이티브 메모리도 자주 놀라게 한다. 예를 들어 Netty를 쓰면 byte buffer로 네이티브 메모리를 쓰는데, 이를 잊고 힙을 컨테이너 전체 크기로 잡으면 메모리가 부족해진다.

## 정리

- `-Xmx`는 반드시 구체적인 값으로 설정한다. 기본값(물리 메모리의 1/4)은 원하는 값이 아닐 가능성이 높고, 백분율보다 정확한 숫자가 계산과 추론에 유리하다. 실제 적용된 값은 `-XX:+PrintFlagsFinal`과 `-XshowSettings:system`으로 확인한다.
- 컨테이너 메모리 한도는 힙 + GC 오버헤드 + metaspace + off-heap(direct buffer, Netty 등) + 스레드 스택 + code cache를 더해 잡는다. metaspace와 direct buffer에는 명시적 상한을 두고, 네이티브 메모리는 NMT의 한계를 알고 async-profiler로 보완한다.
- Java에는 CPU 1개 이상과 넉넉한 RAM을 준다. 작은 런타임 여럿보다 큰 런타임 몇 개가 낫고, 아주 작은 메모리가 필요하면 GraalVM을 검토한다.
- 클라우드 힙 덤프는 저장 volume, health check 예외 처리, 개인정보 마스킹(heap-dump-tool, hprof-redact)을 미리 준비한다. 분석 도구는 여러 개를 써 보고, CLI 도구는 AI 에이전트와 자동화에 연결하기 좋다.
- JDK 24/25 이상이라면 `-XX:+UseCompactObjectHeaders`를 시험해 볼 만하다. 발표자는 프로덕션에서 한 자릿수 퍼센트 향상을 얻었고 단점은 찾지 못했다.
- 느림의 흔한 원인은 문자열과 래퍼 타입이다. String deduplication은 측정 후 판단하고, 필요하면 pooling으로 개수를 줄이며, primitive 컬렉션은 특화 컬렉션으로 바꾼 뒤 워크로드별로 측정한다.
