import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'vendor'))
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

root=Path(__file__).resolve().parents[1]
out=root/'资料整理'/'官方名单'
records=[]
for year,path in [(2024,'2c958332919840310196181825280051'),(2025,'2c9583329714f692019ca229d24001c4')]:
    url='https://cy.ncss.cn/information/'+path
    r=requests.get(url,timeout=30); r.raise_for_status(); r.encoding='utf-8'
    (root/'tmp'/f'ncss_{year}.html').write_text(r.text,encoding='utf-8')
    s=BeautifulSoup(r.text,'html.parser')
    for a in s.select('a[href]'):
        if '职教赛道获奖名单' not in a.get_text(): continue
        link=urljoin(url,a['href'])
        f=requests.get(link,timeout=30);f.raise_for_status()
        ext='docx' if f.content[:2]==b'PK' else 'pdf' if f.content[:4]==b'%PDF' else 'html'
        name=f'{year}_职教赛道_国奖金银铜完整名单.{ext}'
        (out/name).write_bytes(f.content)
        records.append(dict(year=year,page=url,attachment=link,file=name,bytes=len(f.content)))
        print(year,ext,len(f.content),flush=True)
(root/'tmp'/'official_sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
