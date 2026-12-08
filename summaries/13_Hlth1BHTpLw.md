---
index: 13
id: Hlth1BHTpLw
title: "Security in Java [AtA] Inside Java Podcast 71"
title_ko: "Java의 보안: 취약점 제보부터 PQC, PEM, Argon2까지 (Inside Java Podcast 71)"
speakers: ["Nicolai Parlog (Oracle)", "Sean Mullan (Oracle)"]
type: podcast
category: security
tags: ["OpenJDK Security Group", "Crypto Roadmap", "Post-Quantum Cryptography", "ML-KEM", "ML-DSA", "TLS 1.3", "PEM", "Argon2"]
tldr: "OpenJDK 보안 그룹 리드 Sean Mullan이 JDK 취약점 제보 절차, 크립토 로드맵 운영 방식, 포스트 양자 암호(ML-KEM·ML-DSA·TLS 하이브리드 키 교환), PEM API, Argon2 도입 계획을 설명한다."
---

## 한눈에 보기
JavaOne 2026 현장에서 녹음된 "Ask the Architects" 에피소드로, Nicolai Parlog가 OpenJDK Security Group 리드이자 Oracle 보안 라이브러리 팀 테크 리드인 Sean Mullan과 대화한다. 핵심 메시지는 "보안에서 변하지 않는 것은 없다"는 것이다. 10년 전에 쓰던 알고리즘은 오늘 쓰면 안 될 가능성이 크기 때문에, JDK 팀은 크립토 로드맵을 통해 지원 중인 모든 릴리스에 기본값 변경과 알고리즘 비활성화를 꾸준히 반영한다. 양자 컴퓨터 위협에 대비해 ML-KEM, ML-DSA, TLS 1.3 포스트 양자 하이브리드 키 교환을 이미 구현했거나 구현 중이고, PEM 인코딩 API와 Argon2도 추가하고 있다.

## 주요 내용
### JDK 취약점 제보 절차 [00:53]
- JDK에서 보안 버그를 발견하면 OpenJDK Vulnerability Group에 제보한다. openjdk.org의 groups 페이지에 안내가 있고, vuln-report 메일 주소로 보내며 PGP 키로 암호화할 수 있다.
- 테스트 케이스, 크래시 로그, 사용한 Java 버전 등 정보를 최대한 많이 담고, 수정 전까지는 공개하지 말 것을 당부한다.
- 대상은 JDK 자체의 결함뿐이다. JDK 위에서 동작하는 라이브러리나 프레임워크 문제는 OpenJDK가 다루지 않는다.

### 보안 그룹의 역할과 변화의 불가피성 [03:11]
- 디지털 서명, cipher, message digest 같은 기초 암호 기능부터 TLS, Kerberos까지 JDK의 암호 API와 구현을 담당한다.
- 알고리즘을 직접 만들지는 않는다. 암호학자가 설계하고 IETF나 NIST가 표준화하면 그 명세를 구현한다.
- Sean이 Java 일을 시작한 2000년에는 SHA-1, 3DES, TLS 1.0이 "강한" 기술이었지만 지금은 모두 deprecated다. RSA처럼 오래 버티는 알고리즘도 키 길이를 계속 늘려야 한다.

### 크립토 로드맵 [06:11]
- 지원 중인 8, 11, 17, 21, 25 등 모든 릴리스에 보안 관련 변경을 적용하고, 그 일정을 java.com의 Crypto Roadmap에 공개한다. 최소 3개월, 길게는 1~2년 전에 예고한다.
- 대부분 테스트 방법을 함께 제공한다. 사용자는 더 긴 기본 키 길이 때문에 애플리케이션이 깨지는지, 깊숙한 라이브러리에서 3DES를 쓰고 있는지 미리 확인할 수 있다.
- 호환성 위험이 있다. 예를 들어 20년 전 SHA-1로 서명된 데이터를 검증해야 하는 경우다. 그래서 알고리즘을 제거하기보다 비활성화하는 쪽을 주로 택하고, 필요하면 다시 활성화할 수 있게 둔다.
- 파일 해시를 체크섬이나 CSS 캐시 버스팅 용도로 쓸 때처럼 보안이 중요하지 않은 경우에는 SHA-1이나 MD5를 써도 된다.
- Sean은 JDK가 지원하는 모든 알고리즘과 이를 추적·deprecate하는 표준, 경쟁사 동향을 정리한 거대한 매트릭스를 매주 검토한다.

