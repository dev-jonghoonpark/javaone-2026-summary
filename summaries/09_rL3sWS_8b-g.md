---
index: 9
id: rL3sWS_8b-g
title: "How does Java fit into the world of AI—and how can it become an even better fit?"
title_ko: "Java는 AI 세계에 어떻게 들어맞는가, 그리고 어떻게 더 잘 맞게 될 수 있는가"
speakers: ["Paul Sandoz (Oracle)"]
type: talk
category: ai
tags: ["AI", "Project Babylon", "Code Reflection", "HAT", "Panama", "Valhalla", "GPU", "Agentic AI"]
tldr: "Paul Sandoz는 AI를 training, inference, agent, agentic의 네 층으로 나누고, agent 계층은 지금의 Java로도 충분히 쉽지만 inference와 training은 Panama, Valhalla, Babylon의 code reflection과 HAT 같은 범용 빌딩 블록으로 고통을 줄여야 한다고 말한다. GPU에서 도는 Java shader와 code model 변환 데모로 그 방향을 보여준다."
---

## 개요

발표자는 Oracle Java Platform Group의 아키텍트 Paul Sandoz다. 평소에는 곧바로 기술적인 세부로 들어가는 편이지만, 이번에는 자신이 Java와 AI의 관계를 어떻게 바라보고 있는지 높은 수준의 사고 틀부터 공유하겠다고 밝힌다. 본인도 아직 정리 중이며, 지금 벌어지는 일이 너무 빨라 관점을 잡기 어렵다는 고백으로 시작한다. 슬라이드 제목은 "Java for AI"다.

발표는 크게 세 부분이다. 첫째, Java가 30년간 패러다임 전환에 적응해 왔고, 그동안 플랫폼에 응축된 "compressed insight"가 LLM 시대에 오히려 강력한 자산이 된다는 주장. 둘째, AI를 training, inference, agent, agentic의 네 계층으로 나누고 각 계층에서 Java가 얼마나 쉬운지(혹은 고통스러운지)를 그래프로 정리한 뒤, 고통스러운 쪽을 줄이기 위한 OpenJDK 프로젝트들(Panama, Valhalla, Babylon, Detroit)의 역할. 셋째, Project Babylon의 code reflection과 Heterogeneous Accelerator Toolkit(HAT)의 현재 상태와 데모다.

결론은 단순하다. agent 계열은 지금 Java로도 충분히 잘 만들 수 있고 작은 기능 개선으로 더 좋아질 수 있다. 진짜 격차는 inference와 training에 있으며, 이를 좁히는 것은 특정 ML 기능이 아니라 code reflection처럼 범용적인 빌딩 블록이라는 것이다.

## 시대가 바뀌고 있다: 적응하거나 사라지거나 [00:35]

첫 슬라이드 제목은 "For the times, they are a-changin'"이다. 컴퓨팅 환경이 빠르게 변하고 있으며, 어떤 형태든 agentic AI가 소프트웨어 개발 도구 상자의 필수 도구가 될 것이라는 점은 분명하다고 본다. 스스로 "뻔한 예측을 하는 건 위험하지만"이라고 단서를 달면서도, 기술적으로나 문화적으로나 여기에 적응해야 하고 동시에 그 방향에 영향력을 행사해야 한다고 말한다.

슬라이드에 인용된 두 문장은 다음과 같다.

- "Adapt or perish, now as ever, is Nature's inexorable imperative." (H.G. Wells, 1945)
- "ADAPT OR DIE." (Andrew Grove, 1983)

Intel이 지금 적응하는 중이고 죽지 않기를 바란다는 농담도 덧붙인다. 지금은 흥미로운 시기이면서 동시에 불안한 시기다. 쏟아지는 정보 중 헛소리를 걸러내기 어렵고, 헛소리인 줄 모르거나 무언가를 팔기 위해 떠드는 사람도 많다. 아직 모르는 것도 많다. 그래도 적응력과 회복력이 있다면 희망적인 시기라고 정리한다.

이 인용들의 출처는 Java 수석 아키텍트 Mark Reinhold가 2018년 Devoxx Belgium에서 한 키노트 "Java in 2018: Change is the Only Constant"다 [02:10]. 그 발표는 module system 같은 기술적 변화뿐 아니라 6개월 릴리스 주기라는 비기술적 적응도 다뤘다. Sandoz는 그 발표의 앞 10~15분만이라도 볼 것을 권하고, 그 메시지가 지금 더 들어맞는다고 말한다.

## Java는 30년간 변화에 적응해 왔다 [02:50]

Java는 1991년 James Gosling의 Oak로 개발이 시작되어 1995년 처음 공개되었다. 그 30~35년 동안 컴퓨팅에는 단절적 도약(punctuated equilibrium)이 여러 번 있었고, 발표자는 그중 다섯 가지를 꼽는다.

- Object oriented programming: Borland와 Pascal은 지금 어디 있는가
- Internet: Netscape는 어디 있는가
- World Wide Web
- Open Source: 기술이라기보다 소프트웨어와 팀을 만드는 문화의 변화
- Mobile and Cloud Computing: Sun Microsystems, Compaq, DEC는 어디 있는가

이 회사들은 적응에 실패했지만 Java는 매번 적응하며 살아남았다 [04:10]. 각 흐름은 서로 다른 패러다임, 애플리케이션 영역, 배포 방식, 하드웨어를 동반했다. 그리고 이제 AI, 특히 소프트웨어 개발을 돕는 도구로서의 agentic AI가 또 하나의 큰 변화로 등장했다.

## 30년의 "crystallized cognition" [05:25]

다음 슬라이드 제목은 "Java has had over 30 years of 'crystallized cognition'"이고, 부제로 "a financial asset", "crystallized human labor", "sheer insight density"라는 표현이 붙어 있다. 모두 Steve Yegge의 블로그 글 "Software Survival 3.0"에서 가져온 표현이다. Sandoz는 Yegge가 요즘 하는 일이 "거의 미친 수준"이고 표현이 거칠기도 하지만, 30년 넘게 여러 조직에서 소프트웨어를 만들어 온 사람이고 거기서 무언가 의미 있는 일이 일어나고 있으니 읽어볼 가치가 있다고 소개한다. Yegge가 Java나 JVM을 직접 언급한 것은 아니지만, 그가 말하는 "통찰 밀도가 높은 소프트웨어"에 JVM과 Java가 정확히 해당한다는 것이 발표자의 해석이다.

