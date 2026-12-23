---
index: 64
id: 2BGyeeRmUyE
title: "Beyond Java’s Vector API: A Quest for a Lower Level API"
title_ko: "Java Vector API 너머: 더 낮은 수준의 API를 찾아서"
speakers: ["Vladimir Ivanov (Oracle)"]
type: talk
category: runtime
tags: ["Vector API", "SIMD", "Project Panama", "Hardware Intrinsics", "FFM API", "jextract", "HotSpot C2", "AVX-512"]
tldr: "Vector API는 11번째 인큐베이션을 맞은 지금 Lucene과 Netflix에서 성과를 내고 있지만, 사용자 요구는 '더 쉽게'와 '더 하드웨어 가깝게' 양쪽으로 갈라진다. Vladimir Ivanov는 후자를 위한 사고 실험으로, C 컴파일러의 intrinsic 헤더(immintrin.h 등)를 jextract와 FFM으로 Java에 그대로 노출하고 JIT이 그 작은 네이티브 함수를 인라인하고 레지스터를 특화해 명령어 하나로 만드는 하드웨어 intrinsic API 구상을 소개한다. 이 API는 Vector API를 대체하지 않고 보완하며, 실제 CPU 디스패치는 ISA 지원 여부가 아니라 마이크로아키텍처 단위로 결정해야 한다고 강조한다."
---

## 개요

발표자 Vladimir Ivanov는 Oracle Java Platform Group의 Consulting Member of Technical Staff다. 소개 슬라이드에 따르면 HotSpot JVM에서 JIT 컴파일과 대체 언어 지원을 전문으로 하며, 2005년 Sun Microsystems에 합류한 뒤 Panama, Leyden, Valhalla 등 여러 OpenJDK 프로젝트에 기여해 왔다. Vector API의 초기 프로토타입부터 C2 쪽 구현까지 관여한, 이 주제의 당사자라 할 만한 사람이다.

발표는 "The Plan: Past, Present, and Future"라는 세 단어로 시작한다. Past와 Present는 Vector API의 진화와 현재 상태이고, Future는 Project Panama 맥락에서 본 성장 기회, 구체적으로는 "Hardware Intrinsic APIs (hypothetical & not so)"다. 괄호 속 표현처럼 뒤쪽 절반은 확정된 계획이 아니라 사고 실험(thought experiment)이며, 발표자도 safe harbor 슬라이드를 띄우며 "제 말을 그대로 믿고 돈을 걸지 마세요, 걸었다가 잃어도 탓할 사람은 없습니다"라고 농담한다.

전체 흐름은 다음과 같다.

| 구간 | 내용 |
|---|---|
| 01:11 ~ 07:50 | Vector API의 동기, 목표, `Vector<E>`/shape/연산, 마일스톤, 도입 사례(Lucene, Netflix), JDK 버전별 변화, 남은 일 |
| 08:05 ~ 15:30 | 사용자 피드백이 "더 쉽게"와 "더 하드웨어 가깝게"로 갈라진다는 진단. pre/post-loop 문제와 Babylon, `VPMULDQ` 사례와 "snowflake" 명령어 |
| 15:30 ~ 22:30 | 하드웨어 intrinsic API 사고 실험: 하드웨어 지형(AVX-512, AVX10, SVE, RVV), 궁극적 목표, 설계 고려사항, naive API와 평가 기준 |
| 22:35 ~ 25:10 | 2015년의 해법 Machine Code Snippets(MCS) |
| 25:15 ~ 34:00 | 2026년의 도구(FFM, jextract)로 intrinsic을 "C API"로 모델링하고, JVM이 네이티브 코드를 템플릿으로 삼아 최적화하는 구상 |
| 34:00 ~ 40:05 | 아직 없는 조각들, critical call, CPU 디스패치는 마이크로아키텍처 문제라는 논점 |
| 40:10 ~ 42:25 | 정리: 독립적인 기능들의 조합, Vector API와의 관계 |
| 42:25 ~ 50:19 | Q&A |

