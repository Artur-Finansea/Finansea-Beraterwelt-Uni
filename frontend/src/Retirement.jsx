import {useEffectEvent,useEffect,useRef,useState} from 'react'
import {api} from './api'
import {active,blank,display,euros,example,fields,groups,latestOnly,steps} from './retirement.js'
import {Field,Results,Transfer,Warnings} from './RetirementParts'
import './retirement.css'
import {Simulation} from './VorsorgeSimulation'
import {useReport} from './useReport'
import {Overview,Presentation} from './VorsorgeReport'

const demo=import.meta.env.VITE_LOCAL_DEMO==='true'
const board=()=>[blank('Vertrag A'),blank('Vertrag B')]
const status={ok:'Berechnet',confirmation_required:'Hinweise offen',error:'Eingaben prüfen',incomplete:'Unvollständig'}
const label=p=>p.name||'Ohne Namen'
function changes(before,after){
    return before.flatMap((p,i)=>after[i]?Object.keys(fields).filter(k=>p[k]!==after[i][k])
        .map(k=>label(p)+' · '+fields[k][0]+' '+display(k,p[k])+' → '+display(k,after[i][k])):[label(p)+' entfällt'])
}
function useNarrow(){
    const [small,set]=useState(false)
    useEffect(()=>{
        const media=matchMedia('(max-width: 960px)')
        const update=()=>set(media.matches)
        update()
        media.addEventListener('change',update)
        return ()=>media.removeEventListener('change',update)
    },[])
    return small
}

export default function Retirement({customer,failed}){
    const base='/api/customers/'+customer.id+'/scenarios'
    const [rows,list]=useState(null)
    const [record,set]=useState(null)
    const [message,tell]=useState('')
    function fail(e){if([401,404].includes(e.status))failed(e);else tell(e.message)}
    async function read(id,revision){
        try{
            const row=await api(base+'/'+id+(revision?'?revision='+revision:''))
            set({...row,historical:!!revision})
        }catch(e){fail(e)}
    }
    useEffect(()=>{
        let live=true
        if(!record) api(base).then(r=>{if(live)list(r.rows)}).catch(e=>{if(live)tell(e.message)})
        return ()=>{live=false}
    },[base,record])
    if(record)return <Editor key={[record.id,record.revision,record.historical].join('-')} {...{record,base,customer,read,failed}} close={()=>{list(null);set(null)}}/>
    return <article className="panel mt-3 av">
        <p className="eyebrow">Finanzanalyse</p><h2>Altersvorsorgevergleich</h2>
        <p>Vergleiche Beiträge, Kosten und Kaufkraft in bis zu fünf Varianten.</p>
        {!customer.is_archived&&<div className="av-actions mb-3">
            <button className="btn btn-primary" onClick={()=>set({})}>Neuer Vergleich</button>
            {demo&&<button className="btn btn-light" onClick={()=>set({sample:true})}>Beispiel laden</button>}
        </div>}
        {message&&<p role="alert">{message}</p>}
        {!rows&&!message&&<p role="status">Vergleiche werden geladen …</p>}
        {rows?.map(r=><button key={r.id} className="av-list" onClick={()=>read(r.id)}>
            <strong>{r.names.map(n=>n||"Ohne Namen").join(' · ')}</strong><span>{r.closed?'Abgeschlossen':status[r.status]} · Version {r.revision}</span>
            <small>Zuletzt geändert am {new Date(r.updated).toLocaleString('de-DE')} →</small>
        </button>)}
    </article>
}

