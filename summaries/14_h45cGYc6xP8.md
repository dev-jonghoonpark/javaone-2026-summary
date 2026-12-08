---
index: 14
id: h45cGYc6xP8
title: "Just-In-Time Compilation for Java Performance: Recent and Ongoing Improvements"
title_ko: "Java 성능을 위한 JIT 컴파일: 최근 및 진행 중인 개선 사항"
speakers: ["Roberto Castañeda Lozano (Oracle)"]
type: talk
category: runtime
tags: ["JIT", "C2", "Auto-Vectorization", "Intrinsics", "Scalarization", "Valhalla", "Leyden", "JDK 26"]
tldr: "JDK 21에서 26 사이 HotSpot JIT 컴파일러는 자동 벡터화, 인트린식, 동적 기능 확장성, 스칼라화를 개선하면서도 컴파일 시간과 코드 크기는 줄였다. JDK만 올려도 더 빠른 코드를 더 적은 비용으로 얻는다."
---

## 개요

발표자 Roberto Castañeda Lozano는 Oracle Java Platform Group에서 HotSpot 컴파일러를 개발한다. 아침 첫 세션에서 그는 "JIT 컴파일은 Java가 빠른 핵심 이유이고, 그 아래위의 컴퓨팅 스택이 계속 바뀌는 한 JIT 컴파일러의 일은 끝나지 않는다"는 주장을 펼친다. 이를 보이려고 JDK 21 이후 들어간 개선과 현재 진행 중인 작업 가운데 자신이 좋아하는 것들을 골라 소개한다. 수백 개 개선 중 일부만 고른 개인적 선택이며, Oracle만이 아니라 하드웨어 벤더, 클라우드 사업자, 라이브러리 개발자가 함께 기여하는 OpenJDK 전체의 관점에서 정리했다.

발표는 세 층으로 구성된다. 첫째는 하드웨어 진화에 대한 대응(자동 벡터화, 인트린식), 둘째는 언어와 사용 방식의 진화에 대한 대응(동시성, 상호운용성, 저수준 효율, 불변성과 Valhalla value object의 스칼라화), 셋째는 새로운 배포 모델에 대한 대응(Leyden, 컴파일 오버헤드 감소)이다. 결론은 단순하다. JIT 컴파일러는 그 어느 때보다 많은 최적화를 그 어느 때보다 적은 자원으로 수행하고 있으니 JDK 26을 써 보라는 것이다.

## JIT 컴파일과 tiered compilation 복습 [00:00]

Java 소스는 ahead-of-time으로 `javac`가 바이트코드로 바꾸지만, 발표자가 말하는 JIT 컴파일은 그 다음 단계다. JVM은 다른 managed runtime처럼 바이트코드를 하나씩 실행하는 인터프리터를 기본으로 갖고 있다. 그 대안이 JIT 컴파일러로, 여러 바이트코드를 한꺼번에 보고 최적화해서 실행 가능한 기계어를 만든다. 한 번에 더 많은 코드를 볼 수 있으니 더 많이 최적화할 수 있다.

JIT이 얼마나 중요한지는 SPECjbb2015 처리량으로 보여 준다. JIT을 끄고 돌린 결과와 기본 설정(JIT 사용)을 비교하면 21배 차이가 난다. 성능에 조금이라도 관심이 있다면 JIT 컴파일러는 필수라는 것이다.

![SPECjbb2015에서 JIT 컴파일 유무에 따른 처리량 차이(21배)](../slides/14_h45cGYc6xP8/02m10s.jpg)

실제로 JVM의 실행 방식은 둘이 아니라 셋이다. 시작은 빠르지만 성능이 낮은 방식부터, 시간이 걸리지만 빠른 코드를 내는 방식까지 트레이드오프가 있다.

- **인터프리터**: 첫 바이트코드부터 바로 실행하지만, 컴파일된 코드에 비하면 느리다.
- **C1**: 경량 컴파일러. 컴파일러치고는 빨리 끝나고, 적당히 빠른 코드를 만든다.
- **C2**: 코드를 오래 들여다보며 최적화 기회를 찾아 가장 빠른 코드를 만든다.

기본 실행 모드인 tiered compilation은 셋을 조합해 높은 성능과 짧은 warmup을 함께 노린다. 인터프리터는 실행하면서 동시에 프로파일러 역할을 한다. 어떤 코드가 뜨거워지면 C1에 넘기는데, C1이 만든 코드에도 프로파일링 계측이 들어 있어 인터프리터보다 약 10배 빠르게 프로파일을 모은다. 그렇게 애플리케이션에서 성능에 정말 중요한 핵심부를 찾으면 C2가 시간과 자원을 들여 최고의 코드를 만든다.

