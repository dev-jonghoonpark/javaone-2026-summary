---
index: 16
id: _yiDvbkUJb8
title: "Look Inside a Large Language Model to Become a Better Java Developer"
title_ko: "LLM의 내부를 들여다보며 더 나은 Java 개발자 되기"
speakers: ["Barry Burd (Drew University)"]
type: talk
category: ai
tags: ["LLM", "Tokenization", "Embedding", "Attention", "Feed Forward", "Gradient Descent", "Deeplearning4j", "ND4J"]
tldr: "Barry Burd가 tokenization(BPE), embedding, gradient descent, attention(query/key/value), feed forward(GeLU와 universal approximation theorem)까지 LLM의 핵심 동작을 그림과 작은 숫자 예제로 풀고, 각 단계를 Deeplearning4j/ND4J Java 코드로 보여준다. 마지막에는 Karpathy의 243줄 LLM을 Java로 옮겨 아기 이름을 생성한 실험을 소개한다."
---

## 개요

발표자 Barry Burd는 Drew University 교수이자 Java Champion이다. Garden State Java User Group과 New York Java SIG의 공동 리더이고, 『Java For Dummies』를 비롯한 For Dummies 시리즈(Beginning Programming with Java, Flutter, Java Programming for Android Developers, Eclipse, Android Application Development All-in-One)와 『Quantum Computing Algorithms』, Michael McCarthy, Ian Pollock과 함께 쓴 『Concise Guide to the Internet of Things』의 저자다. 발표 끝에 Particle Argon 마이크로컨트롤러 키트 세 개를 경품으로 주겠다고 예고하며 시작한다.

문제의식은 설명에 인용된 Rod Johnson의 말 그대로다. "너무 많은 사람이 Gen AI는 곧 Python이라고 생각한다. 그렇지 않다." 발표자의 장기 프로젝트는 Java로 LLM을 작성하는 것이다. 목표는 GPU에서 빠르게 돌리는 것이 아니라, 질문에 그럴듯하게 추론한 답을 내놓는 LLM 내부에서 무슨 일이 일어나는지 알고리즘을 직접 적어 보며 이해하고 그것을 널리 알리는 것이다. Java는 이런 휴리스틱과 알고리즘을 표현하기에 좋은 언어라고 본다.

발표 순서는 LLM이 하는 일(다음 token 예측), tokenization과 BPE, 뉴런 모델, 벡터·행렬·내적 같은 기본 용어, token embedding, gradient descent, 벡터가 의미를 담는 방식, positional embedding, attention, feed forward이고, 마지막으로 두 가지 실험 결과를 보여준다. 수식보다 비유와 작은 숫자 예제를 중심으로 설명하며, 각 단계마다 Deeplearning4j(DL4J)와 ND4J로 쓴 Java 코드를 붙인다.

## 도입: 한 줄 요약은 "가장 낮은 지점 찾기" [00:02]

발표자는 LLM을 "25단어 이내로" 먼저 설명한다. 구불구불한 선 위를 걷는데 앞뒤로 몇 인치밖에 볼 수 없는 상황에서 가장 낮은 지점을 찾아야 한다고 상상해 보자. "이쪽으로 가는 게 나을까, 저쪽이 나을까?"를 따져 조금 나은 쪽으로 걷고, 도착하면 같은 질문을 반복한다. 이것이 1차원 문제다. 산 위에서 2차원 지형의 낮은 지점을 찾는 문제로 확장할 수 있다. LLM은 이 일을 슬라이드 표기로 "175 billion dimensions"에서 한다(발표자는 GPT-2를 예로 들며 이 숫자를 말했다). 다만 1차원 문제를 단순히 늘린다고 되는 것이 아니라 막대한 계산 능력과 여러 트릭이 필요하고, 그 "여러 가지"를 할 수 있는 만큼 설명하겠다는 것이 이 발표의 목적이다. 도입 슬라이드의 등산객 그림은 Nano Banana로 만든 것이다.

## 문제: LLM은 Python과 GPU 위에서 만들어진다 [02:40]

"The Problem" 슬라이드의 내용은 다음과 같다.

- GPT-3 학습에는 NVIDIA GPU 10,000개가 필요했다
- PyTorch는 고도로 최적화되어 있다
  - 내장 라이브러리
  - GPU 하드웨어와의 깊은 통합(NVIDIA CUDA)
- Apple의 GPU 스택
  - 저수준: Metal Performance Shaders(MPS), Neural Engine, Unified memory
  - 고수준: MLX(NumPy와 비슷)

