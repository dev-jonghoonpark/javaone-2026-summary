---
index: 59
id: Z3eHldNlHlU
title: "JavaFX 26 Today"
title_ko: "오늘 출시된 JavaFX 26"
speakers: ["Kevin Rushforth (Oracle)"]
type: talk
category: tools
tags: ["JavaFX", "RichTextArea", "Metal", "Direct3D 12", "HeaderBar", "CSS", "Tip and Tail", "Java Verified Portfolio"]
tldr: "JavaFX 26(2026년 3월 17일 GA)은 macOS Metal 렌더링 파이프라인(옵션), headless window toolkit(프로토타입), 타이틀 바 컨트롤과 RichTextArea 개선, CSS linear easing 등을 담았다. JavaFX 27 EA에서는 Metal이 기본값이 되었고, Windows용 Direct3D 12 파이프라인도 EA 단계에 있다. Java Verified Portfolio 발표와 함께 JavaFX LTS 지원 일정도 공개됐다."
---

## 개요

JavaFX 공동 프로젝트 리드인 Oracle Java Platform Group의 Kevin Rushforth가 발표했다. 제목의 "Today"는 말 그대로다. 발표 당일인 2026년 3월 17일에 JDK 26과 함께 JavaFX 26이 출시됐다. 청중 대부분이 JavaFX를 안다고 보고 개요는 빠르게 넘긴 뒤, 지난 1년(JavaFX 25, 26)의 변화에 시간을 쓴다.

구성은 JavaFX 릴리스 모델과 tip-and-tail 정책, JavaFX 25 주요 기능, JavaFX 26 주요 기능(Metal 파이프라인, headless toolkit, 타이틀 바 컨트롤, RichTextArea), 데모, JavaFX 27 EA와 미래 작업, Q&A 순서다. Q&A에서는 같은 날 발표된 Java Verified Portfolio(JVP)에 따른 JavaFX 장기 지원 일정이 화제가 되었다.

핵심 메시지는 두 가지다. 첫째, 최신 기능이 필요하면 같은 번호의 JDK와 JavaFX를 짝지어 쓰는 tip을, 안정성이 필요하면 LTS 기반 tail을 쓰면 된다. 둘째, RichTextArea와 타이틀 바 컨트롤처럼 아직 final이 아닌 API는 지금도 쓸 만큼 준비되어 있으니 직접 써 보고 피드백을 달라는 것이다.

## JavaFX 개요 [00:50]

발표자는 공개용으로만 넣었다며 개요 슬라이드를 빠르게 넘겼다. 슬라이드 내용은 다음과 같다.

- 데스크톱·모바일 애플리케이션용 UI 툴킷이며, 노드마다 변환을 지정하는 scene graph 기반 프로그래밍 모델을 쓴다.
- Windows, macOS, Linux용 데스크톱 라이브러리가 있고, Gluon Mobile로 iOS·Android, Gluon Embedded로 Raspberry Pi 같은 linux-arm을 지원한다.
- OpenJDK 안의 OpenJFX 프로젝트로 개발되며 소스는 `github.com/openjdk/jfx`에 있다. 커뮤니티 버그 수정을 환영한다.
- 기능: 버튼·테이블·콤보박스·메뉴·다이얼로그·툴팁 등 UI 컨트롤 전체(RichTextArea는 Incubator), 내장 차트, CSS 스타일링, `BorderPane`·`GridPane` 같은 레이아웃 컨테이너(타이틀 바의 `HeaderBar`는 Preview), 2D/3D 도형·텍스트·이미지·필터 효과, properties와 binding API, 비그래픽 속성까지 구동하는 애니메이션, `MediaView`(비디오·오디오), `WebView`(Java↔JavaScript 브리지와 DOM 접근), JavaFX/Swing 상호 운용

## 릴리스 모델과 Tip and Tail [01:10]

JavaFX 11이 JDK 11 시기에 JDK에서 분리된 뒤로 JavaFX는 같은 번호의 JDK와 같은 6개월 주기로 나온다. JavaFX 11~25가 각 JDK와 함께 출시됐고, JavaFX 26은 2026년 3월 17일 JDK 26과 함께 나왔다. 릴리스 모델도 JDK처럼 "train" 방식이다. 개발 기간과 ramp-down 기간이 있고, 일정은 기능이 아니라 날짜로 정해진다. 기능이 제때 들어오면 그 기차에 타고, 못 들어오면 6개월 뒤 다음 기차를 탄다. 현재 mainline `jfx` 저장소는 JavaFX 27 개발에 열려 있다.

이번에 달라진 점은 같은 날 발표된 Java Verified Portfolio와 함께 **tip and tail 모델**(정보성 JEP, `openjdk.org/jeps/14`)을 전면 수용했다는 것이다 [02:06]. 지난 2~3년 동안 이 방향으로 조금씩 맞춰 왔다고 한다.

