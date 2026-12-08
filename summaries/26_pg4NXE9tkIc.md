---
index: 26
id: pg4NXE9tkIc
title: "Scripting JS and Python with Project Detroit [AtA] Inside Java Podcast 61"
title_ko: "Project Detroit로 JavaScript·Python 스크립트 실행하기 (Inside Java Podcast 61)"
speakers: ["Nicolai Parlog (Oracle, 진행)", "Mikael Vidstedt (Oracle)"]
type: podcast
category: tools
tags: ["Project Detroit", "javax.script", "V8", "CPython", "Nashorn", "Panama"]
tldr: "다시 열린 OpenJDK Project Detroit는 JavaScript 엔진을 직접 구현했던 Nashorn과 달리 V8과 CPython을 javax.script API 뒤에 얇게 연결하는 방식이며, JDK와 별도로 버전 관리되는 아티팩트로 제공될 예정이다."
---

## 한눈에 보기
JavaOne 2026에서 녹화한 Ask the Architect 에피소드로, Oracle JVM 팀 리드 Mikael Vidstedt가 막 재개된 Project Detroit를 설명한다. Detroit는 Java에서 JavaScript나 Python 코드를 별도 프로세스 없이 실행해 interop과 데이터 교환을 쉽게 하려는 프로젝트다. Nashorn처럼 JavaScript 엔진을 Java로 구현하면 표준을 따라가는 데만 큰 비용이 들었기 때문에, 이번에는 산업 표준 엔진(V8, CPython)을 그대로 쓰고 브리지 코드는 최소화한다. 아직 초기 단계라 모든 내용은 바뀔 수 있다는 전제지만, Oracle 내부 팀들이 이미 써보고 잘 동작한다는 반응을 얻었다.

## 주요 내용
### 프로젝트의 기원과 목표 [00:45]
- 2018년경 OpenJDK에 처음 생겼다가 우선순위에서 밀렸고, JavaOne 2026 직전 재개 투표를 거쳐 다시 열림
- 목표는 Java에서 JavaScript·Python 같은 외부 스크립트를 쉽게 실행하는 것
- 이름의 유래: V8 엔진(자동차 엔진)에서 자동차 도시 Detroit를 연상(John Rose에게 들은 이야기)

### JavaScript 통합과 Nashorn과의 차이 [02:43]
- Rhino, Nashorn은 Java로 구현한 JavaScript 엔진이었고, 최신 ECMAScript 표준을 따라가는 작업이 Java에도 JS 엔진에도 가치를 더하지 못하는 큰 부담이었음
- Detroit는 V8을 사용하고 `java.scripting` 모듈의 `javax.script` API 백엔드를 구현. V8의 C++ 헤더와 Java를 잇는 브리지 코드만 최소한으로 작성
- 스크립팅 API로 엔진 이름으로 조회·생성, bindings(키-값)로 변수 노출(예: foo=42), Java 메서드를 콜백으로 넘겨 스크립트에서 Java 호출 가능
- 각 엔진 내부에선 빠르지만 경계를 오가면 비용이 있다는 트레이드오프

### Python 통합 [07:55]
- CPython은 C 인터페이스라 Panama의 jextract로 Java 바인딩을 생성할 수 있어 더 쉬운 면이 있음
- 반면 API가 V8보다 덜 안정적이라 현재 Python 3.12, 3.13, 3.14별로 별도 구현과 다운로드가 필요
- Python은 OS 수준에서 설치·패키지 관리하므로 OS에 설치된 CPython을 사용. V8은 Detroit 번들에 포함 예정
- javax.script API 자체는 엔진 중립적이지만 V8·Python 전용 부가 API도 현재 함께 제공

### 엔진 버전 선택 [10:00]
- JDK에 포함되지 않고 Maven 아티팩트 같은 별도 번들로 제공해 JDK와 독립적으로 버전·생명주기 관리 예정
- Node.js를 OS에서 가져다 쓰는 초기 프로토타입도 있었으나 일단 제외, 가치와 유지 비용을 보고 판단

### 일정과 참여 방법 [13:11]
- OpenJDK에 소스 공개, 메일링 리스트와 GitHub 저장소 개설, 첫 버전 게시. 프로덕션 준비 단계는 아님
- 2026년에는 문서와 설계 작업, 본격적인 오픈소스 개발을 기대. Oracle early access 바이너리 배포도 검토 중
- 지금은 README를 따라 직접 빌드해 시험하고, 문제든 잘 되는 경우든 피드백을 주면 됨

## 인상적인 포인트
- Nashorn 유지 비용의 대부분이 "표준을 따라잡는 일"이었다는 회고가 Detroit의 설계 원칙(기존 엔진 재사용, 최소 브리지)으로 이어짐
- "how little time we've spent on this and how well it's already working": 적은 코드로 이미 잘 동작한다는 평가
- Python은 jextract로 쉽게 붙지만 버전별 API 변화 때문에 3.12~3.14 구현이 따로 필요하다는 현실적 제약

## 실무 적용 포인트
- JS·Python 코드를 별도 서비스로 띄우던 경우, Detroit를 빌드해 `javax.script` 기반 in-process 호출을 시험해볼 수 있다
- 경계 호출 비용이 있으므로 로직을 한쪽 엔진 안에서 오래 돌도록 설계한다
- Python 통합은 OS에 설치된 CPython 버전에 맞는 Detroit 아티팩트를 골라야 한다는 점을 배포 계획에 반영한다
