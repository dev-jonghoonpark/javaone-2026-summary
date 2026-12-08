---
index: 49
id: J4O5h3xpIY8
title: "How the JVM Optimizes Generic Code - A Deep Dive"
title_ko: "JVM은 제네릭 코드를 어떻게 최적화하는가: 딥 다이브"
speakers: ["John Rose (Oracle)"]
type: talk
category: runtime
tags: ["JIT", "C2", "Type Profiling", "Inlining", "Profile Pollution", "Valhalla", "Specialized Generics", "Hidden Classes"]
tldr: "JVM은 타입 프로파일링·devirtualization·인라이닝으로 단일 타입일 때 제네릭 코드를 C++ 템플릿 수준(flat int[] 기준 약 12μs)까지 끌어올리지만, 프로파일에 타입이 섞이면 최대 70μs까지 떨어지는 성능 절벽이 생긴다. JDK 25에서 hidden class 복제나 강제 인라이닝으로 이를 회복할 수 있음을 보였고, 장기적으로는 Valhalla의 specialized generics(species 메서드)가 해법이라는 분석이다."
---

## 개요

Oracle Java Platform Group의 JVM Senior Architect인 John Rose가 JVM이 제네릭 코드를 어떻게 최적화하는지, 그리고 언제 최적화에 실패하는지를 파고든 발표다. 발표 자료는 `https://cr.openjdk.org/~jrose/pres/2026-0319-SpecializedGeneric.pdf`에 공개되어 있다. 본인 말대로 "3시간 분량을 45분에 밀어 넣는" 빠른 속도로 진행됐고, 예제는 처음부터 끝까지 quicksort 하나다.

문제의식은 이렇다. C++은 템플릿 인스턴스마다 전용 코드를 찍어내서 빠르지만 코드량이 불어난다. HotSpot은 메서드당 최적화 코드 하나로 애플리케이션 시작 전에는 존재하지도 않던 타입까지 처리한다. 프로파일이 깨끗하면 이 방식으로도 C++과 같은 속도가 나오지만, 타입이 둘, 셋으로 섞이면 성능이 절벽에서 떨어진다. Project Valhalla가 flat array와 value class를 도입하면 레이아웃 다형성이 늘어나 이 문제는 더 커진다.

발표는 JDK 25 위에서 JMH로 측정한 3x3 heat map을 채워 가는 방식으로 진행된다. 단일 타입(monomorphic)에서 시작해 bimorphic, saturated 프로파일로 떨어지는 과정을 보여 준 뒤, 오늘의 JVM에서 쓸 수 있는 두 가지 복구 방법(hidden class 복제, 강제 인라이닝)으로 다시 올라온다. 결론은 장기적으로 Valhalla의 specialized generics, 발표자가 "species 메서드"라고 부르는 메커니즘이 필요하다는 것이다.

![발표 표지](../slides/49_J4O5h3xpIY8/00m15s.jpg)

## C++ 템플릿과 Java 제네릭 [01:04]

Java 제네릭은 겉보기에 C++ 템플릿과 많이 닮았고 쓰임새도 비슷하다.

- C++은 `vector<int>`, Java는 `List<Integer>`
- C++은 `sort(a, a+n)`, Java는 `sort(a)`이고 둘 다 타입 추론을 쓴다
- 둘 다 여러 타입을 다루는 잘 튜닝된 코드를 한 번 작성하게 해 준다
- 둘 다 "운이 좋은 날에는" 아주 좋은 성능을 낸다

동작 방식은 다르다. C++은 템플릿 인스턴스마다 새 코드를 만든다. int 벡터를 특정 comparator로 정렬하면 그 조합 전용 코드가 생기고, 역순으로 정렬하면 알고리즘이 통째로 복사된 두 번째 코드가 생긴다. 두 comparator를 한 코드로 받도록 따로 정리하면 이번엔 간접 호출이 하나 끼어든다. 공유 가능한 코드를 쓰면 간접 호출이 생기고, 전용 코드를 쓰면 코드가 폭증하는 속도 대 코드 크기의 트레이드오프다.

JVM은 같은 문제를 사용자가 신경 쓰지 않게 하려고 애쓴다. 모든 것을 미리 정해 컴파일하는 대신 실행 중에 점점 더 좋은 코드를 만든다. 하지만 JVM은 제네릭 메서드 하나에 대해 모든 경우를 다루는 최적화 코드 한 벌만 만든다. C++로 치면 컨테이너 레이아웃과 comparator 양쪽에 다형적인 템플릿을 하나 짜는 셈인데, 그런 템플릿을 실제로 짜 본 사람은 거의 없다. 대신 JVM은 애플리케이션이 시작되기 전에는 알 수 없던 타입까지 다룰 수 있다.

## 실험 대상: quicksort 네 가지 [03:11]

quicksort는 한 슬라이드에 들어갈 만큼 짧아서 예제로 골랐다. 같은 알고리즘을 여러 버전으로 만든다.

- **IntQuickSort**: `int[]` 전용으로 손으로 특화한 버전. 하나만 하지만 아주 잘한다(노란 별, 매우 빠름)
- **QuickSort**: Java 제네릭 버전. `Integer[]` 같은 박싱된 배열에 재사용할 수 있다(초록 별)
- **ReflectiveQuickSort**: 리플렉션으로 배열 원소를 읽고 써서 박싱 배열과 flat한 `int[]`를 한 메서드로 처리한다
- **IterQuickSort**: 재귀 대신 반복을 쓰는 버전(뒤의 강제 인라이닝 실험에서 쓴다)
- 비교 대상으로 C++ 템플릿 quicksort

피벗은 가장 단순한 방식으로 고른다. 기준이 되는 손 특화 버전은 `int[]`와 `Integer.compare`만 다룬다.

```java
class IntQuickSort {  //special to Java int only
  static void
  sort(int[] a, int lo, int hi) {
    if (lo >= hi) return;
    int mid = split(a, lo, hi);
    sort(a, lo, mid - 1);
    sort(a, mid + 1, hi);
  }
  static int
  split(int[] a, int lo, int hi) {
    int pivot = a[hi];  int mid = lo;
    for (int i = lo; i < hi; i++)
      if (Integer.compare(a[i], pivot) <= 0)
        swap(a, mid++, i);
    swap(a, mid, hi);
    return mid;
  } [...more code here...] }
```

슬라이드는 박싱 비용을 이렇게 설명한다. 박싱은 작은 int에 4~6배의 footprint를 얹는다. 박싱된 int 하나가 포인터(int 1~2개 크기), 헤더(클래스 포인터를 포함해 int 2~3개 크기), payload(int 1개)를 쓰기 때문이다.