LLM은 모두 Python으로 작성되어 있고, 발표자는 Java 커뮤니티가 여기에 참여하기를 바란다 [03:12]. 이틀 전 같은 방에서 Heterogeneous Accelerator Toolkit(HAT) 세션이 연달아 열린 것을 반가워한다. Java는 하드웨어에 독립적인 언어로 설계되어 GPU 기술과 어느 정도 불일치가 있지만 LLM에는 GPU가 필요하다. HAT는 Project Babylon의 일부로, Java에서 LLM을 만들고 학습하고 실행할 수 있는 수준으로 끌어올리려는 진행 중인 작업이다. 발표자는 좋은 프로젝트라고 평가하면서도 자신의 관심사는 그쪽이 아니라 알고리즘을 적어 보는 것이라고 선을 긋는다 [04:17].

지금까지는 Deeplearning4j 프레임워크를 써 왔다. DL4J는 NVIDIA GPU의 소프트웨어 측면인 CUDA를 지원하지만, Apple GPU인 MPS는 네이티브로 지원하지 않고, 배열은 off-heap에 저장된다. 상당 부분을 구현했고 남은 작업이 있으며, 9월쯤 World Scientific에서 이 주제로 책을 낼 예정이라고 한다 [05:22].

## LLM이 하는 일: 다음 "token" 예측 [06:00]

슬라이드 "What an LLM does"의 문장은 이렇다. "After analyzing a possibly incomplete string, the LLM decides what to add as the string's next ______." 빈칸에 들어갈 말을 묻자 청중이 "word"라고 답한다.

거의 맞지만 단어 단위에는 문제가 있다. 어떤 언어든 단어 사전은 움직이는 표적이다. 매일 새 단어가 생기고, 쓰이지 않는 단어는 사라지며, 사람 이름 같은 고유명사까지 고려하면 단어 단위로는 다룰 수 없다. 한 단계 작게 문자 단위로 가면 너무 잘게 쪼개진다 [07:27]. 알파벳 한 글자에는 의미 정보가 없고, 문자가 너무 많아 "다음 문자, 다음 문자"를 처리하려면 원하는 것보다 훨씬 많은 계산이 필요하다. 그래서 LLM은 그 중간인 "token"을 다룬다.

## Tokenization과 Byte-Pair Encoding [08:32]

![Text → Tokens: "I've grokked Heinlein's work."의 token과 token ID](../slides/16__yiDvbkUJb8/08m35s.jpg)

발표자는 회의 때마다 "token이 정확히 뭔가요?"라고 묻곤 했다며, 직접 문장을 tokenize해 본다. OpenAI가 Python으로 만든 tiktoken에 "I've grokked Heinlein's work."를 넣은 결과는 다음과 같다.

| token ID | token |
|---|---|
| 40 | `I` |
| 1053 | `'ve` |
| 7128 | ` gro` |
| 74 | `k` |
| 9091 | `ked` |
| 26431 | ` Hein` |
| 33663 | `lein` |
| 338 | `'s` |
| 670 | ` work` |
| 13 | `.` |

공백이 token 앞에 붙는 경우가 있다는 점에 주목할 만하다. token에 붙은 번호는 임의로 부여된 것이고 이를 token ID라고 부른다 [09:37]. 처리 과정은 텍스트를 token으로 나누고, 각 token을 token ID로 치환하는 것이다. 오픈소스로 공개되어 많이 알려진 GPT-2는 발표자 설명으로 약 52,000개의 token을 가진다.

token을 정하는 방법은 Byte-Pair Encoding(BPE)이다. 유용할 만큼 자주 등장하는 문자 시퀀스를 찾아 token으로 삼는다. 학습 텍스트가 "abracadabra" 하나뿐이라고 가정하고 단계별로 따라가 보자 [10:42].

![Byte-Pair Encoding으로 abracadabra를 병합해 가는 과정](../slides/16__yiDvbkUJb8/13m10s.jpg)

1. 시작 시점의 token은 등장하는 문자들, 즉 `a`, `b`, `c`, `d`, `r`이다.
2. 이미 가진 token 중 서로 이웃해 자주 나타나는 "쌍"만 찾는다. `a b`가 두 번 등장하므로 `ab`를 새 token으로 만든다. 텍스트는 `ab r a c a d ab r a`가 된다.
3. `a`와 `b`가 항상 붙어 다니는 것은 아니므로 `a`, `b`도 vocabulary에 그대로 남긴다 [11:44].
4. 이제 `ab` 다음에 `r`이 자주 오므로 `abr`을 token으로 만든다. 텍스트는 `abr a c a d abr a`.
5. `abr` 다음에 `a`가 오므로 `abra`를 만든다. 텍스트는 `abra c a d abra` [12:49].
6. 최종 vocabulary는 `a`, `b`, `c`, `d`, `r`, `ab`, `abr`, `abra`다.

인터넷에서 "훔쳐 올 수 있는" 모든 텍스트로 이를 반복하면 GPT-2의 경우 약 52,000개의 token 집합이 된다.

