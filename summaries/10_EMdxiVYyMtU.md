---
index: 10
id: EMdxiVYyMtU
title: "OOP vs. Data-Oriented Programming: Which One to Choose?"
title_ko: "OOP와 데이터 지향 프로그래밍, 무엇을 택할까?"
speakers: ["Venkat Subramaniam (Agile Developer, Inc.)"]
type: talk
category: language
tags: ["OOP", "Data-Oriented Programming", "Pattern Matching", "Records", "Sealed Interfaces", "Unnamed Variables", "Design Principles"]
tldr: "서드파티 타입처럼 다형성이 맞지 않는 상황에서는 record, sealed interface, 패턴 매칭 switch를 쓰는 데이터 지향 프로그래밍이 더 단순하고 컴파일 타임 안전성까지 준다. OOP와 DOP 중 하나를 고르지 말고 맥락에 따라 둘 다 쓰라는 발표."
---

## 개요

Agile Developer, Inc.의 Venkat Subramaniam은 40년 가까이 코드를 써 온 컨설턴트다. 슬라이드 없이 터미널의 할 일 목록, IntelliJ IDEA 라이브 코딩, vim으로 쓰는 메모 파일(`discussions.txt`)만으로 발표를 진행했다. 목차는 OOP의 네 기둥, OOP의 본질, OOP 활용, 클래스가 거추장스러워지는 순간, 서드파티·외부 데이터 처리, 패턴 매칭, record, sealed, 그리고 무엇을 고를 것인가 순이다.

문제의식은 이렇다. 다형성은 OOP의 핵심이고 확장성을 주는 강력한 도구지만, 모든 도구에는 수확 체감 지점이 있다. 수정할 수 없는 서드파티 클래스 계층에 타입별 로직을 붙여야 할 때 OOP 방식을 고집하면 평행 클래스 계층, 리플렉션 팩토리, 런타임 오류가 따라온다. 이 경우 Java의 pattern matching switch, record, sealed interface를 쓰는 데이터 지향 프로그래밍(DOP)이 훨씬 단순하고, 새 타입이 추가되면 Jira 티켓 대신 컴파일 오류로 알려 준다.

결론은 둘 중 하나를 고르는 것이 아니다. "Polymorphism is to OOP as Pattern Matching is to DOP." 각각이 맞는 자리에서 둘 다 쓰고, 어느 쪽도 과하게 밀어붙이지 말라는 것이다. 설계 원칙을 기계적으로 따르지 말고 비용 대비 이익을 따지며, 논쟁 대신 프로토타입을 만들어 비교하라고 권한다.

![발표 목차가 적힌 터미널 화면](../slides/10_EMdxiVYyMtU/00m30s.jpg)

## OOP의 네 기둥과 본질은 다형성 [00:00]

Java는 처음부터 객체지향 프로그래밍을 지원했고, 이후 함수형 프로그래밍도 상당 부분 가능해졌다. OOP의 네 기둥은 추상화, 캡슐화, 상속, 다형성이다. Venkat은 상속을 "네 기둥 중 가장 약한 고리"라고 부른다. 가장 좋아하는 것은 다형성인데, 코드의 확장성이 다형성에서 나오기 때문이다. 참조에 대해 메서드를 호출하면, 실제로 실행되는 메서드는 컴파일 타임의 참조 타입이 아니라 런타임 타입에 따라 정해진다. 그 위에 수많은 원칙과 관행이 쌓여 있다. 그래서 그에게 OOP의 본질은 다형성이다.

그는 OOP가 주류가 되기 전부터 프로그래밍을 했다. 젊은 시절 "OOP는 별로다", "OOP만이 답이다" 하는 논쟁과 싸움을 지켜봤고, 결국 모두가 OOP에 올라탔다.

## OOP를 제대로 쓰는 예: 결제 수단과 DIP [01:02]

다형성이 빛나는 아주 단순한 예부터 본다. 주문 처리기가 주문을 처리하고, 결제는 신용카드로 한다.

```java
public class Sample {
  public static void main(String[] args) {
    var orderProcessor = new OrderProcessor();

    orderProcessor.processOrder(new CreditCard(/* ... details ...*/));
  }
}
```

