---
index: 58
id: b6cXuA84c9g
title: "Carrier Classes & Discussing Syntax [AtA] Inside Java Podcast 52"
title_ko: "Carrier Class와 문법 논쟁 [Ask the Architect] Inside Java Podcast 52"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Brian Goetz (Oracle, 게스트)"]
type: podcast
category: language
tags: ["Project Amber", "Carrier Classes", "Records", "Deconstruction", "Reconstruction", "JEP 468", "Pattern Matching", "Language Design"]
tldr: "Brian Goetz가 record의 장점을 일반 클래스로 넓히는 carrier class 제안이 첫 번째 메일에서 두 번째 메일로 넘어가며 '분해 가능성 선언'으로 좁혀진 과정을 설명한다. 문법 논쟁이 왜 해로운지, 좋은 피드백은 어떻게 주는지도 다루고, 다음 Amber 기능으로 enhanced local variable declarations를 예고한다."
---

## 개요

Inside Java Podcast의 "Ask the Architect" 에피소드다. JavaOne 2026 연사 만찬 직전, 진행자 Nicolai Parlog가 Oracle Java Platform Group의 Java Language Architect Brian Goetz와 Redwood City의 한 펍(화면에 "DRAKES" 간판이 보인다)에서 맥주를 마시며 이야기를 나눴다. 발표 슬라이드 없이 두 사람의 대화만 담긴 영상이다.

![맥주를 앞에 두고 대화하는 Nicolai Parlog와 Brian Goetz](../slides/58_b6cXuA84c9g/01m55s.jpg)

주제는 크게 세 가지다. 첫째, Brian이 2026년 1월과 2월에 amber-spec-experts 메일링 리스트에 보낸 carrier class 관련 메일 두 통의 내용과, 첫 번째 안에서 두 번째 안으로 생각이 어떻게 바뀌었는지. 둘째, Brian이 문법(syntax) 논쟁을 왜 그렇게 싫어하는지, 대신 어떤 피드백을 원하는지. 셋째, Project Amber의 다음 언어 기능으로 유력한 enhanced local variable declarations(imperative pattern matching)의 예고다. Nicolai는 carrier class를 처음 접한다면 Inside Java Podcast 47회나 Inside Java Newscast 105회를 먼저 보라고 권했다.

결론부터 말하면 이렇다. carrier class의 클래스 헤더에 붙는 component list는 "이 클래스는 이 구성요소들로 분해될 수 있다"는 API 선언 하나만 뜻하도록 좁혀졌다. equals/hashCode 자동 생성이나 필드 매핑 같은 나머지 편의 기능은 이후 더 작은 기능으로 하나씩 해결한다는 방향이다.

## Project Amber 돌아보기 [00:42]

Project Amber는 생산성 중심 언어 기능을 모아 둔 우산 프로젝트다. generics나 Valhalla처럼 독립 프로젝트가 될 만큼 크지 않은 기능은 대부분 여기에 들어간다. 기능끼리 꼭 연관될 필요도 없다. Brian은 "언어를 더 쾌적하게 쓰게 만드는 잡동사니 주머니(grab bag)"라고 표현했다. 지금까지 나온 성과는 이렇다.

- text blocks
- 데이터 지향 프로그래밍(DOP) 흐름: records, sealed types, pattern matching, 그리고 "더 많은 pattern matching, 그보다 더 많은 pattern matching"
- "Paving the on-ramp" 작업: 간결한 클래스 선언 등 입문자를 위한 기능

records, sealed types, 어느 정도의 pattern matching으로 이뤄진 데이터 지향 프로그래밍의 첫 번째 큰 흐름은 끝났다고 Brian은 말한다. 하지만 할 일은 아직 남아 있고, carrier class가 그 다음 단계다.

## Records는 근사치였다 [02:45]

Records는 Java 16에서 정식 기능이 됐다. Nicolai가 "벌써 5년"이라고 하자 Brian도 오래전 일이라며 웃었다. Brian에 따르면 팀은 처음부터 record가 사람들이 원하는 것의 근사치라는 걸 알고 있었다. 데이터 단위를 간결하게 표현하고 싶다는 수요가 있었고, record는 간결함과 의미론을 함께 묶은 좋은 타협이었다.

- 생성자에서 불변식(invariant)을 강제할 수 있다
- equals, hashCode, toString의 좋은 기본 구현을 받고, 필요하면 재정의할 수 있다
- pattern matching이 들어오자 추가 코드 없이 record pattern을 자동으로 얻었다. Nicolai가 "행복한 우연이었나?"라고 묻자 Brian은 "그렇게 되는 게 재밌지"라고 받았다.

