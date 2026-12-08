---
index: 29
id: pq2ZO3tQXW8
title: "Java Memory Management Best Practices"
title_ko: "Java 메모리 관리 모범 사례"
speakers: ["Andrzej Grzesik (Datalinks)"]
type: talk
category: runtime
tags: ["Memory", "Heap Sizing", "Containers", "Heap Dump", "Compact Object Headers", "Native Memory", "GC Logging", "String Deduplication"]
tldr: "메모리 대역폭의 한계에서 출발해 컨테이너 환경의 힙·CPU 설정, 힙 덤프 분석 시 주의점, heap 외 메모리 영역(metaspace, direct buffer, 스레드 스택, code cache), GC 로그와 주요 플래그, 문자열과 래퍼 타입 최적화까지 Java 메모리 관리의 실전 체크리스트를 훑는다."
---

## 한눈에 보기
Datalinks 공동 창업자이자 Java Champion인 Andrzej Grzesik("Axe")은 Java 메모리 문제가 마법이 아니며 GC 튜닝만이 답도 아니라고 말한다. 발표는 CPU 성능이 메모리 대역폭보다 훨씬 빠르게 늘어나는 processor-memory performance gap에서 시작해, JVM 기본값과 컨테이너 환경에서의 힙·CPU 설정, 클라우드에서 힙 덤프를 뜰 때의 함정, 힙 외 메모리 영역들, GC 로그와 플래그, 그리고 애플리케이션이 느린 흔한 원인(문자열, 래퍼 타입)까지 넓게 다룬다. 깊이보다는 폭을 택한 발표로, 무엇이 잘못될 수 있는지와 어디를 봐야 하는지를 정리한 체크리스트에 가깝다. 핵심 권고는 `-Xmx`를 명확한 값으로 설정하고, 힙 외 메모리까지 계산에 넣으라는 것이다.

## 주요 내용
### 메모리 대역폭이라는 한계 [01:04]
- 1바이트를 읽어도 실제로는 cache line 단위로 읽고 마스킹한다. 바이트 단위 접근은 환상이다
- 오래된 Intel CPU 예시: 총 대역폭을 코어 수로 나누면 코어당 대역폭은 세대가 바뀌어도 거의 늘지 않았다
- 새 DDR 세대와 채널 증가로 보완하고 있지만, Intel 문서는 최신 CPU의 메모리 대역폭을 더 이상 공개하지 않는다. 최근에는 DDR 가격도 올랐다
- GC는 "무한한 메모리의 환상"을 주는 훌륭한 기능이지만, 그 덕에 기본값을 모른 채 쓰는 경우가 많다

### JVM 기본값과 컨테이너 환경 설정 [05:14]
- 프로세서 2개 이상, 메모리 1792MB 초과면 server급으로 보고 최대 힙은 물리 메모리의 1/4. 혼자 도는 VM이면 나머지 3/4가 놀게 된다
- Kubernetes millicore는 CPU 시간 quota일 뿐이며, 클라우드에 따라 vCPU 2개가 물리 코어 1개일 수 있다(GCP 문서). JIT, GC, finalizer 등 지원 스레드도 CPU를 놓고 경쟁한다
- `-XX:ActiveProcessorCount`로 JVM이 보는 CPU 수를 지정할 수 있다. ForkJoinPool, virtual thread 스케줄러, `availableProcessors()` 기반 스레드 풀 크기가 이 값을 따른다
- 백분율 플래그(`MaxRAMPercentage`)보다 구체적인 `-Xmx` 값을 선호. 사용하는 머신 형태가 한정되어 있으니 계산해 두면 사람이 이해하기 쉽다
- 권고: `-Xmx`를 꼭 설정하고, CPU는 1개 이상 넉넉히(50 millicore는 곤란), RAM도 충분히 준다. 64MB 수준이 필요하면 GraalVM 검토. "이미 돈을 낸 RAM을 안 쓴다고 상은 없다"
- `-XX:+PrintFlagsFinal`로 의존성과 덮어쓰기가 반영된 최종 플래그 확인
- `Xms=Xmx`만으로는 부족하다. Linux가 페이지를 지연 할당하므로 `-XX:+AlwaysPreTouch`와 `-XX:-UseAdaptiveSizePolicy`도 필요하다(시작은 조금 느려짐)
- 이미지는 Alpine보다 glibc 기반을 선호. 2GB 컨테이너에 힙 2GB를 주면 OOMKilled가 나는 것은 당연하다

### 힙 덤프와 분석 [17:47]
- 힙 자체에도 GC와 JDK 버전에 따라 달라지는 오버헤드가 있다
- `-XX:+HeapDumpOnOutOfMemoryError`, gzip 압축 옵션, `jcmd`로 덤프 수집
- 클라우드 함정: 컨테이너에 덤프를 쓸 volume이 필요하고, 큰 힙의 덤프는 오래 걸려 health check 실패로 kill될 수 있으며, 개인정보가 들어 있다. PayPal 등의 마스킹 도구 활용
- 분석 도구: Eclipse MAT(입문용 추천), IntelliJ, 프로파일러, VisualVM, CLI 도구. 도구마다 실패하는 덤프가 있으니 여러 개를 써 보고, 큰 덤프는 분석기 힙도 늘려야 하며 로딩에 몇 시간이 걸릴 수 있다
- CLI 도구(Java Object Layout 등)는 에이전트 skill로 연결해 AI 분석이나 전처리를 자동화하기 좋다
- 보고서: histogram, dominator tree, 중복 문자열, 길이 0 배열, 누수 의심, 비효율적 primitive 사용, HashMap hashCode 분포
- 사례: 대량의 문자열이 남아 있었는데 원인은 JVM과 연동하는 네이티브 코드가 해제를 빠뜨린 것. 코드와 상관 분석이 필요했다

