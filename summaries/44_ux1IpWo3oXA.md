---
index: 44
id: ux1IpWo3oXA
title: "The JDK Client Desktop : 2026 and Still Swinging"
title_ko: "JDK 클라이언트 데스크톱: 2026년에도 여전히 Swing"
speakers: ["Phil Race (Oracle)"]
type: talk
category: tools
tags: ["Swing", "AWT", "Java 2D", "JEP 504", "jpackage", "JDatePicker", "Project Wakefield", "FFM"]
tldr: "OpenJDK 클라이언트 라이브러리 그룹 리드 Phil Race가 애플릿 API 제거(JEP 504)와 jlink/jpackage 기반 배포, 새 Swing 컴포넌트 JDatePicker, Wayland 네이티브 지원(Project Wakefield), Java 2D 파이프라인·FFM·finalizer 제거 같은 현대화 작업과 UI 테스트 개선까지, JDK 데스크톱 스택이 2026년에도 활발히 유지·발전하고 있음을 보여준다."
---

## 개요

Phil Race는 Oracle Java Platform Group에서 OpenJDK Client Libraries Group 리드를 맡고 있다. 오랫동안 Java 2D 쪽 일을 주로 했고, 지금은 Swing과 AWT 스택 전체의 기술 리드다. 발표 부제는 "The JDK desktop client libraries (UI not AI)"로, 본인 말대로 이번 JavaOne에서 AI가 아니라 UI를 다루는 몇 안 되는 세션이다.

문제의식은 단순하다. 1996년 JDK 1.0의 AWT와 애플릿에서 출발한 데스크톱 스택이 30년 가까이 지난 지금 어떤 상태이고, 무엇을 하고 있으며, 앞으로 어디로 가는가. 발표는 The Journey(역사) → Projects(진행 중인 작업) → Testing → Priorities → Futures → Q&A 순서로 진행된다. 애플릿 API를 JDK 26에서 제거한 경위와 대체 배포 방법(jpackage) 데모, 새 Swing 컴포넌트 JDatePicker 데모, Linux Wayland 대응(Project Wakefield), Java 2D 렌더링 파이프라인과 FFM 도입, Security Manager·AppContext·finalizer 같은 기술 부채 정리, 그리고 신뢰할 수 있는 자동 UI 테스트를 만들기 위한 노력을 차례로 소개한다.

결론은 데스크톱 스택이 기능상으로는 완성 단계지만 방치된 것이 아니라는 것이다. 계속 유지보수하고, 필요한 곳에 API를 보강하며, 새 플랫폼에 대응하고, 구현을 현대화하고 있다. IntelliJ가 25년째 Swing 위에서 돌아간다는 사실이 그 증거로 제시된다.

## 1996년의 Java 데스크톱: AWT와 애플릿 [01:40]

JDK 1.0은 1995년 알파를 거쳐 1996년에 나왔다. 당시 JDK에는 패키지가 여섯 개 남짓뿐이었다. `java.lang`, `java.io`, `java.net` 같은 기본 패키지 외에 GUI를 위한 `java.awt`가 있었다. 기본 버튼 같은 컴포넌트와 아주 원시적인 그래픽 프리미티브, 약간의 이미지 로딩 기능을 제공했다. 레퍼런스 구현은 Windows와 Solaris 두 플랫폼뿐이었고, 대부분 Windows의 GDI와 Solaris의 X11을 감싼 얇은 래퍼였다. 당시 Sun Microsystems 입장에서는 Solaris가 사실상 1순위 플랫폼이었다.

이와 함께 `java.applet` 패키지가 있었다. 원래는 Java를 만든 그룹의 시제품 기기 Star 7처럼 셋톱박스 같은 임베디드 환경을 겨냥해 설계된 것이다. 애플릿이라는 단위에 라이프사이클을 정의했고, 새로 떠오르던 인터넷 시대에 중요한 네트워킹 API와 샌드박스 개념을 함께 제공했다. 인터넷에서 내려받은 코드가 시스템에서 아무 일이나 하면 안 되기 때문이다. Race는 같은 시기 Microsoft ActiveX에는 이런 수준의 샌드박스가 없었다며, 지금 그런 것을 내놓았다면 하루 만에 사람들의 시스템이 장악됐을 것이라고 말한다.

슬라이드 요약은 이렇다.

- `java.awt` 패키지: 데스크톱 통합을 위한 기초 API. 대부분 Windows(GDI)와 X11(Solaris)의 래퍼에 이미지 로딩 지원을 더한 것
- `java.applet` 패키지: 임베디드 UI 앱용. 라이프사이클 정의, 네트워킹과 샌드박스 제공
- '재미있는' 웹 앱과 '비즈니스' 웹 앱(JDK 1.1에서 JDBC가 들어온 뒤 데이터베이스 연결이 쉬워짐)을 만들 수 있었음
- 하지만 제약과 빠진 기능이 많았음

Netscape Navigator와 이후 Internet Explorer가 애플릿을 지원했다. 슬라이드에는 SpreadSheet 애플릿, 분자 모델 XYZApp, 그래프 레이아웃 데모 같은 당시 Applet Viewer 화면이 있다. 이것이 1996년의 Java 데스크톱이었고, 인터넷과 브라우저는 사람들이 Java에 관심을 가진 핵심 이유이자 플랫폼 성공의 토대였다.

## 2026년의 java.desktop 모듈 [05:10]

![JDK 26의 데스크톱 클라이언트 라이브러리 구성](../slides/44_ux1IpWo3oXA/05m10s.jpg)

지금도 `java.awt`는 그대로 있다. 다만 JDK 9에서 JDK 전체가 모듈화되면서 `java.desktop` 모듈의 일부가 됐다. 이 모듈은 패키지가 워낙 많고 서로 얽혀 있어 쉽게 쪼갤 방법이 없었기 때문에 꽤 큰 모듈이 됐다.

