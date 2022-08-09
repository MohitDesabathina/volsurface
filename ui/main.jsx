import React,{useState,useEffect} from "react"
import {createRoot} from "react-dom/client"
const num=(x,k=2)=>x==null?'n/a':(Math.abs(x)<.5*10**(-k)?0:x).toLocaleString("en-US",{minimumFractionDigits:k,maximumFractionDigits:k})
const pct=(x,k=2)=>x==null?'n/a':num(x*100,k)+'%'
function Table({heads,rows}){
 return <div className="scroll"><table><thead><tr>{heads.map(h=><th key={h}>{h}</th>)}</tr></thead>
 <tbody>{rows.map((row,i)=><tr key={i}>{row.map((v,j)=><td key={j}>{v}</td>)}</tr>)}</tbody></table></div>
}
function Metrics({items}){
 return <div className="metrics">{items.map(([k,v])=><div key={k}><small>{k}</small><b>{v}</b></div>)}</div>
}
function App(){
 const [data,set]=useState(null),[note,msg]=useState("Loading"),[busy,lock]=useState(false)
 useEffect(()=>{fetch('/snapshot').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{set(d);msg('Ready')}).catch(()=>msg('Check the local setup and saved settings.'))},[])
 if(!data)return <main>{note}</main>
 const {result:r,inputs:v,revision}=data
 async function submit(e){
  e.preventDefault()
  const form=new FormData(e.currentTarget)
  const inputs=Object.fromEntries([...form].map(([k,val])=>[k,typeof v[k]==="number"?Number(val):val]))
  lock(true)
  try{
   const resp=await fetch(e.nativeEvent.submitter?.id==='save'?'/save':'/price',{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'synthetic'},body:JSON.stringify({inputs,revision})})
   if(!resp.ok)throw Error(resp.status===409?'Newer settings exist. Reload.':'Check the input ranges and retry.')
   const next=await resp.json()
   set({...data,...next});msg('Calculated')
  }catch(err){msg(err.message)}finally{lock(false)}
 }
 const field=(k,label,min,max,step=1)=><label key={k}>{label}<input name={k} id={k} type="number" required min={min} max={max} step={step} defaultValue={v[k]}/></label>
 return <main><header><b>{title}</b><span>{subtitle}</span></header>
 <div className="grid"><section><h2>Scenario</h2>
 <form onSubmit={submit} onChange={()=>msg('Inputs changed · recalculate')}><fieldset disabled={busy}><div className="params">
 {controls.map(args=>field(...args))}
 </div><div className="row"><button>Calculate</button><button id="save">Save</button></div></fieldset></form>
 <div role="status">{busy?'Working…':note} · Saved revision {revision}</div>
 <p>{help}</p></section>
 <div><Results r={r} v={v}/></div></div></main>
}
createRoot(document.querySelector('#root')).render(<App/>)
const title="VolSurface",subtitle="15   /   Synthetic Heston chain",controls=[['seed','Noise seed',0,99999],['noise','Noise (bp of vol)',0,25],['trim','Hide each wing (quotes)',0,5]],help="Remove wing quotes and compare every fit against the complete noiseless chain. All errors are RMS in volatility basis points."
function Results({r}){
 const [model,set]=useState("SSVI"),[angle,turn]=useState(30)
 const m=r.models[model],a=angle/180*Math.PI
 const zs=m.vol.flat(),lo=Math.min(...zs),hi=Math.max(...zs)
 function point(i,j){
   const x=21*(j-10),y=25*(i-2.5)
   return [330+x*Math.cos(a)+y*Math.sin(a),190+.35*(y*Math.cos(a)-x*Math.sin(a))-92*(m.vol[i][j]-lo)/(hi-lo||1)].join(',')
 }
 return <><h1>Smile calibration</h1><Metrics items={[['Observed',r.quotes+' / 126'],['Truth error',num(m.error)+' bp'],['Model',model]]}/>
 <section><div className="row">{Object.keys(r.models).map(k=><button key={k} aria-pressed={model===k} onClick={()=>set(k)}>{k}</button>)}</div>
 <svg viewBox="0 0 660 295" role="img" aria-label="Fitted implied volatility, strike increases to the right, maturity towards the front">
 {m.vol.slice(1).map((row,i)=>row.slice(1).map((z,j)=><polygon key={j} points={[point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)].join(' ')} fill={'hsl('+(210-48*(z-lo)/(hi-lo||1))+' 63% '+(38+26*(z-lo)/(hi-lo||1))+'%)'} stroke="#112e47" strokeWidth=".8"/>))}
 <text x="16" y="20" fill="currentColor">{pct(lo)} – {pct(hi)} IV</text><text x="200" y="287" fill="currentColor">Strike →　 /　 Maturity ↘</text></svg>
 <label>Rotate view<input type="range" min="0" max="55" value={angle} onChange={e=>turn(+e.target.value)}/></label>
 <Table heads={['Model','Fit bp','Truth bp','Butterfly','Calendar']} rows={Object.entries(r.models).map(([k,x])=>[k,num(x.fit),num(x.error),x.butterfly,x.calendar])}/>
 <p>Counts flag violations on the grid only. A clean grid cannot rule out errors between quotes.</p></section>
 <section><h2>Wing validation · {model}</h2>
 <p>RMSE against synthetic truth in volatility basis points. Withheld strikes never enter fitting.</p>
 <Table heads={['Model','Inside fit range','Withheld wings']} rows={Object.entries(r.models).map(([k,x])=>[k,num(x.interior),num(x.wing)])}/>
 <p>Largest absolute miss at {m.worst.year} y, strike {num(m.worst.strike,4)} · {num(m.worst.error)} bp signed · {m.worst.held?'withheld':'inside fit range'}.</p>
 {!m.flags.length?<p>No grid violations detected. Checks include call slopes outside [−1, 0].</p>:
 <details><summary>{m.flags.length} grid violations · inspect locations</summary>
 <p>Negative margins measure slope change for butterflies, annual total variance change for calendars, or distance beyond a slope bound.</p>
 <Table heads={['Check','Years','Strike range','Margin']} rows={m.flags.map(x=>[x.kind,x.start===x.end?x.start:x.start+'–'+x.end,
 x.left===x.right?num(x.left,4):num(x.left,4)+'–'+num(x.right,4),num(x.margin,9)])}/></details>}
 </section>
 <section><h2>At the money · {model}</h2>
 <Table heads={['Years','Truth','Fit','Local','Next interval']} rows={r.times.map((t,i)=>[t,pct(r.truth[i][10]),pct(m.vol[i][10]),pct(m.local[i][10]),pct(m.forward[i]?.[10])])}/>
 <p>Local volatility excludes boundaries. Missing or invalid estimates show n/a.</p>
 <details><summary>All fitted strikes</summary><Table heads={['Strike',...r.times.map(t=>t+' y')]} rows={r.strikes.map((k,j)=>[num(k,3),...m.vol.map(row=>pct(row[j]))])}/></details></section></>
}
