---
index: 57
id: Wd4Uo5bwaAo
title: "Production-Ready GenAI with Open Models for Java Teams"
title_ko: "Java 팀을 위한 오픈 모델 기반 프로덕션 GenAI"
speakers: ["Brian Benz (Microsoft)"]
type: talk
category: ai
tags: ["Open Models", "LangChain4j", "Ollama", "RAG", "Quantization", "Microsoft Foundry", "Hugging Face"]
tldr: "비용·지연·IP 통제를 이유로 오픈 모델을 쓰려는 Java 팀을 위해, 모델 용어와 선택 기준, JVM과 모델의 메모리 공존, Ollama와 LangChain4j로 로컬 추론·tool calling·RAG 평가를 하는 데모, 그리고 Foundry·Hugging Face·GitHub Models·NVIDIA·Docker Model Runner를 거치는 배포 경로를 훑은 세션."
---

## 개요

발표자 Brian Benz는 Microsoft의 Principal AI Advocate다. ChatGPT 같은 클라우드 LLM으로 시작한 기업들이 점점 자기 모델을 쓰고 싶어 하는 이유, 즉 비용, 지연 시간, 데이터와 IP 통제를 출발점으로 삼는다. 그 위에서 Java 팀이 오픈 모델을 고르고, 애플리케이션에 붙이고, 운영 환경에 올리는 과정을 한 번에 훑는다.

구성은 다음과 같다. 왜 오픈 모델인가(AT&T 사례 포함), 꼭 알아야 할 용어(quantization, GGUF, MoE, TTFT, open source와 open weight 구분), 모델 지형과 선택 기준, 모델 크기와 처리량, JVM과 모델의 메모리 예산, 응답 시간 튜닝을 먼저 다룬다. 이어서 LangChain4j와 Ollama로 로컬 추론과 tool calling을 하고 RAG 파이프라인과 품질 평가를 돌리는 라이브 데모를 보여 준다. 마지막으로 안전 장치(guardrail), Azure 기반 배포 전략, Microsoft Foundry·Hugging Face·GitHub Models·build.nvidia.com·Foundry Local·Docker Model Runner 같은 모델 공급처를 차례로 소개한다. 발표자 스스로 50분 안에 다 못 할 것 같다고 했고, 실제로 후반부 슬라이드 일부는 건너뛰었다.

결론은 단순하다. 품질 기준을 만족하는 가장 작은 모델에서 시작해 필요할 때만 키우고, quantization 같은 기법을 두려워하지 말고, LangChain4j나 Spring AI로 모델과 연동하며, GitHub Models·build.nvidia.com·Docker Model Runner·Foundry로 빠르게 프로토타이핑하라는 것이다. 데모 코드는 GitHub `bbenz/gen-ai-with-open-models` 저장소에 공개되어 있다.

## 왜 기업은 오픈 모델을 택하는가 [01:01]

![Why Enterprises Choose Open Models — Cost Control, Low Latency, IP & Data, Customization](../slides/57_Wd4Uo5bwaAo/01m10s.jpg)

모두 ChatGPT 같은 클라우드 도구로 LLM을 시작했지만, LLM에 익숙해질수록 자기만의 독점적인 용도가 생기고 직접 모델을 다루고 싶은 수요가 커진다. 슬라이드의 요약은 "비용, 지연, 데이터 주권, 지적 재산 같은 중요한 것을 통제하라"다.

- **Cost Control**: 토큰당 API 요금이 없고 인프라 비용을 예측할 수 있다. self-hosted면 청구서도 내가 쥔다.
- **Low Latency**: 온프레미스나 엣지에 배포해 외부 API 왕복이 없고 ms 단위 응답이 가능하다.
- **IP & Data**: 데이터가 네트워크 밖으로 나가지 않는다. 독점 데이터로 fine-tune할 수 있고 컴플라이언스와 주권 요건을 맞추기 쉽다.
- **Customization**: 도메인에 맞게 fine-tune하고 모델 동작을 통제하며 vendor lock-in을 피한다.

슬라이드 하단에는 "Open ≠ inferior — Llama 3.1 405B와 Mistral Large는 여러 벤치마크에서 GPT-4급 모델과 겨룬다"는 문구가 있다.

발표자는 부스에서 받은 질문을 예로 들었다. 개발 과정에서 쌓인 프롬프트와 상호작용 기록을 어떻게 저장하고 활용하느냐는 질문이었다. 그의 답은 오픈 소스 모델을 그 프롬프트들로 학습시키는 것이다. 그러면 "최근에 클라우드에서 쓴 프롬프트들을 모아 더 큰 모델로 새 프롬프트를 만들고, 그걸 다시 내 작은 프롬프트 전용 오픈 모델에 넣는" 식으로 활용할 수 있다.

### AT&T 사례: 오케스트레이션으로 비용 90% 절감 [02:04]

VentureBeat 기사 "8 billion tokens a day forced AT&T to rethink AI orchestration — and cut costs by 90%"(2026년 2월 26일)를 화면에 띄웠다. AT&T는 하루 80억 토큰을 쓰고 있었다. 이들이 택한 방법은 오케스트레이션이다. LLM 호출이 일어나기 전에 요청이 먼저 router(orchestrator)로 들어가고, 그 안의 에이전트가 이 요청을 LLM에 보내야 할지, 보낸다면 클라우드 LLM인지 로컬 LLM인지를 결정한다.

예를 들어 "내일 날씨가 어때?"라는 질문에 세상의 모든 지식을 담은 LLM이 필요하지는 않다. router가 날씨 사이트로 보내면 된다. 조직 내부 데이터로 학습한 로컬 오픈 모델이 처리할 수 있는 요청은 클라우드의 큰 모델 대신 그쪽으로 보낸다. 이렇게 router를 조합해 비용을 90% 줄였고 지연과 커스터마이징, IP 통제에도 도움이 되었다.

## 오픈 모델 용어 정리 [04:10]