## 이미 다 된 것 아닌가 [05:10]

tiered compilation은 대부분의 애플리케이션에서 뛰어난 성능과 무난한 응답성을 제공한다. 컴파일러 최적화는 1960~70년대부터 연구된 분야이고, HotSpot은 25년 넘게 기본적인 최적화를 지원해 왔다. 동적 언어인 Java에 꼭 필요한 devirtualization이나 range check 제거도 처음부터 있었다. 그렇다면 할 일이 끝났는가? 발표자는 두 가지 이유로 아니라고 답한다.

첫째, 짜낼 성능은 언제나 남아 있다. 나무에서 열매를 따는 것과 같아서, 낮게 달린 큼직한 열매는 오래전에 땄지만 높은 곳에는 아직 열매가 있다. 더 올라가야 하고 열매도 덜 달지만, 따서 Java 커뮤니티 전체에 나눠 주면 그만한 가치가 있다. 발표자는 x64에서 DaCapo 벤치마크로 JDK 21 대비 JDK 26의 향상을 측정했다. GC 등 다른 JVM 컴포넌트의 영향은 최대한 줄여 JIT 효과만 근사적으로 떼어 냈다.

![JDK 21 대비 JDK 26의 DaCapo 향상(x64, 다른 JVM 컴포넌트 영향 축소)](../slides/14_h45cGYc6xP8/06m35s.jpg)

- x64: 통계적으로 유의한 벤치마크에서 대략 1~7% 향상(pmd 약 6.6%, fop 약 4.6%, batik 약 3.4%, xalan 약 2%, eclipse 약 1.5%, h2 약 1%). 나머지는 통계적으로 유의하지 않음(α = 0.01).
- ARM64(aarch64): x86만큼 오래된 플랫폼이 아니라 열매가 아직 낮게 달려 있어 향상 폭이 더 크다. xalan 약 22%, h2 약 14.5%, eclipse 약 10%, biojava 약 9%, jython 약 7.5%, pmd 약 6.5%, fop 약 5%, spring 약 4.5%, zxing 약 3.5%, batik·graphchi 약 2.5%. avrora, jme, kafka, sunflow, tomcat은 통계적으로 유의하지 않음.

![JDK 21 대비 JDK 26의 DaCapo 향상(aarch64)](../slides/14_h45cGYc6xP8/07m45s.jpg)

아무것도 하지 않고 JDK만 올리면 얻는 이득이다.

둘째, 더 근본적인 이유로 JIT 컴파일러는 컴퓨팅 스택의 한가운데 있다. 아래에서는 하드웨어가, 위에서는 언어와 사용 방식이, 옆에서는 배포 방식이 바뀐다. 스택이 바뀌는 한 JIT 컴파일러도 계속 적응해야 한다.

![스택은 멈추지 않는다: 하드웨어 진화, 언어 진화, 배포 모델](../slides/14_h45cGYc6xP8/08m05s.jpg)

| 하드웨어 진화 | 언어 진화 | 배포 모델 |
|---|---|---|
| Parallelism | Concurrency | Horizontal scaling |
| Specialization | Interoperability | Continuous deployment |
| | Low-level efficiency | Microservices |
| | Immutability | |

## 하드웨어 진화: 벡터화 [10:38]

슬라이드 부제는 "Write once, **perform** everywhere"다. 10여 년 전 power wall에 부딪히면서 클럭을 올려 공짜로 성능을 얻던 시대는 끝났고, 하드웨어는 명령어·데이터·스레드 수준의 병렬성으로 방향을 틀었다. 또 하나의 흐름은 암호화처럼 특정 도메인 작업을 위한 전용 명령어가 늘어나는 것이다.

데이터 수준 병렬성은 벡터 명령어로 활용한다. 같은 연산을 여러 데이터에 동시에 적용하는 명령어다.

```
scalar version            vector version
r1 = add(r5, r9)          [r1...r4] = vector_add_4([r5...r8], [r9...r12])
r2 = add(r6, r10)
r3 = add(r7, r11)
r4 = add(r8, r12)
```

Java에서 이를 쓰는 방법은 두 가지다.

| 메커니즘 | 범위 | 수작업 |
|---|---|---|
| Vector API (WIP, 피드백 환영) | 넓음 | 필요 |
| JIT auto-vectorization | 제한적 | 불필요 |