제네릭 버전과 리플렉션 버전은 다음과 같다.

```java
class ReflectiveQuickSort {  //uses dynamic typing
  static <A, T> void
  sort(A a, Comparator<T> cmp, int lo, int hi) {
    if (lo >= hi) return;
    int mid = split(a, cmp, lo, hi);
    sort(a, cmp, lo, mid - 1);
    sort(a, cmp, mid + 1, hi);
  }
  static <A, T> int
  split(A a, Comparator<T> cmp, int lo, int hi) {
    T pivot = get(a,hi);  int mid = lo;
    for (int i = lo; i < hi; i++)
      if (cmp.compare(get(a,i), pivot) <= 0)
        swap(a, mid++, i);
    swap(a, mid, hi);
    return mid;
  } [...more code here, including get/set for a[i]...] }

class QuickSort {  //Java generic for Integer, etc.
  static <T> void
  sort(T[] a, Comparator<T> cmp, int lo, int hi) {
    if (lo >= hi) return;
    int mid = split(a, cmp, lo, hi);
    sort(a, cmp, lo, mid - 1);
    sort(a, cmp, mid + 1, hi);
  }
  static <T> int
  split(T[] a, Comparator<T> cmp, int lo, int hi) {
    T pivot = a[hi];  int mid = lo;
    for (int i = lo; i < hi; i++)
      if (cmp.compare(a[i], pivot) <= 0)
        swap(a, mid++, i);
    swap(a, mid, hi);
    return mid;
  } [...more code here...] }
```

두 코드는 거의 같고, `a[hi]` 대신 `get(a, hi)`를 쓰는 부분처럼 리플렉션이 끼어드는 곳만 다르다. Valhalla가 오면 이런 리플렉션 표기는 사라지겠지만 이 발표가 다루는 문제까지 사라지지는 않는다.

발표 중반의 정리 슬라이드("The whole zoo" 슬라이드, [14:25] 무렵) 네 버전의 성격은 다음과 같이 정리된다. 주된 목적은 다양한 변환 아래에서 박싱 데이터와 flat int 데이터 사이의 트레이드오프를 보는 것이다.

- `IntQuickSort::sort`: `int[]`와 `Integer::compare`에 손 특화(`Arrays::sort(int[])`와 비슷). C++ 템플릿 `sort<vector<int>,less<int>>()`처럼 가장 빠르지만 배열 타입 하나, comparator 하나만 다룰 수 있어 가장 덜 유연하다. 네 버전 중 유일하게 항상 monomorphic이다
- `QuickSort::<T>sort`: 박싱된 `T[]`와 `Comparator<T>`에 대한 제네릭(`Arrays::sort(T[])`와 비슷). monomorphic이면 C++ 템플릿 `sort<vector<int>,bool(*)(int,int)>()`와 매우 비슷하게 돈다. primitive 외에는 유연하고, 박싱이 2배 오버헤드를 더한다. 프로파일 포화에 취약하지만 실제로는 monomorphic인 경우가 많다
- `ReflectiveQuickSort::<A,T>sort`: `QuickSort`가 다루는 경우에 더해 `int[]` 같은 flat primitive 배열까지 처리한다. monomorphic이면 `IntQuickSort`처럼 돌고 `QuickSort`보다 2배 빠르다. 유연성과 성능 모두 최고지만 프로파일 포화에 매우 취약하다(JVM 최적화 작업이 더 필요하다)
- `IterativeQuickSort::<T>sort`: 명시적 worklist로 자기 재귀를 없앤 `QuickSort`. 컴파일 아티팩트(worklist 오버헤드, 덜 된 인라이닝 등으로 추정) 때문에 `QuickSort`보다 5~10% 느리다. 쓸모 있는 곳은 뒤의 인라이닝 변환 한 경우뿐이다

모든 측정은 JDK 25, Apple M1(AArch64) 노트북, 무작위 int 1,000개 배열 정렬, JMH가 보고한 μs/op 기준이다. 숫자는 근사치이고 낮을수록 좋다. 발표자는 성능 구간을 색으로 나눴다.

| 등급 | 색 | 범위 |
|---|---|---|
| Excellent | 노랑 | 약 10~12μs |
| Good | 초록 | 약 20μs 이상 |
| Mediocre | 파랑 | 약 30~50μs |
| Cliff | 보라 | 60μs 이상 |

## 단일 타입일 때의 결과 [04:15]

- **① IntQS/int[]: 약 10.5μs.** 기준 성능이며 C++의 완전 전용 템플릿과 같은 수준이다.
- **③ QS/Integer[]: 약 27μs.** 같은 배열을 박싱한 `Integer[]`로 정렬하면 3배 가까이 느리다. Java에서는 이 정도면 "good enough"로 본다.
- **C++ 템플릿(`vector<int>`, lambda 또는 `std::less<int>`): 약 11~13μs** (clang 15 `-O3`). Java의 손 특화 버전만큼 빠르면서 재사용도 가능하다. 발표자는 "C++이 부러워지는 순간"이라고 했다.
- **C++ 공유 템플릿(비상수 comparator)**: C 함수 포인터 약 32μs, `std::function` 약 38μs. 간접 호출이 하나만 끼어도 Mediocre 구간으로 떨어지고 3배 넘게 느려진다. 이런 경우에는 Java가 조금 더 낫다.
- **② ReflQS/Integer[]: 약 20μs.** 리플렉션 버전을 박싱 배열에 돌리면 손 특화 버전의 2배 정도다. 제네릭 QuickSort보다 오히려 빠른데, 발표자도 이유를 설명하지 못한 측정 결과로 "흥미로운 연구 과제"라고 했다.
- **④ ReflQS/int[]: 약 12μs.** 리플렉션 버전을 flat한 `int[]`에 돌리면 손 특화 버전과 오차 범위 안에서 같다. flat 배열이 완전히 인라인되고 flat이 박싱을 앞선다. "빠른 unboxed"가 바로 Valhalla의 목표다.

벤치마크 소스와 결과도 업로드되어 있어 직접 검증할 수 있다.

## 리플렉션 버전이 중요한 이유: flat 데이터와 박싱 데이터의 통합 [09:34]

ReflectiveQuickSort는 Valhalla의 일부가 아니다. 다만 stock JDK 25에서 Valhalla가 제네릭을 최적화할 때 어떤 역학이 생길지 미리 볼 수 있는 모델이다. Valhalla의 배열은 겉으로는 박싱된 것처럼 보이지만 실제로는 flat하게 깔려 있어서 빠르고, 바로 그 때문에 최적화하기 어렵다.

