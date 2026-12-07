from pathlib import Path
import json,csv,re,collections

root=Path(__file__).resolve().parents[1]
out=root/'资料整理'
rows=json.loads((root/'tmp'/'catalog.json').read_text(encoding='utf-8'))
queries=json.loads((root/'tmp'/'queries.json').read_text(encoding='utf-8'))
searched={rid for q in queries for rid in q['ids']}
for r in rows:
    if r['id']=='2024-金奖-005':
        r.update(classification='计算机相关候选',basis='信息系统适配')
    if r['id']=='2025-金奖-038':
        r.update(classification='计算机相关候选',basis='AI智媒（原文文本层为Al）')
    if r['id']=='2025-金奖-001':
        r.update(classification='计算机相关候选',basis='工业智能检测，需结合项目书核对')
    if r['id']=='2025-金奖-048':
        r.update(classification='计算机相关候选',basis='无人机视触融合')
    if r['id']=='2025-金奖-002':
        r.update(classification='软硬件交叉待核',basis='影视光效解决方案，待核数字技术占比')
    if r['id'] in ['2025-铜奖-463','2025-铜奖-234','2024-铜奖-354']:
        r.update(classification='其他未纳入',basis='名称中网络/数智/视觉不足以判断计算机属性')
    r['material_status']='未获取完整计划书/PPT'
    if r['id'] in searched:
        r['search_status']='已做项目名组合检索；部分项目单独检索'
    elif r['id'] in ['2024-金奖-005','2025-金奖-001']:
        r['search_status']='已按项目名单独检索'
    else:
        r['search_status']='仅名单筛选，未逐项检索原件'
national=[r for r in rows if r['award'] in ['金奖','银奖','铜奖']]
primary=[r for r in national if r['classification']=='计算机相关候选']
cross=[r for r in national if r['classification']=='软硬件交叉待核']
for y,exp in [(2024,{'金奖':74,'银奖':147,'铜奖':445}),(2025,{'金奖':74,'银奖':150,'铜奖':457})]:
    actual=collections.Counter(r['award'] for r in national if r['year']==y)
    assert actual==exp,(y,actual)
    nums=[r['number'] for r in rows if r['year']==y]
    assert len(nums)==len(set(nums))
    assert sorted(nums)==list(range(1,len(nums)+1))

data=dict(primary=primary,cross=cross,national=national)
(root/'tmp'/'delivery_data.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
headers=['编号','年度','国家奖项','项目名称','学校','省区市','负责人','指导教师','标题筛选依据','资料获取结果','检索覆盖','官方来源']
def vals(r): return [r[k] for k in ['id','year','award','title','school','province','leader','teachers','basis','material_status','search_status','source']]
for filename,subset in [('计算机相关候选.csv',primary),('软硬件交叉待核.csv',cross),('全部国奖项目_1347项.csv',national)]:
    with (out/filename).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(map(vals,subset))

sources=json.loads((root/'tmp'/'official_sources.json').read_text(encoding='utf-8'))
lines=['下载结果说明','整理日期：2026-11-18','',
'范围：中国国际大学生创新大赛（原“互联网+”），2024、2025届，仅职教赛道，国家级金、银、铜奖。',
'用户所需重点：项目计划书、路演PPT等参赛原件。',
'',
'一、实际获取结果',
'完整项目计划书：0份；完整路演PPT/PPTX：0份。',
'目前未找到能够同时核验年份、职教赛道、国奖身份且直接下载的完整项目原件。',
'这不是已收齐的参赛作品合集。未获取不代表资料不存在或永不公开。',
'',
'已下载官方获奖名单原件2份（2024为DOCX，2025为PDF），均来自全国大学生创业服务网。',
'2024：金奖74项、银奖147项、铜奖445项，共666项；原DOCX另含73项“入围总决赛”，已从国奖索引中排除。',
'2025：金奖74项、银奖150项、铜奖457项，共681项。',
f'标题初筛：计算机相关候选{len(primary)}项、软硬件交叉待核{len(cross)}项。',
'',
'二、筛选和检索边界',
'官方附件没有计算机专业/行业分类。候选按项目名称中的AI、算法、软件、网络、数据、视觉、虚拟现实等线索筛选；不是官方计算机项目完整清单。',
'机器人、无人机、智能检测、智慧平台等项目可能含计算机技术，单列交叉待核；仅凭名称无法判断技术占比。',
'候选中包含跨学科项目，必须查看团队原始项目书才能最终确认归类。原始完整名单保留，便于补漏。',
'按184个初筛名称构造46组网页组合检索，并对部分典型项目单独检索。组合检索不是逐项目深度检索，不保证搜索引擎返回每个名称的全部资料。',
'后续人工补入的候选和交叉待核项目未全部单独检索。',
'网页检索返回的获奖名单、校赛/省赛材料、新闻、课程或领取/售卖页面均未计作下载到的计划书/PPT。',
'官方名单含公开的负责人及指导教师，已保留用于核对；没有代发邮件或向团队索取资料。',
'',
'三、文件使用',
'Excel索引含“计算机候选”“交叉待核”“全部国奖来源”三张表；CSV为备用。',
'各行保留官方附件链接与资料获取状态。仅从官方名单复制项目名称；2025 PDF换行已合并。',
'检索记录保留原始搜索输出，其中内容是检索线索，不能直接视为已核验项目事实。',
'',
'四、官方来源']
for s in sources:
    lines.extend([f"{s['year']} 官方发布页：{s['page']}",f"附件原始地址：{s['attachment']}",f"本地原件：官方名单/{s['file']}"])
(out/'先读_下载结果与缺失说明.txt').write_text('\n'.join(lines),encoding='utf-8-sig')
print(json.dumps({'primary':len(primary),'cross':len(cross),'national':len(national)},ensure_ascii=False))