그런데 Brian은 record가 일종의 "더러운 트릭"이라고 했다. record라는 좁은 상자에 맞으면 여러 기능 묶음을 한꺼번에 받지만, 한 발짝만 밖으로 나가도 언덕을 굴러떨어져 boilerplate 가득한 클래스를 다시 써야 한다. record는 원래 따로따로 제공하고 싶었던 여러 기능을 뭉쳐 놓은 "입문용 보너스 콤보 팩"이었다.

Nicolai는 record가 단순한 기능 묶음이 아니라 의미적으로 응집된 단위라서 그 묶음을 받을 자격이 있다고 덧붙였다. Brian도 동의했다. record는 Java식 tuple, 즉 nominal tuple이고 가치 있는 역할을 한다. record 설계가 실수였다는 게 아니라 이야기가 아직 끝나지 않았다는 뜻이다. 남은 과제는 record가 받는 혜택을 record의 제약에 맞지 않는 다른 클래스에도 나눠 주는 것이다. 그러려면 pattern matching, equals/hashCode 명세, 필드와 accessor의 매핑 같은 기능을 하나씩 분리해야 한다.

### record가 주는 것들 [05:13]

두 사람이 정리한 record의 혜택은 다음과 같다.

| 시기 | 혜택 |
|---|---|
| 처음부터 | 상태 기술(header) 선언, accessor 자동 생성, canonical constructor, equals/hashCode/toString 구현 |
| pattern matching 도입 후 | record pattern(분해) |
| 내부 표현 | 외부 형태와 일치하는 private 필드 |
| 앞으로 예정 | reconstruction(일명 withers), 이름으로 인자를 지정하는 nominal construction 가능성 |

record가 받는 혜택이 늘어날수록 다른 클래스들도 "나도 그거 원해"라고 하게 된다. Nicolai는 이를 절벽이 가팔라지는 것에 비유했다. record로 쓰던 타입에 새 요구사항이 생겨 더 이상 record일 수 없게 되면, record 전용 기능이 많을수록 떨어지는 절벽도 높아진다.

그래서 팀은 지난 5~6년 동안 이 기능들을 어떻게 쪼갤지, 어떤 조건에서 다른 클래스에 개별적으로 줄 수 있을지 고민했다. 동시에 boilerplate도 신경 썼다. record는 순수하게 간결함만을 위한 기능이 아니고 간결함은 의미론에서 자연스럽게 따라온 결과다. 그래도 사람들이 accessor 같은 "low value code", 즉 공식처럼 뻔한 코드를 계속 쓰게 하고 싶지는 않다. accessor를 자동으로 만들려면 "이 필드에 저장된 값과 이 accessor가 돌려주는 값은 우연히 이름이 같은 게 아니라 실제로 같은 것"이라는 연결 정보가 필요하다.

## 첫 번째 carrier class 제안 [07:25]

팀은 record의 혜택을 많은 클래스로 확장하는 방법으로 일종의 허수아비(straw man) 안을 내놨다. 이름은 carrier class 또는 component class인데 아직 정하는 중이다. Brian은 오래 고민한 끝에 꽤 합리적인 타협이라고 생각해서 메모를 공개했고, 사람들도 반겼다. 그런데 한 달쯤 지나 "아, 우리가 함정에 빠졌구나" 하고 깨달았다.

Nicolai는 이걸 "햇빛이 최고의 소독제"라고 표현했다. 확신하던 것도 자기 입으로 말해 보면 "사실 좀 바보 같은데" 싶을 때가 있다. Brian은 preview JEP로 내놨다가 철회하는 것보다 종이 위의 아이디어 단계에서 깨달은 게 다행이라고 했다.

### 원래 예상하던 방향: 명시적 deconstructor [08:20]

Nicolai는 원래 다른 그림을 예상했다고 했다. 분해 가능하고 싶은 클래스가 생성자처럼 생긴 deconstructor를 선언하고, 그게 같은 형태의 생성자와 대칭을 이루는 식이다. 대부분의 클래스, 예를 들어 행동 중심의 서비스 클래스는 분해될 필요가 없으니 "거의 record인" 클래스만 이걸 쓰면 된다고 생각했다. 그런데 carrier class 제안은 전혀 다른 길로 갔다. record처럼 명시적 deconstructor를 선언할 필요 자체를 없앴다.

Brian은 record 이후 몇 년 동안 실제로 그 방향을 탐색했다고 설명했다. 생성자의 역연산인 anti-constructor, 즉 deconstructor를 선언하는 방식이다. 수학적인 우아함은 있었지만 코드로 표현해 보니 기대만큼 만족스럽지 않았다. 생성자와의 대칭이라는 렌즈로 보면 "생성자를 overload할 수 있으니 deconstructor도 overload할 수 있어야 한다"는 식으로 생성자의 모든 자유도를 deconstructor에도 주게 된다. 그러면 설계가 상당히 복잡해진다. 설계를 마친 뒤 "이 언어로 정말 프로그래밍하고 싶은가?"라고 물었을 때 확신이 서지 않았다.