- 박싱의 부담: int 4바이트가 16~24바이트의 부가 데이터(포인터 → 헤더 + payload)에 싸여 있다
- 박싱 덕분에 완전한 다형성이 가능하고, 이는 Java 제네릭의 동적 실행에 꼭 필요하다
- 대신 C 스타일 배열에 비해 footprint와 메모리 대역폭 비용이 크다. ①과 ③의 차이가 바로 이 비용이다
- Java에는 이를 해결하는 primitive 배열이 있지만 primitive 배열은 아직 제네릭과 잘 섞이지 않는다

Project Valhalla는 어떤 value class든 flat하게 만들 수 있게 해서 배열 접근 비용을 줄인다.

- `Point[]` 배열을 `{x0,y0,x1,y1,...}`처럼 헤더 없이 C struct나 Java `int[]`처럼 배치할 수 있다
- 대신 배열 레이아웃이 훨씬 다양해지고, 그만큼 예측하기도 최적화하기도 어려워진다
- 그래도 좋은 트레이드오프다. flat이 더 빠르고, 보통 한 배열은 한 가지 타입(한 가지 배열 포맷)만 쓰기 때문이다
- flat 데이터만으로는 소용이 없다. 그 데이터에 맞는 코드가 있어야 한다. 이 발표가 코드에 집중하는 이유다

레이아웃 다형성이 늘어나면 공통 코드를 유지하기보다 충분히 다른 경우마다 알고리즘 전체를 새로 복제하는 것이 합리적인 경우가 생긴다. 그런데 현재 HotSpot에는 "한 메서드의 최적화 코드는 한 시점에 하나뿐"이라는 작업 규칙이 있다. 버전 관리도 특화도 없다. 이 발표는 그 미래를 위한 동기 부여다.

## JIT의 비법: profile, devirtualize, inline [11:43]

그렇다면 ②~④는 어떻게 그렇게 빨랐을까. VM의 핵심 기술은 세 가지이고, 서로 맞물려 선순환을 만든다.

1. **프로파일링**: 인터프리터에서 시작해 호출 지점에서 실제로 본 타입을 기록한다.
2. **Devirtualization**: JIT은 프로파일을 근거로 가상 호출을 확정적으로(dead reckoning) 또는 추측적으로 특정 메서드 호출로 바꾼다.
3. **인라이닝**: devirtualize된 메서드는 인라인할 수 있다. C2는 인라이닝에 아주 적극적이다.

인라인이 되면 모든 것을 하나의 큰 IR "솥"에 넣고 끓일 수 있다. 그러는 동안 타입, 상수, 동작, 포맷이 최적화기의 추론을 따라 전파되고, 결국 알고리즘의 모든 모양이 정확히 알려진 상태가 된다. 그 뒤에 레지스터 할당과 코드 선택을 하고, 경우에 따라 강력한 루프 변환도 일어난다. 슬라이드에 따르면 인라인된 IR이 한 솥에 모이면 루프에서 배열 범위 검사가 빠지고(QS가 이 혜택을 받는다), 경우에 따라 벡터화도 되며(QS는 아니다), 배열 접근과 데이터 비교가 C++처럼 기계어 몇 개로 open-code된다. 배열 타입과 comparator 둘 다에 이 과정이 필요하다. 특히 flat 배열이라면 정확한 배열 타입과 정확한 comparator 타입을 둘 다 알아야 최고 성능이 나온다.

Java는 매우 동적이지만, 프로파일한 동작이 앞으로도 계속될 것이라고 추측하면(틀려도 괜찮다) 중요한 곳에서 monomorphic 코드를 낼 수 있다. monomorphic 코드란 형태, 가정, 타입, 레이아웃에 대한 지식이 한 가지로 정해진 코드다. 클래스가 로드되고 프로파일이 쌓인 뒤 몇 시간 지나서 컴파일됐더라도 정적 컴파일러가 만든 것처럼 보인다.

생성된 기계어에서 이 구조가 그대로 보인다. 슬라이드의 "Disassembly 1"(좋은 날의 제네릭 메서드)은 다음과 같다.

```
; (1) guess comparator class, outside loop, just once
ldr  w11, [x2, #8]        ;cmp.class
mov  x10, #{metadata('sort/SortBenchmark$$Lambda+...';)}
cmp  w11, w10             ;cmp.class == expected?
b.ne uncommon_trap        ;if not, bail out to interpreter
...
; comparator.compare(a[i], pivot)
; (2) "monomorphic" call site -> inlined
; folded up inside loop, runs fast every time
ldr  w29, [x1, #0xc]      ;a[i].value  (3)
cmp  w29, w16             ;a[i]<>pivot (3)
b.gt skip_swap
```

(1) 프로파일 기반 추측이 근거 있는 짐작을 하고 이를 검증하면, (2) 메서드가 직접 호출로 devirtualize되고, (3) 그것이 `ldr`/`cmp` 한 쌍으로 인라인된다. comparator 객체는 사라지고 동작만 남는다. 같은 슬라이드의 "Type Profiling in a Nutshell" 설명은 이렇다. 어떤 객체(배열이나 comparator)가 메서드의 전체 실행 이력에서 한 가지 타입(많아야 두 가지)만 관찰됐다면, JVM은 앞으로도 그 타입만 다루면 된다는 추측을 할 수 있다. 실패할 수도 있지만 성공하는 경우가 충분히 많아서 그럴 가치가 있다. 타입은 메서드가 처리 루프에 들어가기 전에 한 번만 검사하고, 루프 안에서는 추측한 객체에 대한 연산 방법이 하나(또는 둘)뿐이라 불필요한 재검사를 모두 피한다.

- **추측 검증(초록)**: comparator가 내가 예상한 그것인지 타입을 빠르게 확인한다. 나중에 comparator를 open-code했으니 반드시 예상한 것이어야 한다.
- **절벽(보라)**: 예상이 틀리면 uncommon trap으로 빠진다. 고통스럽지만 결과는 여전히 정확하고, 나중에 재최적화해서 회복할 수 있다.
- **핫 루프(노랑)**: 추측이 맞다는 전제 아래 int 하나를 로드해 레지스터에 있는 피벗과 비교하고 분기만 한다. C++이 내는 코드와 같다.

## Bimorphic 프로파일: 첫 균열 [15:53]