### Compact Object Headers와 힙 외 메모리 [26:15]
- JDK 24/25의 compact object headers로 객체당 헤더 크기가 줄어 메모리 대역폭에도 이득. 기본값이 아니므로 직접 켜야 한다. 프로덕션에서 사용 중이며 한 자릿수 퍼센트의 성능 향상을 봤고 단점은 찾지 못했다
- Metaspace는 기본 무제한이라 OOMKilled 원인이 될 수 있다. 값을 지정해 넘으면 명확한 신호를 받도록 권장
- Direct byte buffer 한도는 기본적으로 `-Xmx`와 같다. 별도로 지정 가능
- NMT는 JVM 코드의 할당만 추적하고 JNI·네이티브 라이브러리는 놓치며 약간의 비용이 든다. async-profiler나 jemalloc 로그로 보완
- `-XX:TrimNativeHeapInterval`(Linux glibc 전용)과 jcmd로 native heap trim 가능
- 스레드 스택은 Linux가 지연 할당하므로 "스레드당 2MB" 계산은 부정확하다. 깊은 스택 프레임워크는 더 쓴다. virtual thread는 상태를 힙에 저장
- Code cache: 기본 초기/최대값이 작아 큰 코드베이스와 장기 실행 프로세스에서는 부족할 수 있으니 통계를 확인. JDK 25의 code cache 버그는 25.0.2에서 수정되었으니 업그레이드 권장

### GC 로그와 플래그 [33:31]
- `GC overhead limit exceeded`는 GC가 98% 넘게 시간을 쓸 때에야 발생한다. 생존성이 중요하면 기준을 낮추고, 시간 무관한 배치라면 끌 수도 있다
- 프로덕션에서 GC 로깅을 켜 둘 것. `-XX:+DisableExplicitGC`로 `System.gc()` 무력화
- GC 로그를 느린 디바이스나 권한 없는 경로, IOPS 한도에 걸린 디스크에 쓰면 크래시까지 날 수 있다
- 로그는 직접 읽지 말고 분석기 사용(GCeasy, Apple GCGC, GCViewer, Microsoft GCToolkit)
- 플래그는 릴리스마다 바뀐다. JDK 소스나 Chris Newland의 VM options 레퍼런스 사이트 참조. `-XX:OnOutOfMemoryError`로 스크립트 실행 가능

### 애플리케이션이 느린 이유: 문자열과 래퍼 타입 [38:47]
- JSON, LLM 등으로 문자열이 많다. `-XX:+UseStringDeduplication`은 최신 버전의 모든 GC에서 지원되지만 만능은 아니다. 내부 배열만 중복 제거하고 객체 헤더 비용은 남으며, 일정 GC 횟수(기본 3)를 넘긴 객체만 대상이다. 지연과 GC 작업을 늘리기만 하는 경우도 있다
- 힙 분석기로 어떤 문자열이 많은지 확인하고 pooling 등을 검토
- `Long`, `Double` 같은 래퍼 타입, 특히 컬렉션 안의 래퍼는 느려지는 원인. `ArrayList<Long>`을 특화 컬렉션으로 바꾸자 할당이 수백 MB 줄었고 간접 참조 감소로 실행 시간도 개선될 수 있다. Eclipse Collections 등 추천하지만 워크로드별로 측정할 것
- Epsilon GC로 거대한 힙을 쓰면 빠를까? 경우에 따라 다르다. GC가 쓰레기를 치워 주기 때문에 오히려 순회할 메모리가 줄어든다

### Q&A [44:02]
- 가장 흔한 메모리 문제 원인은 경험상 문자열(특히 변형과 JSON 처리)
- Netty 등이 쓰는 네이티브 메모리를 잊고 힙을 컨테이너 전체 크기로 잡으면 메모리가 부족해진다

## 인상적인 포인트
- "There are no prizes for not using the RAM that you already have paid for" - 이미 비용을 낸 RAM은 Java 프로세스에 넉넉히 주라는 조언
- 코어당 메모리 대역폭이 CPU 세대가 바뀌어도 거의 늘지 않았다는 데이터로 메모리 효율의 중요성을 설명
- compact object headers를 프로덕션에 적용해 한 자릿수 퍼센트 성능 향상을 얻었고 단점은 보지 못했다는 실사용 경험
- 클라우드에서 큰 힙 덤프를 뜨다가 health check 실패로 컨테이너가 죽을 수 있다는 실전 함정

## 실무 적용 포인트
- 컨테이너에서는 `-Xmx`를 구체적인 값으로 두고, metaspace·direct buffer·스레드 스택·code cache·네이티브 라이브러리 메모리를 더해 컨테이너 한도를 계산한다
- `-XX:+PrintFlagsFinal`로 실제 적용된 플래그를 확인하고, 안정적인 힙이 필요하면 `-XX:+AlwaysPreTouch`도 함께 쓴다
- 클라우드 힙 덤프를 위해 저장 volume과 health check 예외 처리를 미리 SRE와 준비한다
- JDK 25 이상이라면 compact object headers를 시험해 보고, 래퍼 타입이 많은 컬렉션은 primitive 특화 컬렉션으로 바꾼 뒤 측정한다
