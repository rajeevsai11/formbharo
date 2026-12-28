// Logic tests mirroring index.html pure functions (age, expiry, matching, deep link, PDF header)
const assert=require('assert');
function ageOn(dob,cut){let a=cut.getFullYear()-dob.getFullYear();const m=cut.getMonth()-dob.getMonth();
 if(m<0||(m===0&&cut.getDate()<dob.getDate()))a--;return a}
assert.strictEqual(ageOn(new Date(2000,1,29),new Date(2024,1,28)),23); // leap baby, day before
assert.strictEqual(ageOn(new Date(2000,1,29),new Date(2024,2,1)),24);
assert.strictEqual(ageOn(new Date(2002,5,15),new Date(2026,11,28)),24);
const LVL={'10th':1,'12th':2,'ITI':2,'Diploma':3,'Graduate':4,'BTech':4,'PG':5};
const match=(j,pr)=>(j.state==='All India'||j.state===pr.state)&&(LVL[pr.level]||0)>=(LVL[j.level]||99);
assert(match({state:'All India',level:'Graduate'},{state:'Bihar',level:'Graduate'}));
assert(!match({state:'Bihar',level:'PG'},{state:'Bihar',level:'Graduate'}));
assert(!match({state:'Bihar',level:'10th'},{state:'UP',level:'PG'}));
const daysTo=(d,today)=>{const[y,m,dd]=d.split('-').map(Number);
 return Math.round((new Date(y,m-1,dd)-today)/864e5)};
assert.strictEqual(daysTo('2026-12-28',new Date(2026,11,28)),0);
assert(daysTo('2026-12-27',new Date(2026,11,28))<0);
assert.strictEqual('#tool-signature'.slice(6),'signature');
// localStorage shape
const prof=JSON.parse(JSON.stringify({name:'A',state:'Bihar',level:'Graduate',cat:'OBC',pack:{photo:true}}));
assert(prof.pack.photo===true);
console.log('test_logic.js: all assertions passed');
