---
index: 55
id: VPLA472hkcs
title: "JDK 8 to 25 Without the Pain - Engineering a Modern Java Platform"
title_ko: "고통 없이 JDK 8에서 25로 - 현대적인 Java 플랫폼 엔지니어링"
speakers: ["Steve Poole (HeroDevs)"]
type: talk
category: tools
tags: ["Migration", "JDK 25", "jdeps", "jdeprscan", "Security Manager", "Serialization", "OpenRewrite", "Dependencies"]
tldr: "JDK 8에서 25로의 이전은 단순한 버전 업이 아니며, jdeps·jdeprscan 등 도구로 숨은 부채를 찾고 '시작 안 됨/크래시/조용한 동작 변화/재컴파일 시 깨짐' 네 범주의 변경 사항을 단계적으로 처리해야 한다는 실전 마이그레이션 가이드."
---

## 한눈에 보기
HeroDevs의 Steve Poole은 Java 8과 25 사이의 문서화된(혹은 잘 드러나지 않은) 변경 사항을 정리해 마이그레이션의 함정을 짚는다. New Relic 기준 여전히 약 30%가 Java 8, 35%가 Java 17에 머물러 있다. 그는 정적 분석 도구(jdeps, jdeprscan, jnativescan, javap, japicmp)와 런타임 플래그(`-XX:+PrintFlagsFinal`, `-Xlog:exceptions=info`, JFR 등)로 먼저 현황을 파악하라고 권한다. 변경 사항은 JVM이 시작되지 않는 것, 시작 후 크래시, 조용한 동작 변화, 재컴파일 후 깨짐의 네 범주로 나뉘며 조용한 변화가 가장 위험하다. 실제 난관은 대부분 의존성이며, 그럼에도 virtual threads, GC 개선, 약 20% 처리량 향상 등을 고려하면 JDK 25로 가서 6개월 주기를 따라가는 것이 더 안전하다는 결론이다.

## 주요 내용
### 마이그레이션은 버전 업이 아니다 [00:00]
- 발표자는 IBM에서 오랫동안 JVM 엔지니어링을 했고 현재 EOL 소프트웨어 지원 업체 HeroDevs 소속. 의존성 해석에 관한 책을 Maven committer Hervé와 집필 중
- 8→25는 17개 릴리스의 변화가 누적된 것. 운영 코드뿐 아니라 빌드·테스트 시점 의존성까지 모든 JAR 목록을 먼저 확보해야 함

### 문제를 찾는 도구들 [03:13]
- jdeps: 바이트코드에서 JDK 내부 API 의존성 탐지. 자기 코드뿐 아니라 모든 의존성에 실행
- jdeprscan `--for-removal`: 제거 예정/제거된 API 사용 탐지
- jnativescan(JDK 22+): JNI·FFM 네이티브 접근 사용 탐지. 지금은 경고지만 향후 오류가 될 항목을 미리 알려 줌
- javap 디스어셈블 + grep으로 특정 API 호출 탐색, japicmp로 의존성 신·구 버전의 바이너리 API 차이 비교
- `-XX:+PrintFlagsFinal`로 버전별 지원 플래그 목록을 비교해 스크립트·컨테이너의 런처 옵션 점검
- `-Xlog:exceptions=info`: 애플리케이션이 삼켜 버린 예외까지 모두 기록해 새로 발생하는 예외 발견
- Unsafe 경고 강제 옵션, JFR로 성능 프로파일 비교, `java.locale.providers=COMPAT`, `file.encoding=COMPAT`, `--finalization=disabled`, `--add-opens` 같은 임시 완화·사전 시험용 플래그(완화는 문제를 미룰 뿐)

### 범주 1: JVM이 시작되지 않음 [14:38]
- 폐기된 GC 플래그, GC 로깅 플래그, Security Manager 관련 시작 플래그가 런처에 남아 있으면 JVM이 즉시 실패
- 모든 실행 스크립트에서 해당 옵션을 찾아 제거하면 되는 비교적 쉬운 문제

### 범주 2: 시작 후 크래시 [15:41]
- JDK 내부에 대한 리플렉션(`setAccessible`)이 `InaccessibleObjectException`으로 실패. 삼켜질 수 있으니 예외 로깅으로 확인
- 제거된 패키지(Java EE 모듈, CORBA 등) → `NoClassDefFoundError`. 우회책 없이 재설계 필요
- Nashorn 제거: `getEngineByName("nashorn"/"js")`가 예외 대신 null을 반환해 NPE. 의존성 내부 사용 여부까지 확인
- `System.setSecurityManager` 호출 시 `UnsupportedOperationException`
- 모듈 사용 시 split package 금지
- class file 버전이 매 릴리스 바뀌므로 구버전 바이트코드 조작 도구는 새 클래스에서 실패. 해당 도구 의존성도 함께 업그레이드
- 네이티브 접근(JNI/FFM)은 `--enable-native-access` 필요
- `sun.misc.Unsafe` 메모리 접근 메서드 87개 중 79개가 제거 예정. `--sun-misc-unsafe-memory-access=debug`로 사용처 확인