function Editor({base,record,customer,close,read,failed}){
    const [products,setProducts]=useState(()=>record.data?.products||(record.sample?example():board()))
    const [step,go]=useState(record.sample?1:record.data?.results?5:0)
    const [saved,saveRow]=useState(record)
    const [dirty,mark]=useState(!record.data)
    const [data,show]=useState(record.data)
    const [proof,confirmInput]=useState(record.data?.token?{token:record.data.token,reason:record.data.reason}:null)
    const [reason,explain]=useState('')
    const [undo,setUndo]=useState(null)
    const [tool,open]=useState('')
    const [error,warn]=useState('')
    const [busy,wait]=useState(false)
    const [templates,store]=useState([])
    const [publicData,present]=useState(null)
    const [rates,setRates]=useState(['',''])
    const [year,setYear]=useState(0)
    const [page,setPage]=useState(0)
    const [changeset,patch]=useState(null)
    const [scope,setScope]=useState('all')
    const [approval,approve]=useState(null)
    function setChanges(next){
        approve(null)
        patch(next)
        warn('')
    }
    const [subset,selectSubset]=useState(null)
    const returnSection=useRef(null)
    const [alternative,choose]=useState(1)
    const [advanced,expand]=useState(false)
    const [retry,refresh]=useState(0)
    const dialog=useRef(null)

    const ticket=useRef(latestOnly())
    const narrow=useNarrow()
    const all=products.map((_,i)=>i)
    const available=!customer.is_archived&&saved.own!==false
    const ids=narrow?[0,Math.min(alternative,products.length-1)]:
        step===5&&available&&subset?subset:all
    const locked=customer.is_archived||record.historical||saved.own===false||saved.data?.closed
    const ready=data?.status==='ok'
    const issues=data&&!ready&&data.status!=='confirmation_required'?data.notices:[]
    const payload={products,...proof}
    function fail(e){
        if([401,404].includes(e.status))failed(e)
        else {
            if(e.status===409&&changeset)approve(null)
            warn(e.message)
        }
    }
    useEffect(()=>{
        const d=dialog.current
        d.showModal()
        return ()=>d.close()
    },[])
    useEffect(()=>{
        if(!dirty)return
        const leave=e=>{e.preventDefault();e.returnValue=true}
        window.addEventListener('beforeunload',leave)
        return ()=>window.removeEventListener('beforeunload',leave)
    },[dirty])
    useEffect(()=>{
        if(locked)return
        api(base+'/templates').then(r=>store(r.items)).catch(e=>warn(e.message))
    },[base,locked])
    const previewError=useEffectEvent(fail)
    const needsPreview=dirty||saved.data?.status==='confirmation_required'
    useEffect(()=>{
        if(!needsPreview||locked)return
        const begin=ticket.current
        const current=begin()
        const timer=setTimeout(async()=>{
            try{
                const result=await api(base+'/preview','POST',{products,...proof})
                if(current())show(result)
            }catch(e){if(current())previewError(e)}
        },300)
        return ()=>{clearTimeout(timer);begin()}
    },[base,products,proof,dirty,locked,retry,needsPreview])
    function navigate(n){
        if(changeset&&n!==5){
            if(!window.confirm('Temporäre Vorschau verlassen und zum Ausgangsfall zurückkehren?'))return
            setChanges(null)
        }
        open('');go(n);expand(false)
        dialog.current.scrollTop=0
    }
    function edit(next,remember=false){
        setChanges(null);setScope('all')
        ticket.current()
        selectSubset(null)
        setUndo(remember?products:null)
        confirmInput(null);explain('');show(null);open('');warn('');mark(true);setProducts(next)
    }
    function change(i,k,v){
        edit(products.map((p,j)=>j===i?{...p,[k]:v}:p))
    }
    function replace(next){
        const diff=changes(products,next)
        if(!diff.length)return true
        if(window.confirm('Eingaben ersetzen?\n'+diff.join('\n'))){
            edit(next,true);return true
        }
        return false
    }
    function leave(){return !dirty||window.confirm('Ungespeicherte Änderungen verwerfen?')}
    async function run(action){
        wait(true);warn('')
        try{await action()}catch(e){fail(e)}finally{wait(false)}
    }
    function save(closed=false){
        if(closed&&!window.confirm('Vergleich endgültig abschließen? Dieser Stand ist danach schreibgeschützt.'))return
        run(async()=>{
            const r=await api(base+(saved.id?'/'+saved.id:''),saved.id?'PUT':'POST',{...payload,revision:saved.revision,closed})
            setProducts(r.data.products);saveRow({...r,own:true});show(r.data.status==='confirmation_required'&&data?.token?{...r.data,token:data.token}:r.data);mark(false);open('')
        })
    }
    const request={
        ...(dirty?payload:{id:saved.id,revision:saved.revision,historical:!!record.historical,products}),
        rates:rates.map(r=>r.trim()).filter(Boolean),selection:ids,
        ...(changeset?{simulation:changeset,...approval}:{})
    }
    const canShare=available
    const report=useReport(base,request,step===5&&ready&&canShare)
    const outputReady=ready&&(step!==5||!!report.view)
    const live=!!changeset
    function restoreSection(){
        if(returnSection.current==null)return
        const target=dialog.current?.querySelector('#vr-'+returnSection.current)
        target?.focus({preventScroll:true})
        target?.scrollIntoView({block:'start'})
        returnSection.current=null
    }
    function move(index){
        setPage(index)
        dialog.current.scrollTop=0
    }
    function leavePresentation(){
        if(document.fullscreenElement)document.exitFullscreen()
        returnSection.current=page
        present(null)
        go(5)
    }
    function customerView(index=0){
        if(!outputReady)return
        if(!window.confirm('Ausgewählte Produkte, Jahreswerte, Annahmen, bestätigte Unterschiede und Kennzahlen für die Kundenansicht freigeben?'))return
        run(async()=>{
            const view=await api(base+'/present','POST',{...request,release:true})
            present(view)
            move(index)
        })
    }
    function add(p){
        const name='Vertrag '+[...'ABCDE'].find(c=>!products.some(v=>v.name==='Vertrag '+c))
        choose(products.length);edit([...products,p?{...p,name}:blank(name)])
    }
    function template(i,v){
        if(!v)return
        const next=products.map((p,j)=>i!==j?p:v==='manual'?blank(p.name):{...p,...templates[Number(v)]})
        replace(next)
    }
    function heading(n){
        const gaps=issues.filter(x=>groups[n].includes(x.field)).length
        if(gaps)return gaps+' Angaben prüfen'
        return [products.length+' Produkte',products.map(p=>p.mode==='Bestand'?'Plan':display('rate',p.rate)).join(' / '),
            products.map(p=>'Beta '+display('beta',p.beta)).join(' / '),products.map(p=>display('market',p.market)).join(' / '),
            products.map(p=>display('fee',p.fee)).join(' / '),data?status[data.status]:'Prüfung läuft'][n]
    }
    const grid={'--cols':ids.length}
    const selection=products.length>2&&narrow&&<label>Alternative <select aria-label="Alternative" value={ids[1]} onChange={e=>choose(Number(e.target.value))}>
        {products.map((p,i)=>i>0&&<option key={i} value={i}>{label(p)}</option>)}</select></label>
    const brand=<span className="av-brand">finansea <span> / Vorsorge</span></span>
    const names=<div className="av-row av-names"><small>Produktvergleich</small>
        {ids.map(i=><div key={i}><small>{i?'Alternative '+i:'Referenz'}</small><strong>{label(products[i])}</strong>
            <span>{ready?euros(data.results[i].closing):'—'} <small>vor Steuern</small>{ready&&<small> · Aufwand {euros(data.results[i].expense)}</small>}</span></div>)}</div>
    useEffect(()=>{
        if(tool)dialog.current.querySelector('.av-tool')?.scrollIntoView({block:'center'})
    },[tool])
    const transfer=tool==='quick'||tool==='all'
    return <dialog ref={dialog} className="av av-dialog" aria-label="Altersvorsorgevergleich" style={grid}
        onCancel={e=>{e.preventDefault();if(publicData){if(document.fullscreenElement)document.exitFullscreen();else leavePresentation()}else if(!busy&&leave())close()}}>
        {publicData?<Presentation view={publicData} {...{page,move,year,setYear}} leave={leavePresentation}/>:<fieldset disabled={busy}>
            <div className="av-top"><div className="av-wrap av-actions">{brand}
                <button onClick={()=>{if(leave())close()}}>← Zur Akte</button>
                <span>{locked?'Schreibgeschützt':dirty?'Ungespeicherte Änderungen':'Gespeichert'} {saved.revision&&'· V'+saved.revision}</span>
                {!locked&&<button className="btn btn-primary" disabled={live||!dirty||!data} onClick={()=>save()}>Speichern</button>}
            </div></div>
            <div className="av-wrap">
                <div className="av-actions av-title"><div className="me-auto"><small className="eyebrow">Finanzanalyse · {customer.customer_number}</small>
                    <h1>Altersvorsorgevergleich</h1></div>
                    {demo&&!locked&&!live&&<button className="btn btn-light" onClick={()=>{if(replace(example()))navigate(1)}}>Beispiel laden</button>}
                    {!locked&&!live&&<button className="btn btn-light" onClick={()=>open(tool==='all'?'':'all')}>Vergleich vereinheitlichen</button>}
                    {undo&&!locked&&!live&&<button className="btn btn-light" onClick={()=>edit(undo)}>Rückgängig</button>}
                    {!customer.is_archived&&saved.own!==false&&<button className="btn btn-primary" disabled={!outputReady} onClick={()=>customerView()}>Kundenansicht</button>}
                </div>
                {saved.revision>1&&!live&&<label>Ältere Stände <select value="" onChange={e=>{if(e.target.value&&leave())read(saved.id,e.target.value)}}>
                    <option value="">Version wählen</option>{Array.from({length:saved.revision-1},(_,i)=><option key={i} value={i+1}>Version {i+1}</option>)}</select></label>}
                <nav aria-label="Vergleichsschritte">{steps.map((s,i)=><button key={s} aria-current={i===step?'step':undefined} onClick={()=>navigate(i)}>
                    <b>{i+1}</b>{s}<small>{live?(i===5?'Vorschau':'Ausgangsfall'):heading(i)}</small></button>)}</nav>
                {error&&<p className="alert alert-danger" role="alert">{error} <button className="btn btn-light" onClick={()=>{warn('');refresh(retry+1)}}>Erneut prüfen</button></p>}
                {selection}{selection&&<small> · Referenz und eine von {products.length-1} Alternativen sichtbar</small>}
                {products.some(p=>p.source==='Fiktives Beispiel')&&<small className="d-block mb-2">Fiktive Beispieldaten · keine realen Tarife</small>}
                <div className="av-tool">{transfer&&<Transfer key={tool} products={products} quick={tool==='quick'} accept={next=>edit(next,true)} cancel={()=>open('')}/>}
                {tool==='reason'&&<div className="av-box"><label>Kurze Begründung (intern)
                    <input className="form-control" value={reason} maxLength={500} onChange={e=>explain(e.target.value)}/></label>
                    <button className="btn btn-primary ms-2" disabled={!reason.trim()||!data?.token} onClick={()=>{
                        ticket.current();confirmInput({token:data.token,reason});mark(true);show(null);navigate(5)
                    }}>Unterschiede bestätigen</button></div>}</div>
                {(step!==5||!ready||!canShare)&&names}
                {step===0&&<small className="d-block my-2">Nur fiktive Produkte. Modell für Fonds und ETF ohne Garantieberechnung. Unbekannte Beträge offen lassen, kostenfreie Positionen mit 0 angeben.</small>}
                <fieldset disabled={locked}>
                {step===0&&<>
                    <div className="av-row"><strong>Produktaktionen</strong>{ids.map(i=><div className="av-actions" key={i}>
                        {i>0&&<button onClick={()=>{edit([products[i],...products.filter((_,j)=>j!==i)]);choose(1)}}>Als Referenz</button>}
                        <button disabled={products.length===5} onClick={()=>add(products[i])}>Duplizieren</button>
                        <button disabled={products.length===2} onClick={()=>{if(window.confirm(label(products[i])+' entfernen?'))edit(products.filter((_,j)=>j!==i),true)}}>Entfernen</button>
                    </div>)}</div>
                    <div className="av-row"><strong>Vorlage verwenden<small>Nur eigene Tarifdaten ohne persönliche Angaben speichern.</small></strong>
                    {ids.map(i=><div key={i}><select aria-label={'Vorlage verwenden '+(i+1)} value="" onChange={e=>template(i,e.target.value)}>
                        <option value="">Vorlage verwenden</option><option value="manual">Manuell eingeben</option>
                        {templates.map((t,j)=><option key={j} value={j}>{t.name} · {t.edition||t.source}</option>)}</select>
                        <button className="av-link" onClick={()=>run(async()=>{
                            const r=await api(base+'/templates','POST',{product:products[i]})
                            store(r.items);window.alert('Eigene Vorlage gespeichert.')
                        })}>Als eigene Vorlage speichern</button></div>)}</div>
                    <button className="btn btn-light my-2" disabled={products.length>=5} onClick={()=>add()}>+ Produkt hinzufügen</button>
                </>}
                {step!==5&&<div className="av-fields">
                {groups[step].map((k,n)=>{
                    if(!ids.some(i=>active(k,products[i]))||step===2&&n>=7&&!advanced)return null
                    return <div key={k}>
                        <div className="av-row"><strong>{fields[k][0]}<small>{fields[k][2]}</small></strong>
                        {ids.map(i=><Field key={i} k={k} p={products[i]} i={i} change={change}
                            different={i>0&&products[i][k]!==products[0][k]}
                            error={issues.find(x=>x.index===i&&x.field===k)?.effect}/>)}</div>
                        {step===1&&k==='rate'&&<Warnings {...{products,data,open,locked}}/>}
                    </div>
                })}
                {step===2&&<button className="btn btn-light" onClick={()=>expand(!advanced)}>Erweiterte Kosten {advanced?'−':'+'}</button>}
                </div>}
                </fieldset>
                {!live&&(step!==1||ids.every(i=>products[i].mode==='Bestand'))&&<Warnings {...{products,data,open,locked}}/>}
                {!live&&!publicData&&data?.reason&&<small>Interne Begründung · {data.reason}</small>}
                {issues.length>0&&<details className="av-box" open={step===5}><summary>{issues.length} Angaben prüfen</summary>
                    {issues.map((n,j)=><div key={j}>{label(products[n.index])} · {fields[n.field]?.[0]||n.field} · {n.effect}</div>)}</details>}
                {step===5&&ready&&canShare&&!narrow&&products.length>2&&<div className="vr-picker">
                    <strong>Auswahl für Übersicht, Präsentation und PDF</strong>
                    {products.map((p,i)=><label key={i}><input type="checkbox" checked={ids.includes(i)}
                        disabled={!i||(ids.length===2&&ids.includes(i))}
                        onChange={e=>selectSubset(all.filter(j=>j===i?e.target.checked:ids.includes(j)))}/>
                        {'ABCDE'[i]} · {p.name}{!i?' (Referenz)':''}</label>)}
                    <button className="btn btn-light" onClick={()=>selectSubset(null)}>Alle zeigen</button>
                </div>}
                {step===5&&ready&&canShare&&<>
                    <Simulation {...{products,scope,setScope,setChanges,approve}} changes={changeset} issue={report.issue}
                        view={report.view} baseline={data.results}/>
                    <Overview {...{base,request,rates,setRates,year,setYear,fail,restoreSection,report,live}} start={customerView}/>
                </>}
                {step===5&&!live&&(ready&&canShare?<details className="av-box"><summary>Alle Kennzahlen und monatliche Buchungen</summary>
                    <Results data={data} ids={ids}/></details>:<Results data={data} ids={ids}/>)}
                <div className="av-actions my-4"><button className="btn btn-light" disabled={!step} onClick={()=>navigate(step-1)}>Zurück</button>
                    <span className="me-auto" role="status">{live?'Temporäre Simulation':data?status[data.status]:'Vorschau wird aktualisiert …'}</span>
                    {step<5?<button className="btn btn-primary" onClick={()=>navigate(step+1)}>Weiter →</button>:
                    !locked&&<button className="btn btn-primary" disabled={live||!ready} onClick={()=>save(true)}>Vergleich abschließen</button>}
                </div>
            </div>
        </fieldset>}
    </dialog>
}
