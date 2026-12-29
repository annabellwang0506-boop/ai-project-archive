/**
 * 危机沙盘 · Worker API
 * 静态资源走 ASSETS；/api/* 走这里。授权、订单、核销全部在服务端校验。
 */
const json=(o,st=200)=>new Response(JSON.stringify(o),{status:st,headers:{'content-type':'application/json;charset=utf-8','cache-control':'no-store','access-control-allow-origin':'*'}});
const enc=new TextEncoder();

const b64u=b=>btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const unb64u=s=>{s=s.replace(/-/g,'+').replace(/_/g,'/');const p=atob(s);const u=new Uint8Array(p.length);for(let i=0;i<p.length;i++)u[i]=p.charCodeAt(i);return u};

async function hmac(secret,msg){
  const k=await crypto.subtle.importKey('raw',enc.encode(secret),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  return b64u(await crypto.subtle.sign('HMAC',k,enc.encode(msg)));
}
async function signToken(env,payload){
  const body=b64u(enc.encode(JSON.stringify(payload)));
  return body+'.'+await hmac(env.LICENSE_SECRET||'dev-secret',body);
}
async function readToken(env,t){
  if(!t||!t.includes('.')) return null;
  const [body,sig]=t.split('.');
  const good=await hmac(env.LICENSE_SECRET||'dev-secret',body);
  if(sig!==good) return null;
  try{const p=JSON.parse(new TextDecoder().decode(unb64u(body)));
    if(p.e && new Date(p.e)<new Date()) return null;return p}catch(e){return null}
}
function newCode(){
  const A='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const g=n=>Array.from(crypto.getRandomValues(new Uint8Array(n))).map(b=>A[b%A.length]).join('');
  return 'CST-'+g(4)+'-'+g(4)+'-'+g(4);
}
function newOrder(){return 'ORD'+Date.now().toString(36).toUpperCase()+Math.floor(Math.random()*900+100)}
const DEFAULT_PLANS=[
  {id:'free',nm:'免费版',pp:'0',unit:'永久',cta:'当前可用',items:['推演 3 次','三套话术与评分','不可导出 PDF']},
  {id:'single',nm:'单次急救',pp:'299',unit:'/ 次',cta:'买一次',items:['1 份事件预案','1 次导出 PDF','有效期 30 天']},
  {id:'pro_m',nm:'专业版 · 月付',pp:'199',unit:'/ 月',cta:'按月订阅',items:['无限次推演','PDF 导出与归档','案例库 + 桌面推演','随时可停']},
  {id:'pro',nm:'专业版 · 年付',pp:'1,980',unit:'/ 年',hot:1,was:'2,388',cta:'按年订阅',items:['含月付全部','折合 165 元 / 月','省 408 元','优先响应']},
  {id:'team',nm:'团队版',pp:'9,800',unit:'/ 年 · 5 席',cta:'购买团队版',items:['含年付全部','5 个授权席位','共享案例库','季度复盘会']}
];
const AMT={single:299,pro_m:199,pro:1980,team:9800};
const DAYS={single:30,pro_m:31,pro:365,team:365};

async function handle(req,env,ctx){
  const u=new URL(req.url), p=u.pathname;
  if(!p.startsWith('/api/')) return null;
  if(req.method==='OPTIONS') return new Response(null,{headers:{'access-control-allow-origin':'*','access-control-allow-headers':'content-type,x-admin-key','access-control-allow-methods':'GET,POST,OPTIONS'}});
  const body=req.method==='POST'?await req.json().catch(()=>({})):{};

  // 公开配置
  if(p==='/api/config'){
    let cfg={};
    try{const r=await env.DB.prepare('SELECT k,v FROM config').all();(r.results||[]).forEach(x=>cfg[x.k]=x.v)}catch(e){}
    const plans=cfg.plans?JSON.parse(cfg.plans):DEFAULT_PLANS;
    return json({ok:true,plans,pay:cfg.pay?JSON.parse(cfg.pay):{
      method:'对公转账 / 微信收款',
      detail:'收款信息尚未配置。管理员可用 /api/admin/config 写入 pay 配置。',
      link:''
    }});
  }

  // 下单
  if(p==='/api/order'&&req.method==='POST'){
    const {plan,email}=body;
    if(!AMT[plan]) return json({ok:false,error:'bad_plan'},400);
    if(!email||String(email).length<4) return json({ok:false,error:'bad_email'},400);
    const id=newOrder();
    await env.DB.prepare('INSERT INTO orders (id,plan,email,amount,status,created_at) VALUES (?,?,?,?,?,?)')
      .bind(id,plan,String(email).slice(0,120),AMT[plan],'pending',new Date().toISOString()).run();
    let pay={};
    try{const r=await env.DB.prepare("SELECT v FROM config WHERE k='pay'").first();if(r)pay=JSON.parse(r.v)}catch(e){}
    return json({ok:true,order_id:id,amount:AMT[plan],pay});
  }
  // 用户声明已付款
  if(p==='/api/order/claim'&&req.method==='POST'){
    const {order_id}=body;
    await env.DB.prepare("UPDATE orders SET status='claimed' WHERE id=? AND status='pending'").bind(order_id).run();
    return json({ok:true});
  }
  // 查询订单
  if(p==='/api/order'&&req.method==='GET'){
    const id=u.searchParams.get('id');
    const r=await env.DB.prepare('SELECT id,plan,amount,status,code FROM orders WHERE id=?').bind(id).first();
    if(!r) return json({ok:false,error:'not_found'},404);
    return json({ok:true,...r});
  }
  // 激活授权码
  if(p==='/api/licence/activate'&&req.method==='POST'){
    const code=String(body.code||'').toUpperCase().trim();
    const r=await env.DB.prepare("SELECT * FROM licences WHERE code=? AND status='active'").bind(code).first();
    if(!r) return json({ok:false,error:'not_found'},404);
    if(r.expires_at&&new Date(r.expires_at)<new Date()) return json({ok:false,error:'expired'},400);
    const token=await signToken(env,{c:r.code,p:r.plan,m:r.email,e:r.expires_at});
    return json({ok:true,token,plan:r.plan,exp:r.expires_at,email:r.email});
  }
  // 校验 token
  if(p==='/api/licence/verify'){
    const t=u.searchParams.get('t');
    const d=await readToken(env,t);
    if(!d) return json({ok:true,valid:false});
    return json({ok:true,valid:true,plan:d.p,exp:d.e,email:d.m});
  }
  // 管理端：核销订单并签发授权码
  if(p==='/api/admin/issue'&&req.method==='POST'){
    if(req.headers.get('x-admin-key')!==(env.ADMIN_KEY||'change-me')) return json({ok:false,error:'forbidden'},403);
    const {order_id,days}=body;
    const o=await env.DB.prepare('SELECT * FROM orders WHERE id=?').bind(order_id).first();
    if(!o) return json({ok:false,error:'not_found'},404);
    if(o.code) return json({ok:true,code:o.code,duplicated:true});
    const code=newCode();
    const exp=new Date(Date.now()+(days||DAYS[o.plan]||365)*864e5).toISOString();
    await env.DB.prepare('INSERT INTO licences (code,plan,email,order_id,status,created_at,expires_at) VALUES (?,?,?,?,?,?,?)')
      .bind(code,o.plan,o.email,o.id,'active',new Date().toISOString(),exp).run();
    await env.DB.prepare("UPDATE orders SET status='paid',code=?,paid_at=? WHERE id=?").bind(code,new Date().toISOString(),o.id).run();
    return json({ok:true,code,plan:o.plan,expires_at:exp,email:o.email});
  }
  // 支付网关回调（HMAC 校验后自动签发）
  if(p==='/api/payment/webhook'&&req.method==='POST'){
    const sig=req.headers.get('x-sign')||'';
    const raw=JSON.stringify(body);
    if(sig!==await hmac(env.WEBHOOK_SECRET||'dev-hook',raw)) return json({ok:false,error:'bad_sign'},403);
    const o=await env.DB.prepare('SELECT * FROM orders WHERE id=?').bind(body.order_id).first();
    if(!o) return json({ok:false,error:'not_found'},404);
    if(o.code) return json({ok:true,code:o.code});
    const code=newCode();
    const exp=new Date(Date.now()+(DAYS[o.plan]||365)*864e5).toISOString();
    await env.DB.prepare('INSERT INTO licences (code,plan,email,order_id,status,created_at,expires_at) VALUES (?,?,?,?,?,?,?)')
      .bind(code,o.plan,o.email,o.id,'active',new Date().toISOString(),exp).run();
    await env.DB.prepare("UPDATE orders SET status='paid',code=?,paid_at=? WHERE id=?").bind(code,new Date().toISOString(),o.id).run();
    return json({ok:true,code});
  }
  // 管理端：写入公开配置（收款信息 / 套餐）
  if(p==='/api/admin/config'&&req.method==='POST'){
    if(req.headers.get('x-admin-key')!==(env.ADMIN_KEY||'change-me')) return json({ok:false,error:'forbidden'},403);
    for(const [k,v] of Object.entries(body)){
      await env.DB.prepare('INSERT INTO config (k,v) VALUES (?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v').bind(k,typeof v==='string'?v:JSON.stringify(v)).run();
    }
    return json({ok:true});
  }
  // 大模型代理
  if(p==='/api/llm'&&req.method==='POST'){
    const d=await readToken(env,body.token);
    if(!d) return json({ok:false,error:'licence_required'},403);
    if(!env.LLM_API_KEY) return json({ok:false,error:'llm_not_configured'},503);
    const base=(env.LLM_BASE_URL||'https://api.deepseek.com/v1').replace(/\/$/,'');
    const r=await fetch(base+'/chat/completions',{
      method:'POST',
      headers:{'content-type':'application/json','authorization':'Bearer '+env.LLM_API_KEY},
      body:JSON.stringify({model