그래서 가정을 다시 점검했다. 그중 하나가 deconstructor overloading이었다. 분해 가능해야 할 클래스 예시를 목록으로 잔뜩 모아 봤는데, 하나도 빠짐없이 canonical deconstructor가 하나뿐이었다. 쓸모없는 자유도에 비용을 치르고 있었던 셈이다.

### "클래스도 저 헤더를 가질 수 있나?" [11:25]

이 가정들을 풀어 놓고 보니 처음으로 돌아왔다. 사람들이 record 헤더의 상태 기술을 보면 가장 먼저 "클래스도 저걸 가질 수 있나요?"라고 묻는다. Brian은 그때마다 "그게 무슨 뜻이어야 하나요?"라고 되묻는다. 해석은 예닐곱 가지나 된다(Nicolai는 그 해석들이 메일에 나와 있다고 짚었다). 팀이 내린 결론은 Brian 자신도 놀랄 만한 것이었다. 가장 자연스러운 의미는 "나는 이 구성요소(또는 property)들로 분해될 수 있다" 하나라는 것이다. "그 형태로 생성도 할 수 있다"처럼 무언가를 더 얹으려 하는 순간 record의 중력장에 끌려 들어가 record만큼이나 제약이 많은 무언가를 다시 발명하게 된다.

Nicolai는 명시적 deconstructor 모델의 한계도 짚었다. deconstructor만 선언하면 record가 주는 혜택은 거의 받지 못한다. 얻는 건 "분해 가능하다"는 사실과 accessor에 대한 API 요구사항 정도다. 그 accessor도 컴파일러가 대신 만들어 줄 수 있는 게 아니라 직접 구현해야 한다. 분해는 마법 없이 메서드를 거쳐 이뤄져야 하기 때문이다. equals/hashCode, backing field, nominal construction 같은 건 거기서 자연스럽게 나오지 않는다.

### 첫 번째 제안의 내용: 강한 외부 계약 [13:31]

첫 번째 제안은 클래스 헤더에 component list를 두고, 그것이 강한 외부 계약을 강제했다.

- 나는 이 형태로 분해될 수 있다
- 나는 이 형태로 생성될 수 있다
- 이 형태가 내 상태에 대한 완전하고 canonical한 nominal 기술이다

여기까지 오면 다시 record의 중력장 안이다. 이 계약에서 equals, hashCode, toString을 끌어낼 수 있다고 주장할 수 있게 된다. 내부 표현은 따로 가져와야 했는데, 외부 API와 표현을 조금 다르게 가져가고 싶을 때도 있지만 대부분의 필드는 같다. 그래서 필드에 붙이는 modifier가 있었다. "X라는 이 필드는 X라는 component와 같은 것"이라고 표시하면 accessor와 compact constructor 일부를 자동으로 연결해 주는 방식이다.

Brian은 바로 여기서 Lombok 영역으로 너무 들어갔다고 느꼈다. 헤더에 마법이 지나치게 많아 의미론을 깊이 이해하지 않으면 무슨 일이 일어나는지 보이지 않는다. 의미적 계약보다 boilerplate 줄이기에 초점이 너무 쏠렸다는 것이다.

## 두 번째 제안: 분해 가능성만 선언한다 [15:36]

Brian은 5년을 기다려 첫 번째 제안을 냈는데 곧바로 다시 생각하게 됐다며 웃었다. Nicolai는 "5년이라지만 관찰된 증거로는 두 번째 제안도 첫 번째만큼 걸린 것 같다"며 농담을 받았다. 실제로 메일은 1월과 2월에 연달아 나왔다.

Brian은 이 과정이 본질적으로 반복적이라고 했다. 아무리 오래 해도 늘 놀라는 점이 있다. 첫 번째 아이디어는 늘 별로고, 두 번째도 별로다. 다섯 번째나 여섯 번째쯤 되면 "꽤 괜찮은데" 싶어진다. 처음에 비하면 훨씬 나아졌으니 다 왔다고 착각하기 쉽지만, 공개해 보면 아직 아니라는 걸 깨닫는다. 앞으로 몇 번을 더 돌아야 할지는 모른다. 한 번일 수도, 다섯 번일 수도 있다. 겸손해지는 과정이라는 것이다.

두 번째 제안이 도달한 지점은 이렇다. 클래스나 interface가 그런 헤더를 갖는 건 자기 API에 대한 선언, 즉 어떻게 분해될 수 있는지에 대한 선언이다. 첫 번째 제안에 담겨 있던 다른 것들은 나중에 더 표적화된 기능으로 다시 다룬다.

### canonical constructor 인식과 reconstruction [17:42]