발표자는 자신도 GGUF가 무슨 뜻인지 몰랐다고 털어놓으며 자주 쓰이지만 정확히 알기 어려운 용어를 정리했다.

- **Quantization**: 모델 가중치의 정밀도를 높은 비트(FP32/FP16)에서 낮은 비트(예: 4~8비트)로 줄인다. 정밀도가 조금 떨어지지만 용도에 따라 응답 품질은 비슷하거나 같을 수 있다. 메모리 사용량과 파일 크기가 줄어 큰 모델을 소비자 하드웨어에서 돌릴 수 있다. 학습 없이 추론만 한다면 GPU가 꼭 필요하지 않고 일반 CPU나 ARM 프로세서로도 충분할 때가 있다. 에너지와 공간도 절약된다.
- **GGUF (GPT-Generated Unified Format)**: 가중치, 아키텍처 정보, 메타데이터를 하나의 `.gguf` 파일에 담은 포맷이다. 모델을 내려받으면 보통 이 파일을 받는 것이고, Ollama 같은 도구가 이를 사용한다.
- **MoE (Mixture of Experts)**: 모델을 여러 개의 작은 전문 "expert" 하위 네트워크로 나누는 방식이다. 일종의 샤딩처럼 각 부분이 라우팅, 언어 번역, 수학 계산 등 다른 작업을 맡는다. 큰 모델의 지능(sparse parameters)과 작은 모델의 속도(active parameters)를 함께 얻는다. 연구에 따르면 MoE를 갖춘 quantized 모델은 작업에 따라 큰 모델에 근접한 성능을 훨씬 적은 메모리와 에너지로 낸다.
- **TTFT (Time to First Token)**: 프롬프트를 보낸 뒤 첫 출력 토큰이 돌아오기까지의 지연이다. 만든 사람만 이해하는 벤치마크 이름이 넘쳐나지만, TTFT는 모든 모델에 일관되게 적용되는 지표라 로컬 모델이든 다른 모델이든 성능을 재기에 좋다.

### Open source와 open weight의 차이 [07:18]

둘은 자주 혼용되지만 다르다.

- **Open source 모델**: 학습 데이터, 코드 등 모든 것이 공개되어 완전히 투명하다. 감사(auditing), 재학습, 모델의 완전한 재현이 가능하다.
- **Open weight 모델**: 학습 데이터는 포함하지 않고, 경우에 따라 코드도 없이 가중치(학습된 파라미터)만 제공한다. 로컬 사용과 fine-tuning에는 좋지만 원본 모델을 완전히 재현할 수는 없다. 추론과 fine-tuning에 적합하다.

여기서 추론(inference)은 학습 없이 모델을 그대로 쓰는 것이고, fine-tuning은 기존 모델에 약간의 학습을 더하는 것이다. 모델을 처음부터 다시 만드는 게 아니다. 예를 들어 open weight인 Java 모델에 Java 26 관련 내용을 조금 더 학습시키는 것이 fine-tuning이다.

## 오픈 모델 지형과 모델 선택 [08:20]

주요 오픈 모델 계열로 Llama, Mistral, Phi-3, Google의 Gemma 2, Qwen을 꼽았다. 크기, 강점, 용도, 라이선스가 모두 다르다. 슬라이드 "Open Model Landscape (2025–2026)"의 표는 다음과 같다.

| 모델 계열 | 크기 | 강점 | 라이선스 |
|---|---|---|---|
| Llama 3.x (Meta) | 1B – 405B | 다국어, 코딩, 추론 | Llama 3 Community |
| Mistral / Mixtral | 7B – 8×22B (MoE) | 속도, MoE 효율, 다국어 | Apache 2.0 |
| Phi-3 / Phi-4 (Microsoft) | 3.8B – 14B | 작고 빠르며 의외로 유능 | MIT |
| Gemma 2 (Google) | 2B – 27B | 경량, 다국어 | Gemma License |
| Qwen 2.5 (Alibaba) | 0.5B – 72B | 코딩, 수학, 다국어 | Apache 2.0 / Qwen |

모두 Ollama로 로컬 개발에 쓸 수 있고, Microsoft Foundry나 NVIDIA NIM으로 Azure에 배포할 수 있다. 발표 5일 전에 나와 슬라이드에 넣지 못한 모델로 NVIDIA의 Nemotron 3 Super도 소개했다. 총 120B 파라미터로 목록의 어떤 모델보다 크고, open weight라 추론과 fine-tuning에 쓸 수 있다. 청중이 Ollama로 돌릴 수 있느냐고 묻자 데모 중에 확인했는데, ollama.com에 `nemotron-3-super`로 올라와 있었다. "120B open MoE 모델이며 활성 파라미터는 12B"라는 설명이 붙어 있다.

### 모델 선택 절차 [09:23]

슬라이드의 전제는 "보편적으로 '최고'인 모델은 없고, 특정 워크로드에 가장 맞는 모델이 있을 뿐"이다.

1. 작업(task)을 정의한다. 채팅, 요약, 코드 생성, RAG, 분류 중 무엇인가?
2. 최대 지연, 메모리 예산, GPU 가용성 같은 제약을 정한다.
3. 후보 모델을 **자기 데이터로** 벤치마크한다. 공개 벤치마크는 출발점이지 답이 아니다.
4. quantization을 고려한다. GGUF Q4/Q5/Q8은 품질 손실은 작고 메모리는 크게 줄인다. 그 정도로 충분한지 확인한다.
5. 트레이드오프를 평가한다. 50 tokens/sec로 도는 7B 모델이 5 tokens/sec인 70B 모델보다 내 용도에 나을 수 있다. 작은 모델로 시작해 원하는 결과가 나올 때까지 키우는 것이 가장 좋은 방법이다.
6. 롤백을 계획한다. 모델 버전은 바뀌니 버전을 고정(pin)하고 fallback 설정을 유지한다.

### 무엇을 측정할 것인가 [10:27]

