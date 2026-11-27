# Task 0 基线对齐记录

> 本文件按任务保留历史现场；当前 Task 7 状态以末尾“2026-11-26 Task 7 实测收尾”优先，早期“未执行/待预览”只描述当时状态。

日期：2026-11-24。状态：仅Task 0完成；未进入Task 1，未实现route_check，未增加地图/HTTP工具，未执行git commit。

## 现场与三方差异

三方HEAD均为 `678dacb2806d5e7f96b400a2cb5198870b2a9ad2`，不得据此认定工作内容相同。原git status、HEAD、未提交清单、来源diff、逐文件哈希及D目录修改前快照见 `tmp/task0-baseline/`。所有命令cwd均为D:/python_project/agentarts，Python使用D目录.venv-demo/Scripts/python.exe。

| 工作树 | matching.py SHA256 | 基线结果 |
|---|---|---|
| D | `f35297ca505cd87bb9eab466111b6acd0a85851ea4ef7cf355d9f885379bd673` | 指定两文件30 passed，exit 0；三文件31 passed/1 failed，exit 1 |
| 44b8 | `db00fccf2fedc29572a07ad3e3f7a6afa2accb598cb03c2ac9356dff52276d6d` | 36 passed，exit 0 |
| 7c26 | `db00fccf2fedc29572a07ad3e3f7a6afa2accb598cb03c2ac9356dff52276d6d` | 36 passed，exit 0 |

来源两树matching.py相同，但与D目录不同；来源tasks调用evaluate_materials并附mismatch_hints，前端有提示展示；D目录已有same_city、城市级联、独立住宿发票匹配和可选明细/UI优化，未覆盖。完整核心及相关tests三方diff为D-vs-44b8.diff、D-vs-7c26.diff。

两个来源都没有tests/test_policy_v12.py，故运行各自test_dynamic_scenarios.py及test_matching.py作为对应基线，未伪造不存在文件的执行结果。来源测试通过D解释器-B、PYTHONDONTWRITEBYTECODE=1、pytest -p no:cacheprovider，--basetemp指向D目录，先设置sys.path指向来源；源码仅只读。完整实际参数在44b8-baseline.command.json及7c26-baseline.command.json。已再次核对来源全部已记录核心/测试文件哈希无变化。

## RED -> GREEN 命令和原始输出

原有测试未删除。tests/test_matching.py追加6项隔离测试：方向提示、正确返程不误报（含失败文档提示为空）、未知车站/机场不误报、姓名日期提示去重、交通方式限定、通知城市后缀/活动名称提示保留。

### RED：exit 1

```text
.venv-demo/Scripts/python.exe -m pytest tests/test_matching.py -q -k "direction_mismatch_hint or correct_return_has_no_outbound_warning or task0" --tb=short
```

```text
FFFFFF                                                                   [100%]
================================== FAILURES ===================================
________________________ test_direction_mismatch_hint _________________________
tests\test_matching.py:38: in test_direction_mismatch_hint
    from app.matching import evaluate_materials
E   ImportError: cannot import name 'evaluate_materials' from 'app.matching' (D:\python_project\agentarts\app\matching.py)
_________________ test_correct_return_has_no_outbound_warning _________________
tests\test_matching.py:59: in test_correct_return_has_no_outbound_warning
    assert all(d['mismatch_hints'] == [] for d in task['documents'])
tests\test_matching.py:59: in <genexpr>
    assert all(d['mismatch_hints'] == [] for d in task['documents'])
E   KeyError: 'mismatch_hints'
___________ test_task0_unknown_places_do_not_report_wrong_direction ___________
tests\test_matching.py:63: in test_task0_unknown_places_do_not_report_wrong_direction
    from app.matching import evaluate_materials
E   ImportError: cannot import name 'evaluate_materials' from 'app.matching' (D:\python_project\agentarts\app\matching.py)
__________ test_task0_name_and_date_hints_are_kept_and_deduplicated ___________
tests\test_matching.py:74: in test_task0_name_and_date_hints_are_kept_and_deduplicated
    from app.matching import evaluate_materials
E   ImportError: cannot import name 'evaluate_materials' from 'app.matching' (D:\python_project\agentarts\app\matching.py)
_______ test_task0_only_compare_directions_with_matching_transport_mode _______
tests\test_matching.py:84: in test_task0_only_compare_directions_with_matching_transport_mode
    from app.matching import evaluate_materials
E   ImportError: cannot import name 'evaluate_materials' from 'app.matching' (D:\python_project\agentarts\app\matching.py)
___________ test_task0_notice_city_suffix_and_title_warning_survive ___________
tests\test_matching.py:103: in test_task0_notice_city_suffix_and_title_warning_survive
    assert any('活动名称' in h for h in view['documents'][0]['mismatch_hints'])
E   KeyError: 'mismatch_hints'
=========================== short test summary info ===========================
FAILED tests/test_matching.py::test_direction_mismatch_hint - ImportError: ca...
FAILED tests/test_matching.py::test_correct_return_has_no_outbound_warning - ...
FAILED tests/test_matching.py::test_task0_unknown_places_do_not_report_wrong_direction
FAILED tests/test_matching.py::test_task0_name_and_date_hints_are_kept_and_deduplicated
FAILED tests/test_matching.py::test_task0_only_compare_directions_with_matching_transport_mode
FAILED tests/test_matching.py::test_task0_notice_city_suffix_and_title_warning_survive
6 failed, 2 deselected in 1.13s
```

### GREEN-new：exit 0

```text
D:\python_project\agentarts\.venv-demo\Scripts\python.exe -m pytest tests/test_matching.py -q -k "direction_mismatch_hint or correct_return_has_no_outbound_warning or task0" --tb=short
```

```text
......                                                                   [100%]
6 passed, 2 deselected in 1.52s
```

### D-baseline：exit 0

```text
D:\python_project\agentarts\.venv-demo\Scripts\python.exe -m pytest tests/test_policy_v12.py tests/test_dynamic_scenarios.py -q
```

```text
30 passed, 1 warning in 3.54s
```
完整实际输出：tmp/task0-baseline/D-baseline.log

### D-after-baseline：exit 0

```text
D:\python_project\agentarts\.venv-demo\Scripts\python.exe -m pytest tests/test_policy_v12.py tests/test_dynamic_scenarios.py -q
```

```text
30 passed, 1 warning in 4.96s
```
完整实际输出：tmp/task0-baseline/D-after-baseline.log

### D-before-target：exit 1

```text
D:\python_project\agentarts\.venv-demo\Scripts\python.exe -m pytest tests/test_policy_v12.py tests/test_dynamic_scenarios.py tests/test_matching.py -q --tb=short
```

```text
FAILED tests/test_matching.py::test_golden_hotel_association_uses_detail_not_invoice_number_or_amount
1 failed, 31 passed, 1 warning in 4.01s
```
完整实际输出：tmp/task0-baseline/D-before-target.log

### D-after-target：exit 1

```text
D:\python_project\agentarts\.venv-demo\Scripts\python.exe -m pytest tests/test_policy_v12.py tests/test_dynamic_scenarios.py tests/test_matching.py -q --tb=short
```

```text
FAILED tests/test_matching.py::test_golden_hotel_association_uses_detail_not_invoice_number_or_amount
1 failed, 37 passed, 1 warning in 5.79s
```
完整实际输出：tmp/task0-baseline/D-after-target.log

### frontend-build：exit 0

```text
npm.cmd --prefix frontend run build
```

```text
> travel-material-workbench@0.1.0 build
> tsc --noEmit && vite build

vite v6.4.6 building for production...
transforming...
✓ 34 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.34 kB │ gzip:  0.28 kB
dist/assets/index-B7apmfKZ.css   15.34 kB │ gzip:  4.00 kB
dist/assets/index-5CR0gBnr.js   267.23 kB │ gzip: 82.50 kB
✓ built in 981ms
```

### frontend-e2e：exit 0

```text
npm.cmd --prefix frontend run test:e2e -- --config playwright.ui.config.ts
```

```text
  16 passed (17.1s)
```
完整实际输出：tmp/task0-baseline/frontend-e2e.log

## 既有失败与无新增回归证据

完整离线套件执行 `.venv-demo\Scripts\python.exe -m pytest tests -m "not live" -q --tb=line`：前183 passed/30 failed/1 deselected，后189 passed/30 failed/1 deselected，exit均为1。失败节点逐项比较完全相同，新增失败集合为空；不是将全套测试宣称为绿。详情见failure-comparison.json及D-before-offline.log/D-after-offline.log。

