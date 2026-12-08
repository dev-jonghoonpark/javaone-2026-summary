---
index: 40
id: YPxMiaXToWs
title: "Caching for Agentic Java Systems: Internal, Distributed, and Semantic"
title_ko: "에이전틱 Java 시스템을 위한 캐싱: 내부, 분산, 시맨틱 캐시"
speakers: ["Dmitry Polyakovsky (Oracle)"]
type: talk
category: ai
tags: ["Caching", "Caffeine", "Valkey", "Redisson", "Semantic Cache", "Vector Search", "HNSW", "Rate Limiting"]
tldr: "Caffeine 인메모리 캐시, Redisson과 Valkey를 이용한 분산 캐시와 rate limiter, 그리고 Valkey Search의 벡터 유사도 검색으로 의미가 비슷한 질문의 LLM 응답을 재사용하는 시맨틱 캐시를 차례로 쌓아 올린다. 시맨틱 캐시에는 TTL 외에 '유사도'라는 두 번째 축이 생기며, 임계값을 낮추면 독일의 수도를 Paris라고 답하는 사고가 난다는 점을 Micronaut 데모로 보여준다."
---

## 개요

발표자 Dmitry Polyakovsky는 Oracle에서 매니지드 Redis/Valkey 서비스인 OCI Cache의 리드 엔지니어로 일한다. Valkey 프로젝트에도 참여하고 있는데, Rust로 Valkey 모듈(확장)을 만들 수 있게 해 주는 SDK를 유지보수한다. 첫 화면은 OCI 콘솔에서 Valkey 8.1 엔진으로 캐시 클러스터를 만드는 장면이다. Redis는 흔히 캐시로 쓰이지만 그 밖에도 쓰임새가 많은 인메모리 데이터베이스이고, Valkey는 약 2년 전 라이선스 문제로 갈라져 나온 Redis의 fork다.

발표는 에이전틱 시스템에서 캐싱이 아키텍처의 일급 관심사라는 데서 출발한다. 구성은 세 단계다. 먼저 Caffeine 같은 프로세스 내부 캐시의 장단점을 보고, 다음으로 Redis/Valkey 기반 분산 캐시와 Redisson 라이브러리로 만드는 rate limiter를 다룬다. 시간의 대부분은 시맨틱 캐싱에 쓴다. 벡터 유사도 측정 방법, HNSW 인덱스와 메모리 비용, Valkey에 벡터와 캐시를 저장하는 구조를 설명한 뒤, 같은 Micronaut 애플리케이션에서 세 가지 캐시를 모두 시연한다.

핵심 메시지는 한 문장으로 요약된다. "일반 캐싱으로 DBA를 행복하게 하듯, 시맨틱 캐싱으로 CFO를 행복하게 하자." 비싼 LLM 추론을 저렴한 임베딩 생성과 벡터 검색으로 대신할 수 있지만, 유사도 임계값을 잘못 잡으면 엉뚱한 답이 나간다.

## 도입과 청중 설문 [01:04]

"소프트웨어 공학의 어려운 문제는 두 가지다"라는 오래된 농담으로 시작한다. 슬라이드에는 0번 off-by-one 카운터, 1번 이름 짓기, 2번 캐시 무효화가 적혀 있다.

청중 설문 결과, 내부 인메모리 캐시(Guava, Caffeine, 그냥 HashMap)를 쓰는 사람과 분산 캐시(Redis, Memcached, Coherence)를 쓰는 사람은 꽤 있었지만 시맨틱 캐싱을 들어 봤거나 써 본 사람은 적었다. 그래서 발표의 대부분을 시맨틱 캐싱에 쓰겠다고 했다. Coherence는 Oracle 제품이라 질문을 많이 받지만 발표자 팀의 범위 밖이다.

## 인메모리 캐싱: Caffeine [01:30]

가장 단순한 형태는 `ConcurrentHashMap`에 get/set/delete를 구현하는 것이다. 기능이 더 필요하면 Guava나 Caffeine을 쓴다. 데이터가 CPU 바로 옆에 있으니 매우 빠르며, Caffeine은 나노초 단위 응답을 내세운다.

![Caffeine 인메모리 캐시의 동작: Cache Hit이면 캐시에서, Miss면 DB에서 로드](../slides/40_YPxMiaXToWs/02m15s.jpg)

동작 원리는 이렇다. 데이터베이스는 느리고 비싸며 쿼리가 몰리면 DBA가 불행해진다. 쿼리를 한 번 실행해 결과를 메모리에 저장하고, 이후에는 메모리에서 꺼낸다. 이때 TTL(time to live)을 지정하고, TTL이 지나면 라이브러리가 데이터를 자동으로 지우고 다음 요청은 다시 DB로 간다. 시스템을 쉽게 확장하는 방법이지만 대가가 있다. 캐시의 데이터는 원본(DB나 외부 API)과 자주 어긋난다.

| 장점 | 단점 |
|---|---|
| 빠르다 | 서버 간에 공유되지 않는다 |
| 구현이 쉽다 | 영속성이 없다 |
| 별도 인프라가 필요 없다 | 운영 도구가 부족하다 |

- **인프라가 필요 없다**는 것은 돈을 쓰지 않아도 되고 이를 관리할 전담 엔지니어도 필요 없다는 뜻이다.
- **서버마다 캐시가 다르다**는 것이 가장 큰 단점이다. 서버 1이 지금 DB에서 값을 읽어 계산하고 캐시했는데, 서버 2는 나중에 요청을 받아 그 사이 바뀐 데이터를 캐시할 수 있다. 이게 문제가 안 되면 인메모리 캐시로 충분하지만, 서버 간에 데이터가 같아야 하는 경우도 있다.
- **영속성이 없으면** 서버가 재시작할 때 캐시가 날아가고 모든 쿼리가 다시 DB로 간다. 한 대만 재시작하면 괜찮지만 전체가 동시에 재시작하면 DB에 부하가 몰린다.
- **운영 도구가 부족하다.** 캐시 내용을 직접 보거나 flush하기 어렵다. 잘못된 값을 캐시해서 급히 캐시를 비워야 했던 경험은 누구나 있을 것이다.

### Caffeine 데모 [04:16]

데모 애플리케이션은 Micronaut 프레임워크로 만든 "Cache Demo"로, Caffeine Cache, Redisson Cache, Semantic Cache, Dashboard 네 페이지로 구성된다. Caffeine 페이지에서 ID를 입력하고 Lookup을 누르면 처음에는 5초가 걸리고, 그 뒤로는 즉시 응답한다. 기본 TTL은 60초다.

