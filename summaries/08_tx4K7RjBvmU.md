---
index: 8
id: tx4K7RjBvmU
title: "What's Going Wrong with My JVM?! A Guide to First-Time Failure Diagnosis"
title_ko: "내 JVM에 무슨 일이?! 최초 장애 진단 가이드"
speakers: ["Sandra Payne (Oracle)"]
type: talk
category: observability
tags: ["GC Log", "G1", "Heap Dump", "Eclipse MAT", "hs_err", "OutOfMemoryError", "Troubleshooting"]
tldr: "장애가 처음 났을 때 재현 없이 원인을 찾도록 저비용 진단 데이터를 상시 켜 두고, GC 로그·힙 덤프·HotSpot fatal error 로그로 Java 힙 메모리 문제를 분석하는 법을 보여준 세션."
---

## 한눈에 보기
Oracle Java 지원팀의 메모리 리드 Sandra Payne은 "한 번 난 장애는 재시작하면 사라진다"는 기대와 달리 대개 악화된다며, 최초 장애(first-time failure) 시점에 이미 진단 데이터를 확보해 두는 것이 핵심이라고 강조한다. 운영 환경에서도 성능 영향이 거의 없는 상시(always-on) 진단 옵션을 미리 켜 두면 재현 없이 바로 조사를 시작할 수 있다. 세션은 Java 힙 메모리 문제에 초점을 맞춰 G1 GC 로그 읽기와 시각화 패턴, Eclipse MAT를 이용한 힙 덤프 분석, HotSpot fatal error 로그(hs_err) 1차 검토 절차를 실제 예제로 따라간다. 결론은 각 데이터에서 무엇을 봐야 하는지 미리 익혀 두면 새벽 2시 장애에도 자신 있게 원인을 좁힐 수 있다는 것이다.

## 주요 내용
### JVM을 장애 진단에 대비시키기 [01:03]
- 대부분의 엔터프라이즈 애플리케이션과 운영 환경에 권장하는 4가지 always-on 진단 설정 제시(성능 영향은 거의 없고 진단 가치는 큼). 미리 켜 두면 문제 재현이 필요 없음
- 문제가 생기면 진단 데이터와 함께 배경 정보(변경 이력, 유지보수 기록, 관련 담당자 등)를 즉시 수집. 배경 정보만으로 해결되는 이슈도 있음

### G1 GC 로그 읽기 [03:10]
- 로그 앞부분: 사용 중인 GC, JDK 버전, CPU·메모리, 힙 크기, GC 스레드 구성, 메모리 풀 주소 매핑
- G1은 힙을 region으로 나누고 young(Eden + survivor 2개)/old로 논리적 세대 구분. young-only 수집과 mixed 수집(young + 일부 old) 모두 stop-the-world이며 mixed 전에 concurrent marking 수행
- concurrent marking은 pause가 필요한 작업 때문에 항상 young GC에 얹혀 시작
- 예시 로그에서 첫 GC 원인이 humongous allocation이고 humongous region 40개가 수집된 것을 red flag로 지적. 시간은 real time을 볼 것

### GC 로그 시각화로 패턴 인식 [07:29]
- 새벽 장애 상황에서 로그를 직접 읽기보다 GC log visualizer로 "모양"을 인식하는 편이 효율적
- 정상 패턴: GC 전 사용량(초록)이 위, GC 후(주황)가 아래
- 할당 급증형: 6GB 힙에서 갑자기 OOM. 다른 사례는 회복했지만 young 세대가 50MB로 줄어 성능 저하(이 건은 G1 버그도 함께 수정)
- 빠른 메모리 누수: mixed GC 후 사용량이 계속 증가, max heap 도달 후 긴 Full GC가 이어져 애플리케이션 실행 시간이 거의 없음
- 느린 누수처럼 보였지만 humongous 할당이 과다한 사례: heap region size를 키워 humongous 할당을 줄이는 방안 제시