Vector API는 아직 incubator 단계로, 플랫폼 독립적으로 벡터 프로그래밍을 할 수 있게 해 주는 추상화다. 프로그래머가 알고리즘을 직접 병렬화하므로 적용 범위가 넓고 다양한 벡터 명령어에 접근할 수 있지만, 전문성과 수작업이 필요하다. 이 주제는 같은 날 Vladimir Ivanov의 세션 "Beyond Vector API: A Quest for a Lower Level API"로 넘기고, 이 발표는 JIT의 자동 벡터화에 집중한다. 자동 벡터화는 잘 알려진 병렬 패턴만 다루지만 완전히 투명하게 동작한다.

### 자동 벡터화 예시 [13:48]

픽셀 배열을 돌며 각 픽셀에 조명 변환을 적용하는 그래픽 코드다. 각 픽셀 처리가 서로 독립적이라 순서를 섞어도 결과가 같고, 그만큼 병렬성이 크다.

```java
for (int i = 0; i < outputRGB.length; i++) {
    float x = coordsX[i];
    float y = coordsY[i];
    float nx = normalsX[i];
    float ny = normalsY[i];
    float nz = normalsZ[i];

    float dx = x - l.x;
    float dy = y - l.y;
    float dz = 0.2f;
    float d2 = dx * dx + dy * dy + dz * dz;
    float d = (float)Math.sqrt(d2);
    float d3 = d * d2;

    float dotProduct = nx * dx + ny * dy + nz * dz;
    float luminosity = Math.max(0, dotProduct / d3) * c;

    int r = (int)(luminosity * l.r) & 0xff;
    int g = (int)(luminosity * l.g) & 0xff;
    int b = (int)(luminosity * l.b) & 0xff;
    int c = (r << 16) + (g << 8) + b;
    outputRGB[i] += c;
}
```

벡터 명령어가 강력하지 않은 발표자의 노트북에서도 자동 벡터화(기본 활성화)로 초당 프레임이 약 22에서 약 47로, 대략 2배가 됐다. GPU처럼 수천 배 빨라지지는 않지만, 개발자가 할 일은 없다.

![자동 벡터화 유무에 따른 초당 프레임 비교](../slides/14_h45cGYc6xP8/14m45s.jpg)

### JDK 26: reduction의 일관된 벡터화 [15:15]

발표자가 가장 좋아하는 개선이다. reduction은 배열이나 컬렉션을 돌면서 각 원소에 연산을 적용해 하나의 값으로 누적하는 패턴이다(합계, 최댓값 등).

```java
// 왼쪽: 단순 합계
int sum = 0;
for (int i = 0; i < a.length; i++) {
    sum += a[i];
}

// 오른쪽: dot product
int sum = 0;
for (int i = 0; i < a.length; i++) {
    sum += a[i] * b[i];
}
```

왼쪽이 하는 일이 더 적으니 최소한 같은 속도는 나와야 한다. 그런데 JDK 21에서는 왼쪽이 더 느렸다. 컴파일러는 둘 다 벡터화할 수 있었지만, 벡터화에는 데이터를 다른 레지스터 뱅크로 옮기는 등의 오버헤드가 있어서 루프 안의 일이 너무 적은 왼쪽 코드는 이득이 될지 확신하지 못하고 벡터화를 주저했다. 오른쪽은 일이 충분하니 벡터화했다.

JDK 26에는 벡터화의 비용과 이득을 더 잘 판단하는 모델이 들어갔다. 이제 컴파일러는 왼쪽도 벡터화하는 것이 당연히 이득임을 알아채고, 실제로 약 4배 빨라졌다. 처리량 차트에서 오른쪽 dot product는 JDK 21과 26이 비슷한 수준이고, 왼쪽 합계만 JDK 26에서 크게 뛰어 오른쪽을 앞선다. reduction 벡터화가 마침내 일관되게 동작한다.

### JDK 26: 배열 비중첩 speculation [17:30]

```java
void copyShift(int[] src, int[] dst) {
    for (int i = 1; i < dst.length; i++) {
        dst[i] = src[i - 1];
    }
}
```

이 코드를 보면 컴파일러는 곧바로 `src`와 `dst`가 같은 배열인지 묻는다. 같은 배열이면 벡터화가 잘못된 결과를 내기 때문이다. 이름이 달라도 컴파일러는 같은 배열이 넘어오는 경우까지 올바르게 처리해야 한다. JDK 21은 모르니까 벡터화하지 않는 쪽을 택했다.

경험상 대부분은 서로 다른 배열이다. 그래서 JDK 26은 JIT의 고전 기법인 speculation을 쓴다. 두 배열이 겹치지 않는다고 가정하고 벡터화하되, 가정이 틀렸을 때 복구해서 올바르게 동작하는 경로를 남겨 둔다. 흔한 경우는 벡터화하고 드문 경우는 따로 처리하는 방식이라 프로그램이 깨지지 않는다.