```java
@Controller("/caffeine")
class CaffeineController {

    @Inject private CaffeineDefaultCacheService defaultCacheService;

    @Get("/default/{id}")
    public String getDefault(@PathVariable String id) {
        return defaultCacheService.getDataById(id);
    }
}
```

```java
@Singleton
@CacheConfig("caffeine-default")
public class CaffeineDefaultCacheService {

    private static final Logger LOG = LoggerFactory.getLogger(CaffeineDefaultCacheService.class);

    @Cacheable
    public String getDataById(String id) {
        LOG.info("Fetching data for id: {}", id);
        // Simulate slow operation
        try {
            TimeUnit.SECONDS.sleep(5);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return "Caffeine cache for " + id;
    }
}
```

캐시 설정은 Micronaut의 `application.yml`에 있다. `expire-after-write`는 쓴 뒤 얼마나 데이터를 유지할지 정하는 설정으로 캐시에 유용하고, `record-stats`를 켜면 통계를 기록한다.

```yaml
micronaut:
  application:
    name: cachedemo
  caches:
    caffeine-default:
      maximum-size: 10_000
      expire-after-write: 60s
      record-stats: true
  server:
    port: 8080
  ...
redis:
  uri: "redis://localhost:6379"
ollama:
  url: "http://localhost:11434"
  model: "llama3.1"
  embedding-dimensions: 4096
  timeout-seconds: 120
  cache-ttl-seconds: 300
```

Micronaut는 `/metrics` 엔드포인트에서 `cache.eviction.weight`, `cache.evictions`, `cache.gets`, `cache.puts`, `cache.size` 같은 메트릭을 노출하므로 캐시에 값이 몇 개 있는지 등을 모니터링 도구로 확인할 수 있다.

Caffeine에서 발표자가 가장 아쉬워하는 점은 키 단위로 만료 시간을 정할 수 없다는 것이다. 어떤 키는 1분, 어떤 키는 1시간 두고 싶을 수 있다. Caffeine에서는 `caffeine-default`, `caffeine-long-duration`처럼 캐시를 따로 만들고 코드에서 적절한 캐시를 어노테이션으로 지정하는 수밖에 없다. 단기·중기·장기 캐시 그룹을 두는 셈이다. 가능은 하지만 키마다 지정하는 것보다 유연성이 떨어진다.

## 분산 캐싱: Redis와 Valkey [06:40]

분산 캐시 선택지로는 Oracle Coherence, 20여 년 전에 나온 Memcached, Ehcache, Redis/Valkey가 있다. Ehcache는 인메모리로 캐시하면서 Terracotta라는 공유 서버에도 캐시를 둘 수 있다는 점이 흥미롭다. 발표는 Redis/Valkey에 집중한다.

청중에게 Redis/Valkey를 어디에 쓰는지 물었고, 슬라이드에는 흔한 용도가 정리되어 있다. 캐시, 백그라운드 job queue, 리더보드, 세션 저장소, 자동완성, feature flag, 실시간 분석, API throttling, 분산 lock 관리 등이다.

분산 캐시의 가장 큰 장점은 모든 서버가 같은 캐시를 본다는 것이다. 내구성도 좋다.

- **복제(replication)**: primary 노드에 쓰고 여러 replica를 둔다. OCI Cache는 primary당 replica를 최대 4개까지 지원한다. 내구성이 높아지고 replica에서 읽으니 읽기 확장성도 생긴다. 다만 복제는 비동기라 1초 미만의 복제 지연이 있다. 이를 받아들일 수 있다면 크게 확장할 수 있다.
- **샤딩(sharding)**: Valkey가 cluster mode라고 부르는 방식으로 데이터를 여러 샤드에 나눈다. OCI Cache는 cluster mode에서 최대 100노드, 노드당 최대 500GB를 지원한다. 예를 들어 샤드 25개에 각각 primary 1 + replica 3이면 테라바이트 단위 데이터를 RAM에 둘 수 있다. 실제로 수백 GB를 RAM에 두는 고객이 있고, 대부분 샤딩 모드다. 비샤딩 모드는 이론상 500GB까지 되지만 보통 100GB 정도를 쓴다.
- **운영 도구**: `valkey-cli`로 Valkey 프로세스에 들어가 캐시 내용을 직접 보고 일부 또는 전체 키를 지울 수 있다.
- **다목적성**: 처음엔 단순한 캐시로 쓰다가 job queue, 세션 저장소 등으로 넓혀 갈 수 있다. 각 영역에서 최고는 아닐지라도 꽤 괜찮고, 기술 하나로 처리하는 편이 단순하다.

단점은 지연 시간이다. 서버에서 캐시까지 네트워크를 왕복해야 하고, 인프라를 직접 운영하거나 서비스 비용을 내야 한다.

### Client-side caching: 두 세계의 장점 [09:28]

지연 시간이 단점이라고 했지만 완전히 맞는 말은 아니다. Valkey는 client-side caching을 지원한다. 애플리케이션 안의 인메모리 캐시와 분산 캐시를 함께 쓰면서, 둘 다 원본 DB와는 분리된다.

![Valkey client-side caching: 값이 바뀌면 해당 키를 가져간 클라이언트에 무효화 알림을 보낸다](../slides/40_YPxMiaXToWs/09m50s.jpg)

Valkey는 어느 클라이언트가 어느 키를 요청했는지 기억해 둔다. Valkey의 데이터가 삭제되거나 갱신되면 해당 클라이언트에 무효화 메시지를 push한다. 뒤에서 소개할 Redisson 라이브러리는 Caffeine 연동을 지원하므로 이 기능을 쉽게 구현할 수 있다.

가장 큰 단점은 이 메타데이터를 추적하는 데 메모리가 든다는 것이다. 몇 개의 키를 추적할지 절충해야 하고, 모든 키 대신 특정 패턴의 키만 추적할 수도 있다. Valkey와 Redis 웹사이트 모두 좋은 문서가 있고 둘 다 이 기능을 지원한다.

### Valkey의 배포 방식 [10:30]

**localhost에서 Valkey 실행**

| 장점 | 단점 |
|---|---|
| 구현이 쉽다 | 서버 간 데이터 동기화를 직접 해야 한다 |
| 적당한 내구성 | Caffeine만큼 빠르지 않다(마이크로초 vs 나노초) |