Nicolai가 짚은 대로 record의 reconstruction(예전 이름은 withers), 즉 객체를 분해해 값 한두 개를 바꾸고 새 인스턴스를 조립하는 기능에는 대칭적인 분해와 생성이 필요하다.

두 번째 제안에서는 component list가 "나는 이것들로 분해될 수 있다"만 뜻한다. 대신 클래스에 component와 이름, 타입, 순서가 모두 같은 생성자가 있으면 언어가 그것을 canonical constructor로 인정한다. 생성자에 canonical임을 표시하는 modifier가 꼭 필요하지는 않다. Brian은 이게 조금 건방지고 약간 마법 같다고 인정했다. 그래도 그 형태가 이 클래스에 특별하다는 건 분명하니, 같은 형태의 생성자가 보이면 canonical constructor로 보겠다는 것이다. 이렇게 해서 record가 아닌 클래스에서도 reconstruction이 가능해진다.

같은 원리로 marshaling도 열린다. Nicolai는 "serialization 2.0"이라고 불렀다. 잘 정의된 프로토콜로 객체를 분해하고 다시 조립할 수 있다면, 그 사이가 Java 코드일 필요는 없다. JSON으로 직렬화해 네트워크로 보낸 뒤 반대편에서 재구성할 수 있다.

### 나중으로 미룬 것들 [19:45]

두 번째 제안에서 빠진 것들은 다음과 같다.

- equals, hashCode 자동 생성
- 필드와 component의 매핑. 어떤 필드가 어떤 component에 대응하는지 알아낼 수 있다면 accessor와 compact constructor의 boilerplate 일부를 줄여 줄 수 있다

Brian은 Amber 방식의 장점으로 이것들을 단계별로 처리할 수 있다는 점을 들었다. generics나 lambda를 하던 시절이었다면 pattern matching 관련 JEP 대여섯 개를 한 번의 큰 릴리스에 몰아넣었겠지만, 이제는 가장 가치 있는 것부터 하나씩 할 수 있다. 가장 가치 있는 건 클래스뿐 아니라 interface까지 포함한 deconstruction이다.

### 두 개의 절벽 [20:47]

Nicolai는 record에서 class로 떨어지는 절벽이 사실 두 개가 겹쳐 있다고 정리했다.

1. **boilerplate 절벽**: 이제 accessor, equals, hashCode 등을 직접 써야 한다
2. **의미론 절벽**: record로는 되던 일이 class로는 안 된다. 문제는 리팩터링한 타입 안에서 끝나지 않고 그 타입을 pattern matching하는 모든 곳으로 퍼진다

두 번째 제안은 두 번째 절벽을 없앤다. class로 옮겨도 deconstruction과 reconstruction은 계속 쓸 수 있다. boilerplate 절벽은 남지만 나중에 다룰 수 있다.

## JEP 468 reconstruction이 오래 기다린 이유 [21:50]

Brian은 Nicolai가 "언제 reconstruction이 나오느냐"고 물을 줄 알았다고 했다. Nicolai는 "모욕적이다, 어차피 대답 안 해 줄 걸 아니 그런 질문은 안 한다"고 받았다. reconstruction은 record를 만들 때부터 가능하다는 걸 알았고, 몇 년 전부터 JEP도 있었다(Nicolai가 JEP 468이라고 짚었다). 사람들은 좋은 기능인데 왜 기다리느냐고 끈기 있게 물어 왔다.

오래 기다린 이유는 팀이 게으르거나 기능을 싫어하거나 기능에 의문이 있어서가 아니었다. record에 deconstruction과 reconstruction을 넣을 때, 클래스에도 같은 길이 열린다는 확신이 필요했다. 클래스에서 명시적 deconstructor를 탐색하던 동안에는 그 확신이 없었다. deconstruction을 멤버 수준이 아니라 클래스 수준에서 다루기로 결정한 뒤에야 견고한 기반이 생겼고, 그 덕에 record의 reconstruction도 진행할 수 있게 됐다.

### reconstruction 문법을 둘러싼 두 가지 개념 [22:54]

현재 amber-spec-experts에서는 예상대로 문법 논의가 진행 중이다. Brian은 두 안이 단순한 문법 차이가 아니라 서로 다른 개념적 접근이라고 설명했다.

1. **생성자 호출 중심**: reconstruction의 핵심은 결국 construction이라는 점을 강조해 생성자 호출 주변에 설탕을 얹은 형태다. 생성자 호출에 부가 요소가 붙은 것처럼 보인다.
2. **잠깐 mutable인 척하기(with 방식)**: record 뒤에 `with`를 쓰고 블록 안에서 component에 대응하는 지역 변수들을 바꾸면, 닫는 중괄호에서 새 객체로 "굳어지며" 재구성이 암묵적으로 일어난다. Brian은 영리하고 멋지지만 어쩌면 너무 영리할 수도 있다고 평했다.

