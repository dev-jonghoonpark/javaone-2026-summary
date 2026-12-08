---
index: 60
id: skc-nIFS-hs
title: "Java Together… The Power of You - JavaOne 2026 Community Keynote"
title_ko: "Java Together, 당신의 힘: JavaOne 2026 커뮤니티 키노트"
speakers: ["Nicolai Parlog (Oracle)", "Billy Korando (Oracle)", "Sharat Chander (Oracle)", "Heather Stephens (Oracle)", "Chad Arimura (Oracle)", "Jim Grisanzio (Oracle)", "Paul Bakker (Netflix)", "Simon Martinelli (Martinelli LLC)", "Zoran Sevarac (Deep Netts)", "Colt McNealy (LittleHorse)", "Brian Vermeer (Snyk, NLJUG)", "Mala Gupta (Delhi JUG)", "Bruno Souza (SouJava)", "Anton Arhipov (JetBrains)"]
type: keynote
category: keynote
tags: ["Community", "JUG", "Education", "learn.java", "AI Adoption", "Startups", "IntelliJ IDEA"]
tldr: "JavaOne 2026 3일차 라이브스트림이다. 프리쇼에서 커뮤니티에 들어온 계기를 나누고, 본 키노트에서 Java 교육과 학생 패널, AI 도구 도입 설문, Java를 택한 스타트업, JUG 리더 패널, IntelliJ IDEA 25주년을 차례로 다루며 'people first, technology second'를 강조했다."
---

## 개요

JavaOne 2026 셋째 날 라이브스트림은 두 부분으로 나뉜다. 앞쪽 약 35분은 Oracle Java DevRel인 Nicolai Parlog와 Billy Korando가 스튜디오에서 진행한 프리쇼다. 두 사람이 커뮤니티에 들어온 계기를 이야기하고, 월요일 스피커 디너에서 Java Champion과 연사들에게 같은 질문을 던진 인터뷰 영상을 틀고, dev.java의 JUG 지도 데이터로 JUG 위치 맞히기 게임을 한다. 뒤쪽 약 70분이 본 커뮤니티 키노트 "Java Together… The Power of You"다.

키노트는 Oracle의 Sharat Chander가 진행했다. 2025년 5월 23일의 Java 30주년과 25번째 JavaOne을 기념하며 "people first, technology second"라는 기조를 내세웠다. 이어서 다섯 꼭지가 이어진다. Java 교육(learn.java, 교육자 서밋, 대학생 패널), 현장 실시간 설문을 곁들인 AI 도구 도입 패널(Netflix의 Paul Bakker, Simon Martinelli), Java를 택한 스타트업 창업자 패널, Java User Group 리더 패널, 그리고 JetBrains Anton Arhipov의 IntelliJ IDEA 25주년 발표다.

키노트 전체를 관통하는 메시지는 기술보다 사람이다. 프리쇼에서 Nicolai는 연사들의 답변에서 기술이 거의 등장하지 않았다는 점을 짚었고, JUG 패널은 "커뮤니티는 AI가 줄 수 없는 것, 관계를 준다"는 말로 마무리했다. AI 이야기도 많았지만 결론은 결국 사람의 역량과 연결로 돌아갔다.

## 프리쇼: 두 진행자의 커뮤니티 입문기 [00:00]

Nicolai는 셋째 날이 마지막 스트레치이고, 그날 저녁 Ask the Architects 세션도 자기가 맡았다고 소개한다. 이번 스트림은 커뮤니티가 주제이고 30분쯤 뒤 아래층 키노트로 넘어간다. 두 사람은 서로를 "동료"라고 부르며 일부러 사이가 나쁜 척하는 농담을 주고받는다.

**Billy Korando의 이야기** [01:04]. 그는 Kansas City의 NIPR라는 회사에서 보험 규제(보험 자체가 아니라 보험을 규제하는 일)를 다루는 시스템을 만들었다. 회사 안 인맥만으로는 성장에 한계가 있다고 느껴 2010~2012년 무렵 지역 밋업에 나가기 시작했다. 거기서 만난 두 친구와는 지금도 매달 해피아워를 한다. 2012년쯤 처음 발표에 도전했는데 주제는 당시 업무에서 쓰던 Spring Web Flow였다. 개발자는 기술적인 사람들이니 농담 없이 기술만 이야기하자는 생각으로 준비했다가, 한 시간짜리 발표가 25분 만에 끝났고 내용도 아주 건조했다. 다행히 친구이자 지금의 Spring Security 리드인 Rob Winch가 현장에서 도와줬다. 나중에 Rob이 Kansas City에 Spring 중심 Java User Group을 새로 만들었고(기존 JUG는 활동이 끊긴 상태였다), Billy는 2015~2016년쯤부터 운영을 도우며 꾸준히 발표하다가 지금의 DevRel이 됐다. 그의 조언은 "꾸준히 나가라, 그리고 친구나 동료를 데려가라"다.

발표를 준비하면 업무에 필요한 부분만 알던 지식이 넓어진다는 점에도 둘은 공감했다. 말로 하거나 글로 써서 남에게 설명하려 하면 "내가 정말 이걸 아나?"를 확인하게 되고, 틀린 걸 발견하거나 배경을 더 배우게 된다. rubber duck debugging과 같은 원리다. Billy는 Mark Twain의 말로 알려진 "곤란을 겪게 만드는 건 모르는 것이 아니라 확실히 안다고 생각하지만 사실은 틀린 것"을 인용했다.