## 하드웨어 진화: 인트린식 [19:01]

인트린식은 핵심 라이브러리 메서드 같은 흔한 연산을 플랫폼별로 손으로 짠 저수준(사실상 기계어) 구현이다. JIT 컴파일러가 접근하지 못하는 플랫폼 전용 명령어나 마이크로아키텍처에 대한 세밀한 지식을 활용할 수 있어 더 좋은 성능을 낸다.

흐름은 단순하다. JVM이 뜨거운 메서드의 컴파일을 요청하면 컴파일러는 먼저 "이 메서드의 인트린식 버전이 있는가"를 확인한다. 없으면 평소처럼 컴파일하고, 있으면 그 고도로 최적화된 구현을 쓴다.

발표자는 컴파일러 엔지니어로서 인트린식이 반갑지만은 않다고 털어놓는다. 유지보수 부담이 크고, 어느 정도는 컴파일러의 한계를 인정하는 셈이라 인트린식을 쓸 때마다 패배감이 든다고 한다. 그래도 성능이 좋으니 실용적으로 받아들이고, 언젠가 JIT이 따라잡아 인트린식 의존이 줄기를 바란다.

최근 개선은 다음과 같다.

- **암호화**: AES-GCM(x64), SHA(x64, aarch64), P256(x64), Poly1305(x64), 양자 내성 ML-KEM과 ML-DSA(x64, aarch64) 등. 포스트 양자 암호까지 대비했다. 관련 내용은 다음 날 Sean Mullan의 "Java and PQC" 세션에서 다룬다.
- **배열과 문자열**: Java의 기본 재료라 늘 작업이 이어진다. 배열 hash code(aarch64), `Arrays.sort`(x64), `String.indexOf`(x64), FFM API를 통한 상호운용성에 중요한 `Unsafe::setMemory`(x64, aarch64) 등이 추가됐다. 이런 메서드를 쓰면 JDK 업그레이드만으로 빨라진다.

발표자가 살펴본 바로는 대부분 JIT보다 뛰어난 수작업 벡터화, 또는 Intel SHA extensions 같은 아주 특수한 하드웨어 명령어를 쓰기 위한 것이었다. 후자를 컴파일러가 자동으로 활용하게 될 가능성은 거의 없다고 본다.

## 언어 진화: 동시성 [22:11]

언어 진화에서 발표자가 짚은 흐름은 네 가지다. 동시성, 상호운용성, 저수준 효율, 불변성(데이터 지향 프로그래밍).

Java는 여러 면에서 동적 언어다. 대표적인 동적 연산이 두 가지 있다.

- **subtype check**: `obj instanceof Dog`처럼 아무것도 모르는 객체가 어떤 클래스의 인스턴스이거나 인터페이스를 구현하는지 확인한다.
- **virtual call**: 객체의 `toString()`을 호출할 때 실제 구현이 객체의 클래스에 따라 달라진다.

JVM은 오래전부터 캐싱으로 이 연산을 빠르게 해 왔다. 결과가 캐시에 있으면 쓰고, 없으면 계산해서 캐시를 갱신하거나 쓸모없어진 캐시를 버린다. 문제는 두 경우 모두 캐시가 중앙 집중식이라, 스레드가 많아지고 특히 캐시를 갱신해야 할 때 병목이 된다는 점이다.

Netflix TechBlog(2022, "Seeing through hardware counters: a journey to threefold performance increase")에는 이런 문장이 있다. "우리의 수정(subtype check 캐싱 비활성화)으로 처리량이 약 350 RPS까지 올라갔고, 처음 도달한 처리량 대비 3.5배 향상이다." 여러 스레드로 도는 특정 마이크로서비스에서 이 캐시가 실제 병목이었다.

JDK 21에서 26 사이에 바뀐 점:

- **subtype check**: 캐시를 더 확장성 있고 견고한 해시 테이블로 교체했다. 스레드 수와 상관없이 확장성 문제가 없다.
- **virtual call**: 캐시에 간접 계층을 하나 추가해, 적은 오버헤드로 캐시를 다른 상태로 전환할 수 있게 했다.

## 언어 진화: 상호운용성과 저수준 효율 [25:20]

상호운용성 쪽 작업은 대부분 FFM(Foreign Function & Memory) API가 대체 대상인 JNI와 비슷한 성능을 내도록 하는 것이다. FFM에는 추가 추상화와 안전장치가 있지만 그래도 좋은 성능을 내야 한다. 자세한 내용은 같은 날 Per Minborg의 "Native and AI Interoperability with JDK 25 and the FFM API" 세션에서 다룬다.

### 비트 수준 추론 (WIP) [26:24]