- **품질 지표**: 작업 정확도와 MMLU·GSM8K·HumanEval 같은 벤치마크로 품질 요구사항을 만족하는지 본다. RAG라면 데이터를 제대로 검색해 오는지, 답이 grounded한지(faithfulness)를 본다. 모델 간 비교에 쓸 공통 평가 세트를 만든다. 환각을 유도하는 평가 질문을 따로 만들어 내 모델에서 환각이 생기는지 확인한다. safety·toxicity 점수도 확인한다.
- **성능 지표**: 초당 토큰 수(throughput), TTFT, p50/p95/p99 지연, GPU·CPU 메모리 사용량, 동시 요청 처리량, warm-up 시간(cold start).

## 모델 크기와 처리량 [11:29]

![Model Size vs. Throughput: Practical Guidance](../slides/57_Wd4Uo5bwaAo/11m55s.jpg)

| 구분 | 파라미터 | 용도·특징 | 처리량 | 메모리 |
|---|---|---|---|---|
| Small | 1B–3B | 엣지/모바일, 분류·추출 | CPU에서 ~100+ tok/s | 2–4 GB RAM |
| Medium | 7B–14B | 대부분 작업의 sweet spot, 채팅·RAG·코드 | GPU에서 30–80 tok/s | 8–16 GB VRAM |
| Large | 30B–70B | 고품질·고비용, 복잡한 추론 | GPU에서 10–30 tok/s | 40–80 GB VRAM |
| XL | 70B+ | frontier급 품질, 연구·최고 품질 | 요청당 <10 tok/s | 멀티 GPU 필요 |

파라미터가 늘수록 품질은 올라가지만, 70B 이상은 메모리 사용량 면에서 실제 필요보다 과할 수 있다. 슬라이드 하단 팁이 핵심이다. "품질 기준을 만족하는 가장 작은 모델로 시작하고, 필요할 때만 키워라." 결국 자원을 아끼는 문제다.

## JVM 위에서의 메모리 예산 [12:31]

슬라이드 "Memory Footprints on the JVM"의 메시지는 "모델과 JVM 둘 다 RAM이 필요하니 자원 예산을 계획하라"다.

- 로컬 모델을 호출하는 Java 앱은 머신의 메모리(그리고 CPU·GPU)를 모델 프로세스와 공유한다.
- Ollama는 모델 메모리를 JVM 힙 바깥에서 잘 관리하지만 시스템 RAM을 두고 경쟁하며, 실제로 RAM을 많이 차지한다. 그러면 Java는 느려지지만 LLM 결과는 얻는다. Java 할당과 LLM 할당 사이의 균형을 잡아야 한다.
- 앱의 JVM 힙(`Xmx`) + 모델 상주 메모리 = 전체 예산.
- quantization을 적극 활용한다. FP16 → Q4_K_M으로 바꾸면 메모리는 약 4배 줄고 품질 손실은 약 2%다.
- 예: Llama 3.1 8B를 Q4로 quantize하면 약 4.7GB로, RAM 16GB 노트북에 들어간다.
- 모니터링은 JVM은 jconsole/VisualVM, 모델 메모리는 `ollama ps`로 한다.
- 프로덕션에서는 리소스 한도를 건다(Docker의 `--memory`, K8s의 resource requests).

### 응답 시간 튜닝 [13:00]

슬라이드 제목 아래에는 "지연 튜닝은 단지 더 빠른 모델을 고르는 것이 아니다"라고 적혀 있다.

- **Streaming**: 토큰을 모았다가 한꺼번에 보내지 말고 생성되는 대로 보낸다. 체감 지연이 크게 준다.
- **Prompt caching**: system prompt와 공통 prefix를 캐시해 TTFT를 줄인다. 여러 사람이 같은 질문을 하는 경우도 많다. 앞서 말한 오케스트레이션 계층이 streaming, prompt caching, 캐시 최적화를 맡는다.
- **KV-cache 최적화**: Ollama와 vLLM이 자동으로 관리하며, `num_ctx`를 조정한다.
- **Batch 요청**: 독립적인 질의를 묶어 처리량을 높인다(지연이 중요한 경로는 제외). 매일 반복되는 공통 질문은 배치로 미리 돌려 캐시에 넣어 둔다.
- **Model warm-up**: 시작 시 모델을 preload한다. cold start에는 페널티가 있다. Kubernetes 계열 도구를 비롯해 많은 플랫폼이 0으로 scale down하므로 적절한 시점에 기동할 방법이 필요하다. 반대로 가끔의 cold start를 감수하면 메모리, 에너지, 클라우드 GPU 비용을 아낄 수 있다.
- **Context window 크기 조정**: context가 짧을수록 추론이 빠르다. 안전한 범위에서 잘라낸다.
- **하드웨어 매칭**: CPU 위의 quantized 모델이 활용률 낮은 GPU 위의 full-precision 모델보다 빠를 수 있다.

## LangChain4j로 오픈 모델 연동하기 [14:36]

LangChain4j는 Ollama, vLLM, 그리고 **OpenAI 호환 엔드포인트라면 무엇이든** 지원한다. 이 점이 중요하다. 웹의 모델 제공자들은 대부분 Python 예제만 주지만, 그 Python 코드 속 엔드포인트와 토큰·키를 가져다 LangChain4j Java 코드로 같은 모델에 접근할 수 있다. LangChain4j는 OpenAI 공식 SDK를 완전히 지원하는데, 발표자의 Microsoft 동료 Julien Dubois가 그 구현 대부분을 기여했다고 소개했다. 그래서 모델 제공자의 Python 예제를 VS Code 같은 코드 생성 도구에 넣고 "LangChain4j를 써서 Java로 바꿔 줘"라고 하면 대개 한 번에, 안 되더라도 두세 번이면 동작하는 코드가 나온다.

주요 구성 요소는 다음과 같다.

