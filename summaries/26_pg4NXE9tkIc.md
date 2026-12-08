---
index: 26
id: pg4NXE9tkIc
title: "Scripting JS and Python with Project Detroit [AtA] Inside Java Podcast 61"
title_ko: "Project Detroit로 JavaScript·Python 스크립트 실행하기 (Inside Java Podcast 61)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Mikael Vidstedt (Oracle)"]
type: podcast
category: tools
tags: ["Project Detroit", "javax.script", "V8", "CPython", "Nashorn", "Panama", "jextract"]
tldr: "다시 열린 OpenJDK Project Detroit는 JavaScript 엔진을 직접 구현했던 Nashorn과 달리 V8과 CPython을 javax.script API 뒤에 최소한의 브리지로 연결하며, JDK와 별도로 버전 관리되는 아티팩트로 제공될 예정이다."
---

## 개요

Inside Java Podcast의 "Ask the Architect" 에피소드로, JavaOne 2026(2026년 3월) 현장에서 라이브 스트리밍한 대화를 옮긴 것이다. 진행은 Nicolai Parlog, 게스트는 Oracle에서 Java Virtual Machine 팀을 이끄는 Mikael Vidstedt다. 주제는 막 재개된 OpenJDK Project Detroit로, Java에서 JavaScript와 Python 코드를 쉽게 실행하고 상호운용하게 하려는 프로젝트다.

대화는 프로젝트의 기원과 목표, Nashorn과 비교한 JavaScript 통합 방식, Python 통합이 비슷한 점과 다른 점, 엔진 버전 선택 문제, 2026년 일정과 참여 방법 순으로 진행된다. 핵심 메시지는 하나다. Nashorn처럼 엔진을 직접 만들지 않고 V8과 CPython 같은 검증된 엔진을 그대로 쓰며, Java 쪽 브리지 코드는 가능한 한 작게 유지한다. 프로젝트가 초기 단계라 Vidstedt는 모든 내용이 바뀔 수 있다는 단서를 여러 번 달았지만, 적은 노력에 비해 이미 잘 동작한다는 점을 거듭 강조했다.

![JavaOne 2026 스튜디오에서 진행된 Ask the Architect 녹화](../slides/26_pg4NXE9tkIc/01m40s.jpg)

## 프로젝트의 기원과 목표 [00:45]

Detroit라는 이름은 처음이 아니다. 2018년 무렵 OpenJDK에 같은 이름의 프로젝트가 만들어져 몇 년간 존재했다. 그 뒤 우선순위가 다른 곳으로 옮겨가 잠시 다른 시도들을 했고, 녹화 약 2주 전에 프로젝트 재개를 위한 call for votes가 진행되어 다시 열렸다. 공개 발표는 녹화 전날이었지만 Vidstedt 본인은 몇 달 전부터 작업해왔다고 한다.

Detroit의 목표는 Java에서 Java가 아닌 스크립트 엔진, 대표적으로 JavaScript와 Python의 코드를 실행하는 것이다. JavaScript나 Python으로 된 코드를 다른 프로세스의 별도 서비스로 띄워 호출할 수도 있지만, Detroit는 이를 Java 안에서, Java로부터 직접 실행하게 해준다. Parlog가 정리했듯 그래야 interop과 데이터 전달이 쉬워진다.

이름에도 사연이 있다. Vidstedt가 두어 달 전 John Rose에게 들은 이야기라고 한다. Detroit의 핵심은 이미 누군가 아주 잘 만들어 둔 JavaScript 엔진, 즉 사실상 표준인 V8을 활용하는 것이다. V8은 자동차 엔진 이름이고, Detroit는 자동차를 많이 만드는 도시다.

## JavaScript 통합: Nashorn과 무엇이 다른가 [02:43]

"그건 Nashorn으로 이미 하지 않았나?"라는 질문에 Vidstedt는 그렇다고 답했다. Nashorn 이전에는 Rhino도 있었다. 둘 다 JavaScript 엔진을 Java로 구현한 것이었다.

2018년에 Detroit를 처음 시작할 때 이미 깨달은 것이 있었다. Nashorn을 최신 JavaScript 표준에 맞춰 유지하는 일이 엄청난 시간을 잡아먹는 복잡한 작업이었고, 그 작업은 Java에도 JavaScript 엔진 자체에도 새로운 가치를 더하지 않았다. 그저 표준을 따라가기 위한 일이었다. 그래서 질문을 바꿨다. 산업 수준의 JavaScript 엔진이 이미 있다면 그것을 가져다 쓰고, 동작에 필요한 최소한만 하면 되지 않는가. 이것이 2018년의 Detroit였고, 재부팅한 지금도 같은 원칙이다.

### Detroit가 실제로 하는 일 [04:10]