평소에는 고수준 Java를 쓰더라도, 어떤 도메인에서는 특정 알고리즘의 성능을 끝까지 짜내야 할 때가 있다. 예시는 One Billion Row Challenge 우승 엔트리의 핵심 코드로, ASCII로 표현된 숫자를 분기 없이 비트 연산만으로 정수로 바꾼다.

```java
// Special method to convert a number in the ascii number into an int without branches created by Quan Anh Mai.
private static long convertIntoNumber(int decimalSepPos, long numberWord) {
    int shift = 28 - decimalSepPos;
    // signed is -1 if negative, 0 otherwise
    long signed = (~numberWord << 59) >> 63;
    long designMask = ~(signed & 0xFF);
    // Align the number to a specific position and transform the ascii to digit value
    long digits = ((numberWord & designMask) << shift) & 0x0F000F0F00L;
    // Now digits is in the form 0xUU00TTHH00 (UU: units digit, TT: tens digit, HH: hundreds digit)
    // 0xUU00TTHH00 * (100 * 0x1000000 + 10 * 0x10000 + 1) =
    // 0x000000UU00TTHH00 + 0x00UU00TTHH000000 * 10 + 0xUU00TTHH00000000 * 100
    long absValue = ((digits * 0x640a0001) >>> 32) & 0x3FF;
    return (absValue ^ signed) - signed;
}
```

일반적으로 권할 만한 Java 작성법은 아니지만, 최고 성능이 필요하면 이렇게 쓸 수밖에 없고, JIT도 그런 경우를 도와야 한다. JIT 컴파일러는 변수가 가질 수 있는 숫자 범위를 추론하는 데는 능하지만, 개별 비트에 대한 추론과 두 영역을 오가는 추론은 약했다. 현재 JDK 26은 이 코드를 분석해도 `designMask`가 어떤 `long`이든 될 수 있다고 보고, 반환값에 대해서도 아는 것이 없다.

진행 중인(미출시) 작업은 비트 연산에서 숫자 범위에 대한 사실을 추론하고, 반대로 범위에서 비트에 대한 사실을 추론하는 식으로 두 영역을 오간다. 그러면 이 예시에서 `designMask`의 범위를 아주 좁게 잡을 수 있고, 반환값도 특정 하한과 상한 사이에 있다고 알 수 있다. 이 예시에서는 당장 최적화로 이어지지 않을 수 있지만, 일반적으로 컴파일러가 변수 값에 대해 더 많이 알수록 더 많은 최적화가 가능해진다.

### JDK 26: 파라미터가 매우 많은 메서드의 C2 컴파일 [29:05]

이 예시는 실제 코어 라이브러리 코드로, 자동 생성된 것이다.

```java
package sun.security.util.math.intpoly;
...
public final class IntegerPolynomialP521 extends IntegerPolynomial {
    ...
    private void carryReduce(long[] r, long c0, long c1, long c2, long c3, long c4, long c5, long c6, long c7,
        long c8, long c9, long c10, ..., long c34, long c35, long c36) {
        long c37 = 0;
        //reduce from position 36
        c17 += (c36 << 11) & LIMB_MASK;
        c18 += c36 >> 17;
        ...
        carryReduce0(r, c0, c1, c2, ..., c35, c36, c37);
    }
    ...
}
```

JDK 21의 C2는 파라미터가 이렇게 많은 메서드를 컴파일하지 못해 C1에 머물렀고, 그만큼 성능이 떨어졌다. JDK 26에서는 C2로 컴파일할 수 있다. 발표자는 "이렇게 짜지 말라, 하지만 꼭 그래야 한다면 우리가 함께하겠다"고 정리한다.

## 언어 진화: 불변성과 value object의 스칼라화 (WIP) [29:35]

Project Valhalla의 value object는 "내용만으로 본질이 결정되는 불변 객체"다. 정체성(identity)이 없다. JEP 401: Value Classes and Objects(Preview)로 진행 중이며 아직 출시되지 않았다.

```java
class ColorRGB {
    int r, g, b;
    ...
}
```

빨강·초록·파랑 값이 같은 두 `ColorRGB` 인스턴스는 사실상 같은 색이다. 이 작업이 통합되면 클래스에 `value` 키워드를 붙여 이를 JDK에 알릴 수 있고, 그러면 같은 값을 가진 두 인스턴스는 `==`로도 같다.

```java
value class ColorRGB {
    int r, g, b;
    ...
}

// Clearer behavior:
new ColorRGB(0, 0, 0) == new ColorRGB(0, 0, 0)
```
 프로그래밍 모델 측면의 장점은 같은 날 Daniel Smith의 "Better Tools for Immutable Data" 세션에서 다룬다.