`OrderProcessor`에는 문제점이 주석으로 적혀 있다.

```java
import payments.CreditCard;

public class OrderProcessor {
    //It is tightly coupled to CreditCard
    //tight coupling makes it harder to test and to extend code

    //What if we want to accept payment via some other method, for
    //example, through bank transfer, etc.

    //In order to do that, we have to change the OrderProcess class.
    //This, we know as, a violation of the Open Closed Principle
    //To solve it we may use Dependency Injection Principle

    public void processOrder(CreditCard creditCard) {
        //... do work
        creditCard.charge(1000);
        //... do more work
    }
}
```

`processOrder`가 `CreditCard`를 받으면 문제가 바로 보인다. 신용카드에 강하게 결합되어 있다. 강한 결합은 확장을 어렵게 하고 테스트도 어렵게 한다. 회사가 PayPal이나 계좌 이체 같은 다른 결제 수단을 받으려면 이 코드를 고쳐야 하니 개방-폐쇄 원칙(OCP) 위반이다.

코드를 확장 가능하게 만드는 열쇠는 추상화와 다형성이고, 이때 기대는 것이 의존성 역전 원칙(DIP)이다.

- `PaymentMethod` 인터페이스를 만들고 `charge(amount)` 메서드를 둔다.
- `processOrder`는 `CreditCard`가 아니라 `PaymentMethod`를 받는다.
- `CreditCard`와 `Paypal`이 각각 `PaymentMethod`를 구현한다.

```java
package orders;

public interface PaymentMethod { ... }   // charge(int amount)를 선언

// OrderProcessor
public void processOrder(PaymentMethod paymentMethod) {
    //... do work
    paymentMethod.charge(1000);
    //... do more work
}

// payments 패키지
public class CreditCard implements PaymentMethod {
    public void charge(int amountInCents) { System.out.println("charging credit card for ..."); }
}

// client 패키지
public class Paypal implements PaymentMethod {
    @Override
    public void charge(int amount) {
        //...
    }
}
```

`Sample`의 호출부는 한 줄만 바뀐다.

```java
//orderProcessor.processOrder(new CreditCard(/* ... details ...*/));
orderProcessor.processOrder(new Paypal(/* ... details ...*/));
```

이제 `processOrder`는 특정 구현이 아니라 인터페이스에 의존하고, 그 인터페이스를 구현하는 결제 수단이면 무엇이든 받는다. Spring 같은 프레임워크의 의존성 주입도 같은 생각을 한 단계 더 밀고 나간 것이다. 수십 년 동안 반복해서 누려 온 이점이다. 메모 파일 첫 줄에 적은 문장도 "Polymorphism rules"였다.

## 도구에는 수확 체감 지점이 있다 [05:15]

거의 모든 것에는 수확 체감 지점이 있다. 도구는 올바른 용도로 쓸 때 쓸모 있고, 엉뚱한 용도로 쓰면 도구를 안 쓴 것보다 더 큰 피해를 낸다. 그러니 OOP가 언제 훌륭하고 언제 짐이 되는지 가려낼 줄 알아야 한다.

## 서드파티 클래스와 감사 요구사항 [06:18]

이번에는 서드파티 클래스 묶음이 있다고 하자. 소스 코드에 접근할 수 없거나, 접근은 되더라도 "정치적으로" 수정할 권한이 없는 경우다. 외부 회사나 오픈소스 라이브러리일 수도 있지만, 엔터프라이즈에서는 다른 팀이 만든 사내 라이브러리인 경우가 많다. 클래스를 쓸 수는 있어도 고칠 수는 없다.

구성은 `Trade` 인터페이스와 이를 구현한 `Buy`, `Sell` 두 클래스다.

```java
package trade;

public class Buy implements Trade {
  public final String ticker;
  public final int quantity;

  public Buy(String theTicker, int theQuantity) {
    ticker = theTicker;
    quantity = theQuantity;
  }

  public void perform() {
    System.out.println("Performing Buy of ticker %s quantity %d".formatted(ticker, quantity));
  }
}
```

`Trade` 인터페이스에는 `void perform();` 하나만 있다.

