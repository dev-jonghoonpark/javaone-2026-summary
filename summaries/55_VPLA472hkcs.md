---
index: 55
id: VPLA472hkcs
title: "JDK 8 to 25 Without the Pain - Engineering a Modern Java Platform"
title_ko: "고통 없이 JDK 8에서 25로 - 현대적인 Java 플랫폼 엔지니어링"
speakers: ["Steve Poole (HeroDevs)"]
type: talk
category: tools
tags: ["Migration", "JDK 25", "jdeps", "jdeprscan", "Security Manager", "Serialization", "OpenRewrite", "Dependencies"]
tldr: "JDK 8에서 25로의 이전은 단순한 버전 업이 아니다. jdeps·jdeprscan·-Xlog:exceptions 같은 도구로 숨은 부채를 찾고, '시작 안 됨 / 런타임 크래시 / 조용한 동작 변화 / 재컴파일 시 깨짐' 네 단계의 변경을 차례로 처리해야 한다. 가장 어려운 건 코드가 아니라 의존성과 조용한 변화다."
---

## 개요

Steve Poole은 수명이 끝난(end-of-life) 오픈소스 소프트웨어를 지원하는 HeroDevs의 developer advocate다. Java Champion이고, IBM에서 오래 JVM 엔지니어링을 했으며 JSR 326 spec lead, OpenJDK·Apache·Eclipse 커미터, London Java Community 커뮤니티 디렉터를 지냈다. Maven 커미터 Hervé Boutemy와 함께 『Practical Dependency Resolution: A Field Guide』를 쓰고 있다. 이 발표 내용은 그의 Substack 글 "How to migrate from Java 8 to Java..."(noregressions.substack.com)에 거의 그대로 정리돼 있다.

출발점은 "그냥 버전 올리는 거 아니야?"라는 흔한 기대다. 답은 "아니다, 전혀 아니다"다. 그는 Java 8과 25 사이에 문서화됐거나 제대로 문서화되지 않은 변경을 모두 모아 마이그레이션의 함정을 정리했다. 발표는 세 부분이다. 먼저 문제를 찾는 도구(정적 분석, 런타임 분석)를 소개하고, 이어서 변경 사항을 "시작 안 됨, 런타임 크래시, 동작은 하지만 틀림, 재컴파일 시 깨짐" 네 단계로 나눠 하나씩 짚는다. 마지막으로 진짜 어려운 부분인 의존성과 공급망 이야기를 하고, 월요일에 할 일 일곱 가지와 JDK 25로 가야 하는 이유로 마무리한다.

결론은 크래시는 쉬운 부분이고 걱정해야 할 것은 침묵이라는 것이다. 마이그레이션은 대부분 대규모 재작성이 아닌 '작업'일 뿐이지만, 실패는 주로 내 코드가 아닌 의존성에서 오고, 예외 없이 동작만 바뀌는 변경이 가장 위험하다.

## 문제의 모양 [02:05]

청중 대부분이 Java 개발자였고, Java 8과 17 사용자가 섞여 있었다. 슬라이드의 New Relic 2025 데이터도 비슷하다.

- 프로덕션 애플리케이션의 약 30%가 아직 JDK 8
- 약 35%가 JDK 17

8에서 25로 가는 길은 17개 릴리스의 변경을 한꺼번에 넘는 일이다. Java 8 코드를 그대로 25에서 컴파일하고 돌리는 게 마이그레이션이 아니고, 사전 준비를 해야 순탄하다. 망치로 될 때까지 두드릴 수도 있지만, 미리 알 수 있는 것은 미리 알아 두는 편이 낫다.

## 도구: 정적 분석과 런타임 분석 [03:13]

도구는 두 종류다.

![정적 분석 도구와 런타임 분석 도구 비교](../slides/55_VPLA472hkcs/04m05s.jpg)

| | 정적 분석 | 런타임 분석 |
|---|---|---|
| 대상 | 바이트코드와 class 파일 | 실행 중인 JVM |
| 시점 | 배포 전 | 통합·부하 테스트 중 |
| 찾는 것 | 선언된 의존성 | 실제 동작 |
| 놓치는 것 | 리플렉션, `Class.forName()`, 조건부 코드 경로, 런타임 전용 동작 | 테스트가 실행하지 않는 코드 경로 |
| 도구 | `jdeps`, `jdeprscan`, `jnativescan`, `javap`, `japicmp` | `-Xlog:exceptions=info`, `--sun-misc-unsafe-memory-access`, JFR + `jcmd`, `-Dfile.encoding=COMPAT`, `-Dfinalization=disabled` |

대부분 JDK에 포함돼 있다. 발표자가 거듭 강조한 원칙은 내 컴파일 결과물만이 아니라 모든 의존성에 대해 돌리라는 것이다. 런타임 의존성뿐 아니라 빌드·테스트 시점 의존성도 포함된다. Java 8에서 돌던 모든 것은 프로덕션이 아니더라도 25로 함께 옮겨야 하므로, 먼저 사용 중인 모든 JAR의 완전한 목록부터 확보해야 한다.

### jdeps --jdk-internals [04:15]

바이트코드를 스캔해 JDK 내부 API 의존성을 찾는다. 클래스패스의 모든 JAR에 대해 돌려야 한다.

```
$ jdeps --jdk-internals -cp 'libs/*' myapp.jar

myapp.jar -> java.base
  com.example.Reflector -> sun.misc.Unsafe
    (JDK internal API (jdk.unsupported))
  com.example.XmlHelper -> javax.xml.bind.JAXBContext
    (removed @since 11)
```

내부 API 리플렉션, 제거된 Java EE 패키지, `Unsafe` 사용, 네이티브 접근을 잡아 준다. 슬라이드의 팁은 이렇다. "전이 의존성에도 돌려라. 앱은 깨끗해도 라이브러리는 아마 아닐 것이다."

### jdeprscan --for-removal [05:50]

`jdeps`와 비슷하지만, 향후 릴리스에서 제거될 예정으로 표시된 API를 알려 준다. Java 8 코드에 돌려서 나온 항목은 그 사이 17개 릴리스 동안 이미 사라졌을 가능성이 크다. SecurityManager, `finalize()`, 제거된 API를 잡는다. 이것도 모든 의존성에 돌려야 한다. `--for-removal` 플래그는 실제로 사라질 것만 걸러 준다.

```
$ jdeprscan --for-removal --class-path 'libs/*' myapp.jar

class com/example/Sandbox uses deprecated method
  java/lang/System::setSecurityManager(Ljava/lang/
  SecurityManager;)V (forRemoval=true since 17)

class com/example/LegacyCleanup uses deprecated method
  java/lang/Object::finalize()V (forRemoval=true since 9)
```

### jnativescan [06:21]

