---
index: 37
id: fy0KyGLrbJo
title: "Java and WebAssembly"
title_ko: "Java와 WebAssembly"
speakers: ["Cay Horstmann (Independent)", "Jeff Martin (Reportmill Software)"]
type: talk
category: tools
tags: ["WebAssembly", "CheerpJ", "TeaVM", "GraalVM Web Image", "GraalWasm", "Chicory", "WASI", "SnapCode"]
tldr: "브라우저에서 Java를 Wasm으로 돌리는 일은 CheerpJ, TeaVM, GraalVM Web Image로 이미 실용 단계다. 반면 서버 쪽 Java와 Wasm 연동은 글루 코드와 도구 간 비호환 때문에 아직 진행 중이다. 요약하면 '브라우저는 A-OK, 서버는 work in progress'."
---

## 개요
Cay Horstmann(본인 소개로는 "30년 전에 쓴 Java 책이 지금 14판"인 저자)과 Apple 출신으로 25년째 Java를 다루며 Reportmill Software를 운영하는 Jeff Martin이 함께 진행한 세션이다. 역할은 나뉘어 있다. Jeff는 브라우저에서 Java를 돌리는 쪽 전문가이고, Cay는 서버에서 WebAssembly(Wasm)를 쓰는 쪽을 맡았다. 발표 화면부터가 Jeff가 만든 Java 앱이다. 브라우저에서 돌아가는 Java 프로그램이 Markdown 파일을 슬라이드로 보여 주는 방식(reportmill.com/SlideShow)이라 그 자체로 "자기 개밥 먹기"다. 슬라이드 첫 장의 부제는 "Bytecode is better when we work together"다.

문제의식은 이렇다. Wasm은 모든 브라우저에서 돌아가는 범용 바이트코드다. 애플릿이 사라진 뒤 브라우저에서 밀려난 Java가 Wasm을 통해 다시 브라우저와 엣지로 갈 수 있을까? 발표는 세 부분으로 구성된다. 1부에서 Wasm의 개념과 JVM과의 차이를 짚고, 2부에서 브라우저에서 Java를 돌리는 세 도구(CheerpJ, TeaVM, GraalVM Web Image)와 Jeff의 SnapCode를 시연한다. 3부에서는 브라우저 밖, 즉 Java에서 Wasm을 호출하는 경우와 Java를 Wasm으로 컴파일해 엣지에서 돌리는 경우를 데모로 보여 준다.

결론은 "Browser A-OK, server work in progress"다. 브라우저 쪽은 이미 쓸 만하다. 서버 쪽은 Java와 Wasm 사이 인터페이스가 투박하고, API 접근이 설계상 제한적이며, 도구마다 지원하는 Wasm·WASI 버전이 달라 아직 갈 길이 멀다. 과장된(때로는 AI가 생성한) 블로그 글을 걸러 읽으라는 당부도 덧붙인다.

## Part 1: Wasm은 어디서 쓰이나 [01:02]
Wasm은 스택 기반 가상 머신을 위한 명령어 포맷이다. Java Virtual Machine과는 별개이고, 모든 브라우저에서 돌아간다. 이미 대중적인 서비스에서 쓰이고 있다.

![Wasm in the Wild 슬라이드](../slides/37_fy0KyGLrbJo/01m55s.jpg)

- Google Earth, Docs, Gmail(J2CL, 예전 이름 GWT 사용)
- Photoshop
- Figma
- Microsoft .NET/Blazor: UI를 Wasm으로 배포하는 툴킷

Cay는 세 가지 데모를 몇 초씩 보여 준다.

- **SQL in the browser**: SQLite를 Wasm으로 구현한 SQL.js 인터프리터. 브라우저에서 바로 SQL 쿼리를 돌릴 수 있어 SQL 교육에 쓸 만하다.
- **Pandoc for the people**: 문서 변환기 Pandoc을 브라우저에서 실행한다. Word 파일을 올려 TeX 등으로 변환할 수 있는데, 화면 하단 문구처럼 "pandoc.wasm이 브라우저에서 돌아가고 아무것도 서버로 전송되지 않는다". 문서가 클라우드에서 처리되지 않으니 기밀 문서에도 쓸 수 있다. 이 앱은 3부에서 다시 등장한다.
- **Notebook in the browser**: marimo의 WASM 노트북. Python을 설치하지 않아도 브라우저에서 Python 코드를 실행할 수 있다. 학생들이 뭔가를 설치하리라 기대할 수 없는 수업 상황에 적합하다.

## JVM과 Wasm의 차이 [02:05]
한때 브라우저에서 돌던 Java는 진짜 JVM이었다. 객체와 GC가 있고, 픽셀을 그리고 네트워크에 연결하는 등 바깥 세계와 상호작용했다. 애플릿 시절을 기억하는 Cay의 말로는 시작하는 데 꽤 오래 걸렸다. Wasm은 훨씬 단순한 VM이라 아주 빠르게 시작하고 시스템 접근이 전혀 없다. 발표 자료 원본(Markdown)의 "JVM vs WASM" 슬라이드는 이렇게 대비한다.

- **Java**: 통합 객체 모델, 자동 GC, 시스템 콜(io/posix 유사) 기본 지원, 임의 점프가 가능한 전통적 스택 머신 명령어 집합, 150ms 이상의 시작 시간
- **WASM**: 구조화된 스택 머신(loop, block, if 지원), 구조화된 제어 흐름 ...

