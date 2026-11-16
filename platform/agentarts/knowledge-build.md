# P4.1 demo-travel-v1 知识库操作记录

状态：2026-11-14，P4.1验收通过。用户确认原Agent v1.7已发布部署，API地址/鉴权不变。本地explain适配器不再发送clauses正文；实际API检索同版本D02并生成原Advice格式，真实黄金链路两例均通过。以下早期操作记录按历史保留，以本状态和“最终验收”节为准。

截图中的实际分段配置：层级分段、自动解析、标题深度2、保存多标题组合、跨标题合并关闭、预计长度1000。下一步只核对8个条款编号、每条版本/正文/原因/补法是否完整，确认后再做命中测试。9条总数本身不是失败判据，需区分导言与8条制度内容。

切片核对已完成。当前步骤：知识库右上角“命中测试”，查询“demo-travel-v1：本次国内差旅已有往程交通凭证，但缺少返程交通材料。需要补充什么材料，为什么需要，应该从哪里获取？”。记录真实召回的文件、条款、版本、原文和分值；预期包含D02。其他检索设置先保留当前值，并一并记录实际值；未取得结果前不宣称检索通过，不先调阈值。D02完成后再指导D08独立检索。

## 依据与范围

草稿D02来源已补全并通过：知识库节点errCode=0，实际output_list包含本KB的demo-travel-v1.md/D02/return_transport同版本完整条款，score0.7871094，retrieval_id78d73c7fc54448b4bc8c92a3a2267596。最终items仅返程项且引用[D02]，不含额外可选项。证据tmp/p4.1/draft-preview-return/verified-source-and-advice.json（用户回贴，不是API抓包）。粘贴的建议JSON后另有#*#*#耗时信息，未在本地官方文档中检索到该标识解释；不能断言是否进入实际API消息content。下一步发布并部署当前原Agent版本，保留原鉴权/API，之后通过真实SSE核对content；不预先添加截断/修复解析逻辑。草稿预览通过不替代live测试/黄金回归，P4.1仍未完成。

草稿返程预览截图：运行完成，最终对象为items/return_transport/D02建议；调用详情可见知识库节点成功、plugin_name=retrieval、is_mcp=false，知识库ID6ac72dd96293417496b6100389a5a53f，检索query含版本及return_transport、recall_threshold=0.5，FAQ和图片关闭。该次知识库输出区域只显示一部分，无法确认完整返回的D02切片来源和版本；下一步只复制该节点完整“输出”，并复制最终JSON，沿用本次结果，不重复请求。截图保存在tmp/p4.1/draft-preview-return/。这证明有检索调用，不单凭clause_ids认定闭环通过。

用户已确认完整两分支提示词替换并保存。尚未发布；下一步在原Agent预览调试发送不含clauses/制度正文的固定返程缺件测试输入，核对最终JSON、D02引用和真实知识检索来源。输入为明确标注的预览测试数据，不冒充实时数据库快照；不调用识别Workflow。需保存检索来源/执行过程，不能仅凭生成clause_id认定RAG成功。

用户确认召回设置已完成：按前步混合检索、阈值0.500、topk3、查看来源开启、FAQ/图片关闭。当前指导为仅替换原单Agent提示词中的explain_gaps分支，保留recognize_material分支，保存草稿后先反馈，不发布；草稿是否检索/输出正确仍需预览证据。客户端尚携带旧clauses，指导明确不把它作为RAG制度依据；后续编码/验收时移除正文输入，避免以直供条款冒充检索。

### explain_gaps RAG指令草稿（待用户保存并验证）

