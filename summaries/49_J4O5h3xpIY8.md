---
index: 49
id: J4O5h3xpIY8
title: "How the JVM Optimizes Generic Code - A Deep Dive"
title_ko: "JVM은 제네릭 코드를 어떻게 최적화하는가: 딥 다이브"
speakers: ["John Rose (Oracle)"]
type: talk
category: runtime
tags: ["JIT", "C2", "Type Profiling", "Inlining", "Profile Pollution", "Valhalla", "Specialized Generics", "Hidden Classes"]
tldr: "JVM은 타입 프로파일링·devirtualization·인라이닝으로 제네릭 코드를 C++ 템플릿 수준까지 끌어올리지만 타입이 셋 이상 섞이면 성능 절벽에서 떨어지며, hidden class 복제나 강제 인라이닝으로 이를 회복할 수 있고 장기적으로는 Valhalla의 specialized generics가 답이라는 분석."
---

## 한눈에 보기
John Rose가 quicksort 하나를 예제로 JVM이 제네릭 코드를 어떻게 최적화하는지, 그리고 언제 실패하는지를 JDK 25 기준 JMH 벤치마크와 디스어셈블리로 파고든다. C++은 인스턴스마다 코드를 찍어내지만 HotSpot은 메서드당 최적화 코드 하나로 모든 경우를 감당하며, profile → devirtualize → inline의 선순환으로 단일 타입일 때는 C++과 대등한 속도를 낸다. 그러나 프로파일에 타입이 둘이면 느려지고 셋이면 profile pollution으로 가상 호출이 남아 최대 약 7배 느려진다. 발표자는 Valhalla의 flat array가 이 문제를 더 키울 것이라 보고, 오늘의 JVM에서 hidden class 복제와 강제 인라이닝으로 성능을 되찾는 실험을 보여 주며 "species method"와 parametric VM이라는 미래 방향을 제시한다.

## 주요 내용
### C++ 템플릿과 Java 제네릭의 차이 [01:04]
- C++은 타입·comparator 조합마다 전용 코드를 생성해 빠르지만 코드량이 폭증. 공유하려면 간접 호출이 생기는 속도-공간 트레이드오프
- JVM은 메서드당 하나의 최적화 코드로 애플리케이션 시작 전에는 알 수 없던 타입까지 동적으로 처리. "현재 HotSpot에는 한 메서드의 최적화 코드가 한 시점에 하나뿐"이라는 규칙이 있어 버전별 특화가 없음

### quicksort 벤치마크와 heat map [03:11]
- int[] 전용 quicksort 약 10.5μs(1,000개 원소), boxed Integer[] 제네릭 quicksort는 약 3배 느림. 차이의 원인은 박싱(int 4바이트 payload에 최대 24바이트 부가 정보)으로 인한 footprint와 메모리 대역폭
- C++ 제네릭 템플릿은 상수 comparator일 때 Java 전용 버전과 대등하지만, 함수 포인터 등 비상수 comparator에서는 3배 이상 느려짐
- 리플렉션 기반 quicksort로 boxed와 flat 배열 모두를 다루게 하면 flat int 배열에서 전용 버전과 거의 같은 속도. 이를 Valhalla 동작의 모델로 사용(겉보기엔 boxed인데 실제로는 flat인 배열)
- Valhalla로 레이아웃 다형성이 늘어나면 공통 코드보다 경우별 코드 복제가 필요해짐

### JIT의 비법: profile, devirtualize, inline [11:43]
- 인터프리터에서 프로파일링 → C2가 프로파일을 근거로 devirtualization(확정 또는 추측) → 인라이닝 → 하나의 IR로 합쳐 타입·상수·레이아웃을 전파하면 정적 컴파일러 결과 같은 monomorphic 코드 생성
- 배열 타입과 comparator 타입 둘 다 정확히 알아야 최고 성능
- 기계어 수준: 추측을 검증하는 빠른 타입 체크 후 핫 루프는 int 로드·비교·분기뿐. 추측이 틀리면 uncommon trap으로 떨어지고 나중에 재최적화

### bimorphic과 megamorphic: 성능 절벽 [15:53]
- 프로파일은 타입 2개까지 수용(bimorphic). 두 타입 모두 인라인 경로를 만들지만 분기가 많아져 12 → 47 정도로 약 4배 느려짐
- 타입이 3개가 되면 프로파일이 오염(saturated)됐다고 보고 vtable을 통한 out-of-line 호출을 생성. 인자 준비와 레지스터 spill 때문에 몇 개 명령어짜리 comparator 호출이 비싸짐
- 실제 워크로드에서는 Arrays.sort에 40종 배열과 20종 comparator가 섞일 수 있음. 피벗 로드, comparator 호출, swap 시 store check 모두가 다형적 지점
- 최악은 약 70μs로, 최선 12μs 대비 큰 절벽. 절벽 근처에서는 JIT 동작을 예측하기 어려움