두 접근의 장단점을 논의하는 중이고, Brian은 이제 "고함만 남았다(all over but the shouting)"는 말로 문법 논쟁 단계에 들어섰음을 비꼬았다.

### 필드 매핑 해법에 대한 확신 [24:20]

Nicolai가 다시 물었다. component list를 클래스 헤더에 두는 방향이 맞다는 건 알겠지만, 필드 매핑 문제에 좋은 해법을 찾을 거라고 확신해야 하지 않나? 못 찾으면 더 강한 의미론의 첫 번째 모델로 돌아갈 수도 없게 되니 말이다.

Brian의 답은 "충분히 확신한다, 단 별표(asterisk) 하나"였다. 별표의 뜻은 이렇다. 좋은 해법이 없더라도 세상이 끝나지는 않는다. record는 분해할 수 있는데 class는 분해할 수 없다는 건 언어의 진짜 구멍이다. 반면 이상적인 수준보다 코드를 조금 더 손으로 써야 한다는 건 "사소한 슬픔"이다. 그 슬픔도 고치고 싶지만 못 고친다고 큰일이 나지는 않는다. 그래서 여유가 있다. 후보 해법이 여러 개 있고 그중 하나는 통할 가능성이 크다. 아니면 생각만큼 중요하지 않다는 결론이 나거나 훨씬 매력적인 기능이 생길 수도 있는데, 그래도 괜찮다. Nicolai는 이를 "치명적인 의미론 절벽은 고쳤고, 성가신 절벽은 최악의 경우 남는다"고 정리했다.

### 함께 preview될까? [26:01]

carrier class를 preview할 때 JEP 468 reconstruction도 같이 preview하느냐는 질문에 Brian은 그럴 수도, 아닐 수도 있다고 답했다. 이제 여러 가지가 풀렸으니 거의 어떤 순서로든, 동시에든 순차로든 작업할 수 있다. record용 reconstruction을 먼저 내고 나중에 carrier class(component class, deconstructible class, 이름은 미정)가 자동으로 reconstruction을 얻게 할 수도 있고, 별도 JEP로 낼 수도 있다. "살라미를 원하는 만큼 얇게 썰 수 있다"는 그의 말에 Nicolai는 "그냥 우리를 놀리는 것"이라고 웃었다.

## 문법 논쟁은 왜 해로운가 [27:22]

Nicolai는 Brian이 문법 이야기를 얼마나 싫어하는지 안다면서도 개발자 입장을 대변했다. 언어 설계를 어느 정도 공부한 사람도 의미론이 중요하다는 걸 머리로는 알지만, 눈에 먼저 들어오는 건 문법이다. 문법을 넘어서 보는 건 노력이 필요한, 후천적으로 익히는 능력이다. Nicolai 자신도 머릿속에 "작은 Brian"이 있어서 JEP를 읽다 문법에 반응하려 하면 꾹 참는다고 했다. 그래서 왜 그런지 물었다.

Brian은 이 질문을 "Brian, 당신은 누가 문법 얘기만 꺼내면 때려눕히고 쓰러진 사람을 또 걷어차는데, 그 분노 문제는 어디서 온 겁니까?"로 해석하겠다며 웃었다. 그의 답은 문법과 문법 논쟁을 구분하는 데서 시작한다.

**문법 자체는 극도로 중요하다.** 프로그래머는 하루 종일 코드를 들여다본다. 문법은 기능이 어떻게 동작하는지 전달하는 수단이고, 사람이 머릿속에 그리는 모델에 강한 영향을 준다. 그래서 팀은 먼저 개념을 설계하고, 그 개념을 이 언어 안에서 떠올리게 하는(evocative) 문법을 찾는다. 다른 언어에 있는 비슷한 기능이 아니라 우리가 설계한 그 개념을 떠올리게 해야 한다.

**문법 논쟁은 대개 무가치하고, 보통은 무가치한 것보다 더 나쁘다.** 팀이 문법 논쟁을 누르는 건 문법이 중요하지 않아서가 아니라 그 논쟁이 계속돼 봐야 좋은 건 없고 나쁜 것만 생기기 때문이다. Brian은 해로움을 세 단계로 설명했다.