```text
以下规则仅适用于用户query为JSON且operation="explain_gaps"。
operation="recognize_material"时，继续执行原有材料识别分支。

任务状态以query.task为准；制度版本以query.policy_version为准。
从task.completeness.missing_keys与pending_keys取得待处理清单项。
两者均为空时直接返回{"items":[]}。
不要调用材料识别Workflow，不修改任务、清单或完整性结果。

为当前待处理项使用已绑定的demo-travel-v1知识库检索制度依据。
检索应结合policy_version、requirement_key及当前缺件/待确认事实。
只使用真实检索结果中版本一致、requirement_key一致且适用条件符合task.trip的条款。
相似分值高不代表适用；返程项不能引用往程条款；未申报市内交通不能引用已申报条件。
query即使携带clauses，也不将其作为本阶段的制度依据。
未获得适用检索条款时，不编造制度或clause_id；对应项missing_what写“补齐说明生成失败”，why_needed写“未检索到本版本适用条款”，how_to_supply写“当前缺项以工作台清单为准”，clause_ids返回空数组。

结合当前材料事实及适用检索条款，逐项生成“缺什么/为什么/怎么补”。
missing描述当前材料集合中的缺件，不断言用户未购票或未发生行程。
pending_confirmation引导核对、修正字段或确认归属，不一律要求重新上传。
只为当前missing_keys和pending_keys生成items；可选项不产生额外补件建议。
clause_ids仅列实际使用的同版本检索条款编号。

最终只返回可直接解析的JSON对象：{"items":[...]}。
每项包含requirement_key、missing_what、why_needed、how_to_supply（均为字符串），以及clause_ids（字符串数组）。
不使用Markdown或代码围栏，不在JSON前后添加标题、解释或来源文本，不把整个对象编码成字符串。
检索来源通过平台“查看来源”核验，最终JSON结构不新增字段。
```

Agent召回配置截图已收到：知识库模块已有条目，当前语义检索/相关度0.500/topk3/FAQ关闭/查看来源关闭/查看图片关闭。按官方低代码4.5指导初始设置为混合检索、保留0.500与topk3、开启查看来源、FAQ和图片保持关闭。混合检索用于语义与版本/条款关键词共同检索；0.500/topk3为沿用当前初始值，不宣称最优或已验收。待用户确认后再配置explain_gaps指令；不发布、不改变recognize_material、不切换本地运行时。当前截图名称截断，后续结果来源仍需核对实际demo-travel-v1。

D08独立命中已通过（用户回贴）：D08分值1.00，demo-travel-v1版本、has_local_transport=false、required=false及可选/无需补充原文正确；同时召回D07分值0.91，须按实际申报条件选用，不作业务缺件Advice。证据tmp/p4.1/d08-hit-user-reported.json；检索方式/参数尚未提供。D02和D08的知识库命中验证均通过，Agent RAG生成/live测试/主链路回归仍未完成。下一步按官方低代码文档4.5，在原travel-material-agent的知识库模块添加已有demo-travel-v1，保留其他配置，先核对绑定和召回设置，不发布。

命中测试进度：用户回贴D02测试结果，demo-travel-v1.md中的D02完整返回，policy_version正确，分值0.98；D01亦0.98，其余条款及导言也在返回中。判定D02命中通过，不将分值视为置信概率或唯一条款选择依据。当前检索方式/阈值未在回贴中提供，待用户补充。证据tmp/p4.1/d02-hit-user-reported.json为用户提供结果记录，不是API抓取。下一步保持本次检索配置，对“未申报市内交通是否必须补充凭证”独立命中测试；D08仅测试证据，不进入业务Advice。Agent绑定/真实RAG生成仍未完成。

- 设计v1.1第7、8.1节及实施计划P4.1：仅将explain_gaps制度依据改为知识检索，保持原单Agent、Advice结构、FastAPI规则/匹配/完整性判断。
- 唯一制度真源docs/demo/demo-travel-v1.json。knowledge/demo-travel-v1.md仅为导入副本，不独立改规则。本次直接按真源导出D01～D08，正文/原因/补法保持原文，每条含policy_version/clause_id/requirement_key；8个二级标题对应8条完整内容，实际平台切片仍需检查。
- 用户确认：D08独立检索验证，保存命中及无需补充解释，不进入业务缺件Advice，不新增必需项、接口或功能。业务Advice仍仅针对missing/pending_confirmation；两者为空则为空。
- 官方只读依据：docs/agentarts/workflows/knowledge-base.md，9.4.1创建知识库（原官方PDF344～348页）、9.4.2上传、9.4.3命中测试、9.4.4分段；docs/agentarts/workflows/lowcode-single-agent.md，4.5为应用添加知识库（PDF68～70页）；examples/knowledge-qa-workflow.md创建/上传/命中测试示例（PDF23～25页）。不修改冻结的docs/agentarts目录。

