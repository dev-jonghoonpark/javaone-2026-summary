---
index: 4
id: fJP3s1A5jGY
title: "Evolving the Java Language: An Inside Perspective"
title_ko: "Java 언어의 진화: 내부자의 시선"
speakers: ["Brian Goetz (Oracle)"]
type: keynote
category: language
tags: ["Language Design", "Compatibility", "Lambdas", "Pattern Matching", "Records", "Virtual Threads"]
tldr: "Java 언어 아키텍트 Brian Goetz가 아이디어가 아니라 문제 이해에서 출발해야 하는 이유와, 호환성·복잡도 예산·생태계를 고려해 기존 개념을 재활용하는 방식으로 Java가 진화해 온 과정을 설명한 키노트."
---

## 한눈에 보기
Brian Goetz는 "이 코드 대신 저 코드를 쓰고 싶다"에서 시작하는 기능 제안이 왜 좋은 언어 설계 방법이 아닌지를 '구슬 미로(marble maze)' 비유로 풀어낸다. 아이디어는 희소 자원이 아니며 일의 0%에 가깝고, 진짜 가치는 문제를 공유된 이해로 정리하고 syntax·명세·바이트코드 번역이라는 '그림자'를 반복적으로 다듬는 데 있다고 말한다. 과거 결정(호환성), 미래 결정, 생태계 인센티브, 복잡도 예산이 모두 제약으로 작용한다. 결론적으로 Java의 가장 강력한 수법은 새 개념을 추가하기보다 이미 언어에 있는 개념을 최대한 재활용하는 것이며, 언어 진화는 "모든 Java 프로그램"을 대상으로 판단하는 활동이라고 정리한다.

## 주요 내용
### Java의 가치와 테세우스의 배 [00:05]
- 언어 아키텍트의 일은 5~10년 뒤 Java 프로그래밍의 모습을 그리고 그 경로를 정하는 것
- 새 기능은 처음부터 언어에 있던 것처럼 느껴져야 함: "새 Java는 옛 Java보다 나아야 하지만 같은 Java여야 한다"
- 1990년대 후반 C 단일 문화 속에서 Java가 대안으로 등장. 당시 Graham Hamilton은 기능을 무분별하게 넣는 것을 경계했고, Goetz는 기능 과적재로 무너진 Perl(Perl 6 실패, Ruby/Python에 자리를 내줌)을 반면교사로 든다

### 기능 아이디어가 빠지는 구멍들 [04:24]
- 모든 기능의 기원은 "이 코드를 쓰고 싶다" — 단일 데이터 포인트로부터의 외삽이고, 해법을 먼저 전제한다는 점이 문제
- 나쁜 아이디어 예: 지역 변수를 스코프에서 없애는 `undeclare` 문
- 비호환 예: 메서드 파라미터를 기본 final로. 우회책으로 lambda 파라미터나 pattern binding 변수만 기본 final로 하는 방안도 검토했으나, 규칙이 문맥마다 달라져 "언어 역사학자가 되어야 하는" 상황과 inner class→lambda 리팩터링 마찰을 낳아 포기
- 이를 "과거의 실수와 흥정하기(bargaining with the mistakes of the past)"라 부름: 국소적으로는 낫지만 전역적으로는 나빠짐
- 다른 언어(Kotlin, Scala, Python)의 기능을 그대로 가져오는 것도 지름길이 아님. 기능은 그 언어의 가치(예: Python의 동적 타이핑) 안에서 존재하므로 Java에 맞게 재해석해야 함

### 아이디어는 희소 자원이 아니다 [12:43]
- 아이디어는 작업의 첫 0%, 검증과 해석에 수백 시간이 듦. Edison의 "1% 영감, 99% 땀", Steve Jobs의 "great idea의 병" 영상 인용
- 첫 아이디어의 가치는 두 번째 아이디어로 이끄는 데 있음. 공개한 설계 문서가 몇 주 만에 완전히 바뀌는 이유
- "문제 말고 해법을 가져와라"는 거꾸로다. 해법만으로는 어떤 문제를 푸는지, 비용과 부작용은 무엇인지 알 수 없음. 문제에 대한 공유된 이해가 있어야 해법 공간을 함께 평가할 수 있음