- `java.awt`: 데스크톱 통합(최상위 윈도, 이벤트 등)의 기초 API. JDK 1.0 시절 API도 남아 있지만 일부는 중요도가 크게 줄었고, 그 대신 새 기능이 많이 추가됐다.
- Java 2D: JDK 1.2에서 도입됐다. 훨씬 풍부한 그래픽, 이미징, 텍스트, 그리고 이후 릴리스에서 더 발전한 printing API를 제공한다.
- `javax.swing`: 경량(lightweight) UI 컴포넌트 라이브러리. 애플리케이션이 가장 많이 쓰는 것이 Swing이고, 플랫폼에 직접 의존하지 않고 AWT와 Java 2D 위에 만들어졌다. 다만 플랫폼 룩앤필은 렌더링에 플랫폼 기능을 활용한다.
- `javax.sound`: 샘플 포맷과 MIDI를 지원한다. 잘 언급되지 않지만 여전히 잘 동작한다. Race도 최근에야 알았다는데, 수 기가바이트짜리 MIDI 파일을 다룰 수 있는 도구가 드물어서 이것을 쓰는 사람들이 꽤 있다고 한다.
- `java.applet`: JEP 504로 제거됨(슬라이드에서 취소선)

이 외에 ImageIO 같은 API도 있다. 이 스택은 오래전부터 기능적으로 완성된(feature complete) 상태로 간주되며, 새 API는 주로 빈 곳을 채우거나 생태계 변화에 대응하는 용도로 추가된다. 현재 초점은 오래된 Swing 앱과 새 Swing 앱 모두가 최신 데스크톱 플랫폼에서 돌아가도록 API와 구현을 유지하고 현대화하는 것, 그리고 JavaFX와 잘 통합되도록 하는 것이다. 또 Java 2D API는 데스크톱 앱뿐 아니라 헤드리스 서버나 백엔드에서도 렌더링이나 프린팅 용도로 쓰인다는 점을 짚었다.

이어 SwingSet2 화면(Internal Frames 데모와 JTable 데모)을 보여주며 오늘날 Swing으로 무엇을 할 수 있는지 상기시켰다.

## 애플릿의 퇴장: JEP 504 [08:30]

애플릿 타임라인 슬라이드는 1995년 5월 23일 Java 1.0 발표와 Netscape Navigator 탑재로 애플릿이 등장한 시점에서 시작해, 2026년 애플릿 지원의 마지막 흔적이 제거된 시점으로 끝난다. Race는 "앞부분과는 아무 관계가 없지만 뒷부분에는 관여했으니 나중에 총을 쏘셔도 된다"고 농담했다. 또 JEP 번호가 504가 아니라 404였으면 더 좋았을 것이라고도 했다. 사용자 입장에서 애플릿 API가 사라진 것은 발표 이틀 전 JDK 26이 나오면서다.

![JEP 504 – 애플릿 API 제거까지의 경과](../slides/44_ux1IpWo3oXA/09m15s.jpg)

애플릿이 사라진 이유는 여러 가지다.

- 브라우저가 지원을 점점 끊었다. 현대 웹 브라우저 중 애플릿을 지원하는 것은 없다.
- 보안 문제. 샌드박스는 정상적인 코드가 빠져나가지 못하게 막지만, 버그가 있고 악의적인 코드라면 아주 우회적인 방법으로 탈출할 수 있다. Java의 API 표면이 워낙 넓어서 그런 경로를 모두 막기는 매우 어렵다.
- 대역폭 전제가 바뀌었다. 다이얼업 모뎀 시절에는 AOL CD로 브라우저를 깔고, 작은 애플릿을 내려받는 것이 중요했다. 지금은 사람들이 휴대폰에 기가바이트 단위 앱을 받는다. 데스크톱 앱(과 모바일 앱)은 설치 파일로 배포되고, JDK에는 이를 위한 jpackage가 있다.

제거는 갑자기 이뤄지지 않았고 약 10년에 걸쳐 단계적으로 진행됐다.

| 버전 | 연도 | 조치 |
|---|---|---|
| JDK 9 | 2017 | Applet API deprecated |
| JDK 11 | 2018 | `appletviewer` 도구 제거 (브라우저 밖에서 애플릿을 확인하던 개발자 도구) |
| JDK 17 | 2021 | Applet API를 "for removal"로 deprecated |
| JDK 24 | 2025 | Java Security Manager 영구 비활성화. 내려받은 신뢰할 수 없는 코드용 샌드박스를 가능하게 하던 장치 |
| JDK 26 | 2026.3 | JEP 504로 Applet API 제거. `java.applet` 패키지 완전 삭제, Swing의 `JApplet`도 삭제 |

JDK 17 시점에도 제거를 검토했지만 미뤄졌다. JDK 24에서 Security Manager API 자체는 남았지만 활성화할 수 없게 됐고, 이로써 신뢰할 수 없는 다운로드 코드를 위한 샌드박스는 존재할 수 없게 됐다. Race는 이것을 애플릿 관에 박은 또 하나의 못이라고 표현했고, 그 덕에 많은 코드를 걷어냈다.

애플릿 API를 참조하던 모든 클래스와 메서드가 함께 사라졌고, Java API 수준에서 대체재는 없다. 예외가 하나 있는데, JDK 25에서 `java.applet.AudioClip`을 대신하는 `javax.sound.SoundClip`을 추가했다. 애플릿 라이프사이클 없이도 쓸 수 있던 거의 유일한 기능(static 메서드)이 AudioClip이었기 때문이다.

`Applet`을 상속한 컨테이너를 만들고 `main`에서 `init`과 `start`를 직접 호출하는 식의 애플리케이션은 이제 깨진다는 지적도 있었다. Race의 답은 이렇다. 그런 코드는 진짜 애플릿 라이프사이클을 쓴 것이 아니다. 코어 JDK에는 애플릿 라이프사이클을 실제로 지원하는 코드가 한 번도 없었고, `Applet`은 `java.awt.Panel`의 하위 클래스일 뿐이므로 결국 패널을 만들어 그림을 그린 것에 지나지 않는다. 데스크톱용 프로덕션 코드가 `Applet`을 상속하고 있을 가능성은 낮지만, 그런 경우라도 아직 애플릿 API가 남아 있는 LTS인 JDK 25를 앞으로 몇 년(본인 추측으로 8년 정도) 쓸 수 있다.