Java 명세에는 `java.scripting` 모듈이 있고, 그 안의 `javax.script` 패키지가 스크립트 엔진을 노출하는 API다. 이 API는 뒤에 어떤 엔진이 붙는지와 무관하다. JavaScript 엔진이 붙을 수도, Python이나 다른 것이 붙을 수도 있다.

현재 Detroit는 이 API의 백엔드를 구현해 스크립트 엔진을 노출한다(Vidstedt는 "오늘 코드가 이렇게 한다는 것이고 바뀔 수 있다"는 단서를 달았다).

- V8은 C++ 헤더 파일로 기능을 노출한다. Java 코드와 이 C++ 인터페이스 사이를 잇는 브리지가 필요하다.
- Panama를 직접 쓰지는 않지만 간접적으로는 쓰고 있다. CPython 엔진을 쓰는 Python 쪽에서 특히 그렇다.
- 브리지 코드는 최소화한다. 피할 수 있다면 마법도, 정교한 장치도 넣지 않는다.

### javax.script API로 할 수 있는 것 [06:13]

API 자체는 아주 단순하다.

- 이름으로 스크립트 엔진을 조회하고 엔진을 생성한다.
- **bindings**로 키-값 쌍을 설정하면 스크립트 쪽에 변수로 노출된다. 예를 들어 `foo`라는 바인딩에 `42`를 넣으면, JavaScript 코드를 실행할 때 값이 42인 `foo` 변수가 존재한다. 전역 변수처럼 쓸 수 있고, 설정 방식은 몇 가지가 있다.
- **Java로 되돌아오는 호출**도 지원한다. 변수 하나를 Java 수준의 메서드(콜백)로 만들면, JavaScript에서 그것을 호출할 때 실제로는 Java가 실행된다. JavaScript 코드만 봐서는 드러나지 않지만 뒤에서 양방향으로 오간다.

Parlog가 프로그램 흐름이 엔진 안팎을 오가게 만들 수 있지만 성능이나 유지보수성에 영향이 있지 않겠느냐고 묻자, Vidstedt는 당연히 트레이드오프가 있다고 답했다. Java 쪽에 머무는 동안은 Java의 좋은 성능을, V8 같은 스크립트 엔진 쪽에 머무는 동안은 해당 언어용 고성능 엔진의 성능을 얻는다. 경계를 넘나드는 것은 별개 문제다.

그래도 기능은 갖춰져 있고 잘 동작한다. Vidstedt가 가장 기뻐하는 점은 들인 시간이 아주 적은데도 이미 잘 돌아간다는 것이다. Oracle 내부의 여러 팀이 써봤고 잘 동작한다는 보고를 받았다.

## Python 통합 [07:55]

Python은 V8과 비교해 더 쉬운 면과 더 어려운 면이 함께 있다.

**쉬운 점**: 백엔드로 쓰는 CPython 엔진은 C 인터페이스를 제공한다. Panama에는 C 인터페이스를 추출해 순수 Java 코드로 노출하는 jextract가 이미 있어서, 이것으로 바인딩을 만들 수 있다.

**어려운 점**: CPython API는 V8 인터페이스만큼 안정적이지 않고 계속 바뀐다. 그래서 지금은 Python 버전마다 별도 구현이 필요하다. 프로젝트가 진행되며 바뀔 수 있다고 했다.

여러 버전을 지원해야 하는 이유가 하나 더 있다. Python은 보통 운영체제 수준에서 설치하고 관리하며, 패키지도 OS 수준에서 설치하고 관리한다고 기대한다. 그래서 Detroit는 사용자의 OS에 이미 있는 Python에 맞춰야 하고, 버전마다 API가 다르니 현재 널리 쓰이는 Python 버전별로 구현을 둔다.

### API 차이가 Java 쪽까지 드러나는가 [09:20]

`javax.script` API 자체는 엔진 중립적이라 엔진 간 차이를 드러내지 않는다. 다만 지금은 V8과 Python 각각에 대해 엔진 특화 기능에 접근할 수 있는 부가 API도 함께 제공한다. 이 부분도 사람들이 실제로 무엇에 의존하고 무엇을 쓰는지 파악하면서 다듬어갈 예정이다.

## 엔진 버전 선택 [10:00]

Parlog는 발표 직후 온라인에서도 많이 나온 질문을 던졌다. JDK 버전이 V8 버전을 결정한다면, Java 의존성 트리를 JDK 버전과 맞추는 것도 모자라 JavaScript 코드와 그 의존성까지 런타임 버전에 맞춰야 한다. JavaScript 쪽은 Java보다 런타임 의존성이 훨씬 크다. JDK와 V8 버전을 서로 독립적으로 고를 수 있을까?

현재 생각(Vidstedt는 이쯤에서 "이제부터는 전부 바뀔 수 있다"며 단서 달기를 그만두겠다고 농담했다)은 다음과 같다.