- `OllamaChatModel`: Ollama와 직접 연동하며 streaming과 tool calling을 지원한다.
- `OpenAiChatModel`: LocalAI, vLLM, Azure OpenAI 등 OpenAI 호환 서버라면 어디든 붙는다.
- `@Tool` 어노테이션과 `AiServices` 인터페이스. 코드를 바꾸지 않고 뒤에서 모델만 교체할 수 있어 새 모델을 쓸 때마다 Java 코드를 다시 쓸 필요가 없다.
- LangChain4j의 tool은 MCP보다 먼저 만들어진 LangChain4j 고유의 tool calling 구현이며 **MCP가 아니다**. 헷갈리는 사람이 많다.
- vector search용 `EmbeddingModel`(Ollama, Azure OpenAI, Hugging Face 모델)과, Redis·pgvector·Chroma·Azure AI Search 등 어떤 백엔드든 RAG로 묶는 `ContentRetriever` + `EmbeddingStore`

### 코드 패턴 [17:46]

슬라이드 "LangChain4j: Code Patterns for Open Models"의 코드다.

```java
// 1. Connect to Ollama (local open model)
ChatLanguageModel model = OllamaChatModel.builder()
    .baseUrl("http://localhost:11434")
    .modelName("llama3.1:8b")
    .temperature(0.7)
    .build();

// 2. Define a tool
@Tool("Search the knowledge base for relevant documents")
List<String> searchKnowledgeBase(@P("query") String query) {
    return vectorStore.search(query, 5);
}

// 3. Create an AI Service with the tool
interface Assistant {
    @SystemMessage("You are a helpful assistant. Use tools when needed.")
    String chat(@UserMessage String message);
}
Assistant assistant = AiServices.builder(Assistant.class)
    .chatLanguageModel(model)
    .tools(new KnowledgeBaseTools())
    .chatMemory(MessageWindowChatMemory.withMaxMessages(20))
    .build();
```

발표자의 설명을 덧붙이면 다음과 같다.

- Ollama 연결: builder로 chat language model을 만들고 base URL(Ollama 기본 포트 **11434**), 모델 이름, temperature를 지정한다. temperature가 높을수록 창의적이라 책이나 글쓰기에는 좋지만, 현실에 근거한 답이 필요하면 가능한 한 낮게 둔다.
- tool 정의: LangChain4j tool로 예컨대 "knowledge base 검색"을 만든다.
- AI service 생성: `AiServices` builder에 모델, tool, 사용할 memory를 지정한다. system message와 user message를 분리해 전달한다. 사용자가 system message를 제공하지 않으므로 jailbreak나 prompt injection을 막는 보안 측면에서 좋다.
- 메모리 설정은 앞서 말한 JVM 메모리와 LLM 메모리의 균형과 연결된다.

### Ollama로 로컬 실행 [18:50]

Linux라면 패키지 설치 한 번으로 Ollama를 깔 수 있다. ollama.com에 모델 목록이 있고, `ollama run llama3.1:8b`, `ollama run mistral`, `ollama run phi3`처럼 원하는 모델을 pull해 실행하면 `localhost:11434`에 OpenAI 호환 API가 열린다. 개발 inner loop(코드 수정 → 재시작 → 실제 모델로 테스트)에 API 키가 필요 없고, 같은 모델과 프롬프트를 코드 변경 없이 클라우드 프로덕션으로 옮길 수 있다. 그래서 LangChain4j와 바로 연동된다. Ollama는 quantization, 메모리 관리, GPU 등 성능 제어를 대신 처리하며, tool calling은 LangChain4j 방식으로 지원하지만 MCP tool calling은 지원하지 않는다. 개발과 테스트에 이상적이다.

## 데모 1: Ollama + LangChain4j 로컬 추론과 tool calling [20:54]

![Live Demo: Local Inference with Ollama + LangChain4j](../slides/57_Wd4Uo5bwaAo/26m45s.jpg)

데모 슬라이드의 목표는 "Llama 3.1 8B를 로컬에서 돌리고 Java Spring Boot 앱에서 호출하기"였다. Ollama로 quantized Llama 3.1 8B 기동, LangChain4j `OllamaChatModel`을 쓰는 Spring Boot 앱 실행, tool calling을 포함한 채팅, 응답 시간·메모리·스트리밍 출력 확인, 같은 코드로 Mistral 7B로 교체하기가 항목으로 적혀 있다.

### 프로젝트 구성

저장소 README에 따르면 데모의 전제 조건은 Java 21+, Maven 3.9+, Ollama 설치 및 실행이다. 사용하는 모델은 세 개다.

```
$ ollama list
NAME                    ID              SIZE      MODIFIED
nomic-embed-text:latest 0a109f422b47    274 MB    4 days ago
mistral:7b              6577803aa9a0    4.4 GB    4 days ago
llama3.1:8b             46e0c10c039e    4.9 GB    4 days ago
```

`nomic-embed-text`는 RAG용 embedding 모델이다. 프로젝트 구조는 다음과 같다.

```
├── pom.xml
├── docs/                          # Sample documents for RAG
│   ├── java21-features.txt
│   ├── spring-boot-config.txt
│   └── kubernetes-java-deploy.txt
└── src/main/java/com/javaone/openmodels/
    ├── OpenModelsDemoApplication.java  # Spring Boot entry point
    ├── config/
    │   ├── OllamaConfig.java           # Chat model + chat assistant bean
    │   └── RagConfig.java              # Embedding model, store, RAG assistant
    ├── controller/
    │   ├── ChatController.java         # GET /chat, GET /chat/tools
    │   └── RagController.java          # POST /ingest, GET /ask, POST /evaluate
    └── service/ ...                    # InventoryTools, DocumentIngestor, RagEvaluator 등
```

`mvn clean package -DskipTests`와 `mvn spring-boot:run`으로 빌드·실행해 둔 상태에서 시작했다.

### 일반 채팅 [22:59]

```bash
curl "http://localhost:8080/chat?message=What+is+the+Java+record+keyword?"
```