## 대안: jlink와 jpackage로 네이티브 설치 파일 만들기 [15:05]

애플릿 대신 무엇을 써야 하나. 브라우저 안에서 돌릴 것이 아니라 로컬 데스크톱에 설치할 앱이라면 네이티브 설치 파일로 배포하면 된다. 설치 파일에는 앱과 함께 JRE가 번들되는데, 그래도 크기는 휴대폰 앱 일부보다 작다.

jpackage는 원래 JavaFX 쪽의 javapackager에서 출발해 JDK로 옮겨온 도구로, JDK 16부터 포함됐다. 플랫폼별 네이티브 설치 파일을 만든다.

- Windows: `.exe` 또는 `.msi`
- macOS: `.dmg` 또는 `.pkg`
- Linux: `.rpm` 또는 `.deb`

C, C++, Objective-C 앱을 Windows나 macOS용으로 패키징하는 것과 똑같은 설치·제거 경험을 제공한다는 것이 핵심이다. 실행해 보면 Java 앱이라는 걸 알 수 있겠지만, 설치하고 제거하는 경험은 같아야 한다.

슬라이드 예제는 JavaFX와 Swing을 섞은 메일 클라이언트 JMail을 macOS용 `.dmg`로 만드는, 꽤 정교한 경우다. 명령은 두 개뿐이다.

```sh
export JAVA_JMODS=~/jmail-dev/jmail-tools/jdk-26.jdk/Contents/Home/jmods
export JAVAFX_JMODS=~/jmail-dev/jmail-tools/javafx-jmods-26
jlink --add-options="--enable-native-access=javafx.graphics,javafx.media,javafx.web" --output jdk_jfx26 \
      --module-path $JAVA_JMODS:$JAVAFX_JMODS --add-modules ALL-MODULE-PATH

jpackage --main-jar jmail.jar --runtime-image ~/jmail-dev/jdk_jfx26 \
         --name JMail --dest make-jpkg --input make-dist --icon make-temp/jmail.iconset/jmail.icns \
         --java-options -Xdock:icon=DukeMailbox.png
```

각 부분의 의미는 다음과 같다.

- jlink는 모듈 시스템과 함께 들어온 도구로, 커스텀 JDK 런타임 이미지를 만든다. 예를 들어 컨테이너에서 간단한 서버 앱만 돌린다면 desktop 모듈을 뺄 수 있다. 빼는 것뿐 아니라 모듈을 더할 수도 있다. JavaFX는 classpath용 SDK 외에 모듈 시스템의 산물인 JMOD 형태로도 배포되므로, JDK의 jmods와 JavaFX의 jmods를 합쳐 JavaFX가 포함된 JDK를 만들 수 있다.
- `--enable-native-access`: JDK 24부터 JDK 밖의 라이브러리가 네이티브 코드를 쓰면 경고가 나온다. JavaFX도 JDK의 일부가 아니라 신뢰된 모듈이 아니므로 마찬가지다. 이 경고는 라이브러리가 스스로 숨길 수 없고, 최종 사용자가 명령줄에서 결정하도록 되어 있다. 한 가지 예외 경로가 jlink의 `--add-options`로, 런타임 이미지의 런처에 이 옵션을 암묵적으로 넘기게 할 수 있다.
- jpackage에는 jlink로 만든 `jdk_jfx26` 이미지를 `--runtime-image`로 넘긴다. `--main-jar`는 번들할 애플리케이션, `--name`은 사용자에게 보일 앱 이름, `--dest`는 출력 위치, `--input`은 클래스 파일과 jar가 있는 위치, `--icon`은 네이티브 앱 아이콘이다.
- `-Xdock:icon`은 macOS Dock에서 보일 이미지를 지정해 네이티브 앱처럼 보이게 하는 Java 옵션이다.

### 데모 [20:40]

Race는 이 명령을 감싼 `run_jpackage.sh` 스크립트를 터미널에서 실행했다. 처음에는 옵션 오류(`Error: Invalid Option: [ ]`)가 몇 번 나 스크립트를 고쳐 다시 돌렸다. 잠시 후 `make-jpkg` 디렉터리에 약 79MB짜리 `JMail-1.0.dmg`가 생성됐고(화면의 Finder에 79.2MB로 표시), 이를 열어 JMail 아이콘을 Applications로 드래그하자 기존 설치본을 교체할지 묻는 macOS 대화상자가 떴다. 이것으로 일반 macOS 앱처럼 설치가 끝났다. 애플릿을 대체하는 배포 방법으로 JDK가 제공하는 것이 바로 이것이다.

## 새 Swing 컴포넌트: JDatePicker [22:05]

진행 중인 프로젝트 중 첫 번째는 Swing에 날짜 선택기를 넣자는 제안이다. 이슈 번호는 JDK-8379439 "Add a JDatePicker UI Component to the Swing UI Toolkit"이다.

날짜 선택기는 달력 모양 UI에서 날짜를 고르게 해 주는 컴포넌트로, 여러 UI 툴킷에서 흔히 지원한다.

- JavaScript 프레임워크들
- JavaFX `DatePicker`
- 예전 Swing 팀이 나중에 코어 Swing API에 넣을 아이디어를 시험하던 외부 사이트 SwingX(Swing Experiments)에도 있었지만 JDK에 들어오지는 못했다. SwingX 사이트는 사라진 지 오래지만 코드를 가진 사람들은 아직 있다.
- 지금도 쓰이는 서드파티 Swing 구현체들이 있다. 수요가 있다는 뜻이다. 하지만 코어 Swing에는 없다.

