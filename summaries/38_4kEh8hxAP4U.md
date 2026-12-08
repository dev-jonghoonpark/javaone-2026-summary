---
index: 38
id: 4kEh8hxAP4U
title: "Java AOT in Production at Netflix"
title_ko: "Netflix 프로덕션의 Java AOT"
speakers: ["Martin Chalupa (Netflix)", "Ian Brown (Netflix)"]
type: talk
category: case-study
tags: ["Project Leyden", "AOT Cache", "Netflix", "Startup Time", "Canary", "JDK 25"]
tldr: "Netflix는 canary 테스트 단계에서 Leyden AOT 캐시를 학습해 S3에 올리고 프로덕션 시작 시 내려받는 파이프라인을 만들어, 중앙 서비스 없이 애플리케이션 시작 시간을 15~20% 줄였다."
---

## 한눈에 보기
Netflix는 리전 장애가 나면 트래픽을 다른 리전으로 옮기고 JVM 서비스를 오토스케일한다. 그러나 시작이 느린 서비스는 오토스케일에 참여할 수 없어 모든 리전에 유휴 클러스터를 상시 띄워 두고 있고, 이 비용이 크다. Project Leyden의 AOT 캐시는 이 문제를 풀 열쇠였지만 "두 개의 동그라미(플래그 두 개)에서 완성된 부엉이(프로덕션 적용)"까지의 과정은 각자 채워야 했다. Martin Chalupa는 학습 위치를 canary 단계로 정한 이유와 아카이브의 업로드, 다운로드, 보안 처리, 그 과정에서 얻은 교훈을 공유한다. 결과는 시작 시간 약 16% 순감소였고, warm-up 개선은 compiled code 캐싱을 기다리고 있다.

## 주요 내용
### 오토스케일링과 유휴 용량 문제 [00:00]
- Netflix는 수천 개의 서비스 대부분을 AWS 위 Java로 운영한다. 리전 장애 시 다른 리전으로 트래픽을 옮기고 JVM을 오토스케일한다
- 시작이 느린 서비스는 오토스케일 풀에 들어가지 못해 모든 리전에 유휴 인스턴스를 유지해야 한다. 이 풀에서 서비스를 하나 빼낼 때마다 큰 비용이 절약된다

### Project Leyden과 AOT 캐시 기초 [05:17]
- Leyden jar는 지금 만든 전기를 나중에 쓰도록 저장하는 18세기 장치다. Leyden의 목표는 더 빠른 시작과 더 빠른 peak 도달이다
- 클래스 로딩·링킹 등 시작 작업을 미리(AOT) 수행한다. JDK 24, 25 실험에서 유망한 결과를 얻었다
- 학습(recording) 위치와 사용 위치 사이의 필수 조건: 클래스패스 일치(디렉터리 없이 jar만), JVM 버전과 설정(GC 등)의 정확한 일치, OS·CPU 아키텍처·CPU 기능(벡터 명령 등) 일치. 조건을 어겨도 앱은 뜨지만 AOT 이점이 사라진다

### 학습 위치 선정: "Just-in-time ahead-of-time" [12:59]
- 로컬 빌드: macOS와 Linux 차이, 디렉터리 클래스패스, JVM 버전 불일치 때문에 탈락
- CI 빌드: OS·CPU는 맞출 수 있지만 JVM 버전·설정과 클래스패스 조건이 맞지 않아 탈락
- 테스트 배포: 조건은 모두 충족하지만 부하가 프로덕션과 달라 학습 품질이 떨어진다
- 프로덕션: 부하 대표성은 최고지만 후보 선정, 종료, 배포 방식의 변경이 너무 크다
- 정답은 canary 테스트였다. 모든 조건을 충족하고, 프로덕션과 같은 트래픽을 받으며, 명시적인 기간이 있고, 배포 파이프라인에 이미 통합되어 있다

### 업로드 파이프라인 [18:00]
- 빌드 도구 팀이 관리하는 시작 스크립트에 로직을 넣었다. 환경 변수와 클러스터 명명 규칙으로 canary 여부를 판별하고 AOT orchestrator 프로세스를 함께 띄운다
- canary가 끝나 서비스 레지스트리에서 해제되면 orchestrator가 graceful termination 신호를 보낸다. JVM이 종료하면서 AOT 아카이브를 쓰고, orchestrator가 이를 S3에 업로드한다
- 아카이브 이름 = 앱 이름 + 클러스터 정보(같은 앱이라도 클러스터별 워크로드가 다르므로) + 클래스패스 해시
- Zstandard 압축을 쓴다. 독립 프레임 단위라 압축과 multipart 업로드를 병렬로 진행할 수 있고, skippable metadata 프레임에 원본 위치(input position)와 보안 메타데이터를 저장한다
- canary 인스턴스가 여럿이면 먼저 끝낸 쪽이 이긴다. 모든 결정을 인스턴스 로컬에서 내려 중앙 서비스를 두지 않았다

