---
index: 45
id: P2W54sxjqgY
title: "Modernizing Java UIs Without JavaScript: Escape the Multi-Stack Trap"
title_ko: "JavaScript 없이 Java UI 현대화하기: 멀티 스택의 함정에서 벗어나기"
speakers: ["Stephan Wald (BASIS International Ltd.)"]
type: talk
category: tools
tags: ["Webswing", "webforJ", "Swing", "Eclipse RCP", "Legacy Modernization", "Web UI"]
tldr: "Swing·RCP 같은 데스크톱 앱을 React로 재작성하는 대신 Webswing으로 당장 브라우저에 올리고, webforJ로 화면을 하나씩 순수 Java 웹 UI로 바꿔 가는 단계적 현대화를 제안한다."
---

## 한눈에 보기
BASIS International의 Stephan Wald가 Swing, JavaFX, Eclipse RCP, Oracle Forms 같은 레거시 Java 데스크톱 앱을 웹으로 옮기는 전략을 소개한다. 흔히 권하는 "REST API 노출 + React/Angular 재작성"은 두 팀, 두 코드베이스라는 "multi-stack tax"를 낳고 전면 재작성은 자주 실패한다는 것이 문제의식이다. 대안으로 Webswing으로 기존 앱을 코드 수정 없이 브라우저에서 실행하고, webforJ로 새 화면을 순수 Java로 만들며 두 기술을 커넥터로 섞는 하이브리드 경로를 제시한다. 네덜란드 ERP 벤더 Prodin의 사례와 라이브 데모로 마무리한다.

## 주요 내용
### 왜 브라우저로 가야 하나 [00:00]
- 브라우저가 오늘날의 표준 UI이고, 클라이언트 JRE 배포나 Citrix·RDP 같은 인프라 비용과 관리 부담을 줄일 수 있음
- 기존 방식: 비즈니스 로직을 REST로 노출하고 UI를 JavaScript로 재작성. 두 팀이 필요하고 시간·비용·위험이 큼

### 레거시는 고장 난 것이 아니다 [03:08]
- 10~15년 전 MVC 등 원칙에 따라 만든 코드는 견고하지만 REST가 요구하는 추상화와는 맞지 않음. 문제는 코드가 아니라 전달 방식
- 50만~200만 라인 규모의 전면 재작성은 흔히 실패. 기능을 계속 덧붙이는 "version two problem", 원작자 이탈로 인한 지식 손실, 두 시스템 동시 유지 부담
- multi-stack tax: 프론트엔드와 백엔드 팀이 서로 책임을 미루고, IDE 브레이크포인트로 UI를 디버깅하기 어려움
- 다른 선택지의 한계: low-code는 마지막 단계에서 막히고 비용이 큼, React+Java는 두 스택 유지, GWT는 사실상 버려짐

### Webswing: 기존 앱을 그대로 브라우저로 [10:29]
- Swing, JavaFX, SWT, NetBeans 플랫폼, 애플릿, Oracle Forms 지원. OSGi 클래스 로더를 많이 쓰는 RCP는 다소 복잡할 수 있음
- AWT 렌더링 계층에 끼어들어 렌더링 정보를 브라우저 canvas로 전송. "Java용 RDP"에 가까우며 서버는 기본으로 Jetty 번들
- 데모: 관리 화면에서 클래스패스와 JVM 인자만 설정하면 Swing 데모와 Eclipse RCP 데모가 브라우저에서 바로 실행됨
- 파일 열기/저장을 브라우저 업로드/다운로드로 바꾸는 등 브라우저 차이를 API로 처리
- 한계: 브라우저 안의 Swing 앱은 여전히 Swing 앱이며 반응형이 되지 않음

### Webswing–webforJ 연동으로 하이브리드 전환 [16:47]
- Swing 앱의 검색 버튼에서 webforJ로 만든 새 화면을 호출하고 결과를 다시 Swing으로 돌려줄 수 있으며, 반대 방향도 가능
- webforJ의 Webswing connector로 배포된 Swing 앱 URL을 새 UI 안에 canvas로 임베드
- 같은 웹 서버에서 서빙하면 클래스 로더를 공유할 수 있어 세션 컨텍스트나 사용자 정보 같은 객체 인스턴스까지 신구 화면이 공유 가능. React/Angular 연동과의 차별점

### webforJ: 순수 Java 웹 UI 프레임워크 [20:00]
- 컴포넌트 기반으로 Swing이나 Visual Basic처럼 폼에 버튼을 놓고 이벤트를 등록하는 방식. BASIS의 HTML5 컴포넌트 세트(DWC) 위에 구축
- JButton+ActionListener가 webforJ 버튼+click listener로 거의 일대일 대응. 반응형 레이아웃, 데이터 바인딩, 라우팅, 딥링크 제공. 필요하면 CSS/JS 주입 가능
- Spring/Spring Boot 통합, Kotlin DSL, AI 도구·MCP 통합 지원
- WAR로 빌드해 Jetty/Tomcat에 배포. 얇은 JavaScript 클라이언트가 렌더링하고 이벤트는 서버의 Java 리스너가 처리하므로 IDE 브레이크포인트로 바로 디버깅 가능
- 단계: Webswing(코드 무수정) → 커넥터로 하이브리드 → 순수 webforJ. 자주 쓰지 않는 화면은 Webswing에 계속 남겨 둬도 됨. 기간은 브라우저 진입에 수주, 첫 신규 화면에 수개월

### 사례: Prodin BV [28:21]
- 40년 넘은 네덜란드 ERP 벤더(현장 서비스, 제조). 2000년대 초 Java Swing으로 전환한 MDI 스타일 앱으로, 전체 권한 메뉴가 500개 이상
- low-code는 제약이 컸고 Angular/React는 multi-stack 문제가 보여 webforJ 선택
- 화면별로 재구현하면서 워크플로·대시보드 중심으로 재설계. 일부 제조 현장은 아직 기존 UI 사용
- 6명의 Java 개발자가 4개월 만에 JavaScript 0줄로 첫 모듈 출시

### 라이브 데모와 Q&A [34:39]
- IDE에서 Maven Central의 webforJ side-menu 아키타입으로 프로젝트를 생성하고 Jetty 플러그인으로 바로 실행
- Devoxx London 발표의 비교에서는 Spring+React 대비 webforJ가 코드 라인과 구현 시간을 대략 절반으로 줄였다고 언급

## 인상적인 포인트
- "Legacy does not necessarily mean it's broken" — 문제는 코드가 아니라 전달 방식이라는 관점
- 매년 새 프레임워크 도입을 허용하던 CTO에게 "10년 뒤 그걸 누가 유지하나"라고 묻자 답하지 못했다는 일화
- 같은 서버에서 클래스 로더를 공유해 Swing 화면과 새 웹 화면이 객체 인스턴스까지 공유하는 연동 데모
- Prodin: 6명, 4개월, JavaScript 0줄로 첫 모듈 출시

## 실무 적용 포인트
- 가장 시급한 레거시 데스크톱 앱 하나를 골라 로컬에서 Webswing으로 띄워 보기
- docs.webforj.com의 getting started로 hello world를 만들고 Webswing connector 튜토리얼로 하이브리드 연동 실험
- 자주 쓰는 화면부터 새 UI로 교체하고 덜 쓰는 화면은 그대로 두는 우선순위 전략 세우기
- 새 UI 기술을 고를 때 10년 유지보수 관점에서 스택 수를 늘리는 비용을 따져 보기