팀원 한 명이 코어에 넣자고 제안했는데, 새 Swing 컴포넌트를 만든 지 너무 오래돼서 먼저 관심도를 확인했다. 내부 설문과 함께 client-libs 공개 메일링 리스트에서 "쓰겠는가, 어떤 기능을 원하는가"를 묻는 비공식 설문을 돌렸고, 반대 없이 긍정적인 반응과 제안이 돌아왔다. 개발은 작년에 시작했다.

### 목표 [24:00]

Swing JDatePicker의 목표는 다음과 같다.

- `java.time.LocalDate`를 반환한다. Race는 Java time API가 나오기 전에 만들었다면 `java.util.Date`를 반환했을 테고 두고두고 후회했을 것이라며, 미뤄 온 게 오히려 다행이라고 했다.
- 일, 월, 연도 선택을 지원한다. 시간까지 쉽게 얻는 방법도 넣고 싶지만 지금 목표는 아니며, 직접 코드로 하는 방법을 보여주는 정도가 될 수도 있다.
- 날짜 범위 선택, 선택 가능 범위 제한 같은 사용 사례를 지원한다.
- 주차(week-of-year) 표시 같은 동작과 외관을 커스터마이즈할 수 있다.
- UI에 내장하거나 팝업으로 쓸 수 있다.
- 룩앤필, MVC, 국제화(I18N), 접근성(A11Y) 등 Swing의 일반적인 패턴을 모두 따른다.

협력하는 컴포넌트는 두 개다(세 번째가 있긴 하지만 핵심은 두 개).

- `JDatePicker`: 선택된 날짜를 표시하고, 달력 패널을 여는 버튼이 있다.
- `JCalendarPanel`: 월 단위 달력을 보여주고 사용자가 여기서 날짜를 고른다.

![SwingSet2의 JDatePicker 데모 – 팝업으로 열린 JCalendarPanel](../slides/44_ux1IpWo3oXA/25m25s.jpg)

SwingSet2 데모에서 날짜와 작은 아이콘이 있는 부분이 `JDatePicker`이고, 펼쳐진 월 보기가 `JCalendarPanel`이다. JDK 그룹의 한 사람이 지금보다 훨씬 나은 아이콘을 만들어 주기로 했는데, JavaOne 전에 챙기는 걸 잊었다고 한다.

### 코드 예제 [26:20]

가장 단순한 사용법이다. 빨간색으로 강조된 세 줄이 JDatePicker를 위해 새로 필요한 코드다.

```java
import javax.swing.*;

public static void main() {
    var picker = new JDatePicker();
    var label = new Jlabel(picker.getDates().toString());
    picker.addChangeListener(l -> label.setText(picker.getDates().toString()));
    var frame = new JFrame("JDatePicker Example");
    frame.add("North", picker);
    frame.add("South", label);
    frame.pack();
    frame.setVisible(true);
}
```

실행하면 위쪽에 "March 19, 2026"과 달력 아이콘이 있는 JDatePicker가, 아래쪽 JLabel에 `[2026-03-19]`가 표시된다. 범위 선택으로 설정하지 않았으므로 dates에는 날짜 하나만 들어 있다. 사용자가 날짜를 편집하거나 선택하면 알림을 받도록 change listener만 붙이면 된다.

다음 슬라이드에서는 한 군데만 바뀐다. `new JDatePicker()`를 `new JCalendarPanel()`로 바꾸면(변수 이름은 그대로 뒀다) 팝업 대신 달력 패널이 화면에 바로 박힌다. 나머지 코드는 한 줄도 바꿀 필요가 없고, 리스너도 같은 방식으로 붙는다. 팝업 방식을 원하는 사람은 JDatePicker를, 화면에 직접 달력을 두고 싶은 사람은 JCalendarPanel을 쓰면 된다.

```java
var picker = new JCalendarPanel();
var label = new Jlabel(picker.getDates().toString());
picker.addChangeListener
      (l -> label.setText(picker.getDates().toString()));
var frame = new JFrame("JCalendarPanel Example");
...
```

### 커스터마이즈 예: 연간 보기 [28:20]

![JCalendarPanel 12개로 만든 연간 보기](../slides/44_ux1IpWo3oXA/28m20s.jpg)

커스터마이즈 예로, 3x4 그리드 레이아웃에 월 이름을 붙인 JCalendarPanel 12개를 배치해 2026년 연간 달력을 만들었다. 모든 달을 한 번에 보여주므로 각 패널에서 다음 달로 넘어가는 내비게이션은 의미가 없어 없앴고, 요일 표시 폰트도 다른 것으로 바꿨다. 이런 수준의 커스터마이즈를 지원하려는 것이다.

### 라이브 데모 [29:35]

SwingSet2에 새 데모 탭이 추가됐다. 하위 탭은 JDatePicker, JCalendarPanel, DoubleDatePicker, Localisation, Date Formatter Samples로 구성된다.

- JDatePicker 탭: "Show Week No" 체크박스로 주차 번호를 표시할 수 있다. 꽤 자주 요청되는 기능이라고 한다.
- JCalendarPanel 탭: 패널이 화면에 내장된 형태다.
- DoubleDatePicker: 두 피커를 연동해 시작일이 종료일을 넘지 못하게 하는 예다. 데모에서는 기대만큼 동작하지 않았다.
- Localisation: 일본어 등으로 지역화된 표시. 날짜 포맷도 여러 방식으로 지정할 수 있다. 이것도 최근 빌드에서 회귀가 생긴 듯 제대로 동작하지 않았고, Race는 "데모가 정말 좋다"며 웃어넘겼다.

JDatePicker는 JDK sandbox 저장소에서 개발 중이다. 버그뿐 아니라 무엇을 할지, 기능의 세부, 사용감 자체를 아직 다듬는 중이라 시간이 좀 걸린다. 직접 빌드해 볼 수 있다.

```sh
git clone https://github.com/openjdk/jdk-sandbox
cd jdk-sandbox
git checkout datepicker-preview
PATH=~/jdk25/bin:$PATH
# (set up compilers etc ...)
sh configure
make images
cd build/<your platform>/images/jdk
./bin/java -jar demo/jfc/SwingSet2/SwingSet2.jar
# select the JDatePicker demo tab
```

