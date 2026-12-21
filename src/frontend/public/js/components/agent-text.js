import { esc } from '../views/owner-ui.js';

// A model can name a style and an exact substring, never a tag, URL or CSS rule.
const styles = {
  strong:['strong','ai-strong'], risk:['strong','ai-risk'],
  note:['em','ai-note'], highlight:['mark','ai-highlight'],
};
const currency = /(?<![\d.,])(\d{1,3}(?:[. \u00a0\u202f]\d{3})+|\d+)[ \u00a0\u202f]*(?:đồng|đ|₫|VND)(?![\p{L}\p{N}])/giu;
export const mentionsAmount = (text, amount) => Number.isSafeInteger(amount) &&
  Array.from(text.matchAll(currency)).some(m => Number(m[1].replace(/\D/g,'')) === amount);

function annotation(text, field, emphasis) {
  if (!field || !Array.isArray(emphasis) || emphasis.length > 4) return null;
  for (const mark of emphasis) {
    if (mark?.field !== field || typeof mark.text !== 'string' || !mark.text.trim() || mark.text.length > 65 ||
        (mark.style === 'risk' && !['current_title','current','current_effect','tradeoff'].includes(field)) ||
        typeof mark.style !== 'string' || !Object.hasOwn(styles,mark.style)) continue;
    const start = text.indexOf(mark.text), end = start + mark.text.length;
    if (start < 0 || start !== text.lastIndexOf(mark.text)) continue;
    const [tag, cls] = styles[mark.style];
    return {start,end,tag,cls};
  }
  return null;
}

// Render from offsets in the original string, before escaping. Keep an amount
// and its currency on one line, even if only the digits received emphasis.
export function agentText(value, field, emphasis) {
  const text = String(value ?? '');
  const mark = annotation(text,field,emphasis);
  const slice = (start,end,insideCurrency = false) => {
    if (!mark || mark.end <= start || mark.start >= end) return esc(text.slice(start,end));
    const left = Math.max(start,mark.start), right = Math.min(end,mark.end);
    const marked = esc(text.slice(left,right));
    const content = insideCurrency ? marked : marked.replace(currency, '<span class="rb-sum">$&</span>');
    return esc(text.slice(start,left)) + `<${mark.tag} class="${mark.cls}">${content}</${mark.tag}>` +
      esc(text.slice(right,end));
  };
  let html = '', at = 0;
  for (const match of text.matchAll(currency)) {
    const start = match.index, end = start + match[0].length;
    if (mark && mark.start <= start && end <= mark.end) continue;
    html += slice(at,start) + `<span class="rb-sum">${slice(start,end,true)}</span>`;
    at = end;
  }
  return html + slice(at,text.length);
}

export const planText = (plan,field) => agentText(plan[field],field,plan.emphasis);

export function agentList(items) {
  return Array.isArray(items) && items.length ? `<ul class="ai-list">${items.map(item => `<li>${agentText(item)}</li>`).join('')}</ul>` : '';
}
