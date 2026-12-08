---
index: 38
id: 4kEh8hxAP4U
title: "Java AOT in Production at Netflix"
title_ko: "Netflix 프로덕션의 Java AOT"
speakers: ["Martin Chalupa (Netflix)", "Ian Brown (Netflix)"]
type: talk
category: case-study
tags: ["Project Leyden", "AOT Cache", "Netflix", "Startup Time", "Canary", "JDK 25", "Zstandard"]
tldr: "Netflix는 canary 테스트 단계에서 Leyden AOT 캐시를 학습해 S3에 올리고 프로덕션 인스턴스가 시작할 때 내려받는 파이프라인을 중앙 서비스 없이 구축해, 대상 애플리케이션의 시작 시간을 다운로드 시간을 빼고도 약 16% 줄였다."
---

## 개요

Netflix의 JVM·Java 플랫폼 팀 매니저 Ian Brown과 엔지니어 Martin Chalupa가 Project Leyden의 AOT 캐시를 실제 프로덕션에 적용한 과정을 공유한 세션이다. 부제는 "Draw the Rest of the Owl"이다. 동그라미 두 개를 그린 다음 갑자기 완성된 부엉이가 나오는 밈처럼, Leyden 문서는 "캐시를 만드는 플래그"와 "캐시를 쓰는 플래그"라는 동그라미 두 개까지만 알려 준다. 대규모 배포 파이프라인 안에서 그 사이를 어떻게 채우는지는 각 조직의 몫이다.

Ian은 왜 Netflix가 시작 시간에 집착하는지를 설명한다. 리전 장애가 나면 트래픽을 다른 리전으로 옮기고 오토스케일하는데, 시작이 느린 서비스는 오토스케일에 낄 수 없어서 모든 리전에 유휴 클러스터를 상시 띄워 둔다. 이 비용이 크다. 이어서 Martin이 AOT 학습(recording)을 파이프라인의 어느 단계에서 할지 고른 과정, canary 종료 시점을 감지해 아카이브를 만들고 S3로 업로드하는 orchestrator, 압축·병렬 업로드·다운로드·무결성 검증 설계, 운영 중 겪은 함정, 결과 수치, 다음 계획을 차례로 설명한다.

결론은 세 가지다. 실제 서비스에서 시작 시간 개선이 확인됐고(50초 → 40초, 다운로드 2초를 빼면 순감소 16%), 중앙 오케스트레이션 서비스 없이 인스턴스 로컬 정보만으로 구현했으며, canary라는 기존 통합 지점을 재활용했다. warm-up 개선은 JDK 25 기준으로는 측정 가능한 효과가 없었고, compiled code 캐싱이 들어오기를 기다리고 있다.

## Netflix와 Java, 그리고 오토스케일링 [00:00]

Netflix 앱에서 추천을 받거나 버튼을 누르거나 검색할 때마다 디바이스는 Netflix를 구성하는 수천 개 서비스 중 몇 개와 통신한다. 각 서비스는 인스턴스가 수백, 수천, 많게는 수만 개다. 이 서비스들 대부분은 Java, 적어도 JVM 위에서 돌아간다. 화면에 띄운 서비스 그래프는 실제 그래프가 아니라 분위기를 보여 주는 그림이고, Netflix가 Java를 어떻게 쓰는지는 전날 있었던 동료 Paul Bakker의 세션 "How Netflix Uses Java"에서 자세히 다뤘다고 소개한다.

인프라는 거의 전부 AWS다. 대체로 잘 돌아가지만 가끔은 그렇지 않다. 슬라이드에는 DynamoDB 엔드포인트의 DNS 문제로 US-East 리전 장애가 나 "인터넷의 절반이 멈췄다"는 The Register 기사가 걸렸다. 여러 리전에서 운영하다가 한 리전에 문제가 생기면 그 리전의 트래픽을 다른 리전들로 대량 이동한다. 대부분의 JVM 서비스는 그냥 오토스케일로 늘어나고, 새 JVM이 떠서 갑자기 늘어난 트래픽을 받는다. 사용자는 이상을 거의 느끼지 못한다.

![오토스케일링 용량 다이어그램: MIN, TARGET, MAX 구간](../slides/38_4kEh8hxAP4U/03m40s.jpg)