Llama 3.1 8B가 응답하는 데 시간이 조금 걸렸지만 코드 예제를 포함해 Java record를 설명하는 답을 돌려주었다. record는 암묵적으로 final이라 상속할 수 없다는 등의 제약도 함께 나열했다. 모델의 지식이 Java 21까지라 25, 26 내용은 없다. `ChatController`는 chat assistant와 tool assistant를 함께 두고, 요청 파라미터로 user message를 받아 채팅한 뒤 결과를 반환하는 정도다. 나머지는 LangChain4j가 처리한다.

### Tool calling [25:03]

```bash
curl "http://localhost:8080/chat/tools?message=How+many+units+of+JDK-21+do+we+have+in+stock?"
# Based on the stock levels, there are 150 units of JDK-21 available.
```

이번 응답은 매우 빨랐다. 발표자는 "JDK 21 재고가 150개밖에 없으니 Oracle에 재고를 늘리라고 해야겠다"는 농담을 덧붙였다. 화면에 보인 `InventoryTools`는 대략 다음과 같다.

```java
class InventoryTools {
    ...
    String checkStock(@P("Product SKU") String sku) {
        ... k1: "JDK-21", v1: 150, k2: "MVN-4", v2: 89, k3: "GRAAL-2 ...
        Integer qty = inventory.get(sku);
        return qty != null
            ? "SKU %s: %d units in stock".formatted(sku, qty)
            : "SKU %s: not found in inventory".formatted(sku);
    }
}
```

요점은 이 질문이 LLM의 방대한 지식을 뒤지지 않고 tool 엔드포인트로 라우팅되어 LLM이 아닌 답을 돌려준다는 것이다. 재고 정보를 LLM에 저장하고 꺼낼 필요가 없다. LLM 위에 orchestrator와 router를 제대로 두면, 간단한 클래스 하나로 LLM에 둘 필요 없는 정보를 가져오는 기능을 만들 수 있다. 시간 관계상 Mistral 7B로 교체하는 시연은 생략했다. 완전히 다른 모델이라 답도 조금 다를 것이라고만 언급했다.

## RAG 파이프라인 구축 [26:04]

![Building RAG Pipelines in Java — Ingestion Pipeline과 Query Pipeline](../slides/57_Wd4Uo5bwaAo/27m20s.jpg)

**Ingestion pipeline**
- 문서 로드(PDF, HTML, 텍스트, DB row 등)
- chunk로 분할(recursive, sentence 기반). LangChain4j에 chunking 기능이 있다.
- EmbeddingModel(Ollama, Azure)로 chunk 임베딩
- EmbeddingStore(pgvector, Redis, Chroma)에 저장
- 필터링용 메타데이터(출처, 날짜, 카테고리)

**Query pipeline**
- 같은 모델로 사용자 질의를 임베딩
- vector similarity search로 top-k chunk 검색
- 필요하면 cross-encoder로 re-rank
- chunk를 LLM 프롬프트에 context로 주입
- 출처 인용과 함께 grounded 답변 생성
- faithfulness·relevance 지표로 평가

데모에서는 규모가 작아 embedding을 메모리에 저장했다. 앱이 떠 있는 동안만 유지되므로 실제로는 더 영속적인 저장소를 써야 한다. 발표자는 ChatGPT의 채팅 기록이 Azure의 거대한 Postgres 데이터베이스에 저장되었다가 필요할 때 꺼내져 질의 context에 추가된다는 예를 들었다.

질의 시점에는 LLM 내부의 벡터와 별도로 바깥에 벡터 저장소를 하나 더 두는 셈이다. 질의가 먼저 embedding 저장소를 검색해 관련 데이터가 있으면 그것을 질의와 함께 답변 모델에 보낸다. 그래서 더 grounded하고 환각이 적은 답을 얻는다.

### RAG 품질 평가 [28:09]

- **Faithfulness(groundedness)**: 답이 검색된 context로 뒷받침되는가, 즉 사실인가
- **Relevance**: 질문과 관련 있는가
- **Context precision**: 검색된 chunk들이 질문과 관련 있는가
- **Context recall**: 이전 대화와 RAG context를 활용해 필요한 세부 사항을 제공했는가
- **Hallucination detection**: 환각 탐지 장치가 있는가

슬라이드의 부제는 "측정할 수 없으면 개선할 수 없고, 자신 있게 출시할 수도 없다"이다. 환각 탐지는 답을 원본 문서와 교차 확인하는 방식이고, 평가 세트는 질문 + 기대 답변 + 기대 출처 chunk로 이루어진 golden test set이다. 모델 교체, 프롬프트 변경, embedding 업데이트 때마다 평가를 돌리는 것, 즉 "LLM을 위한 CI/CD"를 권한다.

평가용 테스트 세트를 만들어 둔다. 데모는 질문 세 개짜리지만 수천 개로 만들 수도 있고, 벤치마크가 바로 그렇게 만들어진다. 새 모델이나 프롬프트를 바꿀 때마다 이 질문들을 돌려 관련성, faithfulness, context precision과 recall을 확인한 뒤 사용자에게 노출한다.

## 데모 2: RAG 파이프라인과 품질 평가 [30:14]

데모 슬라이드에는 "LangChain4j로 pgvector에 샘플 문서 적재, 테스트 질문으로 RAG 질의, 검색된 chunk와 생성된 답 확인, faithfulness·relevance·precision 평가, Llama 3.1 8B와 Mistral 7B 비교"가 적혀 있었다. 실제 시연에서는 in-memory 저장소를 썼고 모델 비교는 하지 않았다.

```bash
# 문서를 vector store에 적재
curl -X POST "http://localhost:8080/ingest"
# {"embedding_model":"nomic-embed-text","store":"in-memory","documents_ingested":3,"status":"success"}

# 문서에 근거한 질의
curl "http://localhost:8080/ask?question=What+are+virtual+threads+in+Java+21?"

# 품질 평가 실행
curl -X POST "http://localhost:8080/evaluate"
```