**Nicolai Parlog의 이야기** [07:19]. 수학과 아주 이론적인 컴퓨터 과학을 전공했고, 원래 진로가 잘 풀리지 않아 개발자가 됐다. 아는 게 없다고 느껴 이것저것 검색하다가 2011~2013년쯤 여러 블로그를 읽게 됐는데, 지금 돌아보면 그게 Java 커뮤니티와의 첫 접촉이었다. 특히 Lukas Eder의 블로그를 "재미, 정보, 실무적 광기가 같은 비율로 섞인" 글이라고 꼽았다. 2014년 말 블로그 codefx.org를 시작했고 2016년 3월 16일 첫 발표를 했다. Billy는 Java 9 모듈 시스템 발표를 준비할 때 JDK 팀의 공식 문서가 너무 어려워서 Nicolai의 블로그 글이 큰 도움이 됐다고 했다. 휴가 중에 모듈 시스템이 Java 9에서 빠질지도 모른다는 소식이 돌아서 100명 앞에서 할 발표를 걱정했던 일화도 꺼냈다. Nicolai는 그 시기에 모듈 시스템 책 집필 막바지였다. 긴 기간 중간 성과 없이 일하는 데 자신이 맞지 않는다는 걸 그때 깨달았다며, 책을 마무리하도록 도운 Jeanne Boyarsky에게 감사를 전했다. 블로그 글을 읽는 것만으로는 커뮤니티에 "있다"고 보기 어렵고, 블로그를 쓰고 발표를 하면서 소비자에서 기여자로 선을 넘었다고 정리했다.

## 연사 인터뷰 영상: 첫 접촉과 첫 기여 [11:25]

월요일 스피커 디너에서 Java Champion과 연사들에게 "Java 커뮤니티를 언제 처음 알게 됐나", "무엇을 첫 기여로 꼽나", "참여하려는 사람에게 무엇을 권하나"를 물은 영상이다. 답변은 다양했다.

- **처음 알게 된 계기**: 대학 시절 JavaOne 참석, Objective-C 커뮤니티가 사라져 리포팅 도구를 Java로 옮기면서, 우연히 Java 일자리를 얻었는데 회사 지인이 무료 컨퍼런스를 알려 줘서, 동료가 NLJUG에 가 보라고 전화해서(Brian Vermeer) 등. Dan Vega는 모두가 환영해 주는 분위기라 계속 머물게 됐다고 했다.
- **첫 기여**: 노스캐롤라이나의 Java Lobby에 쓴 기사, 바르샤바 JUG를 12년 가까이 운영(지금은 은퇴), 2011년 스위스 Bern에 JUG 창립(Simon Martinelli), 나중에 Devoxx Belgium이 된 컨퍼런스 조직 참여, Billy의 "정말 끔찍했던 Spring Web Flow 발표", 오픈소스 프로젝트의 오타 수정, 30년 전에 쓴 Java 책, ReportMill이라는 그리기 프로그램, Java 도구 제작, LinkedIn에 새 기능 소개 글 쓰기, NetBeans, 몇 주 전 머지된 LangChain4j PR 등.
- Nicolai는 인터뷰 당일이 자기 첫 JUG 발표로부터 정확히 10년째 되는 날(3월 16일)이었다고 밝혔다.
- **조언**: 우선 가서 참석하고 사람을 만나라, 컨퍼런스에서 사람들과 이야기하라, 큰 프로젝트에도 beginner-friendly 이슈가 있으니 오픈소스에 기여하라, JUG에 꾸준히 나가고 친구를 데려가라, "나 여기 있고 함께하고 싶다"고 말하는 것이 가장 쉬운 시작이다. Java 커뮤니티는 JUG, 컨퍼런스, unconference, 포럼, 뉴스레터를 갖춘 가장 열린 커뮤니티 중 하나라는 말도 나왔다.

## JUG 위치 맞히기 게임 [16:43]

![JUG Location Guesser: JUG 로고를 보고 지구본에 위치를 찍는 게임](../slides/60_skc-nIFS-hs/18m05s.jpg)

동료 Ana-Maria가 골라 준 JUG 10곳의 로고만 보고 지구본에서 위치를 맞히는 게임이다. Billy가 며칠 전 "vibe coding"으로 만들었고, 화면 제목 아래에는 "두 바보 Java DevRel이 JUG와 지리 지식을 뽐낸다"고 적혀 있다. 국경선조차 없는 지구본이라 일부러 웃기게 실패하려는 기획이었다.

- **Vigo JUG**: 로고의 산을 보고 Billy는 스칸디나비아, Nicolai는 안데스를 찍었다. 정답은 스페인 Vigo로, Billy가 약 2,000km, Nicolai가 약 9,000km 빗나갔다.
- **Helsinki JUG**: 표시된 정답 위치가 엉뚱한 곳이어서 위도와 경도가 뒤바뀐 것 같다는 결론이 났다. 데이터는 dev.java 커뮤니티 탭의 JUG 지도 레이어에서 가져온 것이라 Helsinki JUG 데이터를 고쳐야 한다고 했다.
- **Shenzhen JUG**: Billy가 홍콩 건너편이라고 정확히 짚었다.
- **Morocco JUG**: 순서를 바꿔 Billy가 Nicolai 대신 찍었는데 오타와 근처를 골라 16,000km나 빗나갔다. Morocco JUG는 DevOps Morocco 컨퍼런스도 운영한다.
- **"Jozi" JUG**: 동유럽이나 튀르키예를 찍었는데 남아프리카 Johannesburg 쪽이었다.
- **Melbourne JUG**: Billy는 Sydney를 찍었다가 Nicolai가 더 남쪽을 골라 점수를 얻었다.

결국 시간이 다 돼 4대 1 정도로 끝났다. 두 사람은 dev.java 커뮤니티 페이지에서 지역 JUG를 찾아보라고 권했다.

## 스튜디오 비하인드와 커뮤니티 참여의 사다리 [25:07]

수요일 아침 Nicolai가 찍은 비하인드 영상이 나온다. 스트림 스튜디오는 Oracle Conference Center(Redwood Shores)에 있으며 원래 Java용이 아니라 다른 용도로 지은 TV 스튜디오급 시설이다. 영상에는 진행을 맡은 David와 Java Playground 개발에도 관여하며 게스트 출입을 챙기는 Dennis가 나오고, 아직 사람이 없는 이른 아침 컨퍼런스장과 일출, 8시 30분 키노트를 준비하는 홀이 이어진다.

다시 스튜디오로 돌아와 두 사람의 첫 만남을 이야기한다. Billy에 따르면 2018년 IBM에 있을 때 네덜란드 J-Fall에 연사로 갔다가 스피커·참가자 디너에서 Nicolai를 만났다. Nicolai가 "맥주 마실 사람?" 하고 가서는 자기 것만 들고 돌아왔고, 둘의 "적대감"은 그때 시작됐다는 농담이다. Nicolai는 기억이 없다면서도 자기라면 그랬을 것 같다고 인정했다.

