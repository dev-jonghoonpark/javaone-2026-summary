---
index: 45
id: P2W54sxjqgY
title: "Modernizing Java UIs Without JavaScript: Escape the Multi-Stack Trap"
title_ko: "JavaScript 없이 Java UI 현대화하기: 멀티 스택의 함정에서 벗어나기"
speakers: ["Stephan Wald (BASIS International Ltd.)"]
type: talk
category: tools
tags: ["Webswing", "webforJ", "Swing", "Eclipse RCP", "Legacy Modernization", "Web UI", "Oracle Forms"]
tldr: "Swing·RCP·Oracle Forms 같은 데스크톱 앱을 React로 다시 짜는 대신, Webswing으로 코드 수정 없이 당장 브라우저에 올리고 WebswingConnector로 webforJ 화면을 섞어 가며 순수 Java 웹 UI로 단계적으로 옮기자는 제안이다."
---

## 개요

발표자는 BASIS International의 개발 총괄(Head of Development)이자 webforJ를 만든 Stephan Wald다. BASIS는 40년 가까이 된 회사로, 여러 규모의 고객사가 기술을 고르고 평가하는 일을 컨설팅해 왔다. 발표 직전 청중에게 물어보니 Swing과 Eclipse RCP를 쓰는 사람이 꽤 있었고, Oracle Forms는 없었으며, JSF를 쓴다는 사람도 있었다.

문제의식은 이렇다. 경영진은 데스크톱 앱을 브라우저에서 쓰게 해 달라고 하는데, 업계의 통념은 "비즈니스 로직을 REST로 노출하고 UI를 React/Angular로 다시 짜라"다. 이렇게 하면 Java 팀과 JavaScript 팀, 두 개의 빌드·배포 파이프라인이 생기는 "multi-stack tax"를 계속 내야 하고, 수십만~수백만 라인짜리 앱을 전면 재작성하는 프로젝트는 자주 실패한다. Wald는 이 대신 "Do It All in Java"를 제안한다. Webswing으로 기존 앱을 오늘 바로 브라우저에 올리고, webforJ로 새 화면을 순수 Java로 만들어 가는 방식이다.

발표는 문제 정의(레거시는 고장 난 게 아니다, 재작성이 기본값이면 안 되는 이유, multi-stack tax, 다른 선택지의 한계) → Webswing 동작 원리와 데모 → 4단계 현대화 프레임워크와 WebswingConnector 하이브리드 데모 → webforJ 소개 → 마이그레이션 스펙트럼과 세 가지 시나리오 → 네덜란드 ERP 벤더 Prodin 사례 → 월요일 아침 액션 플랜과 라이브 코딩 → Q&A 순으로 진행된다. 결론은 "Webswing이 오늘 브라우저로 데려가고, webforJ가 앞으로 갈 곳으로 데려간다"는 한 문장으로 정리된다.

## 리더십은 웹을 원한다 [00:55]

첫 슬라이드는 CTO가 엔지니어링 팀에 보낸 가상의 메일이다. "데스크톱 앱을 브라우저에서 쓸 수 있어야 한다. 경쟁사는 이미 다 그렇게 한다. 마감은 어제." 그리고 추신으로 "예산은 그대로, 인원도 그대로."

Wald는 이 요구가 단지 유행 때문이 아니라고 설명한다. 브라우저가 오늘날 표준 UI이기도 하지만, 인프라 비용도 크게 줄일 수 있다. Swing이나 JavaFX 앱을 돌리려면 클라이언트에 Java 런타임이 있어야 하고, 많은 회사가 이를 위해 Citrix, RDP, Windows 서버 같은 인프라를 운영한다. 라이선스 비용뿐 아니라 관리·운영 부담도 쌓인다.

통념적인 해법은 슬라이드 "The Conventional Wisdom"에 세 단계로 정리돼 있다.

1. React 프론트엔드 + REST API: UI를 JavaScript로 다시 작성한다.
2. JavaScript 개발자 채용: 팀이 둘로 쪼개진다.
3. 18개월 이상의 통합 작업: 새로운 것을 하나라도 내보내기 전에 걸리는 시간이다.

Swing 같은 전형적인 GUI 앱에는 필요한 기능 전부에 대한 REST 엔드포인트가 없다. 그래서 로직을 감싸거나 다시 쓰는 작업이 먼저 필요하고, 그 위에 UI를 JavaScript로 새로 짜야 한다. 시간과 비용이 많이 들고 위험도 크다. 이에 대한 대안으로 "There's another way. Do It All in Java."라는 슬라이드와 함께 두 제품을 소개한다. Webswing은 기존 앱을 오늘 브라우저에서 돌리고, webforJ는 새 화면을 순수 Java로 만든다. Webswing은 유럽의 별도 회사 제품이며, 현장에 Webswing 측 담당자 Andrej가 와 있다고 소개했다.

## 레거시는 고장 난 것이 아니다 [03:45]

