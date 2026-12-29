# TikTok 数字人产线 · Avatar Studio + Alex 自动化（双项目合并）

**一句话定位**：两条互补的数字人产线——①Avatar Studio：可部署的全栈数字人视频生成服务（fal.ai / LivePortrait）；②Alex 自动化：批量内容生产 SOP 与脚本（选题→脚本→生成→合并）。

## 背景
用户想要一条可复现的数字人内容产线：#32 解决「怎么生成」（fal.ai/LivePortrait 服务化），#48 解决「口播视频怎么批量做」（Flask 工坊）。两个项目互补，合并为一条产线展示。

## 背景
本项目由两条互补产线合并：①Avatar Studio——数字人视频生成服务化（fal.ai / LivePortrait）；②Alex 自动化——批量内容生产 SOP 与脚本。另含口播视频工坊（Flask）子项目。


## 产物清单（节选）
| 路径 | 内容 |
|---|---|
| `tiktok-avatar-studio/server.py` | API 服务端 |
| `tiktok-avatar-studio/liveportrait_worker.py` | LivePortrait 视频生成 worker |
| `tiktok-avatar-studio/Dockerfile`、`render.yaml` | 部署配置 |
| `tiktok-avatar-studio/frontend/index.html` | 前端 |
| `alex-auto/batch_8_shots.py` 等 | 批量生成/断点续跑/合并脚本 |
| `口播工坊/` | Flask 口播视频工坊（含演示成片） |
| `alex-hangzhou-pack/` | 素材包（mp4/mp3 示例产物） |

## 运行
Studio：`render.yaml` 一键部署 Render，或 Docker 本地跑（需 fal.ai key）。口播工坊：`python app.py`。

## 原项目
[#32 会话]() · [#48 会话]()

## 状态
✅ 双源代码完整（41+12 文件）。待补：4 个 `.doc` 云文档未导出；演示成片较大建议 Git LFS 或外链。
