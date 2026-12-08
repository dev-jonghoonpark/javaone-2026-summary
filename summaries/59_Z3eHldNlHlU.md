---
index: 59
id: Z3eHldNlHlU
title: "JavaFX 26 Today"
title_ko: "오늘 출시된 JavaFX 26"
speakers: ["Kevin Rushforth (Oracle)"]
type: talk
category: tools
tags: ["JavaFX 26", "RichTextArea", "Metal", "Direct3D 12", "Headless", "CSS Media Query", "Tip and Tail", "Java Verified Portfolio"]
tldr: "JDK 26과 같은 날 출시된 JavaFX 26의 Metal 렌더링 파이프라인, headless 툴킷, 타이틀 바 컨트롤, CSS 개선, 인큐베이팅 중인 RichTextArea를 소개하고, tip & tail 지원 정책과 JavaFX 27 로드맵을 공유한다."
---

## 한눈에 보기
Oracle의 Kevin Rushforth가 발표 당일 JDK 26과 함께 출시된 JavaFX 26을 중심으로 지난 1년간의 변화를 정리한 세션이다. JavaFX는 JDK와 같은 6개월 주기와 train 모델로 릴리스되며, Java Verified Portfolio 발표와 함께 같은 버전의 JDK와 짝지어 쓰는 tip & tail 모델을 공식 채택했다. JavaFX 25와 26에서는 텍스트 탭 정지 정책, CSS media feature, 사용자 정의 linear easing, macOS Metal 파이프라인, headless window toolkit, 확장 stage와 header bar, RichTextArea 개선 등이 들어갔다. JavaFX 27에서는 Metal이 기본값이 되고, Direct3D 12 파이프라인과 RichTextArea 탭 정지 기능이 개발 중이다.

## 주요 내용
### 릴리스 모델과 Tip & Tail [01:03]
- JavaFX 11에서 JDK와 분리된 뒤 같은 번호로 6개월마다 릴리스한다. 개발 기간과 ramp-down 기간을 거치며, 놓친 기능은 다음 train을 탄다.
- tip(최신 기능 릴리스)을 쓰면 JDK와 JavaFX를 같은 버전으로 맞추고 6개월마다 올린다. Oracle은 각 릴리스에 두 번의 CPU 업데이트를 제공한다. tail(안정성을 원하는 기업)은 공급사의 LTS JDK와 같은 버전의 JavaFX를 함께 쓴다. Oracle과 Gluon이 바이너리를 제공한다.
- preview와 incubator 기능은 JDK와 같은 규칙을 따른다. 명시적으로 opt-in해야 하며, 릴리스 사이에 호환되지 않는 변경이 있을 수 있다.

### JavaFX 25/26의 텍스트와 CSS 개선 [05:16]
- TextFlow에 tab stop policy를 추가했다. 문자 수 기반이 아니라 기하학적 위치로 탭 정지를 정의해 비례 폰트에서도 일정하게 정렬된다.
- caret shape와 range shape 같은 누락된 geometry API와 버그를 보완하고, Text/TextFlow의 레이아웃 스냅샷을 얻는 text layout 객체를 추가했다.
- CSS media feature query: light/dark 모드, reduced transparency 같은 사용자 선호를 조건으로 스타일링할 수 있다. JavaFX 26에서 scene의 width, height, aspect ratio 조건이 추가됐다.
- CSS 애니메이션(JavaFX 24부터)에 26에서 piecewise linear easing 함수를 추가했다. 선분을 충분히 정의하면 바운스 같은 임의의 easing을 근사할 수 있다.

### Metal 파이프라인과 Headless Toolkit [09:26]
- Apple이 OpenGL을 deprecated했고 Intel 지원도 몇 년 안에 끝날 예정이라 대비가 필요하다. JavaFX 26에서 Metal 파이프라인이 추가됐다. 기본은 꺼져 있고 시스템 프로퍼티로 켜거나, OpenGL 로드에 실패하면 fallback한다.
- headless window toolkit(프로토타입)은 커맨드라인 옵션 두 개로 활성화한다. 그래픽 카드 없이 플랫폼 독립적으로 테스트할 수 있고, 서버나 클라우드에서 scene graph나 canvas를 이미지로 렌더링하는 데 쓸 수 있다.

### 타이틀 바 컨트롤: Extended Stage와 HeaderBar [11:31]
- JavaFX 25에서 preview로 도입하고 26에서 개선했다. `StageStyle.EXTENDED`와 `HeaderBar`를 쓰면 앱이 타이틀 바 영역까지 그릴 수 있고, 닫기/최소화/최대화 버튼은 시스템이 OS에 맞는 위치와 모양으로 제공한다.
- 26에서는 호환되지 않는 변경이 있었다. 일부 프로퍼티를 header bar가 아닌 stage의 attached property로 옮겼고, extended stage에서 dialog를 지원한다.
- 데모: macOS에서 시스템 버튼과 같은 줄에 사용자 버튼이 배치되고, 버튼 외 영역은 드래그할 수 있다. 최대화 상태에서도 동작한다.