Wald는 먼저 레거시를 변호한다. 10~15년 전에 작성된 코드라도 관심사 분리, 백엔드 로직과 UI 로직의 분리, 대학에서 가르치는 MVC 같은 원칙을 지켜 만들었다면 견고하다. 다만 이런 구조가 REST 백엔드에 그대로 옮겨지지는 않는다. REST는 다른 지점에서 추상화를 요구하기 때문에, 사업을 실제로 돌리고 있는 튼튼한 로직을 React 같은 프레임워크가 쓸 수 있게 하려면 큰 부분을 다시 써야 한다.

슬라이드는 "보이는 문제"와 "진짜 자산"을 나눠 보여 준다.

- 보이는 문제: 낡은 UI, 데스크톱에서만 접근 가능
- 진짜 자산: 20년간 검증된 비즈니스 로직(조직의 지식, 도메인 규칙, 워크플로)
- 비즈니스 로직은 잘 돌아간다. 수십 년간 테스트됐고 조직의 지식을 담고 있다.
- 문제는 코드가 아니라 전달 방식이다. 사용자가 앱을 싫어하는 건 Java라서가 아니라 접근하기 불편해서다.

다루는 레거시 범위는 다음과 같다.

| 기술 | 특징 |
|---|---|
| Swing | 가장 흔한 경우. 전 세계 프로덕션에서 수백만 라인이 돌아간다 |
| JavaFX / SWT | 더 현대적인 데스크톱이지만 웹 접근 문제는 같다 |
| Oracle Forms | EOL 압박이 실제로 있고 경영진의 긴급함도 실제로 있다 |
| Eclipse RCP | 지원되지만 OSGi가 UI 쪽에서 클래스 로더를 많이 다루기 때문에 복잡도가 올라간다. 통합 시간을 더 잡아야 한다 |

## "그냥 다시 짜자"가 기본값이면 안 되는 이유 [05:30]

슬라이드는 네 가지 숫자와 키워드로 전면 재작성의 위험을 정리한다.

| 항목 | 의미 |
|---|---|
| 500K~2M | 평균적인 Java 데스크톱 앱의 코드 라인 수 |
| Year 3 of 2 | 2년짜리 계획이 3년째. 전면 재작성은 흔히 실패하거나 멈추거나 일정을 넘긴다 |
| Brain drain | 도메인을 이해하는 사람들을 잃는다 |
| 0 new features | 기능 동등성(feature parity)만 맞추는 데 몇 년이 걸린다 |

Wald는 여기에 "version two problem"을 덧붙인다. 다시 짜는 김에 예전에 없던 기능도 다 넣자고 하면서 범위가 계속 늘어나고, 프로젝트는 끝나지 않는다. 또 원래 코드를 쓴 사람들은 이미 회사를 떠났거나 시간이 지나며 떠나기 때문에, 로직에 녹아 있는 조직의 지식을 놓치게 된다. 수년에 걸쳐 만든 것을 다시 만드는 데는 다시 오랜 시간이 걸리고, 그동안 두 시스템을 함께 유지해야 한다. 이는 제품을 팔아야 하는 ISV뿐 아니라 자체 대형 애플리케이션을 가진 기업에도 똑같이 부담이다.

## Multi-Stack Tax [06:45]

![Java 팀과 JavaScript 팀이 각자의 빌드·배포 파이프라인을 갖고 그 사이에 비용이 발생하는 multi-stack tax](../slides/45_P2W54sxjqgY/06m45s.jpg)

Java 팀은 빌드 시스템 A, 배포 파이프라인 A, 비즈니스 로직과 API를 맡고, JavaScript 팀은 빌드 시스템 B, 배포 파이프라인 B, React 프론트엔드와 상태 관리를 맡는다. 그 사이에서 비용이 계속 발생한다.

- 모든 기능을 REST 경계를 사이에 두고 협상해야 한다.
- 모든 버그가 서로 손가락질하는 일이 된다. 백엔드 팀은 프론트엔드가 문제라고 하고, 프론트엔드 팀은 백엔드가 문제라고 한다.
- 시니어 JS 개발자가 떠나면, Java 팀이 유지보수할 수 없는 React 코드베이스가 남는다.

디버깅 경험도 다르다. Swing에서는 IDE에서 브레이크포인트를 걸어 프로그램을 멈추고 들여다보면 되지만, REST 백엔드 + JS 프론트엔드 구조에서는 UI의 오동작 원인을 찾기가 훨씬 어렵다. Wald는 스파게티 코드를 권하는 것이 아니라고 분명히 한다. UI 코드와 백엔드 코드를 분리하는 원칙은 그대로 지키되, 둘 다 Java로, 하나의 코드베이스에서 하자는 것이다.

## 다른 선택지는 어땠나 [08:10]

네덜란드의 한 대형 ERP 벤더(뒤에 나오는 Prodin)와 진행한 컨설팅 경험을 바탕으로 다른 선택지를 비교한다.

