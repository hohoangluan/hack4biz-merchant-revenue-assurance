"""Replay bound demo outcome evidence against the running sandbox API."""
import argparse
import json
from urllib.request import HTTPCookieProcessor, Request, build_opener


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('merchant_id')
    parser.add_argument('case_key')
    parser.add_argument('--principal', required=True)
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    client = build_opener(HTTPCookieProcessor())
    login = Request(f'http://127.0.0.1:{args.port}/api/session', json.dumps({'account_id': args.principal}).encode(),
                    {'Content-Type': 'application/json'})
    with client.open(login, timeout=10):
        pass
    payload = json.dumps(dict(merchant_id=args.merchant_id, case_key=args.case_key)).encode()
    request = Request(f'http://127.0.0.1:{args.port}/api/demo/post-cutoff', payload,
                      {'Content-Type': 'application/json'}, method='POST')
    with client.open(request, timeout=30) as response:
        print(json.dumps(json.load(response), indent=2))


if __name__ == '__main__':
    main()
