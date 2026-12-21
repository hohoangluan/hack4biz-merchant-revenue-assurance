import { agentText } from '../components/agent-text.js';

// Only the renderer creates tags. HTML, URLs and unsupported syntax remain text.
const inline = text => agentText(text).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
const heading = /^(#{1,6})\s+(.+)$/;
const bullet = /^(?:[-+*•]|(\d{1,9})[.)])\s+(.+)$/;

function cells(line) {
  if (!line?.includes('|')) return [];
  return line.replace(/^\||\|$/g, '').split('|').map(cell => cell.trim());
}

function tableHeader(line, next) {
  const columns = cells(next);
  if (columns.length < 2 || !columns.every(cell => /^:?-{3,}:?$/.test(cell))) return null;
  const titles = cells(line);
  return titles.length === columns.length ? titles : null;
}

function table(titles, rows) {
  const head = titles.map(title => '<th scope="col">' + inline(title) + '</th>').join('');
  const body = rows.map(values =>
    '<tr>' + values.map(value => '<td>' + inline(value) + '</td>').join('') + '</tr>').join('');
  return '<div class="on-table" tabindex="0" role="region" aria-label="Bảng số liệu">' +
    '<table><thead><tr>' + head + '</tr></thead><tbody>' + body + '</tbody></table></div>';
}

export function narrative(text) {
  if (typeof text !== 'string' || !text.trim()) return '';
  const lines = text.split(/\r\n?|\n/).map(line => line.trim());
  const blocks = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i++];
    if (!line) continue;
    const title = heading.exec(line);
    if (title) {
      const tag = title[1].length <= 2 ? 'h3' : 'h4';
      blocks.push('<' + tag + ' class="on-heading">' + inline(title[2]) + '</' + tag + '>');
      continue;
    }
    const titles = tableHeader(line, lines[i]);
    if (titles) {
      i++;
      const rows = [];
      while (i < lines.length) {
        const values = cells(lines[i]);
        if (values.length !== titles.length) break;
        rows.push(values);
        i++;
      }
      blocks.push(table(titles, rows));
      continue;
    }
    const first = bullet.exec(line);
    if (first) {
      const tag = first[1] ? 'ol' : 'ul';
      const start = first[1] && first[1] !== '1' ? ' start="' + Number(first[1]) + '"' : '';
      const items = [first[2]];
      while (i < lines.length) {
        const next = bullet.exec(lines[i]);
        if (!next || Boolean(next[1]) !== Boolean(first[1])) break;
        items.push(next[2]);
        i++;
      }
      blocks.push('<' + tag + start + '>' + items.map(item => '<li>' + inline(item) + '</li>').join('') + '</' + tag + '>');
      continue;
    }
    if (line.startsWith('>')) {
      const quote = [line.slice(1).trim()];
      while (lines[i]?.startsWith('>')) quote.push(lines[i++].slice(1).trim());
      blocks.push('<blockquote>' + quote.map(inline).join('<br>') + '</blockquote>');
      continue;
    }
    const paragraph = [line];
    while (lines[i] && !heading.test(lines[i]) && !bullet.test(lines[i]) &&
      !lines[i].startsWith('>') && !tableHeader(lines[i], lines[i + 1])) {
      paragraph.push(lines[i++]);
    }
    blocks.push('<p class="on-text">' + paragraph.map(inline).join('<br>') + '</p>');
  }
  return '<div class="on-prose">' + blocks.join('') + '</div>';
}