애플리케이션 서버에서 분산 캐시까지 가는 밀리초보다는 빠르고, Valkey 자체의 AOF나 RDB 영속성을 쓸 수 있다. 발표자가 Redis로 처음 만든 시스템 중 하나가 광고 캐시였다. 광고 서버마다 로컬 Redis를 두고, 메인 DB를 감시해 데이터를 밀어 넣는 별도 프로세스를 만들어 모든 서버의 캐시를 같게 유지했다. 덕분에 광고 서버를 아무 때나 재부팅해도 메인 DB가 타격을 받을 걱정이 없었다.

**Kubernetes pod로 실행**: OCI Cache의 control plane도 작은 Valkey 캐시를 띄운 단순한 pod를 쓴다. 캐싱 시스템을 확장하는 데 캐시를 쓰는 셈이다. 데이터 영속성이 필요 없다면 간단하다. Kubernetes가 pod를 다시 만들어 주지만 persistent volume claim을 쓰지 않으면 데이터는 사라진다. 몇 MB 정도라면 시작하기 쉽지만 수십 GB로 키우면 어려움이 생긴다. 슬라이드는 장점으로 별도 인프라가 필요 없고 캐시를 공유할 수 있다는 점을, 단점으로 내구성 구현이 어렵고 아주 큰 캐시로 확장하기 어렵다는 점을 꼽는다. 함께 실린 그림은 master 1개와 replica 2개를 sentinel 3개가 감시하는 구성이다.

**클라우드 서비스**: 발표자가 가장 선호하는 방식이다. 모니터링, 보안, 확장, 월간 보안 패치, 업그레이드를 서비스가 맡는다. 몇 번의 클릭으로 메모리를 늘리거나 줄일 수 있고, Redis에서 Valkey로 무중단 업그레이드도 할 수 있다.

## Java 클라이언트 라이브러리 [12:33]

- **Jedis**: 가벼운 클라이언트
- **Lettuce**: 중간 수준
- **Redisson**: 발표자가 개인적으로 좋아하는 라이브러리
- **프레임워크 추상화**: Spring, Micronaut, Dropwizard 등에 Redis 연동 기능이 있지만 내부적으로는 대개 위 라이브러리 중 하나를 쓴다.

모두 Redis와 Valkey 양쪽에서 동작한다. Valkey 웹사이트에는 공식 인증된 Valkey 클라이언트 목록이 있지만, 대부분의 기능은 어느 라이브러리로든 쓸 수 있다. Redisson의 장점은 Redis 고유 자료구조에 접근할 수 있으면서 더 복잡한 추상화도 제공한다는 것이다. 예를 들어 rate limiter는 Valkey 키 여러 개를 만들어야 하는데, Redisson으로는 세 줄이면 여러 애플리케이션 서버가 공유하는 rate limiter가 생긴다.

## Redisson 데모: 키별 TTL과 rate limiter [13:36]

Redisson Cache 페이지에는 TTL을 지정하는 캐시 조회와 rate limiter 테스트가 있다. Redisson과 Valkey로는 키마다 TTL을 지정할 수 있다. `foo1`에 TTL 30초를 주고 조회하면 5초 동안 계산한 뒤 "foo1 - computed at 1773944706467"처럼 타임스탬프가 붙은 값을 돌려주고, 이후 30초 동안은 즉시 응답한다. 다른 키를 넣으면 다시 계산한다. 이 데이터는 fleet의 다른 웹 서버에서도 볼 수 있다.

rate limiter에는 rate, 시간 간격, 단위, 그리고 타입(전체 overall 또는 클라이언트별 per client)을 지정한다. 발표자는 클라이언트별 제한을 선호하지 않는다. 클라이언트별 제한이라면 데이터가 각 클라이언트에 있으므로 Valkey가 필요 없고, 서버 수가 바뀌면 전체 한도도 바뀐다. 서버당 5회라면 서버가 몇 대냐에 따라 전체 한도가 달라진다. rate limit을 두는 이유는 대개 보호해야 할 다운스트림 시스템이 있기 때문이므로 전체(overall) 제한이 맞다고 본다.

데모에서는 rate 5, interval 30초, overall로 설정하고 키 `limit1`로 테스트했다. 몇 번은 `allowed: true`가 나오다가 한도를 넘자 `false`로 바뀐다. 다른 키 `limit2`는 따로 세므로 처음엔 true였다가 역시 한도를 넘으면 false가 된다.

```json
{
  "key": "limit1",
  "allowed": false,
  "rate": 5,
  "interval": 30,
  "intervalUnit": "SECONDS",
  "type": "OVERALL"
}
```

### rate limiter 관련 질의 [15:44]

청중이 이것이 캐시와 무슨 관계냐고 묻자 용도를 설명했다. API 접근 빈도를 제어하는 경우를 생각해 보자. 브론즈, 실버, 골드 요금제가 있고 브론즈는 분당 10회라면, 요청에 담긴 고객 ID를 rate limit 키로 쓰고 그 고객에게 허용된 횟수를 적용한다. 데이터 캐시는 아니지만 같은 기술과 같은 라이브러리를 쓴다. Redis/Valkey를 캐시이자 rate limit 저장소로 생각하면 된다.

속도가 아주 중요하고 서버 풀이 고정되어 있다면 서버별로 계산해 나눌 수도 있다. 하지만 분당 10회인 고객에 서버가 10대라면 서버당 1회가 되고, 요청이 고르게 분산된다는 가정이 필요한데 그럴 가능성은 매우 낮다. 그래서 rate limit은 중앙에서 관리하는 편이 낫다. 규모가 커지면 캐싱용 클러스터와 rate limit용 클러스터를 분리해 각각 맞게 확장하고, 필요하면 cluster mode로 간다. 청중이 Redisson으로 공유 저장소를 여러 용도로 쓸 수 있다고 덧붙였고, 발표자는 실제로 그런 기능이 있다고 답했다.

### Redis와 Valkey는 호환되는가 [17:50]

둘은 사실상 교체 가능하다고 보면 된다. 2년 전 Redis가 라이선스를 바꾸자 Oracle(OCI), AWS 등 클라우드 벤더들이 Redis 7.2를 fork했고, 그래서 Valkey 7.2가 존재한다. 지금은 Redis 8과 Valkey 9가 있고 호환성은 높지만, 아쉽게도 서로 조금씩 다른 기능을 도입하고 있다. 대부분의 라이브러리는 양쪽에서 동작하지만 프로덕션에서는 테스트해야 한다. 청중이 MySQL과 MariaDB의 관계에 빗대자, fork는 시간이 지나며 갈라지기 마련이라고 했다.