- Detroit는 **JDK에 포함되지 않는다.** 별도로 내려받는 번들, 예를 들어 Maven 아티팩트 같은 형태가 될 것이다.
- 노출은 스크립팅 API를 통하지만 버전 관리, 취급, 생명주기는 JDK와 별개다. JDK 버전에 묶이지 않고 Detroit 버전을 따로 고를 수 있다.
- 지금은 Python 3.12, 3.13, 3.14마다 서로 다른 Detroit 아티팩트를 받아야 한다. 사실상 별개의 구현이다.
- Python 쪽은 OS에 설치된 CPython에 의존한다. JavaScript 쪽은 V8을 Detroit 번들 안에 포함할 계획이다.

Parlog는 Linux 사용자 공간 배포판이라면 Python은 거의 항상 깔려 있지만 Node가 전역으로 설치되어 있는지는 모르겠다고 했다. Vidstedt도 JavaScript 쪽에서 Python에 해당하는 것은 Node일 것이라고 했다. OS에 설치된 Node를 쓰는 방식도 가능하냐는 질문에는, 초기에 Node 프로토타입을 만들어본 적이 있지만 포함하지 않기로 했다고 답했다. 관심과 가치가 있는지, 지원할 수 있고 지원하고 싶은지는 결국 가치와 유지 비용에 달렸고, 이론적으로는 선택지로 남아 있다.

## 2026년 일정에 대한 기대 [12:29]

약속이 아니라 바람을 묻는다는 전제로, 2026년에 Detroit에서 무엇을 기대하는지 물었다.

- Detroit는 이제 OpenJDK를 통해 오픈소스로 공개되었다. 메일링 리스트가 만들어졌고 GitHub 저장소도 있다. 첫 버전이 게시되었다.
- 그렇다고 프로덕션에 배포할 준비가 된 것은 아니다.
- 그래도 내부에서 써본 팀들의 반응처럼 많은 것이 놀라울 만큼 잘 동작한다. 검증된 스크립트 엔진(JavaScript와 Python 모두)을 쓰기 때문이기도 하고, Detroit가 제공하는 코드 자체가 아주 작기 때문이기도 하다.
- 앞으로는 개선하고 다듬는 작업과 함께 문서화, 설계, 초기 시딩을 넘어선 본격적인 오픈소스 개발이 진행될 것으로 본다.

## 참여 방법 [14:33]

커뮤니티가 속도를 높이려면 무엇을 하면 되는지에 대한 답이다.

- 시점은 미정이지만 Oracle에서 early access 바이너리를 내는 것을 검토하고 있다.
- 그전까지는 저장소를 clone해 README의 빌드 안내를 따라 직접 빌드하면 된다. 특히 JavaScript 쪽 빌드는 오래 작업해본 사람 입장에서 아주 쉬울 수도, 아주 복잡할 수도 있지만 안내대로 하면 될 것이라고 했다.
- 직접 써보고 문제가 있으면 알려달라. 잘 동작할 때도 알려달라. 잘 되는 이야기를 듣는 것도 좋아한다.

마무리로 Parlog는 OS에서 Python을 실행하라는 요청을 모두 Detroit로 돌리는 래퍼를 만들어볼까 하다가, OS의 얼마나 많은 부분이 그게 잘 돌아가는 데 의존하는지 생각하면 하지 않는 편이 낫겠다고 농담했다.

프로젝트 페이지: https://openjdk.org/projects/detroit/

## 정리

- Detroit는 JavaScript·Python 코드를 별도 프로세스 없이 Java 안에서 실행하게 해주는 OpenJDK 프로젝트이고, 표준 `javax.script`(`java.scripting` 모듈) API의 백엔드로 동작한다.
- Nashorn의 교훈은 "표준을 따라가는 비용"이었다. Detroit는 V8과 CPython 같은 검증된 엔진을 그대로 쓰고 브리지 코드를 최소화하는 쪽을 택했다.
- bindings로 Java 값을 스크립트 변수로 넘기고 Java 콜백을 스크립트에서 호출할 수 있다. 다만 경계를 넘는 호출에는 비용이 있으니 로직은 한쪽 엔진 안에서 오래 돌도록 설계하는 편이 좋다.
- Python은 jextract로 바인딩을 만들기 쉽지만 CPython API가 버전마다 달라 현재 3.12/3.13/3.14용 아티팩트가 따로 있다. OS에 설치된 CPython에 맞는 아티팩트를 골라야 한다.
- Detroit는 JDK와 분리된 별도 아티팩트(V8은 번들 포함 예정)로 버전과 생명주기를 독립적으로 관리할 계획이다. 아직 프로덕션 준비 단계는 아니며, 지금은 직접 빌드해 시험하고 피드백하는 것이 가장 좋은 참여 방법이다.