비즈니스 요구사항은 이렇다. Buy 수량이 5,000을 넘거나 Sell 수량이 10,000을 넘으면 감사(audit)를 해야 한다. 법이나 규제 때문에 특정 거래를 모니터링해야 하는 요구는 실무에서 흔하다. 클라이언트 쪽 `SampleTrade`는 거래 네 건을 처리하고, `processTrade`는 `AuditRules.audit`을 부른 다음 `perform`을 호출한다.

```java
public class SampleTrade {
  public static void main(String[] args) {
    //Trade, Buy, Sell are third party class
    processTrade(new Buy("GOOG", 200));
    processTrade(new Buy("AMZN", 60000));

    processTrade(new Sell("MSFT", 300));
    processTrade(new Sell("INTC", 30000));
  }

  private static void processTrade(Trade trade) {
    //suppose your business says we need to conform to
    //a legal requirement.
    //If buys are for quantity > 5000 or sells are for
    //quantity > 10000 we need to audit

    AuditRules.audit(trade);
    trade.perform();
  }
}
```

Venkat은 원래 이 코드를 AOP로 짜 봤다고 털어놓는다. AspectJ를 넣어 `perform`이 호출되면 pointcut에서 자동으로 감사가 끼어들게 했는데, 다 짜고 보니 복잡도만 늘고 얻은 것은 하나도 없어서 그냥 `audit`을 직접 호출하기로 했다.

## OOP식 해법: 평행 계층과 리플렉션 팩토리 [09:28]

OOP에서 추구하는 것은 확장성이다. 그래서 `audit` 안에서 `TradeAudit`을 얻어 그쪽에 일을 넘긴다.

```java
public class AuditRules {
    public static void audit(Trade trade) {
        TradeAudit tradeAudit = createAudit(trade);

        tradeAudit.audit(trade);
        //Kick the can down the road
    }
    ...
}
```

Venkat은 이것을 "kick the can down the road 패턴"이라고 부른다. 문제를 풀지 않고 다음 함수로 미룰 뿐이라는 뜻이다. `TradeAudit`은 `audit(Trade trade)` 하나를 가진 인터페이스다.

`BuyAudit`을 만들면서 다형성과의 마찰이 시작된다. 그의 표현으로는 지금까지 함께 고개를 끄덕이던 친구가 "방금 뭐라고 했어?" 하고 갈라서는 순간이다. 파라미터를 `Buy`로 받고 싶지만 그러면 시그니처가 달라져 `@Override`에 빨간 줄이 생긴다. 그래서 `Trade`를 받고 `instanceof`로 검사한다.

```java
public class BuyAudit implements TradeAudit {
  @Override
  public void audit(Trade trade) {
    if(trade instanceof Buy buy) {
      if(buy.quantity > 5000) {
        System.out.println("auditing buy....");
      } else {
        throw new RuntimeException("Unexpected trade");
      }
    }
  }
}
```

화면의 코드를 보면 `else`가 타입 검사가 아니라 수량 검사에 붙어 있다. 그래서 기준 이하의 Buy(예: `GOOG` 200주)도 "Unexpected trade"로 떨어진다. 뒤에서 런타임 오류가 `BuyAudit.java:13`에서 나는 것도 이 줄이다. 발표 중에 원인을 짚지는 않았다.

`SellAudit`은 "인류 최고의 발명품"인 복사-붙여넣기로 만든다. 처음 붙여 넣은 화면은 `Buy`만 `Sell`로 바뀌고 수량 기준은 그대로 `5000`, 출력 문자열도 `"auditing buy...."`인 상태였다.

```java
public class SellAudit implements TradeAudit {
  @Override
  public void audit(Trade trade) {
    if(trade instanceof Sell sell) {
      if(sell.quantity > 5000) {
        System.out.println("auditing buy....");
      } else {
        throw new RuntimeException("Unexpected trade");
      }
    }
  }
}
```

이렇게 고쳐야 할 곳 하나를 빼먹으면 누군가 Jira 티켓을 올리게 된다. 복사-붙여넣기는 오류까지 같이 복사한다. 결국 고치긴 했지만 뒷맛이 남는다. 공개적으로는 말하지 않고 조용히 "DRY를 살짝 어겼을 뿐"이라고 스스로를 달랜다.