J-Fall은 NLJUG가 네덜란드 Ede의 영화관에서 여는 컨퍼런스다. 영화관은 음향과 좌석은 좋지만 모든 상영관이 동시에 비면 복도가 붐비고 자연광이 없는 게 단점이다. 다만 Ede의 영화관은 길게 뻗은 유리벽이 있어 빛이 잘 들고, 부스와 팝콘, "탄수화물과 지방의 온갖 조합"인 네덜란드 음식이 가득하다고 추천했다.

이야기는 커뮤니티 참여 단계로 이어진다. JUG에 참석하다가 JUG 운영을 돕고, 지역 컨퍼런스 조직까지 단계를 올라갈 수 있고, 그 과정에서 네트워크가 넓어진다. Billy는 회사 전체가 한꺼번에 정리될 때 가장 가까운 동료들도 동시에 구직 중이라 조직 밖 네트워크가 중요하다고 했다. Nicolai는 유럽에서도 일어나는 일이지만 미국 테크 기업처럼 직원을 "들이쉬고 내쉬는" 주기는 흔치 않다고 덧붙였다. 그는 인터뷰 영상 답변에서 기술이 거의 등장하지 않았다는 점이 흥미롭다고 했다. 기술은 다들 충분히 아는 전제이고, 놀라운 부분은 그 위의 인간성과 커뮤니티다. 그래도 기술 중심의 참여 방법도 중요하다고 했다. 코드를 쓰고, 같은 문제를 다루는 Discord 서버를 찾고, Reddit에 머무는 것도 길이다. 목요일 저녁에 "괴짜들과 어울리고 싶지 않은" 사람에게도 길은 많다는 말이었다.

## 키노트 오프닝: 30년, 25번째 JavaOne [35:41]

Sharat Chander가 Duke 인형을 객석에 던지며 시작한다. 개발자는 숫자로 움직이는 사람들이라며 숫자 몇 개를 꺼낸다. 2025년 5월 23일 Java가 30주년을 맞았고, 이번은 25번째 JavaOne이다. JavaOne은 Java 팀의 기술 혁신과 기업에 주는 비즈니스 가치를 보여 주는 자리지만, 근본적으로는 "당신"에 관한 자리라고 했다. 오늘은 커뮤니티, 참여, 협업을 축하하는 날이니 노트북은 덮고 휴대폰을 꺼내 에너지를 보여 달라고 했다. 기조는 "people first, technology second"다. 개발자의 동기와 목표, 가고 싶은 방향을 이해하려면 사람 대 사람으로 만나야 하고, 그래서 엔지니어링과 고객 대응 너머로 커뮤니티와 연결하는 데 시간을 많이 쓴다고 했다.

![Foundational programs to learn, share, and collaborate: JUG 360+, Oracle University 1M+, Java Champions 400+](../slides/60_skc-nIFS-hs/38m15s.jpg)

슬라이드는 배우고 공유하고 협업하는 기반 프로그램의 규모를 보여 준다.

- Java User Group: 360개 이상
- Oracle University(Java 인증 개발자): 100만 명 이상
- Java Champions: 400명 이상

Sharat는 Java가 알든 모르든 삶의 모든 부분에 닿아 있다고 말하고, 그 심장 박동을 강하게 유지할 중요한 영역으로 교육을 먼저 소개했다.

## Java 교육: learn.java와 교육자 서밋 [38:50]

Oracle 교육팀의 Heather Stephens는 이 커뮤니티가 똑똑하고 성취한 사람들이면서도 진솔하고 친절하며 호기심이 깊다는 점이 좋다고 했다. 그 정신이 AI와 빠른 혁신의 물결 속에서 교육자들과 함께 다음 세대를 modern Java로 이끄는 데 꼭 필요하다는 것이다.

커리큘럼 설계자인 Crystal은 지난 JavaOne에서 **learn.java**를 공개했다. 교사와 학생이 Java를 배우도록 돕는 사이트로, 튜토리얼과 영상, Java Playground를 이용한 임베디드 연습 문제가 늘었고, 무엇보다 매일 쓰는 학생과 교사 수가 늘었다. College Board와 협력해 Java로 진행되는 AP Computer Science A 과정을 가르칠 교사를 더 많이 교육했고, College Board는 데이터 사이언스와 머신러닝 테마의 실습(lab) 모음을 새로 냈다.

이번 주 월요일에는 고등학교와 대학 교수진 16명과 하루 종일 **Educator Summit**을 열었다. 교수진은 Java의 새 기능에 관심을 보이면서 우려와 필요한 지원도 이야기했고, 팀은 교육계와 산업계를 잇는 열린 대화가 얼마나 중요한지 다시 확인했다. 팀원 몇 명은 Oracle 캠퍼스 안의 D-Tech High School을 방문해 학생들의 수상 경력 로봇을 구경했다. 다음 단계는 학생에게 직접 즐거움과 창의성을 전하는 일이고, 이를 위해 Sophie가 팀에 합류했다. Sophie는 Java가 세계에서 가장 강한 언어 중 하나이고, AI를 점점 더 쓰는 시대에 언어가 적응하는 모습이 신선하다고 했다. 자신도 Java로 커리어를 시작했으며 다음 세대에게 Java가 어떤 의미일지를 함께 써 나가겠다고 했다.

## 대학생 패널 [44:09]

![대학생 패널: Stanford, UC Berkeley, Northeastern, Boise State, Santa Clara 학생들](../slides/60_skc-nIFS-hs/44m30s.jpg)

올해 JavaOne에는 대학생 30명이 참가했다. 패널은 학생들이 직접 기획했고 Stanford 4학년 Piper가 진행했다. 각자 이름, 학교, 첫 Java 프로젝트, AI 시대의 미래를 한 단어로 소개했다.

