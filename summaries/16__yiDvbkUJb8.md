---
index: 16
id: _yiDvbkUJb8
title: "Look Inside a Large Language Model to Become a Better Java Developer"
title_ko: "LLM 내부를 들여다보며 더 나은 Java 개발자 되기"
speakers: ["Barry Burd (Drew University)"]
type: talk
category: ai
tags: ["LLM", "Tokenization", "Attention", "Gradient Descent", "Deeplearning4j", "JTokkit"]
tldr: "토큰화, 임베딩, gradient descent, attention, feed forward까지 LLM의 내부 동작을 시각적 비유와 Deeplearning4j 기반 Java 코드로 풀어 설명하고, Java로도 LLM을 구현할 수 있음을 보여준 입문 세션."
---

## 한눈에 보기
Barry Burd는 "Gen AI는 Python"이라는 통념에 맞서 LLM의 알고리즘을 Java로 표현하는 프로젝트를 진행 중이며, 그 과정에서 이해한 LLM의 내부를 설명한다. LLM의 학습은 결국 수많은 차원의 지형에서 가장 낮은 지점을 찾는 gradient descent이고, 그 위에 BPE 토큰화, 토큰·위치 임베딩, query/key/value 행렬을 쓰는 attention, GELU 기반 feed forward가 쌓인다. 발표자는 Deeplearning4j(ND4J)로 예제를 작성했으며, Karpathy의 243줄짜리 소형 LLM을 Java로 옮겨 아기 이름 생성을 시연했다. GPU 지원은 Project Babylon의 HAT가 담당할 영역이고, 이 발표는 알고리즘 자체의 이해에 초점을 둔다.

## 주요 내용
### 25단어 요약: 다차원 지형에서 최저점 찾기 [00:02]
- 몇 걸음 앞뒤만 보이는 곡선에서 최저점을 찾아 조금씩 이동하는 과정이 1차원 문제. LLM은 이를 수십억 차원에서 수행(발표자는 1,750억 개 파라미터를 예로 듦)
- 발표자는 Drew University 교수, Garden State JUG·NY Java SIG 공동 리더, "Java for Dummies" 저자
- 목표는 Java로 LLM을 작성해 원리를 탐구하는 것. Babylon의 Heterogeneous Accelerator Toolkit(HAT)이 Java의 GPU 접근을 맡겠지만 본인은 알고리즘 서술에 집중
- Deeplearning4j 사용: CUDA 지원, Apple MPS 미지원, 배열은 off-heap 저장. 관련 책을 World Scientific에서 출간 예정

### 토큰과 Byte Pair Encoding [05:22]
- LLM은 다음 "단어"가 아니라 다음 "토큰"을 예측. 단어 사전은 계속 변하고, 문자 단위는 의미 정보가 없고 계산량이 너무 많음
- OpenAI의 tiktoken으로 "I've grokked Heinlein's work"를 토큰화하면 `I`, `'ve`, ` gro`, `k` 등으로 분리되고 각 토큰에 임의의 token ID 부여. GPT-2의 어휘는 약 5만 2천 개
- BPE: "abracadabra"에서 자주 붙어 나오는 쌍(ab → abr → abra ...)을 반복 병합해 어휘 확장. 기존 단일 문자도 토큰으로 유지
- Java에서는 JTokkit으로 GPT-2 방식 토큰화 가능

### 뉴런, 벡터, 행렬, dot product [13:56]
- 생물학적 뉴런(dendrite, soma, axon)을 입력×가중치의 합으로 단순화한 계산 모델. 신경망의 각 단계는 결국 행렬×벡터 곱
- 벡터는 숫자 목록(실제 모델은 1,536차원 등), 행렬은 벡터를 다른 벡터로 변환, tensor는 행렬의 스택
- dot product는 "마법"처럼 중요: 대응 성분 곱의 합. ND4J로 행렬 곱을 작성하는 예제 코드 제시

### 임베딩과 학습: 다이얼 맞추기 [21:28]
- 토큰 ID에 처음엔 임의의 벡터를 할당(token embedding). 학습은 옛날 TV 안테나를 조정하듯 수많은 "다이얼"을 맞추는 과정
- gradient descent로 오차를 줄이는 방향으로 이동. 실제 지형에는 local minimum이 많아 빠지지 않도록 하는 기법이 필요. DL4J gradient descent 코드 소개
- 벡터는 의미를 담을 수 있음: king − male + female = queen, bull − male + female = cow
- RGB 예: pink·red의 dot product는 양수(65025), cyan·red는 0 → dot product로 토큰 간 관련성 측정
- token embedding에 positional embedding을 더해 input embedding 생성(같은 "the"도 위치별로 구분)

### Attention: Q/K/V와 병렬성 [30:03]
- 2017년 Google의 "Attention Is All You Need"가 AI를 혁신
- "The cat sat on the mat"에서 sat은 cat(주어)에, mat은 on과 cat에 주의해야 함. Proust의 958단어 문장처럼 장거리 의존성도 포착 필요
- mat(query 행렬 적용)과 cat(key 행렬 적용)의 dot product로 관련성 계산. 행렬은 무작위로 시작해 다음 토큰 예측 오차를 줄이도록 반복 조정. 이후 value 행렬로 값을 합산
- 핵심은 많은 연산을 병렬로 수행 가능하다는 점 → GPU 활용으로 효율 극대화. Java 구현 코드는 짧고 단순

### Feed forward와 비선형성 [40:50]
- 언어는 비선형: "good, great, terrific"은 누적되지만 "not good"은 의미를 뒤집음
- universal approximation theorem: 임의의 곡선을 "bump"들의 합으로 근사 가능. GELU 함수 두 개를 조합해 원하는 폭·위치·높이의 bump 생성
- attention 다음 단계에서 GELU 뉴런과 행렬로 곡선을 점점 정밀하게 근사. attention과 feed forward가 LLM의 핵심

### 실험: 바이브 코딩과 Karpathy 코드의 Java 번역 [47:20]
- 직접 vibe coding으로 만든 모델은 10일 학습 후 "quantum computing is fascinating" 프롬프트에 엉성한 결과를 냄
- Karpathy의 243줄 LLM을 Java로 vibe translate해 아기 이름 목록으로 학습. 오래된 Intel Mac에서 1분 만에 학습되어 무작위보다 훨씬 그럴듯한 이름을 생성

## 인상적인 포인트
- "Too many people assume Gen AI means Python. Not so." — Rod Johnson의 말을 인용한 발표의 동기
- BPE를 "abracadabra" 한 단어로 단계별 시연해 토큰의 정체를 명확히 함
- TV 안테나를 붙잡고 있어야 화면이 나오는 비유로 수십억 개의 파라미터 튜닝을 설명
- Karpathy의 243줄 모델을 Java로 옮겨 노트북에서 1분 만에 학습시킨 데모

## 실무 적용 포인트
- JTokkit으로 Java 애플리케이션에서 토큰 수를 직접 계산해 프롬프트 길이와 비용을 관리할 수 있다
- 임베딩 유사도는 dot product 기반이라는 점을 이해하면 RAG·벡터 검색 결과를 해석하고 디버깅하기 쉬워진다
- Deeplearning4j/ND4J로 작은 신경망을 직접 구현해 보며 LLM 내부 동작에 대한 감을 키울 수 있다
- Java에서의 GPU 활용은 Project Babylon/HAT의 진행 상황을 지켜볼 만하다