발표자는 최신 Redisson이 Valkey와 완전히 호환된다고 했다. 오래된 Jedis를 쓰고 있다면 최신 Jedis로 올린 뒤 Valkey에서 테스트하라고 권한다. Valkey의 공식 Java 클라이언트는 Jedis 기반으로 알고 있다. 청중이 지적했듯 Redisson 전용 코드가 많은데 Jedis로 옮기면 기능을 많이 잃는다.

### Redisson 코드 [18:53]

컨트롤러 코드는 화면으로 설명했다. 캐싱 쪽은 파라미터를 받아 해시를 만들어 고유 캐시 키로 쓰고, Redisson 클라이언트에서 `MapCache`를 얻어 값이 있으면 반환하고 없으면 계산해 저장한다. 키마다 다른 TTL을 줄 수 있다는 점이 아주 유용하다고 한다.

```java
@Controller("/redisson")
class RedissonController {

    @Inject private Utils utils;
    @Inject private RedissonClient redissonClient;

    @Get("/{input}")
    Object redisson(@PathVariable String input, @QueryValue(defaultValue = "30") int ttlSeconds) throws ... {
        String key = utils.generateHash(input);
        RMapCache<String, Object> cache = redissonClient.getMapCache("redissonCache");

        // Try to get cached value
        Object cached = cache.get(key);
        if (cached != null) {
            return cached;
        }

        // Simulate slow computation
        Object computed = slowMethod(input);
        cache.put(key, computed, ttlSeconds, TimeUnit.SECONDS);
        return computed;
    }

    @Get("/ratelimit/{key}")
    Object rateLimit(
            @PathVariable String key,
            @QueryValue(defaultValue = "5") long rate,
            @QueryValue(defaultValue = "30") long interval,
            @QueryValue(defaultValue = "SECONDS") RateIntervalUnit intervalUnit,
            @QueryValue(defaultValue = "OVERALL") RateType type
    ) {
        RRateLimiter limiter = redissonClient.getRateLimiter("ratelimit:" + key);
        limiter.trySetRate(type, rate, interval, intervalUnit);

        boolean allowed = limiter.tryAcquire();
        return new RateLimitResponse(key, allowed, rate, interval, intervalUnit, type);
    }

    private Object slowMethod(String input) throws Exception {
        TimeUnit.SECONDS.sleep(5);
        return input + " - computed at " + System.currentTimeMillis();
    }
}
```

rate limiter는 Redisson 덕분에 세 줄이면 된다. 이름을 주어 rate limiter를 얻고, rate와 타입(예: overall, 30초에 5회)을 설정하고, `tryAcquire`를 호출하면 true/false가 돌아온다. `getRateLimiter`, `trySetRate`, `tryAcquire`가 그 세 줄이다. 내부적으로는 Redis/Valkey 자료구조 여러 개가 쓰이지만 Java 쪽에서는 이 세 줄만 생각하면 된다. 한도를 넘은 고객을 일정 시간 막는 것도 마찬가지이고, 고객별 TTL을 1분, 1시간, 1일 등으로 줄 수 있다.

## 시맨틱 캐싱의 개념 [20:58]

먼저 일반 캐싱을 정리한다. 입력을 해시해 고유 ID를 만들고, 그 ID와 정확히 일치하는 항목을 캐시에서 찾는다. 있으면 쓰고, 없으면 작업을 수행해 TTL과 함께 캐시에 저장하고 이후 요청에서 재사용한다. 데이터는 키-값-TTL의 모음이다.

전통적인 캐싱은 TTL이라는 한 차원으로 생각한다. API에서 Redwood City의 날씨를 받아 캐시한다면 얼마나 둘까. 5분이나 1시간은 괜찮지만 1주일이면 날씨가 바뀌었을 테고, 애플리케이션은 값을 돌려주겠지만 고객은 불만스러울 것이다.

시맨틱 캐싱에는 두 번째 차원, 즉 **유사도**가 생긴다. Redwood City 날씨가 없을 때 San Mateo 날씨가 있다면 대신 써도 될 것이다. San Francisco까지 가면 미기후가 있어 충분하지 않을 수도 있고 괜찮을 수도 있다. Los Angeles까지 가면 아마 안 된다. 여기서 유사도 임계값(similarity threshold) 개념이 나온다. 시간이 지날수록 데이터의 신뢰도가 떨어지듯, 유사도 임계값을 낮출수록 데이터의 신뢰도도 떨어진다.

제대로 잡으면 시간과 돈을 많이 아낄 수 있다. 데이터베이스는 귀하고 자주 과부하를 받는 자원이라 캐시로 보호한다. LLM도 호출이 아주 비싸다. 일반 캐싱으로 DBA를 행복하게 하듯 시맨틱 캐싱으로 LLM 남용을 막아 CFO를 행복하게 하자는 것이다. 정확 일치 대신 의미를 비교하는 시맨틱 검색을 쓰고, 이를 위해 입력을 벡터로 바꾼다. 벡터를 만들려면 LLM을 호출해야 하지만, 임베딩 생성은 추론 쿼리보다 훨씬 싸다.

## 벡터와 유사도 측정 [24:06]

벡터에는 크기와 방향이 있다. 2차원에서 보면 같은 방향에 비슷한 크기의 두 벡터는 유사하고, 직교하는 벡터는 덜 유사하며, 반대 방향의 벡터는 정반대다. 실제로는 수백~수천 차원이고 벡터는 `[-0.046452742, -0.004415608, 0.013397201, ...]` 같은 숫자의 나열이다. 벡터 유사도 검색은 이 숫자들을 모두 비교해 유사도를 구한다.

![코사인 유사도: 각도가 0에 가까우면 1(유사), 90이면 0(직교), 180이면 -1(반대)](../slides/40_YPxMiaXToWs/25m05s.jpg)

비교 방법은 세 가지다.

- **Cosine similarity**: 크기가 아닌 두 벡터 사이의 각도를 비교한다. 코사인은 밑변/빗변이다. 1이면 같은 방향(매우 유사), 0이면 무관(직교), -1이면 반대 방향이다.
- **L2 / Euclidean**: 실제 거리를 잰다. 피타고라스 정리(x² + y² = z²)로 두 점 사이 거리를 구한다. 계산이 비싼데, 쉽게 아끼는 방법은 제곱근을 생략하는 것이다. 누가 더 가까운지만 알면 되므로 제곱근끼리 비교하는 대신 제곱끼리 비교해도 된다. 이것을 2차원이 아닌 2,000차원 같은 공간에서 한다.
- **Inner product**: 성분끼리 곱해서 더한다. 발표 예시에서 벡터 A와 B의 내적은 11, A와 C는 -17이었다. 같은 방향을 가리킬수록 값이 크므로 A와 B가 훨씬 유사하다.

