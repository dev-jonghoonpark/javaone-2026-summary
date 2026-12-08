---
index: 34
id: BeWOPypQ2CY
title: "Full-Stack AI in Java: From Cassandra to CarPlay - A Production SaaS Story"
title_ko: "Java로 만든 풀스택 AI: Cassandra부터 CarPlay까지, 프로덕션 SaaS 이야기"
speakers: ["Stephan Wald (BASIS International Ltd.)"]
type: talk
category: case-study
tags: ["LangChain4j", "Cassandra", "pgvector", "Spring", "webforJ", "Multi-tenancy", "LLM Cost"]
tldr: "민감한 HR 데이터를 다루는 AI SaaS SkillsPilot을 Python 없이 Cassandra, pgvector, LangChain4j, core Spring, webforJ, Flutter로 구축한 경험을 공유하며, 타입 안전성·virtual threads·테넌트 격리·모델 선택에 따른 최대 196배 비용 차이를 교훈으로 제시한다."
---

## 한눈에 보기
BASIS International의 Stephan Wald가 원격·하이브리드 팀을 위한 AI 기반 팀 성과 인사이트 플랫폼 SkillsPilot의 구축 사례를 소개한다. 직원 설문, 목표 설정과 후속 관리, 업무 위임을 대화형 AI로 처리하며, 사용자는 주로 WhatsApp, Teams, 웹 채팅, 그리고 차량(Android Auto/CarPlay)을 통해 AI와 대화한다. 핵심 메시지는 AI는 결국 HTTP 위의 오케스트레이션이므로 프로덕션 AI도 Java만으로 충분하고, 타입 검사와 동시성, 일관된 툴체인이 오히려 강점이라는 것이다. 민감 데이터를 다루기 때문에 테넌트별 키스페이스와 암호화, 온프레미스 배포, EU 규제 대응을 처음부터 설계에 넣었다. 마지막으로 다시 한다면 무엇을 다르게 할지와 AI의 데이터 접근 통제에 대한 우려를 솔직하게 정리한다.

## 주요 내용
### SkillsPilot과 TRM AI [01:05]
- 커뮤니케이션 패턴과 번아웃 위험 같은 HR 신호를 처리하는 플랫폼. AI가 플랫폼 내부의 운영체제 역할을 하며 리더십을 돕는 것이 목적
- 현재 closed beta, HR 전문가 팀이 컨설팅 형태로 제공. 직원 2만 명 이상의 유럽 대형 식료품 소매업체 등이 고객
- 기능: 자연어 채팅형 직원 설문, 연간 목표 설정과 잦은 nudge·후속 관리, 실행 가능한 형태로 다듬는 업무 위임
- CRM에 빗대 TRM(team relation management)이라 부름. 약 1,000명의 활성 베타 사용자, 1만 동시 사용자 설계, 상호작용 99%에서 200ms 미만 지연 목표

### 스택과 Java를 고른 이유 [06:18]
- Cassandra(운영 데이터) + pgvector(RAG), LangChain4j, Spring Boot가 아닌 core Spring(필요한 것만 조립), 웹은 webforJ, 모바일·차량은 Flutter
- Python에선 Pydantic 같은 라이브러리를 챙겨야 하는 타입 검사가 Java에선 기본. 같은 툴체인이라 팀원 간 환경 차이가 없음
- `@AiService`, 프롬프트·메시지 어노테이션 사용. 프롬프트는 하드코딩하지 않고 DB에 테넌트·부서별로 파라미터화하고, 회사 고유 어휘·말투도 DB로 조정
- 병렬 LLM 호출: Python은 잘못 짜면 저부하 테스트에선 안 보이다가 스케일에서 순차 실행 병목이 드러남. Java virtual threads는 기본적으로 블로킹 걱정 없이 병렬 호출

### Cassandra 설계 [13:37]
- 클러스터 복제와 과반 노드만 살아 있으면 서비스 가능, 채팅 로그 같은 쓰기 스트림에 최적
- 이메일·테넌트 멤버십·사용 로그를 해시와 modulo로 버킷팅해 파티션을 계산상 100MB 미만으로 유지
- SSO 후 사용자를 테넌트에, 테넌트를 클러스터(EU/US, 전용 클러스터, 온프레미스)에 매핑하는 2단계 구조. 키스페이스로 테넌트 격리
- TTL로 세션·JWT·감사 로그 자동 만료, 정리 작업 불필요. Cassandra 자체가 Java라 드라이버도 빠르게 나옴
- 토큰 사용량 로그를 Cassandra에 스트리밍하고 roll-up 테이블로 청구 가능한 단위(일·월)로 자동 집계. 이 용도엔 JFR이 아니라 DB 사용