Java는 소스 코드, 명세, 생태계를 30년간 쌓아 왔고, 무엇보다 그 기간 내내 명세에 대해 같은 방식으로 동작해 왔다 [06:15]. 언어를 fork하지 않았고, 호환성을 깨야 할 때도 매우 신중하고 체계적으로 진행했다. "Python 2에서 3으로의 분열 같은 일은 하지 않을 것이고, Scala처럼 라이브러리를 버스 밑으로 던지는 일도 하지 않을 것"이라고 말한다. 30년 동안 같은 방식으로 동작하며 쌓아 온 "지적 호환성"이 매우 중요하다는 것이다.

이 논리를 LLM으로 확장한 슬라이드 내용은 다음과 같다 [08:30].

- Java 플랫폼을 다시 합성(re-synthesize)하려는 시도는 미친 짓이다
  - 토큰에 돈을 쓸 더 좋은 방법이 있다
  - OpenJDK 소스는 `git clone` 한 번이면 아주 적은 비용으로 얻을 수 있다
  - JDK도 마찬가지다. 지원 계약을 포함하더라도, 책임을 지는 누군가에게 비용을 내는 편이 LLM으로 재합성하는 것보다 싸다
- LLM은 insight를 압축한 도구와 일하는 것을 선호한다
  - Java는 압축된 insight로 가득하고, 따라서 여러분의 Java 코드도 그렇다
  - LLM이 다룰 수 있는 context에는 한계가 있고, 넘으면 오염된다
  - 인간과 마찬가지다

Java 플랫폼을 처음부터 만드는 것은 그 자체로 엄청난 연구 프로젝트이고, JDK는 수많은 문제를 우아하게 풀어 왔다. Git, Kubernetes, 데이터베이스, 각종 Java 프레임워크도 같은 성격의 소프트웨어다. 우리는 이런 부품들을 엮어서 새로운 시스템을 만든다. 어셈블리 코드부터 전부 생성할 이유가 없다.

context 한계에 대해서는 Douglas Adams의 Dirk Gently 시리즈 『The Long Dark Tea-Time of the Soul』에 나오는 "인간 두뇌의 중앙처리장치에는 메모리 레지스터가 일곱 개밖에 없다"는 구절을 인용한다. 이는 LLM에도, 인간에도 해당한다. 그래서 agent들은 최선의 출력을 얻기 위해 LLM에 들어가는 context를 영리하게 제어하는데, 이는 인간이 일하는 방식과 같다.

이어지는 슬라이드 항목은 "Agents orchestrate the interaction between LLMs and tools"다 [09:25]. agent는 좋은 도구, 특히 insight가 고도로 압축된 도구를 쓸 때 가장 잘 동작하며, Java 플랫폼과 Java 코드가 그런 도구라는 것이다.

발표자는 이 부분을 일곱 개 레지스터 중 세 개만 써서 기억하라며 세 줄로 압축한다.

1. 변화가 일어나고 있고 적응해야 한다. Java 플랫폼의 관리자와 커뮤니티는 지난 30년간 변화에 성공적으로 적응해 왔다.
2. 다음 30년에도 그러기를 바란다.
3. 30년간 응축된 플랫폼과 생태계의 insight는 LLM에게 "로켓 연료"다.

## AI를 네 개의 계층으로 나눠 보기 [10:30]

이제 본론이다. 발표자가 AI를 생각하는 프레임워크는 네 계층이다.

| 계층 | 설명 |
|---|---|
| Training | 막대한 양의 데이터와 컴퓨팅을 소비한다 |
| Inference | training의 산물. 총량으로는 training보다 더 많은 컴퓨팅을 쓰게 될 것이다. 데이터센터 투자가 몰리는 이유도 training보다 inference 때문이라고 본다 |
| Agent | inference의 조합. LLM, 도구, 정보원 사이를 오케스트레이션한다 |
| Agentic | 동적 context를 갖는 agent들의 조합. 지금의 코딩 도구들이 여기에 해당하며, 대규모 워크플로를 자율적으로 오케스트레이션한다 |

agent와 agentic은 하나로 합쳐 생각해도 된다고 하고, 이후로는 주로 하나로 묶어서 다룬다.

![Implementing a Java AI library: Java ease와 Problem difficulty 그래프](../slides/09_rL3sWS_8b-g/11m40s.jpg)

이 관계를 보여주는 것이 "Implementing a Java AI library" 그래프다 [11:40]. x축은 "Java ease", 즉 Java 플랫폼으로 해당 문제를 다루기가 얼마나 쉬운가(고통의 역수, 0은 매우 고통스럽고 10은 매우 쉬움)이고, y축은 Java를 쓰든 안 쓰든 문제 자체가 얼마나 어려운가다. 대략적인 좌표는 다음과 같다.

- Training: Java ease 1, 난이도 10
- Inference: Java ease 3, 난이도 7
- Agentic: Java ease 8, 난이도 4
- Agent: Java ease 9, 난이도 2

agent와 agentic은 다른 문제에 비하면 어렵지 않다. 우리는 이미 이런 시스템을 만들어 봤다. JSON을 담은 HTTP 요청이나 SSE 이벤트를 주고받는 시스템이고, 기존 소프트웨어 엔지니어링 기술로 조합하는 일이다. LLM과 통합하는 부분이 새로울 뿐 마법 같은 것은 없다. 그래서 지금 Java로 agent나 agentic 시스템을 만드는 것은 비교적 쉽고, 키노트에서도 그 점을 보여줬다고 말한다 [12:36].

inference로 가면 전문 지식이 더 필요하고 수학적인 성격이 강해져 문제가 어려워지며, 플랫폼도 아직 충분히 쉽지 않다. training은 문제도 가장 어렵고 Java로 하기도 가장 고통스럽다. 목표는 문제 난이도가 그대로라는 가정 아래 곡선 전체를 오른쪽(쉬운 쪽)으로 옮기는 것이다. agent 쪽도 더 쉬워질 수 있지만 가장 크게 옮길 수 있는 곳은 inference와 training이다. 지금은 지수 곡선 모양인데 이를 수평선에 가깝게, 이상적으로는 문제가 어렵더라도 모두 쉬운 수직선이 되게 만들고 싶다고 표현한다 [13:40].

## Agent와 Agentic: Java는 이미 훌륭하다 [14:10]

슬라이드 "Agentic (& Agent) — Java for building Agentic AI libraries and applications"의 내용이다.

- Java는 이미 이 일에 아주 뛰어나다
  - 문제가 Java가 강한 다른 도메인과 매우 비슷하다
  - 기존 빌딩 블록과 패턴(compressed insight)을 재사용한다
  - 마법은 없다. 잘 설계된 솔루션을 만들 경험과 기술이 필요할 뿐이다