그럼에도 Wasm이 중요한 이유는 두 가지다. 첫째, Java는 더 이상 브라우저에서 돌지 않지만 Wasm은 돈다. 둘째, 뒤에서 보듯 브라우저 밖에서도 쓸 수 있다. JavaScript, Rust, Go, C++ 등을 Wasm으로 컴파일할 수 있으므로 그렇게 만든 Wasm을 Java에서 호출할 수 있고, 반대로 Java를 Wasm으로 컴파일해 Wasm을 실행하는 환경에서 돌릴 수도 있다.

발표가 다루는 사용 사례는 다음과 같다.

1. **브라우저의 Java (Jeff)**: React가 싫다면 Java 실력으로 웹 앱 UI를 작성해 브라우저에 배포한다. 백엔드 없이 브라우저에서만 도는 앱도 만들 수 있다. 예전 애플릿처럼.
2. **브라우저 밖 (Cay)**
   - Java에서 Wasm 호출: foreign function으로도 네이티브 코드는 부를 수 있지만, Wasm을 쓰는 이유가 따로 있다.
   - Java를 Wasm으로 컴파일해 임의의 Wasm을 실행하는 환경에서 실행: "그런 환경이 있다면 다른 열등한 언어 대신 Java로 작성하고 싶지 않겠는가?"

### Wasm은 극도로 제한적이다 [05:12]
풍부한 JVM에 익숙한 사람은 Wasm이 얼마나 제한적인지 먼저 이해해야 한다. "Interfacing with Wasm" 슬라이드가 꼽는 Wasm 명령어의 범위는 변수와 제어 흐름, 산술·수치 연산, 선형 메모리, 외부 참조(external references)가 전부다. 말로 풀면 Wasm VM에는 변수, goto, 산술 연산, 그리고 바이트 블록인 선형 메모리(linear memory)가 있을 뿐이다. 픽셀을 그리거나 소켓에 연결하는 기능은 없고, 유일한 수단은 외부에서 제공해야 하는 호출(call out)이다.

Wasm이 안전하다고 하는 이유는 샌드박싱이 쉬워서인데, 그건 애초에 할 수 있는 게 없기 때문이다. Java와 대조된다. 애플릿이 사라진 이유는 Java가 너무 많은 일을 할 수 있어서 공격 표면이 커졌기 때문이다. 직렬화 트릭 같은 악의적 공격이 나오자 Oracle은 보안을 더 이상 보장할 수 없다고 했고 브라우저 벤더들은 플러그인을 제거했다. Wasm은 스펙트럼 반대편에 있다. 할 수 있는 게 거의 없어서 안전하다.

그래서 Wasm과 상호작용하려면 **글루 코드**가 필요하다. 엄밀히 JavaScript일 필요는 없지만 이날 본 예제는 전부 JavaScript였다. Wasm 안으로 무언가를 넘기려면 다른 형태로 바꿔 메모리 블록에 밀어 넣어야 하고, Wasm에서 밖으로 호출할 때도 보통 JavaScript 브리지 코드가 있다. 이 글루 코드는 양이 꽤 되고 만들기도 쉽지 않다. 3부에서 이 점이 다시 드러난다.

## WAT, WABT, WASI, WIT: 용어와 최신 동향 [07:19]
![WAT, WABT, WASI, WIT 슬라이드](../slides/37_fy0KyGLrbJo/09m40s.jpg)

Wasm 생태계의 용어들은 다 귀여운 이름을 갖고 있다.

- **WAT (WebAssembly Text Format)**: Wasm 바이너리 명령어를 텍스트로 쓴 것. 이날 직접 보지는 않았다.
- **WABT (WebAssembly Binary Toolkit)**: Wasm 파일을 분석·처리하는 도구 모음. 예를 들어 `wasm2wat`는 wasm 파일을 텍스트 포맷으로 바꾼다.
- **WASI (WebAssembly Systems Interface)**: Wasm 안에서는 파일을 읽거나 소켓에 연결할 방법이 없다. 이런 기능(files, sockets, http, threads, gc, SQL 등)의 표준 인터페이스를 정의하는 작업이다.
- **WebAssembly Components**: Cay는 "다행히 WAC는 아니다"라고 농담한다. 상호운용성 표준화를 목표로 하는 컴포넌트 모델이다.
- **WIT (Wasm Interface Type)**: 컴포넌트의 import/export와 타입을 기술하는 인터페이스 타입 정의. 아무것도 못 하는 Wasm에서 바깥 세계를 부르는 새 방법을 정의하려면 WIT로 기술하면 되고, WASI의 기능들도 이렇게 기술된다.

이 모든 것은 **블리딩 엣지**다. webassembly.org의 기능 현황 페이지를 보면 기능마다 런타임 지원 수준이 제각각이다. WASI도 단계별로 나뉘어 있다. wasi.dev에 따르면 WASI 0.3은 0.2에서 점진적으로 발전한 다음 릴리스이고 Clocks, Random, Filesystem, Sockets, CLI, HTTP 인터페이스가 draft로 제안돼 있다. WASI 0.2는 WIT IDL과 Component Model로 정의된 현재 최신 릴리스다. 이날 소개하는 도구들도 모두 지원 수준이 달라서, 결국 갖춰질 상호운용성이 아직은 쉽지 않다.

## Part 2: 브라우저에서 Java 돌리기 [09:26]
Jeff에 따르면 어디를 봐야 하는지 안다면 Java를 브라우저로 가져가는 솔루션은 15년 전부터 열 개가 넘게 있었다. 대표적인 것이 Google이 주도한 GWT이고, 지금은 J2CL로 바뀌어 Google Docs 계열 앱에서 여전히 쓰인다. 하지만 표준 Java 런타임을 지원하지 않아서 "순수 Java를 사랑하는" 사람에게는 맞지 않는다. 그래서 런타임 호환성을 중시하는 세 후보만 골랐다.