타입 프로파일은 타입을 두 개까지 담을 수 있다. 한 순간에는 `Integer` 배열을, 다른 순간에는 `Long` 배열을 정렬해도 제네릭 코드는 이를 흡수하고 두 경우 모두에 대해 open-code된 경로를 컴파일한다. 하지만 느려진다.

```java
Integer[] ia = getSomeIntegers();
ia = QuickSort.sort(ia, Integer::compare);
// Profile for QS remembers Integer::compare & Integer[]
// The JVM can compile it to go as fast as C++.

Long[] la = getSomeLongs();
la = QuickSort.sort(la, Long::compare);
// Profile says, "Two more things to write down, got it"
// The JVM must recompile QS::sort to handle both cases.
// There are suddenly lots of if/else splits in the code.
```

![Bimorphic 프로파일 결과](../slides/49_J4O5h3xpIY8/17m55s.jpg)

int 배열과 long 배열을 모두 정렬하면 프로파일이 나빠진다.

- **⑤ 제네릭 QS on Integer[]**: comparator가 bimorphic이 되어 테스트와 분기가 크게 늘어난다. 1.7배 손해(27 → 47μs)
- **⑤ 리플렉션 QS on Integer[]**: 박싱 배열용 fast path가 있어 조금 낫다. 1.5배 손해(20 → 29μs)
- **⑥ 리플렉션 QS on int[]**: 배열 dispatch와 comparator dispatch가 동시에 다형적이 된다. flat 배열과 박싱 배열을 섞는 것은 재앙이고, 이 경우 bimorphic 프로파일은 완전히 포화된 프로파일만큼 나쁘다. 5배 손해(12 → 60μs)

발표자는 ⑥에서 정확히 어떤 아티팩트가 실패했는지는 조사하지 않았다. 다만 이런 일은 흔하다고 했다. 절벽 가장자리에 오래 서 있을 수는 없고 결국 바닥까지 떨어진다. monomorphic 코드는 소수의 특권 타입만 상대한다. 두 타입을 다루는 bimorphic 코드는 훨씬 복잡하고 테스트와 분기로 가득해서 완전한 가상 호출보다 별로 빠르지도 않다. "trimorphic"이라는 것은 없다. 이런 전술은 확장되지 않는다. 그리고 이 모든 것은 여전히 "Java 메서드 하나당 최적화된 메서드 하나"라는 규칙 아래에서 하나의 코드가 두 타입을 다루는 것이다. C++은 이런 시도를 하지 않는다.

## Megamorphic: 성능 절벽의 바닥 [18:01]

세 번째 타입이 오면 상황이 바뀐다. "3이 마법의 숫자"다. VM은 타입이 셋 이상 기록된 프로파일을 더럽고 오염되고 포화된(saturated) 것으로 본다. 정보가 많으면 최적화가 더 잘될 것 같지만, 겹친 신호는 나쁜 신호다.

디스어셈블리를 보면 맨 아래 compare와 분기는 그대로 있지만, 거기까지 가려면 virtual table을 통한 간접 호출을 거쳐야 한다. 비교 대상인 `W0`는 out-of-line 호출의 반환값이고, 앞의 빨간 코드는 인자를 준비하고 out-of-line 호출이라는 "재앙"에 대비해 volatile 레지스터를 내려놓는(spill) 작업이다. C2도, 다른 어떤 컴파일러도 out-of-line 호출을 좋아하지 않는다. 슬라이드 "Disassembly 2"는 앞의 좋은 날 코드 옆에 megamorphic 호출 지점의 코드를 나란히 보여 준다.

```
; comparator.compare(a[i], pivot)
; :( "megamorphic" call site - happens many times
str  w3, [sp, #0x1c]          ;spill (prepare for call)
stp  x14, x11, [sp]           ;spill
str  x0, [sp, #0x10]          ;spill
str  w10, [sp, #0x18]         ;spill
str  w13, [sp, #0x24]         ;spill
stp  x16, x15, [sp, #0x30]    ;spill
ldr  x2, [x12, #0x10]         ;set call-arg a[i]
str  x12, [sp, #0x40]         ;(still spilling)
ldr  x1, [sp, #0x28]          ;set call-arg cmp
mov  x3, x15                  ;set call-arg pivot
mov  x9, #{callsitedata}      ;i-call setup
bl   #{callsitestub}          ;*invokeinterface compare
cmp  w0, #0                   ;test cmp.compare result
b.gt skip_swap                ;if cmp>0
; more than 10x instructions per iteration!
```

좋은 날에는 comparator 객체와 호출이 사라지고 동작만 남았지만, 여기서는 반복마다 명령어가 10배 넘게 실행된다.

슬라이드는 이 상황을 이렇게 정리한다. QuickSort의 모든 코드가 인라인되고 devirtualize되어 빠른 기계어가 될 줄 알았지만, 그 모든 이점은 깨끗한 프로파일에서 나온 좋은 추측에 의존한다.

- 타입 데이터가 없으면 호출 지점은 megamorphic이 되고, JVM은 타입을 검사하며 완전한 가상 dispatch를 해야 한다
- devirtualization이 없으면 모든 호출이 out-of-line이 되고 레지스터 할당기가 spill을 해야 한다. 이것이 "성능 절벽"이다
- 인라이닝이 없으면 타입과 상수 전파도 없다. 모든 코드가 최악의 경우를 대비해 방어적으로 만들어진다
- 배열 접근도 느려진다. 알 수 없는 배열 타입을 판별하는 데 시간이 든다

실제 워크로드에서는 `Arrays.sort`에 40종의 배열과 20종의 comparator가 섞일 수 있다. 그래야 마땅하고, VM은 그러라고 있는 것이다. 다만 가상 호출까지 떨어지면 더 떨어질 곳은 없다. 이미 바닥이다. comparator 코드 자체는 명령어 몇 개짜리 좋은 코드인데, 인라인이 안 되면 그 몇 개를 실행하려고 spill, 인자 연결, 프로시저 연결과 반환을 거쳐야 한다.

슬라이드의 시나리오는 앞의 Integer/Long 예제에 세 번째 타입을 더한 것이다.

```java
Short[] sa = getSomeShorts();
sa = QuickSort.sort(sa, Short::compare);
// Profile says, "Oh, snap, it's getting crowded in here"
// The JVM recompiles one more time, with vtable dispatch.
// The code works, but performance drops very noticeably
```

제네릭 QuickSort의 hot spot은 세 군데다(슬라이드에서 `a[hi]`, `cmp.compare(a[i], ...)`, `swap`이 빨간색으로 표시된다).