- Java 릴리스마다 더 좋아진다
  - insight를 추가하고 더 압축한다
  - Java를 어떻게 개선할지 배울 수 있다. 예: 더 나은 문자열 처리? 더 나은 프로세스 실행과 관리?

발표자는 개선 후보를 구체적으로 든다. LLM과의 상호작용은 결국 큰 문자열을 집어넣고 큰 문자열을 받아 거기서 내용을 긁어내는 일이다. 그러니 문자열 조작이 더 좋아져야 할 수 있고, String Template을 더 나은 형태로 다시 가져와야 할지도 모른다. agent는 도구와 프로세스를 실행하고 결과를 받아오므로 Process API 개선도 필요할 수 있다(이 대목에서 청중 중 누군가 박수를 쳤다). 플랫폼 팀은 시야가 좁아질 수 있고 이 분야 경험이 부족할 수 있으니 커뮤니티 피드백이 중요하며, 이런 작은 기능들이 전체를 개선한다고 강조한다.

agent를 "만드는" 것 외에, agent를 "써서" Java 라이브러리와 애플리케이션을 만드는 측면도 있다 [14:42]. 30년간의 compressed insight와 호환성 덕분에 Java가 여기에 잘 맞는다는 정성적 근거는 많고 발표자의 경험과 직관도 그렇다고 말한다. 하지만 정량적 근거는 모른다고 솔직하게 인정한다. 무엇이 LLM으로 하여금 특정 언어나 플랫폼을 선호하게 만드는지, 그것이 생성 토큰 수나 토큰당 비용 같은 경제성으로 귀결되는지 알 수 없다. 다만 agent 무리가 작업한다면 빠른 compile-test 사이클을 위해 효율적인 컴파일러와 런타임을 선호할 것이라고 추측한다. Java는 그 점에서 괜찮은 편이지만 더 좋아질 수 있다. Java와 Python, Rust, Go를 비교한 연구 논문이 있다면 알려 달라고 청중에게 요청한다.

## Agentic Java challenge: JavaPaw [16:45]

반쯤 농담이지만 누군가 실제로 할 것 같은 도전 과제도 던진다. 슬라이드 내용은 다음과 같다.

- 기존 코딩 어시스턴트를 사용해 Java로 agentic AI 어시스턴트를 만든다
- 이름은 JavaPaw
  - 더 친근하고, 안전하고, 배포하기 쉽고, 확장 가능하고, 유지보수하기 좋은 솔루션
  - 배포된 인스턴스는 애완동물(pet)보다는 가축(cattle)에 가깝다
- JavaPaw로 Java 라이브러리와 애플리케이션을 만든다
  - 그리고 JavaPaw로 JavaPaw 자체를 더 발전시킨다
  - AI가 우리의 지시에서 벗어나고(drift) 있는지 어떻게 알 수 있는가?

마지막 질문에 대해 발표자는 리뷰를 할 것인지, 테스트를 늘릴 것인지, AI 하나가 다른 AI를 리뷰하게 할 것인지 같은 열린 질문을 던진다. Java는 이미 충분히 좋으니 누군가 시작하기만 하면 된다는 것이다.

## 고통스러운 영역: 범용 빌딩 블록이 필요하다 [17:53]

이제 더 고통스러운 inference와 training으로 넘어간다. JDK에 필요한 것은 inference나 training만 좁게 해결하는 기능이 아니라, 이런 용도와 다른 용도 모두에 쓸 수 있는 범용 빌딩 블록이다. 그런 블록이 있으면 라이브러리를 만드는 고통이 줄어든다. OpenJDK 프로젝트들은 사실상 이 빌딩 블록을 생산하는 공장이며, Babylon, Detroit, Panama, Valhalla가 모두 여기에 기여한다.

inference 쪽에서 각 프로젝트가 맡는 역할은 다음과 같다.

- HTTP: inference는 지금도 HTTP 요청 한 번이면 된다. JDK에는 HTTP client가 있고, OpenAI 스타일 API와 요청·응답을 주고받는 데 도움이 될 작은 JSON 라이브러리가 곧 들어올 수도 있다.
- Panama (Foreign Function & Memory): JNI보다 훨씬 나은 방식으로 native 세계에 접근하는 통로다. 키노트에서 보여줬듯 ONNX Runtime으로 ONNX 모델을 배포하고 실행할 수 있고 아주 잘 동작한다.
- Panama의 Vector API: CPU에서 모델을 직접 구현할 수 있다 [18:56]. GPU 비용을 내고 싶지 않다면 좋은 선택지다. 메모리 정렬, 캐시 동작, 벡터화를 잘 이해하고 있다면 Java로도 꽤 효율적인 구현이 가능하다.
- Babylon과 HAT: 모델 런타임이나 그 구성 요소를 GPU에서 구현할 수 있게 한다.
- Valhalla: 더 나은 numeric 지원. float16이나 더 특이한 부동소수점 타입을 플랫폼이 꼭 제공하지 않더라도 직접 작성할 수 있고, 그 타입이 `int`처럼 보이고 동작한다. 그런 타입의 배열은 메모리에 평탄하게(flat) 배치된다.
- Detroit: Python이 필요할 때 쓰는 탈출구(escape hatch). PyTorch 모델을 실행하거나 시맨틱 검색을 위해 PDF를 처리하는 Python 라이브러리를 쓰는 식이다 [19:59]. 전술적으로 빨리 해결해야 하는 비즈니스에는 유용하고, 더 전략적인 접근이라면 순수 Java로 갈 수 있다.

정리하면 inference는 생각보다 나쁜 위치가 아니며, 플랫폼에 기능이 더해질수록 고통은 줄어든다.

## Training: Project Babylon의 동기 [20:20]

training은 발표자가 "벽에 머리를 찧는" 영역이고 Project Babylon의 주요 동기 중 하나다. 슬라이드 "Training... motivation for Project Babylon"에 따르면 Java 개발자에게 어려운 일은 세 가지다.

- 수학적 코드를 자동 미분(automatically differentiate)하기
- GPU용으로 개발하고 GPU에서 실행하기
- 머신러닝 모델을 개발하고 실행하기

코드를 미분하는 이유는 그것이 stochastic gradient descent가 작동하는 메커니즘이고, inference에 쓸 weight를 만들도록 모델을 최적화하는 방법이기 때문이다. 다만 Babylon은 머신러닝 전용이 아니다. 타입 안전한 SQL 문을 표현해 데이터베이스에서 실행하거나, "약간 미쳤다면" eBPF 프로그램을 작성해 Linux 커널에서 돌리거나, 그냥 Java 코드를 변환하는 데도 쓸 수 있다 [21:03].