| 이름 | 학교 | 첫 Java 프로젝트 | 미래를 표현하는 한 단어 |
|---|---|---|---|
| Andrew | UC Berkeley 4학년 | 제1형 당뇨 연구 | fun |
| Rebecca | Northeastern 석사 | 로마 숫자 변환기 | collaborative |
| Jared Guidry | Boise State 석사 | JavaFX로 만든 드론 웨이포인트 거리·시간 계산기 | supercalifragilisticexpialidocious |
| Rohit | Santa Clara 석사 | 식료품 청구·재고 관리 시스템 | creative |

**Java를 배우며 세계관이 어떻게 바뀌었나.** Rebecca는 처음에 Java가 까다롭고 장황하게 느껴졌지만, 학부에서 공부한 라틴어와 고대 그리스어가 떠올라 곧 좋아하게 됐다고 했다. 처음엔 결점이나 불편함으로 보이던 것이 사실 그 대상의 힘이고 전체를 완성하는 요소라는 것, 그래서 두 번 생각하고 더 가까이 들여다보는 법을 배웠다는 것이다. 곧 졸업하는 Andrew(역시 고전학을 공부했다)는 4년간 컴퓨터 과학을 공부한 의미를 생각해 보니, for 루프를 쓰는 법이 아니라 세상의 무한한 복잡성을 직관적이고 즐겁게 다루는 법, 배우는 법을 배우는 것이었다고 했다. Rebecca는 Java가 복잡한 아이디어와 패턴을 명확히 정의하고 컴포넌트 사이의 관계를 만드는 데 도움이 된다고 덧붙였다.

**어떤 문제에 기술을 쓰고 싶나.** Jared는 CS 전에 항공을 공부했고 산불 진화, 특히 항공 진화에 관심이 있다. 공중 비행체 두 대와 지상 차량 한 대가 컴퓨터 비전으로 통제 화입(controlled burn)을 삼각측량해 불이 번질 방향을 예측하는 알고리즘을 만드는 연구 논문을 읽었다고 했다. 요약하면 "숲에서 놀고, 컴퓨터를 만지고, 하늘을 보고, 불을 붙이고 싶다." Rohit은 사이버보안이 모든 일의 일부라며 그 분야에 기술을 쓰고 싶다고 했다. AI가 개발자와 QA를 돕는 만큼 보안 분석가에게도 AI와 머신러닝으로 생산성을 높인 도구가 필요하다는 것이다. 최근 강화학습 프로젝트에서 소규모 기업 네트워크를 모사한 환경을 공격하는 에이전트를 만들어 모델과 설정별로 네트워크 전체에 얼마나 침투하는지 비교했다고 소개했다.

마지막은 단어 연상 라운드였다. Forestry → computer vision, Curiosity → education, Rhythm → movement, Food → Indian spice, Garbage → collection, Aviation → sky, Berkeley → "better than Stanford", Humanities → classics, Coffee → energy, Cipher → protect, LLMs → evil, Compiler → computers, Virtual thread → fast, Java → love.

Sharat는 처음 Java라는 이름을 들었을 때 커피만 떠올랐지만 지금은 훨씬 큰 의미라고 했다. 생태계와 커뮤니티 규모를 1,000만~1,200만 명으로 보지만 원은 더 넓힐 수 있으니 새 학생과 개발자를 환영하는 것이 모두의 책임이며, learn.java가 그 통로라고 강조했다.

## AI 도구 도입 설문 패널 [53:34]

Sharat는 AI를 "action items", 즉 할 일 목록에 일을 더하는 것으로 알았다는 농담으로 다음 꼭지를 연다. 이번 주에는 Java가 AI를 가능하게 하고 AI가 Java를 가능하게 하는 기술적 측면을 다뤘지만, AI가 사람에게 어떤 영향을 주는지도 이해해야 한다는 것이다. Java DevRel 두 명이 진행을 맡고 AhaSlides로 현장과 온라인 시청자에게 실시간 설문을 받았다. 게스트는 Netflix 스태프 소프트웨어 엔지니어 Paul Bakker와, 컨설턴트로 스위스 대기업들의 내부를 들여다보는 Simon Martinelli다.

**Q1. 코딩에 AI를 얼마나 자주 쓰나** [56:48]. Martinelli는 결과 분포가 자기 고객사 현실과 비슷하다고 했다. 회사 규모와 업종, 성숙도에 따라 천차만별이다. 아직 AI 도구 사용이 금지된 곳도 있고, 하루에도 여러 번 쓰는 곳, 이미 agentic AI 프로세스를 갖춘 곳도 있다. 특히 업종 차이가 크다. Bakker는 Netflix 개발자는 자신을 포함해 거의 매일, 또는 늘 쓴다고 했다("가끔 잠은 잔다"). 회사가 "실험하고, 배우고, 가장 잘 쓰는 법을 찾으라"고 독려한다.

![AhaSlides 설문 "I find AI most useful for" 화면](../slides/60_skc-nIFS-hs/58m05s.jpg)

**Q2. AI가 가장 유용한 곳(6개 중 3개 선택)** [57:50]. 선택지는 Understanding code, Writing code, Refactoring, Implementation choices, Documentation, Testing/bug fixing이었다. 캡처된 화면은 투표 초반이라 Understanding code, Documentation, Testing/bug fixing이 각각 33.33%로 나와 있다. 진행자 한 명은 사실 전부 다 쓴다고 했다. 동료 Ana-Maria가 "멍청한 자기 버그를 4시간씩 찾아 헤맨 게 언제였냐"고 물었을 때 AI 덕분에 그런 일이 거의 없어졌다는 걸 깨달았고, 버그가 생겨도 AI가 쓴 것처럼 AI에게 화를 낼 수 있다는 농담도 했다.