JNI 호출과 FFM API 사용을 찾는다. JDK 22부터 들어간 도구라 JDK 8 코드베이스에는 없지만, 익혀 둘 가치가 있다. 이런 사용은 지금은 경고지만 미래 JDK에서는 오류가 된다. 발표자는 이 흐름을 짚는다. JDK는 이제 "다음에 무엇을 잃게 될지" 알려 주는 도구를 제공하고, 다음 업그레이드는 6개월 뒤다. 그러니 이 도구들을 익혀 두는 게 좋다. 이 도구는 `--enable-native-access`가 필요한 JAR을 짚어 준다.

```
$ jnativescan --class-path 'libs/*'

libs/native-helper-1.2.jar:
  com.example.NativeHelper uses restricted method
    java.lang.foreign.MemorySegment::reinterpret
  com.example.NativeHelper calls native method
    com.example.NativeHelper::nativeInit
```

### javap -c -v [07:23]

오래된 disassembler다. 바이트코드, 메서드 디스크립터, class 파일 버전, 모듈 속성, NestHost/NestMembers를 보여 주는 컴파일된 코드의 X-ray다. 다소 투박하지만 disassemble한 뒤 grep으로 특정 API 사용 여부를 찾을 수 있고, 직접 스캐너를 짜는 것도 어렵지 않다.

```
$ javap -c -v MyClass.class | head -20

Classfile MyClass.class
  Last modified ...; size 1234 bytes
  SHA-256 checksum ...
  Compiled from "MyClass.java"
public class com.example.MyClass
  minor version: 0
  major version: 69          <- JDK 25 class file
  flags: (0x0021) ACC_PUBLIC, ACC_SUPER
  ...
  NestHost: com.example.Outer   <- nestmate (JDK 11+)
```

class 파일 버전 불일치, nestmate 속성, 메서드 디스크립터, 문자열 연결 전략을 잡는다. 같은 소스를 JDK 8과 25로 각각 컴파일해 바이트코드 차이를 비교하면 마이그레이션 위험이 드러난다.

### japicmp [07:50]

두 JAR의 API를 바이너리 관점에서 비교하는 도구(플러그인)다. 업그레이드하면서 의존성도 올린다면, 예컨대 오래된 Tomcat 버전 사이의 API 차이를 구할 때 쓴다. 더 나아가 그 차이를 `javap` 결과와 대조해 내 코드가 영향받는지 확인할 수 있다. Maven 플러그인, Gradle 플러그인, CLI로 쓸 수 있고 바이너리 비호환과 소스 비호환을 구분해 보고한다.

```
$ java -jar japicmp.jar --old lib-1.0.jar --new lib-2.0.jar

***  MODIFIED CLASS: com.example.DataService
  ===  MODIFIED METHOD: getVal()
    RETURN TYPE CHANGED: Object -> String
    BINARY INCOMPATIBLE
    SOURCE COMPATIBLE
  ---  REMOVED METHOD: legacyProcess(String)
    BINARY INCOMPATIBLE
    SOURCE INCOMPATIBLE
```

슬라이드의 문구는 "업그레이드하는 모든 의존성에 돌려라. 버전 번호는 거짓말을 하지만 japicmp는 그렇지 않다"이다. semver가 알려 주지 않는 바이너리·소스 비호환의 틈을 잡는다.

### -XX:+PrintFlagsFinal diff [08:26]

JVM이 지원하는 모든 플래그를 출력한다. 현재 JDK와 목표 JDK에서 각각 뽑아 비교하면, 시작을 막을 수 있는 제거·이름 변경·기본값 변경 플래그를 미리 찾을 수 있다.

```
$ java8  -XX:+PrintFlagsFinal -version 2>&1 | sort > flags8.txt
$ java25 -XX:+PrintFlagsFinal -version 2>&1 | sort > flags25.txt
$ diff flags8.txt flags25.txt | grep "^[<>]"

< bool UseConcMarkSweepGC = false
< uintx MaxPermSize = 85983232
< bool PrintGCDetails = false
> bool UseCompactObjectHeaders = true   <- JDK 25 new
```

컨테이너, 스크립트 등 Java를 띄우는 모든 런처의 커맨드라인에 쓸모없어진 옵션이 있을 수 있다. 마이그레이션마다 한 번 해 두면 시작 실패 디버깅 시간을 크게 줄인다.

### 런타임 도구 [09:29]

통합 테스트와 부하 테스트 중에 돌리는 도구들이다.

**-Xlog:exceptions=info**는 JVM이 만드는 모든 예외를 로그로 남긴다. 애플리케이션이 삼켜 버린 예외도 포함된다. 발표자는 "가장 덜 쓰이는 마이그레이션 도구"라고 부른다. 의존성이 예상하지 못한 새 예외가 발생해 조용히 삼켜질 수 있는데, 그런 예외를 찾아낸다.

```
$ java -Xlog:exceptions=info -jar myapp.jar 2>&1 | grep -i \
    "InaccessibleObject\|IllegalAccess\|NoClassDef\|NoSuchMethod"

[0.234s] java.lang.reflect.InaccessibleObjectException
  Unable to make field private final byte[]
  java.lang.String.value accessible:
  module java.base does not "opens java.lang" to unnamed

[1.456s] java.lang.NoClassDefFoundError:
  javax/xml/bind/JAXBContext
```

리플렉션 실패, 누락된 클래스, Nashorn의 null 반환, ASM 버전 불일치를 프레임워크가 잡아서 숨기더라도 드러낸다. 프레임워크가 `InaccessibleObjectException`을 잡고 조용히 fallback하는 경우가 있는데, 이 플래그로 그 fallback을 볼 수 있다.

**sun.misc.Unsafe 관련 플래그**는 최근 Maven 등에서 보이는 "terminally deprecated method" 경고와 관련 있다. 플래그로 경고를 강제하거나 오류로 바꿔 곧 사라질 방식으로 `Unsafe`를 쓰는 곳을 찾을 수 있다. 모드는 네 가지다.

```
=warn    Warning on first use per call site (JDK 25 default)
=debug   Full stack trace on EVERY call (use for migration)
=deny    Throws on use - simulates JDK 26 (use in CI)
=allow   Suppresses all warnings (escape hatch only)

$ java --sun-misc-unsafe-memory-access=debug -jar myapp.jar

WARNING: A terminally deprecated method in sun.misc.Unsafe
  has been called
WARNING: sun.misc.Unsafe::objectFieldOffset
WARNING: by com.google.common.cache.Striped64 (guava.jar)
  at com.google.common.cache.Striped64.<clinit>
```

리플렉션 접근이나 `Class.forName`처럼 `jdeps`가 놓치는 경우까지 포함해 모든 `Unsafe` 메모리 접근 사용을 잡는다.

**Java Flight Recorder(JFR)**는 훌륭한 분석 도구인데 의외로 잘 쓰이지 않는다. 8에서 25 사이에는 성능에 큰 영향을 줄 수 있는 GC 기본값 변경이 있으므로, 미리 성능 프로파일을 기준선으로 잡아 두고 비교해야 한다. 슬라이드는 JDK 8에서 기준선을 기록하고 같은 워크로드를 JDK 25에서 기록해 비교하라고 권한다. GC와 스레딩 프로파일은 다르게 나올 것이다.

