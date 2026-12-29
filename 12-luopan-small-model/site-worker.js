const SYSTEM_PROMPT = (platform) => `你是资深传播学顾问，为社交媒体内容做发布前评估。评分必须严格、可解释，不做老好人。
评估五维（各 0-100）：frame 议题框架、emo 情绪唤起、social 社交货币、fit 平台适配、trust 信任结构。
平台机制：${platform}。
只输出 JSON：{"total":0-100,"verdict":"可以发|改两处再发|建议重写|换选题","verdict_reason":"30字内","percentile":0-100,"dims":{"frame":{"score":0,"rationale":"40字内"},"emo":{},"social":{},"fit":{},"trust":{}},"suggestions":[{"dim":"frame|emo|social|fit|trust","head":"问题概括","before":"原文片段","after":"改后示例"}],"title_variants":[{"title":"变体标题","angle":"切入角度"}]}
suggestions 2-4 条按影响排序；title_variants 3 个不同角度。`;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/score' && request.method === 'POST') return handleScore(request, env);
    if (url.pathname === '/api/rewrite' && request.method === 'POST') return handleRewrite(request, env);
    return env.ASSETS.fetch(request);
  }
};

function json(obj, status, headers) {
  return new Response(JSON.stringify(obj), { status, headers });
}

async function checkQuota(env, device, prefix, limit) {
  const day = new Date().toISOString().slice(0, 10);
  const key = prefix ? prefix + '|' + device : device;
  const row = await env.DB.prepare('SELECT count FROM usage WHERE device=?1 AND day=?2').bind(key, day).first();
  const used = row ? row.count : 0;
  if (used >= limit) return { ok: false, used };
  return { ok: true, used, day, key };
}

async function bumpQuota(env, key, day) {
  await env.DB.prepare('INSERT INTO usage (device, day, count) VALUES (?1, ?2, 1) ON CONFLICT(device, day) DO UPDATE SET count = count + 1')
    .bind(key, day).run();
}

async function callLLM(env, messages) {
  const upstream = await fetch(env.SERVER_LLM_BASE_URL + '/chat/completions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + env.SERVER_LLM_KEY },
    body: JSON.stringify({ model: env.SERVER_LLM_MODEL, temperature: 0.3, response_format: { type: 'json_object' }, messages })
  });
  if (!upstream.ok) {
    const t = await upstream.text().catch(() => '');
    throw new Error('模型调用失败 ' + upstream.status + '：' + t.slice(0, 120));
  }
  const data = await upstream.json();
  return data.choices[0].message.content;
}

async function handleScore(request, env) {
  try {
    if (!env.SERVER_LLM_KEY) return json({ error: '免费额度未开通（服务端未配置模型）' }, 503, {});
    const { platform, title, body, device } = await request.json();
    if (!platform || (!title && !body)) return json({ error: '缺少内容' }, 400, {});
    const limit = parseInt(env.FREE_DAILY_LIMIT || '5', 10);
    const dev = String(device || '').slice(0, 64);
    const q = await checkQuota(env, dev, '', limit);
    if (!q.ok) return json({ code: 'quota', error: '今日免费评分额度已用完' }, 429, {});
    const content = await callLLM(env, [
      { role: 'system', content: SYSTEM_PROMPT(platform) },
      { role: 'user', content: `平台：${platform}\n标题：${title || '（无）'}\n正文：\n${body}` }
    ]);
    await bumpQuota(env, q.key, q.day);
    return json({ content, remaining: Math.max(0, limit - q.used - 1) }, 200, {});
  } catch (e) {
    return json({ error: '服务异常：' + (e.message || e) }, 500, {});
  }
}

async function handleRewrite(request, env) {
  try {
    if (!env.SERVER_LLM_KEY) return json({ error: '免费额度未开通（服务端未配置模型）' }, 503, {});
    const { platform, title, body, weakDims, suggestions, device } = await request.json();
    if (!platform || (!title && !body)) return json({ error: '缺少内容' }, 400, {});
    const limit = parseInt(env.FREE_REWRITE_LIMIT || '2', 10);
    const dev = String(device || '').slice(0, 64);
    const q = await checkQuota(env, dev, 'rw', limit);
    if (!q.ok) return json({ code: 'quota', error: '今日免费改写额度已用完' }, 429, {});
    const sugg = (suggestions || []).map(s => '- ' + (s.head || '') + '：' + (s.before || '') + ' → ' + (s.after || '')).join('\n') || '（无）';
    const content = await callLLM(env, [
      { role: 'system', content: `你是资深内容编辑。按给定的弱项维度和修改建议，重写这篇社交媒体内容：保持原意和作者口吻，只做手术式修改，不要扩写成软文。平台：${platform}。只输出 JSON：{"title":"新标题","body":"新正文","changes":["改了什么，为什么"]}` },
      { role: 'user', content: `弱项：${(weakDims || []).join('、')}\n建议：\n${sugg}\n\n原标题：${title}\n原正文：\n${body}` }
    ]);
    await bumpQuota(env, q.key, q.day);
    return json({ content, remaining: Math.max(0, limit - q.used - 1) }, 200, {});
  } catch (e) {
    return json({ error: '服务异常：' + (e.message || e) }, 500, {});
  }
}
