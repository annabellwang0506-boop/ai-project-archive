# n8n 长视频生产线:节点架构 + Prompt 模板

> 适用:商业纪实/公司兴衰类 faceless YouTube 长视频(9–12 分钟)
> 设计原则:**自动化执行层,人工卡住判断层**。脚本叙事定稿与发布终审两个卡点不可移除,其余全部机械化。
> 状态机统一放 Google Sheets(免费、可观测、可人工介入),不依赖 n8n 内部状态。

---

## 0. 总体拓扑:1 条主链 + 1 条错误工作流,分 4 个阶段

生产状态机(Sheet `Pipeline` 表,一行一条视频):

```
status: topic_found → script_draft → HUMAN_EDIT → script_final
      → voice_done → assets_done → rendered → UPLOADED_UNLISTED
      → HUMAN_QC → published
```

```
┌─────────────────────────────────────────────────────────────────┐
│ WF1 选题雷达(每周一 7:00 触发)                                   │
│ Schedule Trigger → Niche Settings(Set)                          │
│   → HTTP: OutlierKit POST /outliers/search                      │
│   → Code: 展开结果数组 → IF: 过滤(播放量下限/频道规模)              │
│   → HTTP: GET /videos/:id/transcript (循环)                     │
│   → Code: 合并 brief(标题+播放量+outlier 分+转写,截断 24k 字符)  │
│   → AI 节点: 选题评分(PROMPT-1)                                 │
│   → Google Sheets: 追加到 Pipeline 表(status=topic_found)        │
│   → Slack/Telegram: 通知"本周 8 个选题待人工筛选"                 │
│ 【人工卡点①】你勾掉弱选题,把 8 条 status 改为 script_go           │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ WF2 脚本工厂(Sheet Trigger: 监听 status=script_go)               │
│ Sheet Trigger → AI 节点: 六拍结构初稿(PROMPT-2)                  │
│   → Google Sheets: 写回(脚本全文, status=script_draft)          │
│ 【人工卡点②】你在 Sheet 里改写叙事结构、加判断,改完 status=script_final│
│ Sheet Trigger(status=script_final)                              │
│   → AI 节点: 生产化 JSON(PROMPT-3):分段旁白+画面指令+屏幕文字     │
│   → Code: 拆分为 segments[] → 写入 Sheet 或 JSON 文件             │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ WF3 音频与素材(Sheet Trigger: status 含 production_json)         │
│ Sheet Trigger → Loop over segments                               │
│   ├─ HTTP: ElevenLabs TTS(每段旁白,Turbo v2,固定 voice_id)      │
│   ├─ HTTP: Pexels 搜索(PROMPT-4 输出的 stock_keywords)           │
│   │    └─ IF: 无结果 → HTTP: Kling/Veo 生成关键镜头(仅 hook/转折) │
│   └─ 汇总: 素材清单(Segment→音频文件+素材URL)存 Google Drive     │
│   → 状态更新 voice_done → assets_done                            │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ WF4 装配与发布(Sheet Trigger: status=assets_done)                │
│ Sheet Trigger → HTTP: Shotstack 渲染(JSON timeline, 1080p)       │
│   → Wait/Poll: 轮询渲染完成(约 3–5 分钟/条)                      │
│   → HTTP: YouTube Data API 上传(unlisted, status=UPLOADED_UNLISTED)│
│ 【人工卡点③】你看成片 30 分钟:版权/事实/政策红线 → status=publish_go │
│ Sheet Trigger(status=publish_go) → HTTP: 改为 public             │
│   → Google Sheets: 记录发布数据 → Slack: 发布通知                 │
│   → (可选) HTTP: Opus/剪映 API 切 3 条 Shorts 分发               │
└─────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────┐
│ WF0 错误工作流(全局兜底,任何 WF 的 Error Trigger 指向它)          │
│ Error Trigger → Code: 读取失败节点与 payload                     │
│   → Google Sheets: 记录失败 + 重置该行到上一个检查点               │
│   → Slack/Telegram: 告警                                         │
│ 关键节点重试策略: ElevenLabs/Shotstack = Retry on Fail ×3;        │
│ 状态写 Sheet 先于执行下一步(先记账后干活,断点可续)                │
└─────────────────────────────────────────────────────────────────┘
```