- **Tip**: 최신 기능 릴리스다. JavaFX 26은 JDK 26과 함께 쓰는 것을 권장한다. 개발 중에는 JavaFX N을 JDK N-1과 써도 되지만 배포용으로는 권장하지 않는다. `jdk.java.net/javafx26`이나 JavaFX 제공 업체에서 받는다. Oracle은 기능 릴리스 하나당 CPU(보안·버그 수정) 릴리스 두 번을 내고, 다음 기능 릴리스가 나오면 지원이 끝난다. 25 → 26 → 27 → 28로 계속 올라타며 새 기능과 수정을 받는 방식이다.
- **Tail**: 안정성이 필요한 기업 고객용 LTS 업데이트 릴리스다. 예를 들어 JavaFX 25.0.M을 JDK 25.0.M과 쓴다. 역시 같은 버전끼리 맞춘다. Oracle(`oracle.com/java/technologies/downloads/jvp/#JavaFX`)과 Gluon(`gluonhq.com/products/javafx/`) 등 제공 업체에서 받는다.

## JavaFX 25 주요 기능 [03:10]

JavaFX 25는 2025년 9월에 나왔고 기능·개선 20건, 버그 수정 74건이 들어갔다. 하이라이트는 다음과 같다.

- 타이틀 바 안의 JavaFX 컨트롤(Preview)
- RichTextArea 개선(Incubator)
- CSS media feature query
- TextFlow용 `TabStopPolicy`
- geometry 기반 Text/TextFlow API 추가
- Text Layout API

앞의 두 가지는 final 기능이 아니다. 하나는 preview, 하나는 incubating API다. JDK와 같은 모델이라 릴리스마다 호환되지 않게 바뀔 수 있다. API를 굳히기 전에 피드백을 받으려는 장치이고, 사용자가 non-final API를 쓴다는 것을 명시적으로 opt-in해야 한다. 그래서 25에서 26으로 올릴 때 이 두 기능을 쓰는 코드는 수정해야 할 수 있다.

### TextFlow용 TabStopPolicy [06:18]

RichTextArea 이전에도 `TextFlow`로 rich text를 직접 조립할 수 있었다. `TextFlow`는 서로 다른 폰트의 `Text` 노드들을 자연스럽게 흘려 배치하는 레이아웃 컨테이너다. 그런데 탭 위치를 기하학적으로 지정할 수 없었다. 탭 정지는 "글자 몇 개" 단위로 고정되어 있어서, 비례 폰트에서는 넓은 글자가 많은 줄과 i 같은 좁은 글자가 많은 줄의 탭 위치가 달라진다. 탭 정지는 특정 폰트와 무관해야 한다. `TabStopPolicy`는 탭 정지를 기하학적 위치로 정의하고, 마지막으로 정의한 탭 정지 뒤에는 기본 간격을 적용한다.

```java
var str1 = "This is...\t";
var str2 = "a test\tof tabs";
TextFlow flow = createTextFlow(str1, str2);

var stops = List.of(new TabStop(25),
                    new TabStop(90),
                    new TabStop(180));

var tsPolicy = new TabStopPolicy();
tsPolicy.tabStops().addAll(stops);
flow.setTabStopPolicy(tsPolicy);
```

![TabStopPolicy 예제: 폰트 크기가 달라도 탭 위치가 정렬된다](../slides/59_Z3eHldNlHlU/06m15s.jpg)

### 텍스트 관련 기타 개선 [07:20]

이전 API에 빠져 있던 geometry 메서드를 채우고 몇 가지 버그를 고쳤다.

- `TextFlow`의 inset과 padding을 제대로 반영한다.
- `Text`: `getRangeShape`, `getStrikeThroughShape`
- `TextFlow`: `getHitInfo`, `getCaretShape`, `getRangeShape`, `getUnderlineShape`, `getStrikeThroughShape`
- **Text Layout API**: `Text`나 `TextFlow`의 `getLayoutInfo()`가 `LayoutInfo`를 돌려준다. 여기에는 레이아웃 geometry의 스냅샷(텍스트 줄 목록, 선택·밑줄·취소선 같은 파생 shape, caret 정보)이 담긴다.

### CSS media feature query [07:55]

표준 CSS에 있지만 JavaFX에는 없던 기능이다. scene의 환경 설정이나 특성을 조회해 조건부로 스타일을 적용한다. 지원 항목은 color scheme(light/dark), reduced transparency 선호, 그리고 26에서 추가된 scene 크기(width, height, aspect ratio)다.

```css
.button {
        -fx-background-color: lightgray;
        -fx-text-fill: black;
    }

    @media (prefers-color-scheme: dark) {
        .button {
            -fx-background-color: darkgray;
            -fx-text-fill: white;
        }
    }
```

## JavaFX 26 주요 기능 [05:16]