문제는 시작이 느린 서비스다. 시작 시간이 일정 기준을 넘는 서비스는 오토스케일 풀에 넣을 수 없다. 그렇다고 장애 때 이 서비스들이 없으면 Netflix가 동작하지 않는다. 해법은 단순하다. 어느 리전이 실패할지 모르니 모든 리전에 해당 서비스의 JVM 클러스터를 유휴 상태로 띄워 둔다. 장애 대응은 되지만 돈이 많이 든다. 슬라이드에는 돈을 태우는 사진이 나왔다. 그래서 JVM·Java 플랫폼 팀은 시작 시간 개선에 강한 동기가 있다. 유휴 용량 풀에서 서비스 하나를 빼낼 때마다 큰 비용이 절약된다.

## Project Leyden 입문 [05:17]

Leyden이라는 이름은 18세기 후반에 발명된 Leyden jar에서 왔다. 지금 만든 전기를 저장했다가 나중에 쓰는, 배터리나 커패시터의 전신이다. Project Leyden의 목표는 Java 앱이 더 빨리 시작하고, 더 빨리 peak 성능에 도달하게 하는 것이다. JVM 시작 과정에서 일어나는 작업 중 상당 부분, 예를 들어 클래스 로딩과 링킹을 서비스가 트래픽을 받기 전에, 즉 ahead of time(AOT)에 미리 해 둔다.

발표 시점의 관련 JEP 현황은 슬라이드에 이렇게 정리되어 있었다.

| 상태 | JEP |
|---|---|
| Delivered | JEP 483: Ahead-of-Time Class Loading & Linking (JDK 24) |
| Delivered | JEP 514: Ahead-of-Time Command-Line Ergonomics (JDK 25) |
| Delivered | JEP 515: Ahead-of-Time Method Profiling (JDK 25) |
| Delivered | JEP 516: Ahead-of-Time Object Caching with Any GC (JDK 26) |
| In progress | TBD: Ahead-of-Time Code Compilation |

Netflix는 Leyden의 early access 빌드부터 JDK 24, JDK 25까지 실험했고 꽤 설득력 있는 결과를 얻었다. 하지만 Ian은 "두 동그라미에서 부엉이까지" 빠진 단계가 있었다고 말한다. AOT는 런타임 범위 밖에서 일이 일어나기 때문에 플래그 하나 추가하거나 파라미터를 튜닝하는 일반적인 JVM 개선보다 복잡하다. Leyden 프로젝트 사이트에는 training과 동작 원리에 대한 좋은 가이드가 있지만 프로덕션 운영 방법은 없다. Ian은 이것을 버그가 아니라 기능이라고 본다. 대규모 Java 배포는 조직마다 다르고 배포 파이프라인도 제각각이라, JVM이 운영 방식을 강제하지 않는 편이 맞다는 것이다. Leyden이 주는 핵심 가치 위에 각자 쌓아 올리면 된다.

## 두 개의 동그라미: AOT 캐시 기본 [09:55]

Martin이 이어받아 Java AOT 버전의 "두 동그라미"를 보여 준다.