이제 `BuyAudit`과 `SellAudit` 중 무엇을 쓸지 골라야 하니 팩토리가 필요하다. "팩토리 없는 Java 애플리케이션을 상상할 수 있나?" `if (trade instanceof Buy) return new BuyAudit()` 같은 if 사슬을 쓰면 확장성이 없고 동료도 잃는다. 그래서 "멋지게" 리플렉션을 쓴다.

```java
private static TradeAudit createAudit(Trade trade) {
  var className = "client." + trade.getClass().getSimpleName() + "Audit";

  try {
    return (TradeAudit) Class.forName(className).getDeclaredConstructor().newInstance();
  } catch (InstantiationException e) {
    throw new RuntimeException(e);
  } catch (IllegalAccessException e) {
    throw new RuntimeException(e);
  } catch (InvocationTargetException e) {
    throw new RuntimeException(e);
  } catch (NoSuchMethodException e) {
    throw new RuntimeException(e);
  } catch (ClassNotFoundException e) {
    throw new RuntimeException(e);
  }
}
```

`audit` 쪽은 `TradeAudit tradeAudit = createAudit(trade);`로 바뀐다.

![리플렉션으로 감사 클래스를 생성하는 AuditRules.createAudit 코드](../slides/10_EMdxiVYyMtU/16m30s.jpg)

컴파일러가 처리하라고 요구하는 예외를 전부 잡아 줘야 한다. "이 아름다운 코드를 사진 찍고 싶으면 잠깐 기다리겠다"는 농담이 나온다. 실행해 보니 런타임에 `RuntimeException: Unexpected trade`가 `BuyAudit.audit(BuyAudit.java:13)` → `AuditRules.audit(AuditRules.java:12)` → `SampleTrade.processTrade(SampleTrade.java:23)` 순으로 터졌다. 어디서 잘못 잡혔는지는 디버깅해서 찾아야 하는 상황이 된다.

## OOP 해법 평가: 확장성의 대가 [16:48]

Venkat은 메모 파일에 지금까지 한 일을 정리한다.

- Polymorphism rules
- We (mildly) violated DRY
- We are following the Open Closed Principle
- We are using DIP
- We built a parallel hierarchy of classes

![메모 파일: 서드파티 Trade 계층과 그에 평행한 TradeAudit 계층](../slides/10_EMdxiVYyMtU/19m50s.jpg)

OCP와 DIP를 지켰다고 뿌듯해할 수 있지만, 실제로 한 일은 서드파티의 `Trade`/`Buy`/`Sell` 계층과 똑같은 모양의 `TradeAudit`/`BuyAudit`/`SellAudit` 평행 계층을 만든 것이다. 그런데 기분은 나쁘지 않다. 끔찍한 일을 하고 나서 패턴 이름을 붙이면 괜찮아 보이기 때문이다. "command 패턴, visitor 패턴을 썼다"고 이력서에 쓸 수도 있다. 하지만 디자인 패턴과 함께한 35년 동안 visitor 패턴을 의미 있게 쓰는 사람은 거의 보지 못했고, 대부분은 결국 아주 단순한 코드로 리팩터링하고 끝났다고 한다. 거의 이익 없이 엄청난 복잡도를 들여온 셈이다.

장점도 공정하게 짚는다. 서드파티가 새 `Trade` 타입을 추가해도 기존 코드를 고칠 필요가 없다. "그냥(simply)" 새 Audit 클래스 하나만 추가하면 된다. "simply"라는 단어를 붙이는 이유는 아무도 반발하지 못하게 하려는 것이라는 농담도 덧붙였다. 소프트웨어 모듈은 확장에는 열려 있고 수정에는 닫혀 있어야 한다는 OCP의 장점 그대로다.

그런데 새 Audit 클래스를 추가하지 않으면 어떻게 될까?

- 컴파일 오류가 날까? 나지 않는다.
- 런타임 오류가 난다.
- "I would rather get a compilation error than a JIRA ticket."