JavaFX 26은 발표 당일(2026년 3월 17일) JDK 26 빌드와 같은 곳인 `jdk.java.net/javafx26/`에 공개됐다. 기능·개선 27건, 버그 수정 86건이다.

- macOS Metal 렌더링 파이프라인(optional)
- Headless window toolkit(prototype)
- 타이틀 바 컨트롤 개선(Preview)
- RichTextArea 개선(Incubator)
- CSS piecewise linear easing function
- CSS viewport 특성 media feature
- `InputStream`에서 이미지를 백그라운드로 로딩
- macOS에서 NSAccessibility로의 이전 계속

### CSS piecewise linear easing function [08:24]

JavaFX 24 무렵부터 CSS 애니메이션(transition)을 지원하기 시작했고, 26에서 linear easing function이 빠진 조각으로 추가됐다. 내장 easing 함수와 spline 함수는 이미 많았지만 임의의 함수를 직접 정의할 방법이 없었다. CSS 표준은 이를 구간별 선형 함수로 표현한다. 선형 구간을 충분히 잘게 나누면 어떤 easing 함수든 근사할 수 있다. 예제는 빨라졌다가 느려지고 끝에서 살짝 튕기는 함수다. 발표자도 이 함수를 그대로 쓸 사람은 없겠지만 이제 이런 표현이 가능하다는 걸 보여 주는 예라고 했다.

```css
.rect {
  -fx-pref-width: 100;
  -fx-background-color: orange;
  transition-property:
    -fx-pref-width, -fx-background-color;
  transition-duration: 4s;
  transition-timing-function:
    linear(0, 0.063, 0.25, 0.563, 1 36.4%,
           0.812, 0.75, 0.813, 1 72.7%,
           0.953, 0.938, 0.953, 1 90.9%,
           0.984, 1 100% 100%);
}
.rect:hover { -fx-pref-width: 300; -fx-background-color: green; }
```

### macOS Metal 렌더링 파이프라인(optional) [09:26]

Metal은 Apple이 수년째 밀고 있는 주력 그래픽 API이고, macOS의 OpenGL은 deprecated 상태다. 당장 사라지지는 않겠지만 Apple은 기능을 없애는 데 주저하지 않는다. 몇 년 뒤 Intel 아키텍처 지원이 끝나 모든 기기가 Apple silicon이 되면 OpenGL 제거를 검토할 수 있고, 그 전에 OpenGL을 Metal 위에서 에뮬레이션할 가능성도 크다고 발표자는 추측한다. JavaFX는 이에 대비해야 한다. Metal 파이프라인은 최신 하드웨어에서 성능과 호환성도 더 좋다.

- JavaFX 26에서는 optional이고 기본값은 여전히 OpenGL이다.
- 시스템 속성으로 켠다: `java -Dprism.order=mtl ...`
- OpenGL 파이프라인을 로드하지 못하면 Metal로 fallback한다.
- 향후 릴리스에서 기본값이 된다(아래 JavaFX 27에서 실제로 기본값이 됐다).

### Headless window toolkit(prototype) [10:29]

선택적으로 쓸 수 있는 "glass" 윈도잉 툴킷이다. 디스플레이나 윈도 매니저 없이 애플리케이션을 실행한다. 크로스 플랫폼이라 Mac, Windows, Linux에서 드라이버나 윈도 시스템을 신경 쓰지 않고 같은 코드가 돌고, 서버나 클라우드에서도 동작한다.

- 용도: 그래픽 카드가 없거나 종류를 신경 쓰고 싶지 않은 머신에서 테스트. Node/Scene snapshot이나 Canvas 렌더링을 이용한 오프라인 렌더링과 이미지 생성(예: 서버에서 scene graph를 그려 인쇄용 이미지로 저장)
- 소프트웨어 렌더링 파이프라인이 필요하다.
- 프로토타입이라 명령줄 옵션 두 개를 함께 줘야 하고, 잘못 주면 기대대로 동작하지 않을 수 있다. 정해진 범위 안에서 쓰면 완전히 동작한다.

```bash
java -Dglass.platform=Headless -Dprism.order=sw ...
```

발표자는 final이 아닌 기능은 모두 개발자 피드백을 원한다고 강조했다.

### 타이틀 바 컨트롤(Preview) [11:31]

그동안 창은 "애플리케이션은 여기 그리고, 타이틀 바는 시스템이 그리며, 애플리케이션은 거기 그릴 수 없다"는 구조로 고정되어 있었다. `EXTENDED` stage style은 클라이언트 영역을 헤더 바(타이틀 바)까지 넓혀 두 영역의 구분을 없애고, 애플리케이션이 그 자리에 scene graph 노드를 놓을 수 있게 한다.