### 교훈 [23:23]
- graceful shutdown이 필수다. 종료를 막는 non-daemon 스레드가 있으면 아카이브가 생성되지 않는다
- systemd가 업로드 도중 orchestrator를 죽여서 설정을 조정해야 했다
- JDK 26에는 앱을 종료하지 않고 녹화를 끝내는 jcmd 액션이 추가됐고, JDK 25 업데이트로 백포트될 예정이다
- JDK 25의 단일 명령 방식은 내부적으로 JVM 두 개를 동시에 띄우고 인자를 그대로 상속한다. heap 75%와 AlwaysPreTouch 설정이면 OOM killer에 걸린다. 인자를 override하는 옵션으로 해결했다

### 아카이브 사용과 보안 [27:00]
- 프로덕션 시작 스크립트에서 downloader가 이름(앱, 클러스터, 클래스패스 해시)이 일치하는 아카이브를 찾아 받은 뒤 JVM을 시작한다
- 다운로드가 시작 경로에 있으므로 블록별 input position을 이용해 병렬로 받고 메모리에서 조립한다. 가용 대역폭에 맞춰 연결 수를 정하고, 대역폭이 작은 인스턴스는 단일 스트림으로 fallback한다
- 업로드 시 digest를 만들어 애플리케이션 identity로 서명하고, 다운로드 시 서명과 digest를 검증해 변조를 막는다. 민감 정보가 없어 암호화는 하지 않는다

### 결과와 향후 계획 [30:45]
- 기준 50초에서 AOT 적용 후 40초가 됐고, 다운로드 2초를 빼면 순 8초(16%) 개선이다. 다운로드는 단일 스트림 2.5초에서 병렬 2초로 줄었다
- JDK 25 기준으로 warm-up 개선은 측정되지 않았다. 학습한 프로파일로도 프로덕션에서 다시 컴파일해야 하므로, compiled code 캐싱 JEP를 기대하고 있다
- 계획: JDK 25를 쓰고 canary가 있는 모든 앱에 중앙 팀이 일괄 적용한다. jcmd 녹화 종료 기능이 들어오면 테스트 배포에서 학습해 canary가 없는 앱까지 확대한다
- 다운로드를 시작 경로에서 빼기 위해 컨테이너 초기화 단계로 옮기거나, 아카이브를 이미지에 담은 AOT cache sidecar를 검토 중이다(이미지 pull은 컨테이너 네트워크 제한을 받지 않는다)

### Q&A [38:05]
- 아카이브는 약 200MB이고 Zstandard로 약 90% 줄어든다
- jar 단위나 플랫폼 단위(Spring Boot 등) AOT 캐시 아이디어에 대해서는 관리 대상이 늘어나는 점을 우려했다
- GraalVM native image를 쓰지 않은 이유: 장기 실행 서비스의 JIT peak 성능, 3,000개 서비스를 closed world로 바꾸는 부담, 런타임 변경에 대한 운영 합의 비용
- canary에서 학습해도 성능 회귀는 측정되지 않았다. Oracle 측 참석자가 jcmd 기능의 25 백포트를 확인했다

## 인상적인 포인트
- "Just in time ahead of time": 프로덕션에 가장 가까운 canary를 학습 장소로 삼은 발상
- 아카이브 이름에 클러스터 정보와 클래스패스 해시를 넣어 학습-사용 불일치를 원천 차단했다
- JDK 25 AOT 생성 시 두 JVM이 같은 heap 설정을 상속해 OOM killer에 걸린 실전 함정
- 인프라를 한 번 깔아 두면 이후 JDK 릴리스의 Leyden 개선을 추가 작업 없이 얻는다는 점이 JDK 업그레이드의 또 다른 당근이 된다

## 실무 적용 포인트
- AOT 학습 환경과 실행 환경의 클래스패스, JVM 버전·옵션, OS·CPU 기능을 정확히 맞춘다. 학습은 canary처럼 프로덕션 트래픽을 받는 단계에서 한다
- graceful shutdown을 점검하고(non-daemon 스레드 정리), 프로세스 관리자(systemd 등)의 종료 타임아웃을 확인한다
- AOT 캐시 생성 시 heap 크기와 pre-touch 같은 인자가 학습용 JVM에 그대로 상속되는지 확인하고 필요하면 override한다
- 아카이브는 압축, 병렬 전송, 서명 검증으로 다루고, 다운로드를 시작 critical path에서 빼는 방안을 설계한다
