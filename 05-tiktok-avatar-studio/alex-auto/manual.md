# Alex 全自动出片 · 本地部署手册（已就绪）

## 已为你准备好的
- ✅ 项目目录：`/home/user/workspace/alex-auto/`（npm 已初始化，free-short-video v6.4.5 已装）
- ✅ 西湖剧本：`/home/user/workspace/alex-auto/scripts/xihu_manuscript.txt`（97 词 ≈ 40s）

## 一键启动
```bash
cd /home/user/workspace/alex-auto
npx free-short-video
```
（首次会自动检测 python3 >= 3.10 → 建 venv → 装依赖 → 起 FastAPI 服务 → 自动开浏览器）
默认端口：一般 3000 或 8765（以 cli 输出的链接为准）

## 配置 API key（一次，页面操作）
打开本地 Web → 顶部填你的 Agnes API key（platform.agnes-ai.com 注册的）→ 保存
或环境变量：`export AGNES_API_KEY="sk-你的key"` 再启动

## 试跑第一条（Manuscript 自动出片）
页面选 **Manuscript 视频模式** → 把 `scripts/xihu_manuscript.txt` 内容粘贴进去
→ 选 竖版 9:16 → 选配音/字幕 → 点生成
工具会自动：分镜 → 每镜出视频 → 配音 → 字幕 → 拼接 40s 成片
进度面板实时显示，输出目录含 final_video.mp4 + narration.mp3 + 每镜 scene_N/video.mp4

## 批量（21 个剧本 → 自动逐日）
方式 A（页面）：把 21 条城市脚本依次粘贴 Manuscript，每次出 1 条
方式 B（程序化，推荐）：用官方 API 写循环（见 docs/api.md 的 /api/tasks/manuscript）
  - 限流 16 req/min：循环里 sleep 4-5s 或做队列，避免 429（工具自带重试+退避）

## 定时每天 3 条
```bash
crontab -e
0 7 * * * cd /home/user/workspace/alex-auto && python3 batch_daily.py   # 每天 07:00 跑 3 条
```
batch_daily.py 从你的剧本库取 3 条 → 提交 Manuscript → 下载成片 → 存到发布目录

## 重要注意
- API key 是**你的**，我不代持；填入后即用
- 免费模型质量略逊商业旗舰（复杂动作偶变形）→重要片混用 PixVerse/Kling
- 输出若带水印/C2PA，发布前去水印或开 AI 标注（TikTok 需标注）
- 长任务建议常驻小服务器，避免本机关机中断（有 checkpoint resume）