### RichTextArea (incubator) [13:36]
- 기존 선택지인 TextFlow는 제어가 너무 제한적이고 WebView 기반 HTMLEditor는 무겁고 제한적이라 새로 만들었다. 완성된 에디터가 아니라 빌딩 블록과 BSD 라이선스의 데모 앱을 제공한다.
- 개선 사항: input method editor 지원(호환되지 않는 변경), CSS 스타일링, 누락된 API 보완, 다수의 버그 수정.
- CodeArea 서브클래스는 IDE나 notebook 스타일의 고정폭 코드 표시와 pluggable syntax highlighter를 제공한다.
- API: builder 패턴으로 기본 스타일에서 파생 스타일을 만들고, `appendText`와 `applyStyle`(기존 스타일과 병합)로 조작한다.
- 데모: Microsoft Word에서 복사한 내용을 RTF 형식으로 붙여넣었다. 붙여넣기는 네이티브 형식, RTF, 일반 텍스트 순으로 시도하며 HTML 플러그인도 있다. 이모지와 겹친 스타일, 취소선 토글, 폰트 변경을 시연했다.
- 이미 앱에서 쓸 수 있을 만큼 완성도가 있지만, API 표면이 커서 확정까지 몇 릴리스가 더 걸릴 것이다. 피드백을 요청했다.

### JavaFX 27 로드맵 [22:03]
- 9월 출시 예정이다. 목록 중 일부는 들어가고 모두 들어가지는 않을 것이다.
- Metal이 27 EA에서 이미 기본값이 됐다. 겉보기에는 차이가 없지만 더 빠르고 안정적이다.
- RichTextArea에 tab stop policy를 추가하는 작업은 리뷰 중이다. 이 과정에서 문서 전체 속성(document-wide attribute)이 필요하다는 사실을 발견했다. 기본 탭 정책은 문서 단위, 나머지는 문단 속성이다. EA 데모에서 문단별 탭 정지 추가, 이동, 삭제, 동기화를 보여줬다.
- Direct3D 12 파이프라인: Direct3D 9는 legacy라 Metal, Vulkan, D3D12 같은 저수준 API로 전환한다. sandbox에서 EA 두 번을 거쳤고 세 번째이자 마지막 EA를 준비 중이다. 27 또는 28에 들어갈 예정이다.

### 지속 작업, 향후 아이디어, Q&A [28:19]
- 버그 수정(커뮤니티 PR 환영), OS 신버전 대응, 네이티브 서드파티 라이브러리 업데이트, RichTextArea API가 안정되면 정식화.
- AWT용 native Wayland toolkit인 Project Wakefield를 주시 중이다(JetBrains가 자체 JDK에서 활성화). 현재는 XWayland로 동작한다.
- notebook 프로토타입은 자체 개발 대신 VS Code 등과의 통합을 검토하고, "paving the on-ramp" 방향으로 초보자의 진입 장벽(Application 서브클래스, 스레드 규칙, 차트 설정 코드량)을 낮추는 방안을 찾고 있다.
- 이미지 쓰기 API는 Swing interop으로 충분하다. JavaFX 24부터 이미지 읽기는 ImageIO로 fallback되어 TIFF도 읽힌다. dock 통합, multi-resolution image, media 기능은 먼 미래 아이디어다.
- 차트 개선(줌 등 상호작용)은 검토를 시작했다.
- 지원 정책: Java Verified Portfolio로 JavaFX 21 이후 LTS는 JDK의 5년 Premier Support 기간 동안 지원된다(JavaFX 25는 2030년 9월, 29는 2032년 9월 예정). JDK 8에는 2028년 3월까지 JavaFX를 다시 포함하며, 11 이후로는 계속 별도 배포한다.

## 인상적인 포인트
- Metal을 27 EA에서 기본값으로 바꿨는데 "I had even forgotten it happened because it just looks the same, and that's the point."
- Word에서 복사한 서식 있는 텍스트가 RTF를 통해 RichTextArea 데모에 그대로 붙여넣어지는 시연.
- "Keep simple things simple and make difficult things possible"이라는 RichTextArea API 설계 원칙.
- JavaFX도 tip & tail에 맞춰 LTS별 5년 지원 일정을 공개해, 장기 지원에 대한 오랜 불확실성을 해소했다.

## 실무 적용 포인트
- JavaFX는 항상 같은 버전의 JDK와 짝지어 쓰자(26과 26). 안정성이 필요하면 LTS 조합(21 또는 25)을 선택한다.
- macOS 배포 앱은 JavaFX 26에서 시스템 프로퍼티로 Metal 파이프라인을 미리 시험해 27의 기본값 전환에 대비하자.
- CI나 서버 렌더링에는 headless toolkit 프로토타입을 시험하고, 다크 모드 대응은 CSS media query로 처리하자.
- 리치 텍스트 편집이 필요하면 HTMLEditor 대신 RichTextArea와 데모 앱 코드를 출발점으로 삼되, incubating API라 버전 업 시 변경될 수 있음을 감안하자.
