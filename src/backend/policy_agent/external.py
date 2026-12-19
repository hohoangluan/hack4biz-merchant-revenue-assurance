"""S09 public retrieval. The only network input is a code in this static registry."""
from __future__ import annotations

from html.parser import HTMLParser
from http.client import HTTPSConnection, HTTPException
from time import monotonic
from urllib.parse import urlsplit
from threading import Lock

SITES = (
    dict(id='ghn-terms', provider_code='GHN', title='GHN · Điều khoản sử dụng',
         url='https://ghn.vn/pages/dieu-khoan-su-dung-ghn'),
    dict(id='ghn-compensation', provider_code='GHN', title='GHN · Chính sách bồi thường',
         url='https://ghn.vn/pages/chinh-sach-boi-thuong-cua-ghn-moi'),
    dict(id='ghtk-faq', provider_code='GHTK', title='GHTK · Câu hỏi thường gặp',
         url='https://ghtk.vn/hoi-dap/'),
)
_LOCKS = {site['id']: Lock() for site in SITES}
_CACHE = {}


class SourceUnavailable(Exception):
    pass


class _VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'nav', 'footer', 'noscript', 'svg', 'template'):
            self.skip += 1
        if not self.skip and tag in ('p', 'div', 'li', 'h1', 'h2', 'h3', 'h4', 'br', 'tr'):
            self.lines.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'nav', 'footer', 'noscript', 'svg', 'template'):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.lines.append(data)


def _fetch(site):
    url = urlsplit(site['url'])
    conn = HTTPSConnection(url.hostname, timeout=8)
    try:
        conn.request('GET', url.path, headers={'Accept': 'text/html', 'User-Agent': 'FinoraPolicyReader/1.0'})
        response = conn.getresponse()
        if response.status != 200 or response.headers.get_content_type() != 'text/html':
            raise SourceUnavailable()
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise SourceUnavailable()
        reader = _VisibleText()
        reader.feed(raw.decode('utf-8'))
        reader.close()
        text = '\n'.join(line for line in (' '.join(line.split()) for line in ''.join(reader.lines).splitlines())
                         if line)
        if not 100 <= len(text) <= 200_000:
            raise SourceUnavailable()
        return text
    except (OSError, HTTPException, UnicodeError, ValueError) as exc:
        raise SourceUnavailable() from exc
    finally:
        conn.close()


def lookup(provider, external_id):
    site = next((s for s in SITES if s['id'] == external_id and s['provider_code'] == provider), None)
    if not site:
        raise ValueError('unknown official source for this provider')
    with _LOCKS[site['id']]:
        cached = _CACHE.get(site['id'])
        if not cached or monotonic() - cached[0] >= 300:
            cached = (monotonic(), _fetch(site))
            _CACHE[site['id']] = cached
        return site, cached[1]
