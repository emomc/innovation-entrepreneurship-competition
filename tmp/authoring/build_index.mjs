import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const root=path.resolve(import.meta.dirname,'../..');
const data=JSON.parse(await fs.readFile(path.join(root,'tmp/delivery_data.json'),'utf8'));
const wb=Workbook.create();
const configs=[
 ['计算机候选',data.primary,'标题初筛候选，须结合团队原件核对计算机属性。'],
 ['交叉待核',data.cross,'智能硬件等交叉候选，尚未逐项检索计划书或PPT。'],
 ['全部国奖来源',data.national,'2024共666项、2025共681项；不含仅入围总决赛项目。'],
];
const headers=['年度','国家奖项','原序号','参赛项目','学校','标题筛选依据','计划书/PPT获取','检索覆盖','负责人','指导教师','官方附件来源'];
const widths=[9,10,9,70,34,32,28,43,14,72,85];
for (const [name,rows,note] of configs){
 const sh=wb.worksheets.add(name);sh.showGridLines=false;
 sh.tabColor=name==='计算机候选'?'#1D3557':name==='交叉待核'?'#8C6A3D':'#7A8999';
 sh.getRange('A2').values=[[`2024—2025 职教赛道 · ${name}`]];
 sh.getRange('A3').values=[['完整项目计划书/PPT获取：0份。官方名单已下载2份。']];
 sh.getRange('A4').values=[[`${rows.length}项。${note}`]];
 const vals=rows.map(r=>[r.year,r.award,r.number,r.title,r.school,r.basis,r.material_status,r.search_status,r.leader,r.teachers,r.source]);
 sh.getRange(`A6:K${rows.length+6}`).values=[headers,...vals];
 sh.getRange(`A2:K${rows.length+6}`).format.font={name:'Arial',size:11,color:'#172B4D'};
 sh.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:'#172B4D'};
 sh.getRange('A3:A4').format.font={name:'Arial',size:11,color:'#5B6473'};
 sh.getRange('A3:A4').format.wrapText=false;
 sh.getRange('A2:K2').format.borders={bottom:{style:'thin',color:'#A6B3C2'}};
 sh.getRange('A2:K4').format.rowHeight=24;
 sh.getRange(`A6:K${rows.length+6}`).format.verticalAlignment='center';
 sh.getRange('A6:K6').format={fill:'#1D3557',font:{name:'Arial',size:11,color:'#FFFFFF',bold:true},horizontalAlignment:'center',verticalAlignment:'center',rowHeight:28};
 sh.getRange(`A7:K${rows.length+6}`).format.rowHeight=56;
 sh.getRange(`D7:F${rows.length+6}`).format.wrapText=true;
 sh.getRange(`H7:K${rows.length+6}`).format.wrapText=true;
 sh.getRange(`A7:C${rows.length+6}`).format.horizontalAlignment='center';
 sh.getRange(`G7:G${rows.length+6}`).format.font.color='#895F12';
 sh.getRange(`K7:K${rows.length+6}`).format.font.color='#3166A4';
 sh.getRange(`A7:A${rows.length+6}`).setNumberFormat('0');
 sh.getRange(`C7:C${rows.length+6}`).setNumberFormat('0');
 for(let i=0;i<widths.length;i++)sh.getRange(`${String.fromCharCode(65+i)}6:${String.fromCharCode(65+i)}${rows.length+6}`).format.columnWidth=widths[i];
 const table=sh.tables.add(`A6:K${rows.length+6}`,true,`AwardIndex${wb.worksheets.items?.length??name.length}`);
 table.showFilterButton=true;
 sh.freezePanes.freezeRows(6);sh.freezePanes.freezeColumns(4);
}
wb.recalculate();
console.log((await wb.inspect({kind:'region',sheetId:'计算机候选',range:'A6:H10',maxChars:2500,tableMaxRows:5,tableMaxCols:8})).ndjson);
const previews=path.join(root,'tmp/previews');await fs.mkdir(previews,{recursive:true});
for (const [name] of configs){
 const preview=await wb.render({sheetName:name,range:'A1:H11',scale:1.2,format:'png'});
 await fs.writeFile(path.join(previews,`${name}.png`),new Uint8Array(await preview.arrayBuffer()));
}
const dest=path.join(root,'outputs/2024-2025职教资料/计算机项目与原件获取索引.xlsx');
const book=await SpreadsheetFile.exportXlsx(wb);await book.save(dest);
await fs.copyFile(dest,path.join(root,'资料整理/计算机项目与原件获取索引.xlsx'));
console.log(JSON.stringify({dest,sheets:configs.map(([name,r])=>[name,r.length])}));