- Martinelli: "전부 다." 매일 쓰고 마지막으로 직접 코드를 쓴 게 언제인지 모르겠다(아마 1년 전). AI 주도 개발을 하고 있으며 고객사에 agentic 워크플로 도입을 컨설팅한다. 소프트웨어 엔지니어뿐 아니라 요구사항 엔지니어나 프로덕트 오너도 문서 작업에서 큰 이득을 본다.
- Bakker: 기능을 더 빨리 쓰는 건 당연하고, pair programming 도구처럼 아이디어를 주고받고 다른 방법을 검토하며 더 나은 해법을 찾게 해 준다. 결국 일의 대부분은 자신이 하더라도 결과물이 더 좋아진다. 그가 특히 기대하는 건 대규모 마이그레이션이다. Netflix는 Claude Code 같은 도구로 Spring Boot 3에서 4로의 마이그레이션을 에이전트에게 맡긴다. 아무도 하고 싶어 하지 않는 일인데, 마이그레이션이 성공하면 main에 머지하고 프로덕션에 배포하며 사람은 그 코드를 건드리지 않는다.
- AI가 한 일이 맞다는 걸 어떻게 확신하냐는 질문에 Bakker는 좋은 테스트 스위트와 canary가 그 어느 때보다 중요하다고 답했다. main에 머지해도 프로덕션이 깨지지 않는다는 확신을 주는 시스템에 이미 많이 투자해 뒀고, 이제 그걸 활용해 AI가 만든 마이그레이션까지 배포하며 더 빨리 움직인다.

**Q3. AI 도구를 쓰면 생산성이 어떤가** [60:59]. 선택지는 덜 생산적, 비슷, 그리고 여러 단계의 "더 생산적"이었다. 진행자는 다른 컨퍼런스에서 누군가 "AI로 30배 생산적이지만 30배 더 화가 난다"고 한 말을 소개했다. Martinelli는 기분이 좋다고 했다. 전에는 못 하던 다른 언어나 도구도 다룰 수 있게 됐다. 다만 생산성은 코딩만이 아니라 요구사항과 명세 단계까지 포함하는 문제라 몇 배라고 말하기는 어렵다고 했다. Bakker는 더 흥미로운 부분에 집중할 수 있어서 즐겁다고 했다. 설문 결과 약 45%가 2배 이상 생산적이라고 답했다. 진행자는 기계어와 어셈블리에서 고급 언어로, 프레임워크로, 이제 코딩 어시스턴트로 도구가 진화할 때마다 생산성이 올랐지만, 도구를 익힌 숙련된 사람이 늘 더 필요했다는 점은 변하지 않았다고 정리했다.

**Q4. 코드 생성이 commodity가 되면 개발자를 무엇이 구분하나** [63:04].

- Bakker: 코드를 많이 쓸수록 유지보수 가능한 코드가 중요해진다. 이제 모두가 코드를 더 많이 생산할 테니, 시스템이 미래에 어떻게 성장할지 생각하며 설계하고 아키텍처를 잡는 능력, 그리고 프로덕션에서 규모 있게 운영하고 성능을 고려하는 능력이 차이를 만든다.
- Martinelli: 코딩이 아니라 요구사항부터 프로덕션까지 솔루션을 만드는 능력이 중요해진다.
- 진행자의 요약: "Less code monkeys, more builders of systems."

## Java를 택한 스타트업 [65:07]

Sharat는 판다 그림 생성이 선택지에 없어 아쉽다는 농담 뒤에, AI는 개발자가 받아들일 또 하나의 도구이고 Java와 AI가 만난 지금이 생태계 정렬에 딱 맞는 시점이라고 했다. 핵심은 적응력이다. 기업만이 아니라 스타트업도 Java를 택해 더 빠르게 나아가고 있다며 Developer Relations VP Chad Arimura를 소개했다. Chad는 Oracle에 오기 전 17년간 스타트업 창업자였고, 큰 회사에 9년이나 있을 줄 몰랐지만 Java 팀과 커뮤니티가 좋아서 시간이 금방 갔다고 했다.

패널은 세 명이다.

- **Mandeep**(자막상 회사명 "Pump Up"), CTO이자 공동 창업자: 비기술 업무 사용자가 내부 도구를 쉽게 만드는 enterprise-first 로우코드 플랫폼이다. 이미 기술팀 밖에서 로우코드가 쓰이지만 프로덕션에 올리기 어렵고 안에 뭐가 들었는지 모른다는 문제를 푼다. 명세부터 배포, 유지보수까지 거버넌스와 보안을 갖추고 인프라팀이 만족하는 방식으로 제공한다.
- **Zoran Sevarac**, Deep Netts 공동 창업자 겸 CEO, Java Champion, AI·소프트웨어 공학 교수: Java 개발자에게는 AI 개발을 단순하고 빠르게 해 주고, 기업에는 AI를 안전하고 확장 가능하게 통합하게 해 주는 Java 네이티브 AI 개발 플랫폼이다.
- **Colt McNealy**, LittleHorse 창업자 겸 CEO: 오픈소스 회사다. infrastructure as code처럼 "business as code"로, Java로 비즈니스 로직을 높은 수준에서 작성하면 여러 서비스와 시스템에 걸쳐 오케스트레이션해 준다(마케팅 때문에 "마이크로서비스와 에이전트"를 거버넌스한다고 말해야 한다는 농담과 함께). 플랫폼 코어 전체가 Java다.

**왜 Java인가.** Chad는 며칠 전 기자가 "기업이 Java를 고르는 건 알겠는데 스타트업이 왜?"라고 묻기에 목요일에 오라고 했다고 소개했다.

- Mandeep: 첫 스타트업은 Haskell을 썼는데 생태계와 커뮤니티가 없었다. 이후 Python으로 만들었는데 서버 한계에 부딪히자 "완전히 무너졌다"(Chad가 한 번 더 말해 달라고 했다). Java는 큰 생태계, 훌륭한 도구, 배포와 런타임 역량, 요즘의 뛰어난 성능이 딱 맞는 지점이었다.
- Zoran: 미션 크리티컬하고 확장 가능한 애플리케이션에서의 기술적 이점, 그리고 Java 위에서 돌아가는 거대한 비즈니스 생태계라는 사업 기회 두 가지다.
- Colt: 집에 가서 공짜 저녁을 얻어먹으려면 .NET을 쓸 수 없었다(아버지가 싫어하셨을 것). 농담을 빼면 Java는 성능이 좋고, 지연 시간이 낮아야 하는 미션 크리티컬 프로세스를 오케스트레이션하므로 런타임 성능을 Oracle에 맡길 수 있다는 점이 좋다. 커뮤니티가 크고, 언어 구조상 Python이나 .NET보다 큰 애플리케이션을 쓰기 쉽다.