1. **의견 기반이라 수렴하지 않는다** [30:13]: "난 이게 좋아", "난 저게 좋아", "Kotlin 방식이 좋아", "Scala 방식이 좋아" 하며 아무도 아무도 설득하지 못한다. 다들 지칠 때까지 떠들다가 다른 주제로 넘어간다. 약간 짜증 나는 정도지만, 세상엔 그런 일이 많다. Nicolai가 "다른 언어 기능만 베끼지 않으면 그런 소리도 안 나올 것"이라고 끼어들자 Brian은 "불평은 한 번에 하나씩"이라고 받았다.
2. **때가 너무 이르고 생각이 얕다** [30:50]: 문법은 개념을 떠올리게 해야 하므로 문법이 맞는지 판단하려면 개념을 이해해야 한다. 그런데 JEP를 읽고 처음 하는 일이 문법에 반응하는 것이고 두 번째가 그걸 인터넷에 쓰는 것이라면, 개념을 소화하거나 그 개념이 Kotlin이나 Scala의 비슷한 것과 같은 뜻인지 확인하는 데는 시간을 하나도 안 쓴 셈이다. "개념을 지지하느냐"를 따져야 할 논쟁을 개념을 이해하기도 전에 벌이는 것이다.
3. **침입종처럼 다른 논의를 밀어낸다** [32:16]: 가장 치명적인 해악이다. 침입종은 빨리 번식하고 천적이 없어서 생태계의 자원을 다 빨아들인다. 논의가 문법으로 흐르는 순간 깊이 숙고한 반응은 끝난다. JEP 초안을 공개하는 이유는 사람들이 기능을 고민하거나, 이상적으로는 그 기능으로 코드를 써 보고 무엇이 되고 안 되는지 알려 주는 깊은 피드백을 받기 위해서다. 문법 논쟁이라는 단기 도파민이 그런 논의를 모두 몰아낸다.

Nicolai가 "천적이 없다는 건 틀렸다, 적어도 하나는 있지 않나"라고 하자 Brian은 자신이 그 포식자가 될 수밖에 없다고 했다. 좋아하는 일은 아니지만 "I want to spell it this way" 같은 목소리에 묻히지 않고 숙고한 피드백을 줄 공간을 만들고 싶다는 것이다.

Nicolai는 개발자 쪽 사정도 짚었다. JEP가 처음 나왔을 때는 누구도 개념을 이해하지 못한 상태이고, 언어가 커질수록 모든 개념을 아는 개발자는 점점 줄어든다. 그러니 "이해하면 말이 된다"는 것만으로는 충분하지 않을 수 있다. Brian도 맞는 말이라고 했다. 그래서 개념을 먼저 설계하고, 그 개념이 맞는지 검증하는 과정을 거친 뒤, 사용자가 개념을 쉽게 익히도록 돕는 문법을 찾는다. 문법 논의는 실제로 벌어지는 시점보다 훨씬 나중에 해야 한다.

### 피드백의 창은 언제 열려 있나 [34:19]

Nicolai는 피드백을 줄 수 있는 창이 언제 열려 있는지 알기 어렵다는 문제도 제기했다. "그건 이미 열두 번 논의했으니 다시 꺼내지 않겠다"는 답을 들으면 "그럼 내가 의견을 낼 수 있던 때는 언제였나?" 싶다는 것이다. Brian은 공정한 지적이라고 인정했다. 생태계에 1천만 명이 있으니 모두가 반영 가능한 시점에 피드백을 주도록 조율하는 건 비현실적이다.

Brian이 언제나 원하는 피드백은 하나다. "이 기능에 대해 내가 모르는 걸 말해 달라." 초안이든 정식 JEP든 그는 신중히 분석하고 많은 사람과 논의해서 기능과 그 함의를 이해했다고 생각한다. 그래도 모르는 게 있을 수 있고, 그걸 알려 주는 게 커뮤니티가 줄 수 있는 가장 가치 있는 피드백이다. "차라리 이렇게 해 줬으면", "차라리 string templates를 해 줬으면", "문법을 이렇게 바꿔 줬으면" 같은 나머지는 정말 모르던 걸 누군가 알려 주리라는 희망으로 견디는 것이다.

### preview 기능 피드백 주는 법 [35:21]

Nicolai는 발표에서 늘 하는 조언을 소개했다. "structured concurrency가 여섯 번째 preview인데 언제 정식이 되나?"라는 질문을 받으면 그는 피드백이 도움이 된다고 답하고, 가능한 한 프로덕션에 가까운 환경에서 써 보라고 권한다.

- preview 기능도 Java의 나머지와 같은 품질 기준을 지키므로 버그 걱정 때문에 프로덕션 배포를 못 할 이유는 없다. Brian도 "물론"이라고 동의했다. 다만 바뀔 수 있으니 다시 고쳐 쓸 각오는 해야 한다.
- 프로덕션까지 가지 않더라도 반나절쯤 잡고, 예를 들어 코드베이스의 모든 thread pool을 structured concurrency로 바꿔 보는 식이다.
- 원래 모든 thread pool을 대체하려는 기능이 아니므로 그 과정에서 어디에 맞고 어디에 안 맞는지부터 배운다. 그러다 설계자들이 놓친 틈새나 edge case를 발견할 수 있다. 설계자가 아무리 애써도 모든 코드베이스와 edge case를 볼 수는 없다.

