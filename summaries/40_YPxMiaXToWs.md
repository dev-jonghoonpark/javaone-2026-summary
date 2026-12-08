---
index: 40
id: YPxMiaXToWs
title: "Caching for Agentic Java Systems: Internal, Distributed, and Semantic"
title_ko: "에이전틱 Java 시스템을 위한 캐싱: 내부, 분산, 시맨틱 캐시"
speakers: ["Dmitry Polyakovsky (Oracle)"]
type: talk
category: ai
tags: ["Caching", "Caffeine", "Valkey", "Redisson", "Semantic Cache", "Vector Search", "HNSW"]
tldr: "Caffeine 인메모리 캐시, Redisson+Valkey 분산 캐시와 rate limiter, 그리고 Valkey Search의 벡터 유사도 검색으로 비슷한 질문의 LLM 응답을 재사용하는 시맨틱 캐시를 계층적으로 구성하는 방법과 유사도 임계값 설정의 위험을 데모로 보여준다."
---

## 한눈에 보기
OCI Cache(매니지드 Redis/Valkey) 리드 엔지니어 Dmitry Polyakovsky가 에이전틱 시스템에서 캐싱을 아키텍처의 핵심 관심사로 다룬다. 인메모리 캐시는 빠르고 쉽지만 서버마다 내용이 다르고, 분산 캐시는 일관성과 내구성을 주는 대신 네트워크 지연이 생기며, Valkey의 client-side caching으로 둘의 장점을 함께 얻을 수 있다. 발표의 중심은 시맨틱 캐시로, DB를 보호하려고 캐시를 쓰듯 비싼 LLM 추론을 줄이려고 입력을 벡터화해 의미가 비슷한 이전 응답을 재사용한다. TTL에 더해 "유사도"라는 두 번째 축이 생기며, 임계값을 너무 낮추면 엉뚱한 답이 나온다는 점을 Micronaut 데모로 보여준다.

## 주요 내용
### 인메모리 캐싱: Caffeine [01:04]
- ConcurrentHashMap부터 Guava, Caffeine(나노초 단위 응답)까지. 느린 쿼리 결과를 TTL과 함께 저장하는 대신 원본과 일시적으로 어긋나는 트레이드오프
- 장점: 빠르고 별도 인프라 불필요. 단점: 서버마다 다른 캐시, 재시작 시 유실(전체 재시작이면 DB에 부하 몰림), 캐시 조회·flush 같은 운영 도구 부족
- Micronaut 데모: 5초 걸리는 계산을 캐싱, `expire-after-write`와 stats 메트릭 엔드포인트
- 키 단위 TTL을 줄 수 없어 단기·중기·장기 캐시를 따로 만들어야 하는 점이 아쉬움

### 분산 캐싱: Redis/Valkey [06:20]
- Memcached, Coherence, Ehcache(Terracotta)도 있지만 Redis/Valkey에 집중. Valkey는 약 2년 전 라이선스 변경으로 Redis 7.2에서 갈라진 fork이며 현재 Redis 8, Valkey 9가 조금씩 달라지는 중
- 모든 서버가 같은 캐시를 보고, 비동기 복제(OCI Cache는 primary당 replica 최대 4개, 1초 미만 지연)와 sharding(클러스터 모드 최대 100노드, 노드당 500GB)으로 확장
- `valkey-cli`로 직접 조회·삭제 가능. 캐시, job queue, 세션 저장, rate limiter, lock까지 한 기술로 처리
- Client-side caching: Valkey가 어느 클라이언트가 어떤 키를 가져갔는지 추적해 변경 시 무효화 메시지 전송. Redisson은 Caffeine 연동 지원. 추적 메타데이터가 메모리를 쓰므로 키 패턴 단위로 추적하는 선택도 가능
- 로컬호스트 Valkey(마이크로초 지연, AOF/RDB 영속성), Kubernetes pod, 클라우드 서비스 등 배포 옵션

### Java 클라이언트와 Redisson 데모 [12:33]
- 가벼운 Jedis, 중간의 Lettuce, 고수준 추상화가 풍부한 Redisson. 공식 Valkey Java 클라이언트는 Jedis 기반
- Redisson `MapCache`로 키마다 TTL 지정 가능
- 분산 rate limiter를 세 줄로 구현(이름, rate·간격·타입 설정, `tryAcquire`). 서버별 제한은 서버 수가 바뀌면 전체 한도도 바뀌므로 전역(overall) 제한을 선호. 고객 ID를 키로 플랜별 요청 제한 가능
- 규모가 크면 캐시용과 rate limit용 클러스터를 분리