### 스칼라화란 [31:55]

가변성과 정체성을 포기하면 JVM이 최적화할 여지가 생긴다. JIT 입장에서 가장 흥미로운 최적화가 스칼라화(scalarization)다. 새 `ColorRGB`를 할당해 `redValue` 등으로 초기화하고, 얼마 뒤 `r` 값만 반환하는 코드를 생각해 보자. 여기에는 힙 할당이 있다. 요즘 GC가 뛰어나도 할당에는 비용이 있고, 이 경우엔 불필요하다.

```java
// 원래 코드: 비용이 들고 불필요한 힙 할당
ColorRGB color = new ColorRGB(redValue, ..., ...);
...
return color.r;

// 스칼라화: 필드를 지역 변수(스택 또는 레지스터)로 대체
int color_r = redValue;
int color_g = ...;
int color_b = ...;
...
return color_r;
```

스칼라화는 할당을 개념적으로 필드에 대응하는 지역 변수 선언으로 바꾸는 것이다. 객체를 구성 요소로 분해해서 다룬다. 그것만으로도 이득이 크다. 이 지역 변수들은 레지스터, 최악의 경우에도 스택에 놓이므로 힙보다 메모리 접근이 훨씬 좋아진다. 게다가 JIT이 객체 내부를 들여다보며 구성 요소별로 추론할 수 있게 되니, 쓰이지 않는 필드 계산은 dead code로 보고 제거할 수 있다. 스칼라화는 그 자체로도 가치 있고, 다른 최적화의 길도 열어 준다.

### 더 현실적인 예: 픽셀 블렌딩 [33:49]

```java
static void blend(ColorRGB[] pixels) {
    for (int i = 0; i < pixels.length; i++) {
        ColorRGB current = pixels[i];

        ColorRGB left = ...
        ColorRGB right = ...
        ColorRGB neighbors = left.blend(right);

        for (int j = 0; j < N; j++) {
            current = current.blend(neighbors);
        }
        pixels[i] = current;
    }
}
```

각 픽셀의 색을 좌우 이웃과 여러 번 블렌딩한다. value class는 불변이라 필드를 바꿀 수 없고, `blend`가 매번 새 객체를 반환한다. 그 결과 뜨거운 루프 안에서 엄청난 양의 할당이 일어난다. 현재 JDK 26에서 일반 클래스로 돌리면 결과가 나쁘다(약 6 FPS). 아무리 좋은 GC도 이렇게 많이 할당하면 할 수 있는 게 별로 없다. value class로 선언하면 곳곳에서 스칼라화가 일어나 힙 할당이 사라지고, 약 29 FPS로 성능이 크게 오른다.

![일반 ColorRGB와 value ColorRGB(WIP)의 초당 프레임 비교](../slides/14_h45cGYc6xP8/35m05s.jpg)

## 일반 객체의 스칼라화 [35:30]

모든 객체가 value object가 될 수는 없다. 정체성이 필요하거나 코드를 고칠 여유가 없을 수도 있다. 좋은 소식은 C2가 지금도 일반 객체를 일부 상황에서 스칼라화한다는 것이고, 나쁜 소식은 그 범위가 제한적이라는 것이다.

- **컴파일 범위**: 일반 객체를 스칼라화하려면 한 번의 JIT 컴파일 안에서 객체의 전체 수명을 볼 수 있어야 한다. 함께 컴파일되지 않은 다른 메서드가 그 객체에 접근하면 스칼라화할 수 없다. value object는 수명이 여러 JIT 컴파일에 걸쳐 있어도 스칼라화할 수 있다.
- **분석 난이도**: 일반 객체는 escape analysis라는 정교한 분석으로 보이지 않는 다른 코드가 이 객체를 변경하지 않음을 증명해야 한다. 어렵고 시간이 드는 분석이다. value object는 불변이라 분석이 필요 없다.

그래도 일반 객체 스칼라화는 계속 좋아지고 있다. JDK 26은 일부 object merge를 거쳐서도 스칼라화한다.

```java
ColorRGB color;
if (...) {
    color = new ColorRGB(redValue, ..., ...);
} else {
    color = ColorRGB.default;
}
return color.r;
```

마지막 줄의 `color`는 if 분기에서 새로 할당한 객체일 수도, else 분기의 `ColorRGB.default`일 수도 있다(if-then-else merge). JDK 21은 이런 경우 아무것도 못 했지만, JDK 26은 이 merge를 거쳐 스칼라화해 `new ColorRGB` 할당을 없앤다.

