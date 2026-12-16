'use strict';
// Usage: node logic-check.cjs path-to-demo.html
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
if (!process.argv[2]) throw new Error('Usage: node logic-check.cjs path-to-demo.html');
const html = fs.readFileSync(process.argv[2], 'utf8');
const block = html.match(/\/\*MODEL\*\/([\s\S]*?)\/\*ENDMODEL\*\//u);
assert.ok(block, 'Missing /*MODEL*/ ... /*ENDMODEL*/');
const plan = vm.runInNewContext(block[1] + '\n;plan', {}, { filename:'demo-model.js', timeout: 1500 });
assert.equal(typeof plan, 'function');
const n = 18;
const fill = v => Array(n).fill(v);
const wrap = i => ((i % n) + n) % n;
const dist = (a,b) => Math.min(wrap(a-b),wrap(b-a));
let total=0, maxMoves=0;
const statuses = {night:0,stay:0,fit:0,fallback:0};
function check(label, start, now, history=fill(null), night=false, lo=800, hi=2200) {
  const fits = x => x != null && Number.isFinite(x) && x >= lo && x <= hi;
  let result;
  try {
    result = plan(start,lo,hi,now.slice(),history.slice(),night);
    const {steps,status,searchEnd} = result;
    assert.ok(Array.isArray(steps) && steps.length > 0 && steps.length <= 27, '1 to 27 positions including start');
    const actual=Array.from(steps);
    assert.equal(actual[0], start, 'initial location');
    assert.ok(Number.isInteger(searchEnd) && searchEnd >=0 && searchEnd < actual.length, 'searchEnd must index steps');
    actual.forEach((p,i) => {
      assert.ok(Number.isInteger(p) && p>=0 && p<n, 'index on ring');
      if(i)assert.equal(dist(p,actual[i-1]),1,'no jumps, duplicate stops or diagonals');
    });
    if(night || fits(now[start])){
      assert.deepEqual(actual,[start], 'stationary');
      assert.equal(searchEnd,0);
      assert.equal(status,night ? 'night' : 'stay');
    } else {
      // Ignore prior reading at the occupied node. Compare clockwise/anticlockwise distances.
      const candidates = history.map((v,i)=>fits(v) && i!==start ? i : -1).filter(i=>i>=0);
      const clockwise = Math.min(...candidates.map(i=>wrap(i-start)));
      const anticlockwise = Math.min(...candidates.map(i=>wrap(start-i)));
      const sign = clockwise <= anticlockwise ? 1 : -1;
      const ordered = Array.from({length:n},(_,i)=>wrap(start+sign*i));
      const firstFit=ordered.findIndex(i=>fits(now[i]));
      if(firstFit>=0) {
        assert.equal(status,'fit');
        assert.equal(searchEnd,firstFit);
        assert.deepEqual(actual,ordered.slice(0,firstFit+1),'stop at first measured match along selected direction');
      } else {
        assert.equal(status,'fallback');
        assert.equal(searchEnd,n-1);
        assert.deepEqual(actual.slice(0,n),ordered,'visit every position once before fallback');
        const safe=now.filter(v=>v<=hi);
        const dest = actual.at(-1);
        assert.equal(now[dest], safe.length ? Math.max(...safe) : Math.min(...now),'best non-overbright value or dimmest if all overbright');
        const returnMoves = actual.length-n;
        assert.ok(returnMoves<=n/2);
        assert.equal(returnMoves,dist(actual[searchEnd],dest),'return by a shortest route');
      }
    }
    statuses[status]++; total++; maxMoves=Math.max(maxMoves,actual.length-1);
  } catch(error){
    console.error(JSON.stringify({label,start,lo,hi,now,history,night,result}));
    throw error;
  }
}
for (let start=0;start<n;start++) {
  for(const v of [0,799,800,801,2199,2200,2201,140000]){
    const now=fill(3000);
    now[start]=v;
    now[wrap(start+1)]=800;
    now[wrap(start-1)]=2200;
    check('boundary',start,now);
    check('night precedence',start,now,fill(1000),true);
  }
  for(const value of [0,400,2300,140000])check('uniform no fit',start,fill(value));
  for(let d=1;d<n;d++){
    const now=fill(2300), history=fill(null);
    history[wrap(start+d)]=1000;
    now[wrap(start+1)]=800;
    now[wrap(start-1)]=2200;
    check('nearest prior match',start,now,history);
    history[wrap(start-d)]=800;
    check('symmetric candidates',start,now,history);
    const single=fill(0);single[wrap(start+d)]=2200;
    check('first measured match, no history',start,single);
    const dark=fill(400);dark[wrap(start+d)]=790;
    check('darkest scene, brightest available',start,dark);
    const bright=fill(140000);bright[wrap(start+d)]=2201;
    check('all bright, least bright',start,bright);
    const mixed=fill(2201);mixed[wrap(start+d)]=250;
    check('prefer not exceeding upper bound',start,mixed);
  }
  const old=fill(null), shifted=fill(400);
  old[start]=1500;old[wrap(start-1)]=1200;
  shifted[wrap(start-1)]=2800;shifted[wrap(start-2)]=1200;shifted[wrap(start+1)]=2100;
  check('old destination no longer valid',start,shifted,old);
}
let seed=0x18202612;
function rand(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0; return Math.floor(seed/4294967296*n);}
for(let i=0;i<6000;i++){
  const lo=1+rand(12000),hi=lo+1+rand(16000);
  const choose=choices=>choices[rand(choices.length)];
  const now=Array.from({length:n},()=>i%3===0 ? choose([rand(lo),hi+1+rand(50000)]) : choose([lo-1,hi+1,lo,hi,rand(hi*3)]));
  const hist=Array.from({length:n},()=>choose([null,null,lo,hi,lo-1,hi+1,rand(hi*2)]));
  check('seeded random '+i,rand(n),now,hist,i%43===0,lo,hi);
}
assert.equal(maxMoves,26,'exercise the full maximum distance');
console.log(JSON.stringify({passed:total,statuses,maxMoves}));
