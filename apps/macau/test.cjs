const assert=require('node:assert/strict')
const {chance,trial}=require('./engine')
for(let r=1;r<=10;r++)for(let n=1;n<=r+1;n++)for(let a=0;a<=2;a++){
  let count=0
  for(let i=0;i<2**r;i++){
    const s=i.toString(2).padStart(r,'0')
    const hit=[0,1].some(x=>(a===2||a===x)&&s.includes(String(x).repeat(n)))
    let j=0
    assert.equal(trial(r,n,a,0,()=>+s[j++]).hit,hit)
    count+=hit
  }
  assert.equal(chance(r,n,a===2),count/2**r)
}
const bits=[1,1,1,0]
assert.deepEqual(trial(4,2,1,0,()=>bits.shift()),{bets:2,wins:1,hit:true})
const {playBatch}=require('./engine')
const game={balance:25,rows:[]}
assert.deepEqual(playBatch(game,100,10,0,()=>1),{done:2,requested:100,net:-20})
assert.equal(game.balance,5)
for(const n of [1,10,100])assert.equal(playBatch(game,n,1,1,()=>1).done,n)
assert.equal(game.rows.length,113)
assert.equal(game.balance,116)
const {streakStats}=require('./engine')
for(const [bits,current,longest] of [
  ['',0,[0,0]],['111',3,[0,3]],['1110',1,[1,3]],['0111',3,[1,3]],
  ['10100',2,[2,1]],['000011100',2,[4,3]]
]){
  assert.deepEqual(streakStats([...bits].map((face,i)=>[Number(face),i])),{current,longest})
}
