import { useEffect, useEffectEvent, useRef, useState } from 'react'
import { api } from './api'
import { Guide } from './Guide'
import { phase, phases, project, steps } from './guideData'
import './meeting.css'

const path = id => '/api/customers/'+id+'/meetings'
const today = () => new Date().toLocaleDateString('sv-SE')
const display = date => date.split('-').reverse().join('.')

export function MeetingList({customer,open,failed}) {
    const [list,setList] = useState([])
    const [pending,setPending] = useState(false)
    const report = useEffectEvent(failed)
    const base = path(customer.id)
    useEffect(()=>{
        let live = true
        api(base).then(r=>{if(live) setList(r.meetings)}).catch(e=>{if(live) report(e)})
        return ()=>{live=false}
    },[base])
    async function enter(id) {
        setPending(true)
        try {
            const record = await (id ? api(base+'/'+id) : api(base,'POST',{date:today()}))
            open({customer,record})
            window.scrollTo(0,0)
        } catch(e) {failed(e)}
        finally {setPending(false)}
    }
    return <article className="panel mt-3">
        <div className="spread"><h2 className="h4">Erstgespräche</h2>
            {!customer.is_archived && <button className="btn btn-primary" disabled={pending} onClick={()=>enter()}>Erstgespräch starten</button>}</div>
        {list.map(m=><div className="spread border-top pt-3 mt-3" key={m.id}>
            <span>{display(m.date)} · {m.author} · {m.status}{m.restricted && ' · Freigegebene Inhalte'}</span>
            <button className="btn btn-outline-secondary" disabled={pending} onClick={()=>enter(m.id)}>
                {m.status==='Entwurf' && !customer.is_archived ? 'Fortsetzen':'Öffnen'}</button>
        </div>)}
    </article>
}

export function Presentation({step,data,results,move,exit}) {
    const [compact,setCompact] = useState(false)
    async function fullscreen() {
        try {
            if (document.fullscreenElement) await document.exitFullscreen()
            else await document.documentElement.requestFullscreen()
        } catch {setCompact(true)}
    }
    return <main className={'showcase'+(compact?' compact':'')}>
        <div className="spread"><div className="wordmark"><span>F</span>Finansea</div>
            <button className="btn" onClick={compact ? ()=>setCompact(false) : fullscreen}>
                {compact?'Fensteransicht beenden':'Vollbild'}</button></div>
        <article key={step}><Guide customer step={step} data={data} results={results} model={results?.model}/></article>
        <div className="spread"><button className="btn" disabled={!step} onClick={()=>move(step-1)}>← Zurück</button>
            <button className="btn" onClick={()=>{
                if(document.fullscreenElement) document.exitFullscreen()
                exit()
            }}>Ansicht verlassen</button>
            <button className="btn" disabled={step===9} onClick={()=>move(step+1)}>Weiter →</button></div>
    </main>
}

