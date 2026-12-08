---
index: 7
id: -AjYEYmRLmQ
title: "Java Secure Coding Guidelines"
title_ko: "Java 보안 코딩 가이드라인"
speakers: ["Andrew Gross (Oracle)"]
type: talk
category: security
tags: ["Secure Coding Guidelines", "Supply Chain", "Injection", "Input Validation", "Serialization Filter", "Log4Shell"]
tldr: "Oracle Java 취약점 팀 리드가 Secure Coding Guidelines for Java SE의 구성과 공급망·인젝션·입력 검증·직렬화 영역의 실제 취약점 사례, JDK 역직렬화 필터 사용법을 소개한 세션."
---

## 한눈에 보기
Andrew Gross는 보안이 설계부터 배포·사고 대응까지 개발 생명주기 전체에서 고려되어야 하며, 늦게 발견할수록 취약점 비용이 커진다는 점에서 출발한다. Oracle이 관리하는 Secure Coding Guidelines for Java SE는 일반 튜토리얼이 아니라 Java에 특화된 지침을 모은 문서로, 실제로 문제가 자주 발생하는 영역(XML·이미지 처리, 입력 검증, 직렬화 등)을 중심으로 계속 갱신된다. 발표는 서드파티 의존성과 공급망 공격, 데이터가 코드로 해석되는 인젝션(Log4j, Confluence OGNL, Apache Commons Text, Cobalt Strike), API 간 파싱 차이, 직렬화 취약점을 사례 중심으로 다룬다. 결론은 defense in depth 관점으로 모든 단계를 꼼꼼히 막고, 직렬화를 써야 한다면 JDK 역직렬화 필터를 적극 활용하라는 것이다.

## 주요 내용
### 취약점의 비용과 개발 생명주기 전반의 보안 [00:00]
- 취약점은 기능 결함이 아니라 기밀성·무결성 같은 보안 속성을 침해하는 결함
- 설계(유스케이스, 암호화 누락), 구현(버퍼 오버플로 등), 통합·테스트(위험 기능 기본 비활성, 불필요 기능 끄기), 배포(서드파티 패치) 모든 단계에서 고려 필요
- 늦게 발견할수록 비용 증가: 설계 단계에선 메모 몇 줄, 출시 후엔 수천 고객 업데이트, 완화 조치, 사고 대응, 평판 손실. EU에서는 소프트웨어 판매사에 책임을 지우는 입법 논의도 있음
- 개발자 보안 교육, threat modeling, misuse case, 수동 코드 리뷰, 정적 분석, 의존성 검사, negative testing, WAF, 사전 수립한 취약점 대응 계획

### Secure Coding Guidelines 문서 구성 [07:13]
- CERT 등 기존 자료를 대체하는 것이 아니라 Java 관련 지침에 집중. 튜토리얼이나 포괄적 가이드가 아님
- 장 구성: Fundamentals, Denial of Service, Confidential Information, Injection and Inclusion, Input Validation, Serialization 등
- 문제가 자주 생기는 영역(XML, 이미지 처리)과 새 플랫폼 기능에 맞춰 갱신. Security Manager가 비활성화되어 관련 내용은 뒷장으로 이동
- Fundamentals 0번: "명백한 결함이 없는 것보다 명백히 결함이 없는 것이 낫다". 모든 호출부가 크기를 검사하는지 확인하는 데 1시간이 걸린다면 문제. 문서화되지 않은 암묵 계약 대신 중앙 집중식 검사를 둘 것

### 서드파티 코드와 공급망 [10:23]
- 패치를 꾸준히 적용하고, 벤더가 놓칠 수 있는 내부 제품 의존성도 추적
- 라이브러리가 특정 버전을 자기 JAR에 내장(shading)하면 취약점이 숨겨진 "폭탄"이 됨. 3·4차 의존성까지 트리 전체를 파악해야 함
- LLM이 존재하지 않는 패키지 이름을 생성(hallucination)하고 공격자가 그 이름으로 악성 패키지를 올리는 typosquatting 유사 공격
- 프레임워크가 기대하는 보안 규칙을 이해하고, 쓰지 않는 설정 옵션은 끄기. Apache 보안 공지와 언론 보도 모니터링
- 사례: Log4j 취약 버전이 2025년에도 4천만 회 이상 다운로드(Sonatype 집계), XZ 백도어(2년간 신뢰를 쌓아 공동 메인테이너가 된 뒤 SSHD 백도어 삽입), npm 메인테이너 대상 피싱