**최근 릴리스에서 활용한 기능.** 6개월 주기 릴리스가 17번째에 이른 시점의 질문이다.

- Mandeep: 함수형 배경이 강해서 data-oriented programming이 가장 반갑다. 코드 대부분이 record, sealed interface, switch이고, exhaustive pattern matching 같은 컴파일 타임 검사 덕분에 "컴파일되면 맞다"고 믿을 수 있는 지점을 목표로 한다.
- Zoran: Project Panama의 Foreign Function & Memory API와 Vector API를 쓴 Deep Netts 최신 릴리스가 돌파구였다. 현대 AI 워크로드를 막던 연산 성능 문제를 Java 플랫폼이 공식적으로 해결했다고 본다. 플랫폼 팀은 할 일을 했고, 이제 생태계와 개인, 기업이 함께 발전시킬 차례라며 참여를 요청했다.
- Colt: "conference-driven development"를 했다. 작년 키노트를 보고 팀에 virtual thread가 괜찮아 보인다고 했고, 이벤트 처리와 요청 처리 쪽을 몇 달씩 리팩터링하는 대신 virtual thread와 Generational ZGC를 적용했다. 그 결과 soak test의 **P99 지연 시간이 약 300ms에서 150ms 미만으로** 줄었는데 들인 노력은 아주 적었다. "그러니 JavaOne에 계속 오라"고 했고, Chad는 시킨 말이 아니라고 덧붙였다.

**AI가 개발과 go-to-market을 어떻게 바꿨나.**

- Mandeep: 처음엔 대화형으로 쓰다가 지금은 완전한 코딩 에이전트로 넘어갔다. 별도 git worktree에서 여러 에이전트를 백그라운드로 돌려 작은 팀으로는 불가능했던 양의 일을 한다. 다만 계속 지켜봐야 하고, AGENTS.md 같은 에이전트 설정과 구조를 잘 갖추고 모두 체크인해야 한다. 그래도 출시 속도가 엄청나게 빨라졌다.
- Zoran: 시장 조사부터 자료, 예제, 문서 생성까지 모든 단계에서 AI를 쓴다. 다만 IP 보호를 위해 핵심 기능 개발에는 쓰지 않는다. 예제와 use case 솔루션을 만들 때 ChatGPT가 Deep Netts 기반 솔루션을 어떤 도메인이든 잘 만들어 낸다는 걸 발견했다.
- Colt: 직접 쓰기보다 고객이 AI를 쓰도록 돕는 데 시간을 더 썼다. 고객 접점 프로세스의 에이전트에게 백엔드 쓰기 권한을 통째로 주지 않고, 내릴 수 있는 결정에 가드레일을 두고 그 결정에 따라 행동하게 하는 orchestrator 패턴이 효과가 컸다. 문서는 상당 부분 AI가 쓴다고 털어놓았다.

**예비 창업자에게.** Mandeep은 사용자와 대화하라고 했다. 기술을 만드는 사업이 아니라 사용자 문제에 해법을 주는 사업이고, 컨퍼런스 발표보다 사용자와 보내는 시간이 중요하다. Zoran은 솔루션의 비즈니스 가치와 기술 기능이 그 가치에 어떻게 연결되는지 이해하라고 했다. Colt는 나보다 똑똑한 사람을 뽑아 동기를 부여하라, 그래야 무대에서 발표하는 동안 버그가 고쳐진다고 했다. LittleHorse는 이번 주 화요일에 1.0.0을 출시했고 GitHub의 littlehorse-enterprises/littlehorse에서 볼 수 있다.

## Java User Group 리더 패널 [76:53]

Sharat는 스타트업 창업자나 직원을 아는 사람이라면 아는 것을 전하는 것이 우리 책임이라며 Java Relations 팀의 Jim Grisanzio를 소개했다. 패널은 NLJUG의 Brian Vermeer, Delhi JUG의 Mala Gupta, SouJava의 Bruno Souza다. 시간은 8분이었다.

Bruno가 객석에 묻는다. 사용자 그룹 회원은? JUG에서 발표를 보거나 영상으로 배운 적이 있는 사람은? 커뮤니티 리더는 일어나 달라. 일어선 리더들에게 박수를 청하고 "우리는 여러분을 대표해 여기 있을 뿐"이라고 했다. Jim은 많은 사람이 참여하고 있지만 전부는 아니니 서로 배울 게 있다고 정리했다.