![Inferior choices 슬라이드](../slides/09_rL3sWS_8b-g/21m35s.jpg)

현재 상황은 "Inferior choices"라는 슬라이드로 정리된다 [21:35]. 개발자가 작성하기를 바라는 코드와 실제로 작성해야 하는 코드 사이에 불일치가 있고, 플랫폼이 제공하는 선택지는 모두 열등하다.

- Java 코드의 text block 안에 non-Java 코드를 넣는다
- Java 코드나 non-Java 코드를 모델링하는 자료구조를 만들어 내는 지루한 Java 코드를 작성한다
- Java 코드를 들여다보기 위해 unsafe하거나 지원되지 않거나 부적절한 메커니즘(JDK 내부를 찔러보는 방식)을 쓴다

반면 타입 안전하고, 테스트 가능하고, 메서드를 호출할 수 있으며, GPU 코드를 "표현"할 수 있는 평범하고 portable한 Java 코드를 작성할 수 있다면 매우 매력적이다. 두 가지 이점이 있다.

- 규모의 경제: Java 개발자가 암묵적으로 CUDA 개발자가 된다
- 투자 보호: 멀티 벤더 하드웨어 경쟁이 치열해지는 상황에서 Java에 대한 투자가 보호된다

## 공통점: 외부 프로그래밍 모델로의 번역 [22:07]

이 고통스러운 사례들의 공통점은 Java 코드를 "외부(foreign) 프로그래밍 모델"의 코드로 번역해야 한다는 것이다. 외부 프로그래밍 모델이란 Java 명세에 따른 Java 프로그래밍 모델이 아닌 모든 것이다. 예를 들어 Java 코드를 GPU 코드로 번역할 때, 모든 Java 코드가 GPU 코드로 표현될 수 있는 것은 아니다. 그래서 번역은 부분적이며, 번역기는 Java가 아닌 GPU 프로그래밍 모델을 알고 있어야 한다.

번역에는 두 방향이 있다.

- Java 코드에서 JVM 위에서 도는 Java 코드로: 예를 들어 Java 코드를 미분 가능한 Java 코드로 바꾸는 자동 미분
- Java 코드에서 외부 런타임에서 도는 외부 코드로: CUDA 플랫폼에서 도는 GPU 코드나 ONNX 모델

Project Babylon은 이런 사례들을 위한 진통제(analgesic)다 [23:12]. 슬라이드 문구로는 "사용자가 외부 프로그래밍 모델용 코드를 Java 코드로 작성할 수 있게 하고, 도구가 그것을 자동으로 검증하고 변환해 외부 런타임에서 실행할 수 있게 한다." 이어지는 슬라이드는 이를 네 단계로 풀어 쓴다 [23:25].

1. Java 플랫폼을 올바른(right) 기능으로 강화해서
2. Java 개발자가 GPU 라이브러리를 쉽게 만들 수 있게 하고
3. 그 라이브러리로 다른 Java 개발자가
4. portable한 Java 코드를 개발해 GPU에서 실행할 수 있게 한다

## Babylon part 1: code reflection [23:35]

Babylon의 첫 번째 부분은 올바른 플랫폼 기능, 즉 code reflection으로 Java의 동적 능력을 강화하는 것이다. 슬라이드 내용은 다음과 같다.

- 메서드와 lambda 표현식의 Java 코드에 런타임에(그리고 나중에는 컴파일 타임에도) 접근하는 표준 방법
- Java 코드를 기호적으로 표현하는 표준 방법인 Java code model. 외부 프로그래밍 모델의 외부 코드로 번역하기에 적합하다

code reflection은 기존 reflection을 확장해 lambda 표현식과 메서드의 코드 내부까지 들여다볼 수 있게 한다. code model은 abstract syntax tree와 비슷하다.

![Code reflection은 Swiss Army knife이자 Archimedes의 지렛대](../slides/09_rL3sWS_8b-g/24m40s.jpg)

이렇게 설명하면 사람들은 "멋진데 어디에 쓰나?"라며 고개를 갸웃한다. 발표자의 답은 Swiss Army knife다 [24:14]. GPU 코드나 ONNX 모델 같은 예시를 들 수 있지만, 직접 써 보는 사람들이 발표자보다 훨씬 많은 용도를 찾아낼 것이다. 또 하나의 비유는 Archimedes의 지렛대다. 적절한 도구가 있으면 세상을 움직일 수 있듯, code reflection은 원하는 일을 하게 도와주는 빌딩 블록이다.

![Project Panama is to foreign libraries as Project Babylon is to foreign programming models](../slides/09_rL3sWS_8b-g/24m45s.jpg)

Panama와 Babylon은 합쳐졌을 때 부분의 합보다 크다. 키노트에서 말했듯 "Project Panama가 외부 라이브러리에 대한 것이라면, Project Babylon은 외부 프로그래밍 모델에 대한 것"이다. 이 둘을 결합해 GPU 라이브러리 지원과 실험적인 ONNX 지원이 동작한다.

## Babylon part 2: Heterogeneous Accelerator Toolkit (HAT) [25:19]

두 번째 부분은 code reflection이 실제로 쓸모 있고 목적에 맞는다는 것을 증명하는 일이다. 그래서 Java GPU 라이브러리인 HAT를 만들고 있다.

![Project Babylon part 2, HAT 슬라이드](../slides/09_rL3sWS_8b-g/25m30s.jpg)

- portable한 Java 코드를 작성하고, CPU에서 디버깅하고, GPU에서 실행한다
- code reflection으로 Java 코드를 외부 GPU 코드로 번역한다
- Panama의 Foreign Function & Memory로 외부 GPU 컴파일러와 GPU 런타임을 호출한다

발표자는 CPU에서 디버깅할 수 있다는 점을 큰 의미로 본다. 오늘날 GPU 런타임 지원에서 CPU 디버깅은 일반적이지 않고, GPU에서 직접 디버깅하는 것은 정말 어렵다. 또한 GPU 하드웨어 간에도 cross-platform이 될 수 있다.

## Code reflection JEP의 현재 상태 [26:10]

![JEP draft: Code reflection (Incubator)](../slides/09_rL3sWS_8b-g/26m10s.jpg)

code reflection은 이제 JEP 초안으로 공개되어 있다. 슬라이드에 보이는 정보는 다음과 같다.

| 항목 | 값 |
|---|---|
| 제목 | JEP draft: Code reflection (Incubator) |
| Owner | Paul Sandoz |
| Type / Scope | Feature / JDK |
| Status | Submitted |
| Component | core-libs |
| Discussion | babylon-dev at openjdk.org |
| Effort / Duration | L / L |
| Reviewed by | Adam Sotona, Gary Frost, Juan Fumero, Maurizio Cimadamore |
| Created / Updated | 2025/06/30 / 2026/03/03 |
| Issue | 8361105 |

