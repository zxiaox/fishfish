const $=id=>document.getElementById(id)
const next=coinSource()
let state={lang:'en',dark:false,rows:[],balance:1000},blocked=false
try{Object.assign(state,JSON.parse(localStorage.macau||'{}'))}catch{blocked=true}
let t,side=0,streak=false
const faces=i=>t[4+i]
const signed=x=>(x>0?'+':'')+x.toLocaleString(state.lang)
function save(){
  try{localStorage.macau=JSON.stringify(state);blocked=false}catch{blocked=true}
  $('warning').textContent=blocked?t[32]:''
}
function select(group,index){
  Array.from($(group).children).forEach((b,i)=>b.setAttribute('aria-pressed',i===index))
}
function historyList(){
  const list=$('list'),q=$('search').value.trim().toLowerCase()
  list.replaceChildren()
  let i=state.rows.length
  function more(){
    let remaining=50
    while(i && remaining){
      const number=i,[face,delta]=state.rows[--i]
      if(!('#'+number+' '+faces(face)+' '+messages.en[4+face]).toLowerCase().includes(q))continue
      const row=document.createElement('div')
      row.innerHTML='<span>#'+number+'</span><strong>'+faces(face)+'</strong><b class="'+(delta>0?'win':'loss')+'">'+signed(delta)+'</b>'
      list.append(row)
      remaining--
    }
  }
  more()
  list.onscroll=()=>{if(list.scrollTop+list.clientHeight>=list.scrollHeight-40)more()}
  if(!list.children.length)list.innerHTML='<p>◴<br>'+t[state.rows.length?25:24]+'</p>'
}
function render(){
  const {rows,balance}=state,last=rows.at(-1)
  $('balance').textContent=balance.toLocaleString(state.lang)
  $('count').textContent=rows.length
  $('rate').textContent=last?(100*rows.filter(r=>r[1]>0).length/rows.length).toFixed(1)+'%':'—'
  $('net').textContent=signed(rows.reduce((s,r)=>s+r[1],0))
  $('result').textContent=last?t[43]+' · '+faces(last[0])+'  '+signed(last[1]):t[35]
  $('emblem').style.display=last?'none':''
  $('letter').textContent=last?faces(last[0])[0]:''
  $('stake').disabled=!balance
  $('stake').max=balance
  if(balance && +$('stake').value>balance)$('stake').value=balance
  const heads=rows.filter(r=>r[0]===0).length
  const share=count=>last?(100*count/rows.length).toFixed(2)+'%':'—'
  $('frequencies').textContent=t[40]+' · '+faces(0)+' '+share(heads)+' / '+faces(1)+' '+share(rows.length-heads)
  const {current:count,longest}=streakStats(rows)
  $('records').textContent=t[45]+' · '+faces(0)+' × '+longest[0]+' / '+faces(1)+' × '+longest[1]
  $('currentStreak').textContent=count>1
    ? t[44].replace('{count}',count).replace('{side}',faces(last[0]))
    : last ? faces(last[0])+' × 1' : ''
  $('add').title=$('add').ariaLabel=t[36]
  for(const button of document.querySelectorAll('.flips button'))button.disabled=!balance
  const batch=state.batch
  $('summary').textContent=batch ? t[41]+' '+batch.done+'/'+batch.requested+' · '+signed(batch.net)+(batch.done<batch.requested?' · '+t[42]:'') : ''
  historyList()
}
function mode(){
  select('tabs',+streak)
  $('pickLabel').hidden=streak===true
  if(!streak && $('target').value==='2')$('target').value=1
  $('target').options[2].hidden=!streak
  $('report').textContent=t[streak?34:33]
}
function translate(){
  t=messages[state.lang]
  document.documentElement.lang=state.lang==='zh'?'zh-Hans':state.lang
  const alternate=state.lang==='zh'?'en':'zh'
  $('switchLanguage').textContent=messages[alternate][0]
  $('switchLanguage').lang=alternate==='zh'?'zh-Hans':alternate
  document.querySelectorAll('[data-t]').forEach(el=>el.textContent=t[1+Number(el.dataset.t)])
  $('gear').ariaLabel=t[20]
  $('search').placeholder=t[23]
  for(const id of ['target','pick']){
    const el=$(id),value=el.value
    el.replaceChildren(...t.slice(4,6).map((label,i)=>new Option(label,i)))
    if(id==='target')el.add(new Option(t[26],2))
    el.value=value||Number(id==='target')
  }
  $('warning').textContent=blocked?t[32]:''
  mode()
  render()
}
for(const [key,labels] of Object.entries(messages))$('lang').add(new Option(labels[0],key))
$('lang').value=state.lang
function setLanguage(code){
  state.lang=code
  $('lang').value=code
  translate()
  save()
}
$('lang').onchange=e=>setLanguage(e.target.value)
$('switchLanguage').onclick=()=>setLanguage(state.lang==='zh'?'en':'zh')
$('dark').checked=state.dark
document.body.classList.toggle('dark',state.dark)
$('dark').onchange=e=>{state.dark=e.target.checked;document.body.classList.toggle('dark',state.dark);save()}
$('gear').onclick=()=>document.querySelector('dialog').showModal()
$('search').oninput=historyList
for(let i=0;i<2;i++){
  $('sides').children[i].onclick=()=>select('sides',side=i)
  $('tabs').children[i].onclick=()=>{streak=!!i;mode()}
}
for(const [id,step] of [['minus',-10],['plus',10]])$(id).onclick=()=>{
  $('stake').value=Math.max(1,Math.min(state.balance,+$('stake').value+step))
}
$('add').onclick=()=>{
  state.balance+=1000
  if(state.balance===1000)$('stake').value=10
  save()
  render()
}
$('playForm').onsubmit=e=>{
  e.preventDefault()
  const requested=Number(e.submitter?.value||1)
  state.batch=playBatch(state,requested,Number($('stake').value),side,next)
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
    $('coin').animate([{transform:'rotateX(360deg)'},{transform:'rotateX(0)'}],420)
  save()
  render()
}
$('csv').onclick=()=>{
  const lines=state.rows.map(([face,d],i)=>[i+1,faces(face),faces(d>0?face:1-face),d].join(','))
  const link=document.createElement('a')
  link.href=URL.createObjectURL(new Blob(['\ufeff',[t[8],t[2],t[17],t[10]].join(','),'\n',lines.join('\n')],{type:'text/csv'}))
  link.download='macau.csv'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
const percent=p=>p===1?'100%':p>0 && p<.00005?'<0.01%':p>.99995?'>99.99%':(p*100).toFixed(2)+'%'
$('sim').oninput=mode
$('sim').onsubmit=e=>{
  e.preventDefault()
  const r=+$('rounds').value,n=+$('lengthN').value,a=+$('target').value,b=+$('pick').value
  let total,wins
  if(streak){
    total=Math.min(10000,Math.floor(10000000/r))
    wins=0
    for(let i=0;i<total;i++)if(trial(r,n,a,b,next).hit)wins++
  }else{
    const sample=trial(r,n,a,b,next)
    total=sample.bets
    wins=sample.wins
  }
  const exact=streak?chance(r,n,a===2):0.5
  // Rounding can hide a tiny chance of missing a streak.
  const label=exact===1 && !(a===2 && n===1)?'>99.99%':percent(exact)
  $('report').textContent=[
    t[streak?34:33],
    t[streak?30:29]+' '+wins+' / '+total,
    t[27]+' '+(total?percent(wins/total):'—'),
    t[28]+' '+label
  ].join('   ·   ')
}
select('sides',side)
translate()
