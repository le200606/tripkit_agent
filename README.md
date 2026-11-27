# 差旅材料工作台

最终整合目录：`D:/python_project/agentarts`。后端FastAPI、前端React/Vite；按demo-travel-v1.2制度判断材料齐套与归属。

## 本地运行

使用Python虚拟环境安装`requirements-demo.txt`。将`.env.example`复制为`.env`并填写本地配置；平台工具鉴权必须与`AGENTARTS_TOOL_SERVICE_KEY`一致。地图密钥仅存后端。

```powershell
python -m venv .venv-demo
.\.venv-demo\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv-demo\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8001
```

另开终端：

```powershell
npm --prefix frontend ci
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173
```

前端通过Vite转发`/api`至8001。运行数据自动保存到`data/`，不上传Git。平台HTTP工具需通过原部署网络访问本地后端，不能把127.0.0.1配置为平台公网地址。

## 平台合同

已验收Workflow/Agent/业务插件均v3.0。识别结果保留原五字段并附加顶层route_check。路线工具POST `/internal/tools/transport-route-check`，入参task_id/document_id/transport_type/origin_text/destination_text，输出origin/destination为对象；不能恢复旧同名字符串入参。保留城市级联、same_city、独立住宿发票匹配及可选住宿明细。

## 验证与上传范围

合成样本已验证高铁/飞机、编辑确认约束和会议材料ZIP闭环；真实票据不纳入本次交付范围。已有旧v1测试失败保持记录，不宣称全套测试全绿。项目内本地整合记录见`tmp/final-consolidation/`，平台记录见`platform/agentarts/transport-route-check.md`。

按用户要求保持原.gitignore：docs和多数本地测试不新增上传，Git源码不承诺包含完整测试/官方文档。`tests/`中已有跟踪资产保留，不删除。.env、JSONL平台导出、SQLite、tmp、node_modules和虚拟环境不上传。只上传已审核源码文件，不使用git add .；候选清单在tmp/final-consolidation/upload-files.json，由用户自行stage、检查、commit和push。