1. **Ingest**: 8080 포트로 노출된 Spring Boot 앱에 POST하면 `DocumentIngestor`가 LangChain4j의 embedding model과 embedding store를 써서 문서를 segment 단위로 메모리에 적재한다. chunk size와 chunk overlap은 미리 설정되어 있다. 결과는 `nomic-embed-text` 모델, in-memory 저장소로 "3개 문서 적재"였다. IDE에 보인 `DocumentIngestor`의 핵심 부분은 다음과 같다.

   ```java
   public class DocumentIngestor {
       public IngestResult ingest(Path documentsDir) {
           List<Document> documents = FileSystemDocumentLoader...  // (잘림)

           // 2. Split into chunks and embed
           EmbeddingStoreIngestor ingestor = EmbeddingStoreIngestor.builder()
               .documentSplitter(DocumentSplitters.recursive(...))
               .embeddingModel(embeddingModel)
               .embeddingStore(embeddingStore)
               .build();
           ...
   ```
 문서는 Java 21 기능, Kubernetes에 Java 배포하기, Spring Boot 설정 가이드라는 간단한 텍스트 세 개다.
2. **Ask**: "Java 21의 virtual thread란?"이라고 묻자 RAG 결과에 근거한 답이 나왔다. 처음 질문보다는 조금 빨랐다. 응답 JSON에는 `"latency_ms":13966,"model":"llama3.1:8b"`가 함께 찍혔다. 응답에는 vector search에서 온 서식 흔적이 남아 있었고, JEP 444를 언급했다. JEP 번호 같은 기본 정보는 LLM에 묻지 않고 문서에서 가져왔고, 서술형 설명은 LLM이 만들었다. 문서 데이터를 Llama 모델에 함께 넘겨 응답을 만든 조합 방식이다.
3. **Evaluate**: `RagEvaluator`는 질문 세 개로 구성된 단순한 평가기다. 테스트 세트는 record로 정의되어 있다.

   ```java
   @Service
   public class RagEvaluator {

       record EvalCase(String question, String expectedAnswer, String expectedSource) {}

       private final List<EvalCase> testSet = List.of(
           new EvalCase(
               "What are virtual threads?",
               "Lightweight threads managed by t...",   // (잘림)
               "java21-features.txt"
           ),
           new EvalCase(
               "What is the minimum heap for microservices?",
               "256 MB",
               "java21-features.txt"
           ),
           new EvalCase(
               "How do you configure Spring Boot profiles?", ...
   ```

   각 케이스마다 `computeRelevance(answer, tc.question())`, `computeContextPrecision(...)` 같은 메서드로 점수를 낸다. LangChain4j로 평가기를 작성하는 예시로, embedding model을 사용해 각 질문을 LLM에 보내고 검색된 내용의 faithfulness, relevance, precision, 올바른 출처 여부를 검사한다. 결과로 모델명, 지연, precision, relevance, accuracy, faithfulness와 검색 관련 정보가 반환되었다. 화면에 보인 결과 JSON의 케이스별 값은 다음과 같다.

| 질문 | correct_source | faithfulness | relevance | latency_ms |
|---|---|---|---|---|
| What are virtual threads? | (화면 밖) | (화면 밖) | 0.38 | 5782 |
| What is the minimum heap for microservices? | true | 0.0 | 0.43 | 1867 |
| How do you configure Spring Boot profiles? | true | 1.0 | 0.43 | 12751 |

heap 질문의 답("256 MB for microservices, 512 MB for typical web applications")은 출처는 맞았지만 faithfulness가 0.0으로 나왔다. 자기 데이터와 필요에 맞춘 벤치마크를 직접 만드는 방법을 보여 주는 예시다.

## 오픈 모델의 안전 장치 [35:23]

슬라이드 "Safety Layers for Open Models"의 부제는 "큰 유연성에는 큰 책임이 따른다"이다. Hugging Face 같은 곳에서 받은 오픈 모델에는 콘텐츠 필터링이나 안전 장치가 없으니 직접 붙여야 한다. 여기서도 앞단의 router·orchestrator가 중요하다.

- **Input guardrail**: 질의가 LLM에 들어가기 전에 prompt injection과 jailbreak 시도를 검사한다. 슬라이드에는 PII redaction과 주제 blocklist도 있다. 상용 LLM은 이런 safety·evaluation 도구를 대부분 내장하고 있다.
- **Output guardrail**: 응답이 공격적이거나 규칙을 어기거나 내보내면 안 되는 내용인지 검사한다(toxicity 점수, 사실성 검사, 형식 검증). 입력과 출력을 항상 평가한다.
- LangChain4j에는 `ModerationModel`이 있어 Azure Content Safety나 커스텀 분류기 같은 서드파티 moderator를 꽂을 수 있다. OpenAI는 안전 전용 moderation 엔드포인트를 제공하고, Meta에는 비슷한 Llama Guard가 있다.
- 걸러진 콘텐츠는 사용자에게 반환하지 않고 로그로 남긴 뒤 사용자에게는 "여기서는 그런 요청을 처리하지 않는다"고 알린다. false positive일 수 있으니 나중에 사람이 검토하고 필요하면 에스컬레이션한다.

정리하면 input filter → 모델 → output filter → 이상이 있으면 로그와 human review로 에스컬레이션하는 구조다.

## 프로덕션 배포 전략 [37:31]

![Deployment Strategies for Open Models](../slides/57_Wd4Uo5bwaAo/38m10s.jpg)

| 방식 | 특징 |
|---|---|
| Ollama / vLLM on VM | 단순한 단일 노드, 소규모 팀에 적합, SSH + systemd, 수동 스케일링 |
| Azure Container Apps | serverless 컨테이너, GPU workload profile, 0까지 auto-scale, 관리형 인프라 |
| Azure Kubernetes Service (AKS) | 완전한 통제, 커스텀 node pool + GPU, 비용 절감용 spot instance, CI/CD용 Helm chart |
| Microsoft Foundry Model Catalog | 관리형 추론, 원클릭 배포, 내장 모니터링, 관리할 인프라 없음 |

