const $=id=>document.getElementById(id),form=$('config'),fmt=(v,n=2)=>Number(v).toFixed(n),signed=v=>(v>0?'+':'')+fmt(v),color=v=>v>=0?'up':'down'
const green='#26c69e',red='#f45c72',gold='#ffc442',blue='#799dff'
let data,params,timer,group=5,metric=0,quotes=false,experiments=[],scenario=0,revision=0
const fields=[['vol','Volatility',.15,0,1,.01],['spread','Spread',.2,.01,2,.01],['penalty','Inv. penalty',.03,0,.2,.01],['limit','Inv. threshold',10,1,100,1],['steps','Events',500,100,2000,1],['seed','Seed',42,0,999999,1]]
$('fields').innerHTML=fields.map(([k,l,v,min,max,step])=>'<label>'+l+'<input required type=number name='+k+' value='+v+' min='+min+' max='+max+' step='+step+'></label>').join('')
function tabs(id,labels,index,fn){
 $(id).innerHTML=labels.map((l,i)=>'<button class="'+(index===i?'active':'')+'">'+l+'</button>').join('')
 Array.from($(id).children).forEach((b,i)=>b.onclick=()=>{tabs(id,labels,i,fn);fn(i)})
}
tabs('interval',['1T','5T','10T','20T'],1,i=>{group=[1,5,10,20][i];draw()})
$('interval').title='Events per candle'
tabs('metric',['P&L','Inventory','Drawdown'],0,i=>{metric=i;draw()})
$('quotes').onclick=()=>{$('quotes').classList.toggle('active',quotes=!quotes);draw()}
$('expand').onclick=()=>$('price').parentElement.classList.toggle('wide')
document.onkeydown=e=>{if(e.key==='Escape')$('price').parentElement.classList.remove('wide')}
function chart(id,series,candles,labels){
 const el=$(id),w=el.clientWidth-76,h=el.clientHeight-36
 if(w<1||h<1)return
 const n=series[0].length,dx=w/n,x=i=>10+dx*(i+.5),values=series.flat()
 if(candles)values.push(...candles.flatMap(c=>[c.h,c.l]))
 else values.push(0)
 let lo=Math.min(...values),hi=Math.max(...values),span=hi-lo||1
 const y=v=>12+(hi-v)/span*h*(candles?.76:1)
 let svg='<svg xmlns="http://www.w3.org/2000/svg" font-family="Consolas,monospace" font-size="11" fill="#909bab">'
 const line=(a,b,c,d,s='#232a34',dash='')=>'<path stroke="'+s+'" stroke-dasharray="'+dash+'" d="M'+a+' '+b+'L'+c+' '+d+'"/>'
 const text=(a,b,t)=>'<text x="'+a+'" y="'+b+'">'+t+'</text>'
 const rect=(a,b,c,d,s)=>'<rect x="'+a+'" y="'+b+'" width="'+c+'" height="'+d+'" fill="'+s+'"/>'
 for(let i=0;i<=4;i++){
  const v=hi-span*i/4,k=Math.round((n-1)*i/4)
  svg+=line(8,y(v),w+10,y(v))+text(w+15,y(v)+4,fmt(v))+line(x(k),5,x(k),h+12)+text(x(k)-5,h+28,labels[k])
 }
 if(candles){
  const max=Math.max(...candles.map(c=>c.v))
  candles.forEach((c,i)=>{
   const s=c.c>=c.o?green:red,b=Math.max(.8,dx*.7)
   svg+=line(x(i),y(c.h),x(i),y(c.l),s)+rect(x(i)-b/2,y(Math.max(c.o,c.c)),b,Math.max(1,Math.abs(y(c.o)-y(c.c))),s)
   svg+=rect(x(i)-b/2,h+12-h*.16*c.v/max,b,h*.16*c.v/max,s+'88')
  })
  const c=candles.at(-1),s=c.c>=c.o?green:red
  svg+=line(8,y(c.c),w+10,y(c.c),s,'4 3')+rect(w+10,y(c.c)-9,65,18,s)+'<g fill="#081015">'+text(w+14,y(c.c)+4,fmt(c.c,4))+'</g>'
 }
 series.forEach((a,j)=>{
  if(candles&&!j)return
  svg+='<polyline fill="none" stroke="'+(candles?[null,green,red][j]:[gold,blue][j])+'" stroke-width="1.6" points="'+a.map((v,i)=>x(i)+','+y(v)).join(' ')+'"/>'
 })
 el.innerHTML=svg+'<g id="'+id+'cross"></g></svg>'
 el.onpointermove=e=>{
  let i=Math.max(0,Math.min(n-1,Math.floor((e.clientX-el.getBoundingClientRect().left-10)/dx)))
  $(id+'cross').innerHTML=line(x(i),0,x(i),h+12,'#8592a4','3 3')
  if(candles)info(candles[i]);else legend(series,i)
 }
 el.onpointerleave=()=>{$(id+'cross').innerHTML='';if(candles)info(candles.at(-1));else legend(series,n-1)}
}
function info(c){$('ohlc').innerHTML='<span class="'+color(c.c-c.o)+'">'+['o','h','l','c'].map(k=>k.toUpperCase()+' '+fmt(c[k])).join('　')+'</span>　Vol '+c.v}
function legend(s,i){$('legend').innerHTML='<span class=gold>━ Inventory aware '+fmt(s[0][i])+'</span><span class=blue>━ Fixed spread '+fmt(s[1][i])+'</span> #'+(i+1)}
function draw(){
 if(!data||$('terminal').hidden)return
 const n=+$('seek').value,rows=data[$('strategy').selectedIndex].rows.slice(0,n),r=rows.at(-1),fills=rows.filter(t=>t.filled)
 const change=r.mid_price-100,dd=r.pnl-Math.max(...rows.map(t=>t.pnl))
 $('ticker').innerHTML='<div><b>MM / USD</b><em>SYNTHETIC</em></div>'+[['Mid price',fmt(r.mid_price,4),color(change)],['Change',signed(change)+'%',color(change)],['Net P&L',signed(r.pnl),color(r.pnl)],['Inventory',r.inventory],['Drawdown',fmt(dd)],['Fill rate',fmt(fills.length/n*100,1)+'%'],['Volume',fills.reduce((a,t)=>a+t.order_size,0)]].map(([l,v,c])=>'<div class="'+c+'"><span>'+l+'</span>'+v+'</div>').join('')
 $('count').textContent=n+' / '+data[0].rows.length
 $('bidask').innerHTML='<div class=up><span>Bid</span>'+fmt(r.bid_price,4)+'</div><div class=down><span>Ask</span>'+fmt(r.ask_price,4)+'</div>'
 $('fills').textContent=fills.length+' fills'
 $('trades').innerHTML=fills.reverse().slice(0,100).map(t=>{
 const buy=t.order_side==='buy',s=buy?green:red
 return '<div class=row style="background:linear-gradient(to left,'+s+'18 '+t.order_size*29+'%,transparent 0)"><span class="'+(buy?'up':'down')+'">'+fmt(buy?t.ask_price:t.bid_price,4)+'</span><span>'+t.order_size+'</span><span>'+(t.step+1)+'</span></div>'
 }).join('')
 const cs=[]
 for(let i=0;i<n;i+=group){
  const a=rows.slice(i,i+group),last=a.at(-1),o=i?rows[i-1].mid_price:100,p=[o,...a.map(t=>t.mid_price)]
  cs.push({o,h:Math.max(...p),l:Math.min(...p),c:last.mid_price,v:a.reduce((v,t)=>v+t.order_size,0),bid:last.bid_price,ask:last.ask_price,k:last.step+1})
 }
 info(cs.at(-1))
 chart('price',(quotes?['c','bid','ask']:['c']).map(k=>cs.map(c=>c[k])),cs,cs.map(c=>c.k))
 const s=data.map(d=>{let peak=-Infinity;return d.rows.slice(0,n).map(t=>{peak=Math.max(peak,t.pnl);return [t.pnl,t.inventory,t.pnl-peak][metric]})})
 legend(s,n-1);chart('performance',s,null,rows.map(t=>t.step+1))
}
new ResizeObserver(draw).observe($('price'))
function stop(){clearInterval(timer);timer=null;$('play').textContent='▶'}
function advance(){if(+$('seek').value>=+$('seek').max)return stop();$('seek').stepUp();draw()}
function play(){if(!data)return;if(timer)return stop();if($('seek').value===$('seek').max)$('seek').value=1;$('play').textContent='Ⅱ';timer=setInterval(advance,250/parseInt($('speed').value))}
$('play').onclick=play
$('speed').onchange=()=>{if(timer){stop();play()}}
$('seek').oninput=()=>{stop();draw()}
$('next').onclick=()=>{stop();advance()}
function refresh(){
 $('prob').textContent=form.elements.buy.value+'%'
 $('note').textContent=params&&params!==new URLSearchParams(new FormData(form)).toString()?'Parameters changed · Run to apply':'Synthetic events · No live orders'
}
form.oninput=refresh
$('strategy').onchange=draw
async function localSimulation(q){
 const res=await fetch('/simulate?'+q)
 if(!res.ok)throw Error()
 return res.json()
}
async function run(){
 stop();const token=++revision,q=new URLSearchParams(new FormData(form)).toString()
 $('status').textContent='Computing…'
 try{
 const result=window.browserSimulation ? await browserSimulation(q) : await localSimulation(q);if(token!==revision)return
 data=result;params=q;$('seek').value=$('seek').max=data[0].rows.length
 $('status').textContent='Engine ready';refresh();draw()
 }catch{if(token===revision){$('status').textContent='Simulation failed';$('note').textContent='Check your connection and run again.'}}
}
form.onsubmit=e=>{e.preventDefault();run()}
$('reset').onclick=()=>{form.reset();run()}
refresh();run()
const metrics=['Final P&L','Max drawdown','Inv. volatility','Max |inventory|','Fill rate','Adverse selection']
const names=['No trading','Fixed spread','Inventory aware']
const probs=[50,70,30]
function show(exp){
 stop();$('terminal').hidden=exp;$('research').hidden=!exp
 $('sim').classList.toggle('active',!exp);$('exp').classList.toggle('active',exp)
 if(!exp)draw()
}
$('sim').onclick=()=>show(false)
$('exp').onclick=async()=>{
 show(true)
 if(!experiments.length){
 try{
 const res=await fetch('results.csv')
 if(!res.ok)throw Error()
 experiments=(await res.text()).trim().split(/\r?\n/).slice(1).map(l=>l.split(','))
 }catch{$('analysisPanel').textContent='Unable to load results. Click Experiments to retry.';return}
 }
 report()
}
tabs('scenarios',['Balanced · 50% buy','Buy pressure · 70%','Sell pressure · 30%'],0,i=>{scenario=i;report()})
function report(){
 if(!experiments.length){
  $('analysisPanel').textContent='Loading experiment results…'
  return
 }
 const sets=['no_trading','fixed_spread','inventory_aware'].map(k=>experiments.filter(r=>r[3]===k&&+r[1]*100===probs[scenario]))
 const mean=sets.map(a=>metrics.map((_,i)=>a.reduce((s,r)=>s+Number(r[i+4]),0)/a.length))
 const table=(head,rows)=>'<table><thead><tr>'+head.map(l=>'<th>'+l+'</th>').join('')+'</tr></thead><tbody>'+rows.map(a=>'<tr>'+a.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
 $('analysisPanel').innerHTML='<h2>Strategy comparison</h2><p>Repository averages · 50 seeds × 500 events · Default parameters · Independent of simulator edits</p>'+table(['Strategy',...metrics],mean.map((a,i)=>[names[i],...a.map((v,j)=>j===4?fmt(100*v,1)+'%':fmt(v))]))+
 '<h3>Final P&L by seed</h3><p><span class=gold>━ Inventory aware</span>　　 <span class=blue>━ Fixed spread</span>　　 Seeds 0–49</p><div class=plot id=scatter></div><h3>Individual runs</h3>'+
 table(['Seed','Aware P&L','Fixed P&L','Aware drawdown','Fixed drawdown',''],sets[2].map((r,i)=>[r[2],fmt(r[4]),fmt(sets[1][i][4]),fmt(r[5]),fmt(sets[1][i][5]),'<button class=gold data-seed="'+r[2]+'">Replay ↗</button>']))
 chart('scatter',[2,1].map(j=>sets[j].map(r=>+r[4])),null,sets[2].map(r=>r[2]))
 $('scatter').onpointermove=$('scatter').onpointerleave=null
}
$('analysisPanel').onclick=e=>{
 const seed=e.target.dataset.seed
 if(seed==null)return
 form.reset();form.elements.buy.value=probs[scenario];form.elements.seed.value=seed
 show(false);window.scrollTo(0,0);refresh();run()
}
$('download').onclick=()=>{
 const a=document.createElement('a')
 if(!$('research').hidden){a.href='results.csv';a.download='experiments.csv'}
 else{
 if(!data)return
 const rows=data[$('strategy').selectedIndex].rows
 a.href=URL.createObjectURL(new Blob([[Object.keys(rows[0]),...rows.map(Object.values)].join('\n')],{type:'text/csv'}))
 a.download='skew-'+$('strategy').selectedIndex+'.csv'
 }
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
