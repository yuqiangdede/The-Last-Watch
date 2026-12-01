# 断点恢复说明：ChatGPT「小说开发」逐章提交

- 目标：第1—181章，每章在 ChatGPT 项目「小说开发」新建聊天独立提交完整审查模板，间隔 ≥10 分钟。
- 模板：同目录 `模板-正文审查.md`，其中 `{{N}}` 替换为目标章号。
- 提交方式（Playwright MCP）：打开 `https://chatgpt.com/g/g-p-6add4c8768848191a3c5f59622137a7a/project`，模板文本存于该 origin 的 localStorage 键 `dsh_review_template_v1`；点击 `.ProseMirror[contenteditable=true]`，`page.keyboard.insertText(模板)`，回车提交；等待 URL 出现 /c/<uuid>，确认“停止”按钮存在（生成中）且无“上限/稍后再试”等报错。
- 台账：`提交台账.md`（每章一行，含时间、对话标题、对话链接、状态）。
- 恢复：读取台账最后一行章号 N，等待距该行提交时间满 10 分钟后，提交第 N+1 章。

## 已验证的提交片段（Playwright run_code_unsafe）

```js
async (page) => {
  const N = 本行章号;
  await page.goto('https://chatgpt.com/g/g-p-6add4c8768848191a3c5f59622137a7a/project');
  const ed = page.locator('.ProseMirror[contenteditable="true"]').first();
  await ed.waitFor({ timeout: 90000 });
  const t = await page.evaluate(n => localStorage.getItem('dsh_review_template_v1').replace('{{N}}', String(n)), N);
  await ed.click();
  await page.keyboard.insertText(t);
  await page.waitForTimeout(800);
  await page.keyboard.press('Enter');
  for (let i = 0; i < 60 && !/\/c\//.test(page.url()); i++) await page.waitForTimeout(1000);
  for (let i = 0; i < 30; i++) { const u = page.url(); const ti = await page.title(); if (/\/c\/[0-9a-f]{8}-[0-9a-f]{4}-/.test(u) && ti.length < 40) break; await page.waitForTimeout(1000); }
  return await page.evaluate(() => { const txt = (document.querySelector('main') || document.body).innerText; return { id: (location.pathname.split('/c/')[1] || '').slice(0, 8), stop: !!document.querySelector('button[aria-label*="停止"]'), bad: ['上限','稍后再试','Something went wrong','无法发送'].filter(k => txt.includes(k)) }; });
}
```