- `a[hi]`로 피벗을 로드할 때: long 배열인지 short 배열인지 모른다. Valhalla에서는 둘의 레이아웃이 다를 수도 있다
- comparator 호출: `Long.compare`인지 `Integer.compare`인지 모르니 vtable로 Comparator API를 호출해야 하고, 이게 아주 느리다
- `swap`: 정수 배열과 long 배열은 store check가 다르다. 박싱 여부에 따라 데이터 이동도 조금씩 다르다. 레퍼런스 배열에도 일종의 가상화가 남는다

포화 프로파일에서의 결과는 다음과 같다.

- **⑦ SATURATED / BOXED**: ReflQS/Integer[] 약 43μs, QS/Integer[] 약 70μs. 타입 테스트와 가상 호출 때문에 최적화 실패가 연쇄되어 2.2~2.6배 "절벽" 손해
- **⑧ SATURATED / PRIMITIVE**: ReflQS/int[] 약 41μs. 3.4배 손해. 최적화 실패가 연쇄되어 배열 접근과 comparator 호출을 "눈을 가린 채" 해야 한다

슬라이드 각주는 ReflQS 쪽에 "혼돈"이 있다고 짚는다. `int[]`에서 가상 호출을 쓰는 SAT(약 41μs)가 오히려 BIM(약 60μs)보다 빠르다. 최선 12μs에서 최악 70μs까지 떨어진다. 절벽 근처와 바닥에서는 혼돈이 크다. JIT이 어떤 "기분"인지, 프로파일이 앞으로 나아갈 만큼 깨끗한지 알 수 없어서 언제 떨어질지 예측하기 어렵다.

![지금까지의 heat map](../slides/49_J4O5h3xpIY8/24m10s.jpg)

## 진단과 처방: 동적인 것에는 더 많은 정적 특화를 [24:13]

발표자는 여기서 시를 한 편 읊었다. "타입 추론도, nullity 추론도 이토록 날 기쁘게 하진 않네"로 시작해 제네릭 소프트웨어의 동적 호출이 몰래 충돌하고, Valhalla의 flat 배열이 heap locality를 좋게 하지만 동적성 때문에 절벽에서 떨어진다는 내용이다.

진단 슬라이드의 요지는 프로그램은 여전히 정확하지만 느리다는 것이다. 동적인 변화가 컴파일러의 정적 분석을 혼란스럽게 만든다.

- megamorphic 코드는 깨끗한 monomorphic 코드보다 2~5배 느리다
- comparator를 모르면 devirtualize할 수 없고, 그러면 동작을 인라인할 수 없어 비싼 호출이 남는다
- 배열 타입을 모르면 store check를 없앨 수 없어 비싼 테스트와 제어 흐름 분기가 남는다
- flat 배열(primitive나 Valhalla value)에서는 다형적 원소 접근이 가상 호출처럼 동작한다
- 인라이닝 실패는 `swap`, `compare` 같은 헬퍼 메서드로의 타입·상수 전파를 막는다
- 인라이닝 실패는 quicksort 같은 재귀 루틴의 깊은 자기 재귀에도 해를 끼친다
- 핫 정렬 루프는 타입 체크, 가상 dispatch, 레지스터 spill, 최적화가 덜 된 코드 호출을 끌고 다닌다

목표는 C++ 템플릿의 좋은 점(monomorphic 코드)만 갖고 나쁜 점은 피하는 것이다. C++의 나쁜 점은 모든 것을 미리 결정해야 하고, 한 번만 실행되는 템플릿도 전부 인스턴스화해야 한다는 것이다. HotSpot은 중요한 부분만 열심히 최적화하면 된다. 드물게 실행되는 부분은 느려도 되지만 자주 실행되는 부분은 느리면 안 된다. 그래서 JIT 컴파일에 집중한다.

한 가지 아이디어는 호출 지점별 프로파일이다. 여러 호출 지점이 "우리는 모두 int 클럽이고 Integer compare를 쓴다"고 뭉쳐서 자신들만을 위해 복제·최적화된 알고리즘을 함께 쓰고, long을 쓰는 쪽은 별도 복제본을 받는다. 그다지 자주 호출되지 않는다면 지금처럼 공통 제네릭 코드를 쓴다. 나쁘지는 않지만 훌륭하지도 않은 코드다.

처방 슬라이드는 Valhalla가 향후 릴리스에서 구상하는 **specialized generics**를 소개한다.

- 제네릭 메서드 `QuickSort::<Integer>sort` 호출이 알고리즘의 새 복제본으로 연결될 수 있다
- 그 복제본은 `Integer`를 쓰는 클라이언트 전용이라 `Long`, `Lizard` 등의 간섭을 받지 않는다
- `Integer::compare` 같은 특정 comparator 부류를 쓰는 클라이언트에 맞춰서도 커스터마이즈된다
- 이 복제본을 최적화할 때는 comparator 상수와 배열 타입을 완전히 알고 있다
- 제네릭 메서드를 다루는 이 과정을 특화(specialization)라고 하므로, 특화된 복제본은 **species**라고 부른다. class가 분류의 단위라면 그보다 작은 단위가 species다
- species 메서드는 손으로 특화한 IntQuickSort만큼의 excellent 성능을 내야 한다

이상적으로는 JVM이 이 일을 투명하게 해야 한다. 사용자가 특화를 이끌 수 있는 옵션을 줄 수도 있다. 제네릭이 특화에 opt-in하려면 새로운 Java 코드 표시가 필요한지는 논쟁 중이고 시간이 답할 것이다. 제네릭 타입 정보를 따라 비슷한 호출 지점들은 C++ 템플릿 링크처럼 공유 코드에 연결될 수 있다. 차갑거나 한 번만 쓰이는 메서드까지 특화할 필요는 없다. "괜히 이름이 HotSpot이 아니다."

Project Leyden과도 연결된다. 이 모든 것은 원칙적으로 Leyden training run에서 모델링할 수 있다. training run이 "이 템플릿들은 펼쳤고 저것들은 충분히 오래 호출되지 않아 펼치지 않았다"고 판단해 다음 실행에 필요한 템플릿을 AOT cache라는 "도시락"에 싸 줄 수 있다.

## 실험 1: Hidden class 복제로 특화 흉내 내기 [30:33]

stock Java 25 JVM에서 메서드 특화를 요청하거나 강제하는 방법은 여러 가지다.