Python에 tiktoken이 있다면 Java에는 JTokkit(`https://github.com/knuddelsgmbh/jtokkit`)이 있다 [13:56]. 슬라이드의 사용 예는 다음과 같다.

```java
EncodingRegistry registry = Encodings.newDefaultEncodingRegistry();
Encoding encoding = registry.getEncoding(EncodingType.CL100K_BASE);
List<Integer> tokens = encoding.encode("abracadabra");
```

여기서는 직접 token 목록을 만드는 것이 아니라 기존 모델이 쓰는 token으로 "abracadabra"가 어떻게 쪼개지는지 확인하는 용도로 썼다. 발표자는 이로써 token에 대한 미스터리는 풀렸다고 말한다.

## 뉴런과 그 계산 모델 [14:30]

사람의 뇌에는 860억 개의 뉴런이 있다. 뉴런은 다른 세포로부터 입력을 받는 dendrite, 세포체인 soma, 다른 세포로 출력을 내보내는 axon으로 이루어져 있고 정보는 한 방향으로 흐른다.

이를 계산 모델로 바꾸면 입력은 전기화학적 신호의 세기를 나타내는 숫자가 된다 [14:58]. 슬라이드 예제에서는 한 뉴런이 3을, 다른 뉴런이 5를 두 뉴런의 dendrite에 각각 보낸다. 각 dendrite에는 weight가 있어 입력에 곱해지고, 세포체가 이를 합산해 출력한다. 발표자는 74장의 슬라이드를 소화해야 해서 단순화한 그림이라고 미리 밝힌다 [16:03].

- 위 뉴런: weight 2, -3 → `3·2 + 5·(-3) = -9`
- 아래 뉴런: weight -1, 4 → `3·(-1) + 5·4 = 17`

이는 실제 뇌의 뉴런은 물론 LLM의 형식적 뉴런을 설명하기에도 지나친 단순화지만, 작동 방식을 이해하기에는 충분하다. 뉴런이 뉴런에 연결되고 또 연결되는 구조이고, 이 계산은 숫자들의 곱으로 수학적으로 표현할 수 있다.

이어서 발표자가 "흥미로워서" 넣었다는 뉴런 수 비교표가 나온다 [17:08]. 출처는 "Wikipedia (not necessarily reliable, but who cares?)"다.

| "Animal" | Number of Neurons |
|---|---|
| Human | 86 billion |
| Chimp | 22 billion |
| Dog | 520 million |
| Cat | 250 million |
| GPT-2 | 10 million |
| Fruit fly | 100 thousand |

고양이를 좋아하는 발표자는 고양이가 개보다 뉴런이 적다는 사실에 약간 마음이 불편하다고 농담한다.

## 기본 용어: vector, matrix, tensor, dot product [17:50]

수학이 싫으면 몇 분간 콧노래를 불러도 된다고 양해를 구하고 용어를 정리한다.

- Vector: 숫자의 배열(리스트). n차원 공간의 한 점을 나타낼 수 있고, 보통 원점에서 그 점까지의 화살표로 시각화한다. 예: `[2, 1]`. 실제 LLM에서는 2개가 아니라 1,536개의 숫자일 수 있다("1536 Dimensions!"). 발표에서는 작은 vector만 쓴다 [18:14].
- Matrix: 숫자의 직사각형 배열. 하나의 vector를 다른 vector로 바꾼다.
- Tensor: 배열의 배열의 배열... 즉 행렬을 쌓은 것. 발표에서는 깊이 다루지 않는다.
- Dot product(내적): 매우 중요하다. 두 vector의 같은 위치 성분끼리 곱해서 모두 더해 숫자 하나를 얻는다. 슬라이드 예는 `[255,182,193] • [255,0,1]`이다 [19:16]. 발표자는 이 과정을 "절대적인 마법"이라고 부른다.

행렬 곱셈 예는 다음과 같다 [20:24].

```
| 3 5 | | 6 |   | 6×3 + 1×5 |   | 23 |
| 4 2 | | 1 | = | 6×4 + 1×2 | = | 26 |
```

이를 DL4J의 일부인 ND4J("N-Dimensions for J")로 쓰면 다음과 같다.

```java
INDArray matrix1 = Nd4j.create(new double[][]{{3, 5}});

INDArray matrix2 = Nd4j.create(new double[][]{
    {2, -1},
    {-3, 4}
});

INDArray result = matrix1.mmul(matrix2);
```

## 신경망의 모양과 token embedding [21:05]

![Input layer, hidden layers, output layer로 구성된 신경망](../slides/16__yiDvbkUJb8/21m05s.jpg)

LLM은 거대한 뉴런 집합이다. 질문은 이 모델을 어떤 모양으로 구성할 것인가다. 입력층과 출력층 사이에 hidden layer들이 있고, 각 단계는 사실 vector에 대한 행렬 곱셈이다. 어떤 모양으로 뉴런을 배치할지는 수학적으로 어떤 행렬 곱셈, vector 곱셈, 내적을 할 것인가로 번역된다 [21:28].