```
# Start recording during test run:
$ java -XX:StartFlightRecording=duration=60s,\
    filename=migration-test.jfr -jar myapp.jar

# Or attach to a running JVM:
$ jcmd <pid> JFR.start duration=60s filename=test.jfr

# Compare in JDK Mission Control (JMC):
# GC pauses, allocation rates, thread contention,
# exception frequency, class loading
```

GC 성능 변화, 스레드 경합 변화, 할당률 차이, 조용한 동작 drift를 잡는다.

문제를 잠시 미루거나 변경을 미리 시험해 보는 플래그도 있다. `-Djava.locale.providers=COMPAT`, `-Dfile.encoding=COMPAT`, finalization 비활성화(슬라이드 표기 `-Dfinalization=disabled`, JDK 18 이상), 모듈 관련 `--add-opens` 등이다. finalization 비활성화처럼 마이그레이션 전에 변경의 영향을 미리 확인하는 용도로 쓸 수 있다. 다만 우회 플래그를 쓰면 문제를 미루는 것일 뿐 해결한 것은 아니다. 슬라이드의 설명은 다음과 같다.

```
-Dfile.encoding=COMPAT
  Restores pre-JDK 18 charset defaults.
  Use while fixing FileReader/FileWriter calls.

-Djava.locale.providers=COMPAT,CLDR
  Falls back to old JRE locale data where available.
  Use while fixing locale-sensitive assertions.

-Dfinalization=disabled
  Disables all finalisers. Tests whether your app
  depends on finalize() for resource cleanup.

--add-opens java.base/java.lang=ALL-UNNAMED
  Opens JDK internals to unnamed modules.
  Use while upgrading frameworks that reflect.
```

슬라이드는 이런 플래그 하나하나에 마감일이 있는 추적 이슈가 있어야 한다고 강조한다. "`--add-opens` 플래그가 마흔 개인 프로젝트는 마이그레이션하지 않은 프로젝트다."

### 도구와 문제의 대응 [13:00]

![도구별로 찾아내는 문제 매핑](../slides/55_VPLA472hkcs/13m35s.jpg)

앞에서 소개한 도구가 각각 어떤 문제를 잡는지 한 장으로 정리한 슬라이드다. 이후 각 변경 항목마다 어떤 도구로 감지하는지 함께 표시된다. 도구 소개는 "다섯 개의 명령"으로 마무리된다.

```
# 1. Internal API usage
jdeps --jdk-internals -cp 'libs/*' myapp.jar

# 2. Deprecated-for-removal APIs
jdeprscan --for-removal --class-path 'libs/*' myapp.jar

# 3. Native access (JDK 22+)
jnativescan --class-path 'libs/*'

# 4. Flag audit
diff <(java8 -XX:+PrintFlagsFinal -version 2>&1|sort) \
     <(java25 -XX:+PrintFlagsFinal -version 2>&1|sort)

# 5. Swallowed exceptions (run your test suite)
java -Xlog:exceptions=info -jar myapp.jar 2>&1 \
  | grep -i "Inaccessible\|IllegalAccess\|NoClassDef"
```

이 결과물은 코드 변경이 아니라 위험 목록이다. 고치기 전에 문제의 크기부터 재는 단계다.

## 무엇이 바뀌었나: 네 단계의 고통 [13:37]

버전별 변경 목록은 두 페이지 분량이다. 8에서 25로 가면 이 중 대부분을 만나게 된다. 첫 페이지(JDK 9~17)는 다음과 같다.

![JDK 9~17 버전별 깨지는 변경 목록](../slides/55_VPLA472hkcs/13m50s.jpg)

JDK 9 하나에서만 깨지는 변경이 일곱 개다. 슬라이드는 이를 "첫 번째 벽"이라 부른다. 발표자는 이 변경들을 네 범주로 나눴다.

