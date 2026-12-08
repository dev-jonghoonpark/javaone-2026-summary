---
index: 9
id: rL3sWS_8b-g
title: "How does Java fit into the world of AI—and how can it become an even better fit?"
title_ko: "Java는 AI 세계에 어떻게 들어맞는가, 그리고 어떻게 더 잘 맞게 될 수 있는가"
speakers: ["Paul Sandoz (Oracle)"]
type: talk
category: ai
tags: ["AI", "Project Babylon", "Code Reflection", "HAT", "Panama", "Valhalla", "GPU", "Agentic AI"]
tldr: "Paul Sandoz는 AI를 training, inference, agent, agentic의 네 층으로 나누고, agent 계층은 Java로 이미 쉽지만 inference와 training은 Panama, Valhalla, 그리고 code reflection 기반 Babylon/HAT 같은 범용 빌딩 블록으로 고통을 줄여야 한다고 주장한다."
---

## 한눈에 보기
Java Platform Group 아키텍트 Paul Sandoz가 Java와 AI의 관계를 바라보는 자신의 사고 틀을 제시한 세션이다. agentic AI가 소프트웨어 개발의 필수 도구가 될 것이라는 전제에서 출발해, Java는 30년간 패러다임 전환에 적응해 왔고 플랫폼에 응축된 "compressed insight"가 LLM에게 오히려 연료가 된다고 말한다. AI를 네 계층으로 분해하면 agent/agentic은 기존 소프트웨어 엔지니어링으로 충분히 Java에서 쉽게 만들 수 있지만, inference와 training은 아직 고통스럽다. 이를 줄이기 위한 핵심 빌딩 블록으로 Project Babylon의 code reflection과 Heterogeneous Accelerator Toolkit(HAT)을 소개하고 GPU shader와 code model 변환 데모를 보여준다.

## 주요 내용
### 변화와 적응: 30년의 compressed insight [00:00]
- "Adapt or perish"(H.G. Wells), "Adapt or die"(Andy Grove)를 인용하며, Mark Reinhold의 2018년 발표 "Change is the only constant"를 언급한다.
- 객체지향, 인터넷, 웹, 오픈소스, 모바일/클라우드 같은 단절적 변화 속에서 Borland, Netscape, Sun, Compaq, DEC는 사라졌지만 Java는 적응했다.
- Steve Yegge의 블로그 "Software Survival 3.0"에서 "crystallized cognition", "insight density"라는 표현을 빌려, JVM과 Java 명세, 생태계가 30년간 같은 의미로 동작해 온 점을 강조한다. Python 2→3 같은 분열을 하지 않았다.
- LLM으로 Java 플랫폼을 재합성하는 것은 무의미하다. OpenJDK는 "git clone 한 번이면" 된다. LLM은 응축된 통찰을 담은 도구를 선호하며, 컨텍스트에는 한계가 있으므로 좋은 도구를 쓰는 편이 낫다.

### AI의 네 계층 [10:30]
- training(막대한 데이터/연산), inference(총량으로는 training보다 더 많은 연산을 쓰게 될 것), agent(LLM·도구·정보원 오케스트레이션), agentic(동적 컨텍스트를 가진 agent 조합, 코딩 도구 등)으로 나눈다.
- x축을 "Java 플랫폼에서의 용이성", y축을 "문제 자체의 난이도"로 놓으면 agent/agentic은 쉽고, inference와 training으로 갈수록 어렵다. 목표는 곡선 전체를 쉬운 쪽으로 옮기는 것이며, 가장 큰 이동 여지는 inference와 training에 있다.

### Agent와 Agentic: 이미 Java로 충분하다 [13:40]
- HTTP와 JSON, SSE를 다루는 일반적인 시스템 조합이라 특별한 마법이 없다.
- 개선 후보로 더 나은 문자열 처리(개선된 형태의 string templates 부활 가능성)와 Process API 개선을 든다. 커뮤니티 피드백이 중요하다.
- Java로 라이브러리와 애플리케이션을 만드는 데 agent를 쓰는 것도 정성적으로는 잘 맞아 보이지만, LLM이 어떤 언어를 선호하는지 정량 근거는 부족하다. 빠른 컴파일·테스트 사이클이 중요할 것이라 본다.
- 반농담 챌린지로, 기존 코딩 어시스턴트를 이용해 Java로 더 안전하고 배포·유지보수하기 쉬운 agentic 어시스턴트를 만들고 그것으로 다시 자기 자신을 개발해 보자고 제안한다.

### Inference와 Training을 위한 빌딩 블록 [16:48]
- OpenJDK 프로젝트들은 범용 빌딩 블록을 만드는 공장이다(Babylon, Detroit, Panama, Valhalla).
- inference: JDK HTTP client와 향후 경량 JSON 라이브러리로 원격 호출, Panama FFM으로 ONNX Runtime 실행, Vector API로 CPU 모델 구현, Babylon/HAT로 GPU 실행, Valhalla로 float16 같은 숫자 타입과 flat array 구현, Detroit로 PyTorch 등 Python 생태계를 호출하는 탈출구.
- training이 가장 어렵다. 수학 코드를 미분해야 하고(SGD의 기반), GPU에서 개발·실행하기 어렵다. 현재는 Java 외 코드 삽입, 트리를 직접 조립하는 장황한 코드, JDK 내부를 건드리는 unsafe 방식 같은 열등한 선택지뿐이다.