**정규화(단위) 벡터**는 크기를 1로 줄인 벡터다. (3, 4)의 크기는 √(3² + 4²) = √25 = 5이므로 각 성분을 5로 나누면 (0.6, 0.8)이 된다. 0.6² + 0.8² = 0.36 + 0.64 = 1이다. 청중이 0.6이 어디서 나왔는지 물어 이 계산을 다시 설명했다.

정규화된 벡터에서는 내적이 코사인 유사도와 같다. 코사인 유사도는 각도 유사도이고, 내적은 각도 유사도 × 벡터 길이이기 때문이다.

```
A = [1, 0]
B = [0.707, 0.707]
Inner product = 1*0.707 + 0*0.707 = 0.707
cos(45°) = 0.707
```

이런 성질이 중요한 이유는 검색 시 계산량을 아낄 수 있고, 인덱스를 만들 때 어떤 방식을 쓸지 지정할 수 있기 때문이다. 정리하면 cosine은 각도를, inner product는 방향 정렬을, L2는 실제 공간상의 거리를 비교한다.

## HNSW와 메모리 비용 [28:16]

실제로는 두 벡터가 아니라 원본 벡터 하나를 벡터 DB의 수백만 개 벡터와 비교해 가장 가까운 것을 찾아야 한다. brute force는 확장되지 않는다. 흔히 쓰는 방법이 HNSW(Hierarchical Navigable Small World)이고, 목표는 근사 최근접 이웃(approximate nearest neighbors)이다. 여러 층으로 된 그래프로, 수천 차원의 벡터가 수백만 개 있을 때 유용하다. 그래프의 모든 벡터는 차원 수가 같아야 하며, 시간 복잡도는 brute force의 O(N)에 비해 O(log N)이다.

![HNSW의 계층 구조: 위층에서 시작해 이웃 중 가장 가까운 노드를 찾고 아래층으로 내려간다](../slides/40_YPxMiaXToWs/30m30s.jpg)

- **최상층**은 벡터와 연결이 가장 적어 가장 희소하다. 고속도로처럼 빨리 이동하지만 목적지 근처까지는 못 간다.
- **중간층**은 도시의 간선도로다. 벡터와 연결이 더 많아 목적지에 더 가까이 간다.
- **최하층**에는 모든 벡터가 있다. 가장 큰 층이고 동네 골목처럼 정확한 주소까지 데려다주지만 메모리를 가장 많이 쓴다.

층이 많을수록 메모리가 더 들고, 벡터가 많을수록 층이 더 필요하다. 슬라이드 기준으로 벡터 1만 개면 약 4~5층, 100만 개면 약 6~8층, 1억 개면 약 9~12층이다. 탐색은 최상층의 임의 노드에서 시작해 그 이웃(보통 16개) 중 가장 가까운 것을 찾고, 아래층으로 내려가 같은 탐색을 반복해 최하층의 목적지에 도착한다. n 대신 log n이다. 트리와 비슷한 접근이냐는 질문에는 비슷하지만 그래프라고 답했다.

| HNSW 장점 | HNSW 단점 |
|---|---|
| 속도 | 메모리 |
| 정확도 | |

메모리를 가장 많이 쓰는 요인은 차원 수다.

- 차원 하나가 float32면 4바이트다.
- 발표 준비 중 로컬에서 쓴 TinyLlama는 품질이 별로였고 약 2,000차원이었다. 이후 받은 Llama 3.1은 약 4,000차원(설정상 4096)이다.
- OpenAI 같은 서비스에서는 차원 수를 조절할 수 있고 16차원까지 줄일 수도 있다. 시각화하기 쉽고 메모리도 훨씬 적게 쓰지만 검색은 매우 불안정해진다.
- 4,096차원이면 벡터 하나에 16,384바이트(16KB)다. 여기에 그래프 연결 정보(M = 노드당 이웃 16개 × 포인터당 8바이트 = 128바이트)와 오버헤드 64바이트가 붙는다.
- 벡터 1,000개면 16MB, 100만 개면 최하층만 16GB이고, 위층은 그 위에 더해진다. 벡터가 많아지면 층도 늘어난다.

그러니 무엇을 어떻게, 얼마나 오래 저장하는지 신경 써야 한다. 작은 데이터셋이라면 HNSW 없이 brute force로 충분하다. 큰 데이터셋에는 IVF(inverted file index)와 product quantization 같은 방법도 있는데, 메모리를 압축하는 대신 정확도에 영향을 줄 수 있다.

## 시맨틱 캐시의 흐름 [32:31]

![Valkey 기반 시맨틱 캐싱 흐름: 임베딩 → 벡터 검색 → 임계값 비교 → Hit/Miss](../slides/40_YPxMiaXToWs/32m40s.jpg)

사용자가 "What is machine learning?"을 입력했다고 하자.

1. 임베딩 모델(LLM)로 질의를 벡터로 바꾼다. LLM 호출이긴 하지만 피하려는 추론 호출에 비하면 싸다.
2. 벡터 DB에서 검색한다. 여기서는 Valkey Search 기능을 쓰는 Valkey다. "ML definition"이 0.94의 유사도로 나왔다.
3. 임계값 0.90을 넘으므로 그 벡터에 대응하는 캐시가 있는지 확인한다. 있으면 그대로 반환한다(약 5ms, 비용 절감). 없으면 LLM API를 호출한다(약 2,000ms, 더 비쌈).

"ML definition"이 저장되어 있지 않다면 LLM을 호출하거나, 선택적으로 임계값을 낮출 수 있다. 0.75로 낮추면 "Deep learning"(0.76)이 걸린다. machine learning과 deep learning은 어느 정도 비슷하다. "Deep learning"도 없어서 0.5까지 낮추면 "Python basics"(0.52)가 나오는데, 이건 machine learning과 별로 비슷하지 않다. 임계값을 낮출수록 쓸모없는 결과를 받을 가능성이 커진다.

### 흐름에 대한 질의 [33:36]