- 닫기·최소화(iconify)·최대화 같은 기본 창 버튼은 시스템이 제공하고, 플랫폼에 맞는 모양과 위치(왼쪽/오른쪽)로 표시된다.
- 애플리케이션은 scene graph 맨 위에 `HeaderBar` 컨트롤을 둔다. `HeaderBar`는 기본 창 버튼이 왼쪽에 있든 오른쪽에 있든 자동으로 맞춘다.
- `HeaderBar`에서 컨트롤이 없는 영역은 드래그할 수 있다.

JavaFX 25에서 preview API로 처음 나왔고 피드백에 따라 API가 바뀌었다(앞으로도 바뀔 수 있다). 일부는 호환되지 않는 변경이다 [12:33]. 어떤 속성은 `HeaderBar`가 아니라 stage에 붙는 attached property여야 했는데 잘못된 객체에 있었고, 다이얼로그에서는 extended stage를 쓸 수 없었다. JavaFX 26에 들어간 개선은 다음과 같다.

- 다이얼로그에서 `StageStyle.EXTENDED` 지원
- `HeaderBar` 안 객체의 drag 이벤트 처리 개선
- 일관성을 위한 `HeaderBar` API 재정비

사용법의 핵심은 stage style을 decorated나 undecorated 대신 `EXTENDED`로 정하고, 보통 `BorderPane` 맨 위에 `HeaderBar`를 놓는 것이다. 그러면 크기가 알아서 맞춰지고 타이틀 바와 콘텐츠 사이에 틈이 없는 모양이 된다.

```java
// Stage style that extends content area to entire window
stage.initStyle(StageStyle.EXTENDED);

var button = new Button("Toggle Color");

// Align button to center of HeaderBar
HeaderBar.setAlignment(button, Pos.CENTER);
HeaderBar.setMargin(button, new Insets(5));

// Create HeaderBar and set it to the top of the root BorderPane
var headerBar = new HeaderBar();
headerBar.setCenter(button);

var root = new BorderPane();
root.setTop(headerBar);
```

![HeaderBar 예제: macOS 창 버튼과 같은 줄에 Toggle Color 버튼이 놓인다](../slides/59_Z3eHldNlHlU/13m30s.jpg)

## RichTextArea(Incubator) [13:36]

스타일이 들어간 텍스트는 많은 애플리케이션이 기본으로 기대하는 기능이다. 코드 syntax highlighting이나 색·굵게·기울임·하이라이트·고정폭·크기 변경 같은 인라인 강조가 그렇다. 기존 방법은 두 가지였다. `TextFlow`는 인내심이 있으면 조립할 수 있지만 제어 범위가 좁았다. WebView 기반 `HTMLEditor`는 기능은 부족하면서 너무 무거웠다.

그래서 단순한 `RichTextArea` 컨트롤을 만들었다. 완전한 편집기가 아니라 빌딩 블록이다. 기본 스타일링과 편집, 이미지나 pane 같은 노드 삽입을 지원한다. 그 위에 rich text 편집기를 만들 수 있도록 확장 가능하게 설계했고, 출발점으로 쓸 수 있는 샘플 데모 앱을 BSD 라이선스로 제공한다.

JavaFX 24에서 incubating API로 처음 나왔고, 피드백에 따라 바뀌어 왔다(일부는 호환되지 않는 변경). JavaFX 25와 26에 들어간 개선은 다음과 같다 [14:38].

- 하이라이트에 CSS 스타일을 적용하는 메커니즘
- IME(Input Method Editor) 지원. 가장 큰 변경이다.
- 빠져 있던 메서드와 속성: `applyParagraphStyle`, `insertStyles`, `lineEnding`, `setParagraphDirection`
- 기타 개선과 버그 수정

### Rich Editor 샘플 앱 [14:50]

Rich Editor 데모 앱은 RichTextArea의 기능을 보여 주면서 실제 앱의 출발점으로도 쓸 수 있다. 스타일이 들어간 텍스트 편집(텍스트 범위에 스타일 적용, 문단 속성 설정), 선택과 하이라이트, 탐색과 스크롤, 복사·붙여넣기, undo/redo를 지원한다. 툴바는 표준 API가 아니라 앱에 포함된 부분이지만 API가 제공하는 속성을 모두 다룰 수 있다. rich text 형식으로 파일을 저장하고 열 수 있으며, 소스 코드를 자기 앱에 가져다 써도 된다. 발표자는 "이건 데모지 Microsoft Word가 아니다"라고 덧붙였다.

![Rich Editor 데모: 아랍어, 이모지, 겹치는 인라인 스타일](../slides/59_Z3eHldNlHlU/15m05s.jpg)

### CodeArea [15:43]

CodeArea는 작년에 보여 줬고 크게 바뀌지 않아 이번엔 데모하지 않았다. RichTextArea의 하위 클래스로, IDE나 노트북 스타일 앱처럼 고정폭 코드를 표시하면서 내용에 따라 스타일을 입히는 용도다. 플러그인 방식의 syntax highlighter를 붙일 수 있고, 코드를 입력하거나 붙여넣는 즉시 하이라이트된다. 작년에는 개념 증명으로만 보여 줬고 실제 노트북 앱은 없지만, JavaFX로 노트북 스타일 앱을 만들 때 필요한 시각적 빌딩 블록은 모두 갖췄다.