Brian은 JEP를 쓸 즈음이면 팀이 이미 기능에 대해 꽤 많이 안다고 했다. 커뮤니티에 바라는 건 더 나은 결정을 내리게 해 줄 마지막 부분이다. 그는 "마지막 99%"라고 했다가 Nicolai의 지적에 "맥주 한 잔에 산수가 안 된다"며 1%로 정정했다.

### structured concurrency 사례 [37:26]

Nicolai는 이런 논의가 언어 기능뿐 아니라 API에도 해당한다고 했다. structured concurrency(그리고 virtual threads는 더더욱)는 대부분의 작업이 VM 안의 thread pool 같은 내부에 있고, 노출되는 메서드 모양은 그 위에 얹힌 껍질에 불과하다. 다섯 번째 preview에서 여러 요소가 자리를 옮겼지만 기능의 95%는 그대로였을 것이라고 봤다.

Brian은 structured concurrency의 최근 몇 차례 preview를 대부분 문법적 변경으로 볼 수 있다고 인정했다. 하지만 그 변경들의 동기는 어떤 코드가 더 보기 좋으냐가 아니었다. 어떤 형태로 기능을 제시해야 사람들이 올바르고 읽기 쉬운 코드를 쓰게 되느냐였다. 핵심 난제는 예외 처리였다. 모두가 happy path 코드가 어떻게 생겼는지에 집중하지만, 진짜 어려운 건 여러 작업을 띄웠을 때 일부는 성공하고 일부는 예외를 던지고 일부는 타임아웃 나는 상황을 다루는 것이다.

초기 버전은 예외 처리가 조금 지저분하고 실수하기 쉬웠다. 이후 변경은 꾸준히 정책 메커니즘(지금 이름은 Joiner, 이전 iteration에서는 다른 이름들이었다)을 유연하게 만드는 쪽이었다. 예외를 던질 필요가 없는 경우에는 던지지 않고, 실패할 수 있는 경우에는 정적으로 타입 검사되는 checked exception을 던지게 해서 컴파일러가 더 나은 타입 검사를 하도록 했다. 이것도 "마지막 1%"에 해당하는 까다로운 작업이었다.

### 시험해 볼 수 없는 기능에는 질문으로 [39:33]

정리하면 preview 기능은 가능한 한 오래, 가능한 한 프로덕션에 가깝게 써 보고 경험을 보고하는 게 가장 좋은 피드백이다. Brian은 하지 말아야 할 것도 덧붙였다. 절반의 사람만이라도 JEP를 읽고 써 보지도 않은 채 의견을 남기고 싶은 유혹을 참아 준다면, 메일링 리스트에 올라오는 피드백 중 실제 경험에서 나온 비율이 높아진다. 지나가며 던지는 의견(drive-by)이 줄어든다는 것이다.

그럼 carrier class처럼 아직 직접 써 볼 수 없는 기능에는 어떻게 피드백을 줘야 할까? Brian의 답은 질문하기다. 그는 질문이 제대로 활용되지 않는 피드백 형태라고 했다.

- "이 기능을 적용하고 싶은 문제가 있는데 어떻게 적용할지 모르겠다. 당신이라면 어떻게 하겠나?"
- "이 기능이 이런 상황에도 쓰이도록 의도한 건가?"
- "이 상황에서는 어떻게 동작하나?"

이런 질문은 사용자가 겪는 문제와 그 기능에 거는 기대를 보여 준다. 답이 "그건 다른 기능이 필요하다"일 수도 있다. 반대로 팀이 "그 상황에도 쓰여야 하는데" 하며 코드를 써 보다가 "이거 별로네" 하고 깨달을 수도 있다. 그러면 팀이 생각해 보지 않은 상황을 생각하게 만든 셈이다. 피드백의 핵심은 팀이 모르는 걸 알려 주는 것이고, 좋은 질문이 그 최고의 방법 중 하나다.

## 다음 Amber 기능 예고 [42:06]

맥주도 시간도 다 떨어져 갈 무렵, Nicolai가 carrier class와 record 외에 Amber가 준비하는 흥미로운 게 있느냐고 물었다. Brian은 "string templates로 놀려 주길 바라는 건 아니겠지?"라고 받았다. Nicolai는 string templates에 대한 답을 이미 알고 있다고 했다. 아이디어는 많고, 아직 수렴이 필요하며, 시간을 들이고 있고, 누군가는 이미 팀이 아는 이야기를 또 할 것이다.

### Enhanced local variable declarations [42:41]

Brian이 꼽은 다음 preview 후보 JEP는 enhanced local variable declarations, 다른 말로 imperative pattern matching이다.

