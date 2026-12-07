import sys,json,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'vendor'))
import pypdf
import pdfplumber

root=Path(__file__).resolve().parents[1]
for file in (root/'资料整理'/'官方名单').glob('*.pdf'):
    year=file.name[:4]
    reader=pypdf.PdfReader(file)
    texts=[page.extract_text() or '' for page in reader.pages]
    (root/'tmp'/f'{year}_text.txt').write_text('\n\n'.join(texts),encoding='utf-8')
    print(year,'pages',len(reader.pages),'text length',sum(map(len,texts)),flush=True)
    print(texts[0][:1500],flush=True)
    with pdfplumber.open(file) as pdf:
        print('table sample',json.dumps(pdf.pages[0].extract_tables(),ensure_ascii=False)[:3000],flush=True)