먼저 텍스트를 token으로 바꾸고, 각 token ID에 vector를 하나씩 배정한다. "I've grokked Heinlein's work."는 다음과 같은 3차원 vector의 집합이 된다 [21:45].

```
[[ 1.3966e+00, -9.9491e-01, -1.5822e-03],  I
 [ 8.7705e-01,  1.7318e+00,  9.2422e-01],  've
 [-9.1578e-01, -4.7787e-01, -1.4319e+00],   gro
 [-1.3237e+00,  7.8692e-01,  1.3818e+00],  k
 [ 1.7168e-01,  2.9102e-01, -5.3271e-01],  ked
 [-9.9625e-02, -1.0917e+00,  9.9373e-01],   Hein
 [-1.0447e+00, -3.1836e-01, -1.2352e+00],  lein
 [-6.9981e-01,  3.8745e-02, -1.8313e+00],  's
 [ 1.6024e+00, -6.6941e-01, -1.0676e+00],   work
 [-1.0867e+00,  8.8054e-01,  1.5542e+00]]  .
```

이 숫자들은 처음에는 임의로 배정된다. 이를 token embedding이라고 부르는 이유는 token에 연결된 숫자를 이 예제에서는 3차원 공간에 "embed"하기 때문이다 [22:32]. 각 vector는 3차원 공간의 한 점이다. GPT-2에서는 발표자 설명으로 1,536차원 공간의 점이다.

## 다이얼 조정: 옛날 TV 안테나 비유 [23:10]

발표자는 청중에게 옛날 아날로그 TV를 조정해 본 적이 있는지 묻는다. 누군가 TV 앞에 가서 색, 수직, 수평 다이얼을 돌리거나 안테나를 움직여 거의 맞춰 놓고 돌아서면, 가족들이 "안 돼, 계속 만지고 있어야 해, 네가 안테나의 일부야!"라고 외치던 경험이다.

LLM이 embedding vector의 숫자들로 하는 일이 바로 그것이다 [23:34]. 각 숫자를 하나의 다이얼로 생각하면 된다. 아날로그 TV 다이얼 몇 개를 맞추는 것과 1,750억 개의 다이얼을 한꺼번에 맞추는 것은 전혀 다른 일이지만, 모델 학습이란 결국 그 많은 다이얼을 조정하는 것이다. GPT-2는 이미 오래된 모델이고 요즘 모델은 훨씬 크다는 점도 덧붙인다. 슬라이드에서는 embedding 숫자들 위에 다이얼 아이콘을 겹쳐 이 비유를 보여준다.

## Gradient descent와 local minimum [24:38]

다이얼을 조정하는 메커니즘은 gradient descent의 한 형태다. 발표 초반의 등산객이 아주 많은 차원의 지형에서 낮은 지점을 찾는 것이다. "Gradient Descent" 슬라이드는 X, Y 좌표와 Elevation(Cost) 축을 가진 그릇 모양 곡면 위로 hiker가 내려가는 애니메이션이다(초안은 Gemini 3.1 Pro로 만들었다고 표기).

![Local Minimum: hiker가 가짜 최저점에 갇힌 모습](../slides/16__yiDvbkUJb8/25m10s.jpg)

하지만 이 그림은 최저점이 하나뿐이라 약간 오해를 부른다. 실제로는 최저점 후보가 수백만 개 있고, 진짜 최저점이 아닌 가짜 최저점, 즉 local minimum에 갇히기 쉽다. "Local Minimum" 애니메이션에서 hiker는 어느 방향을 둘러봐도 오르막뿐인 지점에 도달해 움직이지 않는다. LLM 학습은 이런 함정을 피하도록 설계된다.

Eclipse Deeplearning4j로 gradient descent를 하는 코드는 다음과 같다 [25:42]. 슬라이드에는 "First draft by Claude 4.5 Sonnet, Verified and tested by a human"이라고 적혀 있다. 발표자는 이런 코드가 존재한다는 것만 알면 된다며 화면을 오래 두지 않았다.

```java
// Configure the neural network
MultiLayerConfiguration conf = new NeuralNetConfiguration.Builder()
        .updater(new Sgd(0.01))
        .list()
        .layer(0, new DenseLayer.Builder().nIn(1).nOut(10)
                .activation(Activation.RELU).build())
        .layer(1, new OutputLayer.Builder(LossFunctions.LossFunction.MSE)
                .activation(Activation.IDENTITY)
                .nIn(10).nOut(1).build())
        .build();

// Initialize the model
MultiLayerNetwork model = new MultiLayerNetwork(conf);
model.init();
model.fit(dataSet);
```

## 벡터는 어떻게 의미를 담는가 [26:20]