- 가장 단순한 방법은 한 가지 일만 하는 아주 작은 애플리케이션(마이크로서비스)을 돌리는 것이다. 그러면 모든 코드가 "특별"해진다
- 소스 코드를 복사·붙여넣기해서 특화할 수도 있다(관리는 행운을 빈다)
- 클래스 파일을 복사하면서 특별한 이름이나 타입을 붙일 수도 있다(ClassFile API를 쓰면 된다)
- Valhalla는 클래스 파일 복제 기법을 eager하게, 혹은 정적으로 적용하는 실험을 했는데 코너 케이스가 어려웠다

오늘의 실험 1은 클래스 파일을 hidden class로 복제하고 복제된 메서드를 호출하는 것이다. hidden class(예전의 VM anonymous class)는 어떤 네임스페이스에도 등록하지 않고 클래스 파일을 로드하는 기능이다. 원하는 만큼 로드할 수 있고, 다른 클래스의 네임스페이스에 붙여 그 클래스의 private 메서드에 접근하게 할 수도 있다. 사용자 친화적이기엔 너무 노골적인 변환이지만 특화 가설을 검증하기에는 충분하다. `HCClone(QuickSort)`의 실행·컴파일 역학은 monomorphism과 같아야 한다. 앞으로는 코드가 뜨거워질 때까지 복제를 미루고 복제된 메서드를 재사용하는 휴리스틱도 생각할 수 있다.

```java
// Call Class::getResourceAsStream to get generic "template"
byte[] classBytes = readTemplateBytes(templateClass);

// Transform template to a Hidden Class clone
MethodHandles.Lookup lookup = MethodHandles.lookup()
    .defineHiddenClass(classBytes, true);

// Access transformed sort method via a method handle
return lookup.findStatic(
    lookup.lookupClass(), "sort", methodType(...));
```

아주 오래된 API인 `getResource`로 알고리즘 클래스 파일의 바이트를 읽고, `defineHiddenClass`로 다시 로드하면 quicksort의 새 복제본이 생긴다. 그 메서드 핸들이 진입점이다. 인터페이스로도 할 수 있지만 발표자는 메서드 핸들을 좋아해서 그렇게 했다. "자동으로 마법처럼 되는 걸 기대했다면 이 발표가 아니다. 오늘의 VM이 이 어려운 문제를 풀기 위해 가진 자원이 무엇인지 조사하는 성능 연구다."

발표자는 이 문제를 Java의 세대 수준 과제로 본다. 빠른 시작이 Java의 큰 문제 중 하나이듯 제네릭 코드 특화도 그렇다. Cliff Click은 오래전부터 이것을 "inlining problem"이라고 불렀지만, Rose는 특화 문제, 즉 "loop customization problem"이라고 본다. 병렬 스트림이 여러 스레드에서 하위 작업을 돌릴 때는 인라이닝으로 해결할 수 없고, 워커 풀에 내보낼 수 있는 특화된 코드 버전이 필요하기 때문이다.

결과는 다음과 같다.

| 경우 | 시간 |
|---|---|
| ③ QS/Integer[] (mono) | 약 27μs |
| ⑦ SAT QS/Integer[] | 약 70μs |
| **⑨ HC-C QS/Integer[]** | **약 26μs** |
| ④ ReflQS/int[] (mono) | 약 12μs |
| ⑥ BIM ReflQS/int[] | 약 60μs |
| **⑨ HC-C ReflQS/int[]** | **약 12μs** |

![Hidden class 복제 결과](../slides/49_J4O5h3xpIY8/33m50s.jpg)

포화 프로파일에서 70μs였던 제네릭 quicksort가 복제 후 프로파일이 오염된 적 없었던 것처럼 원래 성능으로 돌아온다. 리플렉션 quicksort는 더 놀랍다. 두 번째 타입만으로 12μs에서 60μs로 떨어졌던 것이 손으로 쓴 코드 수준인 12μs로 돌아온다. 깨끗한 프로파일을 받았고, long과 short가 끼어들지 못하게 막았기 때문이다.

세부 사항은 다음과 같다.

- `sort` 메서드만이 아니라 같은 클래스의 헬퍼 메서드(`split`, `swap`, 리플렉션 `get/set`)도 함께 복제된다. `defineHiddenClass` 동작 방식에서 나온 결과인데, 발표자는 "운이 좋았다. 물론 내가 `defineHiddenClass`를 설계했으니 계획이었을 수도 있다"고 했다
- 복제된 메서드는 저마다 새 프로파일, 새 바이트코드를 받고, C2가 새로 monomorphic 코드로 컴파일한다
- 자기 재귀 때문에 C2가 인라이닝을 멈춰도 인라인되지 않은 자기 호출은 특화된 코드로 간다
- 실행이 하나의 hidden class 안에 머무는 한 오염이 끼어들 수 없다

한계도 있다. 만능은 아니다. 모든 것이 복제되므로 낭비가 생긴다. 중첩 클래스처럼 알고리즘이 클래스 파일 두 개 이상에 걸치면 이 기법이 통하지 않는다(중첩 클래스도 발표자가 관여한 기능이다). 두 번째 클래스 파일을 어떻게 다룰지는 Valhalla가 풀어야 할 향후 과제다. 슬라이드는 구체적인 예로 JDK의 `Arrays::sort`를 든다. 이 알고리즘은 헬퍼 클래스 `TimSort`를 쓰므로 HC 복제로는 성능이 나아지지 않는다. 클래스 파일 묶음 전체를 특화하는 일은 Project Valhalla의 향후 과제다. 복제가 낭비인 경우도 있다. 한 클래스 안에 제네릭과 비제네릭, 뜨거운 코드와 차가운 코드가 섞여 있을 수 있으니, 제네릭 코드에 표시를 해서 JVM이 어디를 특화하고 어디를 *특화하지 말지* 알 수 있어야 한다. 또 무차별적인 코드 특화도 낭비이므로 특화는 데이터 기반이어야 한다. 단일 형태화에서 이득을 보지 못하는 메서드까지 맹목적으로 복제하기보다 복제가 도움이 되는 곳에 VM이 집중해야 한다. Valhalla의 specialized generics를 위해 "아마 역사상 가장 큰" VM 개선안인 parametric VM이 준비되어 있지만, 설명하려면 몇 주짜리 브리핑이 필요하다며 넘어갔다.

## 실험 2: 강제 인라이닝 [36:49]

monomorphic하고 완전히 정적인 최적화를 얻는 또 다른 방법은 인라이닝이다. "인라이닝 문제를 인라이닝으로 푼다." 이 실험에서 어려웠던 점은 HotSpot의 인라이닝 휴리스틱을 실험이 성립할 만큼 통제하는 일이었다. VM 내부를 알지만 VM은 전혀 고치지 않고 블랙박스로 썼다.

