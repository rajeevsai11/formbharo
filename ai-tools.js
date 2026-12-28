/* FormBharo AI Career Kit builders — restored 28 Dec 2026 from commit ac00f5e.
   Depends on globals from index.html: BUILDERS, resultBox, esc, download.
   All tools run locally; sample text is labelled SAMPLE. */
if(typeof SKILLS==='undefined'){var SKILLS_PLACEHOLDER=1}
var SKILLS=typeof SKILLS!=='undefined'?SKILLS:['python','java','javascript','typescript','react','node.js','sql','postgresql','mongodb','aws','azure','gcp','docker','kubernetes','git','linux','machine learning','deep learning','nlp','computer vision','llm','large language models','rag','langchain','llamaindex','vector database','pinecone','faiss','chromadb','embeddings','transformers','pytorch','tensorflow','scikit-learn','pandas','numpy','fastapi','flask','django','rest api','graphql','microservices','system design','data structures','algorithms','prompt engineering','fine-tuning','lora','hugging face','openai','agents','langgraph','mlops','airflow','spark','kafka','redis','elasticsearch','ci/cd','testing','statistics','a/b testing','power bi','tableau','excel'];
var findSkills=typeof findSkills!=='undefined'?findSkills:t=>{const low=' '+t.toLowerCase()+' ';return SKILLS.filter(s=>low.includes(s))};
/* ---------- AI JOB TOOLS ---------- */
const SAMPLE_JD='We need an AI Engineer with Python, LangChain, RAG, vector database, FastAPI, Docker and AWS. 3+ years experience. Experience with embeddings, prompt engineering and REST API required.';
const SAMPLE_RESUME='Software engineer skilled in Python, JavaScript, React, SQL, Git and REST API. Built dashboards and automation tools.';
BUILDERS['ats']=el=>{
 el.innerHTML=`<p><span class="sample">SAMPLE</span> <span class="muted small">text below — replace with yours. Nothing is uploaded or saved.</span></p>
 <div class="row"><div><label>Your resume text</label><textarea id="resume">${SAMPLE_RESUME}</textarea></div>
 <div><label>Job description</label><textarea id="jd">${SAMPLE_JD}</textarea></div></div>
 <button id="go">Check keyword match</button>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const jdSkills=findSkills(el.querySelector('#jd').value);
  const mine=findSkills(el.querySelector('#resume').value);
  const matched=jdSkills.filter(s=>mine.includes(s)),missing=jdSkills.filter(s=>!mine.includes(s));
  const score=jdSkills.length?Math.round(matched.length/jdSkills.length*100):0;
  out.innerHTML=`<b>Keyword match: ${score}%</b> (${matched.length}/${jdSkills.length} JD skills found in resume)\n\n✅ Matched<div class="chips">${matched.map(s=>`<span class="chip ok">${esc(s)}</span>`).join('')||'None'}</div>
  ❌ Missing — add only if you genuinely have them<div class="chips">${missing.map(s=>`<span class="chip miss">${esc(s)}</span>`).join('')||'None 🎉'}</div>
  <span class="muted small">This checks keywords only, not real ATS ranking. Never fake skills — interviewers will find out.</span>`};
};
BUILDERS['jd']=el=>{
 el.innerHTML=`<p><span class="sample">SAMPLE</span> <span class="muted small">JD below — paste a real one.</span></p>
 <label>Job description</label><textarea id="jd">${SAMPLE_JD} Salary 18-25 LPA. Location Bengaluru, hybrid. Immediate joiners preferred. Must be a rockstar who can work in a fast-paced environment and wear many hats.</textarea>
 <p><button id="go">Extract</button></p>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const t=el.querySelector('#jd').value,skills=findSkills(t);
  const exp=(t.match(/(\d+)\s*\+?\s*(?:-|to)?\s*(\d+)?\s*years?/i)||[])[0]||'Not stated';
  const sal=(t.match(/(₹|rs\.?|inr|\$)?\s*\d+(\.\d+)?\s*(-|to)?\s*\d*(\.\d+)?\s*(lpa|lakhs?|cr|k|usd|\$)/i)||[])[0]||'Not stated';
  const flags=['rockstar','ninja','wear many hats','fast-paced','immediate joiner','work hard play hard','family','unlimited leaves','competitive salary']
   .filter(f=>t.toLowerCase().includes(f));
  out.innerHTML=`<b>Skills (${skills.length})</b><div class="chips">${skills.map(s=>`<span class="chip">${esc(s)}</span>`).join('')||'None detected'}</div>
  Experience: <b>${esc(exp)}</b>\nSalary hint: <b>${esc(sal)}</b>\n
  ${flags.length?'⚠️ Watch-out phrases: '+flags.map(esc).join(', ')+'\n<span class="muted small">These often mean unclear scope or long hours — ask in the interview.</span>':'✅ No common red-flag phrases found.'}`};
};
BUILDERS['token-cost']=el=>{
 el.innerHTML=`<div class="row"><div><label>Paste prompt text — input tokens auto-counted (estimate)</label><textarea id="txt" placeholder="Paste a prompt…"></textarea></div></div>
 <div class="row"><div><label>Input tokens / request</label><input id="tin" type="number" value="2000"></div>
 <div><label>Output tokens / request</label><input id="tout" type="number" value="500"></div>
 <div><label>Input price $ / 1M tokens</label><input id="pin" type="number" step="0.01" value="0.50"></div>
 <div><label>Output price $ / 1M tokens</label><input id="pout" type="number" step="0.01" value="1.50"></div>
 <div><label>Requests / day</label><input id="req" type="number" value="1000"></div>
 <div><label>USD → INR</label><input id="fx" type="number" value="88"></div></div>
 <button id="go">Calculate</button> <span class="muted small">ESTIMATE ONLY: tokens ≈ chars÷4 (real tokenizers differ). Prices are editable examples, not live pricing — check your provider.</span>`;
 const out=resultBox(el);
 el.querySelector('#txt').oninput=e=>{const t=e.target.value;
  el.querySelector('#tin').value=t?Math.ceil(t.length/4):''};
 el.querySelector('#go').onclick=()=>{const txt=el.querySelector('#txt').value;
  const nums=['tin','tout','pin','pout','req','fx'].map(id=>+el.querySelector('#'+id).value);
  if(nums.some(n=>isNaN(n)||n<0))return out.textContent='❌ All values must be zero or positive numbers.';
  if(nums[5]===0)return out.textContent='❌ USD→INR rate must be above zero.';
  const est=txt?Math.ceil(txt.length/4):0;
  const tin=+el.querySelector('#tin').value||est,tout=+el.querySelector('#tout').value;
  const per=(tin*+el.querySelector('#pin').value+tout*+el.querySelector('#pout').value)/1e6;
  const day=per*(+el.querySelector('#req').value),fx=+el.querySelector('#fx').value;
  out.innerHTML=`${txt?`Pasted text ≈ <b>${est.toLocaleString()} tokens</b> (rough chars÷4 estimate)\n`:''}Per request: <b>$${per.toFixed(5)}</b> (₹${(per*fx).toFixed(3)})\nPer day: <b>$${day.toFixed(2)}</b> (₹${Math.round(day*fx).toLocaleString('en-IN')})\nPer month (30d): <b>$${(day*30).toFixed(2)}</b> (₹${Math.round(day*30*fx).toLocaleString('en-IN')})`};
};
BUILDERS['context']=el=>{
 el.innerHTML=`<div class="row"><div><label>Model context window (tokens)</label>
 <select id="win"><option>8192</option><option>32768</option><option selected>128000</option><option>200000</option><option>1000000</option></select></div>
 <div><label>System prompt</label><input id="sys" type="number" value="800"></div>
 <div><label>Chat history</label><input id="hist" type="number" value="6000"></div>
 <div><label>RAG documents</label><input id="rag" type="number" value="20000"></div>
 <div><label>Reserved for output</label><input id="out-t" type="number" value="2000"></div></div>
 <button id="go">Visualize</button>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const win=+el.querySelector('#win').value;
  const parts=[['System','#39d5ff',+el.querySelector('#sys').value],['History','#b6f34c',+el.querySelector('#hist').value],
   ['RAG docs','#ffc857',+el.querySelector('#rag').value],['Output reserve','#ff7a7a',+el.querySelector('#out-t').value]];
  const used=parts.reduce((a,p)=>a+p[2],0),free=win-used;
  out.innerHTML=`<div class="bar">${parts.map(p=>`<div style="background:${p[1]};width:${Math.min(100,p[2]/win*100)}%"></div>`).join('')}</div>`+
   parts.map(p=>`<span style="color:${p[1]}">■</span> ${p[0]}: ${p[2].toLocaleString()} (${(p[2]/win*100).toFixed(1)}%)`).join('\n')+
   `\n\nUsed: <b>${used.toLocaleString()} / ${win.toLocaleString()}</b> · Free: <b>${free.toLocaleString()}</b> tokens`+
   (free<0?'\n⚠️ Over the limit — oldest history or docs will be dropped / request will fail.':'\n✅ Fits comfortably.')};
};
BUILDERS['rag']=el=>{
 el.innerHTML=`<p><span class="sample">SAMPLE</span> <span class="muted small">text below — paste your document text.</span></p>
 <label>Document text</label><textarea id="txt">${'Retrieval Augmented Generation combines search with language models. Documents are split into chunks, converted to embeddings, and stored in a vector database. At query time, the most similar chunks are retrieved and passed to the model as context. Chunk size and overlap strongly affect answer quality. '.repeat(4)}</textarea>
 <div class="row"><div><label>Chunk size (characters)</label><input id="size" type="number" value="400"></div>
 <div><label>Overlap (characters)</label><input id="ov" type="number" value="80"></div></div>
 <button id="go">Preview chunks</button>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const t=el.querySelector('#txt').value,size=Math.max(50,+el.querySelector('#size').value);
  const ov=Math.min(size-1,Math.max(0,+el.querySelector('#ov').value)),chunks=[];
  for(let i=0;i<t.length;i+=size-ov)chunks.push(t.slice(i,i+size));
  out.innerHTML=`<b>${chunks.length} chunks</b> · ~${Math.ceil(size/4)} tokens each · overlap ${ov} chars\n\n`+
   chunks.slice(0,12).map((c,i)=>`<b>Chunk ${i+1}</b>\n${esc(c)}`).join('\n\n')+
   (chunks.length>12?`\n\n… and ${chunks.length-12} more`:'')+
   `\n\n<span class="muted small">Tip: too small = lost context, too big = noisy retrieval. Start 500–1000 chars, 10–20% overlap, then evaluate.</span>`};
};
BUILDERS['embedding']=el=>{
 el.innerHTML=`<div class="row"><div><label>Sentence A</label><textarea id="a">How do I reset my password?</textarea></div>
 <div><label>Sentence B</label><textarea id="b">I forgot my login credentials</textarea></div></div>
 <button id="go">Compare</button> <span class="muted small">Toy hashing vectors for learning — a real embedding model understands meaning, this mostly matches words.</span>`;
 const out=resultBox(el);
 const vec=t=>{const v=new Array(64).fill(0);t.toLowerCase().replace(/[^a-z0-9 ]/g,'').split(/\s+/).filter(Boolean)
   .forEach(w=>{let h=0;for(const ch of w)h=(h*31+ch.charCodeAt(0))>>>0;v[h%64]++});return v};
 el.querySelector('#go').onclick=()=>{const a=vec(el.querySelector('#a').value),b=vec(el.querySelector('#b').value);
  const dot=a.reduce((s,x,i)=>s+x*b[i],0),na=Math.hypot(...a),nb=Math.hypot(...b),cos=na&&nb?dot/(na*nb):0;
  out.innerHTML=`Cosine similarity: <b>${cos.toFixed(3)}</b> ${cos>.7?'🟢 very similar':cos>.35?'🟡 somewhat similar':'🔴 not similar'}\n\n`+
  `1.0 = same direction (near-identical meaning)\n0 = unrelated\n\nIn real RAG, an embedding model turns text into 384–3072 numbers that capture meaning, so “reset password” and “forgot credentials” score high even with different words. This toy version shows the maths, not the semantics.`};
};
BUILDERS['prompt']=el=>{
 el.innerHTML=`<div class="row"><div><label>Role</label><input id="role" value="You are a senior AI engineer and mentor"></div>
 <div><label>Task</label><input id="task" value="Explain RAG to an SDE in simple English"></div></div>
 <div class="row"><div><label>Context</label><textarea id="ctx">Audience knows Python and APIs but is new to LLMs.</textarea></div>
 <div><label>Constraints</label><textarea id="con">Under 200 words. No jargon without explanation. One real example.</textarea></div>
 <div><label>Output format</label><textarea id="fmt">Hook line, 3 bullet points, one tiny first action.</textarea></div></div>
 <button id="go">Build prompt</button>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const p=`# Role\n${el.querySelector('#role').value}\n\n# Task\n${el.querySelector('#task').value}\n\n# Context\n${el.querySelector('#ctx').value}\n\n# Constraints\n${el.querySelector('#con').value}\n\n# Output format\n${el.querySelector('#fmt').value}`;
  out.innerHTML=esc(p)+'\n\n';const b=document.createElement('button');b.textContent='Copy prompt';b.onclick=()=>copyText(p,b);out.append(b)};
};
BUILDERS['json-schema']=el=>{
 el.innerHTML=`<label>Sample JSON</label><textarea id="j">{"name":"Rajiv","role":"AI Engineer","skills":["Python","RAG"],"experience_years":6,"remote":true}</textarea>
 <p><button id="go">Generate schema</button></p>`;const out=resultBox(el);
 const schema=v=>Array.isArray(v)?{type:'array',items:v.length?schema(v[0]):{}}:
  v===null?{type:'null'}:typeof v==='object'?{type:'object',properties:Object.fromEntries(Object.entries(v).map(([k,val])=>[k,schema(val)])),required:Object.keys(v),additionalProperties:false}:
  {type:Number.isInteger(v)?'integer':typeof v};
 el.querySelector('#go').onclick=()=>{try{const s=JSON.stringify(schema(JSON.parse(el.querySelector('#j').value)),null,2);
   out.innerHTML=esc(s)+'\n\n';const b=document.createElement('button');b.textContent='Copy schema';b.onclick=()=>copyText(s,b);out.append(b)}
  catch(e){out.textContent='⚠️ Invalid JSON: '+e.message}};
};
BUILDERS['ctc']=el=>{
 el.innerHTML=`<div class="row"><div><label>CTC (₹ lakh / year)</label><input id="ctc" type="number" value="24"></div>
 <div><label>Basic (% of fixed)</label><input id="basic" type="number" value="40"></div>
 <div><label>Variable (% of CTC)</label><input id="var" type="number" value="10"></div></div>
 <button id="go">Estimate in-hand</button> <span class="muted small">Estimate only — actual depends on your salary structure, regime, deductions and employer PF policy.</span>`;
 const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const ctc=+el.querySelector('#ctc').value*100000;
  const variable=ctc*(+el.querySelector('#var').value/100),fixed=ctc-variable;
  const basic=fixed*(+el.querySelector('#basic').value/100);
  const empPF=Math.min(basic*.12,21600),erPF=empPF,gratuity=basic*.0481;
  const gross=fixed-erPF-gratuity;
  let taxable=Math.max(0,gross+variable-75000);
  const slabs=[[400000,0],[800000,.05],[1200000,.10],[1600000,.15],[2000000,.20],[2400000,.25],[Infinity,.30]];
  let tax=0,prev=0;for(const[cap,rate]of slabs){if(taxable>prev)tax+=(Math.min(taxable,cap)-prev)*rate;prev=cap}
  if(taxable<=1200000)tax=0;tax*=1.04;
  const monthly=(gross-empPF-2400-tax)/12;
  const inr=n=>'₹'+Math.round(n).toLocaleString('en-IN');
  out.innerHTML=`Fixed pay: <b>${inr(fixed)}/yr</b> · Variable: <b>${inr(variable)}/yr</b>\nGross salary: ${inr(gross)}/yr\nEmployee PF: ${inr(empPF)}/yr · Professional tax: ₹2,400/yr\nEstimated income tax (new regime, incl. cess): ${inr(tax)}/yr\n\n💰 Estimated monthly in-hand (fixed part): <b>${inr(monthly)}</b>\nVariable, if paid fully, adds about ${inr(variable/12)}/month equivalent.`};
};
BUILDERS['notice']=el=>{
 el.innerHTML=`<div class="row"><div><label>Monthly gross salary (₹)</label><input id="sal" type="number" value="150000"></div>
 <div><label>Notice period (days)</label><input id="np" type="number" value="90"></div>
 <div><label>Days you will serve</label><input id="serve" type="number" value="30"></div>
 <div><label>Unused leave days (adjustable)</label><input id="leave" type="number" value="10"></div></div>
 <button id="go">Calculate buyout</button> <span class="muted small">Estimate — check your offer letter: some companies charge basic only, some gross, some allow leave adjustment.</span>`;
 const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const perDay=+el.querySelector('#sal').value/30;
  const short=Math.max(0,+el.querySelector('#np').value-+el.querySelector('#serve').value-+el.querySelector('#leave').value);
  out.innerHTML=`Per-day salary: <b>₹${Math.round(perDay).toLocaleString('en-IN')}</b>\nShortfall after served days + leave: <b>${short} days</b>\n\n💸 Estimated buyout: <b>₹${Math.round(perDay*short).toLocaleString('en-IN')}</b>\nTip: ask the new employer to reimburse it as a joining bonus — many do for AI roles.`};
};
BUILDERS['linkedin']=el=>{
 el.innerHTML=`<div class="row"><div><label>Your name</label><input id="nm" value="Rajiv Sai"></div>
 <div><label>Current role</label><input id="role" value="AI Lead"></div>
 <div><label>Top skills (comma separated)</label><input id="sk" value="LLMs, RAG, Agents, Python"></div>
 <div><label>Who you help / goal</label><input id="goal" value="Helping SDEs become AI Engineers"></div></div>
 <button id="go">Generate headlines + banner</button><div id="out"></div>`;const out=resultBox(el);
 el.querySelector('#go').onclick=async()=>{const nm=el.querySelector('#nm').value,role=el.querySelector('#role').value,
   sk=el.querySelector('#sk').value,goal=el.querySelector('#goal').value;
  const heads=[`${role} | ${sk} | ${goal}`,`${role} building production AI systems | ${sk}`,
   `${goal} | ${role} | ${sk.split(',')[0]} • ${sk.split(',')[1]||''}`];
  const c=document.createElement('canvas');c.width=1584;c.height=396;const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,1584,396);g.addColorStop(0,'#06101f');g.addColorStop(1,'#123a6b');
  x.fillStyle=g;x.fillRect(0,0,1584,396);x.fillStyle='#b6f34c';x.font='bold 72px Arial';x.fillText(nm,70,150);
  x.fillStyle='#fff';x.font='44px Arial';x.fillText(role+'  ·  '+sk,70,225);
  x.fillStyle='#9db4d4';x.font='38px Arial';x.fillText(goal,70,300);
  const blob=await canvasBlob(c,.95,'image/png');
  el.querySelector('#out').innerHTML='';const prev=document.createElement('canvas');prev.className='preview';prev.width=1584;prev.height=396;prev.getContext('2d').drawImage(c,0,0);el.querySelector('#out').append(prev);
  out.innerHTML='<b>Headline options</b>\n'+heads.map((h,i)=>`${i+1}. ${esc(h)}`).join('\n')+'\n\n';
  const b=document.createElement('button');b.textContent='Download banner PNG';b.onclick=()=>download(blob,'linkedin-banner.png');out.append(b)};
};
BUILDERS['interview']=el=>{
 const BANK={'python':'Explain decorators and generators with a production example.','llm':'How do tokens, context windows and temperature affect output quality and cost?',
 'rag':'Design a RAG system: chunking, embeddings, retrieval, reranking and evaluation.','langchain':'When would you use LangChain vs writing the orchestration yourself?',
 'vector database':'How do you choose between FAISS, Chroma and Pinecone?','embeddings':'How do you evaluate embedding quality for your domain?',
 'fastapi':'How do you stream LLM responses from FastAPI and handle timeouts?','docker':'Walk through containerising an AI service for production.',
 'aws':'Design deployment for an LLM app on AWS with cost controls.','machine learning':'How do you detect and handle data drift in production?',
 'prompt engineering':'How do you version, test and evaluate prompts?','agents':'When is an agent better than a fixed workflow? What are the failure modes?',
 'sql':'Write a query to find the second-highest salary per department.','system design':'Design a system serving 1M AI chat requests/day.'};
 el.innerHTML=`<p><span class="sample">SAMPLE</span> <span class="muted small">JD below — paste a real one.</span></p>
 <label>Job description</label><textarea id="jd">${SAMPLE_JD}</textarea>
 <p><button id="go">Generate prep questions</button></p>`;const out=resultBox(el);
 el.querySelector('#go').onclick=()=>{const skills=findSkills(el.querySelector('#jd').value);
  const qs=skills.filter(s=>BANK[s]).map(s=>`[${s}] ${BANK[s]}`);
  const generic=['Tell me about the hardest production bug you fixed.','Explain one project end-to-end: problem, architecture, trade-offs, metrics.','How do you keep up with AI changes without chasing hype?'];
  const all=[...qs,...generic];
  out.innerHTML=`<b>${all.length} questions for this JD</b>\n\n`+all.map((q,i)=>`${i+1}. ${esc(q)}`).join('\n\n')+'\n\n';
  const b=document.createElement('button');b.textContent='Download as Markdown';b.onclick=()=>downloadText('# Interview Prep\n\n'+all.map((q,i)=>`${i+1}. ${q}`).join('\n'),'interview-prep.md');out.append(b)};
};
