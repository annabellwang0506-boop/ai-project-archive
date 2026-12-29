# 口播工坊 v0 — 自助数字人口播视频生成站

客户打开网站 → 粘贴文案、选音色 → 免费生成 480P 预览（每浏览器 1 次）→ 输入卡密 → 自动生成 1080P 高清成片 → 页面直接播放/下载。**全程无人工，异步排队，CPU 即可跑，无需 GPU。**

## 项目结构

```
app.py            FastAPI 后端：生成 API + 任务队列 + 卡密系统（sqlite）
static/index.html 产品前端（单文件，含价格/FAQ/合规说明）
manage.py         卡密管理：生成 / 列表
make_video.py     核心流水线：文案 → EdgeTTS → 自动字幕 → ffmpeg 合成
data.db           自动创建：卡密与任务记录
jobs/             生成的视频与字幕
```

## 本地运行

```bash
pip install fastapi uvicorn edge-tts        # ffmpeg 需已安装（apt install ffmpeg）
python3 manage.py gen --n 10 --uses 1       # 生成 10 个单次卡密
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
```

## 部署（最省钱路径）

- **v0 纯 CPU**：任意 ¥20–40/月的轻量云服务器即可（1 核 2G 够用，并发低时排队）。用 systemd 托管：
  ```ini
  # /etc/systemd/system/koubou.service
  [Service]
  WorkingDirectory=/opt/koubou
  ExecStart=/usr/bin/python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
  Restart=always
  [Install]
  WantedBy=multi-user.target
  ```
- 前面挂 Nginx + HTTPS（Let's Encrypt）。域名需 ICP 备案（国内服务器）或选香港/海外服务器免备案。
- **v1 升级真口型**：AutoDL 租 RTX 4090（约 ¥1.88/小时）部署开源 HeyGem/Duix.Avatar，仅在生成时开机。

## 收款（个人最快路径）

1. **卡密 + 发卡平台自动发货（推荐起步）**：本页的卡密体系即为此设计。用独角数卡 / 链上发卡等自建发卡站，或闲鱼人工发货；买家付款后自动收到 `KB-XXXX-XXXX` 卡密，回站兑换。无需支付资质。
2. **聚合支付**：虎皮椒、Z-Pay 等个人可接的聚合支付，站点改造为「支付回调 → 自动写卡密/直接放行」。
3. **公司主体后**：微信支付/支付宝官方商户，改造 `/api/generate` 为订单制。

## 合规清单（上线前必读）

- 成片右上角自动带 **「AI生成」显式标识**（《人工智能生成合成内容标识办法》，2025-09-01 施行）；元数据隐式标识建议接入官方标识服务平台编码。
- 使用真人肖像/声音需**本人书面授权**；当前版本仅提供平台虚拟形象，无此风险。
- 对外提供服务需完成**生成式 AI / 深度合成算法备案**（视服务规模与监管要求），上线前咨询当地网信部门。
- 文案内容责任归用户：在服务条款中写明禁止违法违规内容。

## 产品迭代路线

- v0（当前）：虚拟形象静态视频 + TTS 音色 + 自动字幕
- v1：接 HeyGem 真口播口型（形象/声音克隆，授权制）→ 定价上探 ¥29.9–99
- v2：多形象库、批量生成（接口化）、会员包月

## 安全注意（公开部署前）

- 给 `/api/trial` 加 IP 级限流（如 nginx limit_req），防滥用
- 卡密验证接口加失败次数限制，防爆破（当前 6–32 位大写字母数字格式已较难猜）
- 定期备份 `data.db`