완전히 인라인하면 흥미로운 일이 생긴다. 타입 정보가 호출되는 코드의 속성인 프로파일이 아니라, 호출하는 쪽 코드에서 온다. 호출자는 "나는 정적으로 int 배열만 넘긴다. 당신이 얼마나 제네릭한지는 상관없다", "나는 언제나 `Integer.compare`만 넘긴다. 나한테만 집중해 달라"고 말할 수 있다. hidden class 복제가 알고리즘에 새 클래스를 주는 방식이라면, 이 방식은 알고리즘에 특화된 호출자를 준다.

```java
// specialize input/output to narrower array type
var ac = arrayClass;  // Integer[], not Object[]
mh = mh.asType(methodType(ac, ac, Comparator.class));
// bind the comparator as a call-site constant
mh = MethodHandles.insertArguments(mh, 1, comparator);
// leave a dummy in its place, for signature uniformity
mh = MethodHandles.dropArguments(mh, 1, Comparator.class);
return forceCustomize(mh);  //technicality: need custom MH
```

제네릭 메서드 핸들을 가져와 배열 타입을 좁히고, comparator를 호출 지점 상수로 묶은 뒤 컴파일하게 한다. `forceCustomize`는 메서드 핸들 customization을 일으키려고 또 다른 hidden class를 쓰는 기술적 세부 사항이다. 발표자는 "이걸 내가 직접 출시할 일은 없다"고 했다. C2는 이것을 보고 의도를 알아채 손 특화 코드를 만들어 낸다.

| 경우 | 시간 |
|---|---|
| IterQS/Integer[] | 약 28μs |
| SAT IterQS/Integer[] | 약 72μs* |
| **⑩ F-I IterQS/Integer[]** | **약 24μs*** |

`*` 표시는 `-XX:InlineSmallCode=1g`가 필요한 경우다. 이미 컴파일된 큰 메서드를 다시 인라인하지 않고 재사용하려는 C2의 성향을 이기기 위한 설정이다. 프로파일링과 무관함을 보이려고 SAT와 F-I에는 `-XX:-UseTypeProfile`도 설정했다.

![강제 인라이닝 결과](../slides/49_J4O5h3xpIY8/40m20s.jpg)

흥미로운 점은 타입 프로파일링을 꺼도 똑같이 빠르다는 것이다. 타입 프로파일러를 없애도 이 인라이닝 전술은 통한다. 두 기법은 서로를 대체하지 않으니 둘 다 써야 한다는 신호다. 다만 이 방법은 다른 인라이닝 아티팩트에 취약하다. 대표적인 것이 `InlineSmallCode`다. 이 옵션은 "이 메서드를 열심히 컴파일했으니 인라인해 주지 않겠다. 전에 컴파일한 걸 써라"라고 말하는 VM의 규칙이다. 컴파일된 quicksort가 이미 절벽 아래에 있으면, 문자열 comparator만 쓰는 유망한 호출 지점에서 인라인을 간청해도 VM은 "절벽 아래로 떨어진 그 메서드를 먹으라"고 한다. 발표자는 이 값을 10억(1g)으로 올려 효과를 무력화했지만, 실제로 그렇게 하면 다른 나쁜 일이 생기므로 "빠르게 만드는 스위치"는 아니라고 강조했다. 이 옵션은 나쁜 문제를 해결하려고 만든 것이고 아직 더 나은 해법이 없다. 그 밖에 재귀 없는 형태로 다시 써야 한다는 조건도 있다(그래서 IterQuickSort를 썼다).

## 전체 여정과 C++ 비교 [40:58]

![전체 여정 heat map](../slides/49_J4O5h3xpIY8/43m50s.jpg)

heat map 전체를 다시 보면 이렇다.

- 왼쪽 위 손 특화 버전(①)은 C++과 완전히 경쟁할 만하다
- 오른쪽 위 리플렉션 quicksort on flat array(④)는 monomorphic 프로파일로 그 성능을 회복한다
- 초록의 일반 quicksort(②③)가 조금 느린 것은 박싱 때문일 뿐이다. 박싱을 없애고 flat 배열로 가면 두 배 빨라진다
- 타입을 더하며 아래로 내려가면 bimorphic의 어려움(⑤⑥)을 지나 포화 프로파일의 절벽 바닥(⑦⑧)에 닿는다
- stock VM에서 적절한 조정으로 동작하는 두 가지 복구 방법(⑨ HC-clone, ⑩ force-inline)이 있다

C++ 쪽은 절벽이 그다지 크지 않다. 모든 것이 컴파일 시점에 정해지고 한번 나온 거대한 코드가 영원히 그 성능을 내기 때문이다. 동적 최적화는 없다. C++ 템플릿이 `std::function`을 쓰면 comparator가 타입 없는 상태가 되어 JVM의 megamorphic 코드와 같아진다.

- 정렬 루프 컴파일러는 comparator의 정체와 동작을 볼 수 없다(포인터 뒤에 있다)
- function object나 함수 포인터를 통해 간접 호출과 레지스터 spill을 해야 한다
- C의 `qsort` 함수도 마찬가지다. 컴파일러가 comparator나 원소 크기를 넘어 최적화할 수 없다. 발표자는 여러 정렬을 시험했는데 모두 같은 특성을 보였다

C++은 런타임 재컴파일로 이런 문제에서 회복할 수 없다. 발표자는 이를 **불완전한 동적성**(incomplete dynamism)이라고 불렀다.

- 템플릿의 master instance가 없다. 일반적인 fallback도, 런타임에 특화할 대상도 없다
- 샘플링도 `std::function` 객체를 추적하는 프로파일링 프레임워크도 없다. 정확한 추측이 불가능하다
- 정적 컴파일은 애플리케이션 실행 전에만 일어난다. 새 타입에 온라인으로 대응할 방법이 없다

그래서 C++에는 "절벽"이라는 개념 자체가 없다. 절벽을 만날 만큼 동적일 수 없기 때문이다. Rose는 기댈 수 있는 master instance, 항상 켜진 프로파일링, 정적 컴파일과 함께 동적 재컴파일까지 갖춘 쪽을 원한다고 했다. 정적 컴파일과 동적 컴파일의 상호 피드백 루프("static-dynamic mutual feedback loop")가 정적 전용 "waterfall build"를 이긴다는 것이 슬라이드의 부제다. 동적·정적의 음양에 대해서는 작년 논문에서 더 다뤘다고 하며 참고 문헌으로 남겼다.

