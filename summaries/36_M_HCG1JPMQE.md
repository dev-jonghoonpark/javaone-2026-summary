---
index: 36
id: M_HCG1JPMQE
title: "Java *is* Memory Efficient [AtA] Inside Java Podcast 59"
title_ko: "Java는 메모리 효율적이다 (Inside Java Podcast 59)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Ron Pressler (Oracle)"]
type: podcast
category: runtime
tags: ["GC", "Moving Collector", "Memory", "ZGC", "Benchmarking", "Profiling", "JMH"]
tldr: "Java의 높은 메모리 사용은 moving GC가 RAM을 써서 메모리 관리 CPU 비용을 줄이는 의도된 트레이드오프이며, 성능 개선은 남의 벤치마크가 아니라 자기 프로그램을 프로파일링하는 데서 시작해야 한다."
---

## 한눈에 보기
JavaOne 2026에서 녹화한 Ask the Architect 에피소드로, Ron Pressler가 "Java는 메모리를 많이 쓴다"는 비판이 왜 오해인지 설명한다. Java의 moving garbage collector는 malloc/free나 reference counting보다 메모리 관리 오버헤드를 줄이려고 고안된 알고리즘이고, 더 많은 RAM을 써서 CPU를 아끼는 의도된 선택이다. 힙을 두 배로 늘리면 GC CPU 작업이 대략 절반으로 줄기 때문에 RAM은 일종의 "프로그램 가속기"다. 후반부에서는 벤치마크는 숫자가 아니라 외삽(extrapolation)에서 거짓말을 한다는 점, 그리고 항상 먼저 프로파일링하라는 원칙을 강조한다.

## 주요 내용
### Moving GC의 기원 [01:52]
- 발표는 특정 GC가 아니라 모든 JDK GC에 깔린 원리에 관한 것. GC 팀 Erik Österlund가 ISMM 키노트에서 전문가 대상으로 한 이야기를 일반 개발자용으로 옮긴 것
- 1980년대 Andrew Appel의 논문 "Garbage Collection Can Be Faster Than Stack Allocation"이 moving collector의 효율을 처음 지적
- 메모리 재사용에는 수동(C), reference counting(CPython), moving GC(JDK) 어느 방식이든 비용이 듦
- CMS는 Go의 GC와 비슷한 non-moving 방식이었고, 더 나은 방식이 있어 약 6년 전 JDK에서 제거됨

### RAM vs CPU [04:17]
- GPU를 가속기로 쓰면 영리하다고 하면서 RAM을 가속기로 쓰면 bloatware라고 부르는 아이러니
- RAM이 CPU보다 싸서 RAM 가격이 오른 지금도 RAM을 10배 써서 CPU를 5% 아끼는 편이 대체로 이득
- moving GC는 RAM과 CPU 사이의 knob(힙 크기)을 제공하는데, 다른 방식에는 없는 기능. 다만 메모리를 최소화해도 다른 방식보다는 많이 씀
- 중요한 지표는 코어당 RAM. 가장 작은 Kubernetes pod도 코어당 1GB 이상. CPU를 100% 쓰는 프로그램이라면 다른 프로그램이 그 RAM을 쓸 수 없으니 RAM도 다 쓰는 게 맞음
- 문제는 아직 힙 크기를 직접 정해야 한다는 점. 곧 GC가 스스로 힙 크기를 정하고 사용자는 RAM/CPU 선호만 주게 될 예정이며 ZGC가 먼저, 이후 G1 등이 따를 것

### GC의 근본적 이점 [12:39]
- Java엔 malloc/free가 없음. 할당은 스택처럼 포인터 bump, 해제는 하지 않음. GC는 살아 있는 객체만 보고 compaction 때 옮기며 죽은 객체 자리를 덮어씀
- 살아 있는 객체 수는 대체로 일정하므로 한 번의 수집 비용도 거의 일정. 힙을 2배로 하면 수집 빈도가 절반, 10배면 1/10. 무한 메모리라면 GC는 아무 일도 하지 않지만 C 프로그램은 여전히 malloc/free를 수행
- 반대로 힙 90~99%로 오래 돌면 수집이 끊임없이 일어나 CPU를 소모

### 다른 언어에서의 유사 기법 [17:32]
- 저수준 언어에선 arena(큰 버퍼에 포인터 bump로 할당 후 한 번에 해제)로 비슷한 효율을 얻을 수 있으나 C, C++, Rust에선 쉽지 않고 Zig가 비교적 편함
- FFM의 Arena도 큰 메모리 블록이라는 점에서 같은 용어지만, Zig에서 말하는 할당 전략과는 의미가 다름
- C++에서도 malloc 구현을 바꾸면 성능이 크게 달라지며, 장시간 실행 후 단편화로 성능이 변할 수 있음

### "Benchmarks lie" [19:07]
- 벤치마크 숫자 자체는 맞지만 그로부터 자기 프로그램을 외삽하는 데서 몇 자릿수 단위로 틀림
- 예: 같은 크기 객체를 할당·해제만 반복하는 C++/Rust 벤치마크로 malloc이 Java만큼 빠르다고 주장했지만, 실제 프로그램은 다양한 크기와 수명의 객체를 다룸
- 컴파일러는 주변 코드에 따라 같은 메서드를 다르게 최적화하고, L1 캐시 적중 여부로 RAM 읽기 비용이 100배 차이 나며, branch predictor도 상황에 좌우됨. "every program these days is a snowflake"
- 남이 만든 코드의 마이크로벤치마크 결과를 블로그에 올리는 건 해로울 수도 있음. 자기 코드는 동작 방식을 알기에 fast path만 측정했는지 판단 가능

### 최적화 방법 [26:46]
- 먼저 프로파일링(JProfiler 등)으로 hot path를 찾음. 전체의 1%만 쓰는 연산을 1만 배 빠르게 해도 개선은 1% 미만
- hot path를 찾은 뒤 JMH로 대안을 비교하는 것은 괜찮지만, 반드시 원래 프로그램에 다시 넣어 측정해야 함. JMH는 dead code 제거 같은 함정을 막아주지만 숫자는 여정의 시작일 뿐
- 백엔드가 느린 이유는 stream 선택보다 알고리즘·자료구조·과도한 동기화일 가능성이 큼. 단 N² 알고리즘도 hot path가 아니면 괜찮음
- 덧붙여 Structured Concurrency는 JDK 27에서 정식화를 원했지만 작은 변경 때문에 preview가 한 번 더 이어질 가능성이 있다고 언급

## 인상적인 포인트
- "If you use the RAM chip to accelerate your program, people call it bloatware": GPU 가속은 칭찬받고 RAM 가속은 비난받는 모순
- "You double the heap size, you do half the CPU work": 살아 있는 객체 수가 일정하다는 데서 나오는 moving GC의 핵심 직관
- "The difference between a fast program and a slow program in any language is whether that program has been profiled or not"

## 실무 적용 포인트
- GC CPU 사용량이 높다면 먼저 힙 크기를 늘려 수집 빈도를 줄이는 것을 검토하고, 힙 사용률 90% 이상 상태가 지속되지 않게 한다
- 컨테이너 사이징은 총 RAM보다 코어당 RAM 관점에서 판단한다
- 최적화 전에 반드시 프로파일링으로 hot path를 확인하고, JMH 결과는 원래 애플리케이션에서 재검증한다
- 다른 사람의 마이크로벤치마크 결과를 자기 시스템에 그대로 적용하지 않는다