컴파일 오류는 바로 고치고 넘어가면 된다. Jira 티켓은 이틀 뒤에 와서, 그때부터 문제가 어디 있는지 찾아 헤매야 한다. 유연성은 얻었지만 Jira 티켓이 따라다닌다.

## 인지 부하와 변경 비용의 변화 [22:05]

OOP를 쓰고(어쩌면 남용하고) 있지만 이 코드는 매우 복잡하다. 코드가 많고, 읽을 것이 많고, 유지보수할 것이 많다. 도메인 전문가가 와서 변경을 요청하면, 프로젝트에 새로 온 사람이나 몇 주간 코드를 안 본 사람은 이 모든 연결을 다시 따라가야 한다. 그 사이 "어떻게 돼 가요?"라고 물으면 "지금 파악 중이니 말 걸지 마세요"가 된다. 인지 부하(cognitive load)가 크다는 뜻이다. Venkat은 자신이 OOP에 반대하는 게 아니라고 거듭 강조한다. OOP를 좋아하지만, 서드파티 코드에 이 방식을 계속 밀어붙이면 괴물을 만들게 되고 이익은 줄어든다. 여기가 전환점이다.

그는 자기 경험으로 변경 비용이 어떻게 바뀌었는지 설명한다. 35년 전쯤 C++로 상용 애플리케이션을 짤 때 클래스가 3,000개쯤 있었다. C++은 헤더와 구현 파일로 "두 번 벌을 주기" 때문에 파일은 6,000개였다. IDE도 리팩터링 도구도 없어서 vi나 Emacs로 코드를 보고, 바꿀 곳은 grep으로 찾았다. grep이 1,000개 파일을 내놓으면 "희생자"를 찾아 500개씩 나눠 주고 주말 내내 고치게 했다. 지금은 IDE에서 우클릭 한 번으로 리팩터링하면 눈 깜짝할 사이에 수천 개 파일이 바뀐다. 주말 프로젝트가 밀리초 만에 끝난다.

- Decades ago the cost of change was huge.
- Today a lot of those costs are negligible.

그러니 이제는 싸진 변경을 줄이려고 그렇게 애쓸 필요가 있는지 물어야 한다. 그 원칙들이 쓰였을 때 그는 젊은 개발자였고, 당시에는 그만큼 고생했으니 원칙이 큰 의미가 있었다. 지금은 그만큼 의미가 없는데도 옛 원칙에 매달려 시스템을 과잉 설계하고 있다. 컨설턴트로 세계 곳곳의 팀을 만나면 엄청나게 복잡한 코드를 보게 되고, 왜 이렇게 짰느냐고 물으면 "이 설계 원칙을 따라야 했다"는 답이 돌아온다. 원칙을 따르다가 괴물을 만들었다면 그게 가치가 있었는지 다시 따져 봐야 한다. 원칙이 쓸모없다는 말이 아니다. 원칙에는 적용되는 맥락이 있고, 어떤 때는 다른 원칙이 우선해야 한다.

## 데이터 지향 해법: 패턴 매칭 switch [27:24]

필요 없는 복잡도부터 걷어 낸다. `SellAudit`, `BuyAudit`, `TradeAudit`을 지우고 `audit`의 변경을 되돌린다. "Life and programming is full of trade offs." 매 순간 타협하며 사는 것이고, 완벽은 없으니 어느 쪽이 더 나은 이익을 주는지 따지면 된다.

이번 경우 `Trade`는 행동보다 데이터를 나타낸다. 그러니 trade에 대해 pattern matching switch expression을 쓴다. 처음에는 예상 못 한 타입에 대한 `case Trade`를 두고 시작한다.

```java
public static void audit(Trade trade) {
  var auditInfo = switch (trade) {
    case Buy buy when buy.quantity > 5000 -> "auditing buy";
    case Sell sell when sell.quantity > 10000 -> "auditing sell";
    case Buy buy -> "";
    case Sell sell -> "";
    case Trade aTrade -> new RuntimeException("Unexpected trade");
  };

  System.out.println(auditInfo);
}
```

