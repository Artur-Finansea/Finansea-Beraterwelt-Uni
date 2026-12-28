import {useEffect,useState} from 'react'
import {api} from './api'
import {contractCount,contractDetails,basis,standard,eur,demoContracts,demoPlan} from './insuranceData'
import {Comparison,Presentation,Totals} from './InsuranceView'
import {ContractEditor,PlanEditor} from './InsuranceForms'
import './insurance.css'

function Preview({base,data,onDenied}) {
    const [result,display]=useState(null)
    useEffect(()=>{
        let live=true
        const timer=setTimeout(async()=>{
            try{
                const view=await api(base+'/preview','POST',data)
                if(live) display({view,data})
            }catch(e){
                if(live){
                    if([401,404].includes(e.status)) onDenied(true)
                    else display({error:e.message,data})
                }
            }
        },400)
        return ()=>{live=false;clearTimeout(timer)}
    },[base,data,onDenied])
    if(result?.data!==data) return <p>Vergleich wird berechnet …</p>
    return result.error?<p role="alert">{result.error}</p>:<Comparison view={result.view}/>
}

export default function Insurance({cid}) {
    const base='/api/customers/'+cid+'/contracts'
    const [file,load]=useState(null)
    const [editor,edit]=useState(null)
    const [saved,select]=useState(null)
    const [shown,show]=useState(false)
    const [busy,wait]=useState(false)
    const [message,tell]=useState('')
    const [denied,deny]=useState(false)
    useEffect(()=>{
        let active=true
        async function refresh(){
            try{
                const data=await api(base)
                if(active) load(data)
            }catch(e){if(active) tell(e.message)}
        }
        refresh()
        async function verify(){
            try{await api('/api/customers/'+cid)}
            catch(e){if(active && [401,403,404].includes(e.status)) deny(true)}
        }
        const timer=setInterval(verify,30000)
        window.addEventListener('focus',verify)
        return ()=>{active=false;clearInterval(timer);window.removeEventListener('focus',verify)}
    },[base,cid])
    useEffect(()=>{
        if(!editor)return
        function warn(e){e.preventDefault();e.returnValue=true}
        window.addEventListener('beforeunload',warn)
        return ()=>window.removeEventListener('beforeunload',warn)
    },[editor])
    async function run(fn){
        wait(true);tell('')
        try{await fn()}catch(e){
            if([401,404].includes(e.status)) deny(true)
            tell(e.message)
        }finally{wait(false)}
    }
    if(denied) return <p role="alert">Zugriff beendet. Bitte Akte erneut öffnen.</p>
    if(!file) return <p>{message||'Bestand wird geladen …'}</p>
    const {contracts,options,plans,archived,current}=file
    const plan=editor?.type==='plan'
    const view=saved?.view || current
    const path=saved?base+'/plans/'+saved.id+'/'+saved.number:base
    const error=message && <p className="alert alert-danger" role="alert">{message}</p>
    function begin(type,data){
        tell('')
        edit({type,data})
    }
    async function open(id,number){
        const result=await api(base+'/plans/'+id+'/'+number)
        select({...result,id,number})
    }
    async function save(closed=false){
        if(closed && !window.confirm('Konzept dauerhaft abschließen? Bitte Freigabe und Maßnahmen vorher prüfen.')) return
        const data=editor.data
        const url=base+(plan?'/plans':'')+(data.id?'/'+data.id:'')
        const result=await api(url,data.id?'PATCH':'POST',plan?{...data,closed}:data)
        edit(null);select(null)
        load(await api(base))
        if(plan) await open(result.id,result.revision)
    }
    async function demo(){
        if(!window.confirm('Zwei fiktive Verträge und ein Vergleichskonzept in dieser leeren Demo-Akte speichern?'))return
        for(const c of demoContracts) await api(base,'POST',c)
        const data=await api(base)
        load(data)
        const result=await api(base+'/plans','POST',{...demoPlan(data.contracts),basis:basis(data.contracts)})
        load(await api(base))
        await open(result.id,result.revision)
    }
    function resume(){
        const previous=basis(view.rows.filter(r=>r.current).map(r=>r.current))
        if(JSON.stringify(previous)!==JSON.stringify(basis(contracts)) &&
            !window.confirm('Bestand seit dieser Version geändert. Mit aktuellem Bestand neu vergleichen und alle Bewertungen überprüfen?')) return
        begin('plan',{id:saved.id,revision:saved.number,name:view.name,cost:view.cost||'',next:view.next,
            actions:saved.actions,shared:view.shared,basis:basis(contracts)})
    }
    const selected=plans.find(p=>p.id===saved?.id)
    const set=data=>edit({...editor,data})
    if(editor)return <section className="insurance panel">
        <h2>{plan?'Optimierungskonzept':'Versicherungsvertrag'}</h2>
        <p>Nur fiktive Angaben, keine Gesundheitsdaten. Angaben außerhalb der internen Verwaltung erscheinen in Kundenausgaben.</p>
        <fieldset disabled={busy}>
            {plan?<PlanEditor {...{data:editor.data,set,options,contracts}}/>:<ContractEditor {...{data:editor.data,set,options}}/>}
            <div className="ins-actions">
                {error}
                <button className="btn btn-primary" onClick={()=>run(()=>save())}>{plan?'Entwurf speichern':'Vertrag speichern'}</button>
                {plan && <button className="btn btn-outline-secondary" onClick={()=>run(()=>save(true))}>Konzept abschließen</button>}
                <button className="btn btn-link" onClick={()=>{edit(null);tell('')}}>Abbrechen</button>
            </div>
            {plan && <Preview base={base} data={editor.data} onDenied={deny}/>}
        </fieldset>
    </section>
    return <section className="insurance panel">
        <div className="spread"><div><p className="eyebrow">Versicherungsspiegel · {contractCount(contracts.length)}</p>
            <h2>{saved?view.name:'Deine aktuelle Absicherung'}</h2></div>
            <div className="ins-buttons">
                <button className="btn btn-primary" onClick={()=>show(true)}>Kundenansicht</button>
                <a className="btn btn-outline-secondary" href={path+'/pdf'} download>{saved?'Vergleich':'Bestand'} als PDF</a>
            </div></div>
        {error}
        <fieldset disabled={busy}>
            <div className="ins-buttons my-3">
                <label>Ansicht<select className="form-select" value={saved?.id||''} onChange={e=>{
                    const p=plans.find(x=>x.id===Number(e.target.value))
                    if(p)run(()=>open(p.id,p.revision))
                    else select(null)
                }}><option value="">Aktueller Bestand</option>{plans.map(p=>
                    <option key={p.id} value={p.id}>#{p.id} · {p.name} · {p.closed?'Abgeschlossen':'Entwurf'}</option>)}</select></label>
                {saved?.history && <label>Historischer Stand<select className="form-select" value={saved.number}
                    onChange={e=>run(()=>open(saved.id,Number(e.target.value)))}>
                    {Array.from({length:selected.revision},(_,i)=><option key={i} value={i+1}>Version {i+1}</option>)}</select></label>}
                {!archived && <>
                    {!saved && <button className="btn btn-outline-secondary" onClick={()=>begin('contract',{sector:'Privathaftpflicht',features:standard('Privathaftpflicht')})}>+ Vertrag</button>}
                    <button className="btn btn-outline-secondary" onClick={()=>begin('plan',{name:'',actions:[],basis:basis(contracts)})}>+ Konzept</button>
                    {saved && !selected.closed && selected.revision===saved.number && <button className="btn btn-primary" onClick={resume}>Entwurf fortsetzen</button>}
                    {import.meta.env.VITE_LOCAL_DEMO==='true' && !contracts.length && !plans.length &&
                        <button className="btn btn-link" onClick={()=>run(demo)}>Demobeispiel laden</button>}
                </>}
            </div>
            {saved?<><p>{view.closed?'Abgeschlossen':'Entwurf'} · Version {saved.number} · {view.editor} · {new Date(view.created).toLocaleString('de-DE')} · gespeicherter Bestand</p>
                <Comparison key={path} view={view}/></>:<>
                <Totals view={current}/>
                {!contracts.length && <p>Noch keine Verträge erfasst. Beginne mit „+ Vertrag“.</p>}
                {contracts.map((c,i)=><div className="ins-box spread" key={c.id}>
                    <div><small>#{c.id} · {c.status} · {c.review}</small><h3 className="mt-1">{c.sector}</h3>
                        {contractDetails(c.company,c.tariff,c.number)}</div>
                    <div><b>{eur(current.rows[i].monthly[0])} / Monat</b><br/>{eur(c.premium||null)} · {c.frequency}</div>
                    {!archived && <button className="btn btn-outline-secondary" onClick={()=>begin('contract',c)}>Vertrag bearbeiten</button>}
                </div>)}
                <small>Pro Monat = jährliche Zahlungen / 12. Beantragte, beendete und beitragsfreie Verträge zählen nicht.</small>
            </>}
        </fieldset>
        {shown && <Presentation view={view} plan={!!saved} close={()=>show(false)}/>}
    </section>
}