`[2, 1]`이라는 vector는 여러 의미를 가질 수 있다. 슬라이드의 그림(Sonnet 4.6 Extended로 생성)은 세 가지 해석을 보여준다.

- 키가 너비의 두 배인 사람(Height = 2 × Width)
- 동쪽으로 두 블록, 북쪽으로 한 블록 이동
- 설탕 2컵과 물 1컵으로 만드는 simple syrup

token에 vector를 임의로 배정한 시점에는 아직 의미가 없다. 다이얼을 조정해 의미를 갖게 만들어야 한다 [26:52].

![king, queen, male, female, cow, bull의 vector 관계](../slides/16__yiDvbkUJb8/27m25s.jpg)

고전적인 예가 king, queen, male, female, cow, bull의 vector다. king에서 male을 빼고 female을 더하면 queen이 된다. 마찬가지로 bull에서 male을 빼고 female을 더하면 cow가 된다 [27:56]. vector의 숫자들이 문장의 의미에서 의미 있는 역할을 한다는 것이다.

![Similarity: RGB 공간에서 RED, PINK, CYAN의 dot product](../slides/16__yiDvbkUJb8/28m25s.jpg)

이어서 RGB 예제로 dot product가 유사도를 나타낸다는 점을 보인다. 각 색은 0~255의 빨강, 초록, 파랑 값을 가진 vector다.

- RED = `[255, 0, 0]`, PINK = `[255, 182, 193]`, CYAN = `[0, 255, 255]`
- PINK · RED = `(255·255) + (182·0) + (193·0) = 65025`
- CYAN · RED = `(0·255) + (255·0) + (255·0) = 0`

PINK와 RED의 내적은 양수다("65025, 아주 유익하죠"라는 농담과 함께). 반면 CYAN과 RED의 내적은 0이다. RED는 빨강뿐이고 CYAN은 빨강이 전혀 없기 때문에 공통점이 없다 [29:00]. 따라서 dot product는 어떤 token이 어떤 token과 관련되어 있는지 알아내는 유용한 도구다. 설탕, 지방, 단백질 양처럼 다른 축으로 생각해도 된다.

## Positional embedding [30:03]

token embedding에 한 가지를 더한다. 단어가 문장의 어느 위치에 있는지 알려주는 숫자다. 문장 "Then the cat sat on the mat."에서 두 번 나오는 "the"는 token embedding이 `[0.08, 0.13, 0.55]`로 똑같다. 여기에 위치를 나타내는 vector를 더해 input embedding을 만든다.

| token | token embedding | + positional | = input embedding |
|---|---|---|---|
| Then | [0.34,0.27,0.88] | [1,1,1] | [1.34,1.27,1.88] |
| **the** | [0.08,0.13,0.55] | [2,2,2] | **[2.08,2.13,2.55]** |
| cat | [0,12,0.54,0.73] | [3,3,3] | [3,12,3.54,3.73] |
| sat | [0.01,0.43,0.08] | [4,4,4] | [4.01,4.43,4.08] |
| on | [0.32,0.35,0.41] | [5,5,5] | [5.32,5.35,5.41] |
| **the** | [0.08,0.13,0.55] | [6,6,6] | **[6.08,6.13,6.55]** |
| mat | [0.11,0.57,0.26] | [7,7,7] | [7.11,7.57,7.26] |
| . | [0.71,0.32,0.64] | [8,8,8] | [8.71,8.32,8.64] |

(cat 행의 `0,12`는 슬라이드 표기 그대로다.) 슬라이드는 positional 열 아래에 "???"를 달아, 실제 positional embedding이 이렇게 단순한 정수가 아님을 암시한다. 결과는 여전히 임의의 숫자 묶음처럼 보이고, 화면이 선명해지도록 안테나를 움직이듯 튜닝이 필요하다.

## Attention: LLM의 심장 [30:35]

2017년 Google Research의 유명한 논문 "Attention Is All You Need"가 AI에 혁명을 일으켰다. 핵심 아이디어는 원하는 일을 실제로 해내는 뉴런 아키텍처를 만들자는 것이었고, attention은 그 알고리즘의 심장이다 [31:07].

"The cat sat on the mat"을 예로 들면 단어가 다른 단어에 주의를 기울여야 하는 방식이 여러 가지 있다.

- 문법 구조: sat의 주어는 무엇인가? cat이다(subject/verb). mat의 전치사는 무엇인가? on이다(preposition/object). 그래서 mat은 on에, sat은 cat에 주의를 기울여야 한다.
- 의미: mat 위에 무엇이 있는가? mat은 cat에 주의를 기울여야 한다. 누가 앉았는가? sat은 cat에 주의를 기울여야 한다.
- 순서: mat 앞에 오는 단어는 the이고, sat 앞에 오는 단어는 cat이다 [32:11]. 각 단어는 자기보다 앞에 나온 단어 중 어떤 것이 여러 방식으로 중요한지 알아야 한다.

