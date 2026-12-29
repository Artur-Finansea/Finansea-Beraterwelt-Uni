import {useState} from 'react'
import {euros, fields} from './retirement'
import {adjust} from './useReport'

const controls=[
    ['market','Marktrendite','% p. a.',-10,15,0.25],
    ['inflation','Inflation','% p. a.',-3,10,0.1],
    ['rate','Sparrate','€ je Zahlung',0,1000,5],
    ['months','Laufzeit','Jahre',1,60,1]
]
const codes='ABCDE'
const years=t=>String(Math.floor(Number(t)/12))
const number=v=>Number(String(v).replace(',','.'))
const pretty=(field,value)=>field==='months'?years(value)+' J.'+(Number(value)%12?' '+Number(value)%12+' Mon.':''):value.replace('.',',')

export function Simulation({products,changes,setChanges,scope,setScope,issue,approve,view,baseline}){
    const [expanded,expand]=useState(false)
    const [reason,explain]=useState('')
    const selected=products.map((p,i)=>({...p,...changes?.[i]})).filter((_,i)=>scope==='all'||scope===String(i))
    const existing=selected.some(p=>p.mode==='Bestand')
    function update(key,value){
        explain('')
        const next=adjust(products,changes,scope,key,value)
        setChanges(next.some(v=>Object.keys(v).length)?next:null)
    }
    function reset(){
        explain('')
        setChanges(null)
        setScope('all')
    }
    const group=products.length===2?'Beide Varianten':'Alle Varianten'
    return <section className={'vr-sim'+(changes?' vr-live':'')} aria-label="Was wäre, wenn …?">
        <div className="vr-sim-title">
            <button type="button" className="vr-disclose" aria-expanded={expanded} onClick={()=>expand(!expanded)}>
                <span aria-hidden="true">{expanded?'−':'+'}</span> Was wäre, wenn …?</button>
            <select aria-label="Geltungsbereich" value={scope} onChange={e=>setScope(e.target.value)}>
                <option value="all">{group}</option>
                {products.map((p,i)=><option key={i} value={i}>Nur {codes[i]} · {p.name}</option>)}
            </select>
            <button className="btn btn-light" title="6 % Marktrendite für die gewählte Auswahl" onClick={()=>{expand(true);update('market','6')}}>6 % simulieren</button>
            {changes&&<button className="av-link" onClick={reset}>Zurücksetzen</button>}
            <small>{changes?'Vorschau · nicht gespeichert':'Temporär · ohne Speichern'}</small>
        </div>
        {expanded&&<>
            <div className="vr-sliders">
                {controls.map(([key,title,unit,min,max,step])=>{
                    const values=selected.map(p=>p[key]??'')
                    const mixed=new Set(values).size>1
                    const locked=existing&&['rate','months'].includes(key)
                    const value=mixed||locked?'':values[0]
                    const raw=key==='months'&&value?years(value):value
                    const numeric=number(raw||min)
                    const rest=key==='months'&&value?Number(value)%12:0
                    function set(v){
                        if(key==='months'){
                            if(!/^\d{0,3}$/.test(v))return
                            update(key,v===''?'':String(Number(v)*12+rest))
                        }else update(key,v)
                    }
                    return <div key={key} className="vr-slider">
                        <label>{title}<span><input aria-label={title+' simulieren'} disabled={locked}
                            inputMode={key==='months'?'numeric':'decimal'} value={raw} maxLength={36}
                            placeholder={locked?'Plan':mixed?'divers':'–'} onChange={e=>set(e.target.value)}/>{unit}</span></label>
                        <input type="range" min={min} max={max} step={step} disabled={locked} aria-label={title+' Regler'}
                            value={Number.isFinite(numeric)?Math.max(min,Math.min(max,numeric)):min}
                            onChange={e=>set(e.target.value)}/>
                        <small>{locked?'Bestandsplan bleibt erhalten':mixed?'Verschiedene Werte · Eingabe gleicht an':
                            rest?'Zusätzlich '+rest+' Mon.':numeric>max||numeric<min?'Außerhalb des Reglerbereichs · Eingabe wird geprüft':
                            key==='months'?'Durchgehende Beiträge folgen der Laufzeit':key==='rate'?'Jeweils zum Zahlungstermin':'Effektiver Jahreswert'}</small>
                    </div>
                })}
            </div>
            <small>Der Geltungsbereich gilt für die nächste Änderung. Exakte Werte direkt eintippen. Bei Bestand sind nur Rendite und Inflation veränderbar.</small>
        </>}
        {changes&&<div className="vr-change">{changes.map((patch,i)=>Object.keys(patch).length>0&&<div key={i}>
            <strong>{codes[i]}</strong> · {Object.entries(patch).map(([k,v])=>fields[k][0]+' '+pretty(k,products[i][k])+' → '+(v?pretty(k,v):'offen')+(k==='months'?'':k==='rate'?' €':' %')).join(' · ')}
        </div>)}</div>}
        {issue&&<div className="vr-check" role="alert">
            <strong>{issue.status==='confirmation_required'?'Abweichungen der Vorschau prüfen':'Vorschau nicht möglich'}</strong>
            <ul>{issue.notices.map((n,i)=><li key={i}>{codes[n.index]} · {fields[n.field]?.[0]||'Vergleich'} · {n.effect}{n.delta!=null&&' · '+euros(n.delta)}</li>)}</ul>
            {issue.token&&<div className="av-actions"><label>Begründung zur Simulation (intern)
                <input className="form-control" value={reason} maxLength={500} onChange={e=>explain(e.target.value)}/></label>
                <button className="btn btn-primary" disabled={!reason.trim()} onClick={()=>approve({simulationToken:issue.token,simulationReason:reason})}>Abweichungen bestätigen</button><small>Gilt für diese Eingaben bis 15 Minuten nach der Prüfung.</small></div>}
        </div>}
        {changes&&view&&<div className="vr-compare">{view.products.map(p=>{
            const before=baseline[codes.indexOf(p.code)]
            return <div key={p.code}><strong>{p.code} · Endkapital</strong> Ausgangsfall {euros(before.closing)} → <b>Vorschau {euros(p.closing)}</b>
                <small>Kaufkraft {euros(before.real)} → {euros(p.real)}</small></div>
        })}</div>}
    </section>
}
