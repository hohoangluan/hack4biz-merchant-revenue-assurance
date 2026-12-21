import test from 'node:test';
import assert from 'node:assert/strict';
import { narrative } from '../../src/frontend/public/js/views/owner-narrative.js';

test('plain Vietnamese text keeps line breaks and paragraphs, including CRLF', () => {
  for (const value of [undefined, null, ' \n ', {}, []]) assert.equal(narrative(value), '');
  const html = narrative('Đã nhận **215.000 ₫**.\r\nCòn chờ **J&T**.\r\n\r\nXem lại ngày mai.');
  assert.equal(html, '<div class="on-prose"><p class="on-text">Đã nhận <strong><span class="rb-sum">215.000 ₫</span></strong>.' +
    '<br>Còn chờ <strong>J&amp;T</strong>.</p><p class="on-text">Xem lại ngày mai.</p></div>');
});

test('agent can choose arbitrary headings, numbered steps, bullets and quoted notes', () => {
  const html = narrative([
    '# Tóm tắt', '## Kênh nào thu nhanh?', 'Nên **giữ** kênh đang dùng.',
    '### Xác minh trước khi đổi', '1. Xem phí', '2) Xem lịch', '- Tại quầy', '+ Website',
    '* **Đơn mới**', '• Đơn cũ', '> Dựa trên 5 đơn.', '> Chưa có báo giá.', '4. Hỏi thêm',
  ].join('\n'));
  assert.match(html, /<h3 class="on-heading">Kênh nào thu nhanh\?<\/h3>/);
  assert.match(html, /<h4 class="on-heading">Xác minh trước khi đổi<\/h4>/);
  assert.ok(html.includes('<ol><li>Xem phí</li><li>Xem lịch</li></ol><ul><li>Tại quầy</li>'));
  assert.ok(html.includes('<li><strong>Đơn mới</strong></li><li>Đơn cũ</li></ul>'));
  assert.ok(html.includes('<blockquote>Dựa trên 5 đơn.<br>Chưa có báo giá.</blockquote>'));
  assert.ok(html.includes('<ol start="4"><li>Hỏi thêm</li></ol>'));
});

test('tables require a delimiter and keep mismatched rows visible without swallowing later text', () => {
  for (const edge of ['', '|']) {
    const html = narrative(['So sánh', edge + 'Kênh | Phí' + edge, edge + ':--- | ---:' + edge,
      edge + 'QR | **1,2%**' + edge, 'Sai | số | cột', '', 'Còn tiếp'].join('\n'));
    assert.match(html, /class="on-table" tabindex="0" role="region"/);
    assert.ok(html.includes('<th scope="col">Kênh</th><th scope="col">Phí</th>'));
    assert.ok(html.includes('<td>QR</td><td><strong>1,2%</strong></td>'));
    assert.ok(html.includes('Sai | số | cột</p><p class="on-text">Còn tiếp</p>'));
  }
  assert.doesNotMatch(narrative('Chọn A | B\nĐang chờ | Không rõ'), /<table>/);
});

test('all block types escape untrusted text, including links and markup nested in bold', () => {
  const attack = '<img src=x onerror="alert(1)"><script>alert(2)</script>';
  const html = narrative(['# ' + attack, '1. **' + attack + '**', '> ' + attack, '[Mở](javascript:alert(1))',
    '![' + attack + '](https://example.org)', attack + '| B', '--- | ---', 'A | ' + attack,
    '</td><a href="evil">X</a>', '**chưa đóng', '&lt;script&gt;'].join('\n'));
  assert.doesNotMatch(html, /<(?:img|script|a|iframe|svg)\b|\shref="|\ssrc="/i);
  assert.equal(html.match(/&lt;img/g)?.length, 6);
  assert.ok(html.includes('&quot;alert(1)&quot;') && html.includes('&amp;lt;script&amp;gt;'));
  assert.ok(html.includes('**chưa đóng'));
  assert.ok(html.includes('[Mở](javascript:alert(1))'));
});