## OpenJDK Project Wakefield: Linux Wayland 지원 [32:05]

![Project Wakefield 개요](../slides/44_ux1IpWo3oXA/32m05s.jpg)

Swing에서 기어를 바꿔 Linux 이야기다. Linux 데스크톱은 처음부터 X11 기반이었지만, 오랜 기간 개발된 완전히 다른 기술인 Wayland가 이를 대체하고 있다. Wayland는 X11이 전혀 없는 현대적인 컴포지팅 데스크톱이고, X11 앱은 X11 호환 레이어라는 shim을 통해서만 돈다.

X11과 Wayland의 차이는 크다.

- X11은 프로토콜로 서버와 대화한다. 서버에 어떤 폰트가 있는지 묻고, 폰트를 고르고, 사각형이나 텍스트를 그리라는 명령을 보낸다. 원격 디스플레이도 가능했다.
- Wayland는 그런 것이 없다. 클라이언트에 surface를 주고 "여기에 그리고 다 되면 알려 달라"고 한다. OpenGL과 비슷한 방식이다. 역설적으로 이것은 X11보다 Java 2D와 훨씬 잘 맞는다. X11 프로토콜은 Java 2D에 필요한 기능이 부족해서 확장(extension)을 써야 했기 때문이다.
- Wayland에서는 창 장식(window decoration)까지 클라이언트가 그린다. 이를 대신 그려 주는 윈도 매니저가 없다.
- Xlib에 해당하는 저수준 라이브러리는 libwayland인데, 렌더링을 전혀 지원하지 않고 이벤트와 surface 같은 것만 다룬다. Wayland 쪽 사람들은 대부분 GTK 같은 고수준 라이브러리로 앱을 만들 것이라고 생각한다.
- 차이가 매우 많고, 그중에는 어려운 것도 있다.

몇 년 동안 배포판 로그인 화면에서 Wayland 데스크톱과 X.org(순수 X11 서버)를 고를 수 있었다. 이제 널리 쓰이는 배포판 최신 버전 대부분은 Wayland만 제공한다. 예: OL 10, RHEL 10, Fedora 43, Ubuntu 25.10, SLES 16, OpenSUSE 16.

Linux는 Java에 중요한 플랫폼이라 이런 변화를 예상하고 2021년에 Wakefield 프로젝트를 시작했다. 참여자는 Oracle, JetBrains(매우 큰 기여), 그리고 Red Hat의 GNOME 데스크톱 개발자들이다. Red Hat 쪽은 코드를 직접 쓰지는 않지만 Linux 데스크톱 커뮤니티와의 연결 창구 역할을 한다.

### 1단계: X11 호환 모드 [34:55]

X11을 지원하지 않는 Wayland 서버에서 수많은 X11 앱이 어떻게 돌아갈까. Wayland 컴포지터 안에 X 서버가 통합돼 있다. 지금의 JDK는 Linux에서 X11 클라이언트 앱이므로 X 서버를 찾고, 이 통합 X 서버가 TCP 6000번 포트에서 응답하면 일단 동작한다. 하지만 완전히 매끄럽지는 않아서 동작하지 않는 것도, 다르게 동작하는 것도 있었고 많은 테스트가 실패했다.

가장 큰 문제는 `java.awt.Robot`이 전혀 동작하지 않은 것이다. Robot은 이벤트 합성과 화면 캡처 등에 쓰이는 AWT API인데, Wayland 컴포지터의 정책과 데스크톱 철학 때문에 막혔다.

- X11을 쓰지 않는 완전히 새로운 Robot 화면 캡처 구현이 필요했고, 이어서 마우스·키보드 이벤트 합성도 바꿔야 했다.
- 화면 접근 권한을 캐시하지 않으면 자동 테스트가 불가능했다.
- 이 때문에 Java SE API 명세까지 바꿔야 했다.
- X11 호환 모드는 JDK 21에 들어갔다. JDK 21은 Wayland 데스크톱에서 호환 모드로 돌아간다.
- 그것으로 충분하지 않았다. Wayland만 지원하는 배포판에서 옛 JDK도 돌아가야 했다. 그래서 지원 중인 LTS 계열 JDK 8u, JDK 11u, JDK 17u 모두에 대해 Java SE maintenance JSR이 필요했고, 이를 각 계열에 백포트했다.
- 이 작업이 끝나면 배포판이 X11 호환 모드를 지원하는 한 Java를 Linux에서 인증할 수 있다.

### 2단계: Wayland 네이티브 툴킷 [36:45]

![Wayland 네이티브 툴킷 작업 현황](../slides/44_ux1IpWo3oXA/37m15s.jpg)

X11 호환은 쉬운 부분이었다. 다음은 네이티브, 즉 "순수" Wayland 애플리케이션이다. Wakefield의 현재 초점은 저수준 libwayland를 이용한 AWT의 네이티브 Wayland 포팅이다.

- 고수준 GTK를 쓰는 방안도 검토했지만 제약이 너무 컸다. 첫 번째 결정이 GTK냐 libwayland냐였고, libwayland를 택했다.
- libwayland는 Xlib과 달리 폰트, 이미지, 색상 등을 전혀 지원하지 않는다. 역할은 AWT와 비슷하게 데스크톱과의 상호작용이다.
- 실제 네이티브 포팅은 JetBrains가 하고 있다.
- 클라이언트가 Wayland surface 위에 모든 것을 렌더링한다. Java 2D가 Swing을 위해 하는 일과 같다.
- 렌더링은 소프트웨어, OpenGL(ES), 또는 OpenGL의 후계인 Vulkan으로 할 수 있다.
- 처음에는 기존 Java 2D 소프트웨어 파이프라인(Java 2D가 surface에 그리고 blit하는 방식)으로 포팅했고 잘 동작했다. Windows에서도 이 방식을 많이 쓴다.
- JetBrains는 지금 Vulkan 가속 Java 2D 파이프라인을 만들고 있다. 이것이 Wayland 툴킷보다 먼저 JDK에 들어올 수도 있다.
- macOS의 lwawt 컴포넌트를 재사용해 AWT 컴포넌트를 구현하는 아이디어도 있다.
- 아직 남은 난제가 많다. 특히 Wayland는 창 위치를 알려주지 않는다. 모든 surface가 (0, 0)에 있다고 할 뿐이다. 테스트에 큰 문제이고, 자신이 만든 다른 창을 기준으로 배치하려는 애플리케이션에도 상당한 문제다. 아직 해법이 없다.