### 양자 컴퓨터 위협과 NIST PQC 표준 [12:34]
- 1994년 Peter Shor의 Shor's algorithm은 소인수분해와 이산 로그 문제를 다항 시간에 풀 수 있어 RSA, ECDSA, Diffie-Hellman을 위협한다.
- NIST는 69개 후보로 시작해 3~4라운드에 걸친 공모를 진행했고, 7~8년 만인 2024년경 FIPS 표준을 발표했다. 새 알고리즘은 양자 컴퓨터와 기존 컴퓨터 양쪽 공격에 모두 견뎌야 한다.
- 새 알고리즘을 아직 온전히 믿지 못하는 사람들을 위해 하이브리드 방식이 있다. 기존 알고리즘과 PQC 알고리즘(ML-KEM 등)을 결합해 둘 다 깨져야 뚫린다.
- 현재 양자 컴퓨터는 물리 큐비트 약 1,000개 수준이고 오류 정정과 스케일링 문제가 남아 있다.

### Harvest Now, Decrypt Later [18:51]
- 지금 PQC를 적용해야 하는 이유다. 공격자는 TLS 세션 데이터를 지금 저장해 두었다가 CRQC(cryptographically relevant quantum computer)가 등장하면 복호화할 수 있다.
- TLS 핸드셰이크 가운데 이 위험에 노출되는 단계는 키 교환이다. 외교 정보처럼 오래 민감한 데이터가 특히 문제이고, CRQC가 2년 뒤에 올지 20년 뒤에 올지는 아무도 모른다.

### Java 플랫폼의 PQC 현황 [20:55]
- HSS/LMS: 일회성 서명 기반 디지털 서명, JDK 21에 포함.
- ML-KEM(FIPS 203, 키 캡슐화)과 ML-DSA(FIPS 204, 서명): JDK 24에 포함, 올해 하반기 17과 21로 백포트 예정.
- TLS 1.3 포스트 양자 하이브리드 키 교환: ML-KEM과 타원곡선 기반 알고리즘을 결합하며 JDK 27 early access에 이미 들어갔다. JDK 27에서는 이 하이브리드 그룹이 최우선 순위가 된다.
- 비용은 키 크기가 조금 커지고 CPU를 조금 더 쓰는 정도로, 전체 TLS 핸드셰이크에서 차지하는 비중은 작다. 상대 서버가 지원하지 않으면 기존 방식으로 협상된다.

### PEM 인코딩 API (JEP 542) [25:05]
- JCE 사용자 설문에서 가장 많이 요청된 기능이다. Anthony Scarpino가 API 설계를 이끌었고, 프리뷰를 두 번 거쳐 JDK 27에서 정식 기능이 될 예정이다.
- "-----BEGIN ...-----" 헤더와 Base64 본문으로 된 PEM 형식을 encoder/decoder로 바로 변환한다. 특히 타입과 파라미터를 알아내야 하는 디코딩이 크게 편해진다.
- 지원하지 않는 드문 PEM 형식은 `PEM` 클래스(raw 타입, 원래 record였음)로 반환된다. Nicolai는 이를 sealed 계층의 "escape hatch" 패턴으로 본다.
- JDK 27에서 sealed interface `DEREncodable`이 `BinaryEncodable`로 이름이 바뀐다. DER(ASN.1의 Distinguished Encoding Rules)로 인코딩되지 않는 PEM 형식도 있기 때문이다.

### Argon2 JEP 초안 [31:18]
- 2015년 Password Hashing Competition 우승 알고리즘이다. memory-hard 특성 때문에 유출된 비밀번호 DB를 무차별 대입하려면 막대한 메모리가 필요하다.
- 현재 지원하는 PBKDF2는 memory-hard가 아니므로 더 강한 대안으로 들여온다.

## 인상적인 포인트
- "Change is constant": 10년 전에 쓰던 암호 기술은 오늘 쓰면 안 될 가능성이 크다는 것이 보안 그룹의 기본 전제다.
- Sean은 모든 알고리즘과 표준·경쟁사 동향을 담은 매트릭스를 매주 검토한다고 말했다.
- JDK 27에서는 TLS 포스트 양자 하이브리드 키 교환이 협상 최우선 순위가 된다. Java 클라이언트와 Java 서버 사이에서는 별도 설정 없이 PQC 보호를 받는다.
- Nicolai는 PEM API의 `PEM` 클래스를 sealed 계층 안에 둔 "escape hatch" 설계 패턴으로 짚었다.

## 실무 적용 포인트
- java.com의 Oracle JDK Cryptographic Roadmap을 구독하고, 공지된 테스트 방법으로 다가올 비활성화나 키 길이 변경이 애플리케이션을 깨뜨리는지 미리 확인한다.
- 장기 보관 가치가 있는 데이터를 TLS로 주고받는다면 harvest-now-decrypt-later 위험을 고려해 JDK 27의 하이브리드 키 교환 도입이나 ML-KEM 백포트(17, 21) 적용을 계획한다.
- PEM 파싱을 직접 구현했다면 JEP 542 PEM API로 교체하는 것을 검토한다.
- 비밀번호 해싱에 PBKDF2를 쓰고 있다면 Argon2 JEP 진행 상황을 지켜본다.