Summary: core reflection API를 강화해 Java 코드를 모델링하고, Java 코드의 모델을 만들고 변환하며, 메서드와 lambda 표현식 안의 Java 코드 모델에 접근할 수 있게 한다. 라이브러리는 이를 이용해 Java 코드를 분석하고, GPU에서 코드로 실행하는 것처럼 그 도달 범위를 넓힐 수 있다. incubating API다.

현재 Submitted 상태이며 몇 주 안에 Candidate로 넘어가 릴리스 타깃을 정할 수 있기를 기대한다. PR 리뷰를 위해 코드를 정리하는 중이다. 정확한 시점은 말할 수 없고 "준비되면 준비된다"고 하지만 가까워졌다고 한다. incubator로 들어가면 API를 바꿀 권리는 유지하면서 6개월마다 빠르게 반복 개선할 것이고, 지금보다 훨씬 쉽게 실험할 수 있다. HAT에도 더 단단한 기반이 생긴다. 현재 HAT 코드는 OpenJDK Babylon 저장소 안에 있지만, code reflection이 JDK에 incubate되면 HAT는 별도 저장소로 분리되어 더 뚜렷한 정체성을 갖게 될 것이고, HAT의 발전과 외부 실험도 가속되기를 기대한다 [26:24].

## 데모 1: Java shader toy [27:30]

데모는 두 가지다. Java shader toy, 그리고 code reflection으로 Java 코드를 변환하기. 발표자는 "계획 없이 즉흥으로 하겠다"고 말한다.

![TruchetShader를 HAT 백엔드로 GPU에서 실행하는 화면 (FPS 200)](../slides/09_rL3sWS_8b-g/28m15s.jpg)

첫 번째는 키노트에서 보여준 TruchetShader다. Java로 작성한 shader가 노트북 GPU에서 실행된다. 화면 상단에 FPS, Shader Time(ms), 실행 백엔드 선택 드롭다운이 있다. 내부적으로는 Java 코드를 OpenCL C99 코드로 번역해 GPU에서 실행한다. Activity Monitor로 보면 CPU도 GPU도 크게 부담받지 않고 노트북이 뜨거워지지도 않는다.

백엔드를 바꿔 가며 비교한 결과는 다음과 같다 [28:29].

| Shader | HAT (GPU) | Java 멀티스레드 (CPU) | Java 단일 스레드 |
|---|---|---|---|
| TruchetShader | 약 140~200 FPS (shader time 5~7ms) | 약 25 FPS (shader time 39ms) | 약 2 FPS |
| IntroShader | 200 FPS 이상 | 약 2 FPS | - |
| JuliaShader (프랙탈) | 부드럽게 실행(발표자 설명) | 훨씬 느림 | - |
| GalaxyShader | 부드럽게 실행(발표자 설명) | 1~2 FPS로 떨어질 것(발표자 예상) | - |
| SeaScapeShader (ray tracing 계열) | 약 30 FPS (캡처 순간 29 FPS, shader time 34ms) | 프레임당 3초 이상 | - |

수치는 발표자의 말과 화면 상단 카운터를 함께 옮긴 것이다. 백엔드 드롭다운에는 `HAT`, `Java MT`(멀티스레드) 같은 항목이 있고, 캡처된 카운터 값은 다음과 같다.

- TruchetShader, `Java MT`: FPS 20/24/27, shader time 49/41/37ms [29:10~29:30]
- IntroShader, `HAT`: FPS 100, shader time 10ms (실행 직후 캡처) [29:50]
- IntroShader, `Java MT`: FPS 2, shader time 364ms [30:00]
- SeaScapeShader, `HAT`: FPS 29, shader time 34ms [31:15]

다만 캡처된 화면 중 JuliaShader와 GalaxyShader는 백엔드가 HAT로 표시된 상태에서 FPS 2, shader time 421ms/442ms가 찍힌 순간도 있어서, 이 두 shader의 정확한 GPU 수치는 영상만으로 확정하기 어렵다.

TruchetShader의 멀티스레드 CPU 결과 25 FPS에 대해 발표자는 "HotSpot은 CPU에서 Java 코드를 컴파일하는 데 정말 뛰어나다"며 앞으로 더 좋아질 것이라고 말한다. Truchet shader는 1 FPS까지 떨어질 만큼 계산량이 크지는 않지만, 중요한 것은 CPU에서 실행하고 디버깅할 수 있다는 점이다. 문제가 있으면 한 단계씩 실행하며 데이터를 볼 수 있고, 같은 코드를 GPU에서 호환되게, 같은 동작으로, 훨씬 빠르게 실행할 수 있다. IntroShader는 계산량이 훨씬 커서 CPU에서는 2 FPS 정도이며, CPU 구현은 아직 최적화하지 않았지만 나중에 개선할 수 있을 것이라고 한다.

![GalaxyShader 실행 화면](../slides/09_rL3sWS_8b-g/30m35s.jpg)

GalaxyShader는 Gary Frost가 데모를 위해 막 완성한 것이다 [30:37]. 가장 복잡한 SeaScapeShader는 GPU에서 ray tracing 비슷한 방식으로 파도 효과를 렌더링하며 약 30 FPS가 나오지만, 렌더링에 아직 문제가 있어 수평선 색이 제대로 나오지 않는다고 설명한다.

shader 코드 자체는 평범한 Java 메서드들이다 [31:40]. OpenGL Shading Language의 `vec2`, `vec3`, `vec4`에 대응하는 타입을 Java로 표현해 수학 코드를 작성한다. GLSL이라면 연산자로 썼을 부분이 `mul`, `sub`, `floor`, `fract` 같은 정적 메서드 호출로 바뀌고, 원래 GLSL 식은 주석으로 남아 있다.

```java
public class TruchetShader {
    public static vec2 pattern(vec2 p, float sc) {
        // vec2 uv = p;

        //vec2 id = floor(p*sc);
        vec2 id = floor(mul(p, sc));
        //p = fract(p*sc)-.5;
        p = sub(fract(mul(p, sc)), .5f);

        float rnd = hash21(id);

        // turn tiles
        if (rnd > .5f) {
            p = mul(p, r90);
        }
        ...
    }
```

`vec2` 같은 타입은 HAT의 `hat.types` 패키지에 자동 생성된("Auto generated DO NOT EDIT") interface다 [32:05]. 화면에 보인 정의는 다음과 같다.

