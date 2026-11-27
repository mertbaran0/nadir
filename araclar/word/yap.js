const fs=require('fs');const D=require('docx');
const {Document,Packer,Paragraph,TextRun,HeadingLevel,AlignmentType,ImageRun,Table,TableRow,TableCell,WidthType,BorderStyle,Footer,PageNumber,PageBreak,LineNumberRestartFormat}=D;
const y=JSON.parse(fs.readFileSync(process.argv[3]||'yapi.json','utf8'));
const R=rs=>rs.map(r=>new TextRun({text:r.t,bold:!!r.b,italics:!!r.i,superScript:!!r.s}));
const W=9026;const ch=[];let ref=0;
for(const b of y){
 if(b.baslik)ch.push(new Paragraph({heading:HeadingLevel.TITLE,alignment:AlignmentType.CENTER,children:[new TextRun(b.baslik)]}));
 else if(b.yazar)ch.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:240},children:[new TextRun({text:b.yazar,bold:true}),new TextRun({text:'  ·  '+b.iletisim})]}));
 else if(b.h1)ch.push(new Paragraph({heading:HeadingLevel.HEADING_1,children:[new TextRun(b.h1)]}));
 else if(b.h2)ch.push(new Paragraph({heading:HeadingLevel.HEADING_2,children:[new TextRun(b.h2)]}));
 else if(b.p)ch.push(new Paragraph({spacing:{after:120,line:360},children:R(b.p)}));
 else if(b.ref){ref++;ch.push(new Paragraph({spacing:{after:60},indent:{left:360,hanging:360},children:[...(b.numarasiz?[]:[new TextRun(ref+'. ')]),...R(b.ref)]}));}
 else if(b.sayfa)ch.push(new Paragraph({children:[new PageBreak()]}));
 else if(b.resim){const w=600,h=Math.round(600*b.h/b.w);ch.push(new Paragraph({alignment:AlignmentType.CENTER,children:[new ImageRun({type:'png',data:fs.readFileSync(b.resim),transformation:{width:w,height:Math.min(h,800)}})]}));}
 else if(b.tablo){const n=b.tablo[0].length,cw=Math.floor(W/n);const bd={style:BorderStyle.SINGLE,size:4,color:'999999'};
  ch.push(new Table({width:{size:cw*n,type:WidthType.DXA},columnWidths:Array(n).fill(cw),rows:b.tablo.map((r,i)=>new TableRow({children:r.map(c=>new TableCell({width:{size:cw,type:WidthType.DXA},borders:{top:bd,bottom:bd,left:bd,right:bd},children:[new Paragraph({children:c.map(x=>new TextRun({text:x.t,bold:!!x.b||i===0,size:16}))})]}))}))}));
  ch.push(new Paragraph({text:''}));}
}
const H=(s,a,b)=>({run:{font:'Arial',size:s,bold:true},paragraph:{spacing:{before:a,after:b},keepNext:true}});
const doc=new Document({styles:{default:{document:{run:{font:'Times New Roman',size:24}},title:H(32,0,200),heading1:H(28,360,120),heading2:H(24,240,100)}},
 sections:[{properties:{page:{margin:{top:1440,bottom:1440,left:1440,right:1440}},lineNumbers:{countBy:1,restart:LineNumberRestartFormat.CONTINUOUS}},
 footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[new TextRun({children:[PageNumber.CURRENT]})]})]})},children:ch}]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync(process.argv[2],b);console.log('ok',b.length)});