![The Contenders: CheerpJ, TeaVM, GraalVM WebImage](../slides/37_fy0KyGLrbJo/10m15s.jpg)

| 별칭 | 도구 | 방식 |
|---|---|---|
| The Reigning Champ (현 챔피언) | **CheerpJ** | 브라우저 안의 실제 JVM. 데스크톱 경험에 가장 가깝다 |
| The Street Fighter (길거리 싸움꾼) | **TeaVM** | 바이트코드를 AOT로 JavaScript, WebAssembly, 심지어 C로 변환 |
| The New Contender (신예) | **GraalVM Web Image** | TeaVM과 같은 AOT 접근이지만 실제 Java(OpenJDK) 클래스 라이브러리를 사용 |

- **CheerpJ**: OpenJDK를 실제로 포팅하고, 백엔드에서 우리가 기대하는 플랫폼 서비스를 구현했다. 실제 JAR 파일에 작은 래퍼만 씌우면 JAR와 JVM을 내려받아 실행한다. 영리하게 바이트 범위(byte range) 요청을 써서 80MB 런타임 전체가 아니라 대부분의 앱에서 10MB 정도만 받는다. 슬라이드 정리로는 OpenJDK JRE를 갖춘 브라우저 기반 Wasm JVM이고 JIT으로 asm.js를 만든다. 주 대상은 Swing 앱(애플릿·JNLP 포함)과 Java 라이브러리이고, "Java Library Mode", DOM, SnapKit도 지원한다. 데모로는 벤더 데모 모음(cheerpj.com/docs/community), SwingSet3(cheerpj-example-swingset3.leaningtech.com), ReportMill(reportmill.com/rm15/app.html)이 걸려 있다.
- **TeaVM**: 한 사람이 개발하는 프로젝트로, Jeff는 "놀라운 엔지니어링"이라고 평가한다. 바이트코드를 Wasm으로 AOT 변환하므로 JIT 오버헤드가 없다. 데드 코드를 모두 찾아내 런타임에서 필요한 부분만 가져오고, 심볼까지 축소(minify)해 결과 파일을 최대한 작게 만든다.
- **GraalVM Web Image**: TeaVM과 같은 방식이지만 실제 Java를 쓰기 때문에 훨씬 견고하고, 데스크톱에서 돌던 것이 브라우저에서도 똑같이 돈다는 일관성 면에서 유력한 후보가 될 것이다. 슬라이드 정리로는 공식 JRE를 Wasm으로 바꾸는 AOT 트랜스파일러이고, 주 대상은 Java 라이브러리와 DOM이다. 데모는 Spring Shell(graalvm.github.io/graalvm-demos/web-image/spring-shell/)과 컴파일러(.../web-image/javac)다.

### "Compilers, compilers, compilers" 데모 [12:33]
이런 도구를 만든 사람들은 왜인지 하나같이 브라우저에서 Java 컴파일러부터 돌려 보고 싶어 한다. 그래서 모든 도구에 그런 예제가 있다. Java Playground 같은 기존 도구는 코드를 서버로 보내 컴파일하고 결과만 돌려받는 왕복 구조다. 반면 이 데모들은 컴파일러 전체를 브라우저로 가져와 클라이언트에서 컴파일한다. 정적 웹사이트 외에 서버가 필요 없다. Jeff는 CheerpJ 기반의 JavaFiddle(javafiddle.leaningtech.com)에서 `Hello, World!`를 컴파일·실행해 보였다. 화면 설명에 따르면 JavaFiddle은 전부 브라우저에서 돌고 Swing을 포함한 Java SE 8 전체를 지원한다.

![Compilers, compilers, compilers: 도구별 데모와 크기](../slides/37_fy0KyGLrbJo/15m00s.jpg)

| 도구 | 데모 | 크기 |
|---|---|---|
| TeaVM | teavm.org/playground.html | 8.3 MB (실행 가능) |
| CheerpJ | javafiddle.leaningtech.com | 24 MB (실행 가능) |
| GraalVM | graalvm.github.io/graalvm-demos/web-image/javac | 10 MB (컴파일만) |
| SnapCode | reportmill.com/SnapCode | 23 MB (IDE 전체), 15 MB (실행) |

### 브라우저 Java의 장점 [14:39]
Jeff는 앱을 파는 작은 회사를 운영하는 입장에서 장점을 정리한다. 슬라이드 "Benefits of WASM/Browser deployment"에는 아래 항목 외에 "브라우저 샌드박스가 보안 우려를 최소화한다"는 점과, Java 개발자에게는 반복 개발과 디버깅이 편하다는 보너스도 적혀 있다.

- **진입 장벽 제거**: 요즘은 낯선 사이트에서 앱을 내려받아 설치하는 게 무섭다. 이 회사를 믿을 수 있는지, 파일 100개를 숨겨 놓고 20년 동안 따라다니지 않을지 걱정된다. 브라우저 앱은 이런 걱정이 없다.
- **코드 서명 불필요**: 데스크톱 앱은 코드 서명을 하느라 온갖 절차를 거쳐야 했다.
- **진짜 run anywhere**: 브라우저에서 돌면 태블릿, 폰, 노트북에서 다 돌고, 많은 자동차 콘솔에서도 돈다.
- **데스크톱에서도 최고 수준**: JavaScript 개발자는 앱을 데스크톱으로 가져가려면 Electron을 써야 하고, 그러면 곧바로 Chrome을 감싼 1GB짜리가 된다. Java는 데스크톱에서도 동급 최고다.