指定三文件命令中保留的既有失败为test_golden_hotel_association_uses_detail_not_invoice_number_or_amount：旧v1酒店依赖明细/五项规则与当前v1.2不符，本任务不改期望。其他旧失败涉及五项分母、旧酒店/通知匹配预期或旧字段夹具；全部精确节点如下，不统一声称每一项都只有同一原因：

```text
tests/evaluation/test_evaluation.py::test_evaluation_label_and_text_asset[E03]
tests/evaluation/test_evaluation.py::test_evaluation_label_and_text_asset[E05]
tests/qa/api/test_api_contract.py::test_create_task_returns_the_documented_view_shape
tests/qa/api/test_api_contract.py::test_package_download_sets_zip_headers_and_a_filename
tests/qa/unit/test_matching_edges.py::test_assignment_confirmation_rescues_an_invoice_whose_merchant_differs_from_the_detail
tests/qa/unit/test_matching_edges.py::test_completeness_is_packagable_only_when_nothing_is_missing_or_pending
tests/qa/unit/test_matching_edges.py::test_completeness_separates_missing_from_pending
tests/qa/unit/test_matching_edges.py::test_conference_notice_for_other_activity_is_pending
tests/qa/unit/test_matching_edges.py::test_lodging_detail_covering_exact_trip_dates_is_satisfied
tests/qa/unit/test_matching_edges.py::test_lodging_detail_for_another_guest_is_pending
tests/qa/unit/test_matching_edges.py::test_lodging_detail_in_another_city_is_pending
tests/qa/unit/test_matching_edges.py::test_lodging_detail_shorter_than_the_trip_is_still_satisfied_by_containment
tests/qa/unit/test_matching_edges.py::test_lodging_detail_starting_before_the_trip_leaves_detail_and_invoice_pending
tests/qa/unit/test_matching_edges.py::test_lodging_detail_with_zero_night_stay_is_not_satisfied
tests/qa/unit/test_matching_edges.py::test_lodging_invoice_is_satisfied_only_when_merchant_matches_valid_detail
tests/qa/unit/test_matching_edges.py::test_optional_requirement_is_not_counted_in_required_total
tests/qa/unit/test_packaging_and_policy.py::test_conference_with_lodging_builds_the_five_golden_requirements
tests/test_confirmation.py::test_ambiguous_hotel_is_pending
tests/test_confirmation.py::test_nonblocking_warning_does_not_prevent_package
tests/test_confirmation.py::test_user_confirmation_resolves_assignment
tests/test_golden_flow.py::test_append_return_completes_golden_task
tests/test_golden_flow.py::test_create_golden_task_has_five_required_items
tests/test_golden_flow.py::test_golden_four_documents_missing_return
tests/test_matching.py::test_golden_hotel_association_uses_detail_not_invoice_number_or_amount
tests/test_packages.py::test_golden_zip_contains_expected_paths
tests/test_packages.py::test_package_write_failure_returns_error_and_releases_busy
tests/test_trip_changes.py::test_edit_rematches_without_reextracting[changes0]
tests/test_trip_changes.py::test_edit_rematches_without_reextracting[changes1]
tests/test_trip_changes.py::test_trip_edit_preserves_facts_and_clears_assignments
tests/新建文件夹/test_invoice_assets.py::test_labelled_fields_meet_the_matching_contract[H01]
```

## 本轮必要文件与兼容决定

- app/matching.py：新增evaluate_materials，按文档聚合/去重方向、姓名、日期、城市等提示，保留原字典、same_city及非交通判断。未知站按来源v1.2作pending候选，不误报方向。
- app/tasks.py：生产调用evaluate_materials，为每个文档附mismatch_hints（失败文档为空列表）。
- frontend/src/types.ts：新增MaterialDocument.mismatch_hints。
- frontend/src/TaskWorkspace.tsx：原文件卡片增加提示展示，保留原UI/城市选择/底部操作。
- tests/test_matching.py：仅追加上述6项测试，不删除旧断言。
- frontend/e2e-ui/workspace-visual.spec.ts：追加提示展示测试。
- platform/agentarts/transport-route-check.md：本记录。

Ruling：保留match_materials为单行evaluate_materials(...)[0]兼容包装，生产调用统一evaluate_materials。原因是多个旧单元测试仍取list接口，批量改写这些测试会扩大Task 0范围；包装不重复业务实现，不构成两套匹配。后续评估新测试使用evaluate_materials。

## 后续维护名单与边界

继续维护tests/test_policy_v12.py、tests/test_dynamic_scenarios.py、本轮6项新增测试和test_saved_e02_station_suffix_matches_return；test_matching.py旧酒店断言暂列既有失败。与新工具有关的测试仅在后续Task单独授权后添加。本轮UI套件16 passed包含原城市级联、表单、状态、详情/窄屏及新增提示测试；部分界面用固定API响应，不冒充真实Agent调用。

本轮核心差异仅相对tmp/task0-baseline/before/D生成Task0-only.diff，避免把此前未提交UI/业务改动计为本轮覆盖。HEAD未变，git diff --check exit 0。来源只读；原城市级联文件、TaskForm、styles、policy和packaging本轮均未修改。

本轮检查保留：same_city后缀兼容；住宿发票自身字段独立匹配；明细可选且按原打包逻辑处理；原前端城市级联及布局；交通继续使用CITY_ALIASES/AIRPORT_CITIES。未新增route_check字段/函数/接口、地图查询、缓存或工具切换，未进入Task 1。

鲜上下文只读复核：无阻断项、无范围外实现；完整离线失败集合相同，兼容包装有明确依据。

# Task 2 固定POI口径

官方依据：https://a.amap.com/lbs/static/code_resource/Amap_poicode.zip ，V1.06_20230208分类表；已读取官方表核对：150200=交通设施服务/火车站/火车站，150104=交通设施服务/机场相关/飞机场。150100机场相关大类不放行。白名单行证据保存在tmp/task2-baseline/official-whitelist.json。
固定GET https://restapi.amap.com/v3/place/text；keywords为票面原文；types按rail/flight为150200/150104；page=1、offset=20、extensions=base、output=JSON；不传city等任务区域限制；返回typecode再次精确过滤。tests/fixtures/route-check全部为人工构造的假响应，不冒充实际查询返回。

## Task 2 实施与验证（2026-11-24）

接口：resolve_endpoint_async(client, transport_type, text)；resolve_route_async(trip, transport_type, origin, destination, previous=None, *, client_factory=None)。client_factory仅用于httpx传输替换，不是供应商框架。生产Key由环境变量或项目.env读取，endpoint从操作级client.params取得Key；Key不进入reason、样本和输出。

名称：NFKC及空白清理；请求keywords仍保留传入票面原文。铁路仅精确相等或唯一末尾站差异，不删除方向字；机场全称精确相等，三字码直接unknown/不查询。cityname优先，只有四直辖市能以pname补空城市，绝不推算adcode。符合名称和类型的候选存在无城市记录时仍为unknown，不能只挑有城市的一条。

并发：同操作一个AsyncClient，两端任务使用一次asyncio.wait(timeout=5.0)；共享deadline负责超时，禁用独立HTTPX阶段计时，避免两套5秒计时竞争。保留已完成端，取消并等待未完成任务，再关闭客户端；超时reason明确包含查询超时。程序错误通过task.result传播，不转换为业务unknown。compare_route仍为零I/O纯函数。

previous仅复用同交通类型、原文规范化一致且state=resolved/城市有效的已存证据，不建立缓存。清空任一端不查询；两端都能复用则按当前trip重新比较；只一端需查则仅查该端；交通类型不同不复用旧结果。

TDD命令（cwd=D:/python_project/agentarts）：
```powershell
.venv-demo\Scripts\python.exe -m pytest tests/test_route_check.py tests/test_route_check_poi.py -q
```
RED：43 failed, 49 passed in 3.28s，exit 1，因新增异步接口尚不存在。最终GREEN：97 passed in 0.99s，exit 0。完整输出及命令在tmp/task2-baseline/RED.log、GREEN.log及对应command.json。

并发测试用Event屏障验证两请求同时进入，再以可控wait立即结束共享预算，断言传入的timeout恰为5.0、完成端保留、未完成端取消及单客户端关闭，不真实等待5秒；另测程序错误传播与清理。包含精确返回类型过滤（并非仅测types参数）、名称、城市兜底、缺Key/空值/三字码零请求、同城重复/跨城歧义、网络/HTTP/JSON响应错误，以及单端复用和清空边界。

真实核对：当前.env未配置AMAP_API_KEY，未执行真实车站/机场POI查询。本轮仅假响应通过，不宣称真实地图验收；未放宽白名单。