- **임계값은 설정값인가?** 요청마다 지정한다. 인덱스를 만들 때 정해야 하는 것(cosine 유사도 사용, float32 등)도 있지만 임계값 같은 것은 요청마다 줄 수 있다. 그래서 0.9로 못 찾으면 0.8로 다시 찾는 로직을 애플리케이션에 둘 수 있다. 추가 검색이 필요하지만 LLM 호출은 아니다.
- **벡터가 키인가?** Valkey 입장에서는 저장 방식이 조금 다르다. 개념적으로는 문자열 해시와 같은 역할이다. 일반 캐싱은 문자열을 해시하면 정확히 일치해야 하지만, 입력을 벡터로 만들면 유사도로 일치시킬 수 있다. 실제 Valkey 키는 해시 문자열이고, 그 안에 ID와 벡터, 캐시 내용이 있다. 값은 API 호출에서 돌아온 캐시 내용이다.
- **임계값 0.7이면 Deep learning과 ML 중 무엇을 받나?** 여러 개를 받을 수 있고 클라이언트 쪽에서 걸러 낸다. 유사도 값도 함께 돌아오므로 정렬할 수 있다.

슬라이드의 정리는 다음과 같다.

- 사용자 입력의 벡터를 만든다.
- VSS(vector similarity search)로 벡터 DB에서 일치 항목을 찾는다.
- 일치 항목이 있으면 대응하는 캐시 내용을 확인한다. 캐시가 없으면 LLM을 호출하고 응답을 캐시한다.
- 일치 항목이 없으면 벡터를 Valkey HashMap/JSON에 저장하고, LLM을 호출해 응답을 캐시한다.

## 벡터와 캐시의 저장 구조 [36:47]

스스로 물어야 할 질문이 있다. 대응하는 캐시가 없는 벡터를 얼마나 보관할 것인가. 캐시 없는 벡터는 어차피 LLM을 호출해야 하니 쓸모가 적은데, 벡터는 16KB로 저장 비용이 크다. 벡터의 만료를 캐시 내용과 같게 두어 함께 비울 수도 있고, 따로 관리할 수도 있다.

저장 방식은 두 가지다.

**방식 1: 키를 둘로 나눈다.** `doc:` 접두어 키(예: `doc:<해시>`)에 벡터를 저장하고, `cache:` 접두어 키에 값과 TTL을 저장한다. 키를 따로 두느라 메모리를 조금 쓰지만 16KB 벡터에 비하면 작은 비율이고, 캐시 값은 MB 단위일 수도 있다. 대신 유연성이 생긴다.

**방식 2: 하나의 Valkey hash에 모두 넣는다.** 키는 하나이고 그 안에 벡터, 캐시 값, 참고용 원본 입력을 필드로 둔다. hash의 hash인 셈이다. 최신 Valkey(9)와 Redis(8)에는 hash field expiration 기능이 있어 키 전체가 아니라 필드 단위로 TTL을 줄 수 있다. 청중이 그래도 키 전체가 제거되는 것 아니냐고 묻자, 메인 hash는 그대로 두고 특정 필드만 각기 다른 시간에 만료시킬 수 있다고 답했다. 이 기능이 없다면 만료 시각을 필드로 저장해 두고 애플리케이션이 판단하면 된다.

인덱스를 만들 때 접두어를 지정할 수 있으므로, 캐시 키는 인덱싱하지 않고 벡터를 담은 키만 인덱싱할 수 있다. hash 안에서도 어떤 속성을 인덱싱할지 지정할 수 있다. 캐시 내용은 인덱싱할 필요가 없고 벡터만 인덱싱하면 된다.

### 왜 중요한가 [38:53]

목적은 돈을 아끼는 것이다. 에이전틱 아키텍처에서는 에이전트가 여럿이고 각자 LLM을 쓰므로 불필요한 LLM 호출을 막아야 한다. 발표자는 회사들이 AI를 쓰기 시작하면 엄청난 청구서를 받게 될 것이라고 예상한다. 시맨틱 캐싱은 비싼 GPU/TPU에서 추론하는 대신 범용 하드웨어의 캐시로 처리하므로 지연 시간도 줄고 확장도 쉽다. 가장 큰 단점은 정확도에 각별히 주의해야 한다는 것이다.

| 시맨틱 캐싱 장점 | 시맨틱 캐싱 단점 |
|---|---|
| LLM 호출 비용의 큰 절감 | 검색 결과의 정확도 |
| GPU LLM 하드웨어를 범용 하드웨어로 대체 | |
| 지연 시간 개선 | |
| 에이전틱 애플리케이션의 확장성 | |

임베딩 생성은 실제 추론보다 훨씬 싸니 서비스 제공자별 가격을 찾아보라고 한다. 슬라이드의 예시 가격은 임베딩 생성(고정 길이 벡터)이 100만 토큰당 0.02달러, GPT 추론(더 큰 모델)이 100만 토큰당 5~30달러다.

슬라이드가 꼽은 시맨틱 캐싱을 쓰지 말아야 할 곳은 세 가지다. 빠르게 바뀌는 데이터, 다시 요청되지 않을 데이터, 그리고 아주 높은 정확도가 필요한데 데이터셋이 희소한 경우다. 데이터셋이 희소하면 시맨틱 캐싱을 쓰지 않는 것이 좋다. San Mateo, Redwood City, San Jose라면 괜찮지만 Los Angeles, Dallas, Seattle, New York만 있다면 서로의 날씨를 예측하기 어렵다.

## Valkey Search [40:58]

Redis에는 RediSearch가 있다. 거의 10년 전 full-text 검색을 위해 만들어졌고 나중에 벡터 유사도 검색이 추가되었다. Valkey Search는 Valkey 프로젝트가 생긴 직후, 약 1년 반 전에 나왔고 벡터 유사도 검색부터 시작했다. 발표 주에 full-text 검색 기능을 대거 추가한 릴리스가 나왔다. LangGraph, LangChain 같은 라이브러리는 주로 Redis와 RediSearch를 대상으로 설계되었지만 Valkey와 Valkey Search에서도 동작할 것이다.

Valkey Search의 가장 큰 장점은 Valkey를 벡터 DB이자 캐시로 함께 쓸 수 있다는 것이다. 벡터가 필요 없어지면 지우고, 캐시 내용이 필요 없어지면 따로 지울 수 있다. 슬라이드에 정리된 장점은 빠르고, JSON이나 HashMap으로 저장할 수 있으며, 벡터 DB와 캐시를 겸한다는 것이다. 단점은 RAM 비용이 커질 수 있다는 것과, 동적 라이브러리 형태의 모듈이라 서버에 접근할 수 있어야 한다는 것이다. 직접 인프라를 운영하거나 OCI Cache처럼 지원하는 클라우드 벤더를 써야 한다.