### Project Babylon과 Code Reflection [22:07]
- 공통 문제는 "Java 코드를 다른 프로그래밍 모델로 번역하는 것"이다. Java에서 Java로(자동 미분), 또는 Java에서 외부 런타임으로(CUDA/OpenCL, ONNX).
- code reflection은 lambda와 메서드의 코드 내부까지 리플렉션하고 이를 code model(AST와 유사한 심볼릭 표현)로 제공한다. 스위스 아미 나이프이자 아르키메데스의 지렛대 같은 범용 도구로, type-safe SQL이나 eBPF에도 응용할 수 있다.
- "Panama가 외부 라이브러리에 해당한다면 Babylon은 외부 프로그래밍 모델에 해당"하며, 둘의 결합으로 GPU와 ONNX 지원이 가능해진다.
- HAT는 이식 가능한 Java 코드를 CPU에서 디버깅하고 GPU에서 실행하게 해 주는 것이 목표다.
- code reflection JEP는 현재 Submitted 상태이며 몇 주 안에 Candidate로 이동할 것으로 기대한다. incubator로 JDK에 들어가면 HAT는 별도 저장소로 분리될 전망이다.

### 데모: Java로 작성한 GPU shader [27:26]
- Java로 작성한 shader를 OpenCL C99로 번역해 GPU에서 실행. 단일 스레드 약 2fps, 멀티스레드 약 25fps(HotSpot의 CPU 컴파일이 매우 우수), GPU에서는 훨씬 빠르다.
- 연산량이 많은 shader는 GPU 200fps 이상 대 CPU 2fps, ray tracing 예제는 GPU 약 30fps 대 CPU 프레임당 3초 이상이었다(Gary Frost 작업).
- 코드는 vec2, vec3 같은 GLSL 대응 타입을 쓰는 평범한 Java 메서드이며, Valhalla value class로 만들면 CPU에서 가비지가 줄 것으로 기대한다. 교육용 도구로도 가능성이 있다.

### 데모: Code Model 조회와 변환 [33:47]
- lambda에서 code model을 꺼내 텍스트로 출력하면 파라미터 로드, add 연산, 라인 번호 정보가 담긴 트리를 볼 수 있다. 바이트코드를 역공학할 필요가 없다.
- code model은 immutable이라 transformer로 새 모델을 만든다. Class-File API처럼 building과 traversal을 결합해 각 요소를 copy/drop/변경한다. return 직전에 `IO.println("hello")`를 삽입하고 바이트코드로 생성해 hidden class와 MethodHandle로 실행했다.
- 별도 메서드를 reflect해서 그 code model을 inline하는 방식으로 트리 조립 코드를 대체할 수 있다.
- 코딩 어시스턴트를 Babylon 저장소에 붙여 학습 도구로 써 보라고 권한다.

### Q&A [42:20]
- 현재 reflect 어노테이션은 incubator용 임시 방식이며 JDK scope다. 언어 변경은 나중에 정해 SE scope로 갈 예정이다.
- training의 어려움은 연산량보다 reverse-mode 자동 미분을 올바르게 구현·유지하는 전문성 문제다. Swift for TensorFlow는 언어 명세에 autodiff를 넣어 유지보수 부담이 컸다.
- Java 기반 ML 라이브러리의 장점: 장기적으로 PyTorch보다 유지보수성과 확장성이 좋은 라이브러리, Spark나 Lucene 같은 확장 경험 활용.
- HAT는 code reflection으로 커널 호출 관계를 분석해 GPU 데이터 이동을 최적화한다.

## 인상적인 포인트
- "The OpenJDK is just a git clone away for a fraction of the price." LLM으로 플랫폼을 재합성하는 것보다 기존 자산을 쓰라는 일침.
- "Project Panama is to foreign libraries as Project Babylon is to foreign programming models."
- 같은 Java shader 코드가 CPU 멀티스레드 2fps, GPU 200fps 이상으로 돌아가는 데모. CPU에서 디버깅하고 GPU에서 실행한다는 가치를 직관적으로 보여줬다.
- 30년간 축적된 Java 플랫폼의 응축된 지식이 "rocket fuel for LLMs"라는 관점.

## 실무 적용 포인트
- agent나 agentic 시스템은 특별한 기술이 아니라 HTTP/JSON 조합이므로, 기존 Java 엔지니어링 역량으로 바로 구축할 수 있다.
- CPU 기반 inference가 필요하면 Panama FFM으로 ONNX Runtime 연동이나 Vector API를 검토하자.
- Babylon 저장소의 code reflection과 HAT 예제를 직접 빌드해 실험하고 피드백을 주자. 코딩 어시스턴트를 학습 보조로 활용하면 좋다.
- 문자열 처리나 Process API처럼 agent 개발 중 겪는 불편을 OpenJDK 커뮤니티에 피드백하면 플랫폼 개선에 반영될 수 있다.