`case Trade` 줄은 예외를 던지는 것이 아니라 `RuntimeException` 객체를 값으로 돌려주는 형태로 화면에 남아 있다. 기준 이하의 Buy·Sell은 특별히 할 일이 없으니 빈 값을 돌려준다. 실행하면 의도대로 동작한다. 남아 있던 이전 코드 한 조각 때문에 한 번 더 실행해야 했다.

이 코드의 장점을 그는 이렇게 적는다. "It is simple, it is obvious, it is right in front of you." 누가 이 코드가 뭘 하느냐고 물으면 설명할 필요 없이 보여 주면 된다. 넘어야 할 산이 없다.

- It does not violate DRY
- It violates OCP

새 거래 타입이 생기면 이 코드에 case를 추가해야 하므로 OCP를 어긴다. 그래서 비용 대비 이익을 물어야 한다. 이 수정은 평행 계층을 만들고 유지하는 것에 비하면 거의 비용이 없다. 30년 전에는 큰일이었지만 지금은 사소하다. 반대로 "절대 코드를 수정하지 않겠다, 완전한 확장성이 필요하다"고 고집하면 그 작은 이익을 위해 과도한 복잡도라는 벌금을 낸다. 게다가 OOP 해법도 DRY를 어기고 있었으니, 모든 원칙에서 이기는 해법은 애초에 없었다. 결국 질문은 "DRY를 어기고 OCP를 지키는 것"과 "OCP를 어기고 DRY를 지키는 것" 중 어느 쪽 비용이 더 싸냐는 것이다. 결과를 묻지 않고 원칙만 따르면 무거운 설계가 남고, 언젠가 다른 사람이 와서 통째로 버리고 다시 짜게 된다.

## Record와 분해 패턴, unnamed 변수 [35:53]

서드파티 코드를 직접 고칠 수는 없지만 "뇌물"은 줄 수 있다. 돈다발을 들고 가서 모던 Java 기능을 좀 써 달라고 부탁하는 것이다. 이제 Venkat은 모자를 바꿔 써서 서드파티 팀 입장이 된다. 그 팀은 `Buy`와 `Sell`을 record로 바꾼다.

```java
package trade;

public record Buy(String ticker, int quantity) implements Trade {
  public void perform() {
    System.out.println("Performing Buy of ticker %s quantity %d".formatted(ticker, quantity));
  }
}
```

`Sell`도 필드·생성자를 지우고 `public record Sell(String ticker, int quantity) implements Trade`로 같은 모양이 된다. 전사본에는 quantity를 String이라고 말하는 대목이 있지만 화면상 타입은 `int`다.

새 버전이 나오면 다시 우리 프로젝트로 돌아온다. record는 component를 가지므로 record 분해 패턴(deconstruction pattern)을 쓸 수 있다. `Buy`를 통째로 받는 대신 ticker와 quantity를 꺼낸다. 그런데 ticker는 쓰지 않는다. "I don't care"를 뜻하는 국제 기호가 있으니 바로 밑줄(`_`)이다.

```java
public class AuditRules {
  //International symbol for "I don't care" _
  public static void audit(Trade trade) {
    var auditInfo = switch (trade) {
      case Buy(var _, var quantity) when quantity > 5000 -> "auditing buy";
      case Sell(var _, var quantity) when quantity > 10000 -> "audting sell";
      case Buy buy -> "";
      case Sell sell -> "";
      case Trade aTrade -> new RuntimeException("Unexpected trade");
    };

    System.out.println(auditInfo);
  }
}
```

![record 분해 패턴과 unnamed 변수를 쓴 패턴 매칭 switch](../slides/10_EMdxiVYyMtU/39m05s.jpg)

record로 바뀐 버전을 받아 기존 switch 그대로 실행해도 잘 돌아간다(출력 끝부분: `audting sell`, `Performing Sell of ticker INTC quantity 30000`, `Process finished with exit code 0`). 분해 패턴으로 바꾼 직후에는 `case Buy(var ticker, var quantity)`처럼 ticker를 이름 붙여 꺼냈다가, 쓰지 않으니 `_`로 바꿨다.

