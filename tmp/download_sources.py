import urllib.request
from pathlib import Path

base = Path(__file__).resolve().parents[1] / '资料整理' / '官方名单'
sources = [
    ('2024_职教赛道_国奖金银铜完整名单.pdf', 'https://www.cap.edu.cn/__local/5/C2/90/23176F955440A167610D6133662_6242BBF6_1EE8F8B.pdf'),
    ('2025_职教赛道_国奖金银铜完整名单.pdf', 'https://cxcyxy.ncu.edu.cn/docs/2026-03/f1056f824f64444cb101ce717a289e2f.pdf'),
]
for name, url in sources:
    if (base / name).exists() and (base / name).stat().st_size > 10000:
        continue
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        body = urllib.request.urlopen(req, timeout=40).read()
        if not body.startswith(b'%PDF'):
            raise ValueError(f'Not PDF: {body[:80]!r}')
        (base / name).write_bytes(body)
        print(name, len(body), 'OK', flush=True)
    except Exception as exc:
        print(name, type(exc).__name__, str(exc), flush=True)