### 개념과 그림자: syntax, 명세, 번역 [20:00]
- 언어 기능은 형체가 불분명한 덩어리이고, syntax·JLS 명세·컴파일러 동작은 그 '그림자'. 개념과 그림자를 상호 반복적으로 다듬음
- "아마추어는 syntax를 논한다": syntax 논쟁은 주관적이고 가장 익숙하지 않은 시점에 벌어짐. method reference의 `::`를 보고 "C++ 같다"던 반응은 5분 사용 후 사라짐
- 명세 작성은 "글쓰기 문제는 없고 생각의 문제만 있다"는 원칙대로 기능의 복잡도, overload selection·type inference와의 상호작용, 이론적 기반 여부를 드러냄
- 번역(바이트코드): Java 8 default method는 합성 메서드 생성, invokedynamic 등을 시도하다 결국 invokevirtual 디스패치에 통합. records와 sealed classes는 새 class file attribute 필요. 익명/inner class의 불안정한 이름(`Foo$1`)이 리플렉션·직렬화에 미치는 영향 같은 symbolic stability도 lambda 설계 때 많은 시간을 들인 문제

### 제약: 사용자 인식, 과거와 미래의 결정 [33:23]
- 사용자 인식: 새 개념을 얼마나 요구할 수 있나. pattern binding 변수의 스코프는 기존 definite assignment 규칙과 동일해 직관적으로 이해됨
- 과거 결정: "그 코드는 이미 다른 의미가 있다". 기존 코드를 깨면 투자와 신뢰를 훼손함. 기능 간 겹침은 혼란과 스타일 전쟁의 씨앗
- 미래 결정: Java 7 Project Coin의 collection literal 제안은 남은 구분자 문자를 대부분 소진하고 List/Set/Map에만 국한되어, 채택했다면 Java 8 lambda 문법을 제약했을 것이라 거절

### 생태계, 인센티브, 복잡도 예산 [39:29]
- 라이브러리 생태계를 "옛 방식 vs 새 방식"으로 갈라놓아선 안 됨. Java 8에서 구조적 function type 대신 단일 메서드 인터페이스(Runnable, Comparator)를 택한 이유는 번역 난점과 기존 생태계 보존
- 기능이 가능하게 하는 좋은 코드뿐 아니라 나쁜 코드까지 고려. string interpolation은 편하지만 injection 공격을 늘려 Java를 덜 안전하게 만들 것
- 개념 변화 예산과 복잡도 예산: 한 번에, 그리고 전체적으로 추가할 수 있는 복잡도에는 한계가 있음

### 가장 좋은 수법: 기존 개념 재활용 [44:51]
- function type 대신 functional interface, 구조적 tuple 대신 nominal tuple로서의 records, union type 대신 final의 일반화로서의 sealed classes, 새 구문 대신 instanceof/switch에 패턴 지원, fibers 대신 "그냥 thread"인 virtual threads
- 큰 기능은 가장 작고 바로 유용한 하위 기능부터: pattern matching을 instanceof의 type pattern으로 시작해 flow-based scoping 개념을 먼저 정착시킴. 나머지 패턴 기능은 동시에 설계하되 점진적으로 제공
- 언어 설계는 프로그래밍과 다른 활동. 존재했거나 존재할 모든 Java 프로그램을 기준으로 판단함

## 인상적인 포인트
- "Ideas are not the scarce resource" — 아이디어는 희소하지 않고 가치는 실제 작업에 있음
- "There are no writing problems. There are only thinking problems." — 대학 시절 교수의 말을 인용하며 명세 작성이 이해의 척도라고 강조
- method reference의 `::`에 대한 "C++ 같다"는 반응이 사용 5분 만에 사라졌다는 일화로 syntax 첫인상의 허상을 보여줌
- string interpolation을 넣지 않은 이유를 "국소적으로 편하지만 전역적으로 더 나쁜(injection 증가)" 결정의 예로 듦

## 실무 적용 포인트
- 기능이나 API 변경을 제안할 때 해법보다 문제 정의부터 공유하고 비용, 부작용, 대안을 함께 검토한다
- 라이브러리·API 설계에서도 새 개념을 만들기 전에 기존 개념(인터페이스, 규칙)을 확장할 수 있는지 먼저 따진다
- 국소적 개선이 규칙의 일관성을 해치는지("과거의 실수와 흥정") 점검하고, 일관된 단순한 규칙을 우선한다
- 설계를 글(명세)로 써 보며 상호작용과 복잡도를 드러내고, 직렬화나 바이너리 호환성 같은 번역 측면을 미리 설계에 포함한다