![CodeArea로 만든 Interactive Notebook 목업](../slides/59_Z3eHldNlHlU/16m00s.jpg)

### 간단한 예제 [16:45]

이런 기능의 원칙은 "단순한 일은 단순하게, 어려운 일은 가능하게"이고, 어떤 어려운 일은 확장을 통해서만 가능하게 한다. 가장 단순한 사용 사례는 검은색 단일 폰트 `TextArea`에 스타일을 더하는 것이다. RichTextArea는 `TextArea`를 쉽게 업그레이드하는 대안이 된다. 구간마다 다른 스타일로 텍스트를 append하고, 기존 문서에 스타일을 적용하며, 컨텍스트 메뉴나 단축키로 undo할 수 있다.

스타일은 builder 패턴으로 만들고 다른 스타일에서 파생시킬 수 있다. 기본 스타일을 하나 정의하고 나머지는 거기서 파생해 필요한 부분(예: bold)만 더한다. 주로 쓰는 메서드는 두 가지다. 특정 위치나 끝에 텍스트를 넣는 `appendText`와 스타일을 바꾸는 `applyStyle`이다. `applyStyle`은 기본적으로 기존 스타일과 병합한다. 굵은 텍스트, 굵지 않은 빨간 텍스트, 다른 폰트 텍스트가 섞인 구간 전체를 선택해 italic이나 underline을 적용하면 각자의 기존 스타일을 유지한 채 병합된다. 겹치는 스타일도 매끄럽게 처리된다.

```java
var DEFAULT_STYLE = StyleAttributeMap.builder()
    .setFontFamily(DEFAULT_FONT_FAMILY)
    .setFontSize(DEFAULT_FONT_SIZE).build();

var BOLD_STYLE = DEFAULT_STYLE.combine(StyleAttributeMap .builder()
    .setBold(true).build());

// Append text with specified styles
rta.appendText("Second: ", DEFAULT_STYLE);
rta.appendText("This is bold text (yay!)", BOLD_STYLE);

// Apply new style to chars 2 (inclusive) through 10 (exclusive) in last paragraph
var tpStart = TextPos.ofLeading(4, 2);
var tpEnd = TextPos.ofLeading(4, 10);
rta.applyStyle(tpStart, tpEnd, LARGE_COLOR_BOLD_STYLE);
```

## 데모: 타이틀 바 컨트롤과 Rich Editor [18:35]

**Extended stage 데모.** 화면상으로 눈에 띄는 건 없다. 중요한 점은 `Toggle Color` 버튼이 macOS가 제공하는 실제 창 버튼과 같은 줄에 놓인다는 것이다. 최대화해도 마찬가지다. `Toggle Color`는 클릭할 수 있는 버튼이라 드래그되지 않지만, 시스템 창 버튼이나 앱 버튼이 아닌 나머지 영역은 드래그된다.

**Rich Editor 데모** [19:57]. Microsoft Word에서 빨간 글자, bold, italic, bold-italic, 취소선, 이모지가 섞인 텍스트를 복사해 Rich Text Editor 데모에 붙여 넣으면 서식이 유지된다. Word가 클립보드에 RTF(rich text format)를 올리기 때문이다. 붙여넣기 때는 클립보드의 MIME 타입을 차례로 확인한다. 먼저 JavaFX RichTextArea 고유 형식을 찾고, 없으면 RTF를 찾는다. HTML 입력 플러그인도 있지만 충분히 테스트되지 않아 데모하지 않았다고 한다. 잘 검증된 형식은 고유 형식, RTF, 일반 텍스트 세 가지다. 이어서 이모지와 겹친 스타일이 있는 문서를 불러와 전체에 취소선을 넣었다 빼도 원래 스타일이 기억되는 것, 폰트를 Arial bold로 바꾸고 크기를 키우는 것을 보여 줬다. 이 앱은 제품이 아니라 샘플 코드로 저장소에 있다.

### 정리: RichTextArea는 지금 써도 된다 [21:50]

핵심은 RichTextArea가 앱에서 바로 쓸 수 있는 완전한 컴포넌트라는 점이다. 아직 다듬을 부분이 있고 피드백을 받는 중이라 API만 final이 아니다. incubating 기능이므로 확정 전에 API가 바뀔 수 있고 실제로 바뀌어 왔다. 이미 서너 명의 개발자가 애플리케이션을 만들며 좋은 피드백을 줬고, 더 많은 피드백을 원한다. API 표면이 큰 복잡한 기능이라 제대로 다듬으려면 몇 릴리스가 걸린다. 요청 사항은 JavaFX 26을 받아 RichTextArea/CodeArea를 자기 앱에서 써 보고 의견을 달라는 것이다.