- **평평한 운동장**(Mala): Delhi JUG에는 학생부터 시니어 개발자, CTO, CEO까지 있지만 밋업에서는 모두 동등하다. 학생과 CEO가 같은 테이블에서 하는 일을 이야기하고, CEO가 학생에게 배우기도 한다. 대가를 바라지 않고 맺은 연결이 가장 좋은 연결이다. CEO가 팀원을 뽑을 때 누구를 떠올리겠는가? JUG에서 이야기한 그 학생이다.
- **지식의 양방향 흐름**(Brian): 시니어가 가르치고 주니어가 배우기만 하는 게 아니라, 시니어도 주니어의 새 관점에서 기술적으로 배운다. 지식이 계속 오가는 것이 사용자 그룹의 힘이다.
- **커리어**(Bruno): 연구에 따르면 일자리의 75% 이상이 추천으로 채워진다. JUG에 참여하고, 발표하고, 지식을 나누고, 운영을 도우면 눈에 띄게 되고, 누군가 당신이 아는 것을 찾을 때 다른 사람이 아니라 당신을 찾는다. 그리고 좋은 일자리를 얻으면 그 자리에서 더 성장한다.
- **JUG가 운영하는 컨퍼런스**: Jim은 Duke's Corner 팟캐스트에서 많은 JUG 리더를 인터뷰했는데, 처음엔 작던 JUG들이 이제 수천 명 규모의 컨퍼런스를 연다고 했다. Brian에 따르면 NLJUG는 회원이 5,000~6,000명이고 매년 컨퍼런스를 두 번 연다. 성장 자체보다 "누구를 위한 것인가"가 중요하다. NLJUG는 전국 단위의 일반 대중을 대상으로 하고 Amsterdam, Utrecht 같은 도시 JUG는 지역 대중을 대상으로 하며 서로 협력한다. Mala는 인도 JUG들이 함께 새 개발자 컨퍼런스 **Java First**를 시작했다고 했다. 조직, 연사, 참가자를 모두 JUG들이 함께 꾸리며 작년에 1,000명 이상이 참가했다.
- **경쟁이 아닌 협력**: Brian은 예를 들어 Venkat이 J-Fall에 오면 지역 JUG들에게 알려서 그 전후로 밋업을 열 수 있게 한다고 했다. Bruno는 지금 미국 JUG 10곳을 도는 투어 중이고 유럽 JUG도 많이 다녔다. 브라질에서는 Venkat과 15일 동안 JUG 12곳을 돌았고, Java 외 커뮤니티까지 50개 이상이 함께하는 행사, 8개 커뮤니티가 동시에 여는 행사도 있다. Jim은 라틴아메리카 JUG 7~8곳이 교육 프로그램을 함께 만들고 있다고 덧붙였다.
- **멘토십**: Brian은 신입도 기존 회원만큼 중요하니 우선 환영해야 하고, 커뮤니티를 키우는 좋은 방법이 멘토십이라고 했다. 발표하는 법, 지식을 나누는 법을 알려 주고, 글쓰기 등 각자 잘하는 공유 방식을 찾도록 돕고, 소프트 스킬로 커리어를 넓히도록 돕는다. Bruno는 JavaOne에서도 mentorship hub를 운영 중이라 하루 종일 커리어 상담을 하고, 키노트 직후 커뮤니티 빌더를 위한 세션이 있다고 안내했다.

**Java 커뮤니티는 나에게 무엇인가.**

- "커뮤니티에 들어가 배워라. 나는 그렇게 일자리를 얻었다."
- Mala: 2013년 처음 책을 낸 저자로 Delhi JUG 활동을 시작했고, 덕분에 연사 커리어를 시작해 전 세계 리더들과 연결됐으며 Java Champion이 됐다. 그 사람들을 "확장된 Java 가족"이라 부른다.
- "Community's going to give you the thing that AI is not going to give you, relationships."
- Bruno: "해방(liberation). 나에게 Java 커뮤니티는 개인적 해방이다."

## IntelliJ IDEA 25주년 [86:19]

JetBrains DevRel Anton Arhipov는 IntelliJ 팀과 일하며 20년 넘게 사용자였다. 올해 IntelliJ IDEA가 25주년을 맞아, 커뮤니티가 함께 만든 도구의 이야기를 나누러 나왔다.

**출발과 기술 기반.** 2000년 프라하의 개발자 셋은 당시 Java 도구에 불만이 있었다. Java는 다섯 살이었고 도구는 그럭저럭 동작했지만, 그들은 개발자가 코드를 생각하는 방식대로 코드를 이해하고 추론하는 도구를 원했다. 1년 뒤 첫 릴리스가 나왔고 첫 제품명은 기능을 그대로 드러낸 "IntelliJ Renamer"였다. 2001년에 코드베이스 전체에서 메서드 이름을 바꾸는 건 진짜 새로운 기능이었고, rename은 지금도 가장 중요한 리팩터링이다. 첫 빌드는 Java Swing으로 만들었고 25년이 지난 지금도 같은 기반의 Swing이다. 놀라는 사람이 많지만 그동안 디자인 트렌드를 계속 따라왔다.

![초기 IntelliJ IDEA(2.0.3) 화면과 아카이브 저장소 github.com/CrazyCoder/intellij-idea-archive](../slides/60_skc-nIFS-hs/88m30s.jpg)