이 글은 슬라이드의 코드와 표를 가능한 한 그대로 옮기고, 발표자가 당연하게 넘어간 배경(SIMD lane, mask, tail 처리, intrinsic, calling convention 등)은 별도로 설명한다. 발표자가 실제로 한 말과 필자의 보충 설명을 구분하기 위해, 보충 부분은 "필자 보충" 또는 "배경"으로 표시한다. 같은 컨퍼런스에서 JIT 자동 벡터화의 최근 개선을 다룬 [#14](../talks/14-h45cGYc6xP8.html), FFM API와 jextract를 라이브 코딩으로 보여 준 [#41](../talks/41-_4bEHwJ4Bdk.html), Babylon의 code model을 다룬 [#46](../talks/46-uX7R_QTHeUI.html), GPU 쪽 접근인 HAT를 다룬 [#24](../talks/24-92kiWnObur8.html)를 함께 읽으면 맥락이 잘 이어진다.

## 배경: SIMD, lane, 그리고 벡터화 [00:39]

본론에 들어가기 전에, 발표자가 청중이 안다고 가정한 개념을 짧게 정리한다(필자 보충).

현대 CPU에는 일반 정수 레지스터(64비트)와 별도로 128/256/512비트 크기의 **벡터 레지스터**가 있다. x86에서는 `xmm`(128비트, SSE), `ymm`(256비트, AVX/AVX2), `zmm`(512비트, AVX-512)이라 부르고, ARM에서는 NEON의 `v` 레지스터(128비트)와 SVE의 가변 길이 `z` 레지스터, RISC-V에서는 RVV의 가변 길이 벡터 레지스터가 있다. 512비트 레지스터 하나에는 `int` 16개, `float` 16개, `long` 8개, `byte` 64개가 들어간다. 이 칸 하나하나를 **lane**이라 한다.

SIMD(Single Instruction, Multiple Data) 명령어는 lane 전체에 같은 연산을 한 번에 적용한다. 예를 들어 AVX-512의 `vpaddd zmm0, zmm1, zmm2`는 `int` 16쌍을 한 명령으로 더한다. 스칼라 루프로 16번 돌 일을 1번에 하니, 메모리 대역폭이 받쳐 주는 한 이론상 최대 16배 빨라진다.

Java 개발자가 이 명령어를 쓰는 길은 지금까지 크게 둘이었다.

- **자동 벡터화(auto-vectorization)**: C2의 SuperWord 같은 최적화가 평범한 `for` 루프를 보고 스스로 SIMD 코드를 만든다. 코드를 바꿀 필요가 없지만, 루프 모양이 조금만 달라도(메서드 호출, 분기, 의존성, 혼합 타입 등) 벡터화가 조용히 실패한다. 발표자가 "fragile"이라 부르는 이유다. JDK 21~26 사이 자동 벡터화가 얼마나 넓어졌는지는 [#14](../talks/14-h45cGYc6xP8.html)에 자세하다.
- **JVM intrinsic**: `Arrays.equals`, `String.indexOf`, CRC32, AES 같은 특정 JDK 메서드는 JIT이 손으로 짠 SIMD 어셈블리 스텁으로 바꿔치기한다. 빠르지만 JDK 개발자가 메서드마다 VM 안에 직접 구현해야 하고, 사용자 코드에는 적용되지 않는다.

Vector API는 이 둘 사이의 세 번째 길로, "벡터 연산을 명시적으로 쓰되 플랫폼 독립적으로"를 목표로 한다.

## Vector API의 동기와 목표 [01:11]

발표자는 Vector API의 처음 동기를 한 문장으로 요약한다. **데이터 병렬(data-parallel) 연산을 크로스 플랫폼 API로 노출하는 것**이다. JIT 컴파일러에 이미 자동 벡터화가 있지만 깨지기 쉬우니, 예측 가능성이 필요한 상황을 위한 API가 필요했다.

슬라이드 "Vector API: Project Goals"에 적힌 세 가지 목표는 다음과 같다.

1. **Maximally expressive and portable API**
   - "principle of least astonishment"(최소 놀람의 원칙): 코드를 보면 실제로 무슨 일이 일어나는지 이해할 수 있어야 한다.
   - 연산과 데이터 타입을 균일하게 커버한다. 타입마다 다른 특이한 API를 만들지 않고 벡터 타입과 연산을 통합한다.
   - type-safe.
2. **Performant**
   - 예측 가능한 성능, 생성 코드의 높은 품질.
   - 기존 자동 벡터화와 경쟁할 수 있는 수준.
3. **Graceful performance degradation**
   - 네이티브 아키텍처의 "구멍(holes)"에 대한 fallback. 특정 하드웨어가 어떤 연산을 지원하지 않을 때 그냥 깨지거나 성능 이점을 한꺼번에 잃는 것이 아니라, 조금씩 느려지는 방식이어야 한다.

이 세 목표는 발표 후반에서 하드웨어 intrinsic API와 대비할 때 다시 등장한다. 특히 3번 "점진적 성능 저하"는 Vector API의 정체성에 가깝다. 같은 코드가 AVX-512 머신, AVX2 머신, NEON 머신, 심지어 벡터 유닛이 없는 머신에서도 정확히 같은 결과를 내야 하고, 어디서나 동작하되 빠르기만 다를 뿐이어야 한다. 이 제약 때문에 특정 플랫폼에만 있는 명령어를 API에 넣기가 어려워지며, 그것이 발표 제목의 "Beyond"가 가리키는 지점이다(필자 해석).

## Vector\<E\>: shape, 연산, 데이터 [02:46]

### Shape와 species

![Vector<E> shapes: Byte/Short/Integer/Long 벡터, 64비트에서 512비트 이상까지](../slides/64_2BGyeeRmUyE/03m00s.jpg)

API의 중심은 `Vector<E>`, 즉 원소 시퀀스다. 슬라이드에는 `Vector<Byte>`/`ByteVector`, `Vector<Short>`/`ShortVector`, `Vector<Integer>`/`IntVector`, `Vector<Long>`/`LongVector`가 그려져 있고(실제로는 `FloatVector`, `DoubleVector`도 있다), 크기는 64비트부터 512비트까지, 그리고 그 이상이다. 발표자는 AArch64(SVE)가 최대 2,048비트 벡터를 광고한다고 덧붙인다.

핵심 아이디어는 **벡터가 레지스터 크기라는 점**이다. 그래서 복사가 거의 공짜여야 하고, 벡터는 메모리에 사는 객체가 아니라 값(value)이다. 발표자의 표현으로 "벡터를 메모리에 내려놓아야 하는 순간 게임에서 진 것"이다.

배경(필자 보충): Vector API에서 "shape"는 비트 크기(`S_64_BIT`, `S_128_BIT`, `S_256_BIT`, `S_512_BIT`, `S_Max_BIT`)를, "species"는 원소 타입과 shape의 조합(`VectorSpecies<Float>` = float × 256비트 등)을 뜻한다. `FloatVector.SPECIES_PREFERRED`는 현재 CPU에서 가장 효율적인 shape를 런타임에 고른 species로, 같은 코드가 AVX2 머신에서는 8 lane, AVX-512 머신에서는 16 lane으로 동작하게 해 준다. 이것이 "이식성"의 실체다. 그리고 `Vector` 객체가 실제로 힙에 할당되지 않으려면 C2가 박싱을 제거해야 하는데, 이를 언어 차원에서 보장하는 것이 Valhalla의 value class다. 뒤에서 나오는 "public API가 되려면 Valhalla가 필요하다"는 말은 이 맥락이다.

### Operation × Shape × Data

발표자는 Vector API를 세 축으로 설명한다. 벡터 **연산(Operation)**, 벡터 **shape**, 그리고 이들이 다루는 **데이터(Data)**다. 데이터는 힙(primitive 배열)에 있을 수도 있고 오프힙(`MemorySegment`)에 있을 수도 있어서, 벡터를 네이티브 메모리에서 로드하고 저장할 수 있다. 예제는 내적(dot product)이다.

```java
// dotProduct(a,b) = a[0]*b[0] + ... + a[n]*b[n]

// float[] a, b;
var SPECIES = FloatVector.SPECIES_PREFERRED;
…
for (…) {
    var va = FloatVector.fromArray(SPECIES, a, i);
    var vb = FloatVector.fromArray(SPECIES, b, i);
    result = va.lanewise(MUL, vb).reduceLanes(ADD);
}
…
```

슬라이드는 루프 헤더를 `…`로 생략하고, `result = ...`도 누적(`+=`)이 아닌 형태로 단순화해 두었다. 핵심은 세 축이 코드에서 깔끔하게 분리된다는 점이다. `SPECIES`가 shape를, `lanewise(MUL, …)`와 `reduceLanes(ADD)`가 연산을, `fromArray(…, a, i)`가 데이터 접근을 맡는다.

### 연산의 종류

슬라이드(04m25s)에 나열된 연산 범주는 다음과 같다.

| 범주 | 의미 (필자 보충 예시) |
|---|---|
| Masked vs non-masked | mask가 켜진 lane에만 연산 적용. `va.add(vb, mask)` |
| Lane-wise | lane별 독립 연산. `lanewise(MUL, vb)`, `add`, `min`, `abs` |
| Cross-lane (shuffles) | lane 사이 원소 재배치. `rearrange(shuffle)`, `slice` |
| Casts | 원소 타입 변환. widening(int→long), narrowing(long→int), `convertShape`/`castShape` |
| Reductions | 벡터를 스칼라 하나로. `reduceLanes(ADD)`, `MAX` |
| Scatter/gather | 여러 위치에서 모아 로드(gather), 여러 위치로 흩어 저장(scatter). 인덱스 배열 기반 `fromArray(species, a, offset, indexMap, mapOffset)` |

배경(필자 보충), **mask**: `VectorMask<E>`는 lane마다 켜짐/꺼짐 비트를 가진 값이다. 비교 연산(`va.compare(GT, vb)`)의 결과가 mask이고, mask를 넘기면 꺼진 lane은 연산되지 않거나 원래 값을 유지한다. AVX-512에는 `k0`~`k7`이라는 전용 mask 레지스터가 있고 SVE에는 predicate 레지스터가 있어서 하드웨어가 직접 지원한다. JDK 18의 "vector predication JVM support"(아래 표)가 바로 이 하드웨어 mask를 C2가 활용하게 한 작업이다. mask가 특히 중요한 곳이 배열 끝의 자투리(tail) 처리인데, 뒤의 pre/post-loop 절에서 다시 다룬다.

## 프로젝트 마일스톤 [05:00]

![Vector API 마일스톤: 2015 착수부터 JDK 26의 11번째 인큐베이터까지](../slides/64_2BGyeeRmUyE/05m05s.jpg)

| 시점 | 사건 |
|---|---|
| 2015 | 프로젝트 착수 |
| 2016 | 1. Machine Code Snippets & Super-longs |
| Early 2017 | 2. Vectors as MVTs |
| Late 2017 | 3. Intrinsic-backed Typed Vectors |
| 2021 (JDK 16) | JEP 338: Vector API (Incubator) |
| 2026, March (JDK 26) | JEP 529: Vector API (11th Incubator) |

2015년부터 2021년까지는 prototyping 기간으로, JDK와 JVM 양쪽에서 가장 좋은 구현 방식을 찾기 위해 여러 번 반복했다. 2021년 JDK 16에서 첫 인큐베이터로 나온 뒤 incubating 단계가 이어지고 있고, 타임라인 오른쪽 끝의 "public" 구간은 아직 비어 있다. 발표자는 JDK 26이 바로 전날(발표일 기준) 릴리스되었고 키노트에서도 발표되었다며, Vector API가 11번째 연속 릴리스에서 인큐베이터로 남아 있다고 말한다.

배경(필자 보충): MVT는 Minimal Value Types로, Valhalla 초기(2017년 무렵)의 실험적 value type 프로토타입이다. "Super-longs"는 64비트보다 큰 값을 표현하려던 초기 실험으로 보인다. 즉 Vector API는 시작부터 "레지스터 크기의 값을 Java에서 어떻게 표현하는가"라는 Valhalla의 문제와 얽혀 있었다.

## 도입 사례: Lucene과 Netflix [05:55]

첫 번째 사례는 Apache Lucene이다. 2023년에 Lucene은 Vector API를 시도해 수치에 만족했지만, 인큐베이팅 API에 의존할 방법이 마땅치 않았다. 결국 방법을 찾았고, 지금 Lucene은 Vector API를 쓸 수 있는 환경이면 그것을 쓴다. 슬라이드에는 Chris Hegarty의 PR "Integrate the Incubating Panama Vector API #12311"(2023년 5월 병합)이 나온다.

배경(필자 보충): Lucene이 찾은 방법은, 인큐베이터 모듈(`jdk.incubator.vector`)이 런타임에 있으면 Panama 버전 구현을 쓰고 없으면 스칼라 기본 구현으로 돌아가는 구조다. PR 본문에도 JDK 20을 대상으로 시작해 이후 JDK 21 지원을 추가할 예정이라는 설명이 있다. 벡터 유사도 계산(dot product, cosine, euclidean)이 대상이다.

Chris Hegarty가 2023년 6월 27일 Elastic 블로그 "Accelerating vector search with SIMD instructions"에 쓴 결과는 인덱싱 처리량 약 30% 향상, merge 시간 약 40% 감소, 쿼리 지연 시간의 상당한 개선이었다.

![Netflix 기술 블로그: JDK Vector API로 추천 시스템 최적화, CPU 사용률 7.5%에서 약 1%로](../slides/64_2BGyeeRmUyE/06m50s.jpg)

가장 최근 사례는 몇 주 전(2026년 3월 3일) Netflix 기술 블로그의 "Optimizing Recommendation Systems with JDK's Vector API"다. 데이터 처리 연산 일부를 최적화해 마이크로벤치마크에서 큰 개선을 봤고, 실제 애플리케이션에서도 해당 부분의 CPU 비중이 초기 7.5%에서 약 1%로 떨어졌다고 한다.

## JDK 버전별 변화와 남은 일 [07:15]

![JDK 16~26 Vector API JEP 목록과 각 릴리스의 변경점](../slides/64_2BGyeeRmUyE/07m15s.jpg)

| JDK | JEP | 주요 변경 |
|---|---|---|
| 16 | 338 | Initial release |
| 17 | 414 | + SVML stubs, new JVM intrinsics |
| 18 | 417 | + vector predication JVM support, SVE support |
| 19 | 426 | + FFM integration, new operations & intrinsics |
| 20 | 438 | reincubation (minor bug fixes & perf. enhancements) |
| 21 | 448 | + `VectorMask::xor`, `VectorShuffle` perf. improvements |
| 22 | 460 | + better integration with MemorySegments (java.lang.foreign) |
| 23 | 469 | reincubation |
| 24 | 489 | + new ops (saturated, unsigned min/max), Float16 support, `Vector::rearrange` improvements, SLEEF |
| 25 | 508 | `VectorShuffle` + `MemorySegment`, vector math library improvements, Float16 improvements |
| 26 | 529 | reincubation |

JDK 16 이후 Vector API는 성능뿐 아니라 버그 수정, 새 연산, 새 데이터 타입 측면에서도 크게 좋아졌다. 그래도 아직 public API로 전환할 준비는 되지 않았다.

배경(필자 보충): SVML(Short Vector Math Library, Intel)과 SLEEF(SIMD Library for Evaluating Elementary Functions)는 `sin`, `cos`, `exp`, `log` 같은 초월 함수를 벡터로 계산하는 네이티브 라이브러리다. Vector API의 `lanewise(SIN, …)` 같은 연산은 x86에서는 SVML, AArch64에서는 SLEEF를 호출한다. 이 호출이 뒤에서 나오는 "vector calling convention" 이야기와 연결된다.

![Vector API의 남은 일: Valhalla 의존, 성능 개선, 새 연산과 타입, 데이터 정렬 처리](../slides/64_2BGyeeRmUyE/07m30s.jpg)

"More work to do" 슬라이드의 항목은 다음과 같다.

- **public API를 향한 작업**: 주로 value type 지원(Valhalla)에 달려 있다. 발표자는 이것을 "외부 의존성이자 전제 조건"이라 부른다.
- **성능 개선과 버그 수정**
- **새 벡터 연산과 벡터 타입 지원**: `Vector.slice()`, `Vector<Float16>` 등. 릴리스마다 새 연산이 추가된다.
- **데이터 정렬(alignment) 처리**: API와 JVM 지원 양쪽으로.

즉 API는 기능적으로도 진화하고 구현 품질도 함께 올라가고 있다.

## API의 과제: 상충하는 요구 [08:05]

한 단계 위에서 사용자 피드백을 보면, 어떤 사람들에게는 Vector API가 딱 맞았다. 개선을 제안하거나 불만을 말한 사람들은 두 부류로 나뉜다. **더 쉽게 쓰고 싶은 사람**과, **충분히 저수준이 아니라고 느끼는 사람**이다. 슬라이드는 이것을 Operation/Shape/Data 원 그래프 양쪽으로 뻗은 화살표, "Easier to use"와 "Closer to hardware"로 그린다.

### Easier to use: 데이터 축이 API에 잘 맞지 않는다

![API Challenges: Operation과 Shape는 API에서 잘 분리되지만 Data 축은 아직 아니다](../slides/64_2BGyeeRmUyE/08m40s.jpg)

세 축 중 Operation과 Shape는 API에 아주 잘 들어맞는다. `Vector`와 `VectorSpecies` 클래스로 API 수준에서 명확히 분리되어 있고, 벡터 폭과 원소 타입 양쪽에서 shape에 무관한(shape-agnostic) 코드를 쓸 수 있다(다만 제한적으로). 연산이나 shape를 바꾸기 쉽고 둘은 대체로 직교한다.

데이터 처리 축은 그렇지 않다. 최고 성능을 내려면 벡터 메인 루프만으로는 부족하다. 접근을 정렬하기 위한 스칼라 **pre-loop**와, 데이터 크기가 벡터 폭의 배수가 아닐 때 꼬리를 처리할 **post-loop**가 필요하다. 자동 벡터화에서는 JIT이 이것을 알아서 해 주지만, Vector API에서는 사용자가 명시적으로 써야 한다.

```java
// dotProduct(a,b) = a[0]*b[0] + ... + a[n]*b[n]

for (…) { result += a[i] * b[i]; } // pre-loop

for (…) {
    var va = FloatVector.fromArray(SPECIES, a, i);
    var vb = FloatVector.fromArray(SPECIES, b, i);
    var vc = va.lanewise(MUL, vb);
    vresult = vresult.lanewise(ADD, vc);
}

for (…) { result += a[i] * b[i]; } // post-loop
```

슬라이드의 메시지는 "결국 같은 스칼라 코드를 앞뒤로 두 번 더 써야 한다"는 것이다. 발표자는 "사용 편의성을 중시하는 사람이라면 이런 경우가 슬플 수 있다"고 말한다. 사람들은 자동 벡터화 컴파일러가 해 주는 것처럼 왜 이 구현들을 자동으로 도출해 주지 못하냐고 묻는다.

배경(필자 보충), pre-loop, 메인 루프, post-loop가 각각 무엇을 하는지 구체적으로 풀어 본다.

- **pre-loop(정렬용)**: 벡터 로드/스토어는 주소가 벡터 폭(예: 64바이트)에 정렬되어 있을 때 가장 빠르다. 특히 512비트 접근이 캐시 라인 경계를 넘으면 한 번의 접근이 두 캐시 라인을 건드리게 된다. 그래서 배열 앞부분에서 주소가 정렬될 때까지 몇 개 원소를 스칼라로 처리한다. JIT의 자동 벡터화는 이것을 직접 계산해 넣는다. "More work to do"의 "Data alignment handling" 항목이 바로 이 부분을 API와 JVM에서 지원하겠다는 뜻이다.
- **메인 루프**: 벡터 폭 단위로 처리한다. 위 코드처럼 lane별 부분합(`vresult`)을 벡터로 누적하고, 루프가 끝난 뒤 `reduceLanes(ADD)`로 한 번만 합치는 것이 정석이다. 매 반복마다 reduction을 하는 첫 예제보다 훨씬 빠르다.
- **post-loop(tail)**: 길이가 1003이고 lane이 16이면 메인 루프가 992개를 처리하고 11개가 남는다. 이 꼬리를 스칼라로 처리하거나, mask를 써서 벡터로 처리한다.

현재 API로 흔히 쓰는 형태는 다음과 같다(필자 작성 예시, 정렬용 pre-loop는 생략).

```java
// 필자 보충 예시: 현재 Vector API에서 일반적인 내적 구현
static final VectorSpecies<Float> SPECIES = FloatVector.SPECIES_PREFERRED;

static float dot(float[] a, float[] b) {
    var vsum = FloatVector.zero(SPECIES);
    int i = 0;
    int upper = SPECIES.loopBound(a.length);      // lane 수의 배수로 내림
    for (; i < upper; i += SPECIES.length()) {    // 메인 루프
        var va = FloatVector.fromArray(SPECIES, a, i);
        var vb = FloatVector.fromArray(SPECIES, b, i);
        vsum = va.fma(vb, vsum);                  // vsum += va * vb
    }
    float sum = vsum.reduceLanes(VectorOperators.ADD);
    for (; i < a.length; i++) {                   // post-loop (스칼라 tail)
        sum += a[i] * b[i];
    }
    return sum;
}

// tail을 mask로 처리하는 변형
//   var m = SPECIES.indexInRange(i, a.length);  // 범위 안 lane만 켜진 mask
//   var va = FloatVector.fromArray(SPECIES, a, i, m);
```

`indexInRange` mask를 쓰면 post-loop를 벡터 한 번으로 끝낼 수 있지만, mask 레지스터가 없는 하드웨어에서는 오히려 느릴 수 있다. 어느 쪽이 나은지 사용자가 고민해야 한다는 점 자체가 발표자가 말하는 "데이터 축의 불편함"이다.

### Babylon의 code model: 스칼라 코드를 벡터로 "들어올리기" [10:00]

![Easier to use 쪽 해법: 예측 가능한 자동 벡터화, Scalar => Vector, 벡터화된 스트림, Project Babylon의 code model](../slides/64_2BGyeeRmUyE/10m00s.jpg)

JDK API에는 자동으로 벡터화할 수 있는 기회가 더 있다. 예를 들어 "스트림은 왜 벡터화하지 않느냐"는 질문이다. 슬라이드는 이 방향을 "Predictable Auto-vectorization", "Scalar => Vector: Vectorized streams"로 적는다.

발표자는 이 경우에 가장 잘 맞는 도구가 **Project Babylon에서 개발 중인 code model**이라고 한다. 이를 "스칼라 코드를 벡터로 들어올리기(lifting scalar code to vector)"라 부른다. 스칼라 코드를 code model로 표현할 수 있으면, 그로부터 Vector API 기반 벡터 코드를 자동으로 생성할 수 있다. 프로젝트 초기에 이런 실험이 있었고(자막상 "Young Graves"가 이끌었다고 들리는데, Oracle에서 Vector API 작업을 한 Ian Graves로 추정된다), 초기 JVMLS 발표에서도 다뤄졌다. code model이 Babylon에서 성숙해지면 이 방향에서도 진전을 낼 수 있을 것이다.

배경(필자 보충): Babylon의 code model은 Java 메서드나 람다의 코드를 바이트코드보다 높은 수준의 SSA 형태 IR로 런타임에 얻고, 변환하고, 다른 형태(GPU 커널, SQL, 다른 Java 코드)로 내보낼 수 있게 하는 기능이다([#46](../talks/46-uX7R_QTHeUI.html)). 같은 기반 위에서 GPU용으로 만든 것이 HAT다([#24](../talks/24-92kiWnObur8.html)). 여기서 구상하는 것은 "사용자는 스칼라 루프나 스트림을 쓰고, 라이브러리가 그 code model을 받아 pre/main/post-loop를 갖춘 Vector API 코드로 바꿔 준다"는 것이다. JIT 자동 벡터화와 달리 변환이 라이브러리 수준에서 명시적으로 일어나므로 "예측 가능한" 자동 벡터화가 된다.

발표는 여기서 방향을 바꿔, 나머지 시간 대부분을 반대쪽 요구인 "Closer to hardware"에 쓴다.

## Closer to hardware: VPMULDQ 사례 [11:10]

### 두 개의 곱셈 명령어

![x86 VPMULDQ와 VPMULLQ: 32비트 하위 부분 곱셈 vs 64비트 전체 곱셈, 마이크로아키텍처별 지연과 처리량](../slides/64_2BGyeeRmUyE/11m45s.jpg)

x86에는 `VPMULDQ`(Multiply Packed Doubleword Integers)라는 벡터 명령어가 있다. 각 64비트 lane의 **하위 32비트**만 곱해 64비트 결과를 만든다. 다른 명령어 `VPMULLQ`는 64비트 × 64비트 곱셈을 그대로 한다(결과의 하위 64비트를 취한다). 둘의 차이는 주로 성능이다. 슬라이드의 표(데이터 출처 uops.info)는 다음과 같다.

| ZMM, ZMM, ZMM | VPMULDQ 지연 | 처리량 | μops | VPMULLQ 지연 | 처리량 | μops |
|---|---|---|---|---|---|---|
| Skylake-X | 5 | 0.5 | 1 | 15 | 1.5 | 3 |
| Ice Lake | 5 | 1.0 | 1 | 15 | 3.0 | 3 |
| Alder Lake-P | 5 | 1.0 | 1 | 15 | 3.0 | 3 |

Intel CPU에서 `VPMULDQ`의 지연 시간은 전체 벡터 곱셈의 3분의 1이다. 그래서 성능을 중시한다면 가능한 경우 앞의 명령어를 쓰고 싶다.

배경(필자 보충): uops.info 표의 "Throughput"은 역처리량(reciprocal throughput), 즉 명령어 하나당 평균 사이클 수다. 낮을수록 좋다. Skylake-X에서 `VPMULDQ`는 사이클당 2개를 처리할 수 있고 `VPMULLQ`는 1.5사이클에 1개다. μops 3은 `VPMULLQ`가 내부적으로 32비트 곱셈 3번(하위×하위, 하위×상위, 상위×하위)으로 쪼개져 실행된다는 뜻으로 볼 수 있다. 원래 하위 32비트만 의미 있는 데이터라면 3배 비싼 명령어를 쓸 이유가 없다. 이런 "64비트 lane에 32비트 값을 담아 곱하기"는 큰 수 연산(bignum), 모듈러 곱셈, 해시 함수, 암호 알고리즘(예: Poly1305)에서 흔하다.

### 이 연산을 API에서 어떻게 표현할까

64비트 곱셈은 표현이 명확하다. `LongVector`의 lane-wise 곱셈이고, 인자 두 개짜리 이항 연산이다.

```java
// LongVector va, vb;
va.lanewise(MUL, vb)
```

그런데 `VPMULDQ` 같은 특이한 연산은 어떻게 표현할까. 발표자는 세 가지 선택지를 차례로 보여 준다.

**선택지 1: 전용 연산을 추가한다.**

```java
// LongVector va, vb;
va.lanewise(VPMULDQ, vb);
```

가능은 하지만 플랫폼 특화 연산이다. API 설계에 맞지 않는다. 크로스 플랫폼이 아니고, 이 명령어를 지원하는 x86만을 겨냥한다.

**선택지 2: long 벡터를 먼저 mask해서 상위 부분을 지운 뒤 곱하고, 백엔드가 그 패턴을 인식해 해당 명령어로 매칭한다.**

```java
// LongVector va, vb;
var va32 = va.lanewise(AND,
                       0xFFFFFFFFL);
var vb32 = vb.lanewise(AND,
                       0xFFFFFFFFL);
va32.lanewise(MUL, vb32);
```

동작은 하지만 번거롭고, 사용 측 코드가 보기 좋지 않다. 무엇보다 "그냥 곱셈 하나 하려는데 왜 이렇게까지 해야 하나"라는 질문이 남는다.

필자 보충: 엄밀히 말하면 `AND 0xFFFFFFFFL`은 하위 32비트를 **부호 없이** 확장하므로, 이 패턴과 정확히 대응하는 명령어는 부호 없는 `VPMULUDQ`다. 부호 있는 `VPMULDQ`에 대응시키려면 `<< 32` 후 산술 `>> 32`로 부호 확장하는 패턴이 필요하다. 슬라이드는 개념 설명용으로 단순화한 것으로 보인다. 어느 쪽이든 "사용자는 의도를 우회적으로 쓰고, 컴파일러는 그 우회를 다시 패턴 매칭으로 복원한다"는 구조의 어색함은 같다.

**선택지 3: 실제 데이터 흐름대로 쓴다.** 실제 시나리오에서 정수를 곱할 때 데이터는 힙에 32비트 정수로 촘촘히 들어 있다. 32비트 정수의 packed 벡터를 로드해 곱하면 결과는 두 배 크기가 된다. 그래서 벡터를 로드하고, 두 부분으로 나눠 long 벡터로 확장 캐스트한 뒤 곱한다. 그래야 그 명령어를 쓸 기회가 생긴다.

```java
// IntVector va, vb;

// var SPECIES_L = VectorSpecies.of(long.class, va.shape());

var va_lo = va.castShape(SPECIES_L, 0);   // low part
var vb_lo = vb.castShape(SPECIES_L, 0);   // low part
var vmul_lo = va_lo.lanewise(MUL, vb_lo);

var va_hi = va.castShape(SPECIES_L, 1);   // high part
var vb_hi = vb.castShape(SPECIES_L, 1);   // high part
var vmul_hi = va_hi.lanewise(MUL, vb_hi);
```

`castShape(species, part)`의 두 번째 인자는 원본 벡터의 몇 번째 조각을 변환할지 정한다. 512비트 `IntVector`(int 16개)를 512비트 `LongVector`(long 8개)로 넓히면 원소가 반만 들어가므로, part 0이 하위 8개, part 1이 상위 8개를 맡는다. 확장된 long lane의 상위 32비트는 부호 확장된 값이므로, 백엔드가 "부호 확장된 int를 long으로 곱하는" 패턴을 `VPMULDQ`로 낮출 여지가 생긴다(필자 보충).

발표자의 결론은 "적어도 여기 보인 선택지는 모두 API 관점에서 보기 흉하다"는 것이다.

### 교훈과 "snowflake" 명령어 [14:20]

이 사례에서 얻은 교훈은 슬라이드 "Closer to Hardware"에 정리되어 있다.

- **어떤 알고리즘은 특정 명령어가 있을 때에만 쓸 만해진다.** 그러니 플랫폼 독립적인 방식으로 작성할 이유가 별로 없다. 그 연산이 하드웨어에 없으면 애초에 그 알고리즘으로 코딩할 이유가 없다.
- **어떤 명령어는 너무 불규칙해서 크로스 플랫폼 API에 끼워 넣기 어렵다.** 초기 사용자 중 한 명인 Richard Startin이 이런 명령어를 가리켜 **"snowflakes"**라는 말을 만들었다. 눈송이처럼 하나하나 모양이 다르다는 뜻이다.
- 그렇다면 **하드웨어 명령어에 직접 접근하게 해 주면 안 될까?** 무엇이 문제이고, 어떤 트레이드오프가 있으며, 왜 아직 하지 않았을까?

![API Challenges, Contradictory Demands: 왼쪽은 예측 가능한 자동 벡터화, 오른쪽은 하드웨어 intrinsic과 snowflake 명령어 직접 접근, Project Panama](../slides/64_2BGyeeRmUyE/15m20s.jpg)

"Closer to hardware"는 Project Panama의 모토이기도 하다. Panama는 Java를 하드웨어에 더 가깝게 만드는 프로젝트로 소개되어 왔으니, 이 방향을 탐색하는 일은 Panama에 정확히 들어맞는다. 슬라이드 오른쪽에는 "Hardware intrinsics (immintrin.h et al)"와 "Direct access to 'snowflake' instructions"가 적혀 있다.

## 하드웨어 intrinsic API: 사고 실험 [15:30]

발표자는 이제 사고 실험을 하자고 제안한다. 개별 하드웨어 명령어에 접근하는 API, 즉 **하드웨어 intrinsic API**가 Java에서 어떤 모습일 수 있을지 상상해 보는 것이다.

배경(필자 보충): C/C++ 세계에서 "intrinsic"은 컴파일러가 특정 기계 명령어 하나로 번역하기로 약속한 함수다. 예를 들어 `immintrin.h`의 `_mm512_mul_epi32(a, b)`는 GCC/Clang/MSVC 모두 `vpmuldq` 명령어 하나로 컴파일한다. 인라인 어셈블리를 쓰지 않고도 C 함수처럼 SIMD 명령어를 쓸 수 있고, 레지스터 할당과 스케줄링은 컴파일러가 해 준다. 성능이 중요한 C++ 코드(코덱, 압축, 암호, simdjson 같은 파서, ML 커널)가 대부분 이렇게 쓰인다. "JVM intrinsic"(JDK 메서드를 VM이 바꿔치기)과는 다른 개념이니 구분해서 읽어야 한다.

### 하드웨어 지형: 2015년과 2026년

![x86 AVX-512 (c. 2015): Skylake SP와 Xeon Phi의 확장 집합 벤 다이어그램](../slides/64_2BGyeeRmUyE/15m45s.jpg)

2015년 프로젝트를 시작할 때 Intel은 막 AVX-512를 내놓은 참이었다. 사실상 두 갈래였다. Xeon Phi와 서버용 Skylake(Skylake SP)다. 개별 확장은 일곱 개였다. 공통인 AVX512F(Foundation), AVX512CD(Conflict Detection), Skylake SP만의 AVX512BW, AVX512DQ, AVX512VL, Xeon Phi만의 AVX512ER, AVX512PF다. AVX-512가 Intel의 첫 벡터 확장도 아니었다. 1997년 MMX, 1999년 SSE, 2008년 AVX/AVX2, 그리고 2015년 AVX-512로 이어진다.

슬라이드에는 John Rose(Java 언어/VM 아키텍트)가 2015년 10월 19일에 남긴 트윗이 나온다. "AVX is the C++ of ISAs"로 시작해, 파고들수록 당혹감과 매혹과 거부감이 동시에 커지는 러브크래프트적 감각이라고 덧붙인 글이다. 발표자는 John Rose가 이 확장들의 세부를 탐색하며 느낀 경험이라고 소개한다.

![x86 AVX-512 (c. 2026): Xeon 세대별 AVX-512 기능 플래그와 AVX10](../slides/64_2BGyeeRmUyE/16m50s.jpg)

그리고 지난 10년 동안 상황은 더 나빠졌다. 마이크로아키텍처마다 AVX-512에 새 확장, 새 명령어를 추가했다. 슬라이드의 Intel 문서 그림("Intel AVX-512 Feature Flags Across Intel Xeon Processor Generations vs. Intel AVX10")을 보면, AVX512F/CD/BW/DQ 위에 VBMI, IFMA, VNNI, BF16, VPOPCNTDQ, VBMI2, VAES, GFNI, VPCLMULQDQ, BITALG, FP16 같은 플래그가 세대별로 계단처럼 쌓인다. 그리고 2023년 Intel은 **AVX10**이라는 완전히 새로운 확장을 발표했다. 이제 AVX-512는 레거시처럼 느껴진다. 타임라인은 MMX(1997) → SSE(1999) → AVX/AVX2(2008) → AVX-512(2015) → AVX10(2023)이 된다.

![Hardware 2015 vs 2026: x86-64, AArch64, SPARC, RISC-V의 벡터 확장 변화](../slides/64_2BGyeeRmUyE/17m20s.jpg)

| | 2015 | 2025 |
|---|---|---|
| x86-64 | SSE, AVX, AVX2, AVX512F | + AVX512F et al, AVX10 |
| AArch64 | NEON | + SVE, SVE2 |
| SPARC | VIS | (없음) |
| RISC-V | (없음) | RVV |

플랫폼 측면에서는 SPARC를 잃었다. 2025년에는 더 이상 SPARC를 신경 쓸 필요가 없다. 대신 벡터 확장(RVV)을 가진 RISC-V가 생겼다. AArch64도 SVE, SVE2 같은 새 확장을 얻었다. 결국 신경 써야 할 플랫폼은 여전히 여럿이고, 벡터 명령어의 수는 늘어나기만 하며 더 복잡해진다.

### 궁극적 목표

슬라이드 "Hardware Intrinsics API: The Ultimate Goal"은 한 줄짜리 Java 코드가 명령어 하나로 바뀌는 그림이다.

```java
var vc = vpmuldq(va, vb);
```

```
vpmuldq %zmm0,%zmm1,%zmm0
```

프로그램 안에서 명령어 하나를 실행하는 방법, 즉 애플리케이션이 실행되는 명령어 집합의 명령어 하나에 대응하는 진입점을 표현할 수 있는 API가 목표다.

### 설계 고려사항 [18:20]

발표자는 요구사항을 네 가지로 정리한다.

1. **저수준이고 플랫폼 특화된 API.** 의도적인 결정이다. 특정 ISA 확장(AVX2, AVX512F, …, NEON, SVE/SVE2, …)마다 별도의 인터페이스를 생각하고, 개별 기계 명령어에 접근하게 하며, ISA capability 검사로 보호한다.
2. **벡터 ISA에 특화되지 않는다.** 벡터 명령어가 다른 명령어와 크게 다르지 않으니, 모든 종류의 기계 명령어를 커버한다.
3. **1:1 매핑(이상적으로).** 기계 명령어 하나당 API 진입점 하나. 더 나빠질 수도 있지만 그러면 단일 명령어만큼의 성능을 내기 어렵다.
4. **성능.** C++로 일하는 네이티브 쪽 사람들이 instruction intrinsic에서 기대하는 성능과 대등해야 한다.

## Naive API와 평가 기준 [19:15]

### 첫 번째 시도

첫 번째 버전은 순진한(naive) 설계다. 플랫폼 전용 인터페이스(`X86`)가 있고 ISA 확장마다 하위 인터페이스가 있다. 명령어마다 진입점이 있고, 해당 인터페이스가 지원되는지(하드웨어 지원이 있는지) 확인하는 capability 검사가 있다. 검사가 false면 API 호출 시 런타임 예외를 던진다.

```java
interface X86 {
    interface AVX512F {
        static boolean isSupported() { return isSupported(AVX512F); }

        // throws when isSupported() == false
        LongVector vpmuldq(LongVector v1, LongVector v2);
        ...
    }

    interface AVX512DQ {
        static boolean isSupported() { return isSupported(AVX512DQ); }

        // throws when isSupported() == false
        LongVector vpmullq(LongVector v1, LongVector v2);
        ...
    }
}
```

`vpmuldq`는 AVX512F에, `vpmullq`는 AVX512DQ에 속한다는 점이 그대로 드러난다. 1:1 매핑이고 저수준이며 플랫폼 특화라는 목표는 대략 만족한다.

### 열린 질문

이 아이디어를 실제로 구현하려고 하면 바로 질문이 생긴다.

- **API 진입점의 이름을 어떻게 정할까?** API 표면이 거대하다. 모든 진입점을 손으로 열거해야 하는데, 엄청난 작업이다.
- **API 진입점을 대응하는 기계 명령어에 어떻게 바인딩할까?** 다뤄야 할 개별 명령어가 수천, 수만 개다. 진입점마다 손으로 해야 하고, 연산마다 명세를 써야 한다.
- **packed 벡터를 어떻게 표현할까?** 이것은 JDK/Java 특유의 문제다. Vector API를 위해 `jdk.incubator.vector.Vector`라는 표현을 도입했지만 core JDK에는 없다. 지금은 64비트보다 큰 값을 표현할 방법이 없다. 이것이 API 설계를 더 복잡하게 만든다.

### 다섯 가지 평가 기준

발표자는 API 후보를 평가할 기준 다섯 가지를 고른다.

| 기준 | 의미 |
|---|---|
| Naming | 진입점 이름을 어떻게 정하는가 |
| API Size | API 표면의 크기 |
| Binding | 진입점과 명령어를 어떻게 연결하는가 |
| Default Impl | 기본 구현. VM은 인터프리터, C1, C2 등 여러 실행 모드로 동작하므로 API가 모든 모드에서 균일하게 동작해야 한다. Vector API도 같은 문제를 겪었고 기본 구현(순수 Java fallback)을 제공한다. |
| JVM | JIT 컴파일러가 호출 지점을 명령어 하나로 낮출 수 있도록 JVM이 지원하기가 얼마나 어려운가 |

![Naive 하드웨어 intrinsic API 평가: 다섯 기준 모두 빨간색](../slides/64_2BGyeeRmUyE/21m30s.jpg)

naive API는 모든 면에서 나쁘다.

- Naming: 수작업이 많다.
- API Size: 거대하다(원소 수가 10^4 단위). 표준 API로는 감당할 수 없을 만큼 크다.
- Binding: 명시적/수동. 이름과 명령어의 대응을 손으로 관리한다.
- Default implementations: 필요하다. 모든 실행 모드를 커버해야 한다.
- JVM support: 어렵다. 모든 명령어를 커버하는 JVM intrinsic을 만들어야 한다.

## 2015년의 해법: Machine Code Snippets [22:35]

### 당시 가진 도구

2015년 Vector API 작업을 시작했을 때는 그린필드 프로젝트였고 Panama도 막 시작한 참이었다. 그때 가진 도구는 JNI, `Unsafe`, JVM intrinsic이었다. 어느 것도 필요를 채우지 못했다. AVX-512가 막 나왔고 Intel이 HotSpot에 초기 지원을 넣기 시작한 단계여서 JVM에 AVX-512 지원이 없었기 때문이다. 그래서 고안한 것이 **Machine Code Snippets(MCS)**다.

![Machine Code Snippets: 원시 기계어를 MethodHandle로 감싸기. Safe wrapper, Unsafe wrapper, MethodHandle, Stand-alone/Embedded](../slides/64_2BGyeeRmUyE/23m10s.jpg)

아이디어는 **원시 기계어를 `MethodHandle`로 감싸서 평범한 메서드처럼 다루는 것**이다. 표현은 `NativeMethodHandle` + JVM intrinsic이다. 용도는 탐색적 개발로, 구현 비용을 최소화하고, 괜찮은 성능을 내고, 최대 10여 개 명령어 크기이며, 모든 실행 모드를 커버한다.

그림의 계층은 위에서 아래로 사용자 정의 Safe wrapper, Unsafe wrapper, 그 아래 `java.lang.invoke`가 만든 `MethodHandle`이다. `MethodHandle`의 네이티브 쪽은 두 갈래로 나뉜다. 독립 실행되는 **Stand-alone** 코드(인터프리터나 C1에서 실제 함수처럼 호출됨)와, JIT이 호출 지점에 직접 박아 넣는 **Embedded** 코드다. 당시 탐색적 개발에 완벽히 들어맞아 프로젝트를 몇 년 동안 진척시킬 수 있었다.

### 스니펫의 모습

예제는 256비트 벡터 메모리 복사다. 코드는 바이너리 형태로 있고, Java 코드에서 상호작용할 수 있도록 타입 설명이 붙는다.

```java
static final MethodHandle mov256MH = MachineCodeSnippet.make(
    "copy256",
    MethodType.methodType(void.class,                    // return type
        Object.class /*rdi*/, long.class /*rsi*/,        // src
        Object.class /*rdx*/, long.class /*rcx*/),       // dst
    requires(AVX),
    0xC4, 0xE1, 0x7E, 0x6F, 0x04, 0x37,  // vmovdqu (%rdi,%rsi,1),%ymm0
    0xC4, 0xE1, 0x7E, 0x7F, 0x04, 0x0A); // vmovdqu %ymm0,(%rdx,%rcx,1)
```

인자 주석은 x86-64 System V 호출 규약에서 각 인자가 들어갈 레지스터(`rdi`, `rsi`, `rdx`, `rcx`)를 뜻한다. src는 (base 객체, offset) 쌍, dst도 같은 쌍이다. 첫 6바이트는 `vmovdqu` 로드(VEX 프리픽스 `C4 E1 7E`, opcode `6F`), 다음 6바이트는 `vmovdqu` 스토어(opcode `7F`)다. 이 두 명령어가 이 `MethodHandle`을 쓰는 지점에 확실하게 치환된다.

### 진화 (2015~2017)

![Machine Code Snippets 진화: 초기 버전, 벡터 지원, 레지스터 할당 인식, 효과 인식 스니펫](../slides/64_2BGyeeRmUyE/24m00s.jpg)

몇 년에 걸쳐 여러 개선을 거쳤고, 결국 매우 괜찮은 성능을 얻었다. 동기는 생성 코드 품질 향상이었다.

1. **Initial version**: 기계어를 있는 그대로 삽입한다.
2. **Vector support**: 벡터 박싱 오버헤드를 제거한다.
3. **Register allocator-aware snippets**: 기계어를 문맥에 맞게 특화한다. 고정된 `ymm0` 대신 레지스터 할당기가 고른 레지스터를 쓰도록 명령어를 다시 인코딩한다.
4. **Effect-aware snippets**: 메모리 효과(읽기/쓰기)와 덮어쓰는(killed) 레지스터를 JIT에 알려, 불필요한 저장/복원과 메모리 배리어를 피한다.

발표자는 2017년 무렵 Machine Code Snippets만 다룬 발표를 한 적이 있으니 관심 있으면 찾아보라고 권한다.

### MCS 평가

![MCS 평가: Naming 수동(노랑), Size 최소, Binding 수동(빨강), Default Impl 자동, JVM 균일 처리](../slides/64_2BGyeeRmUyE/24m30s.jpg)

| 기준 | MCS | Naive |
|---|---|---|
| Naming | manual (MethodHandle 상수의 이름은 자유롭게) | 빨강 |
| API Size | minimal (MethodHandle로 노출, 사실상 호출 하나) | 빨강 |
| Binding | explicit/manual (스니펫마다 명시적으로 정의) | 빨강 |
| Default Impl | automatic (stand-alone 버전이 자동 도출) | 빨강 |
| JVM | uniform handling (임베딩 시 스니펫 특화, 각 스니펫이 적용 변환을 완전히 통제) | 빨강 |

naive와 비교하면 바인딩을 제외한 모든 것이 좋아진다. JVM 지원이 쉬운 이유는 사용자가 매핑을 직접 제공하기 때문이다. 이름은 여전히 수동이지만 원하는 대로 정할 수 있다. API 크기는 최소다. 기본 구현은 사용자가 준 초기 버전에서 자동으로 나온다. 모든 명령어의 구현을 여전히 열거해야 한다는 바인딩 문제를 빼면 확실한 승리였다.

## 2015년에서 2026년으로: FFM과 jextract [25:15]

"2015년에는 JNI, Unsafe, JVM intrinsic이 있었다. 2026년에는?" 무엇이 바뀌었을까.

첫째, JDK 22에서 마침내 **Foreign Function & Memory API(JEP 454, `java.lang.foreign`)**가 public API로 출시되었다. Panama가 mainline JDK에 기여한 주요 성과 중 하나다. JEP 요약은 Java 프로그램이 JVM 밖의 코드와 데이터와 상호 운용하고, JNI의 취약함과 위험 없이 네이티브 라이브러리를 호출하고 네이티브 데이터를 처리하게 하는 API라고 설명한다.

둘째, 헤더 파일에서 Java API를 추출하는 자동 도구가 크게 발전했다. 네이티브 라이브러리는 API 표면이 거대한 경우가 흔하다. JNI로 작업하면 관심 있는 진입점을 하나씩 손으로 감싸야 하고, 라이브러리가 바뀌면 그 작업을 다시 해야 한다. 확장되지 않는 방식이다. Panama를 시작하면서 이것을 다시 생각해, 반자동이지만 최선의 경우 완전 자동이거나 프로그래밍으로 안내할 수 있는 방식을 제공하기로 했다. 그 결과가 **jextract**다(`.h` → `.java`). 요즘 jextract는 아주 잘 동작한다. jextract는 clang C API로 헤더를 파싱하고, 생성된 Java 바인딩은 FFM API 위에 만들어진다. FFM과 jextract의 실제 사용법은 [#41](../talks/41-_4bEHwJ4Bdk.html)에 자세하다.

그래서 2026년의 도구 상자는 `java.lang.foreign`, jextract, Vector API, Machine Code Snippets(의 교훈)이다. 이것을 합치면 무엇이 나올까. 발표자의 답은 **"하드웨어 intrinsic을 C API로 모델링하자"**다. Panama가 11년 동안 줄곧 탐색해 온 방향이기도 하다.

## 하드웨어 intrinsic을 Foreign API로 [27:05]

### 헤더에서 Java 인터페이스로

![Hardware Intrinsics as Foreign API: immintrin.h, arm_neon.h/arm_sve.h, riscv_vector.h를 jextract로 Java 파일로, linker로 호출](../slides/64_2BGyeeRmUyE/27m05s.jpg)

모든 주요 C 컴파일러는 이미 개별 명령어용 intrinsic을 지원한다. x86은 `immintrin.h`, ARM은 `arm_neon.h`와 `arm_sve.h`, RISC-V는 `riscv_vector.h`다. 이 헤더에 jextract를 돌리면 Java 인터페이스가 나오고, 런타임에 FFM linker로 개별 진입점을 호출할 수 있다.

| 헤더 | jextract 결과 | linker로 호출 |
|---|---|---|
| `immintrin.h` | `avxintrin.java`, `avx2intrin.java`, `avx512fintrin.java`, `avx512vlintrin.java`, `avx512bwintrin.java`, … | `avx512fintrin._mm512_mul_epi32(…)` |
| `arm_neon.h`, `arm_sve.h` | `arm_neon.java`, `arm_sve.java` | `arm_neon.vmul_u8(…)` |
| `riscv_vector.h` | `riscv_vector.java` | `riscv_vector.vmul(…)` |

`immintrin.h`는 실제로 `avx512fintrin.h` 같은 하위 헤더를 include하는 우산 헤더라서, 생성되는 Java 파일도 ISA 확장별로 나뉜다. naive API에서 손으로 만들려던 "확장별 인터페이스"가 공짜로 생기는 셈이다(필자 보충).

### 명령어는 어디서 오는가

![x86 파이프라인: immintrin.h에서 jextract로 .c와 .java를 만들고, 네이티브 툴체인으로 libimmintrin.so를 빌드, linker가 vpmuldq에 연결](../slides/64_2BGyeeRmUyE/28m30s.jpg)

질문이 남는다. 헤더에서 자동 생성된 진입점을 호출하면, 실제 명령어는 어디서 나타나는가? 그 명령어는 헤더 파일에 들어 있지 않다. intrinsic은 C 프로그램을 컴파일할 때 사용 지점에 비로소 나타난다. 그러니 jextract가 인터페이스와 함께 **구현도 제공**해야 한다.

```
immintrin.h:  __m512i _mm512_mul_epi32 (__m512i, __m512i)
                 │ jextract
Java:         var vc = _mm512_mul_epi32 (va, vb)
                 │ linker
              vpmuldq %zmm0,%zmm1,%zmm0
```

즉 jextract는 Java 인터페이스(`.java`)와 C 구현(`.c`)을 둘 다 만든다. C 구현은 intrinsic 함수 하나를 호출하는 래퍼 함수들이고, 네이티브 툴체인으로 컴파일하면 이 인터페이스를 뒷받침하는 라이브러리(`libimmintrin.so`)가 생긴다. 그러면 linker는 어디서 심볼을 찾을지 안다.

발표자는 C 지원에서도 비슷한 문제가 있다고 덧붙인다. 함수형 매크로 같은 것이 그렇다. 헤더는 자기 완결적이지 않고, 라이브러리를 제대로 바인딩하려면 함께 딸려 오는 추가 코드가 필요할 때가 있다.

필자 보충: C 쪽 구현은 대략 다음과 같은 모양일 것이다(발표에 나온 코드가 아니라 구조 설명용).

```c
// jextract가 생성할 법한 C 쪽 래퍼 (필자 예시)
#include <immintrin.h>

__m512i jx__mm512_mul_epi32(__m512i a, __m512i b) {
    return _mm512_mul_epi32(a, b);   // 컴파일하면 vpmuldq + ret
}
```

`-mavx512f` 같은 옵션으로 컴파일하면 이 함수 본문은 `vpmuldq` 한 줄과 `ret`이 된다.

### 런타임에 일어나는 일

```
Java:              var vc = _mm512_mul_epi32 (va, vb)
                       │ linker
libimmintrin.so:   vpmuldq %zmm0,%zmm1,%zmm0
                       │ JVM
generated code:    callq <stub>
```

런타임에 JIT 컴파일러는 VM 스텁을 호출하는 코드를 내보내고, 그 스텁이 실제 명령어 몇 개만 들어 있는 아주 작은 네이티브 함수를 호출한다. FFM API를 지원하는 현대 JVM에서 이렇게 동작한다. 호출 → 스텁 호출 → 원하는 명령어가 든 작은 메서드 호출이다.

### FFM 기반 해법의 평가 [29:50]

| 기준 | FFM | MCS | Naive |
|---|---|---|---|
| Naming | automatic (C API와 일치, .h에서 추출) | manual | 수작업 |
| API Size | minimal (자동 생성) | minimal | huge |
| Binding | automatic (jextract + 네이티브 툴체인) | manual | manual |
| Default Impl | automatic (네이티브 라이브러리 자체) | automatic | required |
| JVM | **no support** (불투명한 네이티브 진입점) | uniform | hard |

손으로 한 일이 하나도 없다. 유일한 단점은 JVM 지원이 없다는 것이다. 여전히 호출이 남아 있고, 이렇게 작은 함수에서는 **호출 오버헤드가 연산 자체의 비용을 압도한다.** 곱셈 명령어 하나는 몇 사이클이면 끝나는데, 네이티브 호출은 인자를 호출 규약에 맞게 옮기고, 스레드 상태를 바꾸고, 돌아오는 데 수십 사이클 이상이 든다(필자 보충).

배경(필자 보충): "Default Impl"이 자동이라는 말은, 인터프리터나 C1에서 실행될 때도 이 진입점이 그냥 네이티브 함수 호출로 정확히 동작한다는 뜻이다. Vector API는 모든 연산마다 순수 Java fallback을 따로 써야 했지만, 여기서는 네이티브 라이브러리 자체가 기본 구현이다.

## JVM 최적화: 네이티브 코드를 템플릿으로 [30:15]

### 단계별 최적화

![JVM 최적화 단계: stub 호출을 인라인, 네이티브 진입점 호출을 인라인, 레지스터 특화](../slides/64_2BGyeeRmUyE/30m15s.jpg)

MCS 때 좋은 성능을 얻기까지 여러 최적화 단계를 거쳤다. 같은 단계를 FFM 기반 해법에 적용할 수 있다.

```
callq <stub>                         ← java.lang.foreign API (현재)
    │ inline
callq _mm512_mul_epi32
    │ inline
vpmuldq %zmm0,%zmm1,%zmm0
    │ specialize
vpmuldq %zmm?,%zmm?,%zmm?            ← Machine Code Snippets 수준
```

1. **스텁 인라인**: 스텁을 인라인해서 네이티브 진입점을 직접 호출한다.
2. **네이티브 코드 인라인**: 진입점의 코드가 안전하다는 것을 알면, 그것을 생성 코드의 일부로 인라인한다.
3. **특화(specialize)**: 그 코드의 세부를 알면 패치하듯 고칠 수 있다. 같은 레지스터를 고집할 이유가 없다. 무엇을 하는지 안다면 레지스터를 바꿀 수 있다. MCS에서 그렇게 했고, 호출 지점마다 맞춤 버전을 만들 수 있었으며, 그것이 마지막 성능을 짜내는 데 중요했다.

### 네이티브 컴파일러가 만든 코드를 어떻게 특화하나

질문은 네이티브 컴파일러가 생성한 라이브러리 코드에서 어떻게 맞춤 코드를 얻느냐다. 슬라이드는 `libimmintrin.so`의 `vpmuldq %zmm0,%zmm1,%zmm0`과 생성 코드의 `vpmuldq %zmm?,%zmm?,%zmm?` 사이에 빨간 "???" 화살표를 그린다.

핵심 통찰은 이렇다. 헤더와 라이브러리에서 얻는 것은 **함수의 타입**(입력과 출력)과 **실험하고 들여다볼 수 있는 코드**다. 구조를 보면, 실제 인코딩은 개별 연산들보다 훨씬 규칙적이다.

![Native Code as a Template: .h의 타입 정보와 .so의 EVEX 인코딩 바이트를 결합해 레지스터를 바꿀 수 있는 템플릿으로](../slides/64_2BGyeeRmUyE/32m00s.jpg)

슬라이드 "Native Code as a Template (x86: EVEX-encoded Instructions)"는 이를 색깔로 보여 준다.

```
.h:   __m512i  _mm512_mul_epi32  (__m512i,  __m512i)
      (%zmm0)                     (%zmm0)   (%zmm1)
                    +
.so:  _mm512_mul_epi32:
        62 f2 f5 48 | 28 | c0      vpmuldq %zmm0,%zmm1,%zmm0
        c3                         ret

  ⇒   EVEX.512.66.0F38.W1 | 28 | %zmm,%zmm,%zmm
```

헤더의 시그니처는 호출 규약에 따라 반환값이 `%zmm0`, 첫째·둘째 인자가 `%zmm0`, `%zmm1`에 온다는 것을 알려 준다. `.so`의 함수 본문은 `62 f2 f5 48 28 c0 c3`, 즉 `vpmuldq` 하나와 `ret`이다. 이 바이트를 분해하면 다음과 같다(필자 보충).

| 바이트 | 의미 |
|---|---|
| `62` | EVEX 프리픽스 시작 |
| `f2 f5 48` | EVEX 페이로드: opcode map 0F38, W1(64비트 원소), 첫 소스 레지스터(vvvv), 512비트 길이, mask 없음 등 |
| `28` | opcode (`VPMULDQ`) |
| `c0` | ModRM: 목적지와 둘째 소스 레지스터 |
| `c3` | `ret` |

이를 일반화하면 `EVEX.512.66.0F38.W1 28 /r` 형태의 "템플릿"이 된다. 레지스터 필드(vvvv, ModRM의 reg/rm)만 바꾸면 임의의 `zmm` 레지스터 조합으로 같은 명령어를 다시 인코딩할 수 있다. 슬라이드에서 녹색으로 칠해진 입력 레지스터와 빨간색 출력 레지스터가 바로 이 필드들이다.

발표자의 말로 정리하면, 이렇게 규칙적이기 때문에 VM이 개별 진입점을 하나하나 배우지 않고도 균일하게 다룰 수 있다. 타입을 보고 어떤 종류의 연산인지, 무엇을 하는지 자동으로 파악하고, 물론 추가적인 안전성 검토를 거쳐, 사례별로 최적화할 수 있다. 그 결과가 정말로 원하는 생성 코드 `vpmuldq %zmm?,%zmm?,%zmm?`이다.

나아가 x86에는 플랫폼의 어셈블러와 디스어셈블러를 자동으로 도출할 만큼의 명세를 담은 라이브러리, 즉 아키텍처의 기계 판독 가능한 기술(machine-readable description)이 있다. 이를 활용할 수 있다.

### FFM + JVM 지원의 평가 [32:35]

![FFM 기반 해법 + JVM 지원 평가: JVM 항목만 '보수적 분석'(노랑)으로 개선](../slides/64_2BGyeeRmUyE/32m40s.jpg)

| 기준 | JVM | FFM | MCS | Naive |
|---|---|---|---|---|
| Naming | automatic | automatic | manual | 수작업 |
| API Size | minimal | minimal | minimal | huge |
| Binding | automatic | automatic | manual | manual |
| Default Impl | automatic | automatic | automatic | required |
| JVM | **conservative analysis** | no support | uniform | hard |

JVM 지원 부분이 개선된다. 슬라이드의 설명은 "multiple optimization levels (inlining & specialization)"다. 개별 진입점에 대해 VM을 가르치는 수고를 덜고 보편적인 전략을 적용할 수 있다. 앞에서 보였듯 최적화는 여러 단계로 이루어지고, 각 단계가 성능에 기여한다. 끝까지 가지 못하더라도 절반만 가도 개선된다. 스텁만 인라인해도, 네이티브 함수 인라인까지만 해도 이득이다. 노란색(보수적 분석)인 이유는, 안전하다고 확신할 수 있는 패턴에만 적용하고 그렇지 않으면 그냥 호출로 남기기 때문이다.

## 아직 없는 조각들 (c. 2026) [34:00]

![Hardware Intrinsics, Missing pieces (c. 2026): jextract, FFM, JVM/JDK, JVM/C2 각각에 필요한 작업](../slides/64_2BGyeeRmUyE/34m05s.jpg)

그럼 지금 어디에 있을까. 도구와 API마다 빠진 조각이 있다.

**API 추출(jextract)**: 매크로, 인라인 함수, 네이티브 산출물. jextract는 아직 네이티브 산출물(`.c`/`.so`)을 생성하지 않는다. 목표를 이루려면 추가해야 한다. intrinsic은 대부분 헤더 안의 `static inline` 함수나 매크로로 정의되어 있어 공유 라이브러리에 심볼이 없으므로, 그것을 실제 함수로 만들어 주는 단계가 반드시 필요하다(필자 보충).

**FFM(`java.lang.foreign`)**: 벡터 호출 규약 지원. FFM에는 vector calling convention 지원이 없다. 벡터를 다루려면 전제 조건이다. 흥미롭게도 VM에는 이미 vector calling convention 지원이 있다. Vector API 구현이 SVML 같은 intrinsic, SLEEF와 함께 쓰려고 이것을 쓴다. 벡터 삼각함수 연산은 네이티브 라이브러리가 뒷받침하고, Vector API 구현은 method handle로 그것을 다루며 vector calling convention을 쓴다. 하지만 일반 FFM 코드에서는 지금 벡터 호출을 할 수 없다.

배경(필자 보충): 호출 규약(calling convention)은 함수 인자와 반환값을 어느 레지스터나 스택 위치로 주고받는지에 대한 약속이다. x86-64 System V ABI에서 `__m512i` 인자는 `zmm0`, `zmm1`, …로 전달된다. 지금 FFM의 `Linker`는 정수, 부동소수점, 포인터, 구조체만 기술할 수 있고 "512비트 벡터 레지스터로 전달되는 값"이라는 개념이 없다. 이것이 없으면 `_mm512_mul_epi32`를 FFM으로 직접 호출조차 할 수 없다.

**JVM/JDK**: 표준 벡터 표현(canonical vector representation)이 아직 없다. Vector API에는 무언가가 있지만 보편적으로 쓸 수 있지 않다. 이것을 해결해야 하고, typed와 untyped 표현을 어떻게 할지도 열린 질문이다. 네이티브 헤더를 보면 원소 타입이 정해진 typed 벡터와, 특정 크기의 raw 벡터를 혼용한다. "128비트 크기의 int 벡터"와 "그냥 128비트 크기 벡터"의 차이다. 슬라이드의 예는 `__m512i`와 `__v64qi`다.

필자 보충: `__m512i`는 원소 타입이 정해지지 않은 512비트 정수 벡터(raw)이고, `__v64qi`는 GCC 내부에서 쓰는 "8비트 정수 64개" typed 벡터 타입이다. Intel intrinsic 함수 시그니처는 대부분 `__m512i`를 쓰고, 해석(32비트 lane인지 64비트 lane인지)은 함수 이름(`_epi32`, `_epi64`)이 정한다. Vector API의 `IntVector`/`LongVector`처럼 타입에 원소 정보를 담을지, `__m512i`처럼 비트 덩어리로 다룰지가 Java 쪽 설계 질문이다.

**JVM/C2**: 새 최적화(네이티브 코드 인라인), 기계어 템플릿(네이티브 코드에서 템플릿 추출). 생성 코드를 특화하는 데 필요한 VM 지원은 분명히 부족하다.

### 이 기능에만 필요한 것은 아니다: critical call

발표자는 나머지 최적화가 하드웨어 intrinsic이라는 이 특정 기능에만 쓰이는 것이 아니라는 점을 강조한다. 스텁 호출을 없애는 것은 모든 FFM 호출의 성능을 높인다. 예를 들어 FFM API에는 네이티브로의 상태 전이를 피하는 특별한 지원이 있는데, **critical call**이라 부른다. 수명이 짧은 호출에서는 일반 네이티브 호출에서 일어나는 모든 절차를 생략하고, VM을 크게 건드리지 않은 채 그 코드로 바로 점프하는 것이 유리하다. 대신 충분히 빨리 돌아온다는 가정이 깔려 있어서, 그렇지 않으면 런타임에 문제를 일으킬 수 있다. 그런 의미에서 일종의 unsafe 기능이다.

배경(필자 보충): JDK 22에서 들어온 `Linker.Option.critical(boolean allowHeapAccess)`다. 일반 downcall은 Java 스레드를 "in native" 상태로 바꾸고 돌아올 때 safepoint를 확인한다. GC가 그 사이에 진행될 수 있게 하기 위해서다. critical 호출은 이 전이를 생략해 호출 비용을 크게 줄이지만, 호출 중에는 GC safepoint에 도달할 수 없으므로 오래 걸리는 함수에 쓰면 전체 JVM이 멈춘 것처럼 보일 수 있다. `allowHeapAccess`가 true면 힙 배열을 복사 없이 네이티브에 넘길 수도 있다. 명령어 한두 개짜리 intrinsic 래퍼는 critical 호출의 이상적인 대상이다.

## CPU 디스패치에 대하여 [37:00]

### capability 검사는 전제 조건일 뿐이다

아직 다루지 않은 마지막 측면은 **CPU 디스패치**, 즉 API 사용을 보호하는 그 검사다. 슬라이드는 naive API 코드의 `isSupported()` 줄에 빨간 상자를 친다.

```java
interface X86 {
    interface AVX512F {
        static boolean isSupported() { return isSupported(AVX512F); }   // ← 이 부분
        ...
    }
    interface AVX512DQ {
        static boolean isSupported() { return isSupported(AVX512DQ); }  // ← 이 부분
        ...
    }
}
```

이 검사는 해당 기능을 쓸 수 있을 때, 즉 하드웨어가 그 연산을 네이티브로 지원할 때를 알리기 위한 것이다. 지원하지 않으면 구현을 쓸 수 없고, Vector API와 달리 기본 구현도 없다.

그런데 CPU 디스패치를 파고들면, "이 CPU가 AVX-512 Foundation 확장을 지원하는가" 같은 ISA capability 검사는 **전제 조건일 뿐**이다. 성능 관점에서 실제로 그렇게 하는 것이 의미 있다는 뜻은 아니다. 예를 들어 HotSpot은 Skylake에서 AVX-512 지원을 기본으로 꺼 두었다. 더 느려졌기 때문이다. CPU가 그 기능을 지원했지만 성능상 실제로 쓸 이유가 없었다. 성능이 중요한데, 제안한 API는 이 질문에 답하지 못한다.

배경(필자 보충): Skylake-SP/X 세대는 512비트 명령어를 실행하면 코어 클럭이 크게 떨어지는(frequency licensing) 특성이 있었다. 짧은 512비트 구간이 섞이면 클럭 저하로 주변 스칼라 코드까지 느려져 전체가 손해를 본다. 그래서 HotSpot은 이 CPU에서 기본값을 `UseAVX=2`로 낮춰 512비트 벡터를 피한다. 사용자가 `-XX:UseAVX=3`으로 강제할 수는 있다.

### 두 가지 경우

**경우 1: 처음에는 느린 구현으로 시작해 세대를 거치며 개선된다.** 새 명령어가 도입될 때 CPU 벤더는 보통 정확하지만 느린(마이크로코드) 구현을 제공한다. 예를 들어 gather/scatter는 Haswell에서 추가되었는데, 같은 양의 일을 스칼라 코드로 하는 것보다 훨씬 느렸다. 한 세대 뒤에야 더 나은 구현이 나왔다. 그래도 CPU는 그 명령어를 "지원"했다.

![CPU 디스패치: VGATHERDPD의 세대별 지연·처리량·μops. Haswell 20 μops에서 Skylake-X 4 μops로](../slides/64_2BGyeeRmUyE/37m40s.jpg)

| VGATHERDPD (YMM, VSIB_XMM, YMM) | Latency | Throughput | μops |
|---|---|---|---|
| Haswell | 17 | 4.0 | 20 |
| Skylake-X | 20 | 2.0 | 4 |
| Alder Lake-P | 29 | 1.33 | 5 |

double 4개를 모으는 gather 하나가 Haswell에서는 μop 20개로 쪼개지고 역처리량이 4사이클이다. 스칼라 로드 4번이면 사이클당 2개씩 로드할 수 있으니 2사이클에 끝난다. 그래서 Haswell에서 gather를 쓰는 것은 대부분 손해였다(필자 보충). Skylake-X에서 μop 4개, 역처리량 2.0으로 크게 나아졌다. 같은 ISA 지원이라도 마이크로아키텍처에 따라 의미가 완전히 다르다.

**경우 2: 같은 명령어라도 벤더마다 다르다.** 처음 예로 든 `VPMULDQ`를 다시 보자. AMD Zen 4(Zen 아키텍처 4세대)에서의 동작을 보면 어떤 명령어를 쓰든 상관없다. 굳이 신경 쓸 필요가 없다. Intel CPU보다 훨씬 낫다.

![CPU 디스패치: Zen 4에서는 VPMULDQ와 VPMULLQ 모두 지연 3, 처리량 0.5, μop 1](../slides/64_2BGyeeRmUyE/39m10s.jpg)

| ZMM, ZMM, ZMM | VPMULDQ 지연 | 처리량 | μops | VPMULLQ 지연 | 처리량 | μops |
|---|---|---|---|---|---|---|
| Skylake-X | 5 | 0.5 | 1 | 15 | 1.5 | 3 |
| Ice Lake | 5 | 1.0 | 1 | 15 | 3.0 | 3 |
| Alder Lake-P | 5 | 1.0 | 1 | 15 | 3.0 | 3 |
| **Zen 4** | **3** | **0.5** | **1** | **3** | **0.5** | **1** |

반대로 Intel 구현이 AMD보다 훨씬 나은 경우도 있다. 이것은 설명을 위한 예일 뿐이다. 핵심은 CPU가 명령어를 지원하는지 여부만으로는 그 명령어를 써야 한다는 뜻이 되지 않는다는 점이다.

그래서 실제로 **CPU 디스패치는 마이크로아키텍처 검사가 된다.** 그리고 HotSpot JVM도 그렇게 한다. 성능을 중시한다면 넓은 범위의 CPU가 아니라 개별 마이크로아키텍처를 겨냥해야 한다.

필자 보충: 이 논점은 Vector API와 하드웨어 intrinsic API의 역할 분담을 더 분명히 해 준다. Vector API에서는 `lanewise(MUL)`을 어떤 명령어로 낮출지 JIT이 마이크로아키텍처를 보고 정한다. 사용자는 알 필요가 없다. 반면 하드웨어 intrinsic API를 쓰는 사용자는 "이 CPU에서 `vpmuldq`가 정말 이득인가"를 스스로 판단해야 하고, 그 판단은 `isSupported(AVX512F)`보다 훨씬 세밀한 정보(CPU 모델, 세대)를 요구한다. C++ 세계에서 Highway나 simdjson 같은 라이브러리가 마이크로아키텍처별 구현을 여러 벌 컴파일해 두고 런타임에 고르는 이유이기도 하다.

## 정리: 독립적인 기능들의 조합 [40:10]

![Hardware Intrinsics as Foreign API 요약: jextract, FFM, JVM이라는 독립 기능의 조합, 벡터 ISA에 특화되지 않음, JDK와 독립적으로 진화](../slides/64_2BGyeeRmUyE/40m20s.jpg)

발표자는 정리 슬라이드에서 세 가지를 강조한다.

**독립적인 기능들의 집합.** 하드웨어 intrinsic 사용 사례를 다루기 위해 탐색한 아이디어는, Panama의 여러 하위 프로젝트에서 탐색 중인 독립적인 기능들의 조합이다.

- **jextract**: 헤더(`.h`) → Java 인터페이스 + `.c`/`.so`
- **FFM**: Linker가 런타임에 벡터 라이브러리를 바인딩
- **JVM**: 라이브러리 진입점 접근을 최적화

jextract를 개선하고, FFM API가 벡터 라이브러리와 함께 동작하게 하고, 그것을 바탕으로 JVM 쪽에서 최적화할 수 있게 하면 처음 목표를 만족하는 해법에 이른다.

**벡터 ISA 확장에 특화되지 않았다.** 다만 가장 흔한 사용 사례이기는 하다. ISA 지형을 보면 명령어 중 벡터 명령어가 얼마나 많은 비중을 차지하는지 알 수 있다. 요즘 가장 지배적인 사용 시나리오다. 현대 CPU가 기대는 명령어 공간에서 벡터 ISA가 지배적이다.

**JDK와 독립적으로 API를 진화시킨다.** 이 기능들은 대체로 서로 독립적이어서 JDK 안에서 각자 진화할 수 있다. 그리고 intrinsic 바인딩 자체는 jextract가 생성하는 산출물이므로, 새 CPU 확장이 나올 때마다 JDK 릴리스를 기다릴 필요가 없다(필자 보충).

### Vector API를 쓸모없게 만드는가

전혀 그렇지 않다. 표준 벡터 추상화/프리미티브 라이브러리를 제공하는 데는 가치가 있다. 하드웨어 intrinsic API는 Vector API를 보완하는 해법이고, 오히려 Vector API 설계에 가해지는 압력을 줄여 준다. `VPMULDQ` 같은 snowflake 명령어를 Vector API에 억지로 넣을 필요가 없어지기 때문이다.

마지막 비교 슬라이드는 둘을 나란히 놓는다.

| Vector API | Hardware Intrinsics API |
|---|---|
| Portable | Platform-Specific |
| Expressive | Low-level |
| Performant (하드웨어에 따라 다름) | Performant (하드웨어 지원이 있을 때) |

Vector API는 이식성 있고 표현력 있게 설계되었고, 하드웨어에 따라 성능이 다르되 점진적으로 저하된다. 어떤 하드웨어에서는 다른 하드웨어보다 성능이 좋지만 어디서나 동작한다. 모든 실행 모드와 플랫폼에서 동작이 일관된다. 하드웨어 intrinsic은 의도적으로 플랫폼 특화이고 저수준이며, 하드웨어가 실제로 지원할 때 성능이 난다. 이것이 둘의 핵심 차이다.

발표 자료는 `https://cr.openjdk.org/~vlivanov/talks/2026_JavaOne_Beyond_Vector_API.pdf`에 공개되어 있다.

## Q&A [42:25]

질문자 음성은 녹음에 거의 잡히지 않았다. 발표자가 질문을 되풀이한 부분을 근거로 정리한다.

### 네이티브 툴체인이 지원하는 명령어만 다룰 수 있지 않나? [42:30]

질문은 이 접근이 네이티브 툴체인에 의존하니, 네이티브 툴체인이 지원하는 명령어만 처리할 수 있지 않느냐는 것이다. 발표자는 타당한 지적이라고 인정한다. 다만 jextract가 스스로 네이티브 코드를 생성하는 것을 막는 것은 없다. 한 가지 데이터 포인트로, Go 컴파일러는 Intel이 공개한 x86 소프트웨어 개발자 매뉴얼을 파싱해서 어셈블러를 자동 생성하는 것으로 시작했다. PDF를 파싱해 모든 명령어를 생성한 것이다. 명령어 생성을 위한 기계 판독 가능한 소스가 있으면 그것으로 라이브러리, 즉 런타임에 진입점에 바인딩되는 스니펫을 만들 수 있다.

네이티브 툴체인을 쓰는 것이 아주 쉬운 이유는 툴체인이 이것을 정말 잘 지원하기 때문이다. 그리고 애초에 아이디어가 네이티브 API를 기준으로 모델링하는 것이었으니, 무언가 빠져 있다면 API에도 없다는 뜻이다. 헤더 파일에 진입점이 없는 것이다. 임시방편으로 진입점을 더 추가하거나 별도 헤더 파일을 추가할 수 있다. 헤더와 실제 아키텍처가 어긋나면 자동으로 처리되지는 않지만, 그래도 ISA를 아주 잘 커버한다.

### 명령어를 다시 인코딩하려면 ISA에 대한 깊은 지식이 필요하지 않나? [44:50]

필요하다. 하지만 명령어 집합의 인코딩은 개별 명령어보다 훨씬 규칙적이다. 상당히 불규칙한 x86조차 그렇다. x86에는 명령어의 의미를 바꾸는 프리픽스가 있다. 벡터 명령어에는 VEX 프리픽스, EVEX 프리픽스가 있고, 더 넓은 범위의 레지스터를 인코딩하려면 추가 프리픽스를 넣어야 할 때도 있다. 그래도 개별 명령어에 비하면 매우 규칙적이다. 어셈블러, 디스어셈블러, 컴파일러 모두 명령어 스트림을 파싱할 수 있다. 이미 해결된 문제이고, VM에 그 방법을 가르치기만 하면 된다. 발표자는 이것이 결코 최종안이 아니며, Project Panama의 일부로 그 방향으로 나아갈 수 있는 가능한 길을 설명한 것이라고 덧붙인다.

### 벡터가 아닌 다른 명령어로도 확장할 수 있나? [46:01]

이 발표에서 탐색한 해법은 Vector API에 초점을 맞췄지만 벡터 명령어에 특화된 것은 전혀 아니다. 그래서 답은 "예"다. 발표자는 슬라이드에 일부러 "벡터 전용 해법을 만드는 것이 목표가 아니라, 하드웨어 플랫폼의 모든 종류의 명령어를 균일하게 커버하는 것"이라고 적었다고 말한다.

그리고 이것은 지금 존재하는 intrinsic의 일부 사용 사례를 잘 커버한다. 어떤 연산을 노출하는 유일한 방법이 VM 인터페이스에 또 구멍을 뚫는 것일 때가 있다. Azul이 추가한 `onSpinWait`를 떠올려 보라. 바쁜 대기 루프보다 더 최적의 스핀 루프를 만들도록 코드에 힌트를 넣으려고 public API 진입점을 하나 추가했다. 그러려면 intrinsic과 새 API, 플랫폼별 지원이 필요했다. 하드웨어 intrinsic으로 구현했다면 그 특정 명령어를 나타내는 진입점 호출 하나였을 것이다. 여전히 아키텍처에 따라 디스패치해야 한다는 단점은 있지만, 그것을 VM 수준이 아니라 JDK의 Java 코드에서 하게 되고, 그것이 훨씬 관리하기 쉽다.

이것이 전반적인 방향이다. 유지보수와 코딩이 훨씬 어렵고 오류가 나기 쉬운 VM에서 가능한 한 많은 일을 덜어 내는 것이다. Java 코드가 다룰 수 있는 적절한 프리미티브를 제공하면, 장기적으로 훨씬 건전한 해법이 된다.

배경(필자 보충): `Thread.onSpinWait()`는 JEP 285로 JDK 9에 들어온 메서드로, Azul의 Gil Tene 등이 제안했다. x86에서는 `PAUSE` 명령어, AArch64에서는 `ISB`/`YIELD` 등으로 낮춰진다. 메서드 하나를 위해 JDK API, C2 intrinsic, 플랫폼별 백엔드 코드가 모두 필요했던 전형적인 사례다. 하드웨어 intrinsic API가 있다면 JDK 라이브러리 코드가 `if (x86) pause(); else if (aarch64) isb();` 식으로 Java에서 처리할 수 있다.

### 네이티브 코드 인라인은 벡터에 특화된 것인가? 더 복잡한 함수는? [48:10]

특화되지 않았다. 벡터든 아니든 적용되는 최적화다. VM이 진입점을 파싱할 수 있고, 충분히 작고, 인라인해도 안전하다면 할 수 있다.

후속 질문은 레지스터를 많이 쓰는 더 복잡한 함수를 인라인하려면 어떻게 하느냐다. 그것은 확실히 확장되지 않는다. 하드웨어 intrinsic이 특별한 이유는 진입점 하나하나가 아주 작다는 데 있다. 명령어 하나, 둘, 셋, 컴파일러가 잘 못하면 스택 관리가 조금 붙는 정도다. 좋은 컴파일러는 대부분의 진입점에 대해 개별 명령어를 만들어 낸다. 지금까지 실험에 따르면 대다수 경우가 아주 짧은 명령어 시퀀스로 컴파일되어 분석하고 최적화하기가 훨씬 쉽다. 그래서 이 특정 사례에서 접근이 실현 가능하다.

더 큰 네이티브 진입점을 인라인하려고 하면 이득이 훨씬 줄어든다. 네이티브 함수가 클수록 인라인할 가치가 떨어지고 코드 크기가 늘어난다. 네이티브 진입점 호출 안에서 하는 일이 많을수록 호출 오버헤드는 그다지 중요하지 않다. 하지만 하드웨어 intrinsic의 경우에는 문제가 되지 않는다.

## 정리

이 발표는 Vector API의 현황 보고처럼 시작해서, Panama의 다음 단계를 엿보게 하는 설계 논의로 끝난다. 정리하면 다음과 같다.

Vector API는 2015년 착수, 2021년 JDK 16 첫 인큐베이터 이후 JDK 26까지 11번 인큐베이팅되었다. 그 사이 SVML/SLEEF 연동, 하드웨어 mask(predication), SVE, `MemorySegment` 연동, Float16, saturated/unsigned 연산 등이 추가되었고, Lucene(인덱싱 처리량 약 30% 향상)과 Netflix(해당 부분 CPU 7.5%에서 약 1%로) 같은 실사용 사례도 생겼다. public API가 되는 데 남은 가장 큰 조건은 Valhalla의 value type이다.

사용자 요구는 두 방향으로 갈라진다. 한쪽은 pre/post-loop를 직접 쓰지 않아도 되는 "더 쉬운" API이고, 발표자는 Babylon의 code model로 스칼라 코드를 벡터 코드로 들어올리는 방향을 제시한다. 다른 쪽은 `VPMULDQ` 같은 snowflake 명령어에 직접 접근하는 "더 낮은" API다. 이런 명령어를 크로스 플랫폼 API에 넣으려고 하면 전용 연산, mask 패턴 매칭, 캐스트 조합 중 어느 것을 골라도 보기 흉하다.

하드웨어 intrinsic API 사고 실험의 결론은 Java 전용 API를 새로 설계하지 말고, C 컴파일러들이 이미 수십 년 동안 다듬어 온 intrinsic 헤더(`immintrin.h`, `arm_neon.h`, `arm_sve.h`, `riscv_vector.h`)를 그대로 가져오자는 것이다. jextract가 Java 바인딩과 C 래퍼를 함께 만들고, FFM이 그것을 호출하고, JVM이 작은 네이티브 함수를 템플릿으로 삼아 인라인하고 레지스터를 특화하면, naive API의 문제(이름, 크기, 바인딩, 기본 구현)와 FFM만 쓸 때의 문제(호출 오버헤드)를 함께 풀 수 있다. 2015년 Machine Code Snippets에서 이미 검증한 최적화 단계를 이번에는 사람이 손으로 쓴 바이트 대신 네이티브 컴파일러의 출력에 적용하는 셈이다.

이를 위해 jextract의 네이티브 산출물 생성, FFM의 vector calling convention, JDK의 표준 벡터 표현(그리고 typed/untyped 선택), C2의 네이티브 코드 인라인과 템플릿 추출이 필요하다. 각각 독립적으로 진화할 수 있고, critical call처럼 다른 FFM 사용자에게도 이득이 된다. 마지막으로 발표자는 ISA 지원 여부 검사는 전제 조건일 뿐이며, 실제 성능 판단은 마이크로아키텍처 단위(Haswell의 gather, Skylake의 AVX-512, Zen 4의 64비트 곱셈)로 해야 한다는 점을 짚는다. 그래서 하드웨어 intrinsic API는 Vector API를 대체하지 않는다. 이식성과 점진적 저하가 필요한 대부분의 코드에는 Vector API를 쓰고, 특정 하드웨어에서 마지막 성능까지 짜내야 하는 소수의 코드에는 intrinsic을 쓰는 보완 관계다.

Java 개발자 입장에서 당장 할 일은 많지 않다. 이 구상은 아직 사고 실험이고, 실제로 존재하는 조각은 FFM, jextract, Vector API뿐이다. 다만 Vector API를 쓰고 있다면 public API 전환 전까지 `--add-modules jdk.incubator.vector`가 계속 필요하고 API가 바뀔 수 있다는 점, 그리고 pre/post-loop와 tail 처리를 직접 작성해야 한다는 점을 기억하면 된다. FFM으로 작은 네이티브 함수를 자주 호출하는 코드가 있다면 `Linker.Option.critical`을 검토해 볼 만하다.