### 배포 구조와 프라이버시 [18:49]
- Maven으로 JAR 빌드. Flutter용 REST 엔드포인트, webforJ는 같은 JVM에 JAR를 의존성으로 넣어 UI와 서비스가 함께 동작
- 처음부터 온프레미스 배포를 요구사항으로 둠. 테넌트별 암호화 키스토어로 민감 데이터를 Spring 계층에서 암·복호화
- 프롬프트 상속: 시스템 기본 → 테넌트 → 부서 순 오버라이드(예: SMART 목표 검증). 새 고객 설정은 DB 레코드만 추가
- LangChain4j 덕에 모델 전환이 설정 변경 수준. Ollama로 자체 호스팅, 저가 GPU로 백그라운드 작업 처리, AWS spot 인스턴스로 야간 "수면" 정리 작업 수행
- EU AI Act는 직장 내 감정 분석을 금지하므로 설계 단계부터 감사와 규제 대응

### 모델 비교와 실패 사례 [30:28]
- 같은 SMART 목표 판정 과제로 Mistral Small부터 Mistral Large, GPT Nano, GPT, Claude Sonnet·Opus까지 비교(로그 스케일, 오차 막대 포함). 최저가와 최고가 차이 196배, Mistral Small이 정확하면서 가장 저렴
- 큰 모델은 과하게 작업하거나 장황해지기도 함. 일을 해낼 수 있는 가장 작은 모델을 쓰라
- 비용 절감 패턴: semantic caching, model routing, spot 인스턴스, 자체 GPU
- 실패: GPT-5 Nano가 답 대신 JSON schema를 되돌려줌, JSON 라벨을 독일어로 번역, Mistral 3의 자기모순 출력. 작은 모델은 결과가 더 일관적이었음
- 임베딩 버전 관리를 나중에 붙이느라 고생함

### 프런트엔드와 교훈 [38:00]
- GraalVM native image는 우선순위가 낮음. Java 25로 충분히 빠르고 사람이 응답을 읽는 속도가 병목. 일반 컨테이너 사용
- webforJ는 엔티티와 UI 필드를 Java 수준에서 바인딩해 작은 팀의 생산성을 높임. Flutter로 Android 앱과 Android Auto 배포, CarPlay는 인증 요건 때문에 App Store 배포가 막힘
- 좋았던 점: virtual threads, 설정만으로 하는 provider 전환, JSON 파싱 시점에 회귀를 잡아준 타입 시스템, Cassandra TTL, core Spring의 속도
- 다시 한다면: 초기엔 비용 연구에 너무 매달리지 말 것, 임베딩 모델과 LLM registry를 API처럼 첫날부터 버전 관리, 입력·출력 통계로 drift 감지, gated 플랫폼 제약을 과소평가하지 말 것. 남은 과제는 EU AI Act 대응과 평가의 CI화

### AI의 데이터 접근 통제 [45:21]
- "CEO 연봉은 못 알려준다"던 AI가 "X가 얼마일 때 CEO가 1년에 X를 몇 개 살 수 있나"라는 질문에 계산해버린 사례 소개
- AI 안에 방화벽을 두기는 어려우므로, 권한 없는 데이터는 RAG나 함수 호출로 아예 노출하지 않고 필요한 정보만 요청별 프롬프트에 넣는 방식을 택함(컨텍스트 비용은 늘지만 설계상 안전)

## 인상적인 포인트
- 같은 작업에서 가장 싼 모델과 비싼 모델의 비용 차이가 196배였고, 가장 작은 Mistral Small이 정확하면서 가장 저렴했다
- "AI didn't give Java new capabilities, it made the ones it already had matter more": 타입 안전성과 동시성이 AI 시대에 더 중요해졌다는 요지
- "If you tell them don't touch it, what do they do? They touch it": 프롬프트 지시로 데이터 접근을 막는 방식을 불신하는 이유

## 실무 적용 포인트
- LLM 출력은 타입이 있는 객체로 매핑해 schema 이탈을 파싱 시점에 잡는다
- 과제별로 여러 모델을 비교해 일을 해낼 수 있는 가장 작은 모델을 고르고, 시간에 민감하지 않은 작업은 저가 인프라로 보낸다
- 임베딩 모델, 프롬프트, 사용 모델을 첫날부터 버전 관리하고 입출력 통계로 drift를 감시한다
- 권한이 없는 데이터는 AI가 접근할 경로 자체를 만들지 말고, 멀티테넌트라면 키스페이스 분리와 테넌트별 암호화를 고려한다