![LET'S DRAW THE OWL, STEP ONE: AOT 캐시 생성·사용 명령](../slides/38_4kEh8hxAP4U/10m05s.jpg)

```
# Create AoT cache
java -XX:AOTCacheOutput=app.aot -cp app.jar com.example.App

# Use AoT cache
java -XX:AOTCache=app.aot -cp app.jar com.example.App
```

첫 번째 플래그는 JVM에게 recording을 만들어 training을 캡처하라고 지시하고, 두 번째 플래그는 그 recording을 사용해 training의 이점을 얻으라고 지시한다. 그리고 바로 다음 슬라이드에서 "완성된 Netflix 부엉이"를 보여 주며 "시작 시간이 15~20% 개선됐다"고 농담처럼 결론부터 던진 뒤, 실제 내용으로 돌아간다.

두 번째 플래그를 쓸 곳은 당연히 프로덕션이다. 핵심 질문은 첫 번째 플래그, 즉 recording을 어디서 할 것인가다. 일반 원칙은 "가능한 한 프로덕션에 가까운 곳"이다. 다만 그 전에 recording 위치와 사용 위치 사이에 반드시 맞춰야 할 조건이 있다.

- **클래스패스 일치**: 두 곳의 클래스패스가 같아야 하고, 클래스 파일이 든 디렉터리가 있으면 안 된다. 완전히 패키징된 jar만 허용된다.
- **JVM 버전과 설정의 정확한 일치**: major 버전이 아니라 정확한 버전이 같아야 하고, 선택한 GC 알고리즘 같은 JVM 설정도 같아야 한다.
- **OS와 CPU 아키텍처 일치**: 아키텍처뿐 아니라 사용 가능한 CPU 기능, 예를 들어 벡터화 명령어 세트까지 맞아야 한다.

이 조건을 어겨도 결과가 치명적이지는 않다. 애플리케이션은 정상적으로 뜬다. 다만 AOT의 이점을 얻지 못한다.

## 학습 위치 고르기: Netflix 배포 파이프라인 [12:59]

Netflix의 전형적인 배포 파이프라인은 Local Build → CI Build → Test Deploy → Prod Deploy 순서다. 각 단계를 하나씩 놓고 위 조건을 대조한다.

**1. 로컬 빌드.** 테스트가 중요한 코드를 모두 실행한다는 전제라면 여기서 recording을 하면 이후 모든 단계가 혜택을 받는다. 좋은 점은 거기까지다. 로컬 빌드는 클래스를 디렉터리에 만들어서 클래스패스 조건을 깨고, 로컬은 MacBook인데 프로덕션은 Linux라서 OS·CPU 조건도 깬다. major 버전은 맞춰도 정확한 JVM 버전 일치는 보장할 수 없고, JVM 설정도 다르다. 탈락.

**2. CI 빌드.** 설정을 좀 하면 CPU는 맞출 수 있고 OS도 맞는다. 그게 전부다. JVM 버전과 설정 일치는 보장할 수 없고, 클래스패스에는 여전히 클래스 디렉터리가 있다. 탈락.

**3. 테스트 환경 배포.** 여기부터 흥미로워진다. CPU 아키텍처와 OS가 맞고, JVM 버전과 설정의 정확한 일치를 보장할 수 있으며, 애플리케이션은 jar만으로 완전히 패키징되어 있다. 문제는 부하다. 테스트 환경은 프로덕션과 같은 수준과 패턴의 부하를 받지 않으므로 training이 실제 워크로드를 잘 대표하지 못하고 이득도 줄어든다.

**4. 프로덕션 배포.** recording과 사용을 같은 단계에서 할 수 있을까? 이론적으로는 가능하다. 프로덕션 배포는 고정된 것이 아니어서, 새 버전을 배포할 때 recording을 캡처하고 저녁에 시청자가 몰려 스케일업할 때 그 recording을 새 인스턴스가 쓰면 된다. 프로덕션 부하를 프로덕션보다 잘 대표하는 곳은 없다. 하지만 recording 대상 인스턴스를 어떻게 고르고, 어떻게 종료하고, 아카이브를 어떻게 캡처해 다른 인스턴스에 배포할지가 현재 인스턴스 배포 방식을 너무 많이 바꾼다. 이것도 채택하지 않았다.

![Typical Netflix Deployment Pipeline: Test Deploy와 Prod Deploy 사이의 Prod Canary](../slides/38_4kEh8hxAP4U/16m55s.jpg)

**5. 정답: canary 테스트.** Martin은 테스트와 프로덕션 사이에 단계를 하나 숨겨 뒀다고 말한다. canary 테스트는 CPU 아키텍처와 OS가 맞고, JVM 버전과 설정의 정확한 일치를 보장할 수 있고, 클래스패스는 jar만으로 구성되며, 프로덕션과 똑같은 트래픽과 워크로드를 받는다. 게다가 canary는 명시적인 실행 기간이 있어서 training에 자연스럽게 맞고, 이미 배포 파이프라인에 잘 통합되어 있어 AOT 아카이브를 캡처하고 배포하는 로직을 끼워 넣을 지점이 분명하다. "프로덕션에 최대한 가깝게"라는 목표에 도달한 이 방식을 팀은 "just-in-time ahead-of-time"이라고 부른다.

## canary와 통합하기: 시작 스크립트와 AOT orchestrator [18:00]

Martin의 팀은 JVM 관련 일뿐 아니라 빌드 도구도 담당한다. 빌드 도구가 애플리케이션 시작 스크립트를 생성하므로, 이 스크립트에 AOT 처리 로직을 넣을 수 있는 좋은 지렛대가 있었다.

![Application Startup Script: canary 여부에 따라 AOT orchestrator를 먼저 띄우는 흐름](../slides/38_4kEh8hxAP4U/18m15s.jpg)

시작 스크립트의 동작은 이렇다. 슬라이드의 흐름도로는 Instance start → Application starting → "canary test?" 분기이고, Yes면 Start AoT orchestrator → Start Application → Wait for end of the test → Upload AoT, No면 바로 Start Application이다. 애플리케이션이 시작될 때 클러스터 정보를 담은 환경 변수를 읽고, 이름 규칙으로 자신이 canary 클러스터에 속하는지 판단한다. canary라면 별도의 **AOT orchestrator** 프로세스를 먼저 띄우고, 이어서 메인 애플리케이션을 띄운다. orchestrator는 메인 애플리케이션이 canary 테스트를 마치고 종료될 때까지 기다렸다가, 생성된 AOT 아카이브를 스토리지에 업로드한다.

![End of Canary Test Flow: AOT orchestrator와 메인 애플리케이션의 상호작용](../slides/38_4kEh8hxAP4U/20m15s.jpg)

canary 종료 감지 흐름은 다음과 같다.

1. orchestrator는 메인 애플리케이션이 네트워크상에서 사용 불가능해지기를 기다린다.
2. canary 테스트가 끝나면 canary 테스트 플랫폼이 해당 클러스터를 서비스 레지스트리에서 해제해 접근 불가 상태로 만든다. orchestrator는 이것으로 canary 종료를 알아챈다.
3. orchestrator가 메인 애플리케이션에 graceful termination 시그널을 보낸다.
4. 애플리케이션이 종료 과정에서 AOT 아카이브를 생성해 로컬 디스크에 남긴다.
5. orchestrator는 디스크에 파일이 생긴 것을 확인하고 업로드한다.

## 아카이브 업로드: 이름, 압축, 병렬 전송 [20:30]

![Upload AOT Archive: 이름 생성, Zstd 압축, S3 multipart 업로드](../slides/38_4kEh8hxAP4U/20m30s.jpg)

업로드는 이름 생성 → Zstd 압축 → multipart 업로드(Part 1 … Part N을 S3로 병렬 전송) 순서다.

**아카이브 이름.** 나중에 프로덕션에서 찾을 수 있도록 환경 변수에서 정보를 뽑아 이름을 만든다. 구성 요소는 세 가지다.
- 애플리케이션 이름
- 클러스터 정보: 같은 애플리케이션을 여러 클러스터에 배포하고 클러스터마다 워크로드가 조금씩 다르기 때문에, training이 정확한 워크로드와 맞도록 넣는다.
- 클래스패스 해시: training 위치와 사용 위치의 클래스패스 일치를 보장한다.

**Zstandard 압축.** Zstandard를 고른 이유는 두 가지 기능 때문이다. 첫째, 파일 안의 독립적인 데이터 프레임 단위로 압축·해제할 수 있어서 전체 압축이 끝날 때까지 기다릴 필요가 없다. 충분한 데이터가 압축되는 대로 part를 채워 S3로 보내기 시작하므로 업로드를 병렬화해 최대한 빨리 끝낸다. 둘째, 해제 시 무시되는 메타데이터 전용 프레임(skippable frame)을 지원해 사용자 정의 메타데이터를 넣을 수 있다. Netflix는 각 데이터 블록 앞에 그 데이터가 원본 아카이브 파일의 어느 위치에서 왔는지(input position)를 기록한다. 이 정보가 나중에 다운로드 단계에서 파일을 재구성할 때 쓰인다. 파일 맨 끝에는 보안 관련 메타데이터 블록이 하나 더 붙는다. 스토리지에 저장된 최종 파일의 구조는 슬라이드에 다음처럼 그려져 있다.

```
N Parts:   [Input Position][Data][Padding] ... 
Last Part: [Input Position][Data][Metadata]
```

**canary 인스턴스가 여러 개라면?** 그냥 경쟁이다. 가장 먼저 아카이브를 만든 인스턴스가 이기고 그 아카이브가 쓰인다. 이런 식으로 모든 결정을 인스턴스 로컬에서 내리게 해서, 전체 워크플로를 조율하는 중앙 서비스를 만들지 않았다는 점을 Martin은 강조한다.

## 업로드 단계에서 얻은 교훈 [23:23]

업로드는 단순한 과정이지만 교훈이 꽤 있었다.

**프로세스 종료는 제때, 평화롭게.** 슬라이드 문구는 "Processes need to die at the right time and peacefully"였다. 애플리케이션 종료는 생명주기에서 소홀하기 쉬운 부분이다. 보통은 SIGKILL로 끝내 버려도 되지만, AOT 아카이브는 graceful termination 과정에서 만들어지므로 여기서는 진짜로 정상 종료되어야 한다. non-daemon 스레드가 남아 종료를 막으면 이 기능의 혜택을 받을 수 없다.

**OS 수준 준비 부족.** 배포 파이프라인은 통합하기 좋게 되어 있었지만 시스템 수준은 아니었다. 메인 애플리케이션이 종료되고 아카이브가 디스크에 잘 남았는데, 업로드가 끝나기 전에 OS가 업로드 프로세스를 죽였다. Netflix는 인스턴스 프로세스를 systemd로 관리하는데, orchestrator가 업로드를 끝낼 만큼 오래 살아남도록 설정을 조정해야 했다.

이런 문제 상당수는 JDK 26에 들어온 새 `jcmd` 액션으로 피할 수 있을 것으로 본다. 애플리케이션을 살려 둔 채 recording만 종료하는 기능이다. Martin은 이것이 JDK 25 패치 버전에도 백포트될 것으로 알고 있다고 했다. 그러면 프로세스 종료를 다룰 필요가 없어지고, 여러 프로세스를 조율하지 않아도 되니 canary 종료 처리가 크게 단순해진다.

**JDK 25의 단일 명령은 사실 JVM 두 개.**

```
# Pre JDK 25
java -XX:AOTMode=record -XX:AOTConfiguration=app.aotconf ...
java -XX:AOTMode=create -XX:AOTConfiguration=app.aotconf ...

# JDK 25+
java -XX:AOTCacheOutput=app.aot ...
```

JDK 25 이전에는 아카이브를 얻으려면 JVM을 두 번(record, create) 실행해야 했다. JDK 25에서는 한 번 실행하면 되지만 이는 facade일 뿐이고, 내부적으로는 여전히 JVM 두 개가 돌아간다. 함정은 이 두 JVM이 동시에 실행되고, 두 번째 JVM이 첫 번째의 JVM 인자를 그대로 물려받는다는 점이다. Netflix처럼 인스턴스 메모리의 75%를 힙으로 주고 `AlwaysPreTouch`를 켜 두면 메모리를 초과 할당하게 되고 OOM killer에 죽는다. Martin은 원인을 찾는 데 꽤 오래 걸렸다고 했다. 이 인자들을 덮어쓰는 옵션이 있어서 해결 자체는 쉽다.

## 아카이브 사용: 프로덕션에서 내려받기 [27:00]

canary가 통과하고 아카이브가 S3에 있으면 이제 쓸 차례다. 다운로드 로직도 시작 스크립트에 넣었고, 업로드보다 단순하다. 흐름도로는 Instance start → Application starting → "AoT Archive Available?" 분기이고, Yes면 Download Archive를 거쳐, No면 바로 Start Application으로 간다. 프로덕션에서 애플리케이션이 시작될 때 downloader 도구를 실행하고, 애플리케이션 이름·클러스터 정보·클래스패스가 일치하는 아카이브가 있으면 내려받아 그 아카이브로 JVM을 시작한다.

눈치 빠른 사람이라면 다운로드가 애플리케이션 시작의 critical path에 올라간다는 점을 지적할 것이다. 맞는 말이고, 그래서 다운로드를 최대한 빠르게 만드는 데 공을 들였다.

- 업로드할 때 각 데이터 블록 앞에 원본 파일상의 input position을 기록해 두었으므로, 슬라이드 그림처럼 S3에서 Part 1, Part 2, … Part N을 따로 받아 Final File로 합친다. 즉 각 part를 완전히 독립적으로 병렬 다운로드한 뒤 메모리에서 최종 파일로 이어 붙인다. part 사이의 순서를 기다릴 필요가 없다.
- 인스턴스에서 쓸 수 있는 네트워크 대역폭을 감지해, 대역폭을 꽉 채울 만큼 연결을 연다.
- 일부 인스턴스는 대역폭이 너무 작아 연결을 하나밖에 못 연다. 이때는 병렬 방식의 오버헤드가 크므로 단일 요청·단일 스트림 fallback 경로를 쓴다. 제약된 환경에서는 이쪽이 조금 더 빠르다.

## 보안: 무결성과 기밀성 [29:25]

![Data Integrity: 마지막 file part에 서명된 digest를 붙인다](../slides/38_4kEh8hxAP4U/29m45s.jpg)

**무결성.** 파일의 마지막 데이터 블록 뒤에 붙는 메타데이터 블록이 보안용이다. Netflix는 canary부터 프로덕션까지 모든 애플리케이션 인스턴스가 application identity에 접근할 수 있어서 일부 문제가 이미 해결되어 있다. 업로드할 때 파일의 암호학적 digest를 만들어 메타데이터 블록에 넣고 application identity로 서명한다. 다운로드할 때는 역순으로 메타데이터 블록의 서명을 검증하고, 내려받은 파일의 digest가 저장된 digest와 같은지 확인한다. 이렇게 스토리지에서 누군가 파일을 변조하지 않았음을 보장한다.

**기밀성.** 슬라이드 문구는 "No sensitive data = No encryption"이었다. 팀이 아는 한 AOT 캐시 파일에는 민감한 정보가 없어서 암호화하지 않기로 했다. 상황이 바뀌면 접근 방식을 바꿀 수 있다.

## 결과 [30:45]

벤치마크한 애플리케이션 하나의 수치다. 슬라이드 제목은 "Spring Boot Application startup time"으로, 대상은 Spring Boot 애플리케이션이다.

| 항목 | 값 |
|---|---|
| AOT 없이 시작 시간 (baseline) | 50초 |
| canary에서 recording한 아카이브로 프로덕션 시작 | 40초 |
| 아카이브 다운로드 시간 (시작 시간 지표에 포함되지 않아 수동 반영) | 2초 |
| 다운로드 포함 시작 시간 (AoT + Download) | 42초 |
| 순 개선 | 8초, 약 16% |

다운로드 속도도 측정했다. 이 애플리케이션 기준으로 단일 연결·단일 스트림은 2.5초, 병렬 방식은 2초였다. 병렬화할 만큼 대역폭이 충분하다는 전제다.

Leyden은 시작 시간뿐 아니라 warm-up, 즉 첫 요청부터 peak 성능까지의 시간도 줄이겠다고 약속한다. 그러나 테스트한 애플리케이션과 JDK 25의 AOT 수준에서는 보여 줄 만한 데이터를 얻지 못했다. 슬라이드 문구는 "No conclusive data found (yet)"였다. 팀은 이것을 예상했다고 말한다. warm-up에 가장 크게 도움이 될 기능, 즉 컴파일된 코드 캐싱이 아직 들어오지 않았기 때문이다. 지금은 training run이 프로파일링 데이터를 캡처하지만 프로덕션 JVM은 그 데이터를 가지고 컴파일을 직접 해야 한다. JDK가 training 중 컴파일 결과까지 캡처하게 되면 프로덕션 JVM은 훨씬 빨리 본궤도에 오른다. 이 기능을 다룰 JEP를 지켜보라고 권한다.

## 다음 계획 [33:27]

![Looking to the Future: Enable AoT by default, JDK 26 improvements](../slides/38_4kEh8hxAP4U/34m35s.jpg)

- **기본 활성화**: JDK 25를 쓰고 canary 테스트를 하는 모든 애플리케이션에 이 AOT 워크플로를 켜는 것이 올해 목표다. 중앙 플랫폼 팀이라는 지렛대를 활용해 각 팀이 시간을 들이지 않고도 혜택을 받게 한다.
- **JDK 26 개선 활용**: 애플리케이션을 살려 둔 채 recording을 끝내는 `jcmd` 액션이 큰 단순화를 가져온다. 예를 들어 테스트 환경 배포에서 recording하고 프로덕션에서 쓰는 방식이 가능해져 canary가 없는 애플리케이션도 대상에 넣을 수 있다.
- **새 JDK 도입의 당근**: 인프라를 한 번 깔아 두면 Leyden이 계속 개선되는 만큼 미래 JDK 릴리스의 혜택을 추가 작업 없이 바로 얻는다. 엔지니어들이 새 JDK로 올라갈 이유가 하나 더 생긴다.
- **다운로드를 critical path에서 빼기**: 인스턴스 기동은 Image pull → Container init → App start 순서이고, 지금은 마지막 App start 단계에서 다운로드한다. 첫 번째 대안은 컨테이너 초기화 단계로 다운로드를 앞당기는 것이다. 이때는 여러 작업이 동시에 일어나므로 다운로드 시간을 다른 단계 뒤에 숨길 수 있다. 다만 여전히 컨테이너에 할당된 네트워크 제한을 받는다. 그래서 궁극적으로는 AOT 아카이브를 이미지에 내장한 **AOT cache sidecar**를 고려하고 있다. 이미지 pull은 애플리케이션 이미지나 다른 sidecar 이미지 pull과 병렬로 일어나고 컨테이너 네트워크 제한도 받지 않으므로, 데이터를 인스턴스에 훨씬 빨리 올릴 수 있다. 애플리케이션 입장에서는 아카이브가 로컬에 있는 것처럼 보인다.

약속한 부엉이는 실제로는 아직 덜 그려진 상태이고, 남은 일은 이 기능을 Netflix 전체에 최대한 넓게 퍼뜨리는 것이다.

## 핵심 교훈 [36:23]

![Takeaways: Speed gains are real, No central orchestration, Using existing leverage points](../slides/38_4kEh8hxAP4U/36m55s.jpg)

1. **속도 개선은 실재한다.** pet store 같은 데모 앱이 아니라 실제 서비스에서 얻은 결과다.
2. **중앙 오케스트레이션이 없다.** 인스턴스에서 로컬로 얻을 수 있는 데이터만 써서 많은 복잡도를 피했다.
3. **기존 지렛대를 활용한다.** Netflix의 기존 통합 지점과 워크플로, 특히 canary를 training 장소로 썼다. 각자의 프로세스에서 training을 넣기 가장 좋은 지점이 어디인지 생각해 보라고 권한다.

## Q&A [37:50]

**Q. AOT 아카이브가 얼마나 크길래 압축하고, 업로드가 과제가 되나?**
몇백 MB, 대략 200MB 정도다. 그리 작지는 않다. 다운로드 속도가 특히 걱정이어서 최대한 줄이고 싶었는데, Zstandard가 약 90%를 줄여 크기를 10% 수준으로 만든다. 다운로드 속도에 의미 있는 차이를 낸다. Ian은 많은 서비스가 동시에 내려받기 때문에 트래픽이 많고, 압축·해제 비용보다 이득이 크기만 하면 작은 압축률 개선도 효과가 있다고 덧붙였다.

**Q. 애플리케이션 단위가 아니라 jar 단위 AOT 캐시가 있으면 좋지 않을까?** 질문자는 50~100개의 jar가 여러 애플리케이션에 얽혀 쓰이는 상황을 예로 들며, inlining 같은 효율을 일부 포기하더라도 jar에 AOT 캐시를 넣어 배포하는 편이 실무적으로 낫다고 주장했다.
Ian은 핵심 설계는 Leyden 개발자들의 몫이라며, 대규모 운영자 입장에서는 관리할 대상이 늘어나는 것이 반갑지만은 않다고 답했다. Martin은 앞선 세션의 미래 계획 슬라이드에 비슷한 아이디어가 있었다고 언급했다. jar 수준이라기보다 플랫폼 수준이다. 예를 들어 Spring Boot jar를 Spring Boot 팀이 미리 AOT 처리해 두면 모든 애플리케이션이 혜택을 받는다. Spring Boot나 Spark처럼 작업 간에 인프라를 많이 공유하지만 완전히 같지는 않은 경우, 최소한 공통 부분은 AOT로 만들 수 있다.

**Q. GraalVM native image는 Netflix에 맞지 않았나?**
Ian은 세 가지 이유를 들었다. 첫째, 대상 서비스가 오래 실행되는 큰 Java 서비스다. 시작 시간과 장기적인 JIT 최적화, JVM의 동적 유연성을 맞바꾸고 싶지 않다. 시작 시간도 중요하지만 애플리케이션의 peak 성능이 더 중요하다. 둘째, closed world에 도달하는 운영 부담이다. 3,000개의 서비스에서 reflection 등을 모두 걷어 내는 일은 Leyden AOT를 위한 작업과 비교가 안 될 만큼 크다. 셋째, 플랫폼 팀은 서비스 운영자들을 위한 핵심 인프라를 만드는 입장이라, 전 fleet의 런타임 특성을 바꾸려면 운영 조직 전체를 설득하는 데 오랜 시간이 걸린다. 그래도 Graal 프로젝트의 팬이며, native image는 작은 도구처럼 대형 서비스 그래프 밖에 있는 것에는 훌륭하고 Truffle 등 다른 작업도 흥미롭다고 했다.

**Q. 실제 요청을 받는 canary에서 training을 하면 CPU나 메모리 오버헤드는 없나?**
측정되는 오버헤드는 발견하지 못했다. canary가 통과했다는 것은 순수 canary와 AOT training을 함께 하는 canary 사이에 유의미한 차이가 없었다는 뜻이다. Ian은 이 canary가 실행 간 성능 차이를 보는 performance canary라서, 성능 회귀를 트리거할 만한 것은 없었다고 보탰다.

**Q. training run도 일반 시작과 같은 느린 시작을 겪나?**
그렇다. 같은 시작 스크립트에 Leyden 옵션만 주입한 것이다. 예시 애플리케이션이라면 canary도 50초가 걸린다. 다만 canary는 프로덕션 트래픽의 아주 작은 조각만 받으므로 괜찮고, 모두가 Netflix를 보려는 저녁 시간은 가급적 피한다.

**Q. 이 파이프라인으로 Leyden EA 빌드 같은 다른 JDK도 테스트하나?**
발표에 나온 서비스는 프로덕션 서비스라 어렵다. 다만 새 버전에 적극적인 그룹이 있어서, 발표 전날 릴리스된 JDK 26을 이미 프로덕션에서 돌리고 있을 것이라고 했다. 애플리케이션은 6개월 주기의 어떤 릴리스든 쓸 수 있다. EA 빌드를 사용자 서비스 경로에 넣지는 않지만, Martin이나 Dan Thomas 같은 엔지니어들이 EA를 배포해 신호를 얻는 실험은 한다.

**Q. 프로덕션에서 warm-up 이득이 없었다면, 클래스가 로드되자마자 컴파일하는 플래그는 시도해 봤나?**
지금 초점은 시작 시간이라 메서드 최적화 쪽은 많이 평가하지 않았다. 실제 JIT 관련 AOT 기능이 나올 때를 기다리는 것이 가장 큰 이득이라고 본다.

**마지막 코멘트.** 마지막 청중은 질문 대신 프로덕션에서 써 준 것에 감사하며, CPU 기능까지 확인하고 있으니 AOT code cache를 받을 준비가 되어 있다고 말했다. 또 `jcmd` 기능을 JDK 25 업데이트로 백포트하고 있어서 26으로 바로 옮기지 않아도 된다고 확인해 주었다. 발표자들은 "오늘 받은 최고의 질문"이라며 마무리했다.

## 정리

- AOT 캐시는 플래그 두 개로 끝나는 기능이 아니다. 클래스패스(jar만), 정확한 JVM 버전·설정, OS·CPU 기능이 recording 위치와 사용 위치에서 모두 일치해야 하고, 어기면 조용히 이점만 사라진다.
- training 장소는 "프로덕션과 같은 환경 + 프로덕션과 같은 부하 + 끝이 정해진 실행"을 만족하는 곳이 좋다. Netflix에서는 canary가 그 조건을 다 갖췄다.
- 아카이브 이름에 애플리케이션 이름, 클러스터, 클래스패스 해시를 넣고, 로컬 결정과 경쟁(먼저 만든 쪽이 이김)으로 중앙 서비스를 없앴다.
- 실제 운영에서는 graceful shutdown(non-daemon 스레드), systemd의 프로세스 정리, JDK 25 단일 명령 뒤에서 동시에 뜨는 두 번째 JVM의 메모리 인자 상속이 함정이다.
- 다운로드가 critical path에 있으므로 Zstandard 프레임 단위 압축, input position 메타데이터를 이용한 병렬 다운로드, 저대역폭 fallback, 서명된 digest 검증을 갖췄다. 앞으로는 컨테이너 초기화나 이미지 sidecar로 다운로드를 앞당길 계획이다.
- JDK 25 기준 시작 시간 순 16% 개선을 얻었고, warm-up 개선은 compiled code 캐싱과 JDK 26의 `jcmd` recording 종료 기능(JDK 25 백포트 예정)에 기대를 건다.
