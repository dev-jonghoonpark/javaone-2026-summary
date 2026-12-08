---
index: 17
id: xr73mR7ii9M
title: "Principles of Memory Management in Java"
title_ko: "Java 메모리 관리의 원리"
speakers: ["Ron Pressler (Oracle)"]
type: talk
category: runtime
tags: ["GC", "Memory Management", "Generational GC", "ZGC", "Heap Sizing", "Xmx"]
tldr: "JDK의 이동식·세대별 GC는 RAM을 '하드웨어 가속기'처럼 써서 메모리 관리 CPU 비용을 낮추며, RAM과 CPU는 코어당 묶음으로 사는 자원이므로 따로 떼어 '메모리 과다 사용'을 판단해선 안 된다."
---

## 한눈에 보기
Ron Pressler는 동료 Erik Österlund의 ISMM'25 키노트를 바탕으로, 특정 GC의 세부가 아니라 JDK의 모든 가비지 컬렉터가 공유하는 설계 원리를 설명한다. 참조 카운팅이나 malloc/free는 footprint를 live set 수준으로 최소화하는 대신 할당률에 비례하는 CPU 비용을 치른다. 반면 Java의 이동식(moving) 세대별 컬렉터는 heap headroom을 늘려 CPU 비용을 임의로 줄일 수 있다. 하드웨어는 RAM과 CPU를 코어당 1GB 이상의 묶음으로 팔기 때문에, RAM으로 CPU를 아끼는 Java의 방식이 비용 면에서 오히려 효율적이라는 것이 결론이다. 실무 조언은 항상 Xmx를 설정하라는 것이고, 앞으로는 자동·동적 heap sizing이 그 부담을 덜어 줄 예정이다.

## 주요 내용
### 메모리는 계산의 절반이다 [01:10]
- 계산은 처리(instructions)와 메모리로 이루어진 "spacetime". 메모리에 쓰는 것은 곧 읽어서 처리할 계획이 있다는 뜻이다
- OS의 스레드 추상화는 꽤 투명하지만 가상 메모리 추상화는 새는 곳이 많다(commit limit, 페이징 속도, 포인터 위치를 OS가 모름). 그래서 모든 언어가 메모리 관리를 직접 한다
- 스택은 스레드당 약 1MB 정도만 live 데이터를 가지므로 메모리 소비에서 비중이 작다. 이 발표는 heap만 다룬다

### 핵심 용어와 manual 관리 [06:24]
- heap capacity(Xmx 등), live set(residency), allocation rate(초당 할당 바이트)
- 특정 워크로드에서 live set과 할당률은 대체로 일정하다. 예외는 in-memory cache로, CPU는 거의 쓰지 않으면서 live set만 키운다
- 어떤 방식이든 메모리 관리 작업량은 할당률에 비례한다. malloc/free(C, Zig)는 free list를 쓰며 유연하지만, 메모리 관리 세부가 지역적으로 캡슐화되지 않아 추상화가 어렵다

### 참조 카운팅: 메모리 최적화형 [11:39]
- GC의 정의: 모든 참조 위치를 알고 도달 불가능(unreachable)한 객체를 자동으로 판단하는 것
- Swift, CPython, C++, Rust의 참조 카운팅은 객체가 죽자마자 해제한다. footprint는 live set과 같아서 최저지만, 객체마다 malloc+free 비용을 내므로 CPU 오버헤드가 크다

### 이동식 컬렉터: CPU 비용을 heap으로 상쇄 [14:50]
- Andrew Appel의 "Garbage Collection Can Be Faster Than Stack Allocation": heap을 키우면 객체당 비용을 1 명령어 미만으로도 줄일 수 있다
- 할당은 pointer bump 한 번이고, 수집 사이클은 마킹 후 live 객체 compaction으로 끝난다. 사실상 "garbage collector가 아니라 live set compactor"이며 free 연산이 아예 없다
- CPU 비용은 대략 live set × 할당률 / headroom(H). 할당률이 두 배가 되면 headroom을 두 배로 늘려 상쇄할 수 있다
- 단점은 live set에도 비례한다는 점이다. 캐시가 커질수록 비용이 늘어난다