### 节点配置要点

| 阶段 | 关键节点 | 配置 |
|---|---|---|
| WF1 | HTTP Request (OutlierKit) | Header Auth: `Authorization: Bearer <key>`;每周 12 credits(1 search + 5 transcripts) |
| WF1 | IF 过滤 | 保留 outlier 分 ≥ 阈值 且 播放 ≥ 下限 且 频道规模 ≤ 你的 3 倍(避免对标巨头) |
| WF2 | AI 节点 | OpenAI/Claude 均可,**必须要求 JSON 结构化输出**——不锁输出格式是多数人管道断链的第一原因 |
| WF3 | ElevenLabs | 固定一个 `voice_id`(频道声音资产);Turbo v2:10 分钟音频 ≈ 2 分钟生成、≈$0.30 |
| WF3 | YouTube 配额 | 1 次上传 = 1,600 units,每日配额 10,000 → **每天最多上传 6 条,批量日分 2 天走** |
| WF4 | Shotstack | JSON timeline:静音片头 → 分段(音频+画面)→ 片尾;上传一律先 unlisted |
| 全局 | 状态回写 | 每完成一个阶段先写 Sheet 再继续;失败时 WF0 按状态列从检查点续跑 |

---

## PROMPT-1 选题评分(选题雷达 → 人工筛选前)

```
你是一名 YouTube 纪录片频道的选题主编。频道定位:商业纪实/公司兴衰案例,单条 9–12 分钟,受众为对商业与科技感兴趣的 25–45 岁英语观众。

给你一条 outlier 视频的信息:
- 标题: {{title}}
- 频道: {{channel}}
- 播放量: {{views}}(其频道均值的 {{outlier_score}} 倍)
- 转写稿摘录: {{transcript_excerpt}}

请输出 JSON:
{
  "topic_angle": "我们该讲的独特角度(一句话,不要复制原视频角度)",
  "narrative_arc_potential": "高/中/低 + 理由:这个素材里有没有清晰的『崛起-转折-结局』故事线",
  "sensitivity_check": "若涉及理财建议/医疗健康/未审结案件,列出红线并给规避方案",
  "visual_feasibility": "高/中/低:能否用库存素材+档案片段+少量AI镜头支撑画面",
  "score": 1-10,
  "verdict": "GO / 改角度再上 / 放弃"
}
评分标准:叙事潜力 40%、政治敏感度安全 20%(红线直接 1 分)、画面可行性 20%、与频道已有选题差异化 20%。
只输出 JSON,不要解释。
```

---

## PROMPT-2 六拍结构脚本初稿(脚本工厂)

```
你是一名商业纪录片撰稿人,为 faceless YouTube 频道写 9–12 分钟(约 1,300–1,500 词)的旁白脚本。

【选题】{{topic_angle}}(来源选题:{{source_title}},仅作需求信号参考)
【参考转写稿】{{transcript}}(只用于研究观众兴趣点与信息缺口,禁止复述、改写或贴近改写其中任何段落——输出将被查重,抄袭会导致频道取消变现资格)

【结构:六拍,拍拍递进】
1. HOOK(0:00–0:35):从冲突的最高点切入,一个反常识事实或悬念问题;禁止"今天我们聊聊"式开场
2. 背景铺设(0:35–2:30):时代与人物背景,埋下转折的种子
3. 上升(2:30–5:00):关键决策与扩张,节奏加快
4. 转折(5:00–7:00):放慢节奏,聚焦致命错误的那个决定
5. 崩塌/结局(7:00–9:00):后果具体化,用数字
6. 启示(9:00–结尾):留给观众的判断题,不灌鸡汤
在 2:30、5:00、7:00 三处各放一个 re-hook(1 句话预告即将到来的反转)。

【输出 JSON】
{
  "titles": ["3 个候选标题,含数字或反差,≤60 字符"],
  "thumbnail_concept": "缩略图概念:主体+情绪+3 词以内的屏幕大字",
  "hook_line": "开场第一句(逐字稿)",
  "sections": [
    {"beat": 1, "heading": "拍名", "voiceover": "旁白全文(口语化短句,每句≤20词)"}
  ],
  "fact_check_list": ["脚本中所有具体数字/日期/引语的清单,供人工核对"],
  "sensitivity_note": "涉及敏感话题的句子及规避建议"
}

事实规则:不确定的数字写 [VERIFY] 占位,禁止编造。语气:冷静、具体、有判断,不喊麦。
```