![네 단계의 고통: Won't Start, Crashes at Runtime, Runs But Wrong, Recompilation Surprises](../slides/55_VPLA472hkcs/14m20s.jpg)

1. **Won't Start**: JVM이 실행을 거부한다.
2. **Crashes at Runtime**: 시작은 하지만 예외를 던진다.
3. **Runs But Wrong**: 오류 없이 동작만 달라진다.
4. **Recompilation Surprises**: 옛 바이너리는 돌지만 재컴파일하면 깨진다.

## 1단계: 시작되지 않음 [14:38]

### 쓸모없어진 GC 플래그

인식할 수 없는 VM 옵션이 있으면 JVM은 즉시 종료한다. CMS는 JDK 14에서 제거됐고(JEP 363), PermGen은 JDK 8에서 제거됐지만 플래그는 JDK 15 무렵까지 용인됐다. 이런 플래그는 몇 년째 아무도 점검하지 않은 시작 스크립트, Docker entrypoint, Kubernetes 매니페스트에 숨어 있다.

```
-XX:+UseConcMarkSweepGC     -> JVM refuses to start
-XX:+CMSIncrementalMode     -> JVM refuses to start
-XX:+UseParNewGC            -> JVM refuses to start
-XX:MaxPermSize=256m        -> JVM refuses to start
```

런처의 Java 8을 25로 바꾸기만 해도 바로 실패할 수 있다. 양쪽 JDK에서 `-XX:+PrintFlagsFinal`을 뽑아 diff하면 찾을 수 있다.

### Security Manager 시작 플래그

Security Manager는 JEP 486(Permanently Disable the Security Manager)으로 영구 비활성화됐다. 그런데 완전히 사라진 게 아니라서, 시작 시 Security Manager를 설정하면 더 이상 지원되지 않아 실패한다. 슬라이드에 따르면 JDK 24부터 시작 시 Security Manager를 켜려는 시도는 치명적 오류이고, JVM은 `main()`에 도달하기 전에 오류를 출력하고 종료한다.

```
java -Djava.security.manager=MyManager -jar app.jar

# Error occurred during initialization of VM
# java.lang.Error: A command line option has attempted
# to allow or enable the Security Manager.
# Enabling a Security Manager is not supported.
```

시작 스크립트와 Docker entrypoint에서 `-Djava.security.manager`를 찾아야 한다. 슬라이드에는 Oracle JDK 25 Security Guide, Inside Java 팟캐스트(Sean Mullan), Foojay의 "The Security Manager is dead" 가이드가 참고 자료로 올라와 있다.

### 쓸모없어진 GC 로깅 플래그

JDK 9에서 옛 GC 로깅 플래그가 unified logging 프레임워크로 대체됐다(JEP 158). 옵션이 인식되지 않거나 무시된다. 옛 로그 형식을 파싱하던 스크립트도 출력 구조가 완전히 달라졌으니 고쳐야 한다.

```
# Old (JDK 8):
-verbose:gc -XX:+PrintGCDetails -XX:+PrintGCTimeStamps

# New (JDK 9+):
-Xlog:gc*:file=gc.log:time,uptime,level,tags
```

이 단계는 대체로 명확하다. 더 이상 지원되지 않는 커맨드라인 옵션을 모든 스크립트에서 찾아 고치면 된다.

## 2단계: 시작은 하지만 크래시 [16:46]

### JDK 내부 리플렉션

내부 요소에 대한 리플렉션 규칙이 강화됐다. JEP 396(JDK 16)은 강한 캡슐화를 기본값으로 바꿨고, JEP 403(JDK 17)은 `--illegal-access` 플래그를 없애 리플렉션 우회로를 막았다. `setAccessible`을 호출하면 `InaccessibleObjectException`이 난다. 슬라이드는 이것을 가장 흔한 런타임 실패로 꼽는다. Spring, Hibernate, Gson, Jackson처럼 JDK 내부 필드에 `setAccessible(true)`를 호출하는 프레임워크가 실패하고, 스택 트레이스는 내 코드가 아니라 프레임워크를 가리킨다.

```java
// Typical framework code that breaks:
Field f = SomeJdkClass.class.getDeclaredField("internalField");
f.setAccessible(true);  // -> InaccessibleObjectException on JDK 17+

// Workaround:
--add-opens java.base/java.lang=ALL-UNNAMED
```

 이 예외는 아무도 예상하지 않으니 삼켜지기 쉽고, 앞의 `-Xlog:exceptions=info`가 바로 이런 경우를 위한 것이다. 대응은 `jdeps --jdk-internals`로 내부 API 사용을 찾고, 예외 로깅으로 무엇이 잡히거나 삼켜지는지 보는 것이다. 참고 자료로 Oracle 마이그레이션 가이드, Nicolai Parlog의 `--add-opens` 글, OpenRewrite의 Java 17 마이그레이션 레시피가 제시됐다.

### 제거된 Java EE 패키지

JAXB, JAX-WS, `@PostConstruct`, `@Resource`, CORBA가 JDK 11에서 모두 제거됐다(JEP 320). 이 실패는 lifecycle 콜백, XML marshalling 엣지 케이스, 애너테이션 기반 설정처럼 단위 테스트가 거치지 않는 코드 경로에서 나타난다.

```
@PostConstruct   -> NoClassDefFoundError
JAXBContext      -> NoClassDefFoundError
DatatypeConverter.printBase64Binary() -> NoClassDefFoundError

# Fix: add Jakarta EE replacements
jakarta.annotation:jakarta.annotation-api:3.0.0
jakarta.xml.bind:jakarta.xml.bind-api:4.0.2
```

`jdeprscan --for-removal`로 찾거나 JDK 11 이상으로 컴파일해 보면 드러난다. 사라진 것은 사라진 것이라 우회책은 없고, 어떻게 다시 구현할지 정해야 한다.

### Nashorn 제거

JDK 15에서 Nashorn이 제거됐다(JEP 372). 문제는 `getEngineByName("nashorn")`이 예외가 아니라 `null`을 돌려준다는 점이다. NPE는 그 다음 줄에서 터지므로 전혀 다른 버그처럼 보인다.

```java
ScriptEngine engine = new ScriptEngineManager()
    .getEngineByName("nashorn");
// engine is null on JDK 15+
// next line -> NullPointerException
engine.eval("var x = 1;");
```

Nashorn은 템플릿 엔진, 룰 엔진, 관리 콘솔, 빌드 도구에 숨어 있다. JDK에 내장돼 있었으니 별도 의존성으로 드러나지도 않는다. 의존성 트리 안의 누가 뒤에서 작은 JavaScript를 돌리고 있는지 알기 어렵다. 선택지는 둘이다. 런타임에 실패로 감지하거나, `javap` 같은 도구로 내 코드와 의존성의 바이너리에서 `getEngineByName("nashorn")`이나 `getEngineByName("js")` 호출을 찾는 것이다.

### setSecurityManager 호출 [19:56]

코드에서 `System.setSecurityManager`를 호출하면 `UnsupportedOperationException`이 난다. 슬라이드에 따르면 JDK 24 이상에서 런타임에 Security Manager를 설치하는 코드는 무조건 크래시하고, 이를 바꿀 플래그는 없다. 옛 앱 서버, bndtools, 자체 샌드박싱, RMI 보안이 해당된다.

```java
System.setSecurityManager(new MySecurityManager());
// -> UnsupportedOperationException:
//    "The Security Manager is deprecated and will be
//     removed in a future release"
```

바로 터지니 알기 쉽고 고치기도 쉽다. `jdeprscan`이나 코드베이스에서 `setSecurityManager` 검색으로 찾는다. 발표자는 Security Manager가 처음부터 좋지 않은 설계였다고 덧붙인다. 그 자리에 있었기 때문에 안다고 한다.

### Split package [20:59]

모듈을 쓴다면, 같은 패키지 이름이 두 모듈에 나뉘어 있는 split package는 더 이상 허용되지 않고 시작 시 실패한다(JDK 9, `LayerInstantiationException`). 클래스패스에서는 문제가 되지 않고, JPMS가 패키지 단일 소유를 강제하는 모듈 경로에서만 생긴다. 청중 중 모듈 사용자는 거의 없었다.

```java
// javax.annotation in your app JAR
// + javax.annotation in a JDK module
// = LayerInstantiationException

// Fix: stay on classpath (still works on JDK 25)
// or resolve the duplicate package
```

`jdeps`로 겹치는 패키지를 찾거나, 모듈 경로에서 실제로 실행해 본다.

### class 파일 버전 [21:30]

class 파일 버전 번호가 이제 릴리스마다 바뀐다. 그래서 class 파일을 읽는 도구도 함께 올려야 한다. 형식이 사실상 같더라도 버전 번호가 바뀌었으니, Java 8용 옛 바이트코드 조작 도구로 Java 25용으로 컴파일된 내 코드나 의존성을 읽으면 예외가 난다. 대부분의 의존성은 그대로 둬도 되지만 이런 도구는 반드시 함께 업그레이드해야 한다. 발표자는 형식이 안 바뀌어도 매 릴리스 버전 번호를 올리는 정책이 짜증스럽다고 솔직히 말했다.

슬라이드에 따르면 JDK 25의 class 파일 버전은 69.0이고, ASM 9.8 이상과 ByteBuddy 1.17.5 이상이 필요하다. 옛 버전은 APM 에이전트, Mockito, Hibernate 바이트코드 enhancement, 자체 transformer 깊은 곳에서 엉뚱한 오류 메시지와 함께 실패한다.

```
// The error you get:
IllegalArgumentException: Unsupported class file
  major version 69

// Minimum versions:
ASM 9.8+  •  ByteBuddy 1.17.5+  •  Mockito 5.x+
```

전이 의존성을 포함한 전체 의존성 트리에서 ASM과 ByteBuddy 버전을 확인한다.

### --enable-native-access 없는 네이티브 접근 [22:30]

JNI 호출과 FFM API 사용에 이제 명시적 허가가 필요하다. 보안 노출을 줄이려는 조치다. JDK 25에서는 경고, 미래 JDK에서는 예외다.

```
# Detect which JARs make native calls:
jnativescan --class-path 'libs/*' --module-path mods

# Fix:
java --enable-native-access=ALL-UNNAMED -jar app.jar
```

`jnativescan`(JDK 22+)이나 JDK 25 로그의 런타임 경고로 감지한다. 관련 JEP는 JEP 472(Prepare to Restrict the Use of JNI)와 JEP 454(FFM API)다. 네이티브 접근이 왜 그렇게 많은지는 따로 따져 볼 문제다.

### sun.misc.Unsafe 메모리 접근 메서드 [23:30]

`Unsafe` 메서드 87개 중 79개가 제거 경로에 있다. JDK 25는 처음 쓸 때 경고하고, JDK 26부터는 `UnsupportedOperationException`을 던진다. 사용처는 거의 항상 내 코드가 아니라 의존성이다. Maven, Guava, JavaFX, OpenTelemetry가 모두 경고를 낸다. `Unsafe`는 원래 JDK가 자체 Java 코드에서 쓰려고 만든 지저분한 기능의 모음이었고, 애플리케이션이 쓰라고 만든 게 아니었다.

```
--sun-misc-unsafe-memory-access=debug   # full stack traces
--sun-misc-unsafe-memory-access=deny    # simulate JDK 26
--sun-misc-unsafe-memory-access=allow   # suppress (escape hatch)
```

테스트 스위트에 `=debug`를 켜고 `jdeps --jdk-internals`를 함께 돌려 찾는다.

## 3단계: 돌아가지만 틀림 [24:08]

크래시도 오류도 없이 동작만 달라지는 범주다.

### Security 경로가 조용히 성공함

Security Manager가 사라지면서 `AccessController.doPrivileged()`는 아무 검사 없이 바로 실행되고, `System.getSecurityManager()`는 항상 `null`을 돌려준다. `SecurityException`을 던지던 메서드도 더는 던지지 않는다. `SecurityException`으로 어떤 작업을 막던 코드라면, 그 예외가 오지 않으니 작업이 그대로 실행된다. 직접 Security Manager를 쓰지 않더라도, 권한을 요청하는 옛 의존성이 있다면 이론적으로 보안 구멍이 될 수 있다. `catch(SecurityException`, `doPrivileged()`, `checkPermission()`, `getSecurityManager() != null`을 검색해서 찾는다. 발표자는 Security Manager 제거가 애초에 넣지 않은 것에 버금가게 좋은 일이지만 이런 거친 모서리가 남았다고 평했다.

### CLDR 로케일 데이터 [26:15]

JDK 9는 기본 로케일 데이터를 JRE 자체 데이터에서 Unicode CLDR로 바꿨다(JEP 252). 보고서 파일명, 인보이스, 로그 타임스탬프처럼 포맷된 출력을 저장한다면 출력이 조용히 바뀐다. 일본 연호, 아랍 숫자, 동남아 로케일이 가장 크게 영향받는다.

![CLDR 로케일 데이터 변경 전후의 날짜 포맷 차이](../slides/55_VPLA472hkcs/26m25s.jpg)

슬라이드의 예시는 같은 2017년 날짜를 같은 코드로 포맷했는데 이전에는 `2017 Mar 12 14:05`였던 출력이 이후에는 태국 숫자와 태국 월 표기로 나오는 경우다.

```java
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

public static void main(String[] args) {
    LocalDateTime now = LocalDateTime.of(2017, 3, 12, 14, 5);
    DateTimeFormatter fmt =
        DateTimeFormatter.ofPattern("yyyy MMM dd HH:mm",
            Locale.forLanguageTag("th-TH"));
    System.out.println(now.format(fmt));
}
```
 코드는 그대로인데 기본값 선택이 바뀌어 결과가 달라진다.

```
// Workaround:
-Djava.locale.providers=COMPAT,CLDR

// Fix: stop asserting on exact formatted strings.
// Use structured date representations.
```

여러 나라에서 코드를 돌린다면 로케일에 민감한 테스트를 먼저 돌려 JDK 8과 25의 출력을 비교해야 한다. 문제가 있다는 사실 자체를 알아채기 어렵다는 점이 까다롭다.

### UTF-8 기본 charset [28:18]

JDK 18(JEP 400)부터 모든 플랫폼에서 기본 charset이 UTF-8이다. 이전에는 서유럽 Windows에서 windows-1252, 일본에서 windows-31j였다. Maven에서 UTF-8을 속성으로 지정하듯 표준화를 원했는데, 실제로 표준이 되자 출력이 달라지는 부작용이 생겼다.

![UTF-8 기본 charset 변경으로 인한 Windows의 조용한 파일 I/O 손상](../slides/55_VPLA472hkcs/28m45s.jpg)

- 파운드 기호 `£`는 0xA3(1바이트)에서 0xC2 0xA3(2바이트)로 바뀌었다.
- "Price €100 – 東京"은 JDK 18 이전 기본값(windows-1252)에서 15바이트로 인코딩돼 디코딩하면 "Price €100 – ??"가 되고, JDK 18 이후(UTF-8)에는 21바이트로 원문이 보존된다.
- macOS 개발자는 이 문제를 보지 못하고, Linux CI도 보지 못한다. Windows 프로덕션에서만 조용히 데이터가 손상된다.

운영체제나 사람과 주고받는 데이터가 있는 곳 어디서든 문제가 될 수 있다. 고치는 동안은 `-Dfile.encoding=COMPAT`로 버틸 수 있지만 언젠가 해결해야 한다. charset을 명시하지 않은 `FileReader`, `FileWriter`, `InputStreamReader`를 찾아 고친다.

### 기본 GC 변경 [29:20]

JDK 9에서 기본 GC가 Parallel GC에서 G1로 바뀌었다(JEP 248). 오류는 없지만 pause 특성, 메모리 레이아웃, 튜닝 옵션이 다르다. `-XX:NewRatio`, `-XX:MaxGCPauseMillis` 같은 플래그는 G1에서 의미가 다르거나 아무 효과가 없다. 다른 GC를 쓰게 되니 메모리가 부족해질 수도 있다. JDK 8의 성능 기준선은 다시 프로파일링하기 전에는 의미가 없다.

```
# Check which GC is active:
java -XX:+PrintFlagsFinal -version 2>&1 | grep UseG1GC

# Compare with JFR:
java -XX:StartFlightRecording=duration=60s,filename=gc-test.jfr
```

옛 JDK와 새 JDK의 JFR 기록에서 GC pause 분포를 비교한다. 새 GC 모델이 내 워크로드에 맞는지 확인하는 단계다.

### Compact header가 캐시된 필드 오프셋을 깨뜨림 [30:23]

JEP 519로 객체 헤더가 128비트에서 64비트로 줄었다(슬라이드 기준). `Unsafe.objectFieldOffset()`으로 오프셋을 구해 캐시하면서 헤더 크기가 고정이라고 가정한 라이브러리는 이제 틀린 오프셋을 쓴다. 모든 객체의 모든 필드 위치가 바뀌었기 때문이다.

```java
// The cached offset was calculated assuming 128-bit header:
long OFFSET = UNSAFE.objectFieldOffset(
    MyClass.class.getDeclaredField("count"));
// Header shrank -> offset is now wrong -> reads wrong memory
```

결과는 쓰레기 데이터, 힙 손상, 뒤늦은 크래시다. 메모리에 직접 쓰는 코드라 시스템에 심각한 손상을 줄 수 있다. 앞의 `Unsafe` 제한으로 잡히기를 바라지만, `Unsafe`를 다시 허용하는 게 만능 해법은 아니다. 코드 자체가 틀렸다면 버려야 한다. 내 코드보다 의존성에 있을 가능성이 크다. `--sun-misc-unsafe-memory-access=debug`를 켜고 바이트코드에서 `objectFieldOffset`을 검색한다.

### ThreadGroup 기능 저하 [31:26]

`ThreadGroup`은 완전히 사라지지 않았지만 실질적으로 하는 일이 없다. `destroy()`는 no-op이 됐고(JDK 16), `stop`, `suspend`, `resume`을 호출하면 JDK 20부터 `UnsupportedOperationException`이 난다. 17에서는 만나지 않지만 25로 가면 만난다. 스레드 그룹의 daemon 상태도 JDK 16부터 무시된다. 슬라이드 표현대로 "스레드 그룹은 여전히 있지만 시킨 일을 하지 않는다". `ThreadGroup.destroy()`, `ThreadGroup.stop()`, daemon 스레드 그룹 사용을 검색해 찾는다. 발표자는 이런 변경의 설계 의도가 더 이상 쓰지 말아야 할 것을 쓰고 있다는 사실을 알려 주려는 것이라 본다.

### Finalization [32:30]

finalization은 외부 자원 관리를 돕겠다고 넣은 고약한 해킹이었고, 발표자는 이것이 추가될 때 그 자리에 있었다며 후회스러운 결정이었다고 말한다. `Object.finalize()`는 JDK 9에서 deprecated됐고 제거 예정이다. JDK 18부터는 finalization을 비활성화한 상태로 실행해 시스템이 깨지는지 시험할 수 있다. 깨지지 않으면 괜찮다. Java 8 시절 의존성에는 finalization을 쓰는 것이 있을 수 있다. finalization이 동작하지 않으면 정리가 일어나지 않아 외부 자원이 회수되지 않고, JVM 메모리가 아니라 시스템 메모리가 바닥날 수 있다. 의존성 중 `finalize`를 쓰는 곳이 있는지 살펴볼 가치가 있다. 슬라이드는 JVM이 finalizer를 제때, 혹은 아예 실행하지 않는 쪽으로 점점 공격적으로 바뀐다고 지적하고, 해법으로 try-with-resources와 `Cleaner`를 든다.

```
# Test with finalisation disabled:
java -Dfinalization=disabled -jar app.jar

# If it breaks -> you have finaliser dependencies to fix
```

## 4단계: 재컴파일 시 깨짐 [34:38]

옛 바이너리를 JDK 25에서 문제없이 돌렸다면 이제 재컴파일하고 싶어진다. 8에서 25로 옮기는 것만으로도 성능이 크게 좋아지지만, 재컴파일하면 새 바이트코드 시퀀스를 컴파일러와 JIT이 더 잘 다루므로 추가 이득이 있다. 그런데 여기에도 함정이 있다.

### 직렬화 drift [35:42]

직렬화된 데이터 형식은 클래스의 모양(필드의 타입과 순서 등)으로 정해진다. 명시적인 `serialVersionUID`가 없는 클래스는 UID를 계산하는데, 이 값이 JDK 버전에 따라 달라질 수 있다. 클래스를 바꾸지 않고 재컴파일하지 않았다면 Java 8에서 직렬화한 데이터를 25에서 읽을 수 있다. 하지만 JDK 25로 재컴파일하면 계산된 UID가 바뀌어 역직렬화할 때 `InvalidClassException`이 난다.

문제는 마이그레이션 며칠 뒤 캐시를 읽는 시점처럼 역직렬화하는 순간에야 드러난다는 점이다. 테스트에는 옛 JDK에서 직렬화한 fixture가 없다.

해결 절차는 다음과 같다(UID를 이미 직접 지정했다면 문제없다).

1. Java 8 바이너리에 `serialver` 도구를 돌려 현재 UID 값을 얻는다.
2. 코드에 `serialVersionUID = <그 값>`을 추가한다.
3. JDK 25로 재컴파일한다. 이제 JVM은 UID를 계산하지 않고 지정된 값을 쓰므로 기존 데이터를 읽을 수 있다.

슬라이드에는 `javac --release 8`로는 해결되지 않는다는 주의도 있다. 앞으로 작성할 코드에는 `private static final long serialVersionUID = 1L;`을 넣고, 더 나은 해법은 Java 기본 직렬화를 그만 쓰고 JSON, Protobuf, Avro를 쓰는 것이다. 서로 다른 버전이 섞인 데이터가 생기면 수습 비용이 매우 크니 주의해야 한다.

### 식별자로 쓴 언더스코어 [38:53]

JDK 9는 `_`를 키워드로 예약했다(JEP 213). `int _ = 10;`을 쓴 JDK 8 바이너리는 JDK 25에서 문제없이 돌지만, JDK 9 이상으로 재컴파일하면 "as of release 9, '_' is a keyword" 오류가 난다. JDK 22부터 `_`는 unnamed variable이다(JEP 456). 발표자도 `_`를 식별자로 쓸 수 있다는 걸 몰랐다고 한다. 목표 JDK로 컴파일하면 컴파일러가 알려 준다.

### java.lang.IO star-import 충돌 [39:15]

JDK 25는 `java.lang.IO`를 추가했다(JEP 512). `java.lang`은 모든 소스 파일에 암묵적으로 import되므로, 자체 `IO` 클래스를 가진 애플리케이션은 재컴파일 시 충돌한다.

```java
// Your code:
public class IO { ... }  // works on JDK 8-24

// JDK 25: error: reference to IO is ambiguous
//   both class com.example.IO and class java.lang.IO match
```

일반화하면, star import 여러 개가 같은 이름의 클래스를 가져올 때(`java.util.List`와 `java.awt.List`처럼) 생기는 모호한 참조 문제다. JDK가 새 클래스를 추가하면 언제든 생길 수 있는, 사소하지만 귀찮은 문제다.

### 문자열 연결 순서 [39:55]

`a + b + c` 같은 문자열 연결은 JDK 9부터 재컴파일하면 `invokedynamic`(`makeConcatWithConstants`)을 쓰는 바이트코드로 컴파일된다(JEP 280). 대부분은 신경 쓸 필요가 없다. 그런데 `invokedynamic`의 동작 방식 때문에 append 순서, 정확히는 각 객체의 `toString()` 호출 순서가 달라질 수 있다. `toString()`이 계산을 수행한다면 출력 순서가 예상과 달라질 수 있다. 발표자는 자료를 읽고 원리는 이해했지만 실제 사례는 아직 찾지 못했다고 밝혔다. 재컴파일 후 "왜 B가 A보다 먼저 나오지?" 같은 일이 생기면 이것을 의심해 볼 수 있다. 재컴파일한 코드에만 해당하고, 옛 JDK 8 바이너리는 여전히 `StringBuilder` 경로를 쓴다.

```
// javap on JDK 8 binary: StringBuilder.append chains
// javap on JDK 25 binary: invokedynamic makeConcatWithConstants

// Same source, different bytecode, different toString() order
```

같은 소스를 두 JDK로 컴파일해 `javap -c -v` 결과를 비교하면 찾을 수 있다.

### Lombok 함정 [41:00]

더 일반적으로는 애너테이션 처리 문제다. 발표자에 따르면 Java 23부터 `javac`는 기본적으로 애너테이션 프로세서를 실행하지 않는다. 클래스패스에서 자동으로 발견되던 프로세서(대표적으로 Lombok)가 돌지 않아 코드가 생성되지 않는다. 그 사실은 클래스를 로드해 메서드를 호출하려는 순간에야 알게 된다. 슬라이드 제목대로 빌드는 "성공"하지만 Lombok이 만들어야 할 getter, setter, builder가 모두 빠져 있고, 하류에서 `NoSuchMethodError`가 난다. JDK 25 class 파일을 지원하려면 Lombok 1.18.42 이상이 필요하다. 해결책은 Lombok을 1.18.42 이상으로 올리고, `maven-compiler-plugin`이나 Gradle의 `compileOnly` + `annotationProcessor` 설정에 애너테이션 프로세서를 명시적으로 선언하는 것이다.

### Nestmate 접근: 도움이 되는 변화 [41:59]

JDK 11 이상에서 재컴파일하면, 내부 클래스의 private 접근을 위해 생성하던 합성 `access$000` 브리지 메서드가 NestHost/NestMembers 속성으로 바뀐다(JEP 181). class 파일이 작아지고, 보안 모델이 나아지고, 스택 트레이스가 깔끔해진다. 동작은 같고 바이트코드는 줄며 디버깅은 쉬워진다. 슬라이드는 "실제로 원하는 재컴파일 서프라이즈"라고 표현했다. 내부 클래스를 많이 쓰면 재컴파일만으로 성능 이득이 있다. `javap -c -v`로 NestHost/NestMembers 속성을 확인할 수 있다.

## OpenRewrite로 기계적 작업 자동화 [43:03]

지금까지 말한 대부분은 대규모 재작성이 아니라 그냥 작업이다. 그리고 많은 패턴에 이미 OpenRewrite 레시피가 있다. OpenRewrite는 단순 검색·치환이 아니라 AST와 의미를 이해하면서 포맷을 보존하는 대규모 리팩터링 도구다.

| 자동화 대상 | 내용 |
|---|---|
| `javax.*` → `jakarta.*` | import 이름 변경, 의존성 교체, XML 네임스페이스 갱신 |
| Java EE → Jakarta EE | `@PostConstruct`, JAXB, JAX-WS 패키지와 빌드 파일 |
| deprecated API 대체 | SecurityManager 호출, `finalize()` → Cleaner, Base64 |
| JDK 버전 업그레이드 | 8→11, 11→17, 17→21 레시피(단계별 또는 통합) |
| Spring Boot 2.x → 3.x | javax→jakarta와 얽혀 있어 하나의 마이그레이션으로 처리 |

```
# Maven - one command, no build file changes:
mvn -U org.openrewrite.maven:rewrite-maven-plugin:run \
  -Drewrite.recipeArtifactCoordinates=\
    org.openrewrite.recipe:rewrite-migrate-java:RELEASE \
  -Drewrite.activeRecipes=...JavaxMigrationToJakarta
```

주요 레시피는 `JavaxMigrationToJakarta`, `JakartaEE10`, `Java8toJava11`, `UpgradeToJava17`, `UpgradeToJava21`, `SpringBoot3BestPractices`, `JUnit5BestPractices`, `CommonStaticAnalysis`다. 레시피는 합성된다. `JavaxMigrationToJakarta`는 `JakartaEE10` 안에, `JakartaEE10`은 `SpringBoot3BestPractices` 안에 들어 있으니 맞는 것 중 가장 상위 레시피를 고르면 된다. 다만 OpenRewrite가 고칠 수 있는 건 내 코드뿐이다. 이런 문제가 있는 의존성을 업데이트하게 만드는 일은 의존성 관리자와 대화하거나 의존성을 바꾸는 수밖에 없다.

## 진짜 문제: 의존성과 공급망 [44:08]

코드를 작성하고, 의존성을 고르고, 테스트·통합·배포·유지보수·보안·EOL을 결정하는 것이 소프트웨어 공급망이다. 그리고 내가 쓰는 모든 의존성도 같은 결정을 내리고, 그 의존성의 의존성도 마찬가지다.

- 현대 Java 애플리케이션은 평균 150개의 의존성을 가진다. 150개 그룹이 각자 내린 결정이 내 마이그레이션에 영향을 준다.
- 애플리케이션에서 내가 쓴 코드는 10%, 나머지 90%는 남의 코드다. 무거운 일은 의존성이 해 주고, 그 덕을 크게 본다.
- 그런데 Java 오픈소스 컴포넌트 중 활발히 유지보수되는 것은 22%뿐이다. 이것도 Java가 최고치이고, 생태계 전체 평균은 11%다.

`jdeps`는 라이브러리가 내부 API를 쓴다는 사실을, `jdeprscan`은 deprecated 메서드를 호출한다는 사실을 알려 준다. 하지만 둘 다 메인테이너가 2년 전에 떠났고 아무도 그 라이브러리의 CVE를 처리하지 않는다는 사실은 알려 주지 않는다. 슬라이드는 HeroDevs의 EOLDS가 그 공백을 메운다고 소개한다. EOL 컴포넌트를 이유와 함께 패치 수준까지 표시한다고 한다. 슬라이드에는 공격자가 악성 패키지(typosquatting), 메인테이너 계정 탈취, dependency confusion, CI 파이프라인 침해 등으로 전술을 고도화했고 오픈소스 저장소가 공격 표면이 됐다는 내용도 있었지만, 시간 관계상 넘어갔다.

Spring이나 Tomcat 같은 주요 프로젝트는 따라오겠지만, 작은 의존성은 Java 25용으로 업데이트되지 않을 가능성이 크다. 대체할 의존성을 찾으려 해도 업데이트한 사람이 없을 수 있다.

### 가장 어려운 세 가지 [46:10]

1. **문제는 내 코드가 아니라 의존성이다.** 마이그레이션 실패 대부분은 JDK 내부를 쓰는 프레임워크와 라이브러리에서 온다. 다른 사람의 결정을 고쳐야 하고, 그중 일부는 몇 년 전에 유지보수를 그만뒀다.
2. **조용한 변화가 크래시보다 나쁘다.** 로케일 포맷, charset 기본값, Security Manager 경로, 직렬화 drift는 예외를 던지지 않고 동작만 바꾼다. 테스트는 통과하는데 애플리케이션은 틀리고, 그 사실을 스택 트레이스가 아니라 고객에게서 듣게 된다.
3. **재컴파일은 규칙을 바꾼다.** JDK 25에서 도는 옛 JDK 8 바이너리와 JDK 25로 재컴파일한 바이너리는 다르게 동작하니 둘 다 테스트해야 한다. 그러니 재컴파일은 준비가 됐을 때, 다른 문제를 모두 정리한 뒤에 해야 원인을 구분할 수 있다.

## 월요일에 할 일 일곱 가지 [46:55]

![월요일에 할 일 일곱 가지](../slides/55_VPLA472hkcs/46m55s.jpg)

1. **시작 플래그를 점검한다.** JDK 8과 25의 `PrintFlagsFinal`을 diff한다. JVM이 시작하지 않으면 나머지는 의미가 없다.
2. **전체 클래스패스에 `jdeps`와 `jdeprscan`을 돌린다.** 내 코드만이 아니라 모든 JAR에. 내부 API와 제거 예정 API 사용은 의존성에 있다.
3. **의존성을 파악한다.** 완전한 의존성 트리를 만들고 전이 의존성 수를 세서 실제로 무엇을 배포하는지 안다.
4. **모든 의존성의 EOL 상태를 평가한다.** 무엇이 아직 유지보수되는지, 무엇이 보안 패치를 못 받는지 본다. "CVE 없음"은 아무도 보지 않는다는 뜻일 수 있다.
5. **통합 테스트에서 `-Xlog:exceptions=info`를 켠다.** 프레임워크가 삼키는 예외를 잡는다.
6. **옛 바이너리와 재컴파일한 바이너리를 따로 테스트한다.** 깨지는 방식이 다르다. "깨끗하게 컴파일된다"가 "올바르게 동작한다"는 뜻은 아니다.
7. **기계적 작업에는 OpenRewrite를 쓴다.** javax→jakarta, deprecated API, 버전 업그레이드 같은 지루한 일을 자동화한다.

## 왜 JDK 25인가 [47:16]

![JDK 25가 주는 것과 여정이 더 중요한 이유](../slides/55_VPLA472hkcs/48m05s.jpg)

JDK 25가 주는 것:

- **Virtual threads**: 앱을 다시 쓰지 않고 백만 스레드 규모의 동시성
- **GC 2~3배 개선**: G1, ZGC, Shenandoah. JDK 8로는 불가능한 pause time
- **20% 이상의 처리량**: JIT, value-type 준비, compact header
- **Pattern matching**: sealed type, record, switch로 더 안전하고 명확한 코드
- **보안 측면**: 캡슐화 강제, `Unsafe` 제거, JNI 대신 FFM
- **벤더 선택**: Adoptium, Corretto, Liberica, Zulu 등 경쟁 시장

슬라이드는 JDK 25를 지금까지 나온 Java 플랫폼 중 가장 빠르고, 가장 안전하고, 기능이 가장 풍부하다고 소개한다.

여정이 목적지보다 중요한 이유도 있다. JDK 25는 결승선이 아니라 최신 상태를 유지하는 출발점이다. 6개월 주기로 9월에는 JDK 26이, 그 다음엔 27, 28이 나온다. CVE는 분기마다 나오고, 의존성은 패치 릴리스에서도 깨지는 변경을 낸다. 생태계는 기다려 주지 않는다. 이번 마이그레이션은 앞으로 필요한 프로세스를 만들도록 강제하는 계기다.

- CI에서 자동화된 의존성 스캔
- 호환성 게이트(japicmp, OpenRewrite)
- 릴리스마다 JFR 기준선
- 모든 컴포넌트의 EOL 추적
- 문서화되고 반복 가능한 업그레이드 경로

"JDK 25로 가는 것은 프로젝트이고, 최신 상태를 유지하는 것은 역량이다. 역량을 만들어라. 프로젝트는 첫 번째 연습일 뿐이다." 발표자의 결론은 이렇다. 8에서 25로 넘어간 뒤 그 주기를 계속 따라가면 물론 늘 최신 버전의 가장자리에 서게 된다. 그래도 지금 자리에 머무는 것보다 안전하고, 이번 같은 불쾌한 놀람도 다시 겪지 않는다. 마지막 슬라이드는 한 줄이다. "크래시는 쉬운 부분이다. 걱정해야 할 것은 침묵이다."

## 정리

- 8→25는 버전 업이 아니라 17개 릴리스의 변경을 넘는 프로젝트다. 내 코드만이 아니라 빌드·테스트 의존성까지 포함한 모든 JAR 목록부터 확보한다.
- 정적 도구(`jdeps --jdk-internals`, `jdeprscan --for-removal`, `jnativescan`, `javap`, `japicmp`, `PrintFlagsFinal` diff)와 런타임 도구(`-Xlog:exceptions=info`, `--sun-misc-unsafe-memory-access=debug`, JFR)를 함께 쓴다. 각자 놓치는 영역이 다르다.
- 시작 실패와 크래시는 차라리 쉽다. CLDR 로케일, UTF-8 기본 charset(Windows에서만 드러남), Security Manager의 조용한 성공, G1 기본값, compact header와 `objectFieldOffset`처럼 예외 없이 동작만 바뀌는 항목을 따로 점검한다.
- 재컴파일은 마지막에 한다. `serialVersionUID` 없는 직렬화 클래스는 `serialver`로 값을 고정한 뒤 재컴파일하고, `_` 식별자, `java.lang.IO` 충돌, 애너테이션 프로세서 기본 비활성화(Lombok)를 확인한다. 옛 바이너리와 재컴파일 바이너리는 따로 테스트한다.
- 기계적 수정은 OpenRewrite에 맡기고, 사람의 시간은 의존성에 쓴다. Java 오픈소스 컴포넌트의 22%만 유지보수되는 현실에서 EOL 의존성 파악이 마이그레이션 성패를 가른다.
- 목표는 JDK 25 도달이 아니라 6개월 주기를 따라갈 수 있는 업그레이드 역량을 만드는 것이다.
