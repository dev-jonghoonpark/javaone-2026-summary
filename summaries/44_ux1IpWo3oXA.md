---
index: 44
id: ux1IpWo3oXA
title: "The JDK Client Desktop : 2026 and Still Swinging"
title_ko: "JDK 클라이언트 데스크톱: 2026년에도 여전히 Swing"
speakers: ["Phil Race (Oracle)"]
type: talk
category: tools
tags: ["Swing", "AWT", "Java 2D", "JEP 504", "jpackage", "JDatePicker", "Project Wakefield", "Wayland", "FFM"]
tldr: "Swing/AWT 테크 리드 Phil Race가 애플릿 API 제거(JEP 504)와 jpackage 기반 배포 대안, 새 JDatePicker 컴포넌트, Wayland 네이티브 지원(Project Wakefield), Java 2D 파이프라인 현대화와 기술 부채 정리 등 JDK 데스크톱 스택의 현황과 계획을 소개한다."
---

## 한눈에 보기
Oracle에서 오랫동안 Java 2D를 맡아 왔고 지금은 Swing과 AWT 스택 전체의 테크 리드인 Phil Race가 "AI가 아니라 UI" 이야기를 한다. JDK 1.0의 AWT와 애플릿에서 출발해 Java 2D와 Swing을 거친 데스크톱 스택은 오래전부터 기능상 완성 단계이고, 지금은 유지보수와 현대화에 집중한다. JDK 26에서 애플릿 API가 완전히 제거되었고, 대체 배포 수단은 jlink와 jpackage로 만드는 네이티브 설치 파일이다. 새 Swing 컴포넌트 JDatePicker, Wayland 네이티브 툴킷과 Vulkan 파이프라인, FFM 도입과 finalizer·AppContext 정리, 신뢰할 수 있는 자동 UI 테스트 구축 작업도 소개한다. IntelliJ가 25년째 Swing 위에서 돌아간다는 점이 이 스택이 여전히 유효하다는 근거로 제시된다.

## 주요 내용
### Java 데스크톱의 역사 [01:06]
- JDK 1.0(1996)은 패키지가 6개 정도였다. java.awt는 X11과 GDI를 호출하는 기본 GUI였고, Windows와 Solaris만 지원했다. 셋톱 장치 프로토타입 Star7에서 출발한 applet은 sandbox를 갖추었고, Netscape와 IE에 탑재되며 Java 성공의 토대가 되었다.
- 지금은 JDK 9 모듈화 이후 java.desktop 모듈에 AWT, Java 2D(JDK 1.2부터 그래픽·이미징·텍스트·프린팅), Swing, javax.sound, ImageIO가 들어 있다. javax.sound는 수 GB짜리 MIDI 파일을 다룰 수 있어 아직 쓰는 사람이 있다.
- Java 2D는 데스크톱뿐 아니라 headless 서버의 렌더링과 프린팅에도 쓰인다.

### 애플릿 API 제거(JEP 504) [08:30]
- 제거 과정: JDK 9(2017) deprecated → JDK 11 appletviewer 제거 → JDK 17 forRemoval → JDK 24 Security Manager 영구 비활성화(sandbox 불가) → JDK 26에서 애플릿 API와 `JApplet`까지 제거.
- 브라우저 지원이 끝났고, 넓은 API 표면 때문에 sandbox 탈출을 막기 어려웠으며, dial-up 시절의 작은 다운로드라는 장점도 더 이상 의미가 없다.
- 대체 API는 없다. 단, 애플릿의 정적 오디오 클립 메서드를 대신하는 `SoundClip`을 추가했다. 애플릿 API가 계속 필요하면 JDK 25 LTS를 쓰면 된다.

### jpackage로 네이티브 배포 [14:53]
- JavaFX 패키저에서 시작해 JDK에 들어왔다. Windows EXE/MSI, macOS DMG/PKG, Linux RPM/DEB 설치 파일을 만들고, 설치와 제거 경험은 네이티브 앱과 같다.
- 데모: JDK jmod와 JavaFX jmod를 jlink로 합쳐 커스텀 런타임을 만들고, jpackage로 Swing과 JavaFX를 섞은 앱의 DMG를 생성해 설치했다.
- JDK 24부터 네이티브 코드를 쓰는 비JDK 라이브러리(JavaFX 등)는 경고가 나온다. `--enable-native-access`는 최종 사용자만 켤 수 있지만, jlink 시점에 launcher 옵션으로 넣을 수 있다.

### 새 컴포넌트 JDatePicker [22:14]
- SwingX 시절 이후 처음 추가되는 Swing 컴포넌트다. 내부와 client-libs 메일링 리스트의 비공식 설문에서 반응이 긍정적이었다.
- `java.time.LocalDate`를 반환한다. 날짜 범위 선택과 제약, 다양한 커스터마이즈, 팝업 또는 임베드 방식을 지원하고 look and feel, MVC, 국제화, 접근성 같은 Swing 관례를 따른다.
- 구성 요소는 선택된 날짜를 보여 주는 `JDatePicker`와 월 단위 뷰 `JCalendarPane`이다. `new JDatePicker()`에 change listener만 붙이면 쓸 수 있다. 3x4 그리드로 연간 달력 구성, 주차 번호 표시, 연동되는 시작·종료 picker 같은 데모를 SwingSet2에서 보였다(일부는 데모 중 회귀가 발견됨).
- JDK sandbox의 date picker preview 브랜치에서 개발 중이다.