export default function Meeting({record,customer,close,signOut}) {
    const [draft,setDraft] = useState(record)
    const [step,setStep] = useState(record.restricted ? 9 : record.answers.step)
    const [show,setShow] = useState(false)
    const [error,setError] = useState('')
    const [busy,setBusy] = useState(false)
    const [dirty,setDirty] = useState(false)
    const [locking,setLocking] = useState(false)
    const revision = useRef(record.revision)
    const saving = useRef(false)
    const latest = useRef(record)
    const endpoint = path(customer.id)+'/'+record.id
    const editable = draft.status==='Entwurf' && !customer.is_archived
    const data = draft.answers
    const model = draft.results?.model
    const restricted = record.restricted
    function update(next) {
        if (!editable) return
        setError('')
        latest.current=next
        setDraft(next)
        setDirty(true)
    }
    function set(key,value) {
        update({...draft,answers:{...data,[key]:value}})
    }
    function move(index) {
        setStep(index)
        if (!show && editable && !locking) set('step',index)
        window.scrollTo(0,0)
    }
    function failed(e) {
        if(e.status===401) return signOut()
        if(e.status===404) return close(null)
        setError(e.message || 'Speichern fehlgeschlagen.')
    }
    async function save(status='Entwurf',leave=false) {
        if (saving.current) return
        setLocking(leave)
        saving.current=true
        setBusy(true)
        const current=latest.current
        try {
            const result=await api(endpoint,'PATCH',{revision:revision.current,status,
                date:current.date,answers:current.answers})
            revision.current=result.revision
            if(latest.current===current) {
                setDirty(false)
                setError('')
                setDraft(result)
                latest.current=result
                if(leave) close(customer)
            }
        } catch(e) { failed(e) }
        finally { saving.current=false; setBusy(false); setLocking(false) }
    }
    const autosave = useEffectEvent(()=>save())
    const report = useEffectEvent(failed)
    useEffect(()=>{
        if(!dirty || busy || error) return
        const timer=setTimeout(autosave,600)
        return ()=>clearTimeout(timer)
    },[draft,dirty,busy,error])
    useEffect(()=>{
        if (!dirty) return
        const warn=e=>{e.preventDefault();e.returnValue=true}
        window.addEventListener('beforeunload',warn)
        return ()=>window.removeEventListener('beforeunload',warn)
    },[dirty])
    useEffect(()=>{
        let live=true
        function check() {
            const requestedRevision=revision.current
            api(endpoint).then(r=>{
                if(live && r.restricted!==restricted) return close(null)
                if(live && !saving.current && requestedRevision===revision.current && revision.current!==r.revision)
                    setError('Neuere Version vorhanden. Bitte erneut öffnen.')
            }).catch(e=>{if(live) report(e)})
        }
        const timer=setInterval(check,30000)
        window.addEventListener('focus',check)
        return ()=>{live=false;clearInterval(timer);window.removeEventListener('focus',check)}
    },[endpoint,restricted,close])
    function finish(status) {
        if(window.confirm('Gespräch als „'+status+'“ festschreiben? Danach ist es schreibgeschützt.')) save(status,true)
    }
    if(show) {
        const safe=restricted ? data : project(data)
        const results=restricted || data.share?.includes('numbers') ? draft.results : undefined
        return <Presentation {...{step,move,results}} data={safe} exit={()=>{setShow(false);window.scrollTo(0,0)}}/>
    }
    return <main className="meeting">
        <header className="spread"><div><b>Finansea · Erstgespräch</b><br/>{customer.first_name} {customer.last_name} · {customer.customer_number}</div>
            <span role="status">{!editable ? draft.status : error ? 'Nicht gespeichert' : busy ? 'Speichert …' : dirty ? 'Änderungen ausstehend' : 'Gespeichert'}</span>
            <div className="d-flex flex-wrap gap-2">
                <button className="btn btn-outline-light" disabled={dirty || busy || !!error} onClick={()=>{setShow(true);window.scrollTo(0,0)}}>Präsentieren</button>
                <button className="btn btn-light text-dark" disabled={busy} onClick={()=>{
                    if(!dirty) close(customer)
                    else save('Entwurf',true)
                }}>{editable?'Pausieren':'Zur Akte'}</button>
            </div></header>
        <div className="meetingGrid">
            <aside><b>{draft.author} · {draft.status}</b>
                <label>Gesprächsdatum<input type="date" className="form-control" value={draft.date} disabled={!editable || locking} onChange={e=>update({...draft,date:e.target.value})}/></label>
                {!restricted && <progress value={step+1} max={steps.length} aria-label="Abschnitt"/>}
                {!restricted && phases.map((title,i)=><div key={title}><p className="eyebrow">{title}</p>
                    {steps.map(([name],j)=>phase(j)===i && <button key={j} aria-current={j===step?'step':undefined} onClick={()=>move(j)}>{j+1} · {name}</button>)}</div>)}
            </aside>
            <article className="panel">
                {error && <div role="alert" className="alert alert-danger">{error}
                    {dirty && <button className="btn btn-link" onClick={()=>{if(window.confirm('Lokale Änderungen verwerfen?')) close(customer)}}>Änderungen verwerfen</button>}</div>}
                {restricted ? <><h1>Freigegebene Inhalte</h1><Guide customer step={9} data={data} results={draft.results}/></> :
                    <><div className="tip"><b>Intern · </b>{steps[step][3]} Nur fiktive Angaben, keine Gesundheitsdaten.</div>
                    <fieldset disabled={!editable || locking}>
                        {editable && step>=3 && step<=7 && <label className="mb-3">
                            <input type="checkbox" checked={!!data.share?.includes('numbers')}
                                onChange={e=>set('share',e.target.checked?[...(data.share || []),'numbers']:data.share.filter(k=>k!=='numbers'))}/>
                            {' '}Alle Recheneingaben und Ergebnisse für Präsentation und nach Abschluss für nachfolgende Berater freigeben
                        </label>}
                        <Guide {...{step,data,set,model}} results={editable?undefined:draft.results}/>
                        <label className="w-100 mt-4">Interne Gesprächsnotizen
                            <textarea className="form-control" rows={3} maxLength={800} value={data.notes || ''} onChange={e=>set('notes',e.target.value)}/></label>
                    </fieldset></>}
                <div className="spread mt-4">
                    {!restricted && <button className="btn btn-outline-secondary" disabled={!step} onClick={()=>move(step-1)}>← Zurück</button>}
                    {!restricted && step<9 && <button className="btn btn-primary" onClick={()=>move(step+1)}>Weiter →</button>}
                    {step===9 && editable && <><button className="btn btn-outline-danger" disabled={busy} onClick={()=>finish('Abgebrochen')}>Gespräch abbrechen</button>
                        <button className="btn btn-primary" disabled={busy} onClick={()=>finish('Abgeschlossen')}>Gespräch abschließen</button></>}
                </div>
            </article>
        </div>
    </main>
}