### 시맨틱 캐싱의 개념과 벡터 수학 [21:58]
- 일반 캐시는 입력 해시의 정확 일치, 시맨틱 캐시는 의미 유사도로 매칭. TTL과 유사도 임계값이라는 두 축(Redwood City 날씨 대신 San Mateo는 괜찮지만 Los Angeles는 곤란)
- DB를 위해 DBA를 행복하게 하듯 LLM 비용을 줄여 CFO를 행복하게. 임베딩 생성은 추론보다 훨씬 저렴
- 유사도 측정: cosine similarity(각도), Euclidean/L2(제곱근 생략으로 연산 절약), inner product(방향 정렬). 정규화된 단위 벡터에선 inner product가 cosine과 같음

### HNSW와 메모리 비용 [28:16]
- 수백만 벡터를 brute force로 비교할 수 없어 HNSW 기반 근사 최근접 탐색 사용(log n). 위층은 고속도로, 아래층은 동네 길에 비유, 노드당 이웃 약 16개
- 벡터 수가 많을수록 층이 늘어남(1만 개면 4~5층, 1억 개면 십여 층)
- Llama 3.1 임베딩은 약 4,000차원, float32면 벡터당 16KB. 100만 개면 최하층만 16GB. 큰 데이터셋엔 IVF, product quantization으로 메모리와 정확도를 맞바꿈

### 시맨틱 캐시 흐름과 저장 구조 [32:31]
- 입력 벡터화 → Valkey Search로 유사도 검색 → 임계값 이상이면 캐시 조회 → 없으면 LLM 추론 후 저장
- 임계값은 요청마다 지정 가능(0.9에서 못 찾으면 0.8 재검색도 가능). 거리 지표나 차원 수는 인덱스 생성 시 정의
- 저장 방식 1: `doc:` 프리픽스(벡터+입력)와 `cache:` 프리픽스(응답+TTL)로 키 분리. 방식 2: 하나의 hash에 담고 Valkey 9·Redis 8의 hash field expiration으로 필드별 만료
- 캐시 없는 벡터는 쓸모가 적으니 만료 정책을 함께 설계. 데이터가 희소하면 시맨틱 캐시가 부적합
- Valkey Search는 벡터 검색부터 시작해 최근 full-text 검색을 추가. 모듈(동적 라이브러리)이라 직접 운영하거나 지원하는 클라우드를 써야 함

### 데모: 수도 질문 [43:06]
- "Capital of France"는 Ollama로 추론 후 저장, "France capital"은 캐시에서 즉시 응답
- 임계값을 낮게 두자 "German capital"에도 Paris가 반환되는 오류. 임계값을 높이자 새 추론과 새 벡터가 저장됨
- 코드: Ollama4j로 임베딩 생성 → bytes 변환 → Redisson으로 검색, 클라이언트 측에서 임계값 필터링, 시작 시 HNSW·cosine·차원 수를 지정해 인덱스 생성

## 인상적인 포인트
- "We want to make our DBAs happy with regular caching and our CFOs happy with semantic caching": 시맨틱 캐시의 목적을 한 문장으로 정리
- 유사도 임계값을 낮췄더니 독일 수도를 Paris라고 답한 데모("we just caused a geopolitical incident")
- 4,000차원 벡터 하나가 16KB인데 캐시할 응답은 "capital of France is Paris" 한 줄: 벡터 저장 비용이 캐시 값보다 클 수 있다

## 실무 적용 포인트
- 지연이 중요하고 일관성이 덜 중요하면 Caffeine, 서버 간 일관성이 필요하면 Valkey/Redis, 둘 다 필요하면 client-side caching을 검토한다
- 서버 수에 따라 한도가 바뀌지 않도록 rate limit은 Redisson `RRateLimiter` 같은 중앙 저장소로 구현한다
- 시맨틱 캐시는 도메인별로 유사도 임계값을 검증하고, 벡터와 응답의 TTL을 함께 설계하며, 벡터 차원 수로 메모리를 미리 계산한다
- 정규화된 임베딩이라면 inner product로 cosine 계산을 대체해 연산을 줄인다