| | 일반 객체 | value object (WIP) |
|---|---|---|
| 컴파일 범위 | 단일 JIT 컴파일 | 여러 JIT 컴파일 |
| 분석 난이도 | 높음 | 낮음 |
| merge 지원 | JDK 21: 없음 / JDK 26: 부분 / 목표: 전체 | 전체 |

### Generalized Scalar Replacement (WIP) [38:55]

merge 패턴을 완전히 지원해 value object 수준으로 끌어올리려는 작업이 generalized scalar replacement다. 대상 패턴의 예는 loop merge다.

```java
ColorRGB color = ...
while (...) {
    color = new ColorRGB(color.r + 1, ..., ...);
}
```

루프 안 할당에서 `color`는 처음 진입했다면 루프 밖의 초기값이고, 아니면 직전 반복에서 할당한 객체다. JDK 26은 이 경우를 처리하지 못한다. 이런 패턴은 어디에나 있다. 앞의 블렌딩 벤치마크에서도 루프 안 `current.blend` 호출에 이 패턴이 숨어 있다. 이 작업과 escape analysis 개선이 함께 되면, `ColorRGB`를 value class로 선언하지 않고 일반 객체로 둬도 같은 효과를 얻을 수 있다.

블렌딩 벤치마크에 세 번째 막대를 더한 차트가 이를 보여 준다.

| 구성 | 초당 프레임 |
|---|---|
| 일반 `ColorRGB` | 약 6 |
| value `ColorRGB` (WIP) | 약 29 |
| 일반 `ColorRGB` + generalized scalar replacement + partial escape analysis (WIP) | 약 29.5 |

![Generalized scalar replacement(WIP) 적용 시 블렌딩 벤치마크 초당 프레임](../slides/14_h45cGYc6xP8/39m50s.jpg)

그렇다고 Valhalla 10년의 작업이 무의미해지는 것은 아니다. 슬라이드의 한 줄 요약은 "수작업과 최적화의 견고함(robustness) 사이의 트레이드오프를 기억하라"다. 자동 벡터화와 Vector API의 관계처럼 여기에도 트레이드오프가 있다. value class로 선언하면 프로그래밍 모델상의 이점에 더해 스칼라화가 반드시 일어난다는 보장을 얻는다. 일반 객체에 맡기면 운이 좋은 날엔 자동으로 스칼라화되겠지만, 코드를 조금 바꾸면 컴파일러가 다른 판단을 내리거나 다른 메서드 묶음을 함께 컴파일하게 되고, 객체 수명을 다 보지 못해 최적화가 조용히 사라질 수 있다. Oracle은 두 방향 모두 계속 밀고 나간다.

## 새 배포 모델 지원 [41:05]

JVM은 오랫동안 장기 실행 애플리케이션의 성능 모델에 맞춰 최적화돼 왔다. 프로그램은 startup 단계(첫 요청 처리 또는 main 진입까지 등 정의는 여러 가지)를 지나 warmup 단계에 들어간다. warmup에서는 JIT 컴파일뿐 아니라 무엇을 컴파일할지 정하는 프로파일링 활동이 활발하고, 성능이 점점 올라가다 포화되면 steady state에 이른다. 이후 서버는 몇 시간이고 뛰어난 성능으로 돈다.

![장기 실행 애플리케이션의 성능 곡선: startup, warmup, steady state](../slides/14_h45cGYc6xP8/42m10s.jpg)

최근에는 수평 확장, 마이크로서비스, 지속적 배포 같은 흐름 때문에 짧게 사는 애플리케이션이나 빠른 시작이 필요한 애플리케이션에 관심이 커졌다. 커맨드라인 도구도 그렇다. Java로 짠 `ls`를 실행하고 1초씩 기다리고 싶은 사람은 없다. Java의 유연성과 동적 특성을 희생하지 않고 startup과 warmup을 개선할 수 있을까? 그 답이 Project Leyden이다. JIT 관점에서는 warmup에서 하던 활동을 배포 전 training 단계로 옮겨 ahead-of-time으로 수행한다.

- **JEP 515: Ahead-of-Time Method Profiling** (JDK 25, 완료): warmup의 프로파일링 부분을 training run으로 옮겨 AOT cache에 담는다.
- **JEP draft: Ahead-of-Time Code Compilation** (WIP): 컴파일된 네이티브 코드 자체를 AOT cache로 옮긴다.

![JEP 515와 AOT Code Compilation JEP 초안](../slides/14_h45cGYc6xP8/43m30s.jpg)

자세한 내용은 바로 다음 Dan Heidinga의 "Training Java: Ahead of Time Updates from Project Leyden" 세션에서 다룬다.

### JIT 컴파일 오버헤드 줄이기 [43:45]