| 선택지 | 강점 | 한계 |
|---|---|---|
| Low Code (OutSystems 등) | 빠른 시작 | 전면 재작성 필요, 유연성 상한이 낮음 |
| React + Java 백엔드 | 현대적인 UX | multi-stack tax, JS 전문성 필요 |
| GWT | Java→JS 컴파일 | 사실상 버려진 생태계 |

Low-code는 처음엔 빠르지만 플랫폼이 제공하는 범위를 벗어나는 순간 막힌다. 대부분 강한 의견을 가진(opinionated) 플랫폼이라 마지막 구간을 끝내려면 플랫폼과 싸워야 하고, ISV 입장에서는 플랫폼 자체의 비용이 인프라 비용에 크게 얹힌다. React + Java 백엔드는 UX는 좋지만 두 코드베이스, 두 팀, 두 지식 체계를 유지해야 해서 시간이 갈수록 유지보수 비용이 커진다. GWT는 Java로 UI를 개발하게 해 준 초기 플랫폼 중 하나였지만 컴파일 시간이 길었고 지금은 사실상 방치돼 2026년에 새 프로젝트를 시작할 대상은 아니다. 슬라이드의 결론은 "모든 선택지가 재작성하거나 두 번째 스택을 받아들이거나 둘 중 하나를 강요한다"이다.

그래서 "고를 필요가 없다면?"이라는 질문으로 넘어간다 [10:25]. Webswing은 "Running Today"로 기존 앱을 바꾸지 않고 브라우저에서 돌리고, webforJ는 "Built for Tomorrow"로 새 화면을 순수 Java로 점진적으로 만든다. 그 사이가 마이그레이션 경로다. "레거시냐 현대냐"는 잘못된 이분법이고 답은 둘 다라는 것이다. Spring이나 Spring Boot를 이미 백엔드에 쓰고 있다면 webforJ와 더 잘 맞는다고 덧붙였다.

## Webswing: 기존 앱을 그대로 브라우저로 [11:15]

![Swing, JavaFX, Eclipse SWT, NetBeans, Applet, Oracle Forms 앱을 Webswing이 주요 브라우저로 전달하는 구조](../slides/45_P2W54sxjqgY/11m15s.jpg)

Webswing은 Swing, JavaFX, Eclipse(SWT), NetBeans 플랫폼, 애플릿, Oracle Forms 앱을 브라우저에서 실행한다. 주요 브라우저(Chrome, Edge, Firefox, Opera, Safari)를 모두 지원한다. Webswing을 설치하고 커맨드라인 설정만 해 주면 앱이 브라우저에서 돈다.

동작 원리는 두 장의 "How It Works" 슬라이드로 설명된다.

- Swing API는 설계상 크로스 플랫폼이라, 플랫폼 의존 기능과의 상호작용은 모두 잘 정의된 최소한의 인터페이스인 `java.awt.Toolkit`을 통해 이뤄진다.
- Java는 Windows, X11, Mac용 플랫폼별 구현을 함께 제공한다. 일반 데스크톱에서는 `Your Swing App → Swing Framework → AWT Framework → java.awt.Toolkit → sun.awt.window.WToolkit(Windows JRE)` 순서로 내려가 OS 화면에 그려진다.
- Webswing은 "Web"이라는 새 플랫폼 구현을 정의한다. 웹 브라우저를 가상 데스크톱으로 만들고, 플랫폼 의존 동작을 가능한 한 브라우저 동작으로 번역한다.
- 화면은 브라우저의 HTML Canvas에 그리고, 키보드·마우스 이벤트는 JavaScript에서 잡아 Swing 입력 이벤트로 만든다.

![서버 측에서 org.webswing.toolkit.WebToolkit이 java.awt.Toolkit을 대체하고 Webswing 서버를 거쳐 클라이언트 브라우저에 그려지는 구조](../slides/45_P2W54sxjqgY/12m20s.jpg)

서버 쪽 스택은 `Your Swing App → Swing Framework → AWT Framework → java.awt.Toolkit → Webswing toolkit(org.webswing.toolkit.WebToolkit) → JVM`이고, 이것이 Webswing 서버(별도 JVM)와 통신하며, 서버가 다시 클라이언트 브라우저와 통신한다. Wald는 이를 "Java용 RDP"라고 비유했다. 렌더링은 서버의 Java 쪽에서 일어나고, 버튼이나 입력 필드를 그리라는 렌더링 정보만 클라이언트로 전송된다. Webswing 서버에는 기본으로 Jetty가 번들돼 있다.

### Webswing 데모 [12:45]

다운로드 페이지에서 받은 Webswing 데모 배포판으로 시연했다.

