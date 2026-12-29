import {useState} from 'react'
import {active,display,durationMonths,durationParts,euros,fields,harmonize,transferable} from './retirement.js'

function YearInput({label,value,onChange,invalid}) {
    const {years,rest}=durationParts(value)
    return <div className="av-duration">
        <div className="av-input">
            <input aria-label={label} aria-invalid={invalid} value={years} placeholder="Offen"
                inputMode="decimal" maxLength={6} onChange={event=>{
                    const next=event.target.value
                    onChange(durationMonths(next,/[,.]/.test(next)?0:rest))
                }}/>
            <span>{years==='1'?'Jahr':'Jahre'}</span>
        </div>
        <select disabled={!!years&&!/^[0-9]+$/.test(years)} aria-label={label+' zusätzliche Monate'} value={rest}
            onChange={e=>onChange(durationMonths(years||'0',e.target.value))}>
            <option value="0">+ Monate</option>
            {Array.from({length:11},(_,n)=><option key={n} value={n+1}>+ {n+1} {n?'Monate':'Monat'}</option>)}
        </select>
    </div>
}

export function Field({k,p,i,change,error,different}) {
    const [label,unit]=fields[k]
    if(!active(k,p)) return <div><small>{k==='fund'?'Bereits enthalten':'Entfällt'}</small></div>
    const options=Array.isArray(unit)?unit.map(v=>[v,v]):typeof unit==='object'?Object.entries(unit):null
    const props={'aria-label':label+' '+(i+1),value:p[k]??'',onChange:e=>change(i,k,e.target.value),'aria-invalid':!!error}
    const text=unit==='Text'||unit==='Datum'
    return <div className={different?'av-diff':''}>
        {unit==='Jahre'?<YearInput label={props['aria-label']} value={props.value} invalid={!!error}
            onChange={value=>change(i,k,value)}/>:options?<select {...props}><option value="">Auswählen</option>{options.map(([v,l])=><option key={v} value={v}>{l}</option>)}</select>:
        <div className="av-input"><input {...props} type={unit==='Datum'?'date':'text'} maxLength={['extras','plan'].includes(k)?12000:160}
            inputMode={text?'text':'decimal'} placeholder={text?'Eingeben':'Offen'}/>
            {!text&&<span>{k==='alpha'&&p.alphaMode==='static'?'%':unit}</span>}</div>}
        {different&&<small>Abweichend</small>}
        {error&&<small className="text-danger d-block">{unit==='Jahre'&&error.startsWith('Ganze')?
            (/[,.]/.test(p[k])?'Bitte ganze Jahre und zusätzliche Monate wählen.':k==='duration'||k==='term'?'Dauer innerhalb der Vertragslaufzeit wählen.':'Bitte eine gültige Dauer bis 100 Jahre eingeben.'):error}</small>}
    </div>
}

export function Transfer({products,quick,accept,cancel}){
    const [source,setSource]=useState(0)
    const [targets,setTargets]=useState(products.map((_,i)=>i).slice(1))
    const [keys,setKeys]=useState(['rate'])
    const {changes,next,skipped}=harmonize(products,source,targets,keys)
    function toggle(list,set,v){set(list.includes(v)?list.filter(x=>x!==v):[...list,v])}
    return <div className="av-box">
        <h3>{quick?'Beiträge angleichen':'Vergleich vereinheitlichen'}</h3>
        <div className="av-actions"><label>Quelle <select value={source} onChange={e=>{
            const i=Number(e.target.value)
            setSource(i);setTargets(products.map((_,j)=>j).filter(j=>j!==i))
        }}>{products.map((p,i)=><option key={i} value={i}>{p.name}</option>)}</select></label>
        Ziele {products.map((p,i)=>i!==source&&<label key={i}><input type="checkbox" checked={targets.includes(i)} onChange={()=>toggle(targets,setTargets,i)}/> {p.name}</label>)}</div>
        {!quick&&<div className="av-actions my-3">{transferable.map(k=><label key={k}><input type="checkbox" checked={keys.includes(k)} onChange={()=>toggle(keys,setKeys,k)}/> {fields[k][0]}</label>)}</div>}
        <ul>{[...changes,...skipped].map((c,i)=><li key={i}>{c}</li>)}</ul>
        <div className="av-actions"><button className="btn btn-primary" disabled={!changes.length} onClick={()=>accept(next)}>Änderungen übernehmen</button>
        <button className="btn btn-light" onClick={cancel}>Abbrechen</button></div>
    </div>
}