```java
package hat.types;

// Auto generated DO NOT EDIT

public interface vec2 extends IfaceValue.vec {
    Shape shape = Shape.of(JavaType.FLOAT, 2);   // lanes: 2
    float x();
    float y();

    /*
    This allows us to add this type to interface mapped segments
    */
    interface Field extends vec2 {
        void x(float x);
        void y(float y);
        default vec2 of(float x, float y) {
            x(x);
            y(y);
            return this;
        }

        default vec2 of(vec2 vec2) {
            of(vec2.x(), vec2.y());
            return this;
        }
    }
}
```

TruchetShader의 진입점과 kernel, 실행 코드는 다음과 같다 [32:25~32:55].

```java
public class TruchetShader {
    public static vec4 createPixel(vec2 fres, float ftime, vec2 fmouse, vec2 fragCoord) {
        ...
        // Output to screen
        color = pow(color, vec3(.4545f));
        return normalize(vec4(color, 1.0f));
    }

    @Reflect
    public static vec4 mainImage(Uniforms uniforms, vec4 fragColor, vec2 fragCoord) {
        return createPixel(vec2(uniforms.iResolution().x(), uniforms.iResolution().y()), uniforms.iTim...);
    }

    @Reflect
    public static void penumbra(@MappableIface.RO KernelContext kc, @MappableIface.RO Uniforms uniform...) {
        int width = (int) uniforms.iResolution().x();
        int height = (int) uniforms.iResolution().y();
        var fragColor = mainImage(uniforms, vec4.vec4(0f), vec2.vec2((float) (kc.gix % width), ...));
        f32Array.array(kc.gix * 3, fragColor.x());
        f32Array.array(kc.gix * 3 + 1, fragColor.y());
        f32Array.array(kc.gix * 3 + 2, fragColor.z());
    }

    @Reflect
    public static void compute(final ComputeContext computeContext, @MappableIface.RO Uniforms uniform...) {
        computeContext.dispatchKernel(NDRange.of1D(gsx...),
                (@Reflect Kernel) KernelContext kc -> penumbra(kc, uniforms, image));
    }

    private static void update(Accelerator acc, Uniforms uniforms, F32Array f32Array, int width, int h...) {
        acc.compute((@Reflect Compute) ComputeContext cc -> compute(cc, uniforms, f32Array, width, height));
    }

    static void main(String[] args) {
        var acc = new Accelerator(MethodHandles.lookup(), Backend.FIRST);
        var shader = ShaderViewer.of(acc, TruchetShader.class, 1024, 1024);
        shader.startLoop((Uniforms uniforms, F32Array f32Array) ->
                update(acc, uniforms, f32Array, shader.view.getWidth(), shader.view.getWidth()));
    }
}
```

`Accelerator`가 백엔드를 고르고, `acc.compute(...)`에 넘긴 compute 메서드가 `dispatchKernel`로 1차원 NDRange에 kernel(`penumbra`)을 띄운다. kernel은 전역 인덱스 `kc.gix`로 자기 픽셀 좌표를 계산해 `mainImage`를 호출하고, 결과 RGB를 `F32Array`에 쓴다. `@Reflect`가 붙은 메서드와 lambda가 code reflection으로 GPU 코드 번역 대상이 된다.

Valhalla가 들어오면 이런 vector 타입을 value class 기반 numeric 타입으로 만들 수 있고, 그러면 가비지가 줄어 CPU에서도 더 효율적으로 실행될 수 있을 것이다. Valhalla와 함께 탐구해 볼 흥미로운 실험이라고 한다. 파일 하단의 kernel이 `mainImage`를 호출해 픽셀을 렌더링하며, shading 언어 모델처럼 시간과 마우스 움직임도 이해한다. GalaxyShader도 루프가 있는 평범한 Java 코드다.

발표자는 이 데모가 시각적이고 손에 잡히는 피드백을 준다는 점을 좋아한다. 어릴 때 무언가를 바꾸면 화면이 바로 바뀌는 피드백을 좋아했던 것처럼, Java와 약간의 수학을 배우는 사람들에게 좋은 교육 도구가 될 수 있겠다고 말한다. 이 코드는 오픈소스이며 누구나 빌드해서 실행할 수 있다 [33:47]. 실행 명령은 `java @.toy shade.shaders.TruchetShader` 같은 형태였다.

## 데모 2: code reflection으로 Java 코드 변환하기 [33:55]

두 번째 데모는 평범한 lambda 표현식에서 시작한다.

```java
void main() throws Throwable {
    IntBinaryOperator o = (int a, int b) -> a + b;
}
```

code reflection 없이 이 lambda의 코드에 접근하려면 bytecode를 뒤져서 javac가 lambda를 bytecode로 컴파일하는 번역 전략을 이해하고 역공학해야 한다. 가능은 하지만 고된 일이다. code reflection을 쓰면 다음과 같이 된다 [34:52].

1. lambda에 `@Reflect` 어노테이션을 붙인다.
2. `Op.ofLambda(o)`로 quoted model을 얻는다. reflect 불가능한 lambda일 수 있어서 `Optional`을 반환하므로 `orElseThrow()`를 호출한다.
3. `.op()`로 code model(`JavaOp.LambdaOp`)을 꺼낸다.
4. `toText()`로 출력한다. 출력에는 `System.out.println` 대신 `IO.println`을 쓴다.

출력은 메모리 안의 트리를 대략 사람이 읽을 수 있는 텍스트로 표현한 것으로, 디버깅과 테스트용이다. lambda 파라미터에서 `a`와 `b` 값을 load하고 두 값으로 `add`를 하는 구조를 따라갈 수 있다. 화면에 보인 출력 일부는 `%6 : java.type:"int" = var.load %4 @loc="7:41";`, `%7 : java.type:"int" = add %5 %6 @loc="7:37";`, `return %7 @loc="7:27";` 같은 형태였고, 디버깅까지 전달할 수 있는 줄 번호 정보(`@loc`)도 포함된다. 이는 Java 언어 구성 요소를 트리로 어떻게 모델링할지에 대한 설계 작업이다. 오늘날 javac의 AST와 비슷하지만 현대 컴파일러가 작동하는 방식의 특징을 더 받아들이려 한다 [35:53].

다음은 변환이다. 암묵적인 return 문 바로 앞에 `"Hello!"`를 출력하는 문장을 넣는다. 변환된 code model을 출력하고, 그것을 bytecode로 변환해 실행한다. bytecode generator는 code model을 받아 bytecode를 생성하고 hidden class로 감싸 호출용 method handle을 노출한다. 이를 인자 1, 2로 호출한다 [37:01]. 화면의 코드는 다음과 같다.

