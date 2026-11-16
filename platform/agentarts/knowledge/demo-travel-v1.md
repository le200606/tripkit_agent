# demo-travel-v1

来源：docs/demo/demo-travel-v1.json。比赛 Demo 制度，非真实单位制度。每个二级标题对应一条完整条款。

## D01 往程交通材料

policy_version: demo-travel-v1；clause_id: D01；requirement_key: outbound_transport；适用条件: {"always":true}；必需: true；最少份数: 1；匹配关键字段: ["passenger_name", "travel_date", "origin", "destination"]；制度正文: 根据往程方式提供一份能够说明从出发城市前往目的城市的交通凭证。；需要原因: 证明本次差旅的往程行程。；补充方法: 从原购票渠道获取对应往程电子交通凭证，下载为文本 PDF 后上传。

## D02 返程交通材料

policy_version: demo-travel-v1；clause_id: D02；requirement_key: return_transport；适用条件: {"always":true}；必需: true；最少份数: 1；匹配关键字段: ["passenger_name", "travel_date", "origin", "destination"]；制度正文: 根据返程方式提供一份能够说明从目的城市返回出发城市的交通凭证。；需要原因: 证明本次差旅的返程行程。；补充方法: 从原购票渠道获取对应返程电子交通凭证，下载为文本 PDF 后上传。

## D03 会议通知

policy_version: demo-travel-v1；clause_id: D03；requirement_key: conference_notice；适用条件: {"trip_type":"conference"}；必需: true；最少份数: 1；匹配关键字段: ["activity_title", "activity_city", "activity_start", "activity_end"]；制度正文: 会议差旅应提供与本次活动名称、城市和期间相符的会议通知。；需要原因: 确认本次会议活动及安排。；补充方法: 向会议组织方获取正式会议通知的文本 PDF。

## D04 培训通知

policy_version: demo-travel-v1；clause_id: D04；requirement_key: training_notice；适用条件: {"trip_type":"training"}；必需: true；最少份数: 1；匹配关键字段: ["activity_title", "activity_city", "activity_start", "activity_end"]；制度正文: 培训差旅应提供与本次培训名称、城市和期间相符的培训通知。；需要原因: 确认本次培训活动及安排。；补充方法: 向培训组织方获取培训通知的文本 PDF。

## D05 住宿发票

policy_version: demo-travel-v1；clause_id: D05；requirement_key: lodging_invoice；适用条件: {"has_lodging":true}；必需: true；最少份数: 1；匹配关键字段: ["merchant_name"]；制度正文: 本次发生住宿时，应提供能够关联本次入住酒店的住宿发票。；需要原因: 提供本次住宿费用凭证。；补充方法: 向入住酒店获取对应住宿发票的文本 PDF；如已提供，核对酒店名称和票面信息。

## D06 住宿明细

policy_version: demo-travel-v1；clause_id: D06；requirement_key: lodging_detail；适用条件: {"has_lodging":true}；必需: true；最少份数: 1；匹配关键字段: ["guest_name", "hotel_name", "stay_start", "stay_end"]；制度正文: 本次发生住宿时，应提供能够说明入住人、酒店和入住期间的住宿明细。；需要原因: 确认住宿事实及其与本次差旅的归属。；补充方法: 向入住酒店获取包含入住人和入住期间的住宿明细文本 PDF。

## D07 已申报市内交通

policy_version: demo-travel-v1；clause_id: D07；requirement_key: local_transport；适用条件: {"has_local_transport":true}；必需: true；最少份数: 1；匹配关键字段: ["service_date", "merchant_name"]；制度正文: 申报市内交通时，至少提供一份与本次差旅关联的市内交通凭证。；需要原因: 提供已申报市内交通的材料依据。；补充方法: 从原服务渠道获取对应市内交通电子凭证的文本 PDF。

## D08 未申报市内交通

policy_version: demo-travel-v1；clause_id: D08；requirement_key: local_transport；适用条件: {"has_local_transport":false}；必需: false；最少份数: 1；匹配关键字段: []；制度正文: 未申报市内交通时，市内交通凭证为可选附件，不影响本次材料齐套。；需要原因: 说明本次清单的可选范围。；补充方法: 无需补充；如实际需要申报，可修改差旅信息后上传对应凭证。