### Java 힙 덤프 수집 [10:41]
- 힙 덤프는 스냅샷. 할당 급증은 한 장으로 충분하지만 live set 증가형은 여러 장을 시간 간격으로 수집해야 함
- 질문을 구분: 급증형은 "무엇이 메모리를 쓰는가", 누수형은 "무엇이 객체를 살려 두는가"(GC 잘못이 아니라 애플리케이션이 참조를 유지하는 것)
- class/class loader 누수, thread local 값 확인에도 유용. GC root까지의 참조 체인을 제공
- 수집 수단: HeapDumpOnOutOfMemoryError 플래그, JDK 도구(수동 덤프, core 파일에서 추출), 오픈소스 도구. 힙 덤프는 stop-the-world이므로 부담되면 히스토그램 여러 번 + 힙 덤프 1회 조합
- 민감 데이터가 포함되므로 보호된 저장소와 접근 제한 필요. 컨테이너 크기, 조직 정책 때문에 못 뜨는 경우도 있음

### Eclipse MAT로 힙 덤프 분석 [14:54]
- hprof 호환 프로파일러면 분석 가능. MAT는 자체 힙이 필요해 설정 파일에서 힙을 늘려야 할 수 있고, 큰 머신에서 인덱싱 후 인덱스 파일을 작은 머신으로 옮겨 열 수 있음. 한계는 약 20억 객체(배열 크기 한계)
- Leak Suspects 보고서는 힙의 10% 이상 누적을 의심 대상으로 표시할 뿐, 과거 추세를 보는 것은 아님
- 상세 페이지: GC root에서 누적 지점까지의 최단 경로(예: thread 19의 지역 변수 StringBuilder가 큰 char 배열 참조), dominator tree, shallow heap vs retained heap
- 예제: main 스레드가 힙의 99%(약 126MB)를 점유, thread local인 ArrayList 3개가 각각 수십 MB 보유. 드릴다운하면 "hello" 문자열, 값 1인 Integer, Double로 가득 차 있었고 원인은 무한 while 루프
- MAT의 노트 기능과 object explorer(주소로 바로 이동) 활용 권장

### HotSpot fatal error 로그(hs_err) 1차 검토 [23:23]
- Java 힙 OOM은 보통 스레드가 정상 종료하므로 hs_err가 안 생기지만, JVM 내부 할당 실패 시 크래시하거나 CrashOnOutOfMemoryError 플래그로 생성 가능. 섹션 위치는 JDK 버전마다 다름(예제는 JDK 17)
- 헤더: 에러, PID, 타임스탬프가 GC 로그·애플리케이션 로그·힙 덤프와 일치하는지 확인(엉뚱한 파일 분석 방지). 실행 시간 4초, core 파일 생성 여부
- JDK 버전·플래그·환경이 기대와 맞는지 확인. 유지보수 중 테스트하던 JDK 설정을 운영에 그대로 쓴 실제 사례 소개
- Thread 섹션: 실패 스레드, 네이티브 프레임(메모리 할당 실패), Java 프레임(`createLongLivedObjects`, C2 컴파일됨)
- Heap 섹션: 약 3.5GB 힙이 capacity에 도달, young region 0, old region만 95~99% 가득
- Events 섹션: GC 후 사용량이 GC 전보다 큼(live set 증가 = 누수 패턴), 크래시 직전 GC가 연속 발생, 마지막 로드 클래스는 Vector
- 코드 확인 결과 while 루프에서 byte 배열을 Vector에 계속 추가하는 누수 발견

### Q&A: 클라우드 환경 [36:10]
- 클라우드 관측 도구 다수가 내부적으로 이런 데이터를 사용하므로 대부분 적용 가능하나, 환경별 제약은 확인 필요

## 인상적인 포인트
- "You probably already have all the data you need": 데이터는 이미 있으니 무엇을 볼지 아는 것이 관건이라는 메시지
- GC 로그 시각화에서 "green on top, orange on the bottom"이 정상이라는 간단한 판독 규칙
- MAT의 leak suspect는 "힙의 10% 이상 누적"이라는 정의일 뿐 시간 축 정보가 없다는 점
- hs_err에서 GC 후 힙 점유가 GC 전보다 큰 이벤트가 반복되면 live set이 증가하는 누수 신호

## 실무 적용 포인트
- GC 로그, HeapDumpOnOutOfMemoryError 등 저비용 진단 옵션을 운영 환경에 미리 켜 둔다
- 누수가 의심되면 클래스 히스토그램을 여러 번 수집하고 힙 덤프는 한 번만 떠서 STW 부담을 줄인다
- humongous allocation이 많으면 G1 heap region size 조정을 검토한다
- 분석 전 hs_err·GC 로그·힙 덤프의 PID와 타임스탬프가 같은 사건인지, JDK 버전과 플래그가 기대값인지 먼저 확인한다