### 단점과 우회책 [15:41]
슬라이드 "Caveats of WASM/browser development"는 먼저 Wasm에는 OpenJDK 전체를 타깃으로 삼는 데 필요한 구성 요소가 사실상 없다는 점을 짚는다. 나머지 항목은 다음과 같다.

- **파일 시스템**: Wasm은 최대한 단순하게 설계돼 일부 도구에는 파일 시스템이 없다(슬라이드 기준 CheerpJ와 GraalVM은 브라우저 로컬 파일 시스템을 제공하고 TeaVM은 제공하지 않는다). 지원하는 도구도 에뮬레이션해서 IndexedDB 같은 곳에 저장한다. 데스크톱 파일에 접근하려면 별도 인터페이스가 필요하다.
- **네트워킹**: Java에서는 HTTP URL을 주면 바이트를 받지만, 브라우저는 대상 사이트가 허용하도록 설정돼 있지 않으면 막는다. VPN류 해법이나, URL을 백엔드 서버로 보내 대신 가져오는 CORS 프록시로 우회할 수 있다(슬라이드에는 프록시 서버와 TailScale이 예로 적혀 있다).
- **백트레이스**: 도구들이 minify를 하기 때문에 스택 트레이스에 익숙한 메서드 이름 대신 인코딩된 짧은 문자열이 나온다. 슬라이드에 따르면 줄 번호가 빠지기도 한다.
- **트랜스파일 시간**: CheerpJ는 JAR를 그대로 실행하니 문제가 없지만, 다른 도구는 JAR를 만든 뒤 트랜스파일러를 돌려야 해서 반복 주기가 20~30초씩 걸린다(슬라이드에는 10~20초로 적혀 있다). Java 개발의 장점인 빠른 반복이 다소 줄어든다.

### SnapCode 데모 [17:46]
SnapCode는 Jeff가 만든 "웹용 진짜 Java IDE"다. NetBeans, Eclipse, IntelliJ로 시작하려면 다섯 쪽짜리 설치 안내서가 필요하지만, 브라우저에서는 그냥 실행하면 된다.

1. **Playground**: 자료를 읽던 웹사이트에서 Playground를 누르면 바로 코드를 쓸 수 있다. Java Playground와 달리 서버가 없고 전부 정적이며 클라이언트에서 돈다. 입력하는 동안 이미 컴파일이 끝나 있고, Run을 누르면 브라우저에서 실행된다. HTML·JavaScript와 Java 클라이언트 UI가 한 페이지에 공존하는 하이브리드 앱의 예다. 이때 실행한 코드는 애니메이션이 붙은 "Hello World" 버튼이다(오른쪽이 잘린 줄은 `...`).

   ```java
   var button = new Button("Hello World");
   button.setPropsString("Font: Arial Bold 24; Margin:40; Padding:10 ...");
   button.setAnimString("time: 1000; scale: 2; time: 2000; scale: 1; ...");
   button.getAnim(0).setLoopCount(3).play();
   button.addEventHandler(e -> show(new Label("Stop that")), View.Ac...);
   show(button);
   ```

2. **버튼의 정체**: Cay가 "그 버튼은 Swing이냐"고 묻자, Jeff는 자신이 만든 Java UI 킷 **SnapKit**이라고 답한다. 데스크톱에서는 Swing과 Graphics2D로 픽셀을 그리고, 브라우저에서는 HTML canvas 요소와 DOM/Web API를 써서 네이티브 속도를 낸다. Swing의 이미징 라이브러리 등을 내려받을 필요도 없다.
3. **앱 실행과 로딩 시간**: 같은 페이지에서 "Run app"을 누르면 전체 IDE가 뜬다. Jeff는 과감하게 새로고침까지 해 보인다. 처음 실행할 때는 런타임 15MB를 받는데, 그는 그리 큰 양이 아니라고 강조한다. 최근 본 블로그에 따르면 New York Times 첫 페이지가 49MB이고, 15MB는 YouTube 2초 분량이다. 브라우저 Java가 실행 비용 때문에 불가능하다고 생각하는 사람이 많지만 실제 실행 시간은 1초 정도이고, 데스크톱보다 브라우저에서 더 빨리 뜰 때도 많다.
4. **IDE 기능**: "New Java Snippet"으로 바로 코딩을 시작한다. 현대 IDE의 기능을 다 갖추면서도 훨씬 친근하게 만드는 것이 목표다. 교육 현장에는 데스크톱 대신 Chromebook만 있어서 설치 자체가 불가능한 경우가 많은데, 설치에 하루를 날리지 않고 브라우저에서 전체 IDE를 쓸 수 있다. 시작 화면에는 Tetris, Jewels, SnappyBird, Asteroids, Charting 샘플이 있다.
5. **터틀 그래픽과 3D 차트**: IDE의 Help 패널에는 Create UI, Create 3D, Draw Vector Graphics, DOM Manipulation 같은 예제 코드가 있고, Copy로 바로 가져다 쓸 수 있다. Jeff가 고른 것은 나선을 그리는 터틀 그래픽 예제다. 코드를 추가하면 뒤에서 컴파일돼 바로 실행된다.

   ```java
   // Create draw view and show
   var drawView = QuickDraw.createDrawView();
   show(drawView);

   // Set start point and make a thousand move-forward/turn calls
   drawView.moveTo(200, 200);
   for (int i = 0; i < 1080; i++) {
       drawView.forward(i / 360d);
       drawView.turn(1);
   }
   ```

   Jeff는 학생들이 Python에서 몇 줄로 그래프를 띄우는 것을 보면 "Python envy"를 느꼈는데, 이제 Java로도 된다고 말한다. WebGL 바인딩을 쓴 3D 차트 예제다.

