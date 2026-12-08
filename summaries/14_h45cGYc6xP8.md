---
index: 14
id: h45cGYc6xP8
title: "Just-In-Time Compilation for Java Performance: Recent and Ongoing Improvements"
title_ko: "Java 성능을 위한 JIT 컴파일: 최근 및 진행 중인 개선 사항"
speakers: ["Roberto Castañeda Lozano (Oracle)"]
type: talk
category: runtime
tags: ["JIT", "C2", "Auto-Vectorization", "Intrinsics", "Scalarization", "Valhalla", "Leyden"]
tldr: "JDK 21에서 26 사이 HotSpot JIT 컴파일러의 자동 벡터화, 인트린식, 동적 기능 확장성, 스칼라화 개선과 진행 중인 작업을 소개하며, JDK 업그레이드만으로 더 적은 비용에 더 빠른 코드를 얻을 수 있음을 보여준 세션."
---

## 한눈에 보기
Oracle 컴파일러 엔지니어 Roberto Castañeda Lozano는 JIT 컴파일이 Java 성능의 핵심 요인이며, 하드웨어·언어·사용 방식·배포 모델이 계속 바뀌는 한 JIT 컴파일러의 진화도 끝나지 않는다고 말한다. JDK 21→26 기준으로 x86에서는 1~5%, ARM64에서는 5~20% 수준의 JIT 기인 성능 향상이 있었다. 발표는 하드웨어(자동 벡터화, 인트린식), 언어 진화(동시성, FFM, 저수준 최적화, Valhalla value object와 스칼라화), 배포 모델(Leyden, 컴파일 오버헤드 감소)의 세 층으로 개선 사항을 정리한다. 결론은 JIT 컴파일러가 더 많은 최적화를 더 적은 자원으로 수행하고 있으니 JDK 26을 써 보라는 것이다.

## 주요 내용
### JIT과 tiered compilation 복습 [00:00]
- 인터프리터(빠른 시작, 낮은 성능) → C1(가벼운 컴파일, 프로파일링 계측 포함, 인터프리터보다 약 10배 빠른 프로파일 수집) → C2(무거운 최적화)로 이어지는 tiered compilation이 기본값
- SPECjbb 2015에서 JIT 유무의 차이는 압도적
- 낮게 달린 열매는 이미 땄지만 높이 달린 열매가 남아 있음. JIT만 분리 측정했을 때 JDK 21→26 향상은 x86에서 1~5%, ARM64에서 5~20%
- JIT 컴파일러는 하드웨어 벤더, 클라우드 사업자, 라이브러리 개발자가 함께 기여하는 OpenJDK 협업의 중심지

### 하드웨어: 자동 벡터화 [10:38]
- power wall 이후 하드웨어는 병렬성(명령어·데이터·스레드 수준)과 도메인 특화 명령어로 진화
- SIMD 활용 경로는 두 가지: Vector API(인큐베이터, 수동이지만 범위가 넓음)와 C2 자동 벡터화(투명하지만 알려진 패턴에 한정). 픽셀 변환 루프 예시에서 노트북 기준 약 2배 향상
- JDK 26: 개선된 비용 모델로 reduction 패턴(합계, 최댓값 등)을 일관되게 벡터화. JDK 21에서는 단순 합계가 더 복잡한 dot product보다 느린 역전이 있었으나 26에서 약 4배 향상
- JDK 26: source/destination 배열이 겹치지 않는다고 speculation한 뒤 벡터화하고, 겹치는 경우를 위한 복구 경로를 둠(21에서는 아예 벡터화 포기)

### 하드웨어: 인트린식 [19:01]
- 인트린식은 핵심 라이브러리 메서드의 플랫폼별 수작업 구현. 컴파일 전에 인트린식 존재 여부를 먼저 확인
- 컴파일러 엔지니어 입장에선 유지보수 부담이자 "패배의 인정"이지만 실용적으로 사용
- 최근 암호화 알고리즘 인트린식 다수 추가(포스트 양자 포함). ARM64 배열 hashCode, x86 배열 정렬, x86 문자열 indexOf 등 배열·문자열 인트린식 추가
- 대부분 JIT보다 뛰어난 수작업 벡터화나 Intel SHA extensions 같은 특수 명령어 활용이 목적