### 세대별 GC와 weak generational hypothesis [20:11]
- young/old 세대로 나누고 살아남은 객체는 promote한다. old→young 참조는 write barrier로 추적한다
- 대부분 객체는 일찍 죽으므로 young의 live set은 작고, old의 할당률(=promotion rate)은 낮다. 그 결과 비용 항이 곱셈에서 덧셈 관계로 바뀐다
- live set을 200MB 늘리려면 heap은 약 210MB만 늘리면 된다. 처리량을 키울 때만 headroom이 크게 필요하다
- Parallel, G1, ZGC 모두 이동식·세대별이다(pause 여부, region 방식 등 세부는 다르다)

### RAM과 CPU는 묶음 자원 [26:33]
- CPU를 100% 쓰는 프로그램은 1GB 중 80MB를 쓰든 800MB를 쓰든 기계 전체를 점유한다. 800MB를 써서 조금 더 빨리 끝나면 그쪽이 더 효율적이다
- 노트북·스마트폰·클라우드(최소 Kubernetes pod 포함) 모두 코어당 1GB 이상을 준다. general purpose는 약 2GB, memory intensive는 약 4GB
- "Java가 live set의 6배를 쓴다"는 벤치마크도 실제로 구매한 RAM의 5% 수준에 불과하다. 코어를 늘리는 벤치마크에서 코어당 heap을 100MB만 더 주면 GC 활동은 평탄해진다

### 벤치마크 외삽의 위험 [35:00]
- 벤치마크는 실제 프로그램보다 CPU를 많이, RAM을 적게 쓰는 경향이 있다. 같은 크기 객체를 규칙적으로 할당하는 마이크로벤치마크로 C++ allocator의 우위를 보여주는 식의 결과는 일반화할 수 없다
- 결론: 자신의 애플리케이션을 프로파일링하라

### 다른 언어가 이동식 GC를 쓰지 않는 이유와 향후 계획 [38:10]
- 이동하는 객체는 FFI에 포인터를 넘기기 어렵고, 좋은 컬렉터를 만드는 데 10년이 걸린다(JDK, .NET, V8 정도만 보유)
- Go는 stack 할당으로 할당률을 낮추는 쪽을 택했다. Java의 value class 도입 동기는 stack 할당이 아니라 heap layout이다
- 상용 수준 무정지 컬렉터는 Azul(2010, 독점)이 처음이었고, 오픈소스로는 JDK 21의 Generational ZGC가 처음이다. "ChatGPT보다 젊은 기술"
- JDK 26부터 JMX로 메모리 관리에 쓰인 CPU를 직접 모니터링할 수 있다. 할당 위치는 JFR로 확인한다
- ZGC를 시작으로 자동·동적 heap sizing이 도입될 예정이다. 할당률, GC CPU, 머신 여유 RAM을 보고 heap을 조절하며, CPU 대 RAM 선호를 정하는 knob을 제공한다

## 인상적인 포인트
- "A program that uses the GPU to run faster is considered clever, but a program that uses RAM chips to run faster is considered bloated." RAM도 CPU를 아껴 주는 하드웨어 가속기라는 관점
- "There's no prize for using only 1% of RAM and 100% of the CPU." 구매한 자원 기준으로 효율을 따지라는 메시지
- 이동식 컬렉터에는 free가 존재하지 않는다. 죽은 객체는 compaction할 때 보이지 않을 뿐이다
- Xmx를 지정하지 않으면 머신 RAM의 25%가 기본값인데, 이는 거의 항상 원하는 값이 아니다

## 실무 적용 포인트
- 항상 Xmx를 명시하고, 실제로 비용을 내는 shape(1GB, 2GB, 4GB 등)에 맞춰 heap 크기를 시험해 본다
- 코어를 늘릴 때는 heap도 함께 늘린다. RAM과 CPU를 따로 보지 말고 "코어당 RAM"으로 생각한다
- JDK 26의 JMX GC CPU 지표, 스레드별 할당률, JFR 할당 프로파일로 실제 메모리 관리 비용을 측정한다
- 남의 언어 비교 벤치마크를 외삽하지 말고 자기 애플리케이션을 직접 프로파일링한다