### 통합 계획 [38:10]

- 단계적 통합 가능성: Vulkan 파이프라인을 먼저 넣는다(새 파이프라인은 이전에도 해 봤다). 까다로운 문제가 있는 네이티브 Wayland 툴킷은 나중에 넣는다.
- 준비되기 전까지 EA(early access) 빌드가 여러 번 나올 가능성이 높다.
- 진행 중인 작업은 https://github.com/openjdk/wakefield 저장소의 `pure-wayland` 브랜치에 있다.
- 네이티브 Wayland 툴킷으로 실행하려면 `-Dawt.toolkit.name=WLToolkit`을 지정한다. 이 브랜치에서는 기본값으로 바꿀 수도 있다.

## Java 2D 렌더링 파이프라인 현대화 [38:50]

가속 그래픽 렌더링 파이프라인도 플랫폼별로 바꿔 왔다.

- macOS: OpenJDK Project Lanai. JDK 17에 JEP 382로 들어갔다. Apple이 deprecated한 OpenGL 대신 Metal API를 쓴다.
- Windows: 지금은 아주 오래된 D3D 9을 쓴다. D3D 12는 향후 작업이다. JavaFX가 D3D12 파이프라인을 거의 완성했는데, 예전에 FX가 Lanai의 Metal 작업을 많이 가져다 썼듯 이번에는 JDK가 FX의 D3D12 작업을 가져올 수 있기를 기대한다.
- Linux: 지금은 X11에 XRender를 조금 쓰는 수준이다. OpenGL 파이프라인은 있지만 기본으로 꺼져 있다. Vulkan은 Project Wakefield의 일부로 들어올 수 있다.

## FFM 도입 [39:40]

Panama의 Foreign Function & Memory API는 JNI 없이 네이티브 코드를 쓰게 해 준다. `java.desktop` 모듈에는 네이티브 코드가 엄청나게 많아서 JNI 메서드만 1,500개가 넘는다. 이를 전부 다시 구현할 수는 없으니 작게 시작했다. 동료 Sergey는 색 관리(color management) 쪽을 후보로 살펴봤고, Race는 OpenType 폰트 레이아웃에 쓰는 네이티브 라이브러리 HarfBuzz 호출부를 FFM으로 재구현했다.

배운 점이 많았다고 한다.

- jextract로 스텁을 생성할지, 직접 손으로 작성할지 고민했다.
- 쉽지 않은 경우였다. HarfBuzz는 OpenType 레이아웃을 위해 폰트 테이블을 읽는데, 폰트 테이블은 Java IO로 읽으므로 네이티브에서 Java로 upcall해 폰트 데이터를 가져와야 한다. 게다가 upcall 중에 Java 객체를 주고받아야 했다.
- 이를 위해 Java 객체에 바인딩한 method handle을 만드는 비용이 매우 컸고, 특히 시작 비용이 컸다. 그래서 ScopedValue(일종의 thread local로 지금 JDK에 들어 있다)를 썼다. downcall하기 전에 scoped value를 설정하고, upcall 시점에 그 스코프에서 값을 찾는다. bound method handle을 피하는 데 필수적이었다.
- method handle과 var handle을 만드는 초기화 오버헤드는 여전히 문제다.
- 폰트 구현에서 `sun.misc.Unsafe` 사용을 FFM으로 옮겼다.
- 앞으로 다른 부분도 바꿀 수 있다(미정). XAWT 구현이 구조상 FFM으로 옮기기 좋은 후보지만 작업량이 많다.

## 내부 기술 부채 정리 [41:40]

- JDK 24의 Security Manager 영구 비활성화: 그 전에 Security Manager를 전제로 하던 테스트 수백 개를 먼저 고쳐야 했다. 비활성화가 통합된 뒤에는 `java.desktop` 코드도 정리할 수 있었다. Java 시스템 프로퍼티에 접근할 때 SM에 권한을 assert하는 등의 코드가 필요 없어졌고, 애플릿 샌드박스를 위해 존재하던 수백 곳의 코드가 죽은 코드가 됐다. JDK 25에서 이를 대거 제거했다. Race는 desktop 모듈뿐 아니라 JDK 전반에서 모두 기쁘게 걷어냈다고 전했다.
- JDK 26의 Applet API 제거: 애플릿별 리소스 격리를 위해 복잡하고 상황마다 다른 코드가 많았고, 대개 `AppContext`라는 내부 클래스에 의존했다. 이건 무작정 걷어낼 수 없고 각 경우에 무슨 일을 하는지 이해하고 대체해야 하므로 SM 제거보다 느리다. 대부분은 JDK 27에서 이미 제거했고, 나머지도 곧 제거할 예정이다.

이 정리로 구현이 더 단순해지고 유지보수가 쉬워지며, 성능도 약간 좋아질 수 있다.

### finalize() 제거 [43:00]

`java.desktop`에서 `java.lang.Object.finalize()`를 없애는 작업도 진행 중이다. JDK 전반의 object finalization 제거 프로젝트의 일부다. finalization은 문제가 많다고 여겨지지만 JDK 1.0/1.1 API와 그 이후에도 널리 쓰였다.