![Long-range dependency 예: him이 가리키는 것은 poet](../slides/16__yiDvbkUJb8/33m40s.jpg)

장거리 의존성(long-range dependency)의 예로는 Marcel Proust의 문장을 든다 [33:18]. 영어 번역 기준 958단어에 이르는 한 문장의 시작 부분이다. "Their honour precarious, their liberty provisional, ... like that of the poet who one day was feasted at every table, ... turning the mill like Samson and saying like him: ..." 여기서 him이 가리키는 것은 한참 앞의 poet이다. LLM은 이런 관계도 추적해야 한다.

## Query, Key, Value로 attention 계산하기 [34:20]

그렇다면 LLM은 mat이 cat에 주의를 기울여야 한다는 것을 어떻게 표현할까? 답은 dot product, 정확히는 "거의" dot product다. 발표자가 임의로 정한 3차원 값으로 설명한다.

- cat = `[2.0, 1.0, 5.0]`
- mat = `[3.0, 2.0, 4.0]`
- 질문: "What's on me (the mat)?"

두 vector의 내적을 그냥 구하면 아무것도 알려주지 않는다 [35:24]. 내적을 구하기 전에 cat과 mat에 각각 행렬을 적용해야 한다.

- mat에 적용하는 행렬은 query matrix다. mat이 "내가 알아야 할 정보가 무엇인가?"를 묻는 역할이다.
- cat에 적용하는 행렬은 key matrix다. cat이 "나는 이런 정보를 제공한다"고 알리는 역할이다.

이 행렬들은 처음에 무작위 값으로 시작한다. 학습 과정은 다음과 같다 [36:30].

1. 각 행렬에 해당 token을 곱한다.
2. 내적을 구해 숫자를 얻고, 그것이 다음 단어를 어떻게 예측하는지 본다.
3. 실제 다음 단어와 얼마나 차이가 나는지 metric을 적용해 오차 숫자를 매긴다.
4. 주변의 작은 지형에서 어느 방향으로 가야 오차가 조금 줄어드는지 보고 그쪽으로 걷는다.
5. 이를 "zillion" 번 반복하며 다음 token 예측이 조금씩 나아지도록 행렬을 조정한다 [37:34].

여기에는 비결정성도 섞인다. 일부 값을 무시하는 식으로 약간의 무작위성을 넣는 여러 트릭이 있다. 중요한 점은 행렬이 cat이나 mat이라는 단어 자체에 연결된 것이 아니라 "cat이 mat 앞에 온다"는 관계에 연결된다는 것이다. 다양한 텍스트로 층층이 시도를 거듭해 모델이 그럴듯한 결과를 내면 튜닝을 멈추고 모델을 공개한다 [38:39].

정확성을 위해 행렬이 하나 더 있다. value matrix는 내적을 구한 뒤 문장의 모든 단어로부터 얻은 값을 더할 때 쓴다. 결국 LLM 학습이란 그럴듯한 답을 얻기 위한 최적의 행렬들을 찾도록 수많은 행렬 값을 조정하는 일이다.

잠시 잊었던 중요한 점을 기억해 낸다 [39:45]. attention 연산의 많은 부분은 병렬로 수행할 수 있다. 이전의 언어 모델 시도들은 최적화 단계를 하나씩 순차적으로 수행했지만, 2017년 논문의 attention 메커니즘은 많은 부분을 병렬화할 수 있게 했다. 병렬이라는 것은 GPU를 쓰라는 뜻이고, 이전 방식으로는 얻을 수 없던 효율을 얻게 된다.

attention의 Java 코드는 "길지도 어렵지도 않다" [40:50]. 슬라이드 코드는 다음과 같다.

```java
var inputEmbedding = Nd4j.randn(5, 3);
var wQuery = Nd4j.randn(3, 3);
var wKey = Nd4j.randn(3, 3);
var wValue = Nd4j.randn(3, 3);

var queryVectors = inputEmbedding.mmul(wQuery);
var keyVectors = inputEmbedding.mmul(wKey);

var attentionScores = queryVectors.mmul(keyVectors.transpose());
IO.println("Attention Scores:\n" + attentionScores);

var attentionWeights = Transforms.softmax(attentionScores);
IO.println("Attention Weights:\n" + attentionWeights);

IO.println("Sums of attention weights:\n" + attentionWeights.sum(true, 1));

var valueVectors = inputEmbedding.mmul(wValue);
var weightedValues = attentionWeights.mmul(valueVectors);
IO.println("Weighted Values:\n" + weightedValues);
```

