---
index: 58
id: b6cXuA84c9g
title: "Carrier Classes & Discussing Syntax [AtA] Inside Java Podcast 52"
title_ko: "Carrier Class와 문법 논쟁 [Ask the Architect] Inside Java Podcast 52"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Brian Goetz (Oracle, 게스트)"]
type: podcast
category: language
tags: ["Project Amber", "Carrier Classes", "Records", "Deconstruction", "Reconstruction", "JEP 468", "Pattern Matching", "Language Design"]
tldr: "Brian Goetz가 record의 장점을 일반 클래스로 넓히는 carrier class 제안이 첫 번째 메일에서 두 번째 메일로 어떻게 '분해 가능성 선언'으로 좁혀졌는지 설명하고, 문법 논쟁이 해로운 이유와 좋은 피드백을 주는 방법, 다음 Amber 기능인 enhanced local variable declarations를 소개한다."
---

## 한눈에 보기
JavaOne 스피커 디너 직전에 맥주를 곁들여 녹음한 Inside Java Podcast의 "Ask the Architect" 에피소드다. Nicolai Parlog가 Java 언어 아키텍트 Brian Goetz와 함께 Project Amber의 다음 단계인 carrier class를 이야기한다. record는 좁은 틀을 벗어나는 순간 boilerplate와 기능 상실이라는 절벽으로 떨어지는데, 이를 해결하려던 첫 제안은 지나치게 record에 가까워졌고 Lombok식 마법이라는 반성 끝에 두 번째 제안에서는 클래스 헤더의 component list를 "이 모양으로 분해 가능하다"는 API 선언으로만 정의한다. 이어 문법 논쟁이 왜 가치가 없는 것을 넘어 해로운지, 커뮤니티가 줄 수 있는 가장 가치 있는 피드백은 무엇인지 이야기하고, 다음으로 preview될 가능성이 높은 enhanced local variable declarations를 예고한다.

## 주요 내용
### Project Amber와 record의 한계 [00:42]
- Amber는 Valhalla나 generics처럼 독립 프로젝트를 둘 만큼 크지 않은 생산성 중심 언어 기능의 우산 프로젝트. text blocks, record, sealed, 패턴 매칭, on-ramp(간결한 main) 등을 담당
- 데이터 지향 프로그래밍의 첫 번째 큰 흐름(record, sealed types, 기본 패턴 매칭)은 완료되었다
- record는 Java의 nominal tuple. accessor, canonical constructor, equals/hashCode/toString, record pattern을 자동으로 제공하고, 앞으로 reconstruction과 이름 기반 생성도 가능하다
- 그러나 record의 틀을 한 발만 벗어나도 boilerplate 가득한 클래스로 굴러떨어진다. record에만 기능이 늘어날수록 절벽은 더 가팔라진다
- 지난 5~6년간 record의 기능을 개별적으로 분리해 다른 클래스에 줄 조건을 연구해 왔다. accessor 같은 "low value code"를 줄이려면 필드와 accessor가 같은 것이라는 명시적 연결이 필요하다

### Deconstructor 탐색에서 carrier class로 [07:25]
- 원래 구상은 constructor의 역인 deconstructor를 선언하는 방식. 수학적으로 우아했지만 constructor처럼 overloading 등 자유도를 주자 복잡해졌다
- 분해 가능한 클래스 예시를 모두 살펴보니 전부 하나의 canonical deconstructor만 있었다. 필요 없는 자유도에 비용을 치르고 있었던 것
- "클래스도 record 헤더 같은 상태 기술을 가질 수 있나?"라는 오래된 질문에는 6~7가지 해석이 있는데, 가장 자연스러운 의미는 "이 component들로 분해될 수 있다"는 것이었다. 그 이상을 의미하게 하면 record의 중력장에 끌려가 거의 record만큼 제약적인 것을 다시 만들게 된다

### 첫 번째 제안과 두 번째 제안 [13:31]
- 첫 제안: component list가 "이 모양으로 분해되고, 이 모양으로 생성되며, 이것이 상태의 완전한 canonical 기술"이라는 외부 계약을 강제. equals/hashCode/toString 도출이 가능하고, 필드에 modifier를 붙여 같은 이름의 component와 연결해 accessor와 compact constructor를 배선
- 한 달 만에 "함정에 빠졌다"고 깨달음: semantic 계약보다 boilerplate 감소에 치우친, 보이지 않는 마법이 많은 Lombok 영역이었다. 문서 단계에서 깨달아 다행이라는 평
- 두 번째 제안: 헤더의 component list는 오직 분해 가능성에 대한 API 선언. 인터페이스에도 적용 가능
- 같은 이름·타입·순서의 constructor가 있으면 별도 modifier 없이 canonical constructor로 간주(약간의 마법). 이것이 record가 아닌 클래스에도 reconstruction을 가능하게 하고, marshaling(직렬화 2.0)으로도 이어진다
- equals/hashCode, 필드-component 자동 매핑 등은 이후 별도 기능으로 단계적으로 다룬다. Amber는 큰 기능을 얇게 나눠 가장 가치 있는 것부터 낼 수 있다
- 두 절벽 중 치명적인 semantic 절벽(클래스는 분해·재구성 불가)을 먼저 메우고, boilerplate 절벽은 좋은 해법을 못 찾아도 "minorly sad" 수준이라는 판단