### Project Wakefield: Wayland 지원 [31:47]
- Linux 배포판들이 X.org 세션을 없애면서 Wayland만 남았다. Wayland는 프로토콜 기반 그리기가 아니라 surface만 제공하고, 창 장식까지 클라이언트가 그린다. 이 방식은 오히려 Java 2D에 잘 맞는다.
- 1단계로 XWayland 호환 모드를 지원했다. `Robot`(이벤트 합성, 화면 캡처)이 compositor 정책 때문에 동작하지 않아 다시 구현했고 Java SE 명세도 바꿨다. JDK 21에 넣었고, maintenance JSR로 JDK 8과 11 등에도 백포트했다.
- 지금은 libwayland 기반 순수 Wayland 툴킷을 만들고 있다. JetBrains가 주도하고 Red Hat이 Linux 데스크톱 커뮤니티와의 연락을 맡는다. Wayland가 창 위치를 알려 주지 않는 점이 테스트와 앱 레이아웃에서 문제다. Vulkan 파이프라인이 먼저 들어올 수도 있다.

### 렌더링 파이프라인 현대화와 기술 부채 정리 [38:03]
- macOS는 deprecated된 OpenGL 대신 Metal 파이프라인을 쓴다. JavaFX의 D3D12 파이프라인이 거의 완성되어 JDK로 가져올 수 있기를 기대한다. Linux는 X11/XRender에서 Vulkan으로 옮겨 갈 계획이다.
- FFM: JNI 메서드가 1,500개 넘게 있어 전부 바꿀 수는 없다. OpenType 레이아웃 라이브러리 연동을 FFM으로 바꿨는데, Java 객체를 넘기는 upcall 바인딩 비용(특히 시작 비용)이 커서 Scoped Values로 컨텍스트를 전달하는 방식으로 풀었다. `sun.misc.Unsafe` 사용도 일부 걷어냈다.
- Security Manager 관련 코드 수백 곳을 제거했다. 애플릿용 내부 `AppContext` 제거와 finalizer 제거도 진행 중이며, macOS 일부와 javax.sound에 finalizer가 남아 있다.

### UI 테스트, 일상 업무와 향후 계획 [43:17]
- 수천 개 테스트가 있지만 원래 실패하는 테스트가 섞여 있어 6개월 릴리스 주기에 맞지 않았다. 내부 CI인 Mach 5에서 하루 수십 번 돌려도 안정적으로 통과하도록 다듬고 있다. 날씨 위젯이나 macOS 알림이 포커스를 빼앗아 테스트가 깨지는 일도 있다.
- 일상 업무는 호환성 유지, 치명적 버그 수정, 신규 플랫폼 대응, 성능, 서드파티 라이브러리 업그레이드다.
- 향후 계획: OpenType font variations, Wayland, D3D12, FFM 확대. Vector API를 이미징에 쓰고 싶지만 SE 모듈은 incubator 모듈에 의존할 수 없어서 Valhalla 이후 최소 preview가 되어야 가능하다.
- Q&A: jpackage로 Leyden AOT 캐시도 함께 패키징할 수는 있지만 배포 대상 시스템과 다르면 효과가 줄 수 있다. Swing 모델 API generics화는 과거에 호환성 문제로 중단되었고, 한다면 경우별로 선택적으로 해야 한다.

## 인상적인 포인트
- "JEP 504 would have been better if it was 404": 애플릿 제거 JEP 번호를 두고 한 농담이다. Phil은 1995년 애플릿 도입에는 관여하지 않았지만 2026년 제거에는 관여했다고 말했다.
- 데모에서 jlink와 jpackage 명령 두 개로 Swing과 JavaFX를 섞은 앱의 macOS DMG를 즉석에서 만들어 설치했다.
- Wayland 대응을 위해 `Robot`을 다시 구현하고 maintenance JSR로 JDK 8까지 백포트했다.
- IntelliJ가 25년 동안 Swing 기반이라는 사실을 Swing이 여전히 현대화되고 있다는 증거로 들었다.

## 실무 적용 포인트
- 아직 애플릿 API를 참조하는 코드가 있다면 JDK 26 이상으로 올리기 전에 제거하고, 배포는 jlink와 jpackage 네이티브 설치 파일로 바꾼다.
- JavaFX처럼 네이티브 코드를 쓰는 라이브러리를 번들한다면 jlink 단계에서 `--enable-native-access`를 launcher 옵션으로 넣어 경고를 없앤다.
- Linux 데스크톱 사용자가 있다면 XWayland 호환 모드 동작을 확인하고, Wakefield 저장소의 pure Wayland 브랜치로 미리 시험해 본다.
- 날짜 입력 UI가 필요하면 JDK sandbox의 JDatePicker preview를 빌드해 써 보고 client-libs-dev 메일링 리스트에 피드백을 보낸다.