### 언어 진화: 동시성, 상호운용성, 저수준 효율 [22:11]
- 동적 연산(subtype check, virtual call)의 중앙 집중식 캐시가 멀티스레드에서 병목. Netflix는 subtype check 캐시 비활성화만으로 특정 마이크로서비스에서 3.5배 향상을 보고
- JDK 21→26: subtype check 캐시를 확장성 있는 해시 테이블로 교체, virtual call 캐시에 간접 계층을 추가해 저비용 상태 전환
- FFM API가 JNI와 대등한 성능을 내도록 하는 작업
- 진행 중: One Billion Row Challenge 우승 코드처럼 비트 연산을 쓰는 코드에 대해 비트 수준 정보와 숫자 범위를 양방향으로 추론하는 분석
- JDK 26: 파라미터가 매우 많은 메서드(자동 생성된 코어 라이브러리 코드)도 C1 대신 C2로 컴파일 가능

### 불변성과 Valhalla: 스칼라화 [29:35]
- JEP 401 value class(진행 중): 식별성이 없고 필드 값으로만 정의되는 객체. `ColorRGB` 같은 클래스에 `value` 키워드
- 스칼라화: 힙 할당을 필드별 지역 변수로 분해해 레지스터·스택에 두고, 이후 dead code 제거 등 추가 최적화를 가능하게 함. blend 루프 벤치마크에서 value class로 선언하면 할당이 사라져 큰 성능 향상
- 일반 객체도 C2가 스칼라화하지만 한 컴파일 단위에서 객체 생애 전체를 봐야 하고 escape analysis가 필요. value object는 여러 컴파일 단위를 넘어서도, 분석 없이도 가능
- JDK 26: if/else merge를 통한 스칼라화 부분 지원. 진행 중인 generalized scalar replacement는 loop merge까지 지원해 일반 객체로도 같은 효과를 목표
- 그래도 value class는 프로그래밍 모델상 이점과 함께 최적화를 "보장"함. 자동 최적화는 코드 변경에 따라 조용히 사라질 수 있음(Vector API와 자동 벡터화의 관계와 유사)

### 배포 모델: Leyden과 컴파일 오버헤드 감소 [41:11]
- 기존 JVM 최적화는 장기 실행(startup → warm-up → steady state) 모델 기준. 마이크로서비스, 수평 확장, CLI 도구 등은 빠른 시작과 warm-up이 중요
- Project Leyden: warm-up 활동을 학습 실행(training run)으로 앞당김. 프로파일 이전은 이미 통합, 컴파일 코드 AOT는 진행 중
- JDK 26은 G1과의 상호작용을 가볍게 해 C2 컴파일 시간 5~15% 단축, 생성 코드 크기 5~10% 감소(대형 앱에선 수 GB에 이르는 네이티브 메모리 절감)

### Q&A: Stream API와 JIT [46:23]
- 합계·최댓값에 Stream을 써도 JIT은 여러 메서드를 함께 컴파일하므로 대부분 추상화 오버헤드를 제거. escape analysis와 스칼라화로 Stream 관련 최적화를 계속 개선 중

## 인상적인 포인트
- JDK 21에서는 단순 합계 reduction이 dot product보다 느렸던 역전 현상이 JDK 26 비용 모델 개선으로 해소되어 약 4배 빨라짐
- Netflix가 subtype check 캐시를 끄는 것만으로 3.5배 향상을 얻었던 병목을 해시 테이블 기반 구조로 해결
- "We are doing more optimizations than ever... at lower cost" — 더 많은 최적화를 하면서도 컴파일 시간과 코드 크기는 줄었음
- 인트린식은 컴파일러 엔지니어에게 "a sense of defeat"이지만 실용적으로 받아들인다는 솔직한 발언

## 실무 적용 포인트
- 코드 변경 없이 JDK 업그레이드만으로 JIT 개선(특히 ARM64에서 5~20%)을 얻을 수 있으니 JDK 26 이상으로의 업그레이드를 검토한다
- 데이터 병렬 루프는 자동 벡터화가 잘 되는 단순한 형태로 유지하고, 확실한 SIMD 성능이 필요하면 Vector API를 시험해 피드백한다
- 식별성이 필요 없는 작은 데이터 타입은 Valhalla value class 후보로 정리해 두면, 정식 도입 시 스칼라화를 보장받을 수 있다
- 많은 스레드에서 instanceof나 virtual call이 몰리는 서비스라면 JDK 21 대비 26의 확장성 개선 효과를 측정해 본다