5개 token, 3차원 embedding을 무작위로 만들고 query/key/value 가중치 행렬도 무작위로 만든다. query와 key의 전치를 곱해 attention score를 얻고, softmax로 attention weight를 만든 뒤 value vector에 곱한다. 출력 슬라이드("Java Code's Output")를 보면 다음과 같은 특징이 드러난다.

- Attention Scores: 5×5 행렬로 `4.4581`, `-12.0202`, `16.3760`, `-29.3281` 같은 다양한 크기의 값이 섞여 있다.
- Attention Weights: softmax를 거쳐 각 행이 확률 분포가 된다. 예를 들어 첫 행은 `[0.0399, 2.0323e-5, 0.9094, 0.0503, 0.0004]`로 세 번째 token에 대부분의 주의가 쏠리고, 셋째·넷째 행은 첫 번째 token에 `1.0000`이 몰린다.
- Sums of attention weights: 모든 행의 합이 `1.0000`이다.
- Weighted Values: 5×3 행렬. 셋째와 넷째 행이 `[0.8366, -0.5328, 3.4784]`로 같은데, 두 행 모두 attention weight가 첫 번째 token에 거의 전부 몰려 있기 때문이다.

## Feed forward: 비선형성을 표현하기 [41:20]

attention 다음에 각 layer에서 수행하는 단계가 하나 더 있다. feed forward다. 선형(linear)은 "곧은 것", 비선형(nonlinear)은 "물결치는 것"이다.

- Linear: `2x + 3y + 1` (평면)
- Non-linear: `x² + y² + xy + 2x + 3y + 1` (그릇 모양 곡면)

지금까지 설명한 뉴런은 전적으로 선형이다. 문제는 언어가 본질적으로 선형이 아니라는 것이다 [41:56].

- 선형 언어: "good" = 5, "great" = 10, "terrific" = 15라면 "It was a good, great, terrific meal."은 5 + 10 + 15 = 30. 아주 드물게 이렇게 누적되는 경우도 있다.
- 비선형 언어: "good" = 5, "not" = -1이라면 "The meal was not good."은 -1 + 5 = 4가 되지만 실제로는 -5여야 한다. not은 문장 전체의 의미를 뒤집는다.

따라서 attention처럼 선형 연산에만 의존해서는 다음 token을 예측할 수 없다.

LLM은 "knob을 조정하며" 학습한다 [42:55]. `2x + 3y + 1`이라면 2, 3, 1을 조정하면 된다(실제로는 정수가 아닌 부동소수점이다). 그렇다면 `x¹⁶ + y² + xy + 2x + 3y + sin(x)`처럼 비선형 함수는 knob 조정으로 어떻게 학습할까 [43:00]? 2x의 2, 3y의 3, 심지어 지수인 16과 2를 조정하는 것은 상상할 수 있다. 하지만 sin(x)는 어떻게 조정하나? 그것은 tangent일 수도 있고 다른 기묘한 비선형 함수일 수도 있다. 그래서 비선형 함수를 뉴런으로 표현해야 하며, 그것이 feed forward가 하는 일이다.

## Universal Approximation Theorem과 GeLU [44:04]

![Universal Approximation Theorem: 임의의 곡선을 작은 bump들로 근사](../slides/16__yiDvbkUJb8/44m25s.jpg)

0에서 5 사이에서 오르내리는 임의의 곡선을 뉴런으로 어떻게 표현할까? 발표자가 "꽤 영리한 트릭"이라고 부르는 universal approximation theorem이 답이다. 선형이든 비선형이든 어떤 함수도 여러 개의 "bump(혹)"로 표현할 수 있다. bump를 더 잘게, 더 많이 쓸수록 근사가 정확해지고, 정리는 bump를 계속 늘리면 임의의 정확도에 도달할 수 있다고 말한다. 그리고 bump 하나는 선형 식으로 표현할 수 있다.

![GeLU를 적용한 뉴런 두 개](../slides/16__yiDvbkUJb8/45m10s.jpg)

그래서 뉴런은 입력에 weight를 곱해 더하기만 하는 대신 GeLU 함수를 적용한다 [45:10]. GeLU는 비선형이고, 음수 쪽에서는 0 근처에 머물다 살짝 아래로 내려갔다가 양수 쪽에서는 거의 직선으로 올라가는 모양이다. 앞서 본 두 뉴런(`3·2 + 5·(-3) = -9`, `3·(-1) + 5·4 = 17`)에 GeLU를 붙이고, GeLU 함수 두 개를 조합하면 bump를 만들 수 있다. weight와 다른 숫자들을 조정하면 임의의 크기, 임의의 너비, 곡선 위 임의의 위치에 bump를 만들 수 있다.

LLM에서는 attention 다음에 GeLU를 적용하는 뉴런들을 거치며 다양한 곡선을 점점 더 정밀하게 근사한다 [46:17]. GeLU 함수와 그에 연결된 행렬들이 bump의 너비와 위치를 결정하고, 그 다이얼들을 하나씩 계속 조정한다. attention과 feed forward, 이 둘이 LLM의 심장이다.