## JavaFX 27(개발 중)과 EA [22:03]

여기까지가 JavaFX 26에 들어간 내용이고, 이후는 아직 출시되지 않은 작업이다.

- mainline GitHub `openjdk/jfx` 저장소는 JavaFX 27 개발 중이다.
- JavaFX 27은 JDK 26 이상에서 빌드·테스트하며 JDK 27을 권장한다.
- GA는 2026년 9월(JDK 27과 함께) 예정이고, 마일스톤은 JDK 27 일정이 공개된 뒤 발표한다.

JavaFX 27을 목표로 진행 중인 개선은 다음과 같다. 발표자는 "이 중 일부는 들어가고, 전부 들어가지는 않을 것이 거의 확실하다"고 했다. 슬라이드 각주도 준비되면 들어가며 27에 들어간다는 보장은 없다고 적었다.

- macOS 기본 렌더링 파이프라인을 Metal로 전환 **[DONE]**
- RichTextArea 추가 개선(Incubator): tab stop policy, inline nodes
- 타이틀 바 컨트롤 추가 개선(Preview)
- Direct3D 12 렌더링 파이프라인(optional)
- 조건부 stylesheet import
- property 메타데이터 강화
- RTL/BiDi 텍스트 개선 [ONGOING]
- 더 많은 컨트롤에 NSAccessibility 구현 [ONGOING]

Metal 기본값 전환은 27 초기에 이미 끝났다. EA 빌드를 써 보면 차이를 알 수 없을 정도인데 그게 목표였다고 한다. 발표자도 전환된 걸 잊고 있었을 정도라고 했다. 더 빠르고 안정적이며, Apple이 OpenGL을 없애도 계속 동작한다. 모든 EA 빌드에 반영되어 있고 그대로 출시할 계획이다.

EA 빌드는 mainline `jfx` 저장소에서 만들어진다. Oracle 빌드는 JDK 27 EA와 같은 `jdk.java.net/javafx27/`에서, Gluon 빌드는 `openjfx.io`에서 받는다.

### Sneak peek: RichTextArea TabStopPolicy [24:08]

TextFlow에 넣었던 tab stop policy를 RichTextArea에도 넣는 작업이 리뷰 중이다(아직 통합되지 않음). tab stop policy를 문단 속성으로 두고, 기본 탭 정지는 문서 속성으로 둔다. 이 작업에서 incubating의 가치가 드러났다고 발표자는 말한다. rich text 모델에는 문단 속성과 문자 속성만 있었고 문서 전체 속성을 둘 방법이 없었다. 기본 탭 정지가 문서 전체 속성이 필요한 첫 사례였고, 모델 전체 속성을 저장하려면 document attribute 지원도 필요했다. 발표자는 이런 사례가 이번이 마지막은 아닐 것이라고 봤다.

EA 코드로 진행한 데모에서는 첫 줄에 기본 탭 위치를 세로 막대로 표시해 두었다. 기본 탭 정지를 쓰는 두 줄과, 탭 정지를 직접 지정한 두 줄이 나온다. 눈금자에서 탭 정지를 끌어 줄마다 따로 옮기고, 새로 추가하거나 삭제하고, 다시 동기화해 같은 탭 정지를 쓰게 하는 과정을 보여 줬다.

![JavaFX 27 sneak peek: RichTextArea의 TabStopPolicy](../slides/59_Z3eHldNlHlU/24m50s.jpg)

## 미래 릴리스 [26:14]

### Direct3D 12 렌더링 파이프라인 [27:05]

Apple처럼 Windows용 새 파이프라인도 만든다. Microsoft는 Direct3D 9를 deprecated로 선언하진 않았지만 더 이상 지원하지 않는 legacy API로 본다. 없앤다고 하진 않았지만 개선도 없고, 최신 시스템에서는 이후 버전의 Direct3D 위에서 에뮬레이션되는 것으로 안다고 한다. Direct3D 9와 OpenGL은 비교적 고수준이고, Metal, Vulkan, Direct3D 12는 하드웨어에 더 가까운 저수준 API다.

- `jfx-sandbox`에서 개발 중이다. 기능은 완성됐고 성능 개선과 버그 수정을 마무리하고 있다.
- EA 빌드는 `jdk.java.net/javafxdirect3d12`에서 받는다. 두 번의 EA 피드백을 모두 반영했고, 세 번째이자 마지막 EA를 곧 낸다.
- EA 3 피드백을 받은 뒤 mainline에 통합한다(기본값은 off). 27이 될지 28이 될지는 모르고 "준비되면" 들어간다.

### 지속적인 작업 [28:19]