```java
void main() throws Throwable {
    @Reflect
    IntBinaryOperator o = (int a, int b) -> a + b;

    Quoted<JavaOp.LambdaOp> oQuotedModel = Op.ofLambda(o).orElseThrow();
    JavaOp.LambdaOp lop = oQuotedModel.op();
    IO.println(lop.toText());

    JavaOp.LambdaOp transformedLop = lop.transform(CodeContext.create(), (Builder b, Op op) -> {
        if (op instanceof CoreOp.ReturnOp rop) {
            Op.Result c = b.op(CoreOp.constant(J_L_STRING, "Hello!"));
            b.op(JavaOp.invoke(
                    MethodRef.method(IO.class, "println", void.class, Object.class),
                    c));

            b.op(rop);
        } else {
            b.op(op);
        }
        return b;
    });
    IO.println(transformedLop.toText());

    MethodHandle h = BytecodeGenerator.generate(MethodHandles.lookup(), transformedLop);
    int r = (int) h.invokeExact(1, 2);
}
```

실행하면 "Hello!"가 출력되고, 변환된 code model에는 return 직전에 상수 문자열을 인자로 `IO.println`을 호출하는 연산이 추가되어 있다. 발표자는 `main` 메서드만 있고 클래스 선언이 없는 compact source file 문법을 쓰고 있다는 점도 언급한다.

변환 API는 아직 개선 중이며, 여기서 보인 것은 저수준 버전이다 [38:07]. 핵심 원리는 다음과 같다.

- code model은 immutable 트리다. 수정할 수 없으므로 기존 모델에서 새 모델을 만들려면 변환해야 한다.
- 변환은 building과 traversal을 결합한 구조이고, Class-File API와 비슷한 설계다.
- 입력 모델의 모든 요소를 순회하며 각 요소에 "복사할까, 버릴까, flatMap 스타일로 바꿀까"를 묻는다. builder가 그 역할을 한다.
- 이 예에서는 "return 문을 모델링하는 연산인가?"를 확인해, 맞으면 `IO.println` 호출을 만드는 작은 코드 조각을 추가한 뒤 return 문 자체를 추가한다. 아니면 그대로 복사한다.

더 복잡한 버전은 "Hello"뿐 아니라 메서드가 반환할 값도 출력한다 [39:12]. 실행하면 `1 + 2`의 결과인 3이 출력된다. `IO.println`에는 `int`를 받는 오버로드가 없고 `Object`를 받는 메서드만 있으므로, 먼저 `int`를 `Integer`로 boxing한 뒤 인자로 넘기는 연산이 변환 결과에 보인다. "Hello!" 출력 코드 뒤에 추가된 부분과 변환된 모델 출력은 다음과 같다 [39:45].

```java
Op.Result box = b.op(JavaOp.invoke(
        MethodRef.method(Integer.class, "valueOf", Integer.class, int.class),
        b.context().getValue(rop.returnValue())));
b.op(JavaOp.invoke(
        MethodRef.method(IO.class, "println", void.class, Object.class),
        box));

b.op(rop);
```

```text
lambda @loc="16:27:file:///.../babylon-test/src/main/java/p/Demo3.java" @lambda.isReflectable=true (%0 : java.type...
    %2 : java.type:"int" = add %0 %1 @loc="16:37";
    %3 : java.type:"java.lang.String" = constant @"Hello!";
    invoke %3 @java.ref:"java.lang.IO::println(java.lang.Object):void";
    %4 : java.type:"java.lang.Integer" = invoke %2 @java.ref:"java.lang.Integer::valueOf(int):java.lang.Integer";
    invoke %4 @java.ref:"java.lang.IO::println(java.lang.Object):void";
    return %2 @loc="16:27";
```

변환 때 원래 값(`rop.returnValue()`)을 새 모델의 값으로 찾기 위해 `b.context().getValue(...)`로 입력 모델과 출력 모델 사이의 값 매핑을 조회한다는 점이 눈에 띈다.

가장 강력한 방법은 그 다음이다 [40:15]. 사실 원하는 것은 `IO.println("Hello")`를 호출하고 정수 값을 출력하는 코드인데, 이를 code model 트리를 조립하는 방식으로 직접 쓰는 대신 그 코드를 평범한 Java 메서드로 작성한다. 그리고 lambda를 reflect한 것처럼 그 메서드도 reflect해서 얻은 code model을 변환 과정에서 inline한다. 트리를 직접 만드는 대신 컴파일러가 이미 알고 있는 방식으로 모델을 만들게 하고 그것을 inline하는 것이다. 화면의 코드는 다음과 같다 [40:55~41:45].

```java
void main() throws Throwable {
    @Reflect
    IntBinaryOperator o = (int a, int b) -> a + b;

    Quoted<JavaOp.LambdaOp> oQuotedModel = Op.ofLambda(o).orElseThrow();
    JavaOp.LambdaOp lop = oQuotedModel.op();
    IO.println(lop.toText());

    CoreOp.FuncOp pModel = Op.ofMethod(Holder.class.getDeclaredMethod("p", int.class...
    JavaOp.LambdaOp transformedLop = lop.transform(CodeContext.create(), (Builder b, Op op) -> {
        if (op instanceof CoreOp.ReturnOp rop) {
            Inliner.inline(b, pModel, List.of(b.context().getValue(rop.returnValue())),
                    (Builder _, Value _) -> {
                    });
            b.op(rop);
        } else {
            b.op(op);
        }
        ...
    });
    IO.println(transformedLop.toText());
    IO.println(SSA.transform(transformedLop).toText());

    MethodHandle h = BytecodeGenerator.generate(MethodHandles.lookup(), transformedLop);
    int r = (int) h.invokeExact(1, 2);
}

static class Holder {
    @Reflect
    static void p(int v) {
        IO.println("Hello!");
        IO.println(v);
    }
}
```

`Holder.p`의 code model을 `Op.ofMethod`로 얻어 `Inliner.inline`으로 return 직전에 끼워 넣고, lambda의 반환값을 `p`의 인자로 연결한다. 출력에는 `invoke %4 @loc="42:9" @java.ref:"java.lang.IO::println(java.lang.Object):void";`처럼 `Holder.p` 쪽 소스 위치(42행)가 그대로 붙은 연산이 들어가 있다. 결과는 이전과 같다. 이런 작은 빌딩 블록들을 실험하면서 계속 발견하고 있으며, 이것이 매우 유용할 것이라고 본다.