Azure Container Apps(ACA)는 Microsoft가 운영하는 Kubernetes 클러스터에서 노드를 빌려 쓰는 개념이라 클러스터를 직접 관리하지 않는다. GPU를 쓸 수 있다. 발표자는 보통 성능이 더 좋은 A100을 쓰며, 40초만 GPU를 빌려 작업을 돌리고 다시 0으로 scale down할 수 있다고 했다. 슬라이드 "Azure Container Apps for Model Hosting"의 내용은 다음과 같다.

- 클러스터 관리가 없는 serverless 컨테이너 플랫폼
- 추론용 GPU workload profile: NVIDIA T4, A100
- 유휴 시 0으로 scale, 요청을 처리할 때만 비용 지불
- sidecar 패턴: 같은 컨테이너 그룹에 Java 앱 + Ollama
- ingress, TLS, 커스텀 도메인 내장
- 상태 관리와 pub/sub용 Dapr 통합
- Kubernetes 오버헤드 없이 GPU 추론을 원하는 팀에 적합

AKS는 Microsoft가 control plane을 관리하고 사용자가 운영과 애플리케이션을 맡는다. GPU를 쓸 수 있고, 개발용 spot instance가 있으며, CNCF 프로젝트인 KEDA로 부하 기반 auto-scaling을 할 수 있다. KEDA는 AKS가 아닌 Kubernetes에서도 쓸 수 있다. 재현 가능한 배포와 추론 서버 구성에는 Helm chart를 권했다.

## 모델 공급처 둘러보기 [39:39]

### Microsoft Foundry

ai.azure.com의 Microsoft Foundry에는 발표 당일 기준 11,413개 모델이 있었다. 목록에는 gpt-5.4, claude-opus-4-6, claude-sonnet-4-6, Kimi-K2.5, qwen3.5-9b 등이 보였다. 로컬에서 Ollama로 실험한 모델을 프로덕션으로 옮길 때 Foundry에서 "Use this model"로 배포하면 된다.

NVIDIA-Nemotron-3-Super 모델 카드의 내용은 다음과 같다.

- Nemotron-3-Super-120B-A12B: 에이전트, 추론, 대화 능력을 위해 NVIDIA가 학습한 LLM
- 하이브리드 Latent Mixture-of-Experts(LatentMoE) 아키텍처. Mamba-2와 MoE 레이어를 교차 배치하고 일부 Attention 레이어를 둔다. Nano 모델과 달리 Multi-Token Prediction(MTP) 레이어가 있고 NVFP4 quantization으로 학습되었다.
- 총 120B 파라미터 중 활성 파라미터 12B. 발표자는 quantization과 MoE 덕분에 질의 시에는 12B만 실제로 쓰이며, 정밀도 비용이 약간 있지만 대체로 비슷한 결과를 낸다고 설명했다.
- 지원 언어: 영어, 프랑스어, 독일어, 이탈리아어, 일본어, 스페인어, 중국어
- 모델 기간: 2025년 12월 ~ 2026년 3월. post-training 데이터 cutoff는 2026년 2월, pre-training 데이터 cutoff는 2025년 12월이다. 따라서 Java 25는 알 테지만 Java 26은 모를 수도 있다.
- 입력과 출력 모두 최대 1M 토큰 context

Foundry 모델 11,000여 개 중 11,006개가 Hugging Face에서 온 것이다.

### Hugging Face [41:42]

![Hugging Face의 Nemotron 3 Super 모델 카드 — Deploy 메뉴에서 Microsoft Foundry 등 선택](../slides/57_Wd4Uo5bwaAo/43m40s.jpg)

Hugging Face는 오픈 모델을 구하는 곳이다(화면 기준 모델 2,715,479개). "Inference Available" 필터를 켜면 바로 내려받거나 쓸 수 있는 모델(49,965개)만 보인다. Qwen3.5-9B 같은 모델을 그대로 쓰거나 Deploy 메뉴로 inference provider에 배포할 수 있다. NVIDIA-Nemotron-3-Super-120B-A12B-BF16의 Deploy 메뉴에는 HF Inference Endpoints, Amazon SageMaker, Microsoft Foundry, Google Cloud, Friendli Endpoints가 있었다.

Foundry와 Hugging Face의 차이는 출처 검증이다. Foundry에서는 모델이 Hugging Face에서 왔고 진짜라는 것, 예컨대 Qwen이라고 적혀 있으면 정말 Qwen이 만든 것임을 검증한다. 반면 Hugging Face는 "서부 개척 시대"와 같아서 누구나 모델을 올릴 수 있고 그 안에 무엇이 들었는지 알 수 없다. 선택지가 많다는 장점이 있지만 모델의 품질과 진위를 직접 평가해야 한다는 단점이 있다.

### GitHub Models [43:48]

Foundry에서는 모델을 쓰기 전에 VM이나 serverless 플랫폼에 먼저 배포해야 한다. GitHub Models는 다르다. 이미 배포된 공유 모델이라 throttling이 걸려 있지만 개발과 테스트에 좋다. GitHub Marketplace에서 `type:models open-weight`로 검색하자 AI21 Jamba 1.5 Large(398B 파라미터 중 94B 활성, 256K context), Phi-4-reasoning, Phi-4-multimodal-instruct 등이 나왔다. Nemotron 3 Super는 검색에 잡히지 않았다. 대신 Phi-4-multimodal-instruct를 예로 들었다. 텍스트·오디오·이미지 세 가지 입력을 받는 첫 소형 멀티모달 모델이고, 128k 입력과 4k 출력을 지원하며 open weight다. 발표자는 5.6B 파라미터라고 말했다. 배포 없이 Playground에서 바로 써 보거나, GitHub 토큰과 엔드포인트를 받아 곧장 코드에서 쓸 수 있다.

### build.nvidia.com [45:55]