```java
// Create XYZ data arrays
var x = DoubleArray.fromMinMax(-3, 3);
var y = DoubleArray.fromMinMax(-4, 4);
var z = mapXY(x, y, (a,b) -> Math.sin(a) + Math.cos(b));

// Create and show 3D chart
var chart = chart3D(x, y, z);
show(chart);
```

![SnapCode에서 3D 차트를 그리는 장면](../slides/37_fy0KyGLrbJo/23m20s.jpg)

이 프로그램은 데스크톱에서도 똑같이 돈다. 개발은 전부 데스크톱에서 하고, 출시할 때 같은 JAR를 웹에 올리면 끝이다. 슬라이드에는 SnapCode와 SnapKit Arcade를 CheerpJ 버전과 TeaVM 버전으로 각각 실행해 볼 수 있는 링크가 정리돼 있다(reportmill.com/SnapCode, /SnapCode/tvm, /SnapDemos, /SnapDemos/teavm).

### DOM 프로그래밍과 JS Interop [23:08]
Swing이나 SnapKit보다 낮은 수준이 필요하면 GraalVM, CheerpJ, TeaVM 모두 DOM API를 직접 호출할 수 있다. JavaScript로 브라우저 프로그래밍을 해 본 사람에게 익숙한 방식으로 window의 document를 얻고, 버튼을 만들어 보여 준다. SnapCode에서 실행한 코드는 다음과 같다.

```java
import snap.webapi.*;

var doc = Window.getDocument();
var button = doc.createElement("button");
button.getStyle().setCssText("position:fixed; top:20px; left:20px; padding:20px");
button.setTextContent("Hello World!");
doc.getBody().appendChild(button);
```

결과는 평범한 HTML 버튼이라 "좀 시시하다". 하지만 그 뒤에서는 CheerpJ JVM이 돌고, 그 위에 SnapKit이 있고, 컴파일러가 로드돼 있고, 자식 프로세스로 iframe이 떠 있고, 그 안의 HTML 문서에 HTML 버튼이 들어 있다.

도구별 Java와 JS 브리지 지원은 다음과 같다(슬라이드 "JS Interop (Java <-> JS bridge)").

- **TeaVM**: 전체 Web API 브리지 라이브러리 제공. native 메서드에 JS 스니펫을 주입하는 애노테이션 제공.

```java
@JSBody(params = {"anObj"}, script = "console.log(anObj);")
public static native void log(Object anObj);
```

- **GraalVM**: 기본 타입 브리지 라이브러리(`JSObject`) 제공. native 메서드에 JS 스니펫을 인코딩하는 애노테이션 제공.
- **CheerpJ**: JNI 방식으로 정의한 native 메서드를 등록된 JS 함수에 매핑. 기본 타입(`JSObject`) 제공. 전체 Web API 브리지 라이브러리는 커뮤니티(CJDom)에서 제공.

브리지 라이브러리로 Web API에 바로 접근할 수도 있고, 원시 JavaScript 문자열을 실행하는 방법도 있다.

### 시작하기 [25:15]
도구들은 모두 시작이 아주 쉽다. 기본적으로 JAR를 바이트코드에서 WebAssembly로 바꾸는 과정을 돌리고, 10줄짜리 HTML 파일로 감싸면 된다. 각 가이드도 대체로 한 페이지 분량이다. TeaVM의 예는 다음과 같다.

1. `build.gradle`에 gradle/maven 플러그인 추가
2. `gradlew build teavm` 실행
3. JS 파일을 부르는 `<script>`가 있는 HTML 작성
4. 브라우저에서 열기 (가이드: teavm.org/docs/intro/getting-started.html)

```html
<html>
  <head>
    <title>TeaVM example</title>
    <script type="text/javascript" charset="utf-8" src="js/teavm.js"></script>
  </head>
  <body onload="main()"></body>
</html>
```

GraalVM도 같은 식의 Getting Started 슬라이드가 이어진다.

## Part 3: 브라우저 밖, Java가 Wasm을 호출하다 [25:55]
노트북을 바꿔 Cay가 서버 쪽 이야기를 시작한다. 브라우저 쪽 상황은 훌륭하다. 이제 Java를 어느 때보다 잘 브라우저에서 돌릴 수 있고, "지금까지 브라우저에서 쓰이던 그 열등한 언어" 없이 Java로 UI를 쓸 수 있다.

브라우저 밖에서는 Rust, Go, C++ 등 어디서 왔든 Wasm 코드를 Java에서 호출할 수 있다. C 코드는 foreign function이나 JNI로도 부를 수 있지만 Rust 코드를 Java에서 부르기는 쉽지 않다. Wasm으로 먼저 컴파일하면 가능해진다. 샌드박싱도 이유가 된다. Cay가 만난 한 사람은 고객이 보내 준 비즈니스 로직 코드를 신뢰할 수 없어서 Wasm 샌드박스에 넣어 Java 안에서 실행한다고 했다.

이를 위한 런타임은 다음과 같다.

- **Chicory**: Java로 작성된 Wasm 런타임이라 Java에서 바로 호출할 수 있다. 다만 WASI 0.1 수준만 지원하고 예외 처리(exception handling)를 지원하지 않는 점이 아쉽다.
- **GraalWasm**: Java에서 Wasm을 소비(consume)하게 해 준다. 앞서 Jeff가 보여 준 GraalVM Web Image는 Java를 브라우저용 JavaScript나 Wasm으로 바꾸는 반대 방향이다. Graal은 Wasm을 소비하기도 하고 생산하기도 하며 각각 코드명이 달라 헷갈린다.
- **GraalJS**: Java에서 JavaScript를 소비한다.