마지막으로 코딩 어시스턴트 활용을 권한다 [41:18]. 코딩 어시스턴트에 Babylon 저장소를 가리키게 하면 무엇을 해야 할지 놀라울 만큼 잘 알아낸다. reflectable lambda를 만들어 달라고 할 수 있고, 변환까지 잘할지는 모르지만 변환을 생성해 달라고 요청할 수도 있다. 왜 그렇게 생성했는지 설명을 요구하면 학습 도구로도 쓸 수 있다. 직접 써 보고 무엇이 잘 되는지 피드백을 달라고 요청한다.

## Q&A [42:20]

**Q. 데모에서 scope가 JDK로 표시되던데, `@Reflect` 어노테이션 같은 것은 Java SE 범위여야 하지 않나?**

A. 좋은 질문이다. incubator이므로 scope는 JDK다. 데모에 쓴 `@Reflect` 어노테이션은 reflectable lambda를 표시하는 최종 방식이 아니다. 언어를 바꾸지 않고 할 수 있는 현재 최선의 방법일 뿐이다. 첫 incubator에서 언어를 바꾸고 싶지 않은데, 어떻게 바꾸는 게 최선인지 아직 모르기 때문이다. 이 부분은 더 고민이 필요하다. 사람들 손에 일찍 쥐여 주기 위해 JDK scope로 두었고, 제대로 정리되면 미래에는 SE scope가 될 것이다.

**Q. training에서 미분과 back propagation이 어렵다고 했는데, 계산량 때문인가 계산의 종류 때문인가?** [44:31]

A. 계산상의 어려움을 말한 것은 아니었다. 적절한 기술이 없는 사람이 구현하기 어려운 문제라는 뜻이었다. 기호적 트리가 있다면 forward mode 자동 미분은 어렵지 않다. 진짜 어려운 것은 reverse mode 자동 미분이다. reverse mode는 파라미터가 n개일 때 n번 순회할 필요가 없어서 계산상 더 효율적이고, 파라미터가 엄청나게 많은 머신러닝 모델에서는 forward mode가 확장되지 않기 때문에 reverse mode를 쓴다. 이를 올바르게 구현하는 것이 복잡하다. Java에서는 아직 아무도 해내지 못했고, PyTorch는 나름의 방식으로 했다. PyTorch의 native 부분을 재사용할 수도 있겠지만, 이걸 작성할 수 있는 사람은 지구상에 많지 않다.

Swift for TensorFlow 사례도 든다 [45:35]. Swift는 내부의 AST 모델을 TensorFlow용 Protobuf로 번역해 Swift 프로그램에 내장했는데, 이는 Babylon과 비슷한 접근이다. 하지만 자동 미분을 언어 자체, 즉 명세에 넣었고, 이는 autodiff 전문가가 아닌 언어 관리자들에게 앞으로 악몽이 된다. 결국 복잡성은 구현하고 유지보수하는 방법을 이해하는 데 있다. 대규모 모델 training의 복잡성은 본인이 경험이 많지 않아 잘 모르겠다고 덧붙인다.

**Q. Java 생태계에서 PyTorch나 TensorFlow 같은 것을 네이티브로 만들어야 하는 이유는? 결국 GPU에서 돌고 GPU가 이해하는 코드로 변환되어야 하는데, "Java torch"가 주는 이점은?** [46:41]

A. 적절한 사람들이 붙는다면 장기적으로 Python보다 더 유지보수하기 좋고 더 잘 확장되는 머신러닝 라이브러리를 만들 수 있다고 본다. 아무도 믿지 않겠지만 그렇게 생각한다. Apache Spark나 Lucene처럼 Java 생태계는 대규모로 확장하는 방법을 알고 있고, 이를 training에도 적용할 수 있다. Java로 모델을 읽기 쉽고 유지보수하기 좋게 표현할 수 있다면 모델 작성과 테스트가 쉬워지고, 적절한 입력이 있으면 대규모로 실행하고 학습시키기도 쉬워진다. 더 작은 데이터로 더 작은 모델을 학습시키고 실행하는 일을 사람들 손에, 특히 이 분야를 배우는 사람들에게 쥐여 주는 것도 가능해진다. Python과 같은 게임을 하되 더 잘하려는 것이고, 그러면 플랫폼 전체가 성장한다.

**Q. GPU와의 데이터 전송은 어떻게 관리되나? 자동인가, 전송 시점을 제어할 수 있나?** [48:52]

A. 자세한 내용은 HAT 관련 다른 세션을 들으라고 권하면서, 높은 수준에서 설명한다. HAT는 데이터 전송을 영리하게 처리한다. 데이터를 GPU에 계속 둬야 하면 거기에 둔다. HAT는 code reflection을 두 가지로 쓴다. 하나는 kernel을 번역하는 것이고, 다른 하나는 kernel이 어떻게 호출되는지 분석해 kernel 사이의 데이터 이동을 파악하고 최적화하는 것이다. 질문자가 그것이 성능의 핵심이라고 하자 발표자는 동의하며, 덕분에 shader 데모처럼 평범하게 조합된 프로그램을 코딩 스타일을 타협하지 않고 작성할 수 있다고 답한다.

## 정리

- agent와 agentic AI는 HTTP, JSON, 프로세스 실행 같은 기존 소프트웨어 엔지니어링의 조합이다. Java는 지금도 이 일에 훌륭하며, 문자열 처리(String Template 재도입 가능성)나 Process API 같은 작은 개선이 체감 효과를 키운다.
- 30년간 호환성을 지키며 쌓인 Java의 "compressed insight"는 context가 제한된 LLM과 agent에게 유리한 도구다. 다만 LLM이 어떤 언어를 선호하는지에 대한 정량적 근거는 아직 부족하다는 점을 발표자도 인정한다.
- inference는 HTTP client, Panama FFM(ONNX Runtime), Vector API(CPU 구현), Valhalla(float16 등 numeric 타입과 flat 배열), Detroit(Python 연동)로 선택지가 늘고 있다.
- training과 GPU 프로그래밍의 핵심 장벽은 "Java 코드를 외부 프로그래밍 모델로 번역하기"다. Babylon의 code reflection은 이를 위한 범용 빌딩 블록이며, JEP draft(Incubator, JDK-8361105)가 Submitted 상태다.
- HAT는 같은 Java 코드를 CPU에서 디버깅하고 GPU에서 실행하게 해 준다. shader 데모에서 같은 코드가 GPU에서는 수십~200 FPS, CPU 멀티스레드에서는 수 FPS 수준으로 실행되었다.
- code reflection을 직접 써 보려면 Babylon 저장소와 코딩 어시스턴트를 함께 활용해 보고 피드백을 보내라는 것이 발표자의 권고다.