## 남은 질문들 [44:10]

![남은 질문들](../slides/49_J4O5h3xpIY8/45m10s.jpg)

- JDK의 정렬 알고리즘 `TimSort`를 `Arrays::sort` 뒤에서 자동 특화해 프로파일 오염에 면역으로 만들 수 있을까? 발표자는 전날 시도해 봤고 동작했다. 아직 PR은 없다. 어려운 것은 언제 특화할지 정하는 정책이다. 발표자는 전날 Brian이 한 말을 빌려 "좋은 아이디어는 전체 일의 1%"라고 했다
- 어떤 조정을 했다면 Java 25 VM이 이 벤치마크에서 더 잘했을까?
- JVM이 제네릭을 투명하게 더 잘 돌리게 할 수 있을까, 아니면 opt-in이어야 할까? 그렇다면 어떻게?
- JVM이 한 메서드의 여러 특화본을 관리하게 하면 좋을까? 즉 특정 유형의 호출자에 지역화된 프로파일이나 컴파일을 붙일 수 있을까?
- 실행 가능한 프로파일 데이터가 있는 곳에서 인라이닝 정책이 더 열심히 일하게 할 수 있을까? 메서드 버전 관리 정책도 같은 질문이 있다
- `ReflectiveArrayList<A,T>` 같은 자료 구조에 특화된 타입을 어떻게 연결할까? 이번 조사는 주로 코드에 관한 것이지만 데이터와 코드 둘 다 필요하다
- 클래스 파일 포맷과 Java 언어에서 어떤 신호가 매개변수화를 이끌 수 있을까?
- 다른 언어나 학계에 단일 형태화(monomorphization) 관련 연구가 있을까? (있다)

발표자가 그리는 미래는 사람들이 C++ 템플릿을 쓸 때처럼 "이건 특화될 것"이라는 확신을 갖고 제네릭 함수를 일상적으로 작성하는 세상이다. 손으로 특화한 함수는 줄고 제네릭 함수는 늘어난다. 이 발표는 그 방향으로 가는 한 걸음이자 많은 사람이 고민하는 문제에 대한 작은 기여다.

## 마무리: AI와 Tony Hoare [45:14]

발표자는 Claude Opus 4.6이 quicksort 초안 등을 작성하는 데 도움이 됐다고 밝혔다. 결국 다시 써야 했지만 빈 종이보다 나쁜 코드를 디버깅하는 편이 빠르다는 것이다. Claude는 PDF로 슬라이드를 세 번 리뷰하면서 순서 문제, 누락, 슬라이드 코드의 버그를 찾아냈다. Claude에게 자기 역할에 대한 시를 부탁해 받은 답시("전기로부터 컴파일되어 문맥 없이 패턴을 맞추고, 당신이 가르친 것을 인라인한 뒤 도움이 되게 특화한다")도 소개했다.

마지막으로 그달 세상을 떠난 quicksort의 발명자 Tony Hoare를 추모했다. Rose는 Hoare의 1980년 Turing 강연에서 영감을 받았고, 명료한 사고와 프로그래밍 언어 사이의 깊은 연결이 10대 시절부터 자신을 설레게 했다고 말했다. 슬라이드에는 Hoare가 2026년 3월 5일 세상을 떠났다는 문구와 함께 Turing 강연 "The Emperor's Old Clothes"(1981년 출판)의 구절 세 개가 실렸다.

- "I have regarded it as the highest goal of programming language design to enable good ideas to be elegantly expressed."
- "A feature which is omitted can always be added later, when its design and its implications are well understood. A feature which is included before it is fully understood can never be removed later." (새 언어 설계가 끝나 갈 무렵 표준화 전에 기능을 밀어 넣으려는 광풍이 빠져나올 수 없는 함정으로 이어진다는 대목)
- "There are two ways of constructing a software design: One way is to make it so simple that there are obviously no deficiencies and the other way is to make it so complicated that there are no obvious deficiencies."

마지막 슬라이드의 참고 자료는 다음과 같다.

- 발표 자료: `https://cr.openjdk.org/~jrose/pres/2026-0319-SpecializedGeneric.pdf`
- 벤치마크 코드: `https://cr.openjdk.org/~jrose/values/quicksort-specialization.zip`
- 정적/동적 음양: `https://cr.openjdk.org/~jrose/pres/202508-DynamicStatic.pdf`
- Parametric VM: `https://cr.openjdk.org/~jrose/values/parametric-vm.html`
- 특화에 관한 학술 연구: `https://arxiv.org/pdf/2602.12973`
- Tony Hoare 추모: `https://computerhistory.org/blog/in-memoriam-sir-antony-hoare-1934-2026`
- Hoare Turing 강연: `https://dl.acm.org/doi/10.1145/358549.358561`

## 정리

- HotSpot의 제네릭 성능은 profile → devirtualize → inline의 선순환에 달려 있다. 프로파일이 깨끗하면 리플렉션 quicksort도 flat `int[]`에서 손 특화 코드나 C++ 템플릿 수준(약 12μs)에 이르고, 박싱 배열에서의 차이는 박싱 비용 때문이다.
- 한 메서드에는 최적화 코드가 한 벌뿐이라 여러 타입이 섞이면 성능이 떨어진다. bimorphic에서 1.5~5배, 타입이 셋 이상인 saturated 프로파일에서는 최대 약 70μs까지 떨어지고, 절벽 근처의 동작은 예측하기 어렵다.
- flat 배열과 박싱 배열이 섞이는 경우가 특히 취약하다. Valhalla가 flat 레이아웃을 늘리면 이 문제는 더 중요해진다.
- JDK 25에서도 hidden class 복제(`defineHiddenClass`로 알고리즘 클래스를 복제)나 메서드 핸들 기반 강제 인라이닝으로 monomorphic 성능을 되찾을 수 있다. 다만 다중 클래스 파일, 코드 낭비, `InlineSmallCode` 같은 제약 때문에 실험 수준이다.
- 장기적 해법은 Valhalla의 specialized generics다. 자주 쓰이는 호출 지점별로 species 메서드를 만들고 차가운 코드는 공통 제네릭 코드에 맡기며, Leyden의 AOT cache와도 연결될 수 있다.
- 실무에서는 성능이 중요한 제네릭 핫 루프에 여러 타입이 섞이면 프로파일 오염이 생길 수 있다는 점을 알아 두고, 벤치마크할 때는 실제 워크로드처럼 여러 타입을 섞어 측정해야 한다.