本轮仅修改app/route_check.py、本记录，新增tests/test_route_check_poi.py和tests/fixtures/route-check/*.json；未修改matching.py/tasks.py/api.py/前端，未新增缓存、自动重试、地点库或通用多供应商框架，未执行git commit，未进入后续任务。

复核补测：空字符串/空白POI名称先产生2 failed（exit 1），仅补候选名称为空时跳过，再运行完整命令97 passed（exit 0）。未用宽泛except吞掉该错误。复核未发现其他阻断项。


## Task 5：HTTP 工具配置与实例核实（2026-11-25）

已实现单一路由 POST /internal/tools/transport-route-check。仅计算并返回 RouteCheck，不写材料数据库，不修改 Workflow/Agent。

| 平台配置项 | 值 / 绑定来源 |
|---|---|
| 工具名 | check_transport_route |
| 方法/路径 | POST /internal/tools/transport-route-check |
| 公网基址 | 待联调：核实后的现有服务基址；不要使用历史链接代替运行证据 |
| 鉴权 | 在现有鉴权配置位置选择请求头 X-Service-Key，值与后端 AGENTARTS_TOOL_SERVICE_KEY 一致；不要放入模型参数 |
| Content-Type | application/json |
| task_id | 必填字符串，真实任务 ID，开始节点绑定变量 |
| document_id | 必填字符串，同任务文件 ID，开始节点绑定变量 |
| transport_type | 必填 rail 或 flight；由材料类型确定 |
| origin_text / destination_text | 两字段必填，字符串或 null；铁路票面站名 / 飞机票面机场原文 |
| 响应 | RouteCheck；枚举与两端证据见下方契约 |

后端 .env 配置 AMAP_API_KEY；该 Key 只留在后端，不配置到平台工具请求或模型上下文。X-Service-Key 沿用现有服务鉴权，无新增鉴权体系。本文不包含真实密钥。

城市和交通方式由 service.row(task_id) 读取真实任务 input_json；service.document(document_id, task_id) 校验归属。请求模型拒绝额外字段，不接受请求传入城市/交通方式来覆盖任务。任一端 null/空白时复用 Task 2 短路返回完整 unknown，零 HTTP 地图请求。地图网络/响应异常返回 200 + unknown；内部编程错误不转成 unknown。合法请求错/缺鉴权 401，任务不存在/文件跨任务 404，请求格式错误 422。无 AMAP_API_KEY 返回 200 + unknown，不等于地图验收通过。

### 运行现场

只读核查未发现 Python/Uvicorn 后端进程，也未发现 cloudflared/ngrok/frpc/ssh/cpolar 常见隧道进程。历史连接文档记载本地 8001；当前监听列表无 8001。8020 为其他软件 KuGou，不是本项目服务，未占用或更改。未发现可核实的运行中公网隧道/基址，故未创建在线隔离任务或执行公网 pdf-pages/新工具调用。

当前目标 D 目录服务启动目录、实际运行数据目录、隧道目标端口均未能从运行进程确认，标记为待联调，不能将默认目录当成实测。create_app 默认数据目录为项目 data，可由启动参数 data_dir 覆盖。本地 .env 仅检查是否配置：服务鉴权已配置，AMAP_API_KEY 未配置。未读取输出任何密钥值，未重启或破坏现有用户服务。

后续联调顺序保持：确认 D 目录服务及隧道指向 → 新建隔离任务并上传真实 PDF → 公网 pdf-pages 核对同一 ID 正文 → 公网新工具。若 404/错实例立即停止，不调整样本或 POI 白名单。本次仅接口假响应测试通过，公网和真实地图均待联调。

### 该工具 OpenAPI 片段

下列 JSON 是 OpenAPI 3.1 片段，仅含本工具路径及其引用模型；待服务/公网基址核实后，在平台配置基址。本轮未在平台导入或编辑。

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Transport route check",
    "version": "1.0"
  },
  "paths": {
    "/internal/tools/transport-route-check": {
      "post": {
        "summary": "Transport Route Check",
        "operationId": "transport_route_check_internal_tools_transport_route_check_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/TransportRouteCheckRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/RouteCheck"
                }
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          },
          "401": {
            "description": "Invalid service key"
          },
          "404": {
            "description": "Task or document not found / document not in task"
          }
        },
        "security": [
          {
            "ServiceKey": []
          }
        ]
      }
    }
  },
  "components": {
    "securitySchemes": {
      "ServiceKey": {
        "type": "apiKey",
        "in": "header",
        "name": "X-Service-Key"
      }
    },
    "schemas": {
      "EndpointResolution": {
        "properties": {
          "text": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Text"
          },
          "state": {
            "type": "string",
            "enum": [
              "resolved",
              "unknown"
            ],
            "title": "State"
          },
          "city": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "City"
          },
          "poi_id": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Poi Id"
          }
        },
        "additionalProperties": false,
        "type": "object",
        "required": [
          "text",
          "state",
          "city",
          "poi_id"
        ],
        "title": "EndpointResolution"
      },
      "HTTPValidationError": {
        "properties": {
          "detail": {
            "items": {
              "$ref": "#/components/schemas/ValidationError"
            },
            "type": "array",
            "title": "Detail"
          }
        },
        "type": "object",
        "title": "HTTPValidationError"
      },
      "RouteCheck": {
        "properties": {
          "status": {
            "type": "string",
            "enum": [
              "matched",
              "mismatched",
              "unknown"
            ],
            "title": "Status"
          },
          "direction": {
            "anyOf": [
              {
                "type": "string",
                "enum": [
                  "outbound",
                  "return"
                ]
              },
              {
                "type": "null"
              }
            ],
            "title": "Direction"
          },
          "transport_type": {
            "type": "string",
            "enum": [
              "rail",
              "flight"
            ],
            "title": "Transport Type"
          },
          "origin": {
            "$ref": "#/components/schemas/EndpointResolution"
          },
          "destination": {
            "$ref": "#/components/schemas/EndpointResolution"
          },
          "source": {
            "type": "string",
            "title": "Source"
          },
          "reason": {
            "type": "string",
            "title": "Reason"
          }
        },
        "additionalProperties": false,
        "type": "object",
        "required": [
          "status",
          "direction",
          "transport_type",
          "origin",
          "destination",
          "source",
          "reason"
        ],
        "title": "RouteCheck"
      },
      "TransportRouteCheckRequest": {
        "properties": {
          "task_id": {
            "type": "string",
            "minLength": 1,
            "title": "Task Id"
          },
          "document_id": {
            "type": "string",
            "minLength": 1,
            "title": "Document Id"
          },
          "transport_type": {
            "type": "string",
            "enum": [
              "rail",
              "flight"
            ],
            "title": "Transport Type"
          },
          "origin_text": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Origin"
          },
          "destination_text": {
            "anyOf": [
              {
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "title": "Destination"
          }
        },
        "additionalProperties": false,
        "type": "object",
        "required": [
          "task_id",
          "document_id",
          "transport_type",
          "origin_text",
          "destination_text"
        ],
        "title": "TransportRouteCheckRequest"
      },
      "ValidationError": {
        "properties": {
          "loc": {
            "items": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "integer"
                }
              ]
            },
            "type": "array",
            "title": "Location"
          },
          "msg": {
            "type": "string",
            "title": "Message"
          },
          "type": {
            "type": "string",
            "title": "Error Type"
          },
          "input": {
            "title": "Input"
          },
          "ctx": {
            "type": "object",
            "title": "Context"
          }
        },
        "type": "object",
        "required": [
          "loc",
          "msg",
          "type"
        ],
        "title": "ValidationError"
      }
    }
  }
}
```


# Task 7：AgentArts 设计平台逐节点配置与预览操作指南

更新：2026-11-25。**本节是本地核对后的待操作指南，不代表已在租户配置或预览通过。** 本轮不进入控制台、不发布 Workflow/Agent、不变更引用。Task 5 的运行环境记录是历史现场，不代表当前服务已启动；开始平台操作前必须重新核实。以下操作名称仅采用本地官方指南原文；业务变量名和建议节点别名明确属于本项目自定义。

## 依据与已知差异

| 本地依据 | 已核实内容 |
|---|---|
| [插件指南](../../docs/agentarts/workflows/plugins.md)，低代码 PDF 459–495 页，7.3.3–7.3.6 | 创建插件、插件URL、API Key、工具path、请求/响应参数、OpenAPI 3.0 导入、调试和插件发布前提、版本不自动升级 |
| [工具节点](../../docs/agentarts/reference/workflow-tool-nodes.md)，269–283 页 | 插件输入/输出由元信息导入；“引用”选择上游；插件异常处理；HTTP请求节点和插件节点是不同节点 |
| [开始/结束](../../docs/agentarts/reference/workflow-basic-nodes.md)，221–225 页 | 自定义开始参数；结束输入参数、指定回复和输出参数不同；指定回复使用 `{{variable_name}}` |
| [判断/代码](../../docs/agentarts/reference/workflow-logic-nodes.md)，239–249 页 | 判断按 IF/ELSE IF/ELSE 顺序；代码入口 `def main(args: dict) -> dict`；返回 dict 的 key 必须等于输出参数名；Python 3.9 沙箱限制 |
| [大模型节点](../../docs/agentarts/reference/workflow-general-nodes.md)，226–230 页 | 文本输出默认 raw_output；流式开关；提示词只引用已配置输入参数 |
| [变量聚合](../../docs/agentarts/reference/workflow-variable-knowledge-nodes.md)，338–341 页 | 同类型分支变量按“返回每个分组中第一个非空值”收口，默认输出 Group1 |
| [工作流指南](../../docs/agentarts/workflows/lowcode-workflow.md)，113、190–194 页 | 总限制；试运行最长 10 分钟；右上角运行时间打开调试结果，列表/火焰图查看输入输出与耗时 |
| [常见报错](../../docs/agentarts/reference/lowcode-errors.md)；[运行时协议](../../docs/agentarts/reference/runtime-protocols.md) | 仅作错误/协议背景，不从其他运行时协议推导本项目低码 Agent 的 SSE 字段 |
| [现有 Workflow 记录](workflow.md)、[Recognition Schema](recognition-schema.json)、设计 v0.4 第3/4/8/9节、计划 Task 7 | 原资源名称、原五字段、字段映射、空值短路、合并/失败传播和预览门槛 |
| `app/api.py`、`app/schemas.py`、`app/route_check.py`、`app/pdf.py`、`app/agentarts.py` | 已实现路由与模型、地图预算、实际 PDF 限制、当前 SSE 解析和 60 秒 HTTPX 配置 |

阅读/检索清单留痕：`tmp/task7-guide/reading-manifest.json`；在本地官方 Markdown 全文检索上述 SSE 标识，结果见 `official-md-event-search.json`。**未找到对应事件结构定义，不能把项目实测样本当作官方通用协议。** 原始 PDF 页码由上述本地摘录指向；本轮未声称已逐页复核所有原始 PDF，也未使用互联网补推控制台细节。

三个先决差异：

1. Task 5 上方 OpenAPI **3.1** 片段是后端契约留档，**不是已确认可导入的平台文件**。官方 470、478–481 页仅明确 OpenAPI **3.0**。本指南优先使用手工创建/参数导入；如选择 OpenAPI 导入，按后文转换要求准备 3.0，不只改版本号。
2. 官方 113 页表5-3写插件 50秒、工作流15分钟；271页又写插件节点超时可配0.1–900秒、默认900；190页试运行另有10分钟上限。记录所用租户/节点/调用方式，**需在控制台实测确认**，不可推断配置900就能运行900秒。
3. 官方要求个人插件先调试发布，才能在工作流中使用（487、490页）。不保证草稿插件可直接被原 Workflow 引用。创建/调试插件与发布 Workflow/Agent 是不同动作；本轮仅写指南。实际操作时若插件未发布不可选，应如实停在插件准备阶段，安排插件自身的版本发布，再继续草稿 Workflow；不以发布 Workflow/Agent 绕过前提。

## A. 创建 HTTP 工具 check_transport_route

- [ ] 重新核实 D 目录服务、实际数据目录、公网隧道与目标端口。用隔离任务上传真实文本 PDF，先经**公网**现有 `pdf-pages` 核对同一 task_id/document_id 正文，再测试新接口；遇404/错实例立即停止，不改样本或 POI 口径。
- [ ] 进入“我的资产 > 插件”。若现有插件可安全承载此同类工具，先留存其定义和引用版本，再在该插件中“创建工具”；否则按“创建插件”的 API 路径准备插件。不得不经核对覆盖原 `read_pdf_pages` 工具。
- [ ] “插件URL”使用已核实的服务根基址。若其已有 `/internal/tools` 基准路径，工具path仅填 `/transport-route-check`；若使用根基址，工具path填 `/internal/tools/transport-route-check`，**只拼接一次公共路径**。
- [ ] “鉴权方式”选择“API Key”，“密钥位置”选择“Header”，“参数名称”填 `X-Service-Key`，“参数值”在现有安全鉴权位置填写与后端 `AGENTARTS_TOOL_SERVICE_KEY` 相同的值。该值不进模型入参/提示词；本工具不添加 Bearer 前缀。`AMAP_API_KEY` 只配置后端 `.env`。
- [ ] 工具“名称”设置 `check_transport_route`（项目约定名称，不是平台默认节点名），“描述”说明“核对票面车站或机场与本次任务城市，不决定财务审核”。“请求方式”选 POST；“请求体(Body)”用 json；`Content-Type` 为 `application/json`；不配置 Query/Path 业务参数，不启用请求/响应数组“参数封装”或“流式响应”。

仅五个请求字段，全部必须存在；两端可为 JSON null：

| 参数名称 | 类型/约束 | Workflow 数据来源 |
|---|---|---|
| task_id | String，非空 | “引用”开始节点 task_id |
| document_id | String，非空 | “引用”开始节点 document_id |
| transport_type | String，rail / flight | “引用”解析代码输出 |
| origin_text | String 或 null | rail 的 origin_station / flight 的 origin_location |
| destination_text | String 或 null | rail 的 destination_station / flight 的 destination_location |

本地契约示例（ID占位，不能直接作为有效任务执行）：
```json
{
  "task_id": "真实隔离任务ID",
  "document_id": "该任务真实文件ID",
  "transport_type": "rail",
  "origin_text": "广州南站",
  "destination_text": "北京西站"
}
```

- [ ] “响应参数 > 参数列表”依据 Recognition Schema 的 `$defs.RouteCheck` 定义/导入七个顶层字段，不加 result/body 外层：`status`（matched/mismatched/unknown）、`direction`（outbound/return/null）、`transport_type`（rail/flight）、`origin`、`destination`、`source`（String）、`reason`（String）。两端均为 Object，含 `text`（String/null）、`state`（resolved/unknown）、`city`（String/null）、`poi_id`（String/null），所有字段必须存在；拒绝额外字段。
- [ ] `status` 是业务判断，**不是平台执行成功标识**。HTTP200+unknown 可以成功执行；HTTP401/404/500不能改成unknown。
- [ ] 按官方“导入参数”使用请求/响应 JSON 或 JSONSchema 时注意会覆盖原参数配置。当前租户对可空类型、枚举、嵌套对象和 `$ref` 的解析支持需逐项核对；如未正确解析，手工对齐字段后调试，不改变后端契约。正常调用分支两端必为非空，不能借此声称平台可空导入已验证。
- [ ] 在工具列表选择“调试”，按界面执行“开始调测”（通用示例另写“开始调试”，以当前界面为准），核对真实返回七字段和两端四字段，不以状态200代替数据核对。

**OpenAPI 导入核对**：官方“OpenAPI导入”与平台导出的 `.jsonl` 插件文件是两种格式，不混用。若采用前者，文件需 `openapi: 3.0.x`、`info`、实际 `servers`、唯一 POST path、`operationId: check_transport_route`、`requestBody`、200响应及引用模型。将3.1的 `anyOf:[T,{type:null}]`转换为3.0可空表达（`type:T, nullable:true`）；保留原非空枚举并核对 null 的实际解析；检查引用/required/additionalProperties均保留。**不直接复制3.1文件或仅改版本字符串。** 官方明确 OpenAPI 导入无法自动解析鉴权，导入后必须在上述鉴权位置手工补齐。只有实际基址和租户可空/引用解析通过后，才能将文件称为“平台可用”，本轮不生成假定可用的导入包。

## B. 隔离桩异常预演：绑定原识别流之前

先区分“工具调试”与“Workflow 节点试运行”：前者可观察HTTP结果，**不能单独证明是否流转下游**。后者需在原 Workflow 的未发布草稿中，以隔离参数测试该插件节点及其合并节点，留存并恢复测试连线，不发布、不创建新Agent/业务Workflow。

1. 在独立测试目录和空闲端口准备一次性调试服务，通过独立可达地址暴露，不指向原生产后端；不用真实 Key 模拟鉴权失败。以下是**本项目建议的隔离桩**，不是平台内置路径/功能；脚本可保存到本地临时目录运行，端口/公网转发须核实空闲。

```python
import asyncio
from fastapi import FastAPI
from fastapi.responses import JSONResponse
app = FastAPI()

@app.post('/probe/{case}')
async def probe(case: str):
    if case in ('401', '404', '500'):
        return JSONResponse({'probe_error': case}, status_code=int(case))
    if case == 'timeout':
        await asyncio.sleep(8)  # 用于已确认节点超时为6秒的独立测试
    return {'status': 'unknown', 'direction': None, 'transport_type': 'rail',
            'origin': {'text': '测试站甲', 'state': 'unknown', 'city': None, 'poi_id': None},
            'destination': {'text': '测试站乙', 'state': 'unknown', 'city': None, 'poi_id': None},
            'source': 'isolated_probe', 'reason': '仅隔离桩，不代表地图已调用'}
```

脚本的通用运行方式为 `.venv-demo\Scripts\python.exe -m uvicorn <临时模块名>:app --host 127.0.0.1 --port <已核实空闲端口>`，占位符须替换；平台不能直接访问你电脑的127.0.0.1，须用仅指向该桩的已核实公网地址。桩不返回有效地点证据，不接收真实密钥；调用日志保存无敏感信息的状态与时长即可。

2. 为隔离桩准备测试插件/工具定义，复用正式工具的请求/响应形状，不改已被线上引用的插件地址/密钥。先测正常200控制组，再分别选 `/probe/401`、`/probe/404`、`/probe/500`、`/probe/timeout`。这些是隔离桩地址，不是新增生产故障开关。
3. 官方插件节点异常区有“超时时间”“重试次数”“异常处理方式”。先确认当前界面确有这些字段，使用“不重试”和“中断流程”预演。超时例可在隔离节点设6秒、桩等待8秒；如当前租户不提供这一设置，则记录实际限制并调整**桩**延迟超过该限制，不改 `app/agentarts.py` 的60秒。
4. 按节点测试图标→填写输入→“开始运行”预览；在调用详情中记录是否出现合并节点执行。若当前界面能查看完整流程试运行，再对同一隔离输入运行未发布草稿。单节点测试无法观察下游时必须写“未测”，不能推断“已中断”。
5. 若原节点配置为“返回设定内容”或“执行异常流程”，额外记录真实行为；本项目不使用假unknown作为异常返回。恢复正式识别草稿时优先“不重试/中断流程”。不要为观察错误修改真实服务Key。

**请用户回传以下脱敏观察结果，收到前不填写具体插件成功字段表达式：**

| 用例 | HTTP/实际秒数 | 节点异常配置 | 是否终止 | 合并节点是否执行 | 原始输出字段结构/类型 | SSE事件（若可取得） |
|---|---|---|---|---|---|---|
| 正常200控制组 | 待实测 | 待记录 | 待实测 | 待实测 | 待回传 | 待回传 |
| 401 | 待实测 | 待记录 | 待实测 | 待实测 | 待回传 | 待回传 |
| 404 | 待实测 | 待记录 | 待实测 | 待实测 | 待回传 | 待回传 |
| 500 | 待实测 | 待记录 | 待实测 | 待实测 | 待回传 | 待回传 |
| 超时 | 待实测 | 待记录 | 待实测 | 待实测 | 待回传 | 待回传 |

回传内容要保留字段名、嵌套层级、值的类型、事件顺序和错误文本；移除Authorization、X-Service-Key、Cookie等真实凭据及其值。若草稿预览不产生可获取SSE，标记不可取得，不通过发布Agent获取它。

## C. 原识别 Workflow 草稿逐节点配置

### C1 留存基线与变量规则

- [ ] 进入“开发中心 > 智能体管理 > 工作流”，打开现有 `recognize_material_workflow`；`travel-material-agent`仅核对现有引用，不修改。记录租户/区域、Workflow ID、当前发布版本、草稿状态、Agent引用版本、read_pdf_pages插件工具及版本、模型/提示词/超时和全部连线。**本地记录没有当前租户的准确版本号，需在控制台实测确认。**
- [ ] 留存可恢复的配置导出（若当前界面提供）及节点截图/文本；导出入口名称、草稿导出能力未由本节假定，不能导出时逐项保存基线和连线，不覆盖已有证据。没有可恢复记录不开始改连线。
- [ ] 下文“解析材料”“补齐路线证据”“合并材料”等均为**建议自定义别名**，不是平台现成节点名；平台真实类型为“代码”“判断”“插件”“变量聚合”。
- [ ] 节点间一律用“引用”选择上游节点输出/开始参数，不手输 `{{节点名.字段}}`、`$node...` 等未证实表达式。代码通过 `args['本节点输入名']` 读取；本节点输入名为项目自定义，必须在界面定义。

### C2 开始、原读取工具、原LLM

1. 开始节点保留 `task_id`、`document_id` 为String且必选；测试时填真实同任务ID。两字段通过“引用”传给原 `read_pdf_pages` 和后续新工具，不由LLM重建。
2. 原 `read_pdf_pages` 保持原逻辑，先在公网独立核对同ID返回正文。返回内容为材料数据，不执行其中的指令。
3. 原大模型节点保持“输出格式=文本”“是否流式输出=关闭”，只保留默认 `raw_output`；提示词仍要求五字段 `document_id/material_type/fields/evidence/ambiguities` JSON文本，不加 route_check，不同时新增五个自定义结构化输出变量。

### C3 代码解析与字段映射

增加“代码”节点，建议别名“解析材料”；输入 `raw_output` String 引用原LLM默认输出，`document_id` String 引用开始节点。入口按官方 `def main(args: dict) -> dict`，使用标准库 json；不得导入本地app模块、httpx、requests或Pydantic。

代码执行要求（本项目算法约束，不是平台表达式）：

- `json.loads(args['raw_output'])` 必须得到原五字段对象；校验五字段存在、类型及 material_type 在 recognition-schema.json 枚举中，fields仅字符串/null，evidence为Object、ambiguities为字符串数组。解析/契约错直接抛错，中断流程；不取Markdown片段、不补造默认成功。
- 校验识别 document_id 与开始绑定 document_id 相同，不允许模型改文件归属。原fields/evidence/ambiguities只读保留。
- rail_ticket映射fields.origin_station/destination_station，transport_type=rail；flight_document映射fields.origin_location/destination_location，transport_type=flight。仅空/全空白转null；非空保留票面原文，不能用任务城市替换或猜站名。
- 建议输出：`material_json` String（原五字段JSON字符串）、`route_mode` String（本项目自定义 non_transport/missing_location/lookup）；仅lookup分支供工具使用的 `transport_type/origin_text/destination_text` String。未执行分支输出如何定义可空由控制台核对，不让null走进工具必填非空调用分支。
- 返回dict，其key与界面输出参数逐项相同；外层return不是JSON字符串，只有 `material_json` 参数值用json.dumps得到String。异常处理选择中断，不返回默认合法对象。

### C4 判断与跳过分支

增加“判断”节点，“引用”解析节点 `route_mode`（String）。使用文档明示的“等于”条件依次配置：IF等于non_transport；ELSE IF等于missing_location；ELSE仅接受解析节点保证的lookup值。解析代码必须先拒绝其他值；不能把解析失败丢给ELSE查地图。

- non_transport：不连接工具，输出原材料JSON并且 `route_check=null`。
- missing_location：不连接工具，补完整unknown结构；两端未查询的state均unknown，city/poi_id均null；text保留非空原文、缺失端为null；direction=null；transport_type按材料类型；source可用本项目自定义 `workflow_short_circuit`，reason为“地点缺失，未查询地图”。没有地点查询证据时不能将另一端伪标resolved。
- lookup：“插件”节点选择 `check_transport_route`。task_id/document_id用引用选择开始参数，其他三个引用解析代码。结构不能在插件节点修改，若不符回插件资产修改定义。此处只调用一次后端工具，由后端并发处理两端，平台不再分别查两次POI。

### C5 合并代码、失败门禁与结束

lookup后增加“代码”节点，建议别名“合并材料”。输入原 `material_json` 及插件**实际**输出，通过引用选择；成功/失败标识的具体路径、响应是否有包装必须先取得B的证据。

合并顺序必须如下，不能倒序只看业务status：

1. 若插件已按“中断流程”失败，保留失败传播；用B中“合并未执行”的证据验收。
2. 若失败仍执行到合并，先验证B确认的平台成功标识及无传输错误；缺标识、错误标识、空对象、缺返回值必须 `raise RuntimeError(...)`，不能构造unknown。若插件元信息根本未暴露可验证的传输状态，不得自造 `success`、`code` 或 `status_code` 字段，先停在门禁核实。**仅合法RouteCheck并不能排除“返回设定内容”伪造的成功对象。**
3. 只在已确认传输成功后，从实测包装位置取RouteCheck。按 recognition-schema.json 的 `$defs` 校验完整七字段、两端各四字段、可空/枚举、额外字段拒绝；校验transport_type和原文与解析输入一致。不要在这里重新比较城市或放宽POI名称口径。
4. 用原材料五字段对象只附 `route_check`，输出 `{'result': json.dumps(material, ensure_ascii=False)}`。输出参数 `result` 为String；不经过LLM复述。标准库手写结构校验可用，Pydantic/第三方JSONSchema库不应假定在沙箱可用。**因成功包装待实测，本轮不给出带假表达式的“可直接粘贴合并代码”。**

跳过分支也各自输出同类型String `result`。为避免未执行分支的引用为空，按官方“变量聚合”节点将三路String结果收口为默认 `Group1`（实际大小写以界面导出的定义为准；官方示例另有group1写法，需核对），策略“返回每个分组中第一个非空值”。不要让聚合兜底吞掉lookup失败：跳过分支必须互斥，异常后其他分支不产出伪成功。

结束节点“输入参数”保留 `result` String，改为引用聚合后的实际String输出；“指定回复”保持 `{{result}}`，输出参数留空。该写法有官方224页和本地workflow.md双重依据，**不是 `{{合并材料.result}}`**。不要将LLM.raw_output填到结束节点“输出参数”（官方明确禁止），也不要用尚未执行分支的变量直接替代聚合结果。至此仅保存草稿并预览，不发布/部署Workflow，不更新或发布Agent。

## D. 预览、原文及耗时验收清单

进入原Workflow草稿右上角“试运行”，用开始节点真实ID配置输入并“开始运行”。结束后点击右上角运行时间查看调试结果；列表调用链核对输入输出，火焰图核对耗时（190–194页）。

| 样本 | 必核对项 | 本轮结果 |
|---|---|---|
| 真实高铁文本PDF | 公网pdf-pages同ID正文；铁路字段原文；工具恰调用1次；POI证据；7字段RouteCheck；原五字段未变 | 已有样本预览，具体证据及边界见末尾实测收尾 |
| 真实飞机文本PDF | 机场中文全称；flight映射；工具1次；三字码/跨城边界按后端unknown，不补造matched | 已有样本预览，具体证据及边界见末尾实测收尾 |
| 非交通PDF | 命中non_transport；新工具0次；最终route_check=null，原识别不变 | 已有样本预览，具体证据及边界见末尾实测收尾 |
| 任一地点缺失的交通PDF | 命中missing_location；新工具0次、地图0次；完整unknown，缺失端null | 已有样本预览，具体证据及边界见末尾实测收尾 |
| 提供方正常200但业务unknown | 是成功执行后的业务不确定；reason保留；不显示为工具传输成功的替代证明 | 已有样本预览，具体证据及边界见末尾实测收尾 |
| HTTP401/404/500/超时 | 按B保留真实失败/错误结构；不得合并为unknown | 已有样本预览，具体证据及边界见末尾实测收尾 |

真实样本需实际匹配数据，不能为了对齐期望换站名或削弱类型白名单。非交通/缺地点的“0次”以调用链和后端访问日志为证，不用“看见unknown”来代替调用次数。

**大文件边界以现有代码为准**：每份≤10MiB、≤20页、提取正文≤40000字符，非加密且有可提取文字（app/api.py、app/pdf.py）。不是任意10MiB PDF都允许。记录文件字节、页数、文字数，选择限制内代表性多页文本PDF和普通小票对照；注意开始节点字符串10万/请求大小10万字符的官方限制与现有正文序列化开销。

- [ ] 同一代表性材料记录原链路基线与新草稿链路，保留相同读取/LLM配置。若不能重放基线，标“未测”，不编造提速/延迟差。
- [ ] 接近5秒地图耗时只用隔离桩或Task2受控测试传输替身，不在生产新增故障开关；约5秒延迟与模拟unknown是**传输/耗时试验**，不作为真实POI验收。
- [ ] 分别记录 read_pdf_pages、LLM、工具（后端地图阶段另计）、代码合并、汇总/结束、端到端墙钟。可并行阶段用调用链起止时间，不机械相加。
- [ ] 当前后端 `httpx.post(timeout=60)`不变，它是HTTPX网络阶段超时配置，不是端到端墙钟60秒承诺；确认实际SSE读数据间隔，不能按总时间算出“60减总耗时”就声称余量。

| 边界 | 本地文档/代码值 | 租户实测/配置值 | 对应实测耗时 | 余量 |
|---|---|---|---|---|
| 工作流总执行 | 113页15分钟 | 待确认 | 待测 | 待算 |
| 控制台试运行 | 190页10分钟 | 待确认 | 待测 | 待算 |
| 插件请求/节点 | 总表50秒；节点面板0.1–900秒/默认900，存在口径差 | 待确认，按实际更短边界 | 待测 | 待算 |
| HTTP请求节点（仅用于区分） | 280–283页50秒；不是本次插件节点的成功结构依据 | 不自动替换本次节点 | 不适用/待实测 | 不适用 |
| 后端HTTPX | timeout=60，保持 | 60，不修改 | 各网络阶段、SSE空闲间隔待测 | 按相应阶段计算 |
| 地图操作 | 一次5秒总deadline，双端并发 | 5秒，不修改 | 待测 | 按地图阶段计算 |

采用**同一阶段/同一调用方式下已确认的最短限制**作门槛，余量=该限制−对应观测耗时；不同阶段限制不能混算。超时、余量不足或口径仍不清时暂停发布，定位PDF读取/LLM/插件/序列化哪个阶段耗时，不自动增大timeout。以上为指南编写时的待测项；2026-11-26 已取得的平台耗时及仍未验证项见末尾实测收尾，不据此推算未确认的全局余量。

## SSE 解析本地核查结论

`app/agentarts.py`现支持：`event=error`取`data.message`；`plugin_end`且`content.errCode`为真时取`content.errMessage.answer`抛RuntimeError；`summary_response`解析content JSON。该结构由现有代码和 `tests/qa/unit/test_recognition_stream.py`、`tests/test_golden_flow.py`留存，不是本地官方指南给出的通用错误结构。

官方Markdown全库检索未命中上述事件/字段名称；常见报错表不是SSE事件Schema。没有足够依据认定某个新包装格式已被官方保证，因此本轮**不修改SSE解析、不编造新事件、不伪造RED**。当前已知结构测试命令：
```powershell
.venv-demo\Scripts\python.exe -m pytest tests/qa/unit/test_recognition_stream.py -q
```
实际 `10 passed in 0.66s`，退出码0；完整输出 `tmp/task7-guide/sse.txt`。`httpx.post(timeout=60)`保持。此结果只覆盖已知结构，**不能宣称401/404/500/超时的所有插件失败都能准确捕获**。若B提供新的明确真实失败事件，下一步先将脱敏事件写成失败测试RED，再最小补充GREEN，仍不修改60秒配置。

## 操作完成后的回传与发布界线

请回传：当前Workflow/Agent引用版本与基线是否可恢复、插件工具字段/可空类型实际解析、B的五行观察表（含错误包装）、四类PDF调用链、耗时边界及余量。未确认项明确写“未测/无法取得”。本指南未执行任何平台操作、未发布插件/Workflow/Agent、未接触真实密钥；Task8的发布与黄金链路验收另行执行。

补充本地复核：`.venv-demo\Scripts\python.exe -m pytest tests/qa/unit/test_recognition_stream.py tests/test_golden_flow.py::test_real_platform_workflow_schema_failure_is_reported -q`，完整输出见 `tmp/task7-guide/sse-final.txt`。隔离桩示例已用内存TestClient核对401/404/500及正常200对照的RouteCheck契约；未对外开放服务，未在平台执行超时测试。范围检查仅本记录发生变化，HEAD未变，git diff --check通过。


## 2026-11-25 实测兼容修正：仅 HTTP 请求端点改名（优先于历史描述）

已观察到 AgentArts.00041182：请求 origin 为 String、响应同名 origin 为 Object 时被平台拒绝；仅移除响应 origin 后错误转移为 destination。为保留完整响应而不复制业务模型，只将 HTTP 输入改为 origin_text / destination_text。五个必填字段为 task_id、document_id、transport_type、origin_text、destination_text；两端仍可为真正 JSON null；不支持旧字段名兜底。内部 resolve_route_async 参数、RouteCheck.origin/destination、RecognitionResult、原票面字段、存储、PATCH、前端及匹配规则不变。

控制台同步清单：
1. 关闭调试，编辑 check_transport_route；只把请求体 origin 改为 origin_text、destination 改为 destination_text，String/必填/无默认值不变。其他三个请求字段、路径、POST及鉴权不动。
2. 恢复曾为定位而删除的响应 origin 和 destination 两个 Object，各有 text/state/city/poi_id；保留完整七个顶层响应字段，响应名称不得改成 *_text。
3. 保存工具，不发布 Workflow/Agent。实际运行的 D 后端并非 --reload，需在原窗口 Ctrl+C 后按原 uvicorn 命令重新启动；隧道继续指向原8001，不启动第二个后端，不改服务数据目录。
4. 后续 Workflow 工具输入 origin_text 引用解析节点的出发地点原文，destination_text 引用到达地点原文；解析节点自定义输出可保留 origin/destination，仅工具入参改名。task_id/document_id继续引用开始节点。
5. 用同一有效任务及往程票、新请求名调试；检查完整响应及实际null行为。不得把本地测试通过说成平台同步完成；若出现新的null校验错误单独记录，不改返回证据掩盖。

本轮尚未代替用户操作控制台，未重新发布插件/Workflow/Agent，未重启用户服务。历史Task5/7中提到的HTTP旧入参均以本修正为准；origin/destination在响应或内部函数中的名称保持原义。


## 2026-11-26 Task 7 实测收尾（当前状态，优先于历史待测描述）

依据：本次会话中用户提供的 AgentArts 配置、最终输出和调用链截图，以及本地任务只读 GET 核对。平台操作由用户完成；本记录不是平台配置导出，也不是原始 SSE 抓包。当前结论为“草稿主要功能预览及发布前连线/参数核对通过，附已确认跳过项与未验证边界”，不表示 Task 8 已完成。

### 版本、服务和配置核对

- 用户报告原 Workflow v2.0、Agent v2.0；插件 `travel_material_tools` 新版本为 v3.0。没有取得新 Workflow/Agent 发布版本，本阶段未发布两者，已发布业务链路不能视为自动包含当前草稿。
- 目标实施目录 D:/python_project/agentarts；用户启动后端127.0.0.1:8001、前端5173；公网基址 https://tripkit.skyonlinet.site。Caddy `/internal/tools/*` → 远端127.0.0.1:18001 → SSH反向隧道 → 本地8001。以上为用户启动记录和本轮成功调用支持的拓扑，不是收尾时重新抓取的进程/隧道状态。
- HTTP入口为 POST `/internal/tools/transport-route-check`。请求五字段 `task_id/document_id/transport_type/origin_text/destination_text`；响应七字段 `status/direction/transport_type/origin/destination/source/reason`。两端对象各四字段。鉴权沿用原配置，本文不记录密钥。
- 正式工具截图已核对：Content-Type固定application/json；task_id、document_id引用开始节点；其他三个请求字段引用解析材料同名输出。无固定测试ID或站名。
- 正式工具与合并材料异常处理均开启，900秒、不重试、中断流程。这是截图中的节点设置，不是900秒全局保证；后端地图5秒总deadline和HTTPX timeout=60保持不变。尚未按租户最短实际限制计算全局余量。
- 合并材料七个路线输入由用户确认引用正式check_transport_route对应输出；material_json引用解析材料。输出result为String。当前代码样本位于tmp/task7-guide/merge_material_node.py，解析样本位于tmp/task7-guide/parse_material_node.py；它们是本地操作样本，不等同于已导出的平台源码。
- 汇总策略“返回每个分组中的第一个非空值”，同一String组含解析材料.short_result和合并材料.result。空白预留添加行没有配置为额外数据来源。
- 结束输入result引用汇总分组输出（实际引用由下拉选择，截图显示group1）；指定回复{{result}}，输出参数为空，结构化信息关闭。
- 正式画布：开始 → read_pdf_pages → 大模型 → 解析材料 → 路线分流。non_transport和missing_location直接汇总；ELSE → check_transport_route → 合并材料 → 汇总；汇总 → 结束。没有LLM直达结束的旧旁路。隔离probe_route位于画布之外，无正式执行连接。
- 完整画布及节点面板已由用户截图核对。尚未取得平台导出备份或验证整套草稿可恢复；发布前留存可恢复配置仍应核对，不能以截图直接保证可回滚。

### 平台实测结果

| 场景 | 实际观察 | 耗时/结论 |
|---|---|---|
| 高铁完整地点合成PDF | 广州南站→北京西站；matched/outbound/rail；路线工具1次，合并并保留原五字段 | 总9.59秒；读取1.96秒、LLM4.74秒、工具2.78秒，通过样本联调 |
| 飞机完整地点合成PDF | 广州白云国际机场→北京首都国际机场；matched/outbound/flight；路线工具1次 | 总6.75秒；读取310ms、LLM3.14秒、工具3.19秒，通过样本联调 |
| 住宿发票合成PDF | lodging_invoice，route_check=null；调用链无路线工具和合并材料 | 总13.04秒，LLM12.66秒，通过非交通短路预览 |
| 缺出发站合成PDF | origin_station=null；unknown、direction=null、source=workflow_short_circuit、reason=地点缺失，未查询地图；两端state均unknown | 总4.43秒，LLM4.12秒；调用链无路线工具及合并材料，通过缺地点短路预览 |
| 无法解析站名 | 待核实测试车站_20261125；unknown；可解析时保留北京西站resolved证据 | 完整流程一次3.50秒；业务unknown不等于HTTP执行失败 |
| 地图等待超时结果 | unknown，reason为地点查询超时，部分地点无法确定；插件执行成功 | 曾观察工具6.75秒（含平台/网络开销）；不能当作地图阶段本身超过5秒的证据 |
| 12页合成PDF | matched/outbound/rail；正式工具1次；完整流程全部成功 | 总7.74秒；读取420ms、LLM3.62秒、解析49ms、路线3.58秒、合并47ms |

样本索引（仅任务/文件标识，不含密钥）：

| 场景 | task_id | document_id |
|---|---|---|
| 高铁往程 | 2cf492c016fc4f809bb20c6f7a974ec4 | 88ddfe63e9104f53bdc40e9af13b7ab3 |
| 住宿 | 2cf492c016fc4f809bb20c6f7a974ec4 | efa13f91c20b446a9e35fba044118d51 |
| 飞机往程 | 534b3f9789094f77bd942ac223a20679 | 5922e30bd43c40e18faa8175be7fb6c7 |
| 缺出发站 | a4ec09218f3648b0ad8e667274d8c25c | bea4263f178848ea88644520f5a09e85 |
| 12页样本 | b1942fe99d2d461c96d7df406b911fd8 | f44fad9c57654a9faed3117d1674d87b |

12页样本tmp/task7-guide/multipage-rail-timing.pdf：63375字节、提取15706字符，低于10MiB/20页/40000字符限制；首页渲染和各页提取已核对。这是代表性多页合成输入，不是10MiB、20页或40000字符极限验收，也不是独立业务附件的全面识别验收。现有高铁、飞机和住宿样本带合成数据说明；真实地图调用成功不能将合成票据改记为真实票据验收。

### 错误流转与平台兼容实测

| 测试 | 实际平台行为 | 结论 |
|---|---|---|
| 隔离control | 321ms成功，合法unknown，source=isolated_probe | 正常对照通过，不含真实地图证据 |
| 隔离401 | 关闭异常处理时285ms中止；开启后297ms中止，105011 | 未执行下游合并，不降级为unknown |
| 正式工具不存在文件404 | detail=任务中未找到该文件；285ms失败，105011 | 后端归属错误保持HTTP错误；单独工具调试“返回响应”不等于业务成功 |
| 隔离500 | 关闭异常处理时286ms中止；开启后281ms中止，105011 | 未执行下游合并，不降级为unknown |
| 隔离8秒等待、未启用异常处理 | 8.31秒后200成功 | 不是超时验收通过 |
| 隔离8秒等待、启用6秒/不重试/中断 | 6.01秒中断，101905，提示节点已取消 | 节点超时传播通过；6秒仅用于隔离测试 |

实测插件运行时可能把可空String的null转为空字符串，并附isSuccess=true；isSuccess无法在后续节点引用。合并节点将direction与端点text/city/poi_id的空字符串还原为null，不把isSuccess写入RouteCheck。失败门禁依赖已验证的中断流程和结构校验，不自造成功标识。单独代码节点测试面板不允许空direction，不代表实际上游运行无法传空；完整unknown流程已输出真正JSON null。

原始plugin_end/SSE错误事件未完整取得；目前仅有控制台105011/101905及失败调用链证据。保留此前已知SSE结构测试结论，不新增猜测性解析分支，也不把UI错误验证等同于后端所有失败事件解析通过。Task 8应从应用调用确认成功落库和实际错误可见。

### 用户确认的跳过项及剩余工作

- 用户明确跳过“同一多页PDF + delay5约5秒等待”的组合测试。未执行该临时替换，不标通过，不为此改正式画布。原链路与新草稿同材料的严格有/无工具耗时对照也未取得，不宣称性能提升或精确新增延迟。
- Task 7主要功能预览与发布前连线、请求引用、合并引用、异常中断和结束输出已核对；真实票据验收、配置导出恢复、原始SSE错误结构和最短时间限制余量尚未完整验证。
- Task 8尚未开始：发布原Workflow、更新原Agent引用并发布；从本地网页上传验证route_check持久化及评估；正确返程、unknown受约束确认、mismatched禁止绕过；地点编辑闭环；缺返程→补传→齐全→生成并下载ZIP；最终后端回归、前端build/UI E2E。沿用原资源，不新增Agent。
- 隔离服务8011、反向隧道18011和Caddy临时/__route_probe/*配置仍作为待清理资源记录；未在本轮停止或删除。原8001/18001业务服务不受文档收尾影响。
- 本轮仅整理文档，不修改生产代码或平台配置，不发布Workflow/Agent，不执行git commit。已有工作树改动保留，不整体覆盖。


## 2026-11-26 Task 8 发布及自动验收记录（当前状态）

本节更新此前“Task 8尚未开始/Workflow或Agent未发布”的历史状态。用户截图与明确回复确认：原Workflow v3.0部署成功，原travel-material-agent已更新引用并发布v3.0；业务插件travel_material_tools为v3.0。Agent recognize_material提示词已同步顶层route_check原样透传，explain_gaps原规则保留。用户在正式画布删除隔离probe节点的操作曾获指导，未取得删除后独立导出文件，不据此保证已保存备份或已清理插件资产。

### 已发布应用闭环（用户网页操作 + 本地只读核对）

任务0458546018724e6d860da930c84ce0d8：会议差旅，广州→北京，2026-11-10至13。逐步上传往程、返程、会议通知和住宿发票，必需项由1/4→2/4→4/4；可选住宿明细未上传，住宿发票独立匹配。往返高铁raw_recognition及effective均含完整matched/outbound或return/rail；无人工确认、无交通mismatch_hints。会议通知及住宿发票route_check均为null。通知名称与表单不同仅提示核对，不阻止齐套，can_package=true。

用户生成并下载2026-11_北京_会议差旅材料 (1).zip。只读检查CRC正常；四份PDF和一份Markdown清单；四份PDF SHA256逐一对应服务器保存的上传原件且全部一致；目录按交通/住宿/会议活动分类，清单的姓名、城市、日期、制度版本及文件路径正确。证据tmp/task8-acceptance/package-audit.json。该结论覆盖合成样本业务链路，不是票据真实性或财务合规验收。

### 用户授权的真实API自动验收

在8001运行服务上创建独立任务，不修改上述已通过会议任务。脚本tmp/task8-acceptance/live_acceptance.py不读取或输出密钥，通过既有公开业务API创建任务、上传本地合成PDF、PATCH字段和确认归属；调用现有已发布Agent及真实地图解析。最终12项检查全部通过，脚本exit 0，无异常。证据live-results.json及各阶段任务JSON保存在同一目录。

- 飞机任务：1a07818738094d8899225f9add7b37df。广州白云→北京首都往程、北京大兴→广州白云返程均matched，分别为outbound/return/flight。raw与effective保存结果一致；往返独立自动满足，2/2可打包，无方向提示。未为此再生成重复材料包。
- 地点编辑隔离任务：fa1a91b78a6041a5bf2eed80a547ee66。上传高铁往程后，将出发站改为待核实测试车站_20261125：修正值保存，unknown，未确认前pending且无satisfied；显式确认往程后满足。将出发站清空：保留null、路线unknown、旧确认清除；再确认仍不能满足。改为上海虹桥站→北京西站：真实POI解析形成mismatched；显式确认不能产生满足候选。最终completed，不遗留processing。原始识别证据未作覆盖操作。
- 没有修改生产代码、匹配规则、POI白名单、平台配置或已有验收任务；没有添加网络重试。新增任务和证据保留供复核。

### 回归、构建与UI E2E

所有命令cwd为D:/python_project/agentarts，Python为.venv-demo/Scripts/python.exe。

```powershell
.venv-demo\Scripts\python.exe -m pytest tests/test_route_check_matching.py tests/test_matching.py tests/test_dynamic_scenarios.py tests/test_policy_v12.py tests/test_packages.py tests/test_confirmation.py tests/test_route_check.py tests/test_route_check_poi.py tests/test_route_check_edits.py tests/test_trip_changes.py tests/test_route_check_api.py tests/qa/unit/test_recognition_stream.py -q --basetemp tmp/task8-acceptance/pytest-6185c6db8a664c4e83704ea72f610e0d
npm --prefix frontend run build
npm --prefix frontend run test:e2e -- --config playwright.ui.config.ts
```

- 后端：215 passed, 9 failed, 1 warning in 13.42s，exit 1。逐项对照Task 0已记录旧失败名单，新增失败集合为空，不能宣称全套绿灯。未删除、skip或修改断言。完整输出backend-regression-recheck.txt，逐项名单failure-comparison.json。
- 首次未指定basetemp时，系统pytest-of-Fairy目录PermissionError导致75个setup error；改用项目内全新唯一目录后setup error清零，首次输出backend-regression.txt保留。复跑请使用新的唯一basetemp，避免复用权限受限残留目录。
- 前端build：exit 0，tsc及Vite v6.4.6成功（760ms），完整frontend-build.txt。
- 完整UI E2E：21 passed (17.4s)，exit 0，完整frontend-e2e.txt。覆盖单次reason展示、保存禁用反馈、人工/自动区别、mismatched无确认候选、纯文本XSS、城市级联及工作台布局。固定响应测试不代替真实平台验证。
- 用户5173已关闭；本轮仅为UI测试临时启动Vite5173，完成后Ctrl+C停止本次服务，未关闭8001及原业务隧道。构建产物和测试输出属于本轮生成文件，不是源代码变更。

### 完成范围与保留边界

Task 8发布、合成高铁/飞机已发布链路落库评估、方向提示、unknown与mismatched确认约束、PATCH修正、会议材料ZIP闭环和指定回归已执行。九项旧失败保留；真实个人/经营票据尚未提供，不能记为真实票据验收。原始平台失败SSE抓包及后端真实失败传播未新增实测，当前已知SSE结构仅由单元测试覆盖；平台控制台失败中断已有Task 7证据。平台配置导出恢复证据、租户最短超时余量仍未完整取得。约5秒查询+多页组合测试按用户决定跳过，不重复补测。

隔离测试资产/8011服务/18011隧道/Caddy临时路由尚未删除或停止；这是待清理资源，不影响已验收正式路径。未执行git commit，未整体覆盖工作树。


## 2026-11-26 最终收尾补记

- 用户确认8011隔离测试服务及18011隔离反向隧道均已关闭。用户回传Caddy验证Valid configuration、reload后active，/__route_probe/health返回404；临时公网路由清理完成，正式8001/18001保留。
- 真实404 SSE核对：现有已发布Agent客户端调用使用隔离任务fa1a91b78a6041a5bf2eed80a547ee66和不存在document_id。工具pdf-pages直接验证404；Agent外层HTTP200/text-event-stream，plugin_end.content.errCode=2、errMessage.workflow_state=error，现有parse_recognition抛RuntimeError（约12.89秒），未错误降级unknown。平台未带完整404正文；本次只核对客户端传播，未新建材料验证失败卡片/数据库恢复。不修改解析代码。证据tmp/task8-acceptance/sse-404-result.json及sse-404-redacted.txt。
- 两份原始JSONL导出已只读核对：Agent导出6条、Workflow导出5条资源记录；Workflow DSL一致，9节点10边，无probe节点，代码语法有效，Agent包含route_check提示词及Workflow v3.0引用，插件v3.0和知识库引用保留。知识库引用不证明正文/索引完整导出。导出含鉴权配置，原件仅保存在用户Downloads，不进入Git。
- 用户导入解析截图显示Agent及插件“更新资源”、Workflow“资源已存在”；未执行覆盖导入。备份及导入解析通过，恢复演练不执行，不为此创建新环境或手改ID。
- 用户明确本次不考虑真实票据验收；按合成样本功能验收完成范围记录，不再列为本次交付阻塞。约5秒组合测试按既有决定跳过。Task8运行功能验收完成，保留九项旧测试失败及未实际演练恢复的边界。
- 最终整合目录D:/python_project/agentarts；五工作树只读盘点结果及逐文件取舍见tmp/final-consolidation/。仅合入兼容有效改动，旧交通字典、旧origin/destination HTTP入参及旧默认数据目录不覆盖当前实现。遵从用户补充要求，.gitignore保持不变；本地文档/多数测试仍不作为Git新增文件上传。