---

## PROMPT-3 定稿 → 生产化 JSON(人工改稿后运行)

```
下面是人工定稿的旁白脚本。把它转成生产指令 JSON,供下游配音、素材搜索、视频装配节点消费,不改动任何文字。

【定稿脚本】{{final_script}}

输出 JSON:
{
  "video_title": "…",
  "segments": [
    {
      "id": 1,
      "voiceover_text": "该段旁白(原文照抄,已按人工修订)",
      "est_seconds": 45,
      "stock_keywords": ["Pexels/Pixabay 英文搜索词,3-5 个,具体名词优先"],
      "ai_shot_prompt": "仅在本段是 hook 或转折时提供:给视频生成模型的镜头描述(一句英文,含主体/运动/光线/风格词,10–15 词);非关键段为 null",
      "on_screen_text": "屏幕大字(≤6 词,可为 null)",
      "archive_note": "需要的历史档案素材描述(供人工核对来源合法性,可为 null)"
    }
  ]
}
规则:每段 30–75 秒;全片 ai_shot_prompt 非空段落不超过 3 段(控制生成成本);stock_keywords 必须可在免费素材库命中的通用场景。
```

---

## PROMPT-4 AI 关键镜头生成(喂给 Kling/Veo)

```
{{ai_shot_prompt}}(来自 PROMPT-3)
追加固定后缀: documentary style, cinematic lighting, 4K, slow camera movement, no text, no logos, photorealistic
负向词: text, watermark, logo, distorted faces, hands deformed
```
> 成本闸门:只在 IF 分支(hook/转折段,`ai_shot_prompt != null`)才进生成节点;Lite/Fast 档($0.05–0.10/s)即可,全片 AI 镜头 ≤3 段 × 15–30s。

---

## PROMPT-5 缩略图 + 标题 A/B(发布前批量跑一次)

```
频道:商业纪实 faceless。视频主题:{{video_title}};缩略图概念:{{thumbnail_concept}}。

1) 图像生成 prompt(喂 Midjourney/即梦):
"documentary thumbnail, {{thumbnail_concept}}, high contrast, dramatic lighting, one clear focal subject, negative space on right side for text, no words in image"
2) 屏幕大字(叠字层,≤4 词,Power Verbs 优先):给 3 个候选。
3) 标题 A/B:给 2 个版本,一个悬念型一个数字型,均 ≤60 字符,禁止夸张失实的标题党(平台严打情绪操纵)。
```

---

## 成本与配额速查(月产 16 条,2 频道)

| 项 | 量 | 月成本 |
|---|---|---|
| OutlierKit(周跑 2 次选题) | ~104 credits | Hobby $49 内 |
| LLM 脚本(GPT-4o mini / Claude Haiku 级) | ~40 篇 × 1,400 词 | <$2 |
| ElevenLabs 年付 Creator | 16 条 × 1,400 词 ≈ 3.2h 音频 | ~$18 |
| AI 生成镜头 | ≤3 段/条 × 30s × $0.05–0.10 | $48–96 |
| Pexels/Pixabay + DaVinci + 自托管 n8n | — | $0 |
| **合计** | | **≈ $120–165** |

> 两个最常断链的点,再强调一次:①AI 节点不锁 JSON 结构化输出,下游全崩;②YouTube 上传配额 1,600 units/条,日限 10,000,批量发布日要拆天。错误处理照 WF0 设计:Retry ×3(ElevenLabs/Shotstack)→ 失败写 Sheet → 从检查点续跑。
```