### Injection and Inclusion: 데이터가 코드로 해석될 때 [16:39]
- SQL injection에서 XML/HTML injection까지 원리는 동일: 입력이 문서 구조를 바꿈
- Cobalt Strike 사례: 감염된 에이전트가 보낸 HTML을 Swing UI가 그대로 렌더링 → Apache Batik이 원격 SVG를 로드 → SVG가 JAR을 참조해 Java 코드 실행. 서로 무관한 소소한 기능들이 연결되어 RCE로 이어졌고 4개 취약점이 보고·수정됨
- 라이브러리는 기능이 계속 쌓이며, 아무도 안 쓰지만 꺼지지 않은 기능이 함정이 됨
- Log4j: 로그 메시지 내 lookup 구문을 위치와 무관하게 해석해 JNDI lookup 발생. 결국 기능 자체가 제거됨
- Confluence OGNL: URL 안의 표현식이 해석되어 `Runtime.exec` 실행 가능
- Apache Commons(Text) 문자열 치환이 Java 메서드 호출을 허용해 같은 문제 발생

### 입력 검증과 API 간 해석 차이 [24:00]
- 진입 시점에 검증하되, 실제 사용 지점(XML, URL, SQL 파라미터 등)에서 다시 검증·인코딩. 사용 지점이 기대값을 가장 잘 앎
- API에 입력을 넘겼다면 원본 입력이 아닌 반환 객체를 계속 사용
- 예: URL을 `URL` 객체로 파싱해 호스트가 java.com 도메인인지 확인한 뒤 원본 문자열을 다른 라이브러리로 로드 → 두 파서의 해석이 다르면 검증 우회. 백슬래시를 슬래시로 바꾸는 브라우저·라이브러리 사례, JDK는 이 경우 예외를 던지지만 서드파티는 다를 수 있음

### 직렬화와 JDK 역직렬화 필터 [28:09]
- Java 직렬화뿐 아니라 다른 직렬화 라이브러리들도 객체 재생성 과정에서 코드가 실행되어 유사한 문제가 반복. 최근 몇 년간에도 관련 취약점 다수
- 필터 설정 위치: `java.security` 파일(호스트의 모든 VM), 커맨드라인(단일 VM), 역직렬화 지점별 filter 메서드
- 패턴으로 패키지·클래스 허용/차단, 끝의 `!*`로 나머지 전부 거부. 먼저 관찰 모드로 실제 역직렬화 클래스를 수집해 필터 구성 가능
- 리소스 제한: 배열 최대 크기, 객체 그래프 최대 깊이, 참조 수 제한으로 피해 범위 축소
- 지점별 필터를 쓰면 기대와 다른 객체 그래프가 오는 즉시 감지 가능(기능 오류와 공격 모두)

### 정리 [32:23]
- defense in depth: 외부에서 바로 접근할 수 없어도 내부 침투 후 발판이 될 수 있으므로 모든 계층을 철저히
- 설계 이전부터 보호 대상을 정하고 이후 모든 프로세스에 반영. 아키텍트가 모르는 부분은 보안·취약점 팀과 단계마다 논의

## 인상적인 포인트
- "You'd rather have obviously no flaws than no obvious flaws" — 호출부 검사를 확인하는 데 1시간 걸린 사례로 중앙 집중 검사의 가치를 설명
- Log4Shell 이후 4년이 지난 2025년에도 취약 버전 다운로드가 4천만 건을 넘었다는 Sonatype 수치
- Swing의 HTML 렌더링 → Batik SVG → 원격 JAR 실행으로 이어진 Cobalt Strike 체인은 사소한 기능들의 조합이 얼마나 위험한지 보여줌
- AI가 지어낸 패키지 이름을 공격자가 선점하는 새로운 공급망 공격

## 실무 적용 포인트
- Secure Coding Guidelines for Java SE를 팀 보안 교육 자료로 활용하고, 위험 API 사용 지점을 알아볼 수 있는 수준의 인식을 모든 개발자에게 갖추게 한다
- 의존성 트리 전체(shading된 라이브러리 포함)를 점검하고, AI가 제안한 패키지 이름은 실제 존재·출처를 확인한 뒤 추가한다
- 입력은 사용 지점에서 다시 검증·인코딩하고, 검증에 쓴 파싱 결과 객체를 이후에도 그대로 사용한다
- 역직렬화가 불가피하면 JDK serialization filter로 허용 클래스와 배열 크기·그래프 깊이·참조 수를 제한하고, 관찰 모드로 필터를 먼저 구성한다
