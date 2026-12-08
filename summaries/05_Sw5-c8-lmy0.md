---
index: 5
id: Sw5-c8-lmy0
title: "Java Modernization @ LinkedIn"
title_ko: "LinkedIn의 Java 현대화 여정"
speakers: ["Vivek Deshpande (LinkedIn)", "Yingbo Liu (LinkedIn)"]
type: talk
category: case-study
tags: ["Java 17", "Migration", "A/B Testing", "GC", "Automation", "Container"]
tldr: "LinkedIn은 5,000개 이상의 마이크로서비스를 Java 17로 옮기면서 의존성 분석, PR 자동화, A/B 테스트, 관측성 도구를 갖췄고, 애플리케이션 코드를 건드리지 않고 처리량 평균 12.39% 향상과 호스트 3,871대 절감을 얻었다."
---

## 한눈에 보기
LinkedIn Java 팀은 수천 개 서비스의 JDK 업그레이드를 단순한 버전 교체가 아닌 플랫폼 수준의 변환으로 접근했다. 런타임을 Java 17로 올리고, 이어서 bytecode 레벨을 풀고, 마지막으로 상시 현대화(evergreen) 체계를 만드는 3단계 로드맵을 세웠고, 이번 발표는 그 기반인 런타임 마이그레이션을 다룬다. 인프라 준비, 사내 A/B 테스트 도구를 이용한 파일럿, 의존성 그래프 기반 대량 자동 업그레이드, 소유 팀 참여와 모니터링 순으로 진행했다. 가장 큰 사고는 JDK 17.0.5부터 컨테이너의 CPU shares를 CPU 수 판단에 쓰지 않게 바뀐 변경 때문에 생긴 연쇄 OOM이었다. 결론은 자동화는 필수지만 우선순위(신뢰성)와 사람의 참여, 롤백 체계가 함께 가야 한다는 것이다.

## 주요 내용
### 현대화의 큰 그림과 인프라 준비 [00:00]
- 1단계 Java 17 런타임 전환, 2단계 bytecode 레벨 상향(records, sealed classes, pattern matching 사용 가능), 3단계 툴링·자동화로 상시 최신 상태 유지
- 몇몇 앱을 먼저 Java 17 런타임으로 돌려 보며 `--add-opens`/`--add-exports` 옵션 이슈를 찾고 인프라에 반영
- Gradle 9와 플러그인 업그레이드, 구형 JDK를 쓰던 핵심 라이브러리 갱신
- CMS GC를 쓰던 서비스 약 150개를 분기 단위 작업으로 G1/Parallel GC로 이전
- CPU·GC 활동으로 인스턴스 부하를 조절하는 QoS 컴포넌트를 ZGC·Shenandoah 같은 concurrent GC에서도 올바른 신호를 내도록 개선

### 파일럿: JTuner와 JDoctor [05:14]
- JTuner: JVM 옵션이나 JDK 버전만 다른 두 인스턴스를 실제 프로덕션 트래픽으로 약 24시간 돌리는 사내 A/B 테스트 도구. 지연 시간과 트래픽을 합친 단일 점수 제공
- JDoctor: JVM 성능 텔레메트리 도구. GC에 쓴 시간으로 0~100의 GC health score를 계산하고, GC pause·humongous allocation·과도한 mixed collection 등에 대한 휴리스틱 권고와 JVM 옵션 가시성 제공(목표는 90점 이상)
- 수십 개 서비스로 파일럿하며 allocation rate, RSS 메모리, heap, GC 사용량을 점검

### 대규모 업그레이드: Migration Analyzer와 자동화 [10:28]
- 5,000개 이상 마이크로서비스의 배포 서비스·라이브러리 의존성 그래프를 만들고 Java 8/11 서비스 중 전환 가능한 것을 식별
- Hadoop 등 구형 오프라인 프레임워크에 의존하는 서비스는 별도 버킷으로 분리해 로드맵에 올림(대상이 아닌 서비스를 아는 것도 중요)
- 자동화 4요소: 목표 JDK에 필요한 최소 버전으로 의존성 업그레이드(예: Mockito), JVM 옵션 마이그레이션과 사내 옵션 validator, CI 연동, 전환 전 GC health·메모리 사용률 점검(Java 17이 off-heap을 더 쓰는 경우 대비)