### 범주 3: 조용한 동작 변화 [24:08]
- Security Manager 제거 후 `doPrivileged`는 그냥 통과. 권한 검사를 전제로 한 오래된 의존성에 잠재적 보안 문제
- 기본 locale 데이터가 CLDR 기반으로 바뀌어 같은 코드의 날짜·숫자 포맷 출력이 달라짐. locale 민감 테스트를 먼저 실행
- 기본 charset이 UTF-8로 변경: charset을 명시하지 않은 코드의 출력이 달라질 수 있음(Windows 파일 I/O 문제 언급)
- GC 기본값·모델 변화로 성능과 메모리 사용이 달라질 수 있어 JFR로 비교 필요
- Unsafe의 `objectFieldOffset` 등 객체 메모리 레이아웃에 의존한 코드는 객체 헤더 변화로 메모리를 망가뜨릴 수 있음
- ThreadGroup 기능 축소(`destroy`는 no-op, `stop/suspend/resume`은 예외)
- finalization 제거 방향: 외부 자원이 회수되지 않아 JVM 힙이 아닌 시스템 메모리가 고갈될 수 있음. JDK 18+에서 `--finalization=disabled`로 미리 시험

### 범주 4: 재컴파일 시 깨짐 [34:38]
- 재컴파일은 새 바이트코드 시퀀스로 성능 향상을 주지만 함정이 있음
- 직렬화: `serialVersionUID`를 명시하지 않았다면 JDK 25에서 재컴파일 시 계산 값이 달라져 기존 직렬화 데이터 역직렬화 시 `InvalidClassException`. Java 8에서 `serialver`로 값을 구해 코드에 명시한 뒤 재컴파일
- `_`는 이제 키워드라 식별자로 사용 불가
- 와일드카드 import 시 새 JDK 클래스(예: `java.lang.IO`)와 이름 충돌로 모호한 참조 오류
- 문자열 연결이 invokedynamic `makeConcatWithConstants`로 바뀌며 `toString` 호출 순서가 달라질 가능성(발표자는 실제 사례는 아직 못 찾았다고 언급)
- JDK 23부터 javac가 annotation processor를 기본으로 실행하지 않아 Lombok 등 생성 메서드가 누락될 수 있음
- nestmates로 inner class 접근이 빨라지는 성능상 이점

### 의존성과 공급망, 그리고 왜 JDK 25인가 [43:03]
- 코드 패턴 변경은 OpenRewrite 레시피로 대부분 자동화 가능. 진짜 난관은 의존성
- 일반적인 앱은 약 150개 의존성을 가지며 각각 테스트·보안·EOL 결정을 따로 내림. 코드의 약 90%가 남의 코드이고, 그중 유지보수되는 것은 22% 수준이라 대체 버전을 못 찾을 수도 있음
- 7가지 실천: 시작 플래그 감사, 클래스패스 전체에 jdeps, 의존성 목록 파악과 업그레이드 가능성 확인, `-Xlog:exceptions` 테스트, 기존 바이너리 실행과 재컴파일을 분리해 테스트, 재컴파일은 마지막에, 기계적 변경은 OpenRewrite
- JDK 25의 이점: virtual threads, GC 개선, 약 20% 처리량 향상, 다양한 벤더 지원. 25로 간 뒤 릴리스 주기를 따라가면 이런 큰 충격을 피할 수 있음

## 인상적인 포인트
- 변경 사항을 "시작 안 됨 / 크래시 / 조용한 변화 / 재컴파일 후 깨짐"으로 분류하고, 크래시보다 조용한 변화가 더 위험하다고 강조
- 명시하지 않은 `serialVersionUID` 때문에 재컴파일만으로 기존 직렬화 데이터를 못 읽게 되는 함정과 `serialver`를 이용한 해결법
- Nashorn 엔진 조회가 예외 없이 null을 반환해 의존성 깊은 곳에서 NPE로 터질 수 있다는 지적
- 애플리케이션 코드의 90%가 의존성이고 그중 22%만 유지보수된다는 수치

## 실무 적용 포인트
- 마이그레이션 전에 빌드·테스트 의존성까지 포함한 전체 JAR 목록에 jdeps와 `jdeprscan --for-removal`을 돌려 결과를 백로그로 만든다
- 새 JDK에서 첫 테스트를 할 때 `-Xlog:exceptions=info`를 켜서 삼켜진 예외를 찾고, `-XX:+PrintFlagsFinal`로 런처 옵션을 점검한다
- 직렬화 클래스는 재컴파일 전에 Java 8에서 `serialver`로 구한 `serialVersionUID`를 명시하고, charset과 locale을 코드에 명시해 기본값 변경 영향을 차단한다
- 기존 바이너리를 새 JDK에서 먼저 안정화한 뒤 재컴파일 단계를 따로 진행하고, Lombok 등 annotation processor 설정을 명시적으로 켠다
