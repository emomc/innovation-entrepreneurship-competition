from pathlib import Path
import re,json,hashlib,zipfile,xml.etree.ElementTree as ET,collections

root=Path(__file__).resolve().parents[1]
out=root/'资料整理'
for name in ['网页检索原始记录.txt','补充单项检索.txt']:
    file=out/'检索记录'/name
    raw=file.read_text(encoding='utf-8')
    links=[]
    seen=set()
    for match in re.finditer(r'([^\n]{1,300}) \((https?://[^\n]+)\)',raw):
        title,url=match.groups()
        if url in seen: continue
        seen.add(url);links.append((title.strip(),url))
    queries=[line for line in raw.splitlines() if line.startswith('检索组 ') or line.startswith('2024-') or line.startswith('2025-') or line.startswith('("')]
    text=['网页检索日志（仅链接，不含网页正文）','检索日期：2026-11-18','检索返回的链接未必符合项目、年份、赛道要求；均未计作取得完整计划书/PPT。','',*queries,'','返回链接：']
    for title,url in links: text.extend([title,url,''])
    target=out/'检索记录'/('项目组合检索_关键词与链接.txt' if name.startswith('网页') else '补充检索_返回链接.txt')
    target.write_text('\n'.join(text),encoding='utf-8-sig')
    file.unlink()

book=out/'计算机项目与原件获取索引.xlsx'
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(book) as z:
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    sheets=[s.attrib['name'] for s in wb.find('m:sheets',ns)]
    assert sheets==['计算机候选','交叉待核','全部国奖来源'],sheets
    counts=[]
    for i,expected in enumerate([185,351,1347],1):
        sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        allrows=sheet.find('m:sheetData',ns)
        count=len([r for r in allrows if int(r.attrib['r'])>=7])
        assert count==expected,(i,count,expected)
        numeric=allrows.find("m:row[@r='7']/m:c[@r='A7']",ns)
        assert numeric.attrib.get('t','n')=='n',numeric.attrib
        assert not sheet.findall('.//m:c[@t="e"]',ns)
        counts.append(count)
for file in (out/'官方名单').iterdir():
    if file.suffix=='.pdf': assert file.read_bytes().startswith(b'%PDF')
    if file.suffix=='.docx':
        with zipfile.ZipFile(file) as z: assert 'word/document.xml' in z.namelist()
manifest=['文件核验 SHA256','完整计划书/PPT：0份。下列文件为官方名单、索引和检索记录。','']
for file in sorted(out.rglob('*')):
    if file.is_file(): manifest.append(f'{file.relative_to(out)}\t{file.stat().st_size} bytes\t{hashlib.sha256(file.read_bytes()).hexdigest()}')
(out/'文件清单与校验.txt').write_text('\n'.join(manifest),encoding='utf-8-sig')
dest=root/'2024-2025_职教赛道_计算机资料检索结果.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(out.rglob('*')):
        if file.is_file(): z.write(file,Path('2024-2025职教赛道计算机资料')/file.relative_to(out))
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    files=z.namelist()
print(json.dumps({'zip':str(dest),'bytes':dest.stat().st_size,'files':len(files),'xlsx_rows':counts,'plan_ppt_originals':0},ensure_ascii=False))
