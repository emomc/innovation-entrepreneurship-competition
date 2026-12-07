import sys,json,re,zipfile,collections,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'vendor'))
import pdfplumber

root=Path(__file__).resolve().parents[1]
out=root/'资料整理'
sources=json.loads((root/'tmp'/'official_sources.json').read_text(encoding='utf-8'))
records=[]
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
text=lambda el: ''.join(el.itertext())
def wt(el): return ''.join(t.text or '' for t in el.findall('.//w:t',ns))
source=sources[0]
doc=ET.fromstring(zipfile.ZipFile(out/'官方名单'/source['file']).read('word/document.xml'))
award=''
for el in doc.find('w:body',ns):
    if el.tag.endswith('}p'):
        t=wt(el).strip()
        if t in ['金奖','银奖','铜奖']: award=t
    elif el.tag.endswith('}tbl'):
        for row in el.findall('w:tr',ns):
            vals=[wt(c).strip() for c in row.findall('w:tc',ns)]
            if len(vals)==1 and vals[0] in ['金奖','银奖','铜奖','入围总决赛']:
                award=vals[0]
            if len(vals)==7 and vals[0].isdigit():
                records.append(dict(year=2024,award=award,number=int(vals[0]),title=vals[1],province=vals[2],school=vals[3],leader=vals[4],members=vals[5],teachers=vals[6],page=None,source=source['attachment']))
print('2024',len(records),collections.Counter(r['award'] for r in records),flush=True)
source=sources[1]
award=''
with pdfplumber.open(out/'官方名单'/source['file']) as pdf:
    for pi,page in enumerate(pdf.pages):
        t=page.extract_text() or ''
        for table in page.find_tables():
            before=page.crop((0,0,page.width,table.bbox[1])).extract_text() or ''
            headings=re.findall(r'(?m)^(金奖|银奖|铜奖)$',before)
            if headings: award=headings[-1]
            for vals in table.extract():
                if len(vals)!=7 or not vals[0] or not vals[0].strip().isdigit(): continue
                v=[re.sub(r'\s+','',x or '') for x in vals]
                records.append(dict(year=2025,award=award,number=int(v[0]),title=v[1],province=v[2],school=v[3],leader=v[4],members=v[5],teachers=v[6],page=pi+1,source=source['attachment']))
        if pi%15==0: print('PDF page',pi+1,flush=True)
print('all',len(records),collections.Counter((r['year'],r['award']) for r in records),flush=True)
strict='人工智能|机器学习|深度学习|大模型|算法|(?<![a-z])(?:AI|AIGC|VR|AR|MR|XR)(?![a-z])|计算机|软件|网络|数据|云端|云平台|云计算|视觉|识别|数字孪生|物联网|三维|信息安全|区块链|虚拟|元宇宙|交互|数智|数字化|数字人|智能体|仿真|遥感|导航|定位|图像|图像处理|检测系统|操作系统|感知系统'
broad='智能|智慧|机器人|无人|监测|预警|平台|系统|数字|智控|智检|智测|传感|芯片|集成电路|控制|感知|光电|仿生|通信|信号'
for r in records:
    hit=re.findall(strict,r['title'],flags=re.I)
    bhit=re.findall(broad,r['title'],flags=re.I)
    r['classification']='计算机相关候选' if hit else '软硬件交叉待核' if bhit else '其他未纳入'
    r['basis']='、'.join(dict.fromkeys(hit or bhit))
    r['id']=f"{r['year']}-{r['award']}-{r['number']:03d}"
    r['material_status']='未逐项检索'
(root/'tmp'/'catalog.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
lines=[f"{r['id']} | {r['title']} | {r['school']} | {r['basis']}" for r in records if r['classification']!='其他未纳入' and r['award']!='入围总决赛']
(root/'tmp'/'candidates.txt').write_text('\n'.join(lines),encoding='utf-8')
print('candidates',len(lines),flush=True)
print('strict national',sum(r['classification']=='计算机相关候选' and r['award']!='入围总决赛' for r in records),flush=True)
