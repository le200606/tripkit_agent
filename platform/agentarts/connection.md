# P0.2 真实连接记录

日期：2026-11-09。状态：P0.2 已完成；未进入 Phase 1。

## 已验证链路

后端 app/agentarts.py → 已部署 travel-material-agent → recognize_material_workflow → read_pdf_pages → 真实 G01 文本 PDF → 模型识别 → RecognitionResult → 后端解析。

- 更新插件、Workflow 和 Agent 的版本引用后，真实调用成功。
- 已保存事件流的会话：p02-79bdb32339dc46d5ab844f7ba44f0b76。
- executionId：e7d340d3-5260-4337-816a-0ccbe77c085c。
- HTTP 200，Content-Type 为 text/event-stream；事件流包含 Workflow 的 plugin_start、成功的 plugin_end（workflow_state=end）和 summary_response，无 error 事件。
- 随后通过 app.agentarts.recognize('p0-demo-trip', 'g01') 再次真实调用，退出码 0；类型、四个字段和五个顶层输出字段均核对通过。
- 结果：rail_ticket；张明；2026-11-10；广州南；北京西；ambiguities=[]。

## 实际调用契约

### 后端 → AgentArts

- POST：控制台给出的 /runtimes/{runtime_name}/invocations 完整调用地址，保存在 .env 的 AGENTARTS_API_URL。
- Header：Authorization: Bearer <AGENTARTS_API_KEY>、Content-Type: application/json、x-hw-agentarts-session-id。
- Body：query 为 JSON 字符串，包含 operation=recognize_material、task_id=p0-demo-trip、document_id=g01。
- 响应：SSE。RecognitionResult 位于 summary_response 事件的 content，值为 JSON 文本，后端通过 json.loads 解析。
- plugin_end.content.answer 同时返回 Workflow 的 JSON 文本，workflow_state=end。

### AgentArts → 后端 Tool

- POST https://circle-vendors-tim-acquisitions.trycloudflare.com/internal/tools/pdf-pages。
- Header：Content-Type: application/json；X-Service-Key 使用 .env 的 AGENTARTS_TOOL_SERVICE_KEY。
- Body：task_id=p0-demo-trip、document_id=g01。
- 返回 page_count 及 pages（每页 page、text）；正文来自真实 PDF，不使用标准答案代替。
- 本机服务：http://127.0.0.1:8001。临时 HTTPS 地址仅在服务和隧道运行期间有效。

## 配置和证据

四项真实配置保存在本地 .env：AGENTARTS_API_URL、AGENTARTS_API_KEY、AGENTARTS_TOOL_BASE_URL、AGENTARTS_TOOL_SERVICE_KEY。凭证不写入本记录。

- tmp/p0-probe/agent-response.txt：成功的真实 SSE 响应。
- tmp/p0-probe/agent-call-metadata.json：上述会话元数据。
- tmp/p0-probe/recognition-result.json：后端最小客户端再次真实调用并核对后的结果。
- app/agentarts.py：当前实测 SSE 协议的最小调用与解析。
- app/tools.py：P0.2 最小真实 PDF 读取接口。

## 已解决的联调问题

此前部署调用遇到模型访问权限错误和插件 URL 非法。模型开通、工具地址替换，以及 Workflow/Agent 逐层更新版本引用后，真实调用已成功。旧 costa-responsible-chess-aberdeen 临时地址已失效。

本轮未新增测试文件、业务接口、Phase 或首版功能；未实施队列、重试、复杂权限等增强。按用户要求以完整真实调用验证 P0.2。

## P1.1 四类材料联调（后续执行记录）

P0.2的G01成功不等于四类材料已全部验证。P1.1已使用真实任务和上传文件进行完整调用：

- 任务9dce987c1e0a4b67a334c25e336c6273，四份文件上传202，逐份调用现有部署Agent/Workflow/真实PDF工具。
- G01高铁票成功；住宿发票、会议通知、住宿明细失败，因此真实结果为1/5，不是黄金预期4/5。
- 复现住宿发票的SSE保存于tmp/p1-live/invoice-sse.txt。plugin_end.content.errCode=2，原因为[103015] Invalid json schema，fields.passenger_name Expected string, got NoneType。
- 该约束来自已部署Workflow的LLM结构化输出；本地recognition-schema.json已允许按材料类型提取字段并用null表示未读字段。需要将平台配置与现有契约对齐，而非新增Schema或用空字符串绕过。
- 同一Agent的explain_gaps真实调用成功，生成了当前缺项的D02/D03/D05/D06补件说明，结果保存在tmp/p1-live/four-documents.json。
- 后端现在将已观察到的plugin_end失败原样报告为平台错误，不再误报为普通JSON解析错误；无自动修复或重试链。

需要的平台配置动作：检查recognize_material_workflow中LLM节点的fields结构化输出，去掉四个高铁字段对所有材料的必填字符串约束，按已存在recognition-schema.json允许各类型实际字段及null；随后发布Workflow并更新单Agent引用的Workflow版本，再重新发布Agent。现有调用地址、服务端密钥和隧道可继续沿用。

以上为首次联调的历史记录；后续P1.1验收结果见下节，不将mock匹配测试当作真实4/5成功。

## P1.1 平台schema修正后的验收

用户已对齐并重新发布Workflow/Agent。原G02/G03/G04分别真实复验通过；新完整任务bd09df7026ee46838d0b522f594fee43的四份材料均识别和匹配成功，4/5、仅返程missing、pending为空，真实D02补齐建议可见。证据与中间一次Tool404的未完全归因记录见docs/demo/p1.1-verification.md；成功批次四次Workflow参数均与真实请求一致。

本轮没有修改客户端、匹配逻辑、Schema或黄金答案，没有增加兜底或自动重试。P1.1完成，按用户要求停止；P1.2未开始。