1. Admin Console(`localhost:8080/admin`)의 Overview에서 서버 상태를 확인한다. 세션 풀 1, 활성 사용자 1, 앱 5/5 실행 중이다.
2. Applications 탭에는 Webswing Demo, Webswing Demo Applet, Webswing Modernisation, NetBeans Platform, Eclipse RCP 같은 데모가 등록돼 있다.
3. "Webswing Demo"의 App Config를 열면 General(Home Folder, Theme, Fonts, DirectDraw Rendering, Debug Mode, Test Mode), Java(Working Directory, JRE Executable), Launcher Configuration, Session, Logging, Features 항목이 있다. 핵심은 Java 섹션의 classpath(UI 레이어 실행에 필요한 jar)와 JVM 인자다. 이 데모에서는 JVM 인자가 필요 없었다.
4. 링크를 누르면 `localhost:8080/webswing-demo`에서 Swing 데모 앱이 브라우저 안에 뜬다. Fonts, Picture DnD(이미지 드래그 앤 드롭), Clipboard, Windows 같은 기능 데모를 차례로 눌러 보였다. 애니메이션되는 Duke도 매끄럽게 움직였다. 로컬이라 빠르긴 하지만 원격 배포에서도 Citrix와 비슷한 수준이라고 했다.
5. Mac에서 돌렸는데 Look and Feel은 브라우저 스타일로 바뀌지 않는다. Swing 앱의 모양과 반응성(또는 비반응성)이 그대로 유지된다.
6. 이어 `localhost:8080/rcpmin/`으로 Eclipse RCP 데모를 띄웠다. 잠시 로딩 후 City/Street/House 트리 뷰가 뜨고, 항목을 선택하면 오른쪽 에디터 탭이 열린다. 역시 설정만으로 브라우저에서 실행됐다.

브라우저로 옮기면 데스크톱과 다른 점이 생긴다. 파일 열기와 저장은 브라우저 업로드와 다운로드가 돼야 한다. Webswing은 이런 차이를 기본값으로 처리하고, 필요하면 동작을 조정할 수 있는 잘 문서화된 API도 제공한다. 세션 처리와 로그인 통합도 지원한다.

## 4단계 현대화 프레임워크 [15:15]

![Web-Enable, Extend, Facelift, Rebuild의 4단계 현대화 프레임워크](../slides/45_P2W54sxjqgY/15m15s.jpg)

| 단계 | 내용 |
|---|---|
| 1. Web-Enable | URL 내비게이션, 세션 처리, 로그인 통합 |
| 2. Extend | Swing 옆에 웹 네이티브 컴포넌트를 임베드 |
| 3. Facelift | 최소한의 변경으로 현대적인 스타일링과 테마 적용 |
| 4. Rebuild | 각자의 속도로 화면을 완전한 웹 UI로 전환 |

슬라이드 하단 문구는 "4단계까지 갈 필요는 없다. 각 단계가 실제 가치를 준다"이다. 1단계는 Webswing을 내려받아 앱을 설정하고 다음 날 배포하면 되는 "하룻밤 단계"다. 그다음부터는 기존 Swing/RCP 앱에 새 모듈을 붙이거나 기존 모듈을 교체하는데, 새로 만드는 것은 처음부터 반응형 UI를 주는 새 스택으로 만든다. 시간이 지나면 앱 전체가 자연스럽게 페이스리프트된다.

Webswing의 장단점은 "Honest Trade-off" 슬라이드로 정리됐다 [16:45].

- 코드 수정 없이 몇 달이 아니라 며칠 만에 웹 접근
- 중앙 집중 배포: JVM 하나로 모든 사용자 처리
- 보안과 Java 버전 관리가 서버 수준에서 이뤄짐
- 주의: 브라우저 안의 Swing 앱은 여전히 Swing 앱처럼 보인다

## WebswingConnector로 하이브리드 만들기 [17:15]

마지막 단점을 메우기 위해 Webswing과 webforJ가 서로 연동되는 구조를 만들었다. 예를 들어 Swing 앱에 고객 검색 버튼이 있고, 검색 화면을 AI를 붙이는 식으로 현대화하고 싶다고 하자. Swing 앱에서 webforJ로 새로 만든 브라우저 화면을 호출하고, 사용자가 새 화면에서 작업을 마치면 결과를 Swing(또는 RCP) 앱으로 돌려줄 수 있다. 반대 방향도 된다. 새 화면에서 시작해서 필요할 때 레거시 Swing 창을 임베드하거나 열 수 있다.

슬라이드 제목은 "Bridge to the future — the entire integration in 8 lines"이다.

```java
@Route
public class SwingAppView extends Composite<Div> {
  private WebswingConnector connector;

  public SwingAppView() {
    connector = new WebswingConnector(
        "http://localhost:8080/myapp/");
    connector.setSize("100%", "600px");
    getBoundComponent().add(connector);
  }
}
```

- webforJ 컴포넌트로 v25.10부터 제공된다.
- Webswing에 호스팅된 앱을 webforJ 앱 안에 직접 임베드한다.
- webforJ와 Swing 사이의 양방향 메시징을 지원한다.
- "현대적인 셸 + 레거시 코어 = 하나의 매끄러운 앱"
- 문서: `docs.webforj.com/docs/integrations/webswing/overview`

