# 对标素材采集

用户已给明确视频时优先拆这些视频。只有产品名/商品页时，识别具体型号、目标市场、使用动作与购买场景，用当地语言的产品词和动作词找视频。TikTok Shop 任务优先 TikTok，相关 YouTube Shorts、Reels 等可补同一使用场景或镜头结构。市场信息有歧义时，可先用明确的商品站点或视频语言定研究范围，在交付中标明。

- FastMoss 的 TikTok Shop 流程优先通过 `fastmoss` CLI（调用前先用 `fastmoss tools --search <tool_name>` 确认参数结构，再用 `fastmoss call --tool <tool_name> --args '<json>' --output mcp` 执行；可用 `credit_usage_summary` 核对登录与额度）。先用 `product_search` 或 `product_rank_top_selling` 按目标站点（`region`，如 `US`/`ID`/`TH`/`MY`/`PH`/`VN`/`GB`）与关键词找相关商品，选定 `product_id` 后用 `product_video_list` 按播放量或销量排序拉取该商品的高热带货视频。保留返回的 `video_id`、播放、点赞、评论、转发、发布时间、关联商品 ID 和采集时间。`author_name` 是展示名。只返回视频 ID 时，用 `https://www.tiktok.com/@_/video/<video_id>` 取片，下载后再由实际作者账号生成原视频链接。
- 需要按标题或关键词直接扩充视频池时，可用 `video_search` 检索带货视频，并用 `video_detail_analysis` 与 `video_script_info` 补查互动率、IPM、关联商品及可用字幕/口播文案。接口无数据或受限时，先用已返回的商品→视频链路继续，再查公开平台原页；每个指标保留实际来源。
- 检查产品关联度、适用人群、动作和展示结果。先入同款和同类，标明「同款」「同场景」或「结构参考」；覆盖几种不同的钩子/表现形式后即可开始拆解。结合可核实的播放、互动、发布时间判断代表性，注明 `selectionReason`。互动缺失用空值，实测零值保留为 `0`。商品标题或话题标签只能用于检索。
- 规范视频原链接，优先保留最终跳转 URL。分别记录原视频、博主链接、采集时间、粉丝、播放、点赞、评论、收藏、转发。素材来源、声称的卖点与实测画面要能对应回视频；老快照保留原日期。
- 挂车以视频自身的购物袋/商品锚点可打开到具体商品为强证据，或注明数据源返回具体关联商品 ID。桌面看不到入口、通用商城推荐或带货话题只能记录为待核实。已打开移动视频详情且未见入口时，写「当前环境未发现」并标明账号可见环境和日期。
- `prepare` 优先读本地原片，可用已保存的 `*.info.json`、`*.meta.json` 或同名 `*.json` 补元数据。TikTok 备用与新资源核验见 [下载续跑](download.md)。`--no-download` 保留待处理链接与缓存素材，媒体处理异常见 `logs`。
