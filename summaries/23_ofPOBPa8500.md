---
index: 23
id: ofPOBPa8500
title: "JIT Compiler From the Ground Up [AtA] Inside Java Podcast 64"
title_ko: "기초부터 살펴보는 JIT 컴파일러 [Ask the Architects] Inside Java Podcast 64"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Roberto Castañeda Lozano (Oracle, 컴파일러 엔지니어)"]
type: podcast
category: runtime
tags: ["JIT", "C1", "C2", "Tiered Compilation", "Deoptimization", "Inlining", "Escape Analysis", "Value Types"]
tldr: "HotSpot의 C1/C2 tiered compilation부터 speculation·trap·deoptimization, inlining, constant folding, escape analysis와 scalar replacement, value type의 영향까지 JIT 용어를 하나씩 풀어 설명한 대담."
---

## 한눈에 보기
Nicolai Parlog가 Oracle Java Platform Group의 JIT 컴파일러 엔지니어 Roberto Castañeda Lozano에게 JIT 관련 용어를 기초부터 묻는 Inside Java Podcast 에피소드다. 인터프리터와 JIT의 차이, C1과 C2가 공존하는 tiered compilation, 프로파일 기반 speculation과 trap, 인터프리터로 되돌아가는 deoptimization이 어떻게 맞물리는지 설명한다. 이어 hoisting/sinking, 휴리스틱과 매직 상수, inlining의 트레이드오프, constant folding, escape analysis와 scalar replacement를 다루고, Valhalla value object가 escape analysis를 사실상 불필요하게 만든다는 점을 짚는다. 마지막으로 하드웨어 벤더 기여, intrinsic, fuzzing 기반 테스트, 논문을 읽는 팀 문화를 소개하며 JIT 작업은 끝나지 않는 과정이라고 결론짓는다.

## 주요 내용
### 큰 그림: 인터프리터와 JIT [00:49]
- Java 소스는 AOT로 바이트코드가 되고, JVM은 바이트코드를 하나씩 해석(interpretation)하거나 큰 묶음을 분석해 기계어로 JIT 컴파일
- 인터프리터는 즉시 실행되지만 매우 느림. JIT은 GCC/LLVM 수준으로 최적화된 코드 생성
- 인터프리터는 동시에 profiler: 바이트코드와 루프 실행 빈도를 기록해 컴파일할 가치가 있는 "hot spot"을 선별. 80/20 법칙에 따라 투자 대비 효과가 큰 곳만 컴파일

### Tiered compilation: C1과 C2 [04:56]
- C1은 가벼운 컴파일러로 인터프리터보다 약 한 자릿수(10배) 빠른 코드 생성. 컴파일러에도 80/20 법칙이 적용되어 20%의 최적화로 80% 성능 확보
- C2는 C1보다 컴파일 시간이 한 자릿수 배수(2~10배 사이) 더 걸리지만 최고 성능을 노림. C1 코드 대비 10%에서 2배 정도 빠를 수 있음(애플리케이션에 따라 크게 다름)
- getter/setter처럼 C2로 얻을 게 없는 메서드는 C1에 맡김
- 핵심: C1 코드도 프로파일링 계측을 유지하므로 프로파일 수집이 훨씬 빨라지고, 상세 프로파일을 C2에 넘김. 워밍업 시간의 상당 부분은 무엇을 C2로 컴파일할지 파악하는 데 쓰임

### Speculation, trap, deoptimization [10:11]
- C2는 프로파일을 근거로 "한 번도 안 탄 else 분기는 앞으로도 안 탄다" 같은 bet을 걸고 해당 분기만 컴파일, 나머지 자리에 trap(가정 검증 체크)을 둠
- trap도 체크지만 더 빠른 이유: 여러 추측 지점의 체크를 합칠 수 있고, 루프 밖으로 hoist할 수 있으며, 단순해진 코드가 unrolling·vectorization 등 후속 최적화를 열어 줌
- 가정이 깨지면 deoptimization: 컴파일 코드에 JVM state(스택, 로컬 등)와의 동기화 지점을 심어 두고, trap에 걸리면 인터프리터 상태를 재구성해 이어서 실행. 디버깅뿐 아니라 정확성에 필수
- deoptimization은 느리지만 예외처럼 드문 사건이라는 전제에서 감수

### Hoisting/sinking과 휴리스틱 [16:42]
- hoisting: loop-invariant 계산을 루프 앞으로 이동. sinking: 반대로 늦게 실행
- 최적 알고리즘이 NP-hard이거나 프로파일이 불완전해 휴리스틱(매직 상수 포함)에 의존
- 성능 모델을 세운 뒤 표준 벤치마크와 내부 애플리케이션으로 실험·튜닝. 복잡해진 프로세서가 내부에서 비슷한 일을 하며 JIT과 "반대 방향으로 싸우는" 경우도 있음