생성자에 Swing 앱이 배포된 URL을 넘기면, 새 UI 안에 Swing 앱이 그려지는 작은 캔버스가 생긴다.

### 하이브리드 데모 [18:50]

![webswing.webforj.com 하이브리드 데모: 노벨상 수상자 목록과 Edit record 폼, 저장 후 성공 알림](../slides/45_P2W54sxjqgY/19m20s.jpg)

`webswing.webforj.com`에서 누구나 직접 해 볼 수 있는 데모를 보여 줬다. 왼쪽은 데모용으로 단순하게 만든 Swing JPanel로, 노벨상 수상자 목록(ID, Name, Category, Award Year, Country)을 보여 준다. 레코드를 선택하면 오른쪽 "Edit record" 폼이 채워지고, 폼에서 Award year 같은 값을 바꿔 Save를 누르면 "Record has been updated successfully" 알림이 뜨면서 변경이 Swing 쪽 목록에 반영된다.

Wald가 강조한 차별점은 클래스 로더 공유다. Webswing 사이트에도 React나 Angular와의 연동 예제가 있지만, webforJ와는 같은 웹 서버에서 앱을 서빙할 수 있다. 그러면 클래스 로더를 공유할 수 있고, 클래스뿐 아니라 객체 인스턴스까지 공유할 수 있다. 구 화면과 신 화면 사이의 상태 관리에 큰 장점이다. 아키텍처 설계와 계획이 조금 필요하지만, 대형 애플리케이션이라면 세션 컨텍스트나 사용자 정보 같은 것을 공유하는 데 유용하다.

## webforJ: 순수 Java 웹 UI 프레임워크 [20:35]

슬라이드의 부제는 "Java. All the way down."이다.

- Java로, Java 개발자를 위해 작성된 현대적인 웹 UI 프레임워크
- 컴포넌트 기반: Button, TextField, Grid, Dialog 모두 Java 객체
- DWC(Dynamic Web Client) 위에 구축. 프로덕션급이고 테마 적용 가능
- 오픈소스, Apache 2.0, BASIS International이 지원
- Spring Boot 통합: 기존 백엔드에 바로 넣을 수 있음
- Kotlin DSL 지원, AI 도구 및 MCP 통합

Wald는 개발 감각을 Swing, 어쩌면 Visual Basic과 비슷하다고 표현했다. 폼을 만들고 버튼을 올리고 이벤트를 등록하면 나머지는 프레임워크가 처리한다. DWC는 BASIS가 webforJ뿐 아니라 다른 제품군을 위해서도 만든 HTML5 컴포넌트 세트로, 사내 Swing 앱에 필요한 컴포넌트를 모두 다룬다.

### 이미 아는 API [21:55]

Swing과 webforJ 코드를 나란히 놓으면 이렇다.

```java
// Swing — what you know:
JButton btn = new JButton("Click me");
btn.addActionListener(e ->
    JOptionPane.showMessageDialog(
        null, "Hello!"));
```

```java
// webforJ — what you write instead:
Button btn = new Button("Click me");
btn.onClick(e ->
    showMessageDialog("Hello!"));
```

이름은 Swing과 똑같이 짓지 않았지만 거의 일대일로 옮길 수 있고 사고방식도 같다.

- 같은 멘탈 모델, 브라우저는 프레임워크가 처리
- 레이아웃: FlexLayout, ResponsiveLayout. CSS를 손으로 쓰지 않아도 된다
- 검증이 포함된 데이터 바인딩: bean을 폼에 바인딩
- 라우팅과 내비게이션: 딥링크 가능한 뷰, 브라우저 히스토리

CSS를 쓰지 않아도 되게 하는 것이 목표지만 원하면 CSS나 JavaScript를 주입할 수 있어 브라우저에 대한 완전한 제어권도 갖는다.

### 카운터 예제와 동작 방식 [23:10]

"Do It All in Java." 슬라이드는 간단한 카운터 앱의 전체 코드와 실행 화면을 함께 보여 준다.

```java
@AppTitle("Simple Counter")
public final class Application extends App {

  private int count = 0;
  Paragraph text = new Paragraph("Count: 0");
  Button button = new Button("Counter");

  @Override
  public void run() throws WebforjException {

    Frame mainFrame = new Frame();
    mainFrame.add(text, button);

    button.onClick(e -> {
      count++;
      text.setText("Count: " + count);
    });
  }
}
```

슬라이드 문구는 "HTML 없음, CSS 없음, JavaScript 없음. 돌아가는 웹 앱"이고, 반응형 레이아웃, 라우팅·딥링크, 데이터 바인딩·검증, Spring Boot 통합, AI 도구·MCP, 무배포(zero deployment)가 함께 나열돼 있다.

`run()` 메서드가 화면 골격을 만든다. Frame을 만들고 텍스트와 버튼을 올린 뒤 클릭 리스너에서 변수를 올리고 UI를 갱신한다. 동작 흐름은 다음과 같다.