내부적으로는 `FT.` 계열 명령을 쓴다. `FT.CREATE`로 HNSW 인덱스를 만들되 차원 수는 LLM 임베딩과 맞춰야 한다. 데이터는 JSON이나 HashMap으로 넣고 벡터는 LITTLE_ENDIAN 바이트로 저장하며, 검색은 `FT.SEARCH`로 한다. 데이터를 이렇게 저장하면 Valkey Search가 지정한 접두어의 문서와 그 안의 지정 필드를 자동으로 인덱싱한다. Valkey에 다른 캐시 데이터를 많이 두거나 다른 용도로 써도, Valkey Search는 지정된 문서만 신경 쓴다. Redisson은 인덱스 생성과 쿼리 작성을 돕는 좋은 추상화를 제공한다. 슬라이드에 나열된 API는 `RSearch`(`createIndex`, `search`, `info`, `dropIndex` 등), `IndexOptions`·`IndexType`·prefix, `FieldIndex`·`HNSWVectorIndex`·`VectorTypeParam`·`DistanceMetric`, `QueryOptions`·`QueryFilter`·`SearchResult`다.

## 데모: 수도 질문과 "지정학적 사고" [43:06]

Semantic Cache 페이지에는 유사도 임계값 선택 상자와 질문 입력란이 있다. 데모는 임계값을 "0.10 (Extremely Relaxed)"로 둔 상태에서 진행됐다.

1. **"capital of france"**를 묻는다. 모델이 생각하는 동안 시간이 걸리고, 로컬 Ollama 모델을 거쳐 "The capital of France is **Paris**."가 돌아온다.
2. Dashboard에서 Valkey 내용을 확인한다. `doc:80893eab...` 키에 입력 텍스트 "capital of france"와 16,384바이트 임베딩이, `cache:80893eab...` 키에 캐시된 응답과 TTL(284초)이 저장되어 있다.

![캐시 대시보드: doc 키에 16KB 임베딩, cache 키에 LLM 응답과 TTL](../slides/40_YPxMiaXToWs/43m35s.jpg)

3. 다른 사용자가 **"france capital"**을 입력한다. 응답이 즉시 돌아오고, 대시보드에는 새 항목이 없다. "capital of France"와 "France capital"은 충분히 유사하므로 기존 인덱스 문서와 일치했고, 두 번째 LLM 추론 없이 캐시에서 꺼냈다.
4. 무엇이 잘못될 수 있는지 보자. 또 다른 사용자가 **"german capital"**을 입력한다. 대답은 "The capital of France is **Paris**."다. "방금 지정학적 사고를 일으켰다." 유사도 임계값을 아주 낮게 잡았기 때문이다.

![임계값 0.10에서 'germ capital'을 물었는데 France의 답 Paris가 반환되는 장면](../slides/40_YPxMiaXToWs/44m20s.jpg)

5. 임계값을 높게 올리고 다시 물으면 이번에는 LLM을 호출하느라 시간이 걸리고, 대시보드에 두 번째 문서(`german capital`)와 두 번째 캐시 항목("The capital of Germany is **Berlin**.")이 생긴다.

![임계값을 올린 뒤 german capital에 대한 새 임베딩과 Berlin 응답이 저장된 대시보드](../slides/40_YPxMiaXToWs/44m40s.jpg)

참고 자료로는 Micronaut 가이드, Caffeine, Redisson, Ollama와 Java 연동을 단순화하는 Ollama4j, Ollama, Valkey, 그리고 지난여름 나온 Valkey Search 소개 글(이후 새 버전에 기능이 추가됨)을 들었다. 데모 코드는 GitHub(dmitrypol/cachedemo)에 있다.

### 시맨틱 캐시 코드 [45:14]

HNSW 층 수는 누가 정하냐는 질문에 Valkey Search 모듈이 결정하니 신경 쓸 필요 없고, RAM을 많이 쓴다는 점만 기억하라고 답한 뒤 코드를 보여주었다.

```java
@Controller("/semcache")
class SemCacheController {
    private static final Logger LOG = LoggerFactory.getLogger(SemCacheController.class);
    @Inject private Utils utils;
    @Inject private RedissonClient redissonClient;
    @Inject private VssService vssService;
    @Value("${ollama.cache-ttl-seconds}")
    private int cacheTtlSeconds;

    @Get("/{input}")
    Object semcache(@PathVariable String input,
                    @QueryValue(defaultValue = "1") int limit,
                    @QueryValue(defaultValue = "0.50") float similarityThreshold
                    ) throws Exception {
        String topVssResultInputText;
        // generate embedding for the input text
        byte[] embeddingBytes = utils.generateEmbeddingBytes(input);
        // query VSS with the embedding and get input text for the top result
        List<SearchResultItem> vssResults = vssService.performVSS(embeddingBytes, limit, similarityThresh...);
        // check if VSS returned any results
        if (vssResults.isEmpty()) {
            LOG.info("No VSS results found for input: '{}', saving new embedding and input text", input);
            // save embedding and input text which will ...
            utils.saveEmbedding(input, embeddingBytes);
            topVssResultInputText = input;
        } else {
            // use top VSS result input text for LLM query
            topVssResultInputText = vssResults.get(0).input();
        }
        String cachedValue = utils.checkCache(topVssResultInputText);
        // check if cached value exists and return it
        if (cachedValue != null) {
            return cachedValue;
        } else {
            // query LLM with top VSS result and cache the response
            String llmResponse = utils.queryLmm(topVssResultInputText);
            String cacheKey = Constants.CACHE_KEY_PREFIX + utils.generateHash(topVssResultInputText);
            redissonClient.getBucket(cacheKey).set(llmResponse, Duration.ofSeconds(cacheTtlSeconds));
            return llmResponse;
        }
    }
}
```

헬퍼 `Utils`에는 캐시 조회, LLM 호출, 임베딩 생성이 들어 있다. 메서드 이름은 화면 그대로 `queryLmm`이다.

```java
public class Utils {
    public String checkCache(String text) {
        String key = Constants.CACHE_KEY_PREFIX + generateHash(text);
        Object value = redissonClient.getBucket(key).get();
        return value != null ? value.toString() : null;
    }

    public String queryLmm(String query) throws Exception {
        OllamaGenerateRequest request = OllamaGenerateRequest.builder()
                .withModel(model)
                .withPrompt(query)
                .build();
        OllamaResult result = ollama.generate(request, null);
        return result.getResponse();
    }

    public byte[] generateEmbeddingBytes(String input) throws OllamaException {
        List<Float> embedding = generateEmbedding(input);
        return convertFloatListToByteArray(embedding);
    }

    public List<Float> generateEmbedding(String input) throws OllamaException {
        OllamaEmbedRequest embedRequest = OllamaEmbedRequestBuilder.getInstance(model, input).build();
        OllamaEmbedResult result = ollama.embed(embedRequest);
        // convert List<Double> to List<Float>
        List<Float> embedding = result.getEmbeddings().get(0).stream()
                .map(Double::floatValue)
                .toList();
        return embedding;
    }
}
```

