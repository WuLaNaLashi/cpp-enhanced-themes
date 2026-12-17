// CDP 截图：连接 VS Code 独立实例，等 clangd 索引后截取 workbench
// 用法：node cdp-shot.js <cdp-url> <输出.png> [语义等待毫秒]
const path = require('path');
const pwDir = process.env.PWCORE;
const { chromium } = require(pwDir ? path.join(pwDir, 'playwright-core') : 'playwright-core');

async function waitReady(url, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try {
      const r = await fetch(url + '/json/version');
      if (r.ok) return;
    } catch {}
    await new Promise(r => setTimeout(r, 1000));
  }
  throw new Error('CDP 端口 90 秒未就绪');
}

(async () => {
  const [, , cdp, out, waitStr] = process.argv;
  const waitMs = +(waitStr || 15000);
  await waitReady(cdp, 90000);
  const browser = await chromium.connectOverCDP(cdp);

  let page;
  for (let i = 0; i < 30; i++) {
    const pages = browser.contexts().flatMap(c => c.pages());
    page = pages.find(p => p.url().includes('workbench')) || pages[0];
    if (page) {
      const title = await page.title().catch(() => '');
      if (title) break;
    }
    await new Promise(r => setTimeout(r, 2000));
  }
  if (!page) throw new Error('未找到 workbench 页面');

  // 关首启弹窗（Copilot 登录等）：点「Continue without Signing In」，再 Escape 兜底
  try {
    await page.getByText('Continue without Signing In').click({ timeout: 4000 });
    await page.waitForTimeout(1500);
  } catch {}
  await page.keyboard.press('Escape').catch(() => {});
  await page.waitForTimeout(500);
  // 清空通知气泡（clangd 迁移提示等）
  try {
    await page.locator('[aria-label*="Clear All Notifications"], [title*="Clear All Notifications"]').first()
      .click({ timeout: 3000 });
    await page.waitForTimeout(800);
  } catch {}
  // 关闭右侧副边栏/多余编辑器组（关 AI 功能后的空壳）
  for (const sel of [
    '[aria-label="Close Secondary Side Bar"]',
    '[title="Close Secondary Side Bar"]',
    '[aria-label="Close Group"]',
    '[title="Close Group"]',
  ]) {
    try {
      const b = page.locator(sel).last();
      if (await b.count()) await b.click({ timeout: 1500 });
    } catch {}
  }
  await page.waitForTimeout(1000);

  await page.waitForTimeout(waitMs); // clangd 索引 + 语义 token 渲染

  // clangd 生效验证：读取枚举成员 Idle 的计算色。增强版断言专属槽位色
  // （Nord #EBCB8B / VA #9CDCFE，色板确定值）；原版只记录实际色供对照
  const probeId = process.argv[6] || 'Idle';
  const probe = await page.evaluate(id => {
    const spans = [...document.querySelectorAll('.view-lines span')];
    const colors = spans
      .filter(s => s.textContent.trim().includes(id))
      .map(s => getComputedStyle(s).color);
    const sb = document.querySelector('.statusbar');
    return { colors, clangd: sb ? sb.textContent.includes('clangd') : false };
  }, probeId);
  console.log(`${probeId} 实际色:`, JSON.stringify(probe.colors), '| 状态栏含 clangd:', probe.clangd);

  // 先截图再断言：断言失败时也留下现场图便于排查
  await page.screenshot({ path: out });

  const want = process.argv[5];
  if (want) {
    if (!probe.colors.some(c => c === want)) {
      throw new Error(`语义色验证失败：${probeId} 期望 ${want}，实际 ${JSON.stringify(probe.colors)}——clangd 未生效或主题未应用，截图作废`);
    }
    console.log('语义色验证 PASS:', want);
  }
  await page.screenshot({ path: out });
  console.log('shot saved:', out);
  await browser.close().catch(() => {});
  process.exit(0);
})().catch(e => {
  console.error(e.message || e);
  process.exit(1);
});
