---
index: 37
id: fy0KyGLrbJo
title: "Java and WebAssembly"
title_ko: "Java와 WebAssembly"
speakers: ["Cay Horstmann (Independent)", "Jeff Martin (Reportmill Software)"]
type: talk
category: tools
tags: ["WebAssembly", "CheerpJ", "TeaVM", "GraalVM Web Image", "GraalWasm", "Chicory", "WASI"]
tldr: "브라우저에서 Java를 Wasm으로 돌리는 것은 CheerpJ·TeaVM·GraalVM Web Image로 이미 실용 단계지만, 서버 측 Java↔Wasm 연동은 글루 코드와 도구 간 비호환 때문에 아직 진행 중이라는 현실 점검."
---

## 한눈에 보기
Cay Horstmann과 Jeff Martin이 WebAssembly(Wasm)를 통해 Java의 활동 범위를 브라우저와 엣지로 넓히는 방법을 정리한다. Wasm은 JVM과 달리 변수·goto·산술·선형 메모리만 가진 극도로 단순한 VM이라 빠르게 시작하고 샌드박싱이 쉽지만, 바깥 세계와 상호작용하려면 글루 코드가 필요하다. 브라우저 쪽은 Jeff가 CheerpJ, TeaVM, GraalVM Web Image를 비교하고 자신의 브라우저 기반 Java IDE인 SnapCode로 실제 수준의 애플리케이션을 시연한다. 서버 쪽은 Cay가 Java에서 Wasm 모듈 호출(Chicory, GraalWasm)과 Java를 Wasm으로 컴파일해 엣지(Fermyon/Akamai)에 배포하는 데모를 보여준다. 결론은 "브라우저는 A-OK, 서버는 work in progress"이며, 과장된 블로그 글에 대한 현실 점검을 당부한다.

## 주요 내용
### Wasm의 개념과 특징 [01:02]
- Wasm은 모든 브라우저에서 돌아가는 바이트코드 포맷. 브라우저 SQLite, Pandoc(문서가 클라우드로 나가지 않아 기밀 문서에도 적합), 브라우저 Python 같은 실사례
- 애플릿 시절 JVM은 객체·GC·픽셀·네트워크까지 다 했지만 시작이 느리고 공격 표면이 커서 퇴출됨. Wasm은 시스템 접근이 전혀 없어 안전하고 빠르게 시작
- JavaScript, Rust, Go, C++ 등을 Wasm으로 컴파일해 Java에서 호출하거나, 반대로 Java를 Wasm으로 컴파일 가능
- 외부와의 모든 상호작용은 call-out이고 주로 JavaScript 글루 코드가 필요하며, 이 글루 코드가 상당히 복잡할 수 있음
- 용어: WAT(텍스트 포맷), wabt(wasm2wat 등 도구), WASI(파일·소켓 등 시스템 인터페이스 표준화), Component Model과 인터페이스 타입. 런타임별 기능 지원 수준과 WASI 0.1/0.2/0.3 버전이 제각각이라 상호운용성이 아직 어려움

### 브라우저용 Java 도구 3종 [09:26]
- GWT와 후속 J2CL은 표준 런타임을 지원하지 않아 제외
- CheerpJ: OpenJDK를 포팅한 브라우저 내 실제 JVM. JAR를 그대로 로드하고, byte range 요청으로 80MB 런타임 중 필요한 10MB 정도만 받음("reigning champ")
- TeaVM: 1인 개발자가 만든 AOT 변환기. 바이트코드를 JavaScript/Wasm/C로 변환하고 dead code 제거와 심볼 최소화로 크기를 줄임
- GraalVM Web Image: TeaVM과 같은 접근이지만 실제 Java 라이브러리를 사용해 데스크톱과 동작 일관성이 높을 것으로 기대
- 세 도구 모두 브라우저 안에서 javac를 돌리는 데모 제공. 서버 왕복 없이 정적 사이트만으로 컴파일·실행

### 장단점 [14:39]
- 장점: 설치 장벽과 신뢰 문제 제거, 코드 서명 불필요, 태블릿·폰·자동차 콘솔까지 진정한 run anywhere, Electron 같은 1GB급 래핑 불필요
- 단점: 파일 시스템 부재(IndexedDB 에뮬레이션), 브라우저 CORS 제약으로 인한 네트워킹 문제(CORS proxy 등으로 우회), minify된 스택 트레이스, TeaVM/Graal 트랜스파일 20~30초로 반복 개발 속도 저하(CheerpJ는 JAR 직접 실행이라 해당 없음)