### 진행 추적, 소유 팀 참여, 모니터링 [16:46]
- 배치별 성공/실패 서비스를 추적하는 내부 도구, 응답 없는 팀은 Jira로 에스컬레이션
- 자동 알림으로 소유 팀이 할 일과 일정을 알게 하고, Slack·Teams처럼 이미 보는 채널로 정보를 전달
- 서비스별 heap·GC score 대시보드, 자동 알림과 알려진 문제의 auto-remediation
- 초 단위 메트릭이 너무 많아 ETL 데이터셋 위에 Spark job을 돌려 전체 회귀를 찾아내고 소유자에게 이메일로 통보

### 교훈: CPU shares 변경과 OOM [23:07]
- 컨테이너 인프라가 cgroup v1의 `cpu.shares`로 CPU를 할당하는데, JDK 17.0.5부터 이 값을 CPU 수 판단에 쓰지 않게 바뀜
- 4코어를 받은 앱이 호스트 전체(예: 64코어)를 보게 되어 GC 스레드, 스레드 풀, Netty 등의 IO 버퍼가 과다 할당되고 native 메모리가 급증해 컨테이너 OOM이 이어졌고, 결국 code yellow 선언
- `-XX:+UseContainerCpuShares`로 JDK 11 동작을 복원해 해결
- 마이너 업데이트 변경 사항도 대량 업그레이드 전에 이해해야 하고, 속도가 신뢰성을 앞서선 안 된다

### 실행 원칙: 자동화와 사람의 균형, 운영 프로세스 [28:34]
- 자동화만으로는 코너 케이스에서 사각지대가 생기므로 소유 팀을 참여시켜 책임과 인식을 공유
- 파일럿과 canary 방식 롤아웃으로 control/experiment 호스트 지표를 비교하고, 이상이 있으면 멈추고 롤백
- 빠른 롤백·복구 체계가 기술 도구만큼 중요

### 성과와 다음 단계 [32:49]
- Java 17 적용 후 자동 리사이징으로 호스트 약 5% 감소, CPU 3%, 메모리 3% 절감(설명란 기준 205개 앱에서 3,871대 절감, 처리량 평균 12.39%·P99 지연 중앙값 2.71% 개선)
- Espresso 워크로드에서 Shenandoah GC가 G1보다 지연이 낮고 스파이크 없이 예측 가능
- 통제된 ML 실험으로 JVM 옵션을 찾는 AutoPerf, JTuner 기반 검증은 이미 운영 중이며 자동 롤아웃 작업 중
- 다음 목표는 21을 건너뛴 JDK 25: Leyden(시작·워밍업), virtual threads, FFM. analyzer–migrator–validator 파이프라인 완전 자동화, AI 기반 셀프서비스 업그레이드 도구

### Q&A [38:03]
- 온라인(stateless) 서비스는 모두 Java 17 완료, Hadoop/Spark 기반 오프라인 서비스는 진행 중
- 시작 당시 21이 없어서 17을 택함. `--add-opens`/`--add-exports` 일부가 Leyden과 맞지 않아 OpenJDK에 버그를 제출함

## 인상적인 포인트
- "We've saved 3,871 hosts for 205 apps without touching a single line of application code": 앱 코드 변경 없이 JDK 업그레이드만으로 얻은 성과
- 4코어 컨테이너가 64코어로 인식되면서 생긴 OOM 사고: 마이너 업데이트 하나가 사내 전체에 연쇄 영향을 준 사례
- "Speed should never come at the cost of reliability or availability": AI로 개발 속도가 빨라질수록 우선순위가 더 중요하다는 메시지

## 실무 적용 포인트
- 컨테이너에서 JDK 17.0.5 이상으로 올릴 때 CPU 수 인식(`UseContainerCpuShares`, `-XX:ActiveProcessorCount`)과 native 메모리 사용량을 점검한다
- 대량 업그레이드 전에 의존성 그래프로 대상과 제외 서비스를 데이터 기반으로 가른다
- JDK·JVM 옵션 변경은 실제 트래픽 A/B 테스트와 canary, 빠른 롤백 체계를 갖추고 진행한다
- CMS 같은 제거된 기능과 오래된 JVM 옵션을 미리 정리하고 옵션 검증을 자동화한다