| API | 상태 |
|---|---|
| `java.awt.Graphics` | 외부 하위 클래스를 위해 남아 있지만 JDK에서는 오래전부터 불필요. 2D는 내부 disposer(Cleaner)를 사용 |
| `java.awt.PrintJob` | 외부 하위 클래스용으로만 남음. JDK 26부터 JDK는 사용하지 않음 |
| `javax.imageio` | JDK 26에서 제거. 애플리케이션 영향은 매우 적음 |
| `javax.sound` | 스트림을 닫는 데 사용 중. 미정 |
| 내부 구현(비 API) | JDK 26에서 대부분 완료. macOS에 까다롭고 큰 사용처(CF retain 관련) 하나가 남음 |

## UI 테스트: 어려움과 개선 [43:50]

슬라이드에 글이 많다며 간단히 짚고 넘어갔지만, 내용은 사용자에게도 의미가 있다.

과거의 어려움은 이랬다.

- JDK에는 데스크톱 API용 기능·회귀 테스트가 수천 개 있다. 대부분 자동화돼 있어도 개발자가 자기 데스크톱에서 모두 돌리기엔 너무 많고, 잠재적으로는 모든 플랫폼에서 돌려야 한다.
- 변경과 무관한 이유로 실패하는 테스트가 많았다. 불안정한 테스트, 버그 있는 테스트, 쓸모없어졌거나 관리되지 않는 테스트 등이다. 데스크톱에서 테스트를 안정적으로 돌리려면 위젯을 끄거나 데스크톱 설정을 바꾸는 작업도 필요했다.
- 그래서 개발자는 관련 테스트 몇 개만 돌려 변경을 검증했고, 베타나 GA 직전에야 SQE가 전체 테스트를 돌렸다.
- 6~12개월 전에 들어간 문제를 그제야 발견하는 일이 너무 잦았다.
- 버그는 등록됐지만 SQE의 "Known Failure List"는 JDK 밖에서 따로 관리됐다.
- 결과적으로 개발이 느렸고, 회귀와 막판 소방 훈련이 반복됐다.
- 24개월 릴리스 주기에 GA 날짜도 자주 밀리던 시절에는 그럭저럭 괜찮았지만, 날짜가 고정된 6개월 주기에는 맞지 않았다.

기회와 과제는 다음과 같다.

- Oracle의 Java 조직은 이제 CI 빌드·테스트 시스템(내부 이름 Mach 5)을 쓴다. 이 시스템은 테스트가 자동화돼 있고, 모두 통과하며(아니면 쓸 수가 없다), 안정적으로 통과한다(간헐적 실패는 소음과 혼란을 만든다)는 것을 전제로 한다. 하루에 수십 번 돌 수 있기 때문이다.
- CI에서 돌려면 데스크톱 UI 테스트도 이 기준을 만족해야 한다.
- UI 테스트는 어렵고, 자동화된 UI 테스트는 더 어렵고, 신뢰할 수 있는 자동 UI 테스트는 정말 어렵다.
- 플랫폼별 문제가 있다. 플랫폼이 포커스를 빼앗거나 화면 캡처를 방해하는 작은 위젯을 자꾸 넣는다. 갑자기 날씨 위젯이 포커스를 가져가거나, macOS가 밸런타인데이가 다가온다고 알림을 띄워 테스트가 실패한다.
- VM에서의 테스트는 시스템 관리자들이 좋아하지만 데스크톱의 실제 환경과는 다를 때가 있어서 물리 머신에서도 돌려야 한다.

지난 5년 넘게 데스크톱 플랫폼 전체를 완전히 테스트할 수 있도록 큰 노력을 들였다.

- 실패하는 테스트의 가시성 확보: 실패하는 테스트를 모두 저장소의 `ProblemList.txt`에 추가했다(jtreg가 읽는다).
- 나쁜 테스트를 고쳐 커버리지를 높였다.
- 테스트 안정성을 높였다.
- 더 많은 테스트를 자동화하고, ProblemList에서 빼냈다.
- JEP 504(애플릿 API 제거)를 위해 수천 개의 애플릿 테스트를 main 프로그램으로 변환했다.
- 이제 Oracle 개발자는 명령 하나로 모든 jtreg 테스트(와 JCK)를 돌릴 수 있다.
- 수정은 push 직후 자동 테스트로 검증된다.
- 덕분에 릴리스를 더 빨리, 회귀 위험을 줄여서 낼 수 있다. Race는 회귀가 없다고 하고 싶지만, 애초에 테스트가 없던 곳에서는 회귀가 생길 수 있으니 "더 적다"고 말했다.

## 우선순위: 일상 업무 [46:45]

- 보안: 샌드박스가 없어도 중요하다. 애플릿은 없어졌지만 API를 설계대로 쓰는 사람들에게는 여전히 중요하다.
- 호환성
- 치명적 버그
- 지원 OS 플랫폼의 새 버전 대응
- 기능 공백 메우기
- 현대화와 기술 부채 제거
- 테스트 수정과 개선
- 시작 성능
- 런타임 성능: 위 두 가지에서 회귀가 생기면 성능 팀이 알려준다.

서드파티 라이브러리 업그레이드 같은 일상 업무도 꾸준히 한다. 릴리스별로 고친 이슈 수(테스트 수정, 정리 작업 포함)는 다음과 같다.

![5년간의 버그 수정 건수](../slides/44_ux1IpWo3oXA/47m10s.jpg)

| 릴리스 | 수정 건수 |
|---|---|
| JDK 17 | 264 |
| JDK 18 | 184 |
| JDK 19 | 272 |
| JDK 20 | 223 |
| JDK 21 | 239 |
| JDK 22 | 197 |
| JDK 23 | 238 |
| JDK 24 | 261 |
| JDK 25 | 271 |
| JDK 26 | 243 |
| JDK 27 | 145 (진행 중) |

6개월 릴리스 하나에 대략 200~270건 수준이 꾸준히 유지되고 있다.

## 향후 계획 [47:35]

![향후 작업 목록과 예상 시기](../slides/44_ux1IpWo3oXA/47m35s.jpg)