### SnapCode 데모와 DOM 프로그래밍 [17:46]
- SnapCode는 브라우저에서 동작하는 Java IDE. 서버 없이 정적 호스팅만으로 코드 입력, 백그라운드 컴파일, 실행까지 수행
- 자체 UI 킷 SnapKit: 데스크톱에서는 Swing/Graphics2D로, 브라우저에서는 HTML canvas와 Web API로 렌더링해 Swing 이미징 라이브러리 다운로드 없이 네이티브 속도
- 최초 로드 15MB(뉴욕타임스 홈페이지 약 49MB와 비교), 약 1초 실행. Chromebook만 있는 교육 현장에 유용
- 터틀 그래픽, Python처럼 몇 줄로 그래프 그리기, WebGL 바인딩 시연. 같은 JAR를 데스크톱과 웹에 그대로 배포
- DOM 데모: Java에서 `window.document`로 HTML 버튼 생성. CheerpJ JVM + SnapKit + 컴파일러 + iframe 자식 프로세스가 한 페이지에서 동작. 브리지 라이브러리 또는 raw JavaScript 문자열 실행 모두 가능하며 시작 가이드는 대개 한 페이지

### 서버: Java에서 Wasm 호출 [26:17]
- 이유: Rust 등 FFM/JNI로 부르기 어려운 언어의 코드 재사용, 신뢰할 수 없는 고객 비즈니스 로직을 Wasm 샌드박스에서 실행
- Chicory: 순수 Java Wasm 런타임. WASI 0.1 수준, 예외 처리 미지원
- GraalWasm은 Wasm을 소비, GraalVM Web Image는 Wasm을 생성, GraalJS는 JavaScript를 소비하는 별개 기능이라 혼동 주의
- Quarkus + Chicory 확장으로 서버에서 Markdown→HTML Wasm 모듈을 호출하는 데모. 메모리 할당 콜백 같은 글루 코드는 ChatGPT의 도움으로 작성
- Haskell로 작성된 Pandoc Wasm을 GraalWasm에서 돌리려면 예외 처리 방식을 도구로 재작성해야 했고, 문자열을 바이트 배열로 바꿔 메모리에 넣고 포인터를 주고받는 JavaScript 글루 코드가 대량 필요. Graal 담당자도 "챗봇이 꽤 잘 쓴다"고 답함
- Rust 이미지 처리 라이브러리를 Wasm으로 컴파일해 서버에서 호출하는 Graal 측 예제도 소개

### 서버: Java를 Wasm으로 컴파일해 엣지 배포 [34:47]
- 현실적인 컴파일 수단은 GraalVM과 TeaVM 두 가지(나머지는 1인 프로젝트이거나 방치)
- Cloudflare Wasm Workers, Akamai에 인수된 Fermyon 등에 배포 가능. 샌드박스, 빠른 시작, 낮은 리소스가 장점이나 SDK는 Rust/Python 중심
- Java는 CGI처럼 stdin/stdout과 환경 변수로 동작시키는 방식. TeaVM으로 랜덤 농담·명언 서비스를 만들어 Akamai 네트워크에 배포(Graal은 아직 Fermyon이 원하는 Wasm을 생성하지 못함)

### 정리와 전망 [39:03]
- 브라우저는 성숙, 서버는 Java와 외부 세계의 인터페이스가 투박하고 도구별 Wasm/WASI 버전 비호환이 큼
- 인터페이스 타입 정의가 Java 프록시로 투명하게 연결되는 미래를 기대하지만 아직은 아님. 수요 측면의 닭과 달걀 문제도 존재
- 임의의 Spring Boot 앱을 x86 명령어를 거쳐 Wasm으로 바꿔 Chromium 엣지에서 돌린다는 블로그는 불가능한 주장이었고 AI 생성 글이었음
- Q&A: 브라우저 간 Wasm 호환성은 매우 좋음(Chrome/Edge는 V8 공유, Firefox와 Chrome에서 문제 없었음)

## 인상적인 포인트
- Wasm의 보안성은 "아무것도 할 수 없기 때문"에 나온다는 설명. 애플릿이 사라진 이유와 정반대 지점
- 15MB 런타임 다운로드는 "YouTube 영상 2초 분량"이며 데스크톱보다 브라우저에서 더 빨리 뜨기도 한다는 Jeff Martin의 발언
- Charles de Gaulle의 "브라질은 미래의 나라이고 앞으로도 그럴 것"을 빗대 서버 측 Wasm의 현 위치를 표현
- 결론 한 줄: "Browser A-OK, server work in progress."

## 실무 적용 포인트
- 설치 없는 교육용 도구나 데모, 사내 유틸리티는 CheerpJ(기존 JAR 그대로)나 TeaVM/GraalVM Web Image(AOT, 작은 크기)로 브라우저 배포를 검토한다
- 반복 개발은 데스크톱 JVM에서 하고, 배포 직전에만 Wasm 변환을 돌려 트랜스파일 대기 시간을 줄인다
- 신뢰할 수 없는 외부 코드나 다른 언어 라이브러리는 Chicory/GraalWasm으로 샌드박스 실행하되, 메모리 관리 글루 코드 작성 비용을 미리 산정한다
- Wasm 관련 블로그나 도구 소개는 지원하는 Wasm/WASI 버전과 실제 동작 여부를 직접 확인한다