옛 빌드는 GitHub(https://github.com/CrazyCoder/intellij-idea-archive)에 보관돼 있다. Anton은 찾을 수 있는 가장 오래된 버전이 1.0.3이라고 했다.

- 2009년 코어를 오픈소스로 공개했다. 이 코어가 PyCharm, PhpStorm, WebStorm, Rider(.NET), CLion(C++) 등 다른 IDE의 기반이 됐고, 커뮤니티가 이를 바탕으로 만든 제품도 있다.
- JetBrains의 OpenJDK 빌드인 **JetBrains Runtime**에는 Dynamic Code Evolution VM이 들어 있어 향상된 hot swap을 제공한다. 클래스에 메서드나 필드를 추가하고 구조를 바꿔도 반영되는, 개발 시점의 큰 편의 기능이다.

**언어 지원: 따라가는 게 아니라 앞서 간다.**

- Java 8(람다와 스트림)은 출시 2년 전인 2012년 IntelliJ IDEA 12부터 지원했다. Java 8이 나왔을 때 이미 익명 클래스를 람다로 한 번에 바꿀 수 있었다. 문법 색칠이 아니라 의미를 깊이 이해해 리팩터링, 검사, 분석을 제공한다는 뜻이다.
- 아직 GA가 아닌 Project Valhalla의 value class도 이해한다. 슬라이드 예시는 value class를 동기화에 쓰면 경고하는 inspection이었다. IDE가 언어를 따라간 게 아니라 언어가 채택되도록 도왔다는 것이 Anton의 표현이다.
- 디버거는 virtual thread를 지원해 stack trace를 구조화된 뷰로 보여 준다. 예전엔 스레드가 수십 개였다면 이제 수천 개라 이 기능이 중요해졌다.
- 며칠 전 출시된 Java 26은 작년 11월부터 지원했고, Java 27 early access도 이미 IntelliJ IDEA에서 받을 수 있다.

**프레임워크와 생태계.** Spring, Hibernate, Micronaut, Quarkus 등 프레임워크를 이해하는 도구를 만든다. Maven 4는 정식 출시 전에 지원했고, Gradle, Docker, Kubernetes, 테스트 스택의 모범 사례 지원도 진행 중이다. Spring debugger는 7개월 만에 30만 다운로드를 기록했다. 개발자들이 런타임에 프레임워크가 실제로 무엇을 하는지 보고 싶어 한다는 증거라고 했다. 코드 바로 옆에서 bean과 속성, 프레임워크가 관리하는 트랜잭션 로직까지 들여다볼 수 있다. JetBrains는 JCP Executive Committee에 참여하고 JDK에 커밋하며, 상용 벤더지만 JUG, Java Champions 프로그램, 교육자에게 라이선스를 제공한다. 2017년부터는 ICPC(국제 대학생 프로그래밍 대회)를 후원한다.

**AI와 에이전트.** JetBrains는 25년간 코드 이해와 리팩터링 같은 결정적(deterministic) 도구를 만들어 왔다. Anton은 IDE 없는 에이전트는 확률로 움직여 예측하기 어렵고, 에이전트 없는 IDE는 생산적이지 않다고 했다. 그래서 IDE의 결정적 기능을 에이전트에게 열어 준다. 에이전트가 날 텍스트 대신 구문 트리, 리팩터링, inspection에 접근해 추측 없이 자기 작업을 검증할 수 있게 한다는 것이다. Zed와 함께 **Agent Client Protocol**을 공동 개발해 원하는 에이전트를 IDE에 연결할 수 있게 했다. 로컬 모델이든 프런티어 모델을 쓰는 클라우드 제공자든 고를 수 있고, 언어와 프레임워크도 가리지 않으며, 과정에 대한 결정적 제어는 유지된다.

**배포 정책.** 작년에 무료판과 상용판을 하나의 배포판으로 합쳤다. 여전히 오픈소스냐는 질문에 Anton은 그렇다고 강조했다. 무료 버전에 오히려 더 많은 도구를 넣었고, 구독은 프레임워크 도구, 데이터베이스 도구, 엔터프라이즈 프레임워크, 고급 AI 기능에 적용된다.

![The next 25 years: Community collaboration, Shared responsibility, Long-term commitment](../slides/60_skc-nIFS-hs/98m05s.jpg)

**다음 25년.** 변하지 않을 것으로 세 가지를 들었다. Java 플랫폼에 대한 초기 피드백 루프를 만드는 커뮤니티 협업, Java의 미래에 대한 공동 책임, 그리고 장기적 헌신이다. JetBrains는 외부 투자를 받지 않은 자기 자본 회사라 앞으로도 그럴 것이라고 했다.

**하나 더.** AI 에이전트를 만들며 생긴 부산물인 에이전트 개발 프레임워크 **Koog**를 오픈소스로 공개했다. AI observability, 워크플로, 내장 fault tolerance, 비용 최적화 가시성을 갖췄다. 25년간 회사와 제품이 겪은 도전을 담은 다큐멘터리도 최근 공개했다.

## 마무리 [100:06]

![키노트 출연자 전원이 무대에 오른 마지막 장면](../slides/60_skc-nIFS-hs/103m45s.jpg)

Sharat는 Duke와 함께 다시 무대에 올랐다. 이제 교육은 온라인에서 시작하니 긴 콘텐츠와 짧은 콘텐츠를 모두 제공하는 것이 Java 관리자로서의 책임이고, 그 학습 자료를 만드는 개발자 애드보커시 팀에 감사한다고 했다. 다만 콘텐츠는 출발점이고 연결하고 협업하고 공유하는 곳은 커뮤니티다. JUG는 남극을 뺀 모든 대륙에 있다며 남극에 JUG를 만들 용감한 사람을 찾았고, 스위스부터 브라질까지 JavaOne에 온 JUG들과 독립 개발자로서 세계를 다니며 Java를 알리는 Java Champions에게 박수를 청했다. 다른 Java 컨퍼런스들이 JavaOne에 함께한 것도 반겼다. "이건 경쟁이 아니다. JavaOne은 기술과 커뮤니티를 축하하는 플래그십 자리이고, 전 세계 컨퍼런스가 Java를 지역에서 접할 수 있게 하는 것이 중요하다." 이 일은 영감(inspiration)이 아니라 땀(perspiration)으로 이뤄진다며 교육팀과 프로그램팀에 감사를 전했다. 마지막으로 DevRel 팀, 패널, 학생, 스타트업, JUG 리더 등 출연자 전원을 무대로 불러 JavaOne 티셔츠를 객석에 던지며 키노트를 마쳤다.

## 정리

- 프리쇼와 패널 전반에서 Java 커뮤니티에 들어온 계기로 기술보다 사람(밋업에서 만난 친구, 권해 준 동료, 블로그 저자)이 꼽혔다. 시작은 꾸준히 참석하고 친구를 데려가는 것이며, 발표와 블로그와 오픈소스 기여로 단계를 올릴 수 있다. 지역 JUG는 dev.java 커뮤니티 탭의 지도에서 찾을 수 있다.
- 발표 준비는 아는 줄 알았던 지식을 검증하고 넓히는 가장 좋은 학습 방법이다. 첫 발표가 망해도 커리어는 거기서 시작될 수 있다.
- AI 도구 도입은 업종과 회사에 따라 편차가 크다. Netflix는 Claude Code로 Spring Boot 3→4 마이그레이션을 에이전트에게 맡기는데, 이를 가능하게 하는 건 탄탄한 테스트 스위트와 canary 배포다. 코드가 흔해질수록 유지보수성, 아키텍처, 프로덕션 운영, 요구사항부터 배포까지 솔루션을 만드는 능력이 개발자를 구분한다.
- 스타트업도 생태계, 성능, 대규모 코드베이스 관리 때문에 Java를 고른다. data-oriented programming, Panama FFM/Vector API, virtual thread와 Generational ZGC(P99 약 300ms → 150ms 미만) 같은 최신 기능은 적은 노력으로 실제 효과를 낸다.
- JUG는 학생과 CEO가 같은 테이블에 앉는 곳이고, 일자리의 상당수가 추천으로 채워지는 만큼 커리어 안전망이다. JUG끼리는 경쟁이 아니라 연사 투어와 공동 컨퍼런스로 협력한다.
- IntelliJ IDEA는 25년간 언어 기능을 GA 전에 먼저 지원해 왔고, 앞으로는 구문 트리, 리팩터링, inspection 같은 결정적 기능을 AI 에이전트에게 열어 주는 방향(Agent Client Protocol, Koog)으로 간다.