| 작업 | 예상 시기 |
|---|---|
| 레거시 내부 구현 코드 제거 (AppContext가 마지막 큰 덩어리) | 6개월 |
| finalizer 제거 | 12개월 |
| JDatePicker Swing 컴포넌트 | 12개월 |
| OpenType 폰트 variations 지원 | 12~18개월 |
| 폰트 variations와 OpenType을 지원하는 API | 24개월 |
| Linux의 순수 Wayland AWT | 미정 (24개월 이상), 2D용 Vulkan이 먼저일 수 있음 |
| D3D 12 | 아직 시작 안 함, 미정 (24개월 이상). 단, FX 쪽 작업이 있음 |
| FFM 추가 도입 | 미정. JNI가 고장 난 건 아니며 시작 성능도 중요 |
| 이미징에 Vector API 도입 | 미정. Vector API가 incubator를 벗어나는 시점에 달림 |

앞의 세 가지는 다음 릴리스 정도에 이뤄지기를 바라는 것들이다. Vector API는 이미징 작업에 꼭 쓰고 싶지만, Java SE 모듈은 incubator 모듈에 의존할 수 없으므로 Vector API가 최종(적어도 preview)이 되어야 한다. 그리고 그것은 Valhalla에 달려 있다. 슬라이드는 이 목록이 약속이 아니라 하고 싶은 일의 목록이며, 날짜는 대략적인 것으로 JDK 릴리스 시점에 대응시켜 해석하면 된다고 밝힌다.

## 요약 [48:25]

- 모든 클라이언트 데스크톱 라이브러리를 적극적으로 유지보수하고 있다.
- API 수준에서 중요한 개선을 여전히 추가하고 있다.
- 레거시와 기술 부채를 없애기 위해 구현을 정리하고 단순화하고 있다.
- 구현을 현대화하고 있다.
- 새 플랫폼을 수용하는 프로젝트를 진행하고 있다.
- 테스트 개선에 투자하고 있다.

이날 오전 JetBrains의 Anton이 IntelliJ가 25년째 Swing 기반이라고 말했는데, Race는 믿기 어려울 정도지만 이 스택이 뒤처지지 않고 현대화되고 있다는 증거라고 했다. 참여하고 싶다면 client-libs-dev@openjdk.org 메일링 리스트에 가입하면 된다.

## Q&A [48:50]

**Q. AOT(Project Leyden)를 jpackage와 함께 쓸 수 있나?**
AOT 캐시 같은 산출물이 있다면 jpackage는 무엇이든 패키징할 수 있으니 당연히 담을 수 있다. 다만 Leyden 방식은 배포할 그 시스템에서 학습(training)할 때 가장 효과가 좋다. jpackage 설치 파일은 플랫폼별로 만들어지므로 어느 정도 이득은 볼 수 있다. Java 코드와 나머지가 모두 같다면 시작 속도가 좋아질 가능성이 꽤 있다고 들었지만, 정확히 그 시스템에 맞춘 결과는 아니다. 그건 어떤 Leyden 사용에서도 마찬가지다. 한 시스템에서 프로파일링하고, 5년 된 장비와 1년 된 장비가 섞인 환경에 배포하는 경우와 같다. 그래서 jpackage로 배포하지 못할 이유는 떠오르지 않는다고 답했다.

**Q. Swing의 table model처럼 `java.util.Vector`를 쓰는 API를 더 현대적인 컬렉션으로 바꾸거나 Swing에 제네릭을 넣을 계획이 있나?**
질문자는 Vector가 제네릭 타입 없이 쓰이고 있고, `JComboBox`처럼 일부는 이미 제네릭이 적용됐다고 덧붙였다. Race는 아주 오래전에 Swing 전체에 제네릭을 적용하는 것을 검토했지만 멀리 가지 못했다고 답했다. 본인은 관여하지 않았고 들은 바로는, 호환성 우려가 이유였던 것으로 기억한다. 그 사정은 지금도 달라지지 않았을 것이므로 아마 안 할 것이다. 한다면 Serializable을 아무 데나 붙이듯 일괄 적용할 수는 없고, 호환성을 확실히 지키는 범위에서 사례별로 매우 선별적으로 해야 한다.

## 정리

- JDK 26(JEP 504)에서 Applet API와 `JApplet`이 완전히 사라졌다. 대체 API는 `javax.sound.SoundClip`(JDK 25) 하나뿐이다. 아직 애플릿 코드가 있다면 LTS인 JDK 25에 머물거나 데스크톱 앱으로 전환해야 한다.
- 데스크톱 앱 배포는 jlink로 필요한 모듈(JavaFX JMOD 포함)만 담은 런타임을 만들고 jpackage로 네이티브 설치 파일(exe/msi, dmg/pkg, rpm/deb)을 만드는 방식이 표준이다. JDK 24 이후 네이티브 접근 경고는 jlink `--add-options="--enable-native-access=..."`로 런처에 미리 넣을 수 있다.
- 오랜만의 새 Swing 컴포넌트 JDatePicker/JCalendarPanel은 `LocalDate` 기반이며, jdk-sandbox의 `datepicker-preview` 브랜치에서 미리 써 보고 client-libs-dev에 피드백할 수 있다.
- 최신 Linux 배포판은 Wayland 전용으로 가고 있다. 지금 JDK는 X11 호환 모드(JDK 21, 8u/11u/17u에 백포트)로 동작하고, 네이티브 Wayland 툴킷과 Vulkan 파이프라인은 Wakefield `pure-wayland` 브랜치와 `-Dawt.toolkit.name=WLToolkit`으로 시험해 볼 수 있다.
- 내부적으로는 Security Manager, AppContext, finalizer 같은 기술 부채를 걷어내고 FFM(HarfBuzz 호출, ScopedValue 활용)을 도입하는 등 구현 현대화가 진행 중이다. 신뢰할 수 있는 CI용 UI 테스트를 갖춘 덕에 회귀가 줄어드는 효과도 기대할 수 있다.