feed forward의 Java 코드는 "놀랄 만큼 단순하다" [47:20].

```java
INDArray out1 = x.mmul(weights1).addiRowVector(bias1);
INDArray out2 = gelu(out1);
INDArray out3 = out2.mmul(weights2).addiRowVector(bias2);
```

## 실험 1: vibe coding으로 만든 LLM [48:05]

발표자는 두 가지 실험을 소개한다. 첫 번째 "Experiment" 슬라이드 내용은 다음과 같다.

- Vibe coding
- 일주일 소요
- 학습에 열흘
  - AMD Ryzen 9 9900X 12-Core Processor
  - 32GiB System Memory
  - NVIDIA GeForce RTX 3060 (12GB) 2장
- 프롬프트: "Quantum computing is fascinating"
- 응답: "κ Ramleanor ?apacity formulation diabeticStatement annot Ramalf concedejacɛ ?ulg Ort starved diabetic?IL concede?????? oily diabetic erase PIN grievances ?achealf dat R starvedrpmograpirling PIN diabetic functional ?W Kittblem?HOTai PIN ?ornellGre sleepyTai Kenn Met disturbing"

일주일을 "낭비"했다고 자조하며, 자기처럼 이 모델도 주의력 결핍 장애가 있는 것 같다고 농담한다.

## 실험 2: Karpathy의 243줄 LLM을 Java로 [48:22]

비교 기준으로 먼저 "Randomly generated baby names" 슬라이드를 보여준다. 문자열을 무작위로 생성하면 `ddru`, `lkvkri`, `inocly`, `isiefq`, `ovhwsz`, `xzlrwd`, `dxgcq`처럼 이름이라고 보기 어려운 결과가 나온다.

두 번째 실험은 Karpathy가 쓴 243줄짜리 LLM 코드다. Karpathy에게 발표에서 보여줘도 된다는 허락을 받았다고 한다.

- Karpathy의 243줄 LLM
- Java로 "vibe translate"
- 아기 이름 목록으로 학습
- 새로운 이름 생성
- 1분 이내에 실행 (발표자가 쓰는 오래된 Intel Mac 노트북 기준. "Intel Mac을 쓰다니 불쌍하다"는 반응을 예상하며 웃는다)

결과("inference (hallucinated names)")는 다음과 같다 [49:24].

```
sample  1: shade     sample 11: amara
sample  2: saeyle    sample 12: arin
sample  3: jara      sample 13: paeli
sample  4: aryan     sample 14: bilyle
sample  5: dlana     sample 15:
sample  6: amela     sample 16: arian
sample  7: kazd      sample 17: kisha
sample  8: jana      sample 18: kahan
sample  9: keria     sample 19: anane
sample 10: jahan     sample 20: hahaiy
```

대부분 실제 이름은 아니지만 몇몇은 실제 이름이고, 무작위보다 훨씬 그럴듯한 아기 이름을 만들어 낸다. 아기 이름을 고민 중인 사람이 있다면 참고하라는 농담과 함께 발표가 끝난다. 별도의 Q&A는 없었다.

## 정리

- LLM의 기본 동작은 "불완전한 문자열 다음에 올 token 예측"이다. token은 단어와 문자 사이 단위로, BPE가 자주 붙어 나오는 쌍을 반복 병합해 vocabulary를 만든다. Java에서는 JTokkit으로 tiktoken과 같은 tokenization을 할 수 있다.
- token은 임의의 vector(embedding)로 시작하고, 학습은 gradient descent로 수많은 "다이얼"을 조정해 vector와 행렬이 의미를 갖게 만드는 과정이다. 실제 지형에는 local minimum이 많아 그 함정을 피하는 것이 학습의 과제다.
- dot product가 유사도의 핵심 도구다. attention은 query/key 행렬을 적용한 뒤 내적과 softmax로 각 token이 앞선 token 중 무엇에 주의를 기울일지 정하고, value 행렬로 결과를 합친다. 연산 대부분이 병렬화되기 때문에 GPU가 결정적으로 중요해졌다.
- 언어는 비선형이므로("not good") feed forward 단계에서 GeLU 같은 비선형 활성화 함수를 쓴다. universal approximation theorem에 따라 bump를 조합해 임의의 함수를 근사할 수 있다.
- attention과 feed forward 모두 ND4J로 몇 줄이면 표현된다. LLM 내부를 이해하기 위한 학습용 구현에 Python이 필수는 아니다.
- 실험 결과는 엇갈렸다. vibe coding으로 만든 모델은 열흘 학습하고도 무의미한 출력을 냈지만, Karpathy의 243줄 LLM을 Java로 옮긴 버전은 1분 학습만으로 그럴듯한 이름을 생성했다.