1. 기본적으로 WAR 파일로 빌드해 Jetty나 Tomcat에 넣는다.
2. 사용자가 URL에 접속하면 프레임워크가 브라우저에 앱 골격을 만든다. 얇은 JavaScript 클라이언트가 버튼과 텍스트를 렌더링한다.
3. 사용자가 버튼을 누르면 이벤트가 서버로 가고, 서버의 Java 코드에 있는 이벤트 리스너가 실행된다.

예제에서는 `count++`라는 단순한 모델이지만 실제로는 Spring 서비스나 POJO를 호출하게 된다. 평범한 Java 프로그램이라 무엇이든 import할 수 있다. 가장 큰 장점은 디버깅이다. 관심 있는 지점에 브레이크포인트를 걸고 브라우저에서 앱을 실행하면, 그 지점에 도달했을 때 IDE가 멈추고 변수를 살펴볼 수 있다. React/Angular 앱을 서빙하는 REST 백엔드에서는 이렇게 하기 어렵다.

### webforJ의 장단점 [25:30]

- 현대적인 반응형 웹 UI로, 웹 앱처럼 보이고 동작한다
- 완전한 Java 스택: 팀 분리도, JS 채용도 없다
- 점진적 도입: 한 번에 한 화면씩 옮긴다
- Spring, Kotlin, AI 도구 통합
- 주의: UI 레이어를 다시 작성하는 것은 맞다. 다만 이벤트 모델이 가깝다
- 주의: 반응형이기 때문에 레이아웃 모델이 다르다(FlexLayout vs BorderLayout). 학습 곡선은 짧다

UI 레이어를 다시 만드는 작업은 AI의 도움을 받을 수 있는 마이그레이션이다. 다음 버전에서는 Swing의 제한된 레이아웃 대신 드로어, 접히는 패널, 아코디언 같은 웹다운 UI를 원하게 될 테니 새 UI에서는 더 과감하게 만들게 된다. 경험상 Swing을 해 본 Java 개발자는 webforJ를 빠르게 익힌다.

## 마이그레이션 스펙트럼과 세 가지 시나리오 [26:35]

![Day 1의 Webswing(무변경)에서 Hybrid(Connector)를 거쳐 Pure webforJ로 가는 마이그레이션 스펙트럼](../slides/45_P2W54sxjqgY/26m35s.jpg)

- Webswing(무변경): 레거시 앱이 오늘 브라우저에서 돈다. 코드 변경 0
- Hybrid(Connector): 현대적인 webforJ 셸이 레거시 코어를 감싼다. 양쪽의 장점
- Pure webforJ: 완전히 현대적인 웹 UI, 점진적 재구축, 전부 Java

모두가 끝까지 갈 필요는 없다. 매일 많은 사용자가 쓰는 화면만 새로 만들고, 덜 중요한 부차적 화면은 계속 Webswing에 남겨 둘 수도 있다. Wald는 Webswing을 "기존 코드에 두 번째 삶을 주는 좋은 운반체"라고 표현했다.

![Buy Time, Incremental, Greenfield 세 가지 시나리오와 도구·기간·트레이드오프](../slides/45_P2W54sxjqgY/27m15s.jpg)

| 시나리오 | 목표 | 도구 | 기간 | 트레이드오프 |
|---|---|---|---|---|
| A. "Buy Time" | 최대한 빨리 브라우저 접근 | Webswing만 | 며칠~몇 주 | 낡은 UI가 남는다 |
| B. "Incremental" | 현대적인 셸 + 레거시 코어 | webforJ + Connector | 몇 달 | 두 시스템이 병행된다 |
| C. "Greenfield" | 새 모듈은 webforJ로 | webforJ(레거시는 Webswing) | 지속적 | 완전한 마이그레이션 각오 필요 |

슬라이드 하단 인용은 "대부분의 고객은 A로 시작해서 B가 필요하다는 걸 깨닫고, 일부는 C에 도달한다. 점프할 필요는 없다. 걸어가면 된다."이다. A의 기간을 슬라이드에 "몇 주"라고 쓴 건 법정에서 책임지기 싫어서 보수적으로 잡은 것이고 실제로는 데모처럼 쉽다고 농담했다. B에서 첫 신규 화면 같은 빠른 성과를 내려면 몇 달이 걸리고, 프레임워크를 익혀 새 화면을 만들기 시작할 챔피언 역할의 사람이 필요하다. 스택이 자리 잡고 나면 새 그린필드 모듈은 처음부터 새 스택으로 시작하면 된다.

## 사례: Prodin [28:15]

Prodin Business Solutions(Prodin BV)는 네덜란드의 ERP 공급사로, 1985년에 다른 이름으로 설립됐다(슬라이드에 따라 "40 Years"와 "45 Years"로 표기). 현장 서비스(field service)와 제조, 일부 도매용 ERP를 만든다.

