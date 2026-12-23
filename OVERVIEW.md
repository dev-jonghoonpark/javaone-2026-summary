## JavaOne 2026을 관통한 다섯 가지 흐름

**1. "AI 시대의 Java": 플랫폼은 빌딩 블록을, 생태계는 에이전트를.**
개막 키노트의 메시지는 "Java는 AI가 필요한 거의 모든 곳에 있다"였습니다. Paul Sandoz는 AI를 training, inference, agent, agentic의 네 층으로 나눴습니다. agent 계층은 Java로 이미 충분히 만들 수 있고, inference와 training은 Valhalla·Panama·Babylon(HAT) 같은 범용 빌딩 블록으로 받친다는 전략입니다 ([#09](talks/09-rL3sWS_8b-g.html), [#03](talks/03-FNM5HeI9QmM.html), [#62](talks/62-3fLCOqpIfI0.html)). 애플리케이션 쪽에서는 LangChain4j, Spring AI 2.0, Helidon, Koog으로 에이전트·MCP 서버·RAG·guardrail을 만드는 세션이 가장 많았습니다 ([#01](talks/01-1LnpBJ6TLLc.html), [#11](talks/11-ewSwIZvN9lY.html), [#54](talks/54-Tg3BN36v-wQ.html), [#57](talks/57-Wd4Uo5bwaAo.html)).

**2. 코딩 에이전트를 실무에 들이기.**
AGENTS.md와 정적 분석으로 에이전트를 바꿔도 같은 품질 기준을 지키게 하는 방법, skill로 마이그레이션 지식을 담는 방법, 표준 API를 쓰면 프롬프트가 짧아진다는 관찰이 나왔습니다. Netflix는 대규모 업그레이드에 Claude Code 배치를 쓴 사례를 공유했습니다 ([#43](talks/43-pgK9Exj3INk.html), [#31](talks/31-9ENZKKtUs4Y.html), [#12](talks/12-MMIPCyXZDAk.html), [#48](talks/48-ojnrQBcXDik.html), [#50](talks/50-ucJTPda_zx0.html)). 조직 차원에서 AI 도입을 어떻게 시작할지는 [#66](talks/66-RjRzUpIcpAc.html)에서 다룹니다.

**3. 언어: 불변 데이터와 Valhalla로 수렴.**
JDK 26(primitive patterns, lazy constants, HTTP/3, structured concurrency, JEP 500)을 정리한 뒤, 다음 단계로 value class, derived record creation, deconstructor, carrier class, type class 기반 숫자 타입이 소개됐습니다. 흩어져 보이는 기능들이 "불변 데이터를 쉽고 안전하게"라는 한 방향으로 모인다는 설명이 여러 세션에서 반복됐습니다 ([#39](talks/39-86eK0Or2eIE.html), [#30](talks/30-BdLND9D81lI.html), [#06](talks/06-LEBdgYS0Lc4.html), [#58](talks/58-b6cXuA84c9g.html), [#22](talks/22-LN0XKkjugIk.html)).

**4. 런타임: 업그레이드만 해도 빨라진다.**
Leyden AOT 캐시(Netflix에서 시작 시간 15~20% 단축), G1 처리량 개선(JEP 522), sub-ms pause의 ZGC와 automatic heap sizing, JIT 자동 벡터화가 소개됐습니다. "Java는 메모리를 낭비한다"는 통념도 반박했습니다. moving GC가 RAM을 써서 CPU 비용을 줄이는 의도된 트레이드오프라는 설명입니다 ([#38](talks/38-4kEh8hxAP4U.html), [#51](talks/51-MIxIFnaEPwc.html), [#27](talks/27-Of0fvtIRwzY.html), [#14](talks/14-h45cGYc6xP8.html), [#17](talks/17-xr73mR7ii9M.html)). Leyden이 training run 데이터로 무엇을 미리 해 두는지는 [#65](talks/65-bm-x0COi5nc.html)에, Vector API의 현재와 그 너머의 하드웨어 intrinsic API 구상은 [#64](talks/64-2BGyeeRmUyE.html)에 자세합니다.

**5. 운영·현대화: 상시 진단과 점진적 업그레이드.**
JFR을 항상 켜 두고, jcmd로 core 파일까지 사후 분석하고(JEP 528), AI 에이전트에 진단 데이터를 넘기는 흐름이 소개됐습니다. LinkedIn, SIXT, Netflix의 사례는 하나로 모였습니다. JDK 업그레이드를 일회성 이벤트가 아닌 자동화된 일상 업무로 만들라는 것입니다 ([#20](talks/20-vu0XEBplqpg.html), [#42](talks/42-mng0DTspxpQ.html), [#05](talks/05-Sw5-c8-lmy0.html), [#19](talks/19-_49LxL6QqlI.html), [#55](talks/55-VPLA472hkcs.html)).

**처음 보신다면** 개막 키노트 [#62](talks/62-3fLCOqpIfI0.html), Java 26 정리 [#39](talks/39-86eK0Or2eIE.html), Netflix 사례 [#50](talks/50-ucJTPda_zx0.html), 아키텍트 Q&A [#47](talks/47-DrF4dCC0daE.html) 순으로 보시길 권합니다.
