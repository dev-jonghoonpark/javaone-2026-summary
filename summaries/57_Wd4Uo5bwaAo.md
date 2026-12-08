---
index: 57
id: Wd4Uo5bwaAo
title: "Production-Ready GenAI with Open Models for Java Teams"
title_ko: "Java 팀을 위한 오픈 모델 기반 프로덕션 GenAI"
speakers: ["Brian Benz (Microsoft)"]
type: talk
category: ai
tags: ["Open Models", "LangChain4j", "Ollama", "RAG", "Hugging Face", "Microsoft Foundry", "Guardrails"]
tldr: "비용, 지연, IP 통제를 위해 오픈 모델을 쓰려는 Java 팀은 가장 작은 모델부터 시작해 LangChain4j와 Ollama로 로컬에서 프로토타이핑하고, RAG 평가셋과 입출력 guardrail을 갖춘 뒤 클라우드로 배포하면 된다."
---

## 한눈에 보기
Microsoft의 Brian Benz가 기업이 오픈 모델을 택하는 이유와, Java 팀이 모델을 고르고 통합하고 운영하는 방법을 데모 중심으로 설명한다. quantization, GGUF, MoE, TTFT, open source와 open weight의 차이 같은 기본 용어를 정리하고, 모델 선택 기준과 JVM과 모델이 자원을 공유할 때의 주의점을 다룬다. 이어 Ollama와 LangChain4j로 만든 Spring Boot 데모에서 chat, tool calling, RAG, RAG 품질 평가를 보여 준다. 오픈 모델에는 안전장치가 기본으로 들어 있지 않으므로 입출력 guardrail을 직접 넣어야 하고, Azure Container Apps, AKS, Foundry, GitHub Models, build.nvidia.com, Docker Model Runner 등으로 배포하고 실험할 수 있다는 내용이 이어진다.

## 주요 내용
### 왜 오픈 모델인가 [01:01]
- 비용, latency, IP와 데이터 통제, fine-tuning과 커스터마이징이 이유다
- AT&T 사례: 하루 80억 토큰을 쓰던 조직이 LLM 앞에 router/orchestrator를 둬서 날씨 같은 질문은 외부 API로, 도메인 질문은 사내 학습된 소형 모델로 보냈고 비용을 약 90% 줄였다

### 꼭 알아야 할 용어 [04:10]
- Quantization: 가중치 비트 수를 줄여 메모리와 파일 크기를 낮춘다. 용도에 따라 품질은 거의 같다. 추론만 한다면 GPU 없이 CPU나 ARM으로도 가능하다
- GGUF(GPT-Generated Unified Format): 가중치, 아키텍처, 메타데이터를 담은 단일 파일로 Ollama 등에서 쓴다
- MoE(Mixture of Experts): 모델을 전문 영역별로 나눠 적은 메모리와 에너지로 큰 모델에 가까운 성능을 낸다
- TTFT(time to first token): 모델 간에 일관되게 비교할 수 있는 성능 지표
- Open source(학습 데이터와 코드까지 공개되어 재현 가능)와 open weight(가중치만 공개, 추론·fine-tuning용)를 구분해야 한다

### 모델 선택과 측정 [08:20]
- 후보로 Llama, Mistral, Phi-3, Gemma 2, Qwen이 있고, 최근 NVIDIA Nemotron 3 Super(총 120B, 활성 12B 파라미터의 open-weight MoE)가 나왔다
- 절차: 작업 정의, 제약(GPU, 메모리) 설정, 자기 데이터로 후보 벤치마크, quantization 검토, 롤백 계획
- 품질 지표(MMLU 등 정확도, RAG groundedness와 faithfulness, 환각 유도 질문, 안전·독성 점수)와 성능 지표(TTFT, tokens/s, latency, CPU·GPU 메모리)
- 원칙: "품질 기준을 만족하는 가장 작은 모델에서 시작해 필요할 때만 키운다"
- JVM과 모델이 같은 머신의 CPU와 GPU를 공유한다. Ollama는 모델 메모리를 heap 밖에서 관리하지만 시스템 RAM을 많이 차지하므로 둘의 배분을 조정해야 한다
- 응답 시간: streaming, prompt caching, 자주 묻는 질문의 batch 사전 계산, 시작 시 모델 preload(scale-to-zero의 cold start 고려)

