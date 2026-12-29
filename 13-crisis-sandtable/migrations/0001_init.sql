CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY, plan TEXT NOT NULL, email TEXT NOT NULL, amount INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending', code TEXT, note TEXT,
  created_at TEXT NOT NULL, paid_at TEXT
);
CREATE TABLE IF NOT EXISTS licences (
  code TEXT PRIMARY KEY, plan TEXT NOT NULL, email TEXT, order_id TEXT,
  status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL, expires_at TEXT
);
CREATE TABLE IF NOT EXISTS config (k TEXT PRIMARY KEY, v TEXT NOT NULL);
INSERT INTO config (k,v) VALUES
 ('pay','{"method":"对公转账 / 微信收款","detail":"【待填写】户名：____  账号：____  开户行：____\\n或替换为在线支付链接","link":""}')
ON CONFLICT(k) DO NOTHING;