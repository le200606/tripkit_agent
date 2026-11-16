# P6 扩展材料逐例结果

日期：2026-11-14。12份独立合成文本PDF，标准答案在真实调用前固定于`labels.json`；不修改黄金JSON、制度或已有fixture。样例均为广州↔北京、单人国内差旅，使用两种以上排版及自然语言日期表达。每份只进行一次真实识别，无重试、输出修复或人工覆盖。

`test_evaluation.py` 的12项是正文及标准答案匹配契约检查，不代表真实模型识别。以下表格才是真实AgentArts调用结果，原始请求/SSE/RecognitionResult见`tmp/p6/evaluation/`。模型仅收到operation/task_id/document_id；没有收到本评估标准答案。E03/E04匹配时使用黄金G04字段作为明确标注的住宿上下文，不把该支持材料说成此次真实识别结果。所有样例的完整性仅检查目标清单项，不声称单份材料已完成整趟差旅。

| 样例 | 预期类型 | 实际类型 | 匹配关键字段 | 预期→实际清单状态 | 待确认判断 | 结论 | executionId |
|---|---|---|---|---|---|---|---|
| E01 | rail_ticket | rail_ticket | 正确 | satisfied → satisfied | 正确 | 通过 | 6c5c695f-c152-4e10-bad3-9265755a964b |
| E02 | rail_ticket | rail_ticket | 差异：origin_station,destination_station | satisfied → missing | 正确 | 未通过 | 598a4df1-5aaa-4ecc-8401-dba63b2e5334 |
| E03 | lodging_invoice | lodging_invoice | 正确 | satisfied → satisfied | 正确 | 通过 | f38f62e9-1cc8-451b-953d-9401393c4379 |
| E04 | lodging_invoice | lodging_invoice | 正确 | pending_confirmation → pending_confirmation | 正确 | 通过 | 3e2273de-a403-4d5e-87eb-4efc300bd995 |
| E05 | lodging_detail | lodging_detail | 正确 | satisfied → satisfied | 正确 | 通过 | 3a8bcaf8-243f-4718-9134-acff8d856874 |
| E06 | conference_notice | conference_notice | 正确 | satisfied → satisfied | 正确 | 通过 | fdcfed71-a4c0-4fa1-8203-96f915361909 |
| E07 | training_notice | training_notice | 正确 | satisfied → satisfied | 正确 | 通过 | 11a699db-361b-4850-b808-6ee2d9791a3f |
| E08 | flight_document | flight_document | 正确 | satisfied → satisfied | 正确 | 通过 | d086703c-c05b-477d-b55b-86af82bac7df |
| E09 | flight_document | flight_document | 正确 | satisfied → satisfied | 正确 | 通过 | 69c0045e-ddfd-46c3-8d3e-1682952f2197 |
| E10 | local_transport_invoice | local_transport_invoice | 正确 | satisfied → satisfied | 正确 | 通过 | b4c92cbe-e3e1-4db0-abaf-98d9476507e9 |
| E11 | local_transport_invoice | local_transport_invoice | 正确 | pending_confirmation → pending_confirmation | 正确 | 通过 | 8ae26fac-f274-445f-955e-cf0c9aeeb843 |
| E12 | local_transport_invoice | local_transport_invoice | 正确 | missing → missing | 正确 | 通过 | 7b6c93c7-01de-4888-9246-66f06145b027 |

逐例符合标准答案11/12；这是小规模合成扩展集的实测计数，不是广泛泛化准确率。pending样例E04（商户与明细不完全一致）、E11（商户缺失）正确进入待确认；E12有效日期在差旅外，正确不产生候选，目标清单项仍missing。E03缺少发票号码/金额不影响满足。

## 问题 E02：铁路车站名称后缀

- 正文写“北京西站/广州南站”，预设规范字段为“北京西/广州南”；真实输出保留“站”后缀。类型、姓名、日期正确；origin_station、destination_station与预设字面值不一致，返程匹配为missing而非satisfied。
- executionId：598a4df1-5aaa-4ecc-8401-dba63b2e5334。请求/响应/原始结果：`tmp/p6/evaluation/E02.*`；未修改标签、未重试。
- 当前`app/matching.py`只包含已确认的广州南/北京西别名。此处记录为观察到的名称归一覆盖限制；不宣称模型完全识别失败，也不把“语义可理解”计为原标准通过。
- 本轮不扩展车站映射或修改平台提示词。现有内容修正入口可以把车站字段改为已支持名称；本次逐例得分仍按未修正原输出记录。若后续选择增强，先以本次原始字段写失败复现，再做最小别名覆盖，保留原始识别证据。