- 2000년대 초 비 Java 생태계에서 Java Swing 기반 ERP로 옮겨 왔다. 수십 년치 비즈니스 로직이 Java로 옮겨졌고, 그 이전의 일부 오래된 코드와 특수한 기술도 물려받았다.
- Low-code를 평가했지만 전면 재작성이 필요했고 제약이 많았다. ERP 벤더로서 UI의 모양과 동작을 더 통제하고 싶었고, 특히 제조 쪽에서는 UI 유연성 요구가 있었다.
- Angular/React를 평가했지만 곧 multi-stack 복잡도에 부딪혔다. 공동 소유주 Patrick Aries는 직원들이 세부 사항, 책임 소재, 어느 로직을 어디에 둘지를 두고 논쟁하는 모습을 보고 장기 전략으로는 유지할 수 없다고 판단했다.
- 결국 webforJ를 선택했다. 통합된 Java 스택을 유지하고 기존 로직을 재사용하기 위해서다.

슬라이드 인용: "핵심 Java 비즈니스 로직을 재사용하면서 webforJ로 프론트엔드를 현대화할 수 있었던 것이 게임 체인저였다." (Patrick Aries, 공동 소유주)

기존 Swing UI는 아이콘 등으로 현대화를 시도했지만 결과는 그저 그랬다. 왼쪽에 메뉴가 있고 MDI 클라이언트 창을 띄우는 MDI 구조다. webforJ 버전도 비슷한 구조를 택해 왼쪽 메뉴를 다시 구현했는데, 모든 권한을 가진 사용자 기준으로 메뉴 항목이 500개가 넘는다. 화면을 하나씩 다시 만들면서 일부 화면은 브라우저의 장점을 살리도록 재설계했다. 예전의 비워크플로 중심 구현 대신 워크플로와 대시보드 중심으로 바꿨다.

![webforJ로 다시 만든 Prodin ERP 화면: 왼쪽 내비게이션과 고객 대시보드 차트](../slides/45_P2W54sxjqgY/30m40s.jpg)

새 화면에서는 고객(Relation) 상세에서 매출 KPI 카드(130K€, 94K€, 65K€ 등), 차트, 납품 이력 표를 한 대시보드로 보여 준다. 아직 100% 끝난 것은 아니다. 일부 제조 현장에서는 여전히 이전 Java UI를 쓰고 있고, 사업이 허용하는 속도에 맞춰 진행하는데 그것이 Prodin에게 맞는 방식이었다.

![Prodin의 결과: 4개월, 개발자 6명, JavaScript 0줄](../slides/45_P2W54sxjqgY/31m35s.jpg)

| 지표 | 값 | 설명 |
|---|---|---|
| 4 months | 4개월 | 첫 웹 기반 모듈 출시까지 |
| 6 developers | 6명 | 주니어 + 미드레벨 Java 팀 |
| 0 JavaScript | 0줄 | 작성한 JavaScript 코드 |

- 20년 넘은 Java 코드베이스를 재사용했다.
- 주니어 개발자도 첫날부터 생산적이었다.
- 무배포 아키텍처로, 이제 SaaS로 확장 중이다.

이 결과가 단일 Java 스택 선택을 다시 확인해 줬다고 한다. Wald는 webforJ만 그런 것은 아니라며, 핵심은 수년에 걸쳐 복잡도와 노력을 줄여 주는 스택을 고르는 것이라고 했다.

### 매년 새 프레임워크를 허락하던 CTO [31:55]

친구가 된 어떤 CTO는 엔지니어들이 떠날까 봐 매년 새 기술이나 프레임워크 하나를 도입하게 허락한다고 했다. 젊은 개발자는 새것을 배우고 싶어 하니까. Wald가 "10년 뒤 기술이 10개 더 늘어 있고 그걸 도입한 사람들은 다 떠났을 텐데 그건 누가 유지하나?"라고 묻자 그 CTO는 답하지 못했다. Wald는 집에서도 무언가를 살 때 "이걸 내 삶에 들일 건가, 평생 돌봐야 하는 반려동물이 되는 건 아닌가"를 두 번 생각한다며, 프레임워크도 같다고 했다. 특히 UI에서, 그리고 대규모 프로젝트에서 늘 다음 새것을 좇지 말고 유지보수성을 생각하라는 것이다.

## 월요일 아침 액션 플랜 [33:35]

1. 가장 시급한 레거시 앱을 고른다.
2. Webswing을 로컬에서 돌려 본다. 몇 주가 아니라 몇 시간이면 된다.
3. startforJ를 써 본다. 2분 안에 webforJ 앱이 나온다. `docs.webforj.com`의 Getting Started 가이드로 hello world를 만든다.
4. WebswingConnector 튜토리얼을 읽고 둘을 연결해 본다.
5. Andrej(Webswing)와 BASIS 팀에 문의한다.

