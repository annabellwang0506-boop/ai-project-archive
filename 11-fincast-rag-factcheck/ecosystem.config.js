// 核衡 FinVerify · pm2 生产配置
// 用法（在项目根目录）：
//   pm2 start deploy/ecosystem.config.js --env production
//   pm2 save && pm2 startup        # 开机自启（执行其输出的 systemd 命令）
module.exports = {
  apps: [
    {
      name: "finverify",
      // 与沙箱不同：生产环境不经过 bash 脚本，直接管理 uvicorn 进程
      // （pm2 直接持有 python 进程，信号传递与日志归集更可靠）
      script: "./.venv/bin/python",
      args: "-m uvicorn server.app:app --host 127.0.0.1 --port 8000 --workers 2 --proxy-headers --forwarded-allow-ips 127.0.0.1",
      cwd: __dirname + "/..",
      instances: 1,            // uvicorn 自带 --workers 2，pm2 只管 1 个主进程
      exec_mode: "fork",
      env_production: {
        PYTHONUNBUFFERED: "1",
        FINVERIFY_ENV: "production",
      },
      max_memory_restart: "512M",
      // 与沙箱差异：生产加日志文件与时间戳
      out_file: "./logs/finverify.out.log",
      error_file: "./logs/finverify.err.log",
      merge_logs: true,
      log_date_format: "YYYY-MM-DD HH:mm:ss",
      autorestart: true,
      max_restarts: 10,
      restart_delay: 5000,
    },
  ],
};