예전에는 안 쓰는 변수를 `ignore`라고 이름 붙였고, 두 개면 `ignore1`, `ignore2`가 되어 보기 좋지 않았다. 밑줄은 몇 번이든 반복할 수 있어서 여러 파라미터를 무시할 수 있다. 이것이 unnamed 변수(패턴)다.

## Sealed interface와 default 없는 switch [39:03]

아직 가시 같은 문제가 하나 남았다. 마지막 `case Trade`가 있는 한 새 타입이 추가되면 여전히 런타임에 실패하고, Jira 티켓이 계속 온다. 그렇다고 그 case를 지우면 switch가 모든 경로를 다루지 않는다는 오류가 난다. 패턴 매칭 switch expression은 완전성(exhaustiveness)을 검사해 주기 때문이다. 우리는 지금 거래 타입이 둘뿐이라는 걸 알지만, 그걸 아는 쪽은 서드파티다.

그래서 돈을 조금 더 보내 sealed로 바꿔 달라고 한다. 서드파티 팀은 `Trade`를 `Buy`와 `Sell`만 허용하는 sealed interface로 바꾼다.

```java
public sealed interface Trade permits Buy, Sell { ... }
```

(설명을 바탕으로 재구성한 선언이다.)

새 버전을 받으면 빨간 줄이 사라진다. default 없이도 switch가 완전해지기 때문이다.

```java
var auditInfo = switch (trade) {
  case Buy(var _, var quantity) when quantity > 5000 -> "auditing buy";
  case Sell(var _, var quantity) when quantity > 10000 -> "audting sell";
  case Buy buy -> "";
  case Sell sell -> "";
};
```

![sealed Trade 덕분에 default 없이 완전해진 switch](../slides/10_EMdxiVYyMtU/44m40s.jpg)

필요 없는데 default를 쓰고 싶다면 그 이유는 "코드 줄 수로 월급을 받아서"쯤일 거라고 그는 농담한다. 그는 최소한의 코드를 좋아하고, 필요 없는 건 쓰지 않는다. 더 중요한 이유도 있다. default를 쓰면 무엇을 해야 할지 모르는 상태에서 엉뚱한 동작을 넣게 되고, 새 타입이 추가되었을 때 "이 타입에는 이렇게 해야 하는데 코드는 다르게 동작한다"는 Jira 티켓을 또 받는다. default를 쓰지 않으면 새 타입이 추가될 때 컴파일 오류가 난다. 그러면 비즈니스에 가서 "새 타입이 생겼는데 어떻게 처리할까요?" 하고 묻고, 요구사항을 받아서 구현하면 된다. "What a concept."

### 재컴파일되지 않은 경우의 안전장치 [42:11]

엣지 케이스도 있다. 세 당사자가 있다고 하자. `Trade`를 만든 서드파티, 이 switch가 있는 중간 코드, 중간 코드를 호출하는 세 번째 코드다. `Trade`가 바뀌고 호출 쪽은 재컴파일됐는데 중간 코드는 재컴파일되지 않았다면, 호출 쪽이 새 타입을 만들어 default 없는 중간 코드에 넘길 수 있다. 이럴 때를 대비해 Java 컴파일러가 바이트코드에 default를 자동으로 넣어 둔다. 바이트코드를 보면 이 경우 `MatchException`을 던지는 default가 들어 있다. 현실적으로는 재컴파일하면 컴파일 오류가 나고, 재컴파일하지 않았더라도 테스트에서 이 예외가 잡힌다. "테스트도 안 한다면? 거기까지는 가지 말자." 결국 피드백은 반드시 온다. 그러니 필요 없는 default를 쓸 이유는 전혀 없다.

메모 파일에는 "We get a compilation error when a new type is added to the third party and our code does not handle."이라고 적었다.

## 이것이 데이터 지향 프로그래밍이다 [43:16]

왜 이것을 데이터 지향 프로그래밍이라 부르는가. 객체지향은 클래스 계층, 추상화, 추상화의 확장, 다형성에 기댄다. 모두 훌륭하다. 데이터 지향은 데이터 집합에 초점을 둔다. 흔히 서드파티에서 받은 데이터이고, 그 데이터가 어떤 성질을 가지면 어떤 동작을 하겠다고 기술한다.

