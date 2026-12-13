"""Replay bound demo outcome evidence against the running sandbox API."""
import argparse
import json
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('merchant_id')
    parser.add_argument('case_key')
    parser.add_argument('--principal', required=True)
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    payload = json.dumps(dict(merchant_id=args.merchant_id, case_key=args.case_key)).encode()
    request = Request(f'http://127.0.0.1:{args.port}/api/demo/post-cutoff', payload,
                      {'Content-Type': 'application/json', 'X-Finora-Principal': args.principal}, method='POST')
    with urlopen(request, timeout=30) as response:
        print(json.dumps(json.load(response), indent=2))


if __name__ == '__main__':
    main()