NVIDIA도 같은 방식을 제공한다. build.nvidia.com에서 nemotron-3-super-120b-a12b를 Experience 탭에서 바로 써 볼 수 있고, NVIDIA API 키를 받아 엔드포인트를 가리키게 하면 코드에서도 쓸 수 있다. Deploy 탭에서 self-hosted(Linux with Docker)를 고르면 API 키 생성 후 NIM 컨테이너를 받아 돌리는 절차가 나온다.

```bash
$ docker login nvcr.io
Username: $oauthtoken
Password: <PASTE_API_KEY_HERE>

export NGC_API_KEY=<PASTE_API_KEY_HERE>
export LOCAL_NIM_CACHE=~/.cache/nim
mkdir -p "$LOCAL_NIM_CACHE"
chmod -R a+w "$LOCAL_NIM_CACHE"
docker run -it --rm \
    --gpus all \
    --shm-size=16GB \
    -e NGC_API_KEY \
    -v "$LOCAL_NIM_CACHE:/opt/nim/.cache" \
    -p 8000:8000 \
    nvcr.io/nim/nvidia/nemotron-3-super-120b-a12b:latest
```

발표자는 문서 파싱에 좋은 nemotron-parse 모델을 부스에서 보여 주겠다고 했다. NVIDIA 모델들의 예제는 Python, shell script, curl뿐이지만, Python 예제에 들어 있는 엔드포인트에 API 키만 더하면 LangChain4j로 쓸 수 있다. Copilot에게 Python 샘플을 주고 LangChain4j 코드로 번역해 달라고 하면 된다.

### Foundry Local [46:59]

슬라이드 "Foundry Local: Run Models Offline on Your Device"의 내용이다. Microsoft판 Ollama 같은 도구로, 모델 수는 Ollama보다 적다.

- 클라우드 없이 노트북에서 오픈 모델을 완전히 로컬로 실행(Windows, macOS, Preview)
- 명령 하나로 실행: `foundry model run llama3.1:8b` — 하드웨어에 맞는 최적 variant를 자동 선택
- 하드웨어 가속 자동 감지: NVIDIA GPU, AMD GPU/NPU, Intel iGPU/NPU, Apple Silicon, Qualcomm NPU
- OpenAI 호환 API라 LangChain4j 코드를 그대로 쓸 수 있다(Ollama, Azure, GitHub Models와 동일).
- 최초 다운로드 이후 오프라인으로 동작해 air-gapped, 규제 산업, 프라이버시 민감 환경에 적합
- Foundry Local → GitHub Models → Microsoft Foundry(클라우드)로 이어지는 경로에서 모든 단계가 같은 API를 쓴다. 발표자는 이것이 Foundry Local의 가치라고 강조했다.

### Docker Model Runner [48:00]

- 익숙한 Docker CLI 명령과 도구로 AI 모델을 로컬에서 테스트하고 실행
- Azure Container Registry, Docker Hub 등 OCI 호환 레지스트리라면 어디서든 동작
- OpenAI 호환 API라 기존 LangChain4j 코드 그대로 사용
- Llama, Mistral, Phi 등 지원
- 업그레이드 경로: Model Runner → Azure AI Foundry → AKS 또는 ACA 프로덕션
- 코드 작성 전 테스트용 Playground UI

Ollama로 내려받는 것과 비슷하지만 모델이 컨테이너 기반이고, 이미 익숙한 `docker pull`로 모델을 가져온다는 점이 다르다.

## 관측성, 롤백, 마무리 [48:00]

시간이 부족해 마지막 부분은 빠르게 넘어갔다.

- **Observability**: GenAI 애플리케이션에는 OpenTelemetry가 좋다. 복잡한 오케스트레이션과 LLM을 다룰 때 trace는 반드시 있어야 한다.
- **Configuration과 rollback**: 버전 관리는 상식이다.
- **GenAI Java 프로젝트**: LangChain4j, Spring AI, Quarkus, JBang, 그리고 앞서 보여 준 Copilot
- pitfall과 takeaway 슬라이드는 건너뛰었고, 저장소에 슬라이드 PDF와 함께 들어 있다.

마지막 당부는 이렇다. 작은 모델로 시작해 원하는 결과가 나올 때까지 키워 가고, quantization 같은 기법을 두려워하지 말라. 모델 연동은 LangChain4j나 Spring AI로 하고, 프로토타이핑은 GitHub Models, build.nvidia.com, Docker Model Runner, Foundry로 하라.

## 정리

- 오픈 모델을 쓰는 이유는 비용, 지연, 데이터·IP 통제, 커스터마이징이다. AT&T 사례처럼 앞단에 router를 두어 LLM이 필요 없는 요청은 tool이나 작은 로컬 모델로 보내는 것만으로도 비용이 크게 줄 수 있다.
- 모델은 품질 기준을 만족하는 가장 작은 것부터 고르고, 자기 데이터로 만든 평가 세트로 벤치마크하며, 롤백을 위해 버전을 관리한다. 7B–14B가 대부분 작업의 sweet spot이다.
- 로컬 모델과 JVM은 같은 머신의 RAM과 CPU·GPU를 나눠 쓴다. `Xmx`와 모델 상주 메모리를 합쳐 예산을 잡고, Q4_K_M 같은 quantization(메모리 약 4배 절감, 품질 손실 약 2%)을 적극 활용한다.
- LangChain4j는 Ollama, vLLM, OpenAI 호환 엔드포인트를 모두 지원한다. 코드를 바꾸지 않고 모델을 교체할 수 있고, Python 예제만 있는 모델도 엔드포인트와 키로 Java에서 쓸 수 있다.
- RAG는 ingestion과 query 파이프라인으로 나누고, faithfulness·relevance·precision을 재는 평가기를 만들어 모델이나 프롬프트를 바꿀 때마다 돌린다.
- 오픈 모델에는 안전 장치가 없으니 input/output guardrail(LangChain4j moderation, OpenAI moderation, Llama Guard)과 로그 기반 human review를 직접 붙인다. 배포는 VM, ACA, AKS, Foundry 중 팀 규모와 통제 수준에 맞춰 고른다.