### LangChain4j로 오픈 모델 통합 [14:36]
- Ollama, vLLM, 모든 OpenAI 호환 endpoint를 지원한다. OpenAI SDK 지원은 동료 Julien Dubois가 주로 기여했다
- 모델 제공자의 Python 예제를 Copilot 등에 주고 LangChain4j 코드로 바꿔 달라고 하면 쉽게 옮길 수 있다
- `OllamaChatModel`(기본 포트 11434), `@Tool`(MCP 이전부터 있던 LangChain4j 고유 방식), `AiServices` 인터페이스로 코드 변경 없이 모델을 교체한다
- 사실 기반 답변에는 temperature를 낮춘다. system message와 user message를 분리하면 prompt injection과 jailbreak 방어에 도움이 된다

### 데모: chat, tool calling, RAG [20:54]
- Java 21, Maven, Spring Boot에 Ollama 모델 세 개(Llama 3.1 8B, Mistral 7B, nomic-embed-text)를 사용했다
- chat: "Java record 키워드가 뭔가" 질문에 코드 예제와 함께 답하지만 응답이 느리다
- tool calling: "Java 21 재고가 몇 개인가"는 LLM이 아니라 inventory 도구로 라우팅되어 즉시 답한다(150개). router의 가치를 보여 준다
- RAG: 문서를 로드하고 청킹, 임베딩한 뒤 in-memory embedding store에 저장한다. "Java 21의 virtual threads란?" 질문에 문서에서 JEP 444 같은 사실을 가져오고 모델이 설명을 덧붙인다

### RAG 품질 평가 [29:11]
- faithfulness(검색된 context에 근거하는가), relevance, context precision과 recall, 환각 탐지
- 평가 질문 세트(데모는 3개, 실제로는 수천 개도 가능)를 만들어 모델이나 프롬프트를 바꿀 때마다 실행한다. 결과에는 모델명, latency, precision, relevance, faithfulness가 나온다

### 안전성과 배포 [35:23]
- 오픈 모델에는 content filtering이 없다. 입력 guardrail(prompt injection, jailbreak)과 출력 guardrail(유해 응답)을 직접 둔다
- LangChain4j의 moderation 모델, OpenAI moderation endpoint, Meta Llama Guard를 쓸 수 있다. 차단된 내용은 사용자에게 돌려주지 않고 로그로 남겨 사람이 검토한다
- 배포: Azure Container Apps(서버리스 GPU A100/T4, scale-to-zero), AKS(GPU, spot 인스턴스, KEDA 오토스케일), Helm chart 권장
- Microsoft Foundry: 1만 1천여 개 모델(대부분 Hugging Face 출처)을 골라 배포한다. Hugging Face는 누구나 모델을 올릴 수 있어 품질과 진위를 직접 평가해야 한다
- GitHub Models와 build.nvidia.com은 이미 배포된 공유 모델이라 토큰만 받아 바로 개발·테스트에 쓸 수 있다. Foundry Local과 Docker Model Runner는 로컬·컨테이너 실행용이다
- OpenTelemetry로 trace를 남기고, 모델과 설정을 버전 관리해 롤백할 수 있게 한다. 대안 프레임워크로 Spring AI, Quarkus, JBang을 소개했다

## 인상적인 포인트
- 모든 질문을 LLM에 보낼 필요는 없다. router로 도구, API, 소형 모델에 분산해 AT&T가 비용을 90% 줄였다
- "Start with the smallest model that meets your quality bar, then scale up."
- 재고 질문은 tool 호출로 즉시 답하고 일반 질문은 LLM으로 느리게 답하는 데모 대비가 orchestration의 효과를 보여 줬다
- 데모 코드와 슬라이드는 github.com/bbenz/gen-ai-with-open-models에 있다

## 실무 적용 포인트
- LangChain4j `AiServices`로 모델 의존성을 추상화하고 로컬은 Ollama, 운영은 OpenAI 호환 endpoint로 바꿔 끼운다
- 모델과 프롬프트를 변경할 때마다 돌릴 RAG 평가셋(faithfulness, relevance, precision)을 먼저 만든다
- 오픈 모델 앞뒤에 moderation guardrail을 두고, 차단 사례는 로그로 남겨 사람이 검토한다
- JVM heap과 모델 메모리를 함께 계획하고, streaming, prompt caching, 모델 preload로 응답 시간을 관리한다
