function coinSource(){
  const buffer=new Uint8Array(4096)
  let i=buffer.length
  return ()=>{
    if(i===buffer.length){crypto.getRandomValues(buffer); i=0}
    return buffer[i++] & 1
  }
}
function trial(rounds,n,target,pick,next){
  let run=0,last=-1,bets=0,wins=0,hit=false
  for(let i=0;i<rounds;i++){
    const side=next()
    if(run>=n && last===target){bets++; if(side===pick) wins++}
    run=side===last?run+1:1
    last=side
    if(run>=n && (target===2 || target===side)) hit=true
  }
  return {bets,wins,hit}
}
// For either face, n identical flips require n-1 consecutive matches
// between adjacent flips. These match bits are independent for a fair coin.
function chance(rounds,n,either){
  if(either){rounds--; n--}
  if(rounds<n)return 0
  if(!n)return 1
  const first=2**(-n)
  const cumulative=Array(n+1).fill(0)
  let p=first
  cumulative[n]=p
  for(let i=n+1;i<=rounds;i++){
    // A first hit ending here follows a safe prefix and one opposite flip.
    const slot=i%(n+1)
    p+=(1-cumulative[slot])*first/2
    cumulative[slot]=p
  }
  return Math.min(1,p)
}
function playBatch(state,requested,stake,side,next){
  if(!Number.isSafeInteger(stake)||stake<1)throw new RangeError('stake')
  const before=state.balance
  let done=0
  while(done<requested && state.balance>=stake){
    const face=next(),delta=face===side?stake:-stake
    state.rows.push([face,delta])
    state.balance+=delta
    done++
  }
  return {done,requested,net:state.balance-before}
}
function streakStats(rows){
  const longest=[0,0]
  let previous=-1,current=0
  for(const [face] of rows){
    current=face===previous?current+1:1
    longest[face]=Math.max(longest[face],current)
    previous=face
  }
  return {current,longest}
}
if(typeof module!=='undefined')module.exports={streakStats,trial,chance,coinSource,playBatch}