### 데모 1: Quarkus + Chicory로 Markdown 변환 [28:25]
며칠 전 Chicory가 Quarkus 확장으로 나온 것을 보고 Cay는 Quarkus 웹 앱이 Wasm 모듈을 호출해 Markdown을 HTML로 바꾸는 데모를 만들었다. 이번 코드는 Jeff의 데모와 달리 서버에서 돈다.

- Quarkus + Chicory 조합
- C로 작성해 Wasm으로 컴파일한 `markdown-wasm` 사용
- 슬라이드 표기: "Credit: Copilot"

`./mvnw quarkus:dev`로 띄우고 localhost:8080에 접속하면 왼쪽에 Markdown 입력창이 있다. Convert를 누르면 서버에서 Wasm 모듈이 호출되고 변환된 HTML이 오른쪽 iframe에 표시된다. 데모 페이지 자체의 설명에 따르면 서버에 JavaScript가 필요 없고, 네이티브 바이너리나 JNI 없이 순수 JVM에서 실행되며, 약 56KB인 markdown-wasm 모듈은 한 번 로드해 요청 간에 공유한다.

![Quarkus + Chicory로 서버에서 Markdown을 HTML로 변환한 결과](../slides/37_fy0KyGLrbJo/34m50s.jpg)

Markdown 변환을 굳이 Wasm으로 할 이유는 없다. 이 데모는 "누군가 만들어 둔 변환 라이브러리가 Wasm으로 존재하고, 다시 쓰고 싶지 않다"는 상황의 대용이다. 코드는 Quarkus 리소스가 서비스 메서드를 부르고, 서비스가 Wasm 모듈을 호출하는 구조로 단순하다. 프로젝트(`quarkus-chicory-markdown`)의 `resources`에 `markdown.wasm`이 들어 있고, 리소스 클래스는 평범한 JAX-RS 엔드포인트다(IDE에는 `copilot-swe-agent[bot]`이 작성자로 표시돼 있다).

```java
@POST
@Path("/convert")
@Consumes(MediaType.TEXT_PLAIN)
@Produces(MediaType.TEXT_HTML)
public Response convert(String markdown) {
    try {
        String html = markdownService.convertToHtml(markdown);
        return Response.ok(html, MediaType.TEXT_HTML).build();
    } catch (Exception e) {
        LOG.severe("Markdown conversion failed: " + e.getMessage());
        return Response
            .serverError()
            .entity("<p>Markdown conversion failed. Please check the server logs.</p>")
            .type(MediaType.TEXT_HTML)
            .build();
    }
}
```

이상한 부분은 서비스 쪽에 있다.

```java
public synchronized String convertToHtml(String markdown) {
    byte[] inputBytes = markdown.getBytes(StandardCharsets.UTF_8);

    // Allocate input buffer in WASM heap.
    int inputPtr = (int) wrealloc(0, inputBytes.length)[0];
    instance.memory().write(inputPtr, inputBytes);

    // j = parseUTF8(inputPtr, inputLen, parseFlags, outputFlags, resultSlotPtr, callback=0)
    long outputLen = instance.export("j").apply(
        inputPtr,
        inputBytes.length,
        PARSE_FLAGS_DEFAULT,
        OUTPUT_FLAGS_HTML,
        resultSlotPtr,
        0L)[0];

    // Free the input buffer.
    instance.export("e").apply(inputPtr);

    // Read output pointer from the result slot and then read the HTML bytes.
    int outputPtr = instance.memory().readInt(resultSlotPtr);
    byte[] outputBytes = instance.memory().readBytes(outputPtr, (int) outputLen);
    return new String(outputBytes, StandardCharsets.UTF_8);
}

/** Calls {@code wrealloc(ptr, size)} - Emscripten's realloc export (export "d"). */
private long[] wrealloc(long ptr, long size) { return instance.export("d").apply(ptr, size); }
```

사용자가 메모리 블록 할당 같은 이상한 일을 하는 작은 코드 조각을 직접 제공해야 한다. `"j"`, `"e"`, `"d"` 같은 export 이름도 알아내야 한다. Cay는 어떻게 하는지 전혀 몰라서 AI에게 물었고, AI가 이 무작위해 보이는 글루 코드를 꽤 잘 만들어 줬다. 직접 알아낼 수도 있지만 지루하고 시간이 많이 든다. 모듈만 있으면 그냥 부를 수 있을 것 같지만 실제로는 해야 할 일이 꽤 남아 있다.

### 데모 2: GraalWasm으로 Pandoc 호출 [30:39]
Markdown 변환은 Java로도 쉽게 할 수 있으니 시시하다. 그래서 Cay는 더 복잡한 Pandoc에 도전했다. Pandoc은 Haskell로 작성돼 Java에서 부르기 어렵다. 별도 프로세스로 실행할 수는 있지만, 직접 호출하고 샌드박스에 넣을 수는 없다. 1부에서 본 Pandoc Wasm 모듈이 있으니 Graal 팀에 Graal 안에서 Pandoc을 돌리려면 무엇이 필요한지 물었고, Cay가 직접 하지 못해서 Graal 팀이 데모를 만들어 줬다(프로젝트명 `graalwasm-micronaut-pandoc`). 시간 관계상 실행하지 않고 코드만 봤다.