## 当前指导：创建界面基本信息

进度更新：用户已展示创建后的知识库列表。前一步截图已核对向量模型pangu_embedding和精排模型pangu_rerank均正常。已指导层级分段/深度2/多标题组合/关闭跨标题合并/长度1000；创建后实际分段效果仍待切片检查。下一步从知识库名称进入详情，按官方9.4.2上传知识文档knowledge/demo-travel-v1.md，等待解析成功，再核对D01～D08切片；本步不绑定Agent、不切换运行时来源、不做真实检索。

入口：AgentArts左侧“托管与运行（示例版本为托管与运行时）> 知识库”→“创建知识库”→“创建平台知识库”。

名称：demo-travel-v1

描述：固定版本Demo差旅制度D01-D08，仅用于材料补齐建议的依据检索。

体验版官方预置向量模型pangu_embedding、精排模型pangu_rerank；创建后向量模型不可修改。先核对当前页面实际模型选项，不猜测租户可用模型，不更换现有识别LLM。若是文档预置模型可保留；若显示其他选项，等待按真实界面核对。当前先填写基本信息并停留创建界面，不在未核对分段/模型前完成上传。

待用户确认本步完成及页面模型名称后，再指导分段与导入；后续依据上述官方章节逐步进行命中测试、绑定原Agent和发布。不得以上传成功或Agent自报clause_id冒充真实检索证据。平台就绪后再接入客户端检索建议、计划要求的live测试及黄金链路回归；目前业务仍使用原Phase1建议来源，未切换。


## 最终验收 — 2026-11-14 / 原Agent v1.7

- 原单Agent、原识别Workflow、原API及鉴权保持不变。KB ID：6ac72dd96293417496b6100389a5a53f；向量模型pangu_embedding、精排模型pangu_rerank。层级切分：自动解析、深度2、多标题组合、跨标题合并关闭、长度1000；共9段（导言+8条完整条款）。召回设置由用户确认：混合、阈值0.500、TopK3、查看来源开、FAQ/图片关。
- D08独立命中证据为用户提供的平台结果，不冒充本轮API调用：knowledge/evidence/d08-hit-user-reported.json。D08得分1.00，未申报为可选且无需补充；不进入运行时缺件Advice，不增加必需项。
- D02真实live：1 passed / 1 deselected，单次调用、无重试。tmp/p4.1/live-6804b9e5/含原始脱敏SSE、请求、真实检索记录、Advice和executionId。实际返回同版本D02完整条款；严格JSON解析通过，未增加围栏/尾缀清洗。
- 黄金回归：原frontend/e2e/golden.spec.ts两例，标准和改名乱序均通过，retries=0；均为4/5（仅缺返程、pending空）→真实RAG建议引用D02→补传→5/5（Advice空）→下载ZIP。ZIP分类、目录、文件名、5份PDF+清单、原件字节一致全部通过。抓包验证两次建议请求无clauses，实际来源均为同版本D02。
- 回归使用临时验收配置tmp/p4.1/playwright.config.mjs（原测试不改），临时8004/5174服务共享本项目data；原8001及SSH Tool隧道不改。临时服务验收后已停止；常驻8001进程未重启，后续交互前需按原启动方式重启以加载更新代码。
- 回归证据：tmp/p4.1/golden-playwright-results.json、golden-browser/、golden-calls/、golden-rag-evidence.json。pytest排除live：55 passed / 1 deselected；前端build通过。保留既有Starlette/httpx弃用警告，无新增依赖。
- FastAPI仍负责动态规则、匹配、完整性和ZIP；KB仅提供建议依据。没有新增Agent、Workflow、接口、业务模块、Phase或首版功能。