지금 pattern matching은 `if (x instanceof ...)`나 `switch` 같은 조건 문맥에서만 쓸 수 있다. 이 문맥들은 모두 패턴이 매치되지 않을 가능성을 전제한다. 그런데 반드시 매치된다는 걸 아는 상황, 예를 들어 record를 component로 분해하기만 하고 싶을 때 `if instanceof` record pattern을 쓰면 좀 우스꽝스럽다. Nicolai는 우스운 것만이 문제가 아니라고 덧붙였다. 값을 반환해야 하는 코드라면 쓸모없는 else 분기가 필요하다. 코드를 읽는 사람도 조건문을 보고 "이게 거짓일 수도 있구나"라고 오해할 수 있다. 원하는 건 "이건 반드시 참이다"라고 말하고 컴파일러가 그걸 타입 검사하게 하는 것이다.

Brian은 이 기능의 탐색 과정을 "아주 멋지다"고 했다. 팀은 문법을 14가지쯤 탐색했고 그중 4~5개는 프로토타입까지 만들었다. 최종 선택은 초기화식이 있는 지역 변수 선언과 imperative pattern matching을 통합하는 것이었다.

- `int x = 7`에서 왼쪽의 `int x`는 지역 변수 선언으로 볼 수도 있고 type pattern으로 볼 수도 있다.
- 설계를 제대로 하면 어느 쪽으로 해석하든 의미가 똑같이 나온다.
- 그 점을 적극 활용해 왼쪽에 임의의 exhaustive pattern을 둘 수 있게 했다. 예를 들어 하위 패턴 다섯 개(type pattern이나 var pattern 등)를 가진 record pattern도 가능하다.
- 그래서 이 기능은 기존 지역 변수 선언문의 일반화로 볼 수 있다.

Nicolai가 청취자를 위해 예를 들었다. 오른쪽은 보통 record 인스턴스처럼 분해 가능한 값을 반환하는 메서드 호출이다. 지금은 `var user = ...`로 받은 뒤 accessor를 호출해야 하지만, 이 기능이 생기면 왼쪽에 record pattern을 통째로 쓸 수 있다. Brian이 말로 든 예시를 코드로 옮기면 대략 이런 모양이다(정확한 문법은 확정되지 않았다).

```java
Point(var x, var y) = circle.getCenter();
```

언제 preview되느냐는 질문에 Brian은 "곧(coming soon)"이라며 미안한 듯 어깨를 으쓱했다. Nicolai는 자기 경험에서 나온 피드백을 남겼다. 너무 영리하다고 기뻐했던 것이 나중에 보니 그 영리함에 눈이 멀었던 거라는 걸 깨닫는 경우가 있다는 것이다. 그래도 아주 좋아 보이고 기대된다는 말로 대화를 마쳤다.

## 정리

- carrier class 제안은 첫 번째 메일(헤더가 분해·생성·canonical 상태 기술을 모두 약속하고 필드 매핑 modifier까지 둔 강한 계약)에서 두 번째 메일(헤더는 "이 구성요소들로 분해 가능하다"는 API 선언일 뿐)로 좁혀졌다. 더 많은 의미를 얹으면 record의 중력장에 끌려가 "거의 record"를 다시 발명하게 되고 Lombok 같은 마법에 가까워지기 때문이다.
- 명시적 deconstructor와 overloading 방식은 수집한 모든 예시에서 canonical deconstructor가 하나뿐이었기 때문에 버려졌다. 쓸모없는 자유도에 비용을 치르지 않는다는 원칙이다.
- record에서 class로 가는 절벽은 의미론 절벽과 boilerplate 절벽 두 개다. 의미론 절벽(deconstruction·reconstruction 불가)이 우선이고, equals/hashCode와 필드 매핑 같은 boilerplate는 나중에 표적 기능으로 다룬다. 클래스에 component와 같은 형태의 생성자가 있으면 canonical constructor로 인정해 reconstruction과 marshaling을 연다.
- JEP 468 reconstruction이 늦어진 건 클래스로도 확장할 길이 보일 때까지 기다렸기 때문이다. 지금은 생성자 호출 중심 문법과 `with` 블록 방식의 장단점을 논의하는 중이다.
- 문법 자체는 중요하지만 문법 논쟁은 수렴하지 않고, 개념을 이해하기 전에 벌어지며, 침입종처럼 깊은 피드백을 몰아낸다. 좋은 피드백은 "설계자가 모르는 것"을 알려 주는 것이다. preview 기능은 실제 코드에 적용해 본 경험을, 아직 써 볼 수 없는 기능은 "이 상황에 어떻게 적용하나?" 같은 질문을 보내면 된다.
- 다음 Amber 기능은 enhanced local variable declarations(imperative pattern matching)가 유력하다. 지역 변수 선언 왼쪽에 exhaustive pattern을 둘 수 있게 해 조건문 없이 record를 분해한다.