- 프로젝트에 들어 있는 `pandoc-wasm.wasm`은 1부의 사이트에서 받은 원본이 아니다. 원본은 Graal이 처리하지 못하는 방식의 예외 처리를 쓰고 있어서, Graal 엔지니어가 도구로 모듈 전체를 다시 써 현재 Graal에서 동작하는 다른 방식의 예외 처리를 쓰게 했다.
- JavaScript에서는 함수 하나만 부르면 변환이 끝나니, Cay는 문자열을 바이트 배열로 넣고 빼는 정도만 하면 될 줄 알았다. 실제로는 훨씬 많은 일이 필요했다. Graal 팀은 모듈을 로드하는 JavaScript 글루 코드(`pandoc-loader.mjs`)와 그것을 생성하는 셸 스크립트(`build-pandoc.sh`)를 작성했다. 화면에는 `globalThis.btoa`/`atob` 폴리필, base64 디코딩, 소스를 패치하는 `replaceOrFail` 함수 등이 보인다.
- 문자열 하나를 주고받으려 해도 바이트 배열로 바꾸고, 이 구성에서 요구하는 방식으로 메모리에 넣고, 메모리를 할당해 그 포인터를 넘겨야 한다. Wasm은 숫자와 바이트 배열 안의 포인터밖에 모르기 때문이다. 이 포인터는 블록을 넘어설 수 없다는 점에서 C 포인터보다 안전하지만, 변환은 어딘가에서 해야 한다.

앞으로 WIT 같은 타입 정의가 갖춰지면 Java에서 투명하게 프록시할 수 있으리라는 약속은 분명히 있다. 하지만 아직은 아니다. Cay가 Graal의 지인에게 이 글루 코드를 어떻게 썼느냐고 묻자 "챗봇이 꽤 잘하더라"는 답이 돌아와 청중이 웃었다.

Graal 팀이 제공하는 다른 예로는 Rust로 작성한 이미지 처리 라이브러리를 Wasm으로 컴파일해 서버에서 호출하는 것이 있다. Java에 없는 기능이 다른 언어로 있고 그것을 Wasm으로 컴파일할 수 있다면 선택지가 된다.

## Part 3-2: Java를 Wasm으로 컴파일해 엣지에서 실행 [34:47]
반대 방향으로 Java를 Wasm으로 컴파일해 실행할 수도 있다. Java를 Wasm으로 컴파일하는 방법은 사실상 Graal과 TeaVM 두 가지다. 다른 것들도 써 봤는데 어느 정도 동작은 하지만 1인 프로젝트이거나 방치된 상태에 가깝다.

![Wasm on the Edge 슬라이드](../slides/37_fy0KyGLrbJo/36m10s.jpg)

배포 대상은 다음과 같다.

- **Cloudflare**: Wasm workers
- **Fermyon (현재 Akamai Functions)**: Akamai에 인수됐고, Akamai 네트워크 노드에서 Wasm 모듈을 실행한다. 장점으로 샌드박스, 빠른 시작, 낮은 리소스 사용을 내세운다. Cay도 시작이 정말 빠르다고 인정한다.

이런 서비스를 Java로 작성하고 싶지 않겠는가? 그런데 API는 Rust와 Python은 잘 지원하지만 Java 지원은 시원찮다. 대신 예전에 Perl 프로그램을 CGI로 돌리던 방식으로 Java 프로그램을 돌릴 수 있다. 표준 입력으로 데이터를 받고, 표준 출력으로 응답하고, 호출 파라미터는 환경 변수로 받는다. 표준 입력과 표준 출력을 읽고 쓰고 환경 변수를 읽을 수만 있으면 된다.

### 데모 3: 랜덤 농담 서비스 [36:53]
"엣지에서 뭘 할까?" 고민한 Cay는 세상에 꼭 필요한 랜덤 농담 서비스를 만들었다. 파라미터를 하나 더 두려고 랜덤 명언도 넣었다. 이 서비스를 Akamai 네트워크에 배포해 어디서든 가까운 노드에서 쓸 수 있게 했다.

![Demo: Wasm on Cloudflare 슬라이드](../slides/37_fy0KyGLrbJo/39m05s.jpg)

- Java로 작성하고, TeaVM으로 Wasm으로 변환했다(target type `WEBASSEMBLY WASI`). Graal은 아직 Fermyon이 원하는 종류의 Wasm을 만들지 못한다. 언젠가는 될 것이다.
- API 제한을 극복해야 했고, 여기서도 AI(슬라이드 표기 "Credit: ChatGPT")의 도움을 받았다. 환경 변수를 읽기 위한 브리지가 그 예다. 화면에 보인 `Env.java`는 WASI preview1 함수를 직접 import한다.

```java
public final class Env {
    @Import(module = "wasi_snapshot_preview1", name = "environ_sizes_get")
    private static native int environ_sizes_get(Address count, Address bufSize);

    @Import(module = "wasi_snapshot_preview1", name = "environ_get")
    private static native int environ_get(Address environ, Address buf);

    // static buffers (no malloc required)
    private static final int[] countBuf = new int[1];
    private static final int[] sizeBuf  = new int[1];
    private static final int[] envPtrs  = new int[128];
    private static final byte[] envBuf  = new byte[8192];

    private static Map<String,String> cache;

    public static String getenv(String key) {
        if (cache == null) {
            load();
        }
        return cache.get(key);
    }

    private static void load() {
        cache = new HashMap<>();
        Address countPtr = Address.ofData(countBuf);
        Address sizePtr  = Address.ofData(sizeBuf);
        environ_sizes_get(countPtr, sizePtr);
        ...
    }
}
```