training run 없는 전통적인 JIT 환경에서도 무거운 C2의 오버헤드를 줄이는 일은 언제나 가치가 있다. JDK 26은 21 대비 C2 오버헤드를 크게 줄였는데, 대부분 GC, 특히 G1과의 상호작용을 단순화한 덕분이다. 슬라이드에는 JEP 475: Late Barrier Expansion for G1(발표자가 저자)과 JEP 522: G1 GC: Improve Throughput by Reducing Synchronization이 제시됐다. 이 효과는 컴파일 시간과 컴파일러의 전체 자원 사용에 그대로 반영된다.

![DaCapo에서 JDK 21 대비 JDK 26의 JIT 컴파일 시간 감소](../slides/14_h45cGYc6xP8/44m25s.jpg)

생성 코드의 속도가 아니라 컴파일러 자체의 속도를 잰 결과다. 대부분 벤치마크에서 5~17% 정도 빨라졌다(tomcat 약 17%, jython 약 16%, kafka 약 16%, fop 약 14%, xalan 약 13.5%, spring 약 11%, batik·eclipse 약 10% 등. graphchi, sunflow, zxing은 통계적으로 유의하지 않음). 생성된 코드 크기도 대부분 5~10% 줄었다(kafka 약 10.5%, tomcat 약 10.4%, xalan 약 10%, graphchi 약 9.7%, fop·pmd·zxing 약 8.5%, jme 약 8%, jython·spring 약 7.5%, eclipse·h2 약 6.5%, batik 약 6.3%, biojava 약 4.6%, sunflow 약 3%. avrora는 통계적으로 유의하지 않음). JIT 컴파일된 코드는 네이티브 메모리에 저장되는데, 큰 애플리케이션에서는 기가바이트 이상이 되기도 하니 5~10% 감소는 의미가 있다.

발표자는 이 대목을 곱씹어 보라고 말한다. 컴파일러는 그 어느 때보다 많은 최적화를 하고 더 영리해졌는데, 동시에 비용은 더 낮아졌다.

## 마무리: 세 가지 메시지 [45:50]

1. JIT 컴파일은 Java 성능에 필수다. Java가 빠른 핵심 요인 중 하나이거나 바로 그 요인이다.
2. 주변 컴퓨팅 스택은 끊임없이 바뀐다. JIT 컴파일러도 계속 진화해 변화 속에서 성능을 유지하고, 흐름을 앞서가려 한다.
3. JIT 컴파일은 릴리스마다 투명하게, 몇 퍼센트씩 좋아진다. 더 적은 자원으로 더 많은 최적화를 한다. 괜찮은 거래라고 생각한다면 JDK 26을 써 보라.

## Q&A [47:15]

**Q. 최솟값·최댓값·합계를 stream API로 계산하면 JIT이 내부를 덜 보게 되니 나쁜가?**

A. stream으로 이런 패턴을 컴파일하면 보조 할당과 보조 메서드가 생기는 건 맞다. 하지만 JIT은 한 번에 메서드 하나만 컴파일하지 않고 여러 메서드를 함께 본다. 대부분은 stream에 해당하는 메서드들을 한꺼번에 추론해서 추가 추상화의 오버헤드를 제거한다. 마침 Oracle도 escape analysis와 스칼라화로 stream을 그 어느 때보다 잘 처리하도록 이 추상화를 집중적으로 보고 있다.

## 정리

- JIT 효과만 떼어 봐도 JDK 21에서 26으로 올리면 x64에서 수 퍼센트, ARM64에서 최대 약 22%(xalan)의 향상이 나온다. 코드 변경 없이 얻는 이득이다.
- JDK 26의 자동 벡터화는 비용 모델 개선으로 단순 reduction도 일관되게 벡터화하고(예시에서 약 4배), 배열 비중첩을 speculation해 복사·시프트 루프도 벡터화한다.
- 멀티스레드 서비스에서 병목이던 subtype check와 virtual call 캐시가 해시 테이블과 간접 계층으로 바뀌었다. `instanceof`나 다형 호출이 많은 고동시성 코드라면 업그레이드 효과를 확인해 볼 만하다.
- value class(WIP)는 스칼라화를 보장하고, 일반 객체 스칼라화도 merge 지원 확대와 generalized scalar replacement로 따라잡는 중이다. 보장이 필요한 핫패스라면 value class가, 그렇지 않다면 JIT의 자동 최적화가 답이다.
- 같은 최적화를 더 싸게 한다. JDK 26의 C2는 컴파일 시간을 5~17% 줄이고 코드 크기도 줄였으며, Leyden(JEP 515와 AOT 코드 컴파일)은 warmup 비용 자체를 training run으로 옮기고 있다.