- 중요 버그 수정. 커뮤니티 PR도 품질이 좋으면 기꺼이 받고, 실제로 많이 통합했다.
- 플랫폼 지원: 컴파일러 업데이트, 새 OS 버전이 나올 때마다 생기는 치명적 버그 수정(macOS·Linux는 새 버전마다 문제가 생기고, Windows는 비교적 호환되지만 10에서 11로 갈 때도 몇 가지가 있었다), deprecated 플랫폼 API 대체(macOS 접근성 구현, Windows Direct3D 12)
- 서드파티 네이티브 라이브러리 업데이트(성능, 버그, 보안)
- 작은 개선들
- RichTextArea(incubator)와 headless toolkit(prototype)은 피드백을 받아 반복한다. RichTextArea는 버그 수정이나 개선 때문에 API를 바꿔야 하는 일이 더는 생기지 않아 API가 안정됐을 때 final로 만든다.

### 가능한 아이디어 [29:22]

- **Linux 네이티브 Wayland 지원**: 커뮤니티 도움이 필요할 가능성이 크다. AWT용 네이티브 Wayland 툴킷을 만드는 Project Wakefield를 지켜보며 그 작업을 활용하려 한다. JetBrains는 이를 켠 자체 JDK를 IntelliJ와 함께 배포하고 있다. 지금도 XWayland를 지원하므로 Wayland 전용 디스플레이 서버에서도 JavaFX는 돌아간다.
- **JavaFX Notebook 프로토타입에서 나온 아이디어**: 자체 노트북을 만들기보다 VS Code 쪽 작업과 통합하는 방향을 보고 있다. 대신 Project Amber의 "paving the on-ramp"처럼 학생과 입문자가 쉽게 시작할 수 있게 하는 "quick start" 유틸리티와 차트 개선을 고려한다. Metal·Direct3D 파이프라인과 RichTextArea 같은 기반 작업이 일단락되었으니 이쪽에 집중하고 싶다고 했다.
- **이미지 읽기/쓰기 API 추가**: 가능성이 낮다. FX와 Swing의 상호 운용이 충분하고, JavaFX 24부터 이미지 읽기는 ImageIO로 fallback한다. ImageIO 플러그인이 있으면 JavaFX에 네이티브 지원이 없는 TIFF 같은 형식도 읽힌다.
- **더 먼 미래**: 데스크톱·플랫폼 통합, 멀티 해상도 이미지 지원, 추가 미디어 기능(자막, Opus·VP9 같은 오디오/비디오 코덱, 다중 오디오 채널, `InputStream` 재생, 미디어 녹화). 앞쪽 미디어 기능 두어 개는 할 수도 있다.

마지막 질문은 청중에게 돌린다. JavaFX에서 무엇을 보고 싶은가.

## Call to Action과 관련 세션 [32:30]

- JDK 26과 JavaFX 26 GA를 오늘 받는다(해피 아워 뒤에라도).
- JDK 27-ea와 JavaFX 27-ea로 EA 빌드를 시험한다.
- `bugreport.java.com`에 버그를 보고한다.
- `openjfx-dev` 메일링 리스트에 참여한다.

함께 추천한 JavaOne 세션은 다음과 같다.

- Brian Goetz, "Evolving the Java Language: An Inside Perspective" [KEY1452], 3월 18일(수) 4:15 pm, Auditorium
- Community Keynote "Java Together…The Power of You" [KEY1334], 3월 19일(목) 8:30 am
- Phil Race, "The JDK Client Desktop: 2026 and Still Swinging" [LRN1441], 3월 19일(목) 2:10 pm, Room 202
- "Ask the Java Architects" [KEY1335], 3월 19일(목) 3:15 pm, Auditorium

참고 링크: `jdk.java.net`(Oracle의 JDK·JavaFX 빌드), `openjfx.io`(커뮤니티 사이트, 문서, 예제), `github.com/openjdk/jfx`(저장소와 `CONTRIBUTING.md`), `openjfx-dev@openjdk.org`(메일링 리스트), `wiki.openjdk.org/display/OpenJFX/Main`(위키), `bugreport.java.com`

## Q&A [33:32]

**Q. JavaFX 차트에 개선이나 새 차트가 있나?**
아직 없다. "가능한 아이디어"에 차트 개선이 들어 있고 살펴보기 시작했지만 구체적인 것은 없다. 부족한 부분이라는 건 알고 있다. 질문자가 차트 확대·축소 같은 상호작용을 원한다고 하자, 새 차트 종류보다 기존 차트와 상호작용하는 방법을 개선하는 쪽으로 검토해 보겠다고 답했다.