export function Warnings({data,products,open,locked}){
    const confirmed=data?.status==='ok'
    if(!data?.notices.length||(!confirmed&&data.status!=='confirmation_required'))return null
    return <aside className="av-alert" aria-live="polite"><strong>{confirmed?'Bewusst beibehaltene Unterschiede':'Unterschiedliche Grundlagen'}</strong>
        {products.map((p,i)=>{
            const list=data.notices.filter(n=>n.index===i)
            if(!list.length)return null
            const rate=list.find(n=>n.field==='rate')?.delta
            const paid=list.find(n=>n.field==='paid')?.delta
            const expense=list.find(n=>n.field==='expense')?.delta
            const monthly=[p,products[0]].every(q=>q.mode==='Neu'&&q.interval==='1'&&q.duration===q.months&&
                q.months===p.months&&q.timing===p.timing&&q.extras==='0'&&
                [q.lump,q.dynamic].every(v=>Number(v?.replace(',','.'))===0))
            return <div key={i}>
                <p className="my-1">{p.name} gegenüber {products[0].name} · {rate&&monthly&&<>Du zahlst {euros(rate.replace('-',''))} {rate.startsWith('-')?'weniger':'mehr'} im Monat. </>}
                {paid&&<>Über {p.months===products[0].months?display('months',p.months):'die Laufzeiten'} sind das {euros(paid.replace('-',''))} {paid.startsWith('-')?'weniger':'zusätzliche'} Beiträge. </>}
                {expense&&<>Differenz im Kundenaufwand {euros(expense)}.</>}</p>
                <details open={locked}><summary>Alle Hinweise ({list.length})</summary>{list.map(n=><span className="av-tag" key={n.field}>{n.effect}</span>)}</details>
            </div>
        })}
        {!confirmed&&!locked&&<div className="av-actions mt-2">
            {data.notices.some(n=>n.field==='rate')&&<button className="btn btn-primary" onClick={()=>open('quick')}>Beiträge angleichen</button>}
            <button className="btn btn-light" onClick={()=>open('reason')}>Unterschied beibehalten</button>
        </div>}
    </aside>
}

const yieldLabels={indeterminate:'Nicht bestimmbar · kein Nettofluss',no_sign_change:'Kein Vorzeichenwechsel',multiple_roots:'Mehrere mögliche Renditen',repeated_root:'Mehrfache Nullstelle',unsupported_sign_changes:'Zahlungsfolge nicht eindeutig',not_converged:'Keine stabile Lösung',no_root:'Keine Lösung'}
const metrics={paid:'Einzahlungen',expense:'Kundenaufwand',internal:'Im Vertrag',external:'Extern bezahlt',explicit:'Erfasste Kosten',costs:'Gesamtkosten',closing:'Ablauf vor Steuern',gain:'Kundenertrag',real:'Kaufkraft heute',annual:'Kundenrendite p. a.',settlement:'Restablösung'}
const names={regular:'Sparrate',market:'Wertentwicklung',lump:'Einmalanlage',extra:'Zuzahlung',transfer:'Transferverlust'}
const account={internal:'Vertrag',external:'Extern',paid:'Zahlung',growth:'Markt'}
function title(k){return names[k]||fields[k]?.[0]||k}

export function Results({data,ids,customer=false}){
    if(!data?.results)return <p className="av-box">Ergebnis gesperrt. Bitte fehlende Angaben ergänzen und Hinweise prüfen.</p>
    return <>
        {customer&&['mode','months','duration','rate','interval','timing','dynamic','lump','extras','market','basis','inflation'].map(k=>
            <div className="av-row" key={k}><strong>{fields[k][0]}</strong>{ids.map(i=><div key={i}>{display(k,data.products[i][k])}</div>)}</div>)}
        {Object.entries(metrics).map(([k,label])=><div key={k} className={'av-row '+(k==='closing'?'av-highlight':'')}>
            <strong>{label}</strong>{ids.map(i=>{
                const r=data.results[i]
                return <div key={i}>{k==='annual'?r.annual!=null?r.annual.replace('.',',')+' % · eindeutig':(yieldLabels[r.yieldStatus]||'Nicht bestimmbar'):euros(r[k])}
                {k==='costs'&&r.costs==null&&<small> · nur Teilkosten bezifferbar</small>}</div>
            })}
        </div>)}
        <p className="mt-3">Modell {data.model} · Vor Steuern, ohne Verrentung. Keine Garantie oder Produktempfehlung. Der Kundenaufwand umfasst Einzahlungen und externe Zahlungen. Eine Restablösung wird separat ausgewiesen.</p>
        {!customer&&ids.map(i=>{
            const d=data.details[i]
            return <details key={i} className="av-box"><summary>{data.products[i].name} · Kosten und Jahresverlauf</summary>
                {Object.entries(d.breakdown).map(([k,v])=><div key={k}>{title(k)} · {euros(v)}</div>)}
                {d.years.map((y,j)=><details key={j}><summary>Jahr {j+1} · {euros(y.closing)} Kapital · {euros(y.internal)} intern · {euros(y.external)} extern</summary>
                    {d.months.slice(j*12,j*12+12).map((m,n)=><details key={n} className="ms-3"><summary>Monat {j*12+n+1} · {euros(m.opening)} → {euros(m.closing)}</summary>
                        {m.entries.map(([key,time,a,v],b)=><div key={b}>{time==='early'?'Beginn':'Ende'} · {account[a]} · {title(key)} · {euros(v)}</div>)}
                    </details>)}
                </details>)}
            </details>
        })}
    </>
}