### Inlining과 코드 품질 유지 [20:56]
- 여러 메서드를 하나로 묶어 분석 범위를 넓히는 최적화. 작은 메서드와 추상화가 많은 Java에서 특히 중요
- 코드 중복을 유발하며, 과도한 inlining은 instruction cache를 넘쳐 성능이 갑자기 절벽처럼 떨어짐. 호출 빈도와 inline 후 크기를 예측해 일부 호출만 inline
- 휴리스틱은 프로세서 패밀리별 캐시 크기 등을 반영해 결과가 달라질 수 있음
- 수십 년 된 코드와 커뮤니티 전반의 기여로 복잡도가 높아, 하드웨어·라이브러리 변화에 맞춰 오래된 최적화를 주기적으로 재검토·정리
- 기능 회귀뿐 아니라 "다른 최적화를 깨뜨렸는지" 성능 회귀를 잡는 테스트 프레임워크와, 무작위 Java 프로그램을 JIT 결과와 인터프리터 결과로 비교하는 fuzzing 도입

### Constant folding [27:48]
- 항상 같은 값인 변수를 상수로 대체하고 전파해 분기 제거 등 후속 최적화를 여는 "big eight" 기본 최적화
- primitive뿐 아니라 객체 필드 로드에도 적용되어 load 제거로 메모리 대역폭 절약(프로세서와 메모리 속도 격차 때문에 점점 중요)
- Lazy Constant API(Java 26 프리뷰) 맥락에서 final 필드 체인을 신뢰하고 접는 문제 언급. 현재는 final 필드를 일반적으로 신뢰할 수 없지만 "곧" 가능해질 것이라는 기대

### Escape analysis, scalar replacement, value type [31:42]
- escape analysis는 분석, scalar replacement는 이를 이용한 변환. 객체를 필드별 로컬 변수로 분해해 힙 할당을 없애고 레지스터/스택에 둠
- 다른 스레드나 inline되지 않은 메서드가 객체에 접근할 수 있으면 "escape"로 보고 최적화 불가 → inlining 결정에 크게 좌우됨
- value object는 identity가 없고 불변이므로 escape analysis 없이 항상 scalarize 가능
- JEP 401 설계에서는 scalarization을 inlining과 분리해, inline되지 않은 메서드에 넘길 때도 필드 묶음으로 전달. inliner의 임의적 결정에 좌우되지 않음
- Valhalla는 모든 최적화를 첫날 제공하는 것이 아니라 여지를 열어 주는 것. 우선 가장 효과가 큰 scalarization부터 시작

### 외부 기여, intrinsic, 연구 문화 [38:45]
- Intel, AMD 같은 하드웨어 벤더는 ISA 명세에 없는 분기 예측기, 버퍼 크기, 병목 지식을 제공
- intrinsic: 공통 라이브러리 연산을 플랫폼별 어셈블리로 직접 작성. 자동 vectorization이 아직 전문가 수준에 못 미치는 경우나 암호화 전용 명령어 확장처럼 컴파일러가 패턴을 감지할 수 없는 경우에 사용. 컴파일러 엔지니어 입장에선 "약간의 패배"이지만 실용적 선택
- 컴파일러 분야는 연구 중심. GCC, LLVM을 포함해 모두 최신 연구를 따라잡는 중이며, 팀 내에서 대학 연구실처럼 논문을 읽고 발표

## 인상적인 포인트
- "The interpreter is also a profiler": 인터프리터가 곧 프로파일러이고, C1 코드도 계측을 유지해 C2에 더 나은 프로파일을 제공한다는 설명
- inlining은 할수록 좋아지다가 어느 순간 "cliff"를 만나 instruction cache 문제로 성능이 급락한다는 비유
- value object는 identity 부재와 불변성 덕분에 "escape analysis가 더 이상 필요 없다"는 발언
- 컴파일러 연구 수준에 대해 "우리는 아직 따라잡는 중이고, 이제 2000년대쯤"이라는 농담 섞인 평가

## 실무 적용 포인트
- 워밍업 구간 성능은 C1 프로파일링과 C2 컴파일 선별 과정의 결과이므로, 벤치마크는 충분히 워밍업한 뒤 측정한다
- 예외를 정상 흐름 제어에 쓰면 speculation이 깨져 deoptimization 비용이 발생할 수 있음을 고려한다
- 짧은 수명의 작은 객체는 escape하지 않도록(외부 저장·비inline 호출 전달 회피) 작성하면 scalar replacement 혜택을 받기 쉽다
- 숫자·좌표 같은 데이터 캐리어는 향후 value class로 전환할 수 있게 불변·identity 비의존적으로 설계해 둔다