Venkat이 꼽는 이점은 비즈니스와 소통이 잘된다는 점이다. 비즈니스는 코드의 복잡함에는 관심이 없고 소통에 관심이 있다. 이 코드를 함께 보며 "우리가 하는 일이 이건데, 맞나요?"라고 물을 수 있다. 변경 비용이 조금 있긴 하지만, 컴파일 오류가 정확히 어디를 고쳐야 하는지 알려 주니 그 비용은 아주 작다. 평행 계층을 만들어야 하고 새 타입에 컴파일 오류도 나지 않는 쪽과 비교하면 더욱 그렇다. 모든 항목에서 이길 수는 없다. 트레이드오프를 따질 때 물어야 할 것은 누적해서 장기적으로 순이익(net positive)이 나느냐다.

## 무엇을 고를 것인가: 둘 다 [45:23]

답은 "둘 다, 각각이 맞는 곳에서"다. 어느 한쪽 편을 들 이유가 없다. 소프트웨어 개발은 이 논의를 사안마다 반복하는 일이다. Venkat은 "best practice"를 영어에서 가장 나쁜 단어라고 부른다. 목록을 써 놓고 체크하다가 안 되면 "나 탓하지 말고 목록 쓴 사람한테 가라"는 뜻이 되기 때문이다. 그가 보기에 중요한 것은 맥락, 비용, 편의성, 단순성이다.

![최종 메모: OOP와 DOP 중 무엇을 고를 것인가에 대한 결론](../slides/10_EMdxiVYyMtU/49m00s.jpg)

- Data Oriented Programming
- Which one should we choose?
- Both, but wherever each one of them make sense.
- Polymorphism is to OOP as Pattern Matching is to DOP
- A prototype is worth a million arguments
- "How does it feel?"

다형성이 맞는 곳에서는 다형성을 써서 OOP의 이점을 얻고, 패턴 매칭이 맞는 곳에서는 패턴 매칭을 써서 DOP의 이점을 얻는다. 다만 어느 쪽도 과하게 밀어붙이지 않는다. 어떤 설계가 나은지를 두고 팀이 다투면, 그는 다투지 말고 프로토타입을 만들어 보라고 한다. 두 설계를 나란히 만들어 놓고 감정을 걷어 낸 채 "이 상황에서 어느 쪽이 더 나은 설계로 느껴지는가?"를 묻는다. 편견과 바람을 들고 끝없이 논쟁할 수도 있고, 프로토타입을 나란히 놓고 "이 경우엔 이게, 저 경우엔 저게 낫다"고 판단해 그 자리에 맞는 쪽을 고를 수도 있다. 그렇게 하면 이길 수 있다는 것이 그의 권고다.

이 세션에는 별도의 Q&A가 없었다.

## 정리

- 다형성은 OOP의 핵심이고, 결제 수단처럼 우리가 통제하는 타입에 DIP를 적용하는 경우에는 여전히 최선의 확장 수단이다.
- 수정할 수 없는 서드파티 계층에 타입별 로직을 붙일 때 OOP를 고집하면 평행 계층, 리플렉션 팩토리, DRY 위반이 생기고, 새 타입 누락은 런타임 오류(Jira 티켓)로 드러난다.
- 이럴 때는 pattern matching switch, record 분해 패턴, unnamed 변수(`_`), sealed interface를 조합한 데이터 지향 방식이 단순하고 읽기 쉬우며, 새 타입 추가를 컴파일 오류로 알려 준다.
- sealed 타입에 대한 switch에는 default를 쓰지 않는다. 컴파일러가 완전성을 검사하고, 재컴파일되지 않은 코드에는 바이트코드 수준에서 `MatchException`을 던지는 default가 자동으로 들어간다.
- IDE 리팩터링 덕분에 변경 비용이 크게 줄었으니, OCP 같은 원칙을 기계적으로 따르지 말고 비용 대비 이익으로 판단한다.
- OOP와 DOP 중 하나를 고르지 말고 맥락에 맞게 둘 다 쓴다. 설계 논쟁은 프로토타입을 나란히 만들어 비교해서 결정한다.
