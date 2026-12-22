const $=k=>document.getElementById(k),tr=(en,zh)=>cn?zh:en,num=v=>Number(v).toLocaleString('en-US'),blue='#00698e',orange='#c14512',both='#702182',ink='#123945',mute='#9cb9be';
let cn=location.hash==='#zh',choice='8',frame=0,current=[],active=null,dots=[];
const metric=k=>k==='top10'?tr('Top 10%','前 10%'):k;
const sampleName=i=>[tr('Reef reference points','礁体参考点'),tr('All intersecting cells','与礁体相交'),tr('Cell centers inside reefs','中心在礁体内')][i];
const round=(x,n=1)=>Number(x).toFixed(n),point=(lat,lon)=>[(lon-140.7)*420/13.75,(-9.62-lat)*500/15.72];
function init(){
 document.documentElement.lang=cn?'zh-CN':'en';$('toggle').textContent=tr('简体中文','English');
 document.title=tr('Reef Shift · Two summers, 1,056 km apart','大堡礁 · 两季相差 1,056 公里');
 const selector=$('frame');selector.innerHTML=[0,1,2].map(i=>'<option value="'+i+'">'+sampleName(i)+'</option>').join('');selector.value=frame;
 $('rule').querySelectorAll('button').forEach(x=>x.remove());
 for(const k of ['4','6','8','10','top10']){
  const b=document.createElement('button');b.textContent=metric(k);b.dataset.rule=k;b.onclick=()=>{choice=k;redraw()};$('rule').append(b)
 }
 $('legend').innerHTML=[[blue,tr('2023–24 only','仅 2023–24 季')],[orange,tr('2024–25 only','仅 2024–25 季')],[both,tr('Both seasons','两季均达标')],[mute,tr('Below in this season','当季未达标')]].map(([co,label])=>'<span><i style="background:'+co+'"></i>'+label+'</span>').join('');
 const parts=['4','8'].map(k=>{const r=payload.records[0][k];return '<div><h3>'+k+tr(' °C-weeks',' 摄氏度周')+'</h3><div class="comp"><span>'+tr('Overlap','重叠率')+'</span>　'+round(r.overlap_pct)+'%　<span>'+num(r.both)+' / '+num(r.either)+'</span></div><div class="bar">'+[[both,r.both],['#c8dbdc',r.either-r.both]].map(([color,n])=>'<i style="background:'+color+';width:'+100*n/r.either+'%"></i>').join('')+'</div></div>'});
 $('bars').innerHTML=parts.join('');
 const labels=cn?['网格定义','总数','首季','次季','重复']:['Cell selection','Total','2023–24','2024–25','Both'];
 $('rank').innerHTML='<table><thead><tr>'+labels.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+payload.records.map((a,i)=>{let b=a.top10;return '<tr><td>'+sampleName(i)+'</td><td>'+num(b.eligible)+'</td><td>'+b.n1+'</td><td>'+b.n2+'</td><td><b>'+b.both+'</b></td></tr>'}).join('')+'</tbody></table>';
 const yearly=payload.years;
 $('yearNote').textContent=tr('Number of reference cells reaching 8 °C-weeks in each July–June season, by ending year. ','每个 7 月至次年 6 月监测季，达到 8 摄氏度周的参考网格数。横轴为结束年份。')+(payload.full?tr('All available daily maps are included.','包含所有可得日图。'):tr('This historical check samples 52 maps each season and can miss peaks.','此历史对照每季抽取 52 张图，可能漏掉峰值。'));
 let max=Math.max(...yearly);
 $('chart').innerHTML=yearly.map((v,i)=>'<div class="tick" aria-label="'+(i+2004)+', '+v+'" title="'+(2004+i)+' · '+v+'"><b>'+(v||'')+'</b><i style="height:'+Math.round(149*v/max)+'px; background:'+(i==20?blue:i==21?orange:'#7196a0')+'"></i><span>’'+String(2004+i).slice(-2)+'</span></div>').join('');
 const [x,y]=payload.adj;
 $('history').textContent=tr('Of the '+num(x.either)+' cells that crossed 8 in 2015–16 or 2016–17, '+num(x.both)+' did so twice ('+round(x.overlap_pct)+'%). The corresponding share in 2023–24 and 2024–25 was '+round(y.overlap_pct)+'%.','2015–16 和 2016–17 两季，共有 '+num(x.either)+' 个网格达标，其中 '+num(x.both)+' 个两季均达标，占 '+round(x.overlap_pct)+'%。到 2023–24 和 2024–25 两季，同口径的比例为 '+round(y.overlap_pct)+'%。');
 const h=payload.h;
 $('older').textContent=tr('In '+num(h.more)+' of 2,317 reference cells, the last three seasons had more '+(payload.full?'days with observations':'weekly snapshots')+' at or above 8 than the preceding twenty seasons combined. Of those, '+num(h.only_in_three)+' had none in the earlier period. The 84-day windows overlap, so these counts cannot be read as independent events.','2,317 个参考网格中，有 '+num(h.more)+' 个在最后三季达到 8 的'+(payload.full?'观测日数':'周快照数')+'超过此前二十季之和。其中 '+num(h.only_in_three)+' 个在前二十季从未达到阈值。84 日累积窗口彼此重叠，这些计数不能当作独立事件数。');
 redraw();
}
function map(which){
 const canvas=$(which?'right':'left'),ctx=canvas.getContext('2d'),color=which?orange:blue;
 ctx.setTransform(3,0,0,3,0,0);ctx.clearRect(0,0,420,500);
 ctx.fillStyle='#f3f0e3';ctx.strokeStyle='#b9c9bb';ctx.lineWidth=.7;
 for(const path of payload.land){ctx.beginPath();for(const [j,[lon,lat]]of path.entries()){const coords=point(lat,lon);if(j===0)ctx.moveTo(...coords);else ctx.lineTo(...coords)}ctx.closePath();ctx.fill();ctx.stroke()}
 ctx.strokeStyle='#7fa3a946';ctx.lineWidth=.6;ctx.fillStyle='#476875';ctx.font='11px system-ui';ctx.textAlign='right';
 for(let lat=12;lat<=24;lat+=3){let y=point(-lat,142)[1];ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(420,y);ctx.stroke();ctx.fillText(lat+'°S',412,y-4)}
 for(const lon of [143,146,149,152]){const x=point(-12,lon)[0];ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,500);ctx.stroke();ctx.fillText(lon+'°E',x+10,492)}
 ctx.textAlign='center';ctx.font='italic 15px Georgia,serif';ctx.fillStyle='#50808c';ctx.fillText(tr('Coral Sea','珊瑚海'),306,174);ctx.fillStyle='#697c6e';ctx.fillText(tr('Queensland','昆士兰州'),148,419);
 for(let layer=0;layer<3;layer++){
  ctx.fillStyle=layer===0?mute:layer===1?color:both;
  const size=[1.45,2.03,2.8][layer];
  for(const p of dots){
   if((p.hit[which]?(p.hit[1-which]?2:1):0)===layer)ctx.fillRect(p.x-size/2,p.y-size/2,size,size)
  }
 }
 const lat=which?active.median_lat2:active.median_lat1,y=point(lat,142)[1];ctx.strokeStyle=color;ctx.lineWidth=1.5;ctx.setLineDash([5,3]);ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(420,y);ctx.stroke();ctx.setLineDash([]);
 const lx=y<112?177:59;
 ctx.fillStyle=ink;ctx.fillRect(lx-49,y-12,98,24);ctx.fillStyle='white';ctx.font='bold 13px system-ui';ctx.fillText(round(-lat,3)+'°S',lx,y+4.5);
 $(''+(which?'second':'first')).innerHTML=(which?'2024–25':'2023–24')+'<strong style="color:'+color+'">'+num(which?active.n2:active.n1)+'</strong><span>'+tr('cells','个网格')+' · ≥ '+round((which?active.cut2:active.cut1)/100,2)+'</span>';
 canvas.setAttribute('aria-label',(which?'2024–25':'2023–24')+' · '+(which?active.n2:active.n1)+tr(' grid cells. Median latitude ',' 个网格。纬度中位数 ')+round(-lat,3)+'°S')
}
function clearPoint(){$('point').textContent=tr('Point to a reef location to compare both seasonal peaks. Values are in °C-weeks.','指向或轻触任一礁区网格，查看两季的热压力峰值，单位为摄氏度周。')}
function probe(e){
 const r=e.target.getBoundingClientRect(),x=420*(e.clientX-r.left)/r.width,y=500*(e.clientY-r.top)/r.height;
 let best=null,d=190;
 for(const p of dots){const dd=(p.x-x)**2+(p.y-y)**2;if(dd<d){d=dd;best=p}}
 if(!best){clearPoint();return}
 const row=best.row;
 $('point').textContent=round(-row[0],3)+'°S　'+round(row[1],3)+'°E　 ·　2023–24　'+round(row[2]/100,2)+'　 ·　2024–25　'+round(row[3]/100,2)+' °C'+tr('-weeks','周')
}
function redraw(){
 const r=active=payload.records[frame][choice];
 current=payload.points.filter(row=>frame===1||row[frame===0?4:5]);
 dots=current.map(row=>{let [x,y]=point(row[0],row[1]);return {x,y,row,hit:[row[2]>=r.cut1,row[3]>=r.cut2]}});
 if(current.length!==r.eligible||dots.filter(p=>p.hit[0]&&p.hit[1]).length!==r.both)throw Error('Counts disagree');
 $('rule').querySelectorAll('button').forEach(b=>{let v=b.dataset.rule===choice;b.className=v?'active':'';b.setAttribute('aria-pressed',v)});
 map(0);map(1);clearPoint();
 $('stats').innerHTML=[[num(r.either),tr('Either season','至少一季达标')],[num(r.both),tr('Both seasons','两季均达标')],[round(r.overlap_pct)+'%',tr('Overlap','重叠率')],[num(Math.round(r.north_km))+' km',tr('Farther north','纬度中位数北移')]].map(([v,n])=>'<div><b>'+v+'</b><span>'+n+'</span></div>').join('');
 $('explain').textContent=tr('Among '+num(r.eligible)+' cells in this sample, '+num(r.n1-r.both)+' qualified only in the first season, '+num(r.n2-r.both)+' only in the second and '+num(r.both)+' in both.','这个样本有 '+num(r.eligible)+' 个网格。其中 '+num(r.n1-r.both)+' 个仅第一季达标，'+num(r.n2-r.both)+' 个仅第二季达标，'+num(r.both)+' 个两季均达标。');
}
$('toggle').onclick=()=>{cn=!cn;init()};$('frame').onchange=e=>{frame=+e.target.value;redraw()};
for(const id of ['left','right']){let c=$(id);c.onpointermove=probe;c.onpointerdown=probe;c.onpointerleave=clearPoint}
init();
