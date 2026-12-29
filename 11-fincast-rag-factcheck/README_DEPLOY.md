# 核衡 FinVerify · 云主机部署指南

> 目标环境：Ubuntu 22.04 / 24.04 x86_64，1C2G 起步（2C4G 推荐，核验为 CPU 密集）
> 与沙箱环境的 5 处差异已写入对应文件，标注为【改动】

## 0. 前置

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip git curl
# pm2（需要 Node 18+；若无：curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash - && sudo apt install -y nodejs）
sudo npm install -g pm2
```

## 1. 代码与数据上机

```bash
sudo useradd -m -s /bin/bash finverify && sudo su - finverify
git clone <你的私有仓库> ~/finverify        # 或 scp exp1_fincast.zip 上传后解压到 ~/finverify
cd ~/finverify
```

【改动 1】沙箱里 factcards 与代码同目录；生产建议把数据目录外置，便于不重启更新披露源：

```bash
sudo mkdir -p /var/lib/finverify/factcards
sudo chown finverify: /var/lib/finverify/factcards
cp data/factcards/*.json /var/lib/finverify/factcards/
```

【改动 2】`server/app.py` 顶部支持环境变量覆盖数据目录（代码已含回退逻辑）：

```bash
# deploy/start-prod.sh 中已设置
export FINVERIFY_CARDS_DIR=/var/lib/finverify/factcards
```

## 2. Python 环境

```bash
cd ~/finverify
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt        # 锁定版本，勿用沙箱的全局包
```

## 3. 启动（pm2 生产配置）

【改动 3】不用沙箱的 `start.sh`（它在项目目录里硬编码路径、无 worker、pm2 直接 `--interpreter bash` 包装）。生产改用：

```bash
mkdir -p logs
pm2 start deploy/ecosystem.config.js --env production
pm2 save
pm2 startup systemd        # 按输出提示执行 sudo 命令 → 开机自启
curl -s http://127.0.0.1:8000/health
```

要点（都写在 `deploy/ecosystem.config.js` 里）：
- **监听 127.0.0.1 而非 0.0.0.0**【改动 4】：沙箱靠平台网关暴露；生产必须由 Nginx 反代对外，uvicorn 不直接吃公网流量
- `--workers 2`：多核核验；`--proxy-headers --forwarded-allow-ips 127.0.0.1`：信任 Nginx 传来的真实 IP
- `max_memory_restart 512M`：pdfplumber 等依赖内存抖动的保险丝

## 4. Nginx 反代 + HTTPS

```bash
sudo apt install -y nginx certbot python3-certbot-nginx
sudo cp deploy/nginx-finverify.conf /etc/nginx/sites-available/finverify
sudo ln -s /etc/nginx/sites-available/finverify /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d finverify.example.com     # 【改动 5】HTTPS 必配，金融客户硬要求
```

## 5. 验收清单（每条都要过）

```bash
curl -s https://finverify.example.com/health                      # {"status":"ok","factcards":14}
curl -s https://finverify.example.com/v1/factcards | head         # 14 家清单
# 注入幻觉回归（必须捕获 62.35 / 45.2 两条候选）：
curl -s -X POST https://finverify.example.com/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"article":"恒瑞医药（600276）2026年半年报：营业收入154.56亿元，同比下降1.94%。公司研发投入62.35亿元，同比增长45.2%。"}'
pm2 ls            # finverify online，↺ 重启次数为 0
pm2 logs finverify --lines 20    # 确认 out/err 日志在 logs/ 落盘
```

## 6. 日常运维

| 操作 | 命令 |
|---|---|
| 更新披露源（不重启） | 往 `/var/lib/finverify/factcards/` 放新 JSON → `pm2 restart finverify`（当前为启动时全量加载） |
| 看实时日志 | `pm2 logs finverify` |
| 版本发布 | `git pull && .venv/bin/pip install -r requirements.txt && pm2 restart finverify` |
| 回滚 | `git checkout <上个tag> && pm2 restart finverify` |

## 7. 安全基线

- 主机防火墙只放 22/80/443：`sudo ufw allow 22,80,443/tcp && sudo ufw enable`
- 服务以独立用户 `finverify` 运行，无 sudo 权限
- 若 API 对外商用：在 Nginx 层加 rate limit（`limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;`），并加 API Key 中间件（代码预留位：`server/app.py` 的依赖注入处）