### 해법의 방향: 호출 지점별 특화와 species [25:17]
- C++ 템플릿의 장점(monomorphic 코드)은 취하고 단점(모든 것을 미리 결정, 전부 인스턴스화)은 피하는 것이 목표. 자주 실행되는 부분만 특화
- 같은 타입·comparator를 쓰는 호출 지점들이 전용 복제본을 공유하고, 드문 경우는 공통 제네릭 코드를 사용
- Valhalla 로드맵의 specialized generics. 특화된 메서드를 "species method"라 부름. 언어 기능이 필요한지, VM이 투명하게 어디까지 할 수 있는지는 열린 질문
- Leyden 연계: training run에서 어떤 특화가 필요했는지 기록해 AOT cache에 넣는 시나리오 가능

### 실험 1: hidden class로 코드 복제 [30:33]
- getResource로 quicksort 클래스 파일 바이트를 읽어 defineHiddenClass로 다시 로드하고 method handle로 호출. 복제본마다 깨끗한 프로파일을 얻음
- 결과: 오염된 프로파일로 70μs였던 제네릭 quicksort가 원래 성능을 회복하고, 리플렉션 quicksort는 수작업 전용 버전 속도까지 복귀
- 한계: 클래스 전체가 무차별 복제되어 낭비가 있고, nested class처럼 클래스 파일이 둘 이상이면 동작하지 않음. 재귀 알고리즘에는 잘 동작
- Cliff Click이 말한 "inlining problem"은 사실 specialization 문제이며, 병렬 스트림처럼 인라이닝으로 해결되지 않는 경우도 있음. 근본 해법으로 대규모 VM 개편인 parametric VM 구상 언급

### 실험 2: 강제 인라이닝 [36:49]
- 인라이닝하면 타입 정보를 호출자(정적 타입)에서 얻을 수 있음. 또 다른 hidden class와 method handle customization으로 상수 comparator와 특정 배열 타입을 고정해 C2가 전용 코드를 생성하게 함
- 타입 프로파일링을 꺼도 같은 속도라, 프로파일링과 인라이닝은 상호 보완적이라는 시사점
- InlineSmallCode 휴리스틱(이미 컴파일된 큰 메서드는 인라인 거부)에 취약해 10억으로 올려야 했고, 실무용 해법은 아님

### 정리와 C++ 비교, 앞으로 [41:00]
- C++은 모든 것이 컴파일 타임에 정해져 절벽 자체가 없지만, 두 타입 이상이면 vtable·함수 포인터로 중간 성능에 머물고 동적 회복 수단도 없음. C의 qsort도 같은 특성
- JDK의 TimSort를 자동 특화해 profile pollution에 면역이 되게 하는 실험도 성공했으나, 언제 특화할지 정하는 정책이 어려운 부분
- 슬라이드 리뷰와 초안 코드 작성에 Claude Opus 4.6을 활용. 최근 별세한 quicksort 창시자 Tony Hoare를 추모하며 마무리

## 인상적인 포인트
- "Three is the magic number" — 프로파일에 세 번째 타입이 들어오는 순간 성능 절벽으로 떨어짐
- defineHiddenClass로 클래스를 복제하는 "one weird trick"으로 70μs에서 약 12μs 수준으로 회복
- "It's not the inlining problem... It's a specialization problem" — 문제의 본질을 재정의
- 발표자가 직접 설계한 hidden class와 nestmates가 실험의 도구이자 한계로 동시에 등장

## 실무 적용 포인트
- 핫 경로의 제네릭 알고리즘에 여러 타입과 comparator가 섞이면 profile pollution으로 크게 느려질 수 있으므로 JMH로 실제 타입 분포를 반영해 측정
- 성능이 중요한 경로는 타입별로 호출 지점을 분리하거나 전용 경로를 두는 것을 검토(단, 무분별한 수작업 특화는 지양)
- 박싱 비용은 상당하므로 primitive 배열이나 향후 Valhalla value class로 flat 레이아웃 활용을 고려
- InlineSmallCode 같은 JIT 플래그 조정은 실험용이며 프로덕션 해법으로 쓰지 말 것
