const tabs = [...document.querySelectorAll('[data-tab]')];
const volumeSelect = document.querySelector('#volume-select');
const chapterSelect = document.querySelector('#chapter-select');
const chapterLabel = document.querySelector('label[for="chapter-select"]');
const title = document.querySelector('#title');
const article = document.querySelector('article');
const pagination = document.querySelector('#pagination');
const listen = document.querySelector('.listen');
const audio = document.querySelector('#audio');
const rate = document.querySelector('#rate');
const status = document.querySelector('#status');
let request = 0;

function stopAudio() {
  audio.pause();
  audio.removeAttribute('src');
  audio.load();
  status.textContent = '';
}

function updateSpeed() {
  const speed = Number(rate.value);
  audio.defaultPlaybackRate = speed;
  audio.playbackRate = speed;
}

rate.onchange = updateSpeed;
audio.onerror = () => {
  if (audio.hasAttribute('src')) status.textContent = '音频暂时无法播放，请刷新页面重试。';
};
window.addEventListener('pagehide', () => audio.pause());

function plain(line) {
  return line.replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/\*\*|\x60/g, '');
}

function render(text, prose) {
  article.replaceChildren();
  for (const block of text.trim().split(/\n\s*\n/)) {
    if (prose) {
      const paragraph = document.createElement('p');
      paragraph.textContent = block;
      article.append(paragraph);
      continue;
    }
    const lines = block.split('\n');
    let table;
    for (const line of lines) {
      if (/^\s*\|/.test(line)) {
        const cells = line.trim().slice(1).replace(/\|$/, '').split('|').map(cell => cell.trim());
        if (cells.every(cell => /^:?-+:?$/.test(cell))) continue;
        if (!table) {
          const wrapper = document.createElement('div');
          wrapper.className = 'table';
          table = document.createElement('table');
          wrapper.append(table);
          article.append(wrapper);
        }
        const first = table.rows.length === 0;
        const row = table.insertRow();
        for (const cell of cells) {
          const field = document.createElement(first ? 'th' : 'td');
          field.textContent = plain(cell);
          row.append(field);
        }
        continue;
      }
      table = undefined;
      if (/^\s*-{3,}\s*$/.test(line)) continue;
      const tag = /^#{1,3} /.test(line) ? 'h2' : /^#{4,6} /.test(line) ? 'h3' : line.startsWith('>') ? 'blockquote' : 'p';
      const element = document.createElement(tag);
      element.textContent = plain(line.replace(/^(?:#{1,6}|>)\s+/, '').replace(/^[-*] /, '• '));
      article.append(element);
    }
  }
}

function link(group, id) {
  const hash = id ? group + '/' + id : group;
  if (location.hash === '#' + hash) return;
  location.hash = hash;
}

function catalogButton(label, action) {
  const button = document.createElement('button');
  button.textContent = label;
  button.onclick = action;
  return button;
}

async function show() {
  const currentRequest = ++request;
  stopAudio();
  const [selected, id] = location.hash.slice(1).split('/');
  const group = Object.hasOwn(catalog, selected) ? selected : 'prose';
  const items = catalog[group];
  const index = Math.max(0, items.findIndex(item => item.id === id));
  const item = items[index];
  for (const tab of tabs) tab.setAttribute('aria-pressed', String(tab.dataset.tab === group));
  updateDirectory(group, item);
  window.scrollTo(0, 0);
  title.textContent = item.title;
  document.title = item.title + ' | 崖边戍卒';
  article.textContent = '正在加载…';
  listen.hidden = true;
  pagination.replaceChildren();
  try {
    const response = await fetch('texts/' + item.id + '.txt?v=' + item.revision);
    if (!response.ok) throw new Error('Text unavailable');
    const text = await response.text();
    if (currentRequest !== request) return;
    render(text, group === 'prose');
    if (item.hasAudio) {
      audio.src = 'audio/' + item.id + '.mp3?v=' + item.revision;
      updateSpeed();
      listen.hidden = false;
    }
    if (items[index - 1]) pagination.append(catalogButton(group === 'prose' ? '上一章' : '上一卷', () => link(group, items[index - 1].id)));
    if (items[index + 1]) pagination.append(catalogButton(group === 'prose' ? '下一章' : '下一卷', () => link(group, items[index + 1].id)));
  } catch {
    if (currentRequest !== request) return;
    article.textContent = '本篇暂时无法加载。';
    article.append(catalogButton('重试', show));
  }
}

function volumeNumber(item) {
  return item.id.split('-')[1];
}

function updateDirectory(group, selected) {
  const volume = volumeNumber(selected);
  const isProse = group === 'prose';
  const volumes = isProse
    ? catalog.volumes.filter(item => catalog.prose.some(chapter => volumeNumber(chapter) === volumeNumber(item)))
    : catalog[group];
  volumeSelect.replaceChildren(...volumes.map(item =>
    new Option(item.title.replace('章大纲：', '：'), volumeNumber(item))));
  volumeSelect.value = volume;
  volumeSelect.onchange = () => {
    const target = catalog[group].find(item => volumeNumber(item) === volumeSelect.value);
    if (target) link(group, target.id);
  };
  chapterLabel.hidden = !isProse;
  chapterSelect.hidden = !isProse;
  if (isProse) {
    const chapters = catalog.prose.filter(item => volumeNumber(item) === volume);
    chapterSelect.replaceChildren(...chapters.map(item =>
      new Option(item.title.split(' · ').slice(1).join(' · '), item.id)));
    chapterSelect.value = selected.id;
    chapterSelect.onchange = () => link(group, chapterSelect.value);
  }
}

for (const tab of tabs) tab.onclick = () => link(tab.dataset.tab);
window.addEventListener('hashchange', show);
show();