마무리 문구는 "Java 전문성은 부채가 아니라 자산이다. 현대화가 잘 돌아가는 것을 버리라는 뜻은 아니다. Webswing은 오늘 브라우저로 데려가고, webforJ는 앞으로 갈 곳으로 데려간다."이다.

## 라이브 코딩: webforJ 프로젝트 만들기 [34:40]

슬라이드를 마친 뒤 IntelliJ IDEA에서 직접 프로젝트를 만들었다.

1. New Project → Maven Archetype을 고르고, 이름은 "Session"으로 정했다.
2. Catalog를 Maven Central로 바꾸고 webforJ를 검색해 side menu 샘플 아키타입을 골랐다. 패키지명과 앱 이름은 기본값 그대로 두고 Create를 눌렀다.
3. 그동안 Webswing 서버를 멈췄다. 둘 다 기본 포트가 8080이라서다("8080을 다 쓰는 거 짜증 나지 않나요?").
4. 생성된 `pom.xml`에는 `packaging`이 `war`, `webforj.version`이 25.11, Java 21, Jetty 12.1.x 플러그인 설정이 들어 있다. `src/main/java` 아래에는 `Application` 클래스(스텁)와 `views` 패키지(InboxView, OutboxView, ArchivedView, FavoritesView, SpamView, TrashView, MainLayout)가 생겼다. 각 뷰는 슬라이드에서 본 것과 같은 스타일이다. 예를 들어 `InboxView`는 `@Route(value = "/", outlet = MainLayout.class)`, `@FrameTitle("Inbox")`가 붙은 `Composite<FlexLayout>`이다.
5. Spring이나 Spring Boot 의존성이 없는 순수 Java 버전이므로, Maven에 번들된 Jetty 플러그인으로 `jetty:run`을 실행하고 브라우저에서 `localhost:8080`에 접속하자 사이드 메뉴 앱이 떴다.

여기서부터 뷰를 바꾸고 DB를 연결하거나 Spring에 붙여 화면을 채우면 된다. Webswing을 설치한 월요일 오후에 바로 해 볼 수 있다는 것이 Wald의 말이다. 마지막으로 4단계 현대화 프레임워크 슬라이드(Web-Enable → Extend → Facelift → Rebuild)로 돌아가 발표를 정리했다.

## Q&A [36:55]

**질문: (잘 들리지 않았지만) 개발 시간 측면에서 얼마나 효율적인가?**
시장의 다른 것들과 비슷한 수준이라고 먼저 답했다. 다만 Devoxx London에서 같은 프로젝트를 Spring 백엔드 + React 프론트엔드로 만든 것과 webforJ로 만든 것을 비교하는 발표를 했는데, 가장 큰 차이는 코드 라인 수 감소였고 그에 따라 엔지니어의 구현 시간도 줄었다. 대략 구현 시간을 절반으로 줄였다는 수치였고, 그 발표는 YouTube에 있다.

**질문: Thymeleaf와 비교하면?**
직접 비교해 보지는 않았다. Thymeleaf도 템플릿 엔진에서 출발해 비슷한 방향을 가진다는 건 알지만 그 제품과 직접 비교한 적은 없다.

## 정리

- 레거시 데스크톱 앱의 문제는 대개 코드가 아니라 전달 방식이다. 수십 년간 검증된 비즈니스 로직을 버리는 전면 재작성은 "Year 3 of 2", 인력 이탈, 기능 동등성 함정 때문에 기본값이 돼서는 안 된다.
- React + REST로 가는 길은 빌드·배포·팀이 둘로 갈라지는 multi-stack tax를 영구적으로 남긴다. 기술 선택은 10년 뒤 누가 유지보수할지를 기준으로 따져야 한다.
- Webswing은 `java.awt.Toolkit` 자리에 웹용 Toolkit을 끼워 넣어 Swing·JavaFX·SWT·Oracle Forms 앱을 코드 수정 없이 브라우저 캔버스에 그린다. 빠르지만 Swing 앱은 여전히 Swing처럼 보인다는 한계가 있다.
- WebswingConnector(webforJ v25.10+)로 새 webforJ 셸 안에 레거시 앱을 임베드하고 양방향 메시지를 주고받을 수 있다. 같은 서버에서 서빙하면 클래스 로더와 객체 인스턴스까지 공유할 수 있다.
- webforJ는 Swing과 거의 같은 이벤트 모델의 컴포넌트 기반 Java 웹 프레임워크다. 서버 측 Java 리스너라서 IDE 브레이크포인트 디버깅이 그대로 되고, 레이아웃(FlexLayout)만 새로 익히면 된다.
- 실무에서는 A(Webswing으로 시간 벌기) → B(Connector로 하이브리드) → C(신규 모듈은 webforJ) 순으로 걸어가면 된다. 자주 쓰는 화면부터 바꾸고 덜 쓰는 화면은 Webswing에 남겨 두는 우선순위 전략이 현실적이다. Prodin은 이 방식으로 Java 개발자 6명이 4개월 만에 JavaScript 없이 첫 모듈을 냈다.