배포된 서비스를 찾지 못해 Cay는 `spin up`으로 로컬(127.0.0.1:3000)에서 띄웠다. Jeff가 "농담이 별로라 볼 가치가 없다"고 하자 Cay는 "그래도 Java라서 더 낫다"고 받았고, 결과를 본 뒤 "볼 가치 없다고 했잖아"로 마무리했다. 전체 코드는 내려받아 읽어 볼 수 있다.

### 가짜 블로그 주의 [41:07]
슬라이드의 마지막 항목은 "Beware of bogus blogs: No, you cannot Graal-native executable to Wasi"다. Cay가 읽은 한 블로그는 임의의 Spring Boot 애플리케이션을 Chromium의 엣지에서 돌렸다고 주장했다. 먼저 x86 명령어로 변환한 뒤 x86 명령어를 Wasm으로 바꿨다는 것이다. 그런 일은 불가능하고, 알고 보니 AI가 생성한 블로그였다.

## 정리와 전망 [39:03]
요약 슬라이드(일부만 화면에 잡힘)는 Wasm이 무엇이고(Java 바이트코드를 돌리는 JVM과 대비되는 스택 기반 VM), 사용 사례별 도구가 무엇인지 정리한다.

- 브라우저: CheerpJ, TeaVM
- Java를 Wasm으로 컴파일: TeaVM, GraalVM
- Java 애플리케이션용 Wasm 런타임: GraalVM, Chicory

**Challenges** 슬라이드는 두 가지를 짚는다.

- **Java와 Wasm 사이 인터페이스가 투박하다**: 개선될 수 있지만 지금은 아니다. Java 프로그래머가 메모리 할당이나 포인터를 신경 써야 하는 것은 합리적이지 않으므로, 도구들이 훨씬 투명해져야 한다.
- **API 접근이 제한적이다**: 설계상 그렇다.

여기에 도구 간 비호환도 크다. 도구마다 지원하는 Wasm과 WASI 버전이 다르고, 밖에서 가져온 모듈이 어떻게 만들어졌는지에 따라 브리징이 필요하다.

그렇다면 이것이 미래인가? Cay는 샤를 드골이 브라질을 두고 했다는 말을 인용한다. "브라질은 미래의 나라이고, 앞으로도 언제나 그럴 것이다." 외교관의 말답게 약속이 실현되면 그 자리를 지킨다는 긍정으로도, 행운을 빈다는 냉소로도 읽힌다. 이 세션의 목적 중 하나는 전도(evangelize)다. 만드는 게 지나치게 어려운 건 아니지만, 사용자 수요와 개발자 수요가 어디 있느냐는 닭과 달걀 문제가 있다. 퍼즐 조각들이 모이고 있지만 아직 다 맞춰지지는 않았다. 그러니 블로그를 읽을 때는 설명한 내용이 오늘 실제로 동작하는지, 철사와 덕트 테이프로 겨우 동작하는지, 아예 동작하지 않는지 꼼꼼히 확인해야 한다. 마지막 한 줄 요약은 "browser A-OK, server work in progress"다.

## Q&A [41:55]
- **(농담) 브라질 사람이 많은 이 컨퍼런스에서 드골 인용은 괜찮은가?** Cay는 Bruno에게 그들을 전부 다른 방에 모아 두라고 했다고 받아넘겼다.
- **브라우저 간 Wasm 호환성은 어떤가?** Jeff는 매우 좋다고 답했다. Edge와 Chrome 등 상당수가 같은 V8 엔진을 쓰고, Safari도 (Jeff가 알기로는) 그렇게 할 계획을 발표했다. Firefox와 Chrome에서 테스트해 왔는데 지금까지 실질적인 문제는 없었다.

## 정리
- 브라우저에서 Java를 돌리는 일은 이미 실용 단계다. 데스크톱과 같은 동작이 중요하고 JAR를 그대로 쓰고 싶다면 CheerpJ(실제 OpenJDK 포트, 바이트 범위 로딩)를, 크기와 시작 속도가 중요하다면 AOT 방식인 TeaVM이나 GraalVM Web Image를 고려할 만하다.
- 15~24MB 다운로드와 1초 수준의 시작 시간은 요즘 웹 기준으로 장애물이 아니다. 설치가 불가능한 교육 현장(Chromebook)이나 설치를 꺼리는 사용자에게 특히 효과적이다.
- 브라우저 Java의 실제 제약은 파일 시스템, CORS 네트워킹, minify된 스택 트레이스, AOT 트랜스파일에 드는 반복 시간이다. 각각 IndexedDB 에뮬레이션, CORS 프록시 등 우회책이 있다.
- 서버에서 Java가 Wasm을 호출하는 일(Chicory, GraalWasm)은 샌드박싱이나 Rust·Haskell 등 타 언어 라이브러리 재사용에 유용하다. 다만 메모리 할당과 포인터를 다루는 글루 코드가 상당히 필요하고, 모듈의 예외 처리 방식 같은 버전 차이에 부딪힐 수 있다. 실제로는 AI 도구에 글루 코드 작성을 맡기는 경우가 많았다.
- Java를 Wasm으로 컴파일해 엣지(Fermyon/Akamai, Cloudflare)에 올리는 일은 TeaVM의 WASI 타깃과 CGI 스타일(stdin/stdout/환경 변수)로 가능하지만, Java용 API 지원은 Rust·Python에 비해 빈약하다.
- Wasm, WASI, Component Model은 블리딩 엣지다. "Spring Boot를 Wasm으로" 같은 주장은 실제로 오늘 동작하는지 반드시 직접 확인해야 한다.