**Q. 노트북 항목에서 말한 Amber의 영감이란 구체적으로 무엇인가?** [35:38]
Amber 자체라기보다 "paving the on-ramp" 작업을 말한다. 노트북을 만들며 알게 된 점은 이렇다. 입문자에게 클래스를 먼저 가르치고 싶지 않은데, JavaFX는 클래스는 물론 JavaFX의 특정 서브클래스를 상속해야 하고, 시작하려면 특정 메서드를 불러야 하며, 올바른 스레드에서 작업해야 한다. 이를 쉽게 하는 방법을 찾고 있다. 차트도 강력하지만 2D 선 그래프 하나 띄우는 데 코드가 여러 줄 필요하고, 왜 써야 하는지 모를 클래스들을 다뤄야 한다. 이런 부분을 줄이는 유틸리티를 구상한다.

**Q. 예전에 Oracle이 2026년까지 지원한다고 했는데, 지금이 2026년이다. JavaFX 지원은 계속되나?** [36:40]
그것이 바로 오늘 Java Verified Portfolio로 발표한 내용이다. Donald Smith가 새 지원 정책을 설명하는 블로그도 썼다. JavaFX 21부터는 LTS 릴리스를 JDK의 5년 Premier Support 기간 동안 지원한다(JDK 17은 tip-and-tail을 채택하기 전이라 JavaFX 21로 지원한다). 발표자는 JVP 페이지의 지원 로드맵을 직접 열어 보여 줬다.

| Oracle JDK 버전 | JavaFX 버전 | GA(예정)일 | JavaFX 지원 종료 |
|---|---|---|---|
| 8 (LTS) | 8 | 2026-04-21 | 2028년 3월 |
| 17 (LTS), 21 (LTS) | 21 | 2026-04-21 | 2028년 9월 |
| 25 (LTS) | 25 | 2026-03-17 | 2030년 9월 |
| 26 (non-LTS) | 26 | 2026-03-17 | 2026년 9월 |
| 27 (non-LTS) | 27 (planned) | 2026년 9월 | 2027년 3월 |
| 28 (non-LTS) | 28 (planned) | 2027년 3월 | 2027년 9월 |
| 29 (LTS) | 29 (planned) | 2027년 9월 | 2032년 9월 |

(27 이후 LTS/non-LTS 구분과 날짜는 변경될 수 있다고 표에 적혀 있다.) 28, 29 이후에도 지원이 계속되겠느냐는 질문에는 그럴 생각이 없었다면 이런 발표를 하지 않았을 것이라며 계속된다고 답했다.

![JavaFX Support Roadmap (Oracle Java Verified Portfolio 페이지)](../slides/59_Z3eHldNlHlU/38m50s.jpg)

**Q. 그럼 JavaFX가 다시 JDK에 번들되는가?** [38:48]
JDK 8은 그렇다. 앞서 JavaFX를 JDK 8에서 빼고 고객 요청 시에만 제공하는 빌드로 돌렸는데, 2028년 3월까지 다시 넣는다. JavaFX가 JDK에 포함된 것은 원래 JDK 8 이하(그리고 LTS가 아닌 9, 10)뿐이었다. JDK 11 이후로는 계속 별도 배포다. 언젠가 둘을 함께 묶은 번들을 제공할 수도 있지만, JavaFX는 Extended Support가 아닌 5년 Premier Support 기간만 지원하므로 지원 기간이 더 짧다. 이것이 현재 계획이다.

## 정리

- JavaFX는 JDK와 같은 6개월 train 모델로 나오며, 이제 공식적으로 tip and tail을 따른다. 최신 기능이 필요하면 같은 번호의 JDK와 JavaFX를 짝지어 쓰고, 안정성이 필요하면 LTS(예: JavaFX 25 + JDK 25, 2030년 9월까지 지원)를 쓴다.
- macOS에서는 JavaFX 26의 `-Dprism.order=mtl`로 Metal 파이프라인을 미리 시험할 수 있다. JavaFX 27부터는 Metal이 기본값이다. Windows용 Direct3D 12 파이프라인도 EA로 받아 볼 수 있다.
- 서버나 CI에서 JavaFX를 돌리거나 이미지를 생성해야 한다면 headless toolkit(`-Dglass.platform=Headless -Dprism.order=sw`)을 써 보고 피드백할 만하다. 아직 프로토타입이다.
- `StageStyle.EXTENDED` + `HeaderBar`로 타이틀 바에 컨트롤을 넣을 수 있지만 preview라 버전마다 API가 바뀔 수 있다(25→26에서도 호환되지 않는 변경이 있었다).
- RichTextArea는 기능상 바로 쓸 수 있는 수준이다. `StyleAttributeMap` builder, `appendText`, `applyStyle`(병합 방식)로 간단히 시작할 수 있고, Rich Editor·CodeArea 샘플 코드는 BSD 라이선스로 가져다 쓸 수 있다. 다만 incubator 단계라 API 변경에 대비해야 한다.
- CSS 쪽에서는 media query(다크 모드, 투명도 감소, scene 크기)와 `linear()` easing이 추가되어 웹 CSS에 익숙한 방식으로 테마와 애니메이션을 다룰 수 있다.