### Reconstruction(JEP 468)이 늦어진 이유 [20:47]
- record의 reconstruction(withers)은 JEP 468로 수년간 존재했지만, 클래스에도 같은 길이 있다는 확신이 생길 때까지 기다렸다
- 분해를 멤버 수준이 아닌 클래스 수준에서 다루기로 결정하면서 기반이 마련되었다
- 현재 amber-spec-experts에서 두 가지 개념적 접근을 논의 중: constructor 호출에 sugar를 얹는 방식, 그리고 `with` 블록 안에서 잠시 mutable인 것처럼 지역 변수를 바꾸고 닫는 중괄호에서 새 객체가 만들어지는 방식(영리하지만 다소 지나치게 영리할 수 있음)
- carrier class와 reconstruction을 함께 preview할지, 순서대로 할지는 미정

### 문법 논쟁이 해로운 이유 [27:22]
- 문법은 매우 중요하다. 개념을 떠올리게 하는 문법이 사용자의 mental model을 만든다. 하지만 문법 논쟁은 가치가 없는 것을 넘어 해롭다
- 세 가지 층위: 첫째, 의견 기반이라 수렴하지 않는다("Kotlin은 이렇게 한다"). 둘째, 개념을 이해하기 전에 너무 이르고 얕게 일어난다. 셋째, 가장 해로운 점으로 침입종처럼 모든 자원을 빨아들여 깊이 있는 피드백을 몰아낸다
- 그래서 Goetz 자신이 그 침입종의 "천적" 역할을 해야 하는데, 즐거운 일은 아니라고 토로

### 좋은 피드백을 주는 법 [34:19]
- 원하는 피드백은 "이 기능에 대해 내가 모르는 것을 알려 달라"
- preview 기능은 가능한 한 프로덕션에 가깝게 써 보고 경험을 보고할 것. preview도 품질 기준은 같지만 바뀔 수 있으니 다시 쓸 각오가 필요하다. 예: 반나절 동안 모든 스레드 풀을 structured concurrency로 바꿔 보고 맞지 않는 곳을 찾기
- structured concurrency의 최근 preview 변화는 대부분 문법적이었지만, 보기 좋은 코드가 아니라 올바르고 읽기 쉬운 코드를 유도하기 위한 것. 핵심은 예외, 부분 실패, timeout 처리이며 정책 메커니즘(현재 이름 Joiner)을 다듬어 checked exception 타입 검사도 가능해졌다
- 직접 써 볼 수 없는 초안 단계에서는 질문이 저평가된 피드백이다. "이 문제에 이 기능을 어떻게 적용하나?"라는 질문이 설계자가 생각하지 못한 상황을 드러낸다
- JEP를 읽고 써 보지도 않은 채 드라이브바이 피드백을 남기는 일을 절반만 참아도 큰 도움이 된다

### 다음 Amber 기능: Enhanced Local Variable Declarations [42:06]
- String templates는 아이디어가 아직 수렴 중이며 작업은 계속되고 있다
- 다음으로 preview될 가능성이 높은 JEP는 enhanced local variable declarations(imperative pattern matching)
- 현재 패턴 매칭은 `if instanceof`나 `switch` 같은 조건 문맥에서만 가능해, 반드시 매칭되는 record 분해에도 쓸모없는 else 분기가 필요하고 읽는 사람이 실패 가능성을 오해할 수 있다
- 14가지 문법을 검토하고 4~5가지를 프로토타이핑한 끝에, `int x = 7`의 왼쪽을 지역 변수 선언으로 보든 type pattern으로 보든 의미가 같다는 점을 이용해 왼쪽에 exhaustive 패턴을 허용하는 방식을 택했다
- 예: `Point(var x, var y) = circle.getCenter();`. 기존 지역 변수 선언의 일반화. 시기는 "coming soon"

## 인상적인 포인트
- "Your first idea always sucks. Your second idea also sucks" - 다섯 번째, 여섯 번째 아이디어도 공개하면 아직 아니라는 것을 깨닫는 반복적이고 겸손한 설계 과정
- 문법 논쟁을 "invasive species"에 비유하며, 깊이 있는 피드백을 몰아내는 것이 가장 큰 해악이라고 설명
- deconstructor overloading 같은 자유도가 실제 예시에서 전혀 필요 없었다는 발견이 설계 방향을 바꿨다는 점
- carrier class의 핵심을 boilerplate 감소가 아니라 semantic 계약(분해 가능성)으로 정의한 점

## 실무 적용 포인트
- preview 기능(예: structured concurrency)은 반나절이라도 실제 코드베이스에 적용해 보고, 맞지 않는 사례를 메일링 리스트에 경험담으로 보고한다
- 초안 단계의 제안에는 문법 선호 대신 "내 문제에 이 기능을 어떻게 적용하나?"라는 구체적 질문으로 피드백한다
- record로 시작한 타입이 제약에 걸리는 상황을 겪고 있다면, carrier class와 reconstruction(JEP 468) 논의를 amber-spec-experts에서 지켜본다
- 반드시 매칭되는 record 분해에 `if instanceof`를 쓰고 있는 코드는 향후 enhanced local variable declarations로 단순화할 후보로 기억해 둔다