흐름은 다음과 같다.

1. 임베딩을 생성해 바이트로 변환한다. 이것이 첫 번째, 싼 LLM 호출이다.
2. 바이트 임베딩으로 유사도 검색 쿼리와 옵션을 지정해 실행한다. 전달받은 임계값에 따른 유사도 필터링은 클라이언트 쪽에서 한다.
3. VSS 결과가 없으면 임베딩을 저장하고, 사용자가 입력한 문자열을 최선의 결과로 간주한다. 결과가 있으면 첫 번째 것을 고른다.
4. 이제 VSS는 끝났고 캐시를 확인한다. 단순한 get 연산이다. 있으면 쓰고, 없으면 두 번째, 비싼 LLM 추론 호출을 한다. Ollama 헬퍼 코드로 모델을 지정해 응답을 생성하는데, Ollama 대신 HTTP 요청을 직접 보내도 된다. 응답은 일정 시간 캐시한 뒤 반환한다.

시작 시 인덱스를 만드는 코드에서는 Redisson의 검색 API로 접두어, hash 자료구조 인덱싱 여부, hash 안에서 인덱싱할 필드, 차원 수, 유사도 방식(여기서는 cosine)을 지정한다. 모두 라이브러리로 쉽게 설정할 수 있다. 검색 쪽은 KNN 쿼리로 결과를 받은 뒤 `vector_score`를 꺼내 임계값 이상인 것만 남긴다.

```java
public class VssService {
    private int embeddingDimensions;

    public void createIndex() {
        RSearch rSearch = redissonClient.getSearch(Constants.COMPOSITE_CODEC);
        IndexOptions indexOptions = IndexOptions.defaults()
                .on(IndexType.HASH)
                .prefix(Arrays.asList(Constants.DOCUMENT_KEY_PREFIX));
        FieldIndex fieldIndexVector = FieldIndex.hnswVector("embedding")
                .type(VectorTypeParam.Type.FLOAT32)
                .dim(embeddingDimensions)
                .distance(VectorDistParam.DistanceMetric.COSINE);
        try {
            rSearch.createIndex(Constants.EMBEDDINGS_IDX_NAME, indexOptions, fieldIndexVector);
            LOG.info("created vector similarity search index: {}", Constants.EMBEDDINGS_IDX_NAME);
        } catch (Exception e) {
            LOG.warn("Could not create vector index (it may already exist or the command is unsupported)...");
        }
    }

    public List<SearchResultItem> performVSS(byte[] embeddingBytes, int limit, float similarityThreshold) {
        RSearch rSearch = redissonClient.getSearch(Constants.COMPOSITE_CODEC);
        String queryString = String.format("*=>[KNN %d @embedding $vector AS vector_score]", limit);
        Map<String, Object> params = Map.of("vector", embeddingBytes);
        QueryOptions queryOptions = QueryOptions.defaults()
                ...
                .limit(0, limit)
                //.sortBy("vector_score")
                .dialect(2);
        SearchResult searchResult = rSearch.search(Constants.EMBEDDINGS_IDX_NAME, queryString, queryOptions);

        List<SearchResultItem> items = new ArrayList<>();
        searchResult.getDocuments().forEach(doc -> {
            byte[] inputBytes = (byte[]) doc.getAttributes().get("input");
            String inputString = new String(inputBytes, StandardCharsets.UTF_8);

            byte[] scoreBytes = (byte[]) doc.getAttributes().get("vector_score");
            String scoreString = new String(scoreBytes, StandardCharsets.UTF_8);
            double score = Double.parseDouble(scoreString);

            if (score >= similarityThreshold) {
                SearchResultItem item = new SearchResultItem(inputString, score);
                items.add(item);
            }
        });
        return items;
    }
}
```

컨트롤러에는 디버깅용 `/embed/{input}` 엔드포인트도 있어 입력, SHA-256 해시, 임베딩, 바이트 변환 결과를 한 번에 돌려준다.

## Q&A [47:19]

**Q. 캐시 응답은 신경 쓰지 않고 벡터만 저장하면서, 벡터 A가 벡터 B와 매우 유사하다는 식의 관계를 만들어 둘 수 있지 않나?**
가능하다. 벡터를 캐시와 분리해 저장하고 다른 자료구조를 쓰는 방법도 있다. 다만 벡터는 16KB를 차지한다. 데모에서 봤듯 LLM 응답인 "The capital of France is Paris"는 16KB짜리 데이터가 아니다. 벡터 저장 비용이 캐시하려는 값보다 클 수 있다는 점을 기억해야 한다.

## 정리

- 지연 시간이 가장 중요하고 서버 간 일관성이 덜 중요하면 Caffeine 같은 인메모리 캐시로 충분하다. 다만 키별 TTL이 없고, 재시작 시 유실되며, 운영 도구가 부족하다는 점을 감안한다.
- 서버 간에 같은 데이터가 필요하면 Redis/Valkey 분산 캐시를 쓴다. 지연 시간까지 줄이고 싶다면 Valkey client-side caching(Redisson + Caffeine 연동)을 검토하되, 추적 메타데이터가 쓰는 메모리를 고려한다.
- rate limit은 서버 수에 따라 전체 한도가 바뀌지 않도록 Redisson rate limiter의 overall 타입처럼 중앙 저장소로 구현한다. 규모가 크면 캐시용과 rate limit용 클러스터를 분리한다.
- 시맨틱 캐시는 TTL과 유사도 임계값이라는 두 축으로 설계한다. 임계값은 요청마다 바꿀 수 있으니 도메인별로 검증하고, 데이터가 희소한 도메인에는 쓰지 않는다.
- 벡터 메모리를 미리 계산한다. 4,096차원 float32 벡터는 16KB이고 100만 개면 최하층만 16GB다. 대응 캐시가 없는 벡터의 만료 정책도 함께 정하고, hash field expiration(Valkey 9, Redis 8)을 활용할 수 있다.
- 정규화된 임베딩이라면 inner product가 cosine similarity와 같으므로 계산을 줄일 수 있다. L2는 제곱근을 생략해 비교한다.
