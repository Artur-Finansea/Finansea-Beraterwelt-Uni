import { useEffect, useEffectEvent, useRef, useState } from 'react'
import { api } from './api'
import { Summary } from './Guide'
import './history.css'
import Insurance from './Insurance'

const endpoint = row => '/api/customers/'+row.customer_id+'/history/'+row.id
const display = date => date.split('-').reverse().join('.')
const labels = {
    wishes:'Wünsche und Bedürfnisse', sectors:'Besprochene Versicherungssparten',
    needs:'Festgestellter Handlungsbedarf', recommendations:'Empfehlungen', reasons:'Begründungen',
    decisions:'Kundenentscheidungen', questions:'Offene Fragen', agreements:'Vereinbarungen',
}
const empty = {q:'',kind:'',status:'',from:'',to:'',customer_id:''}

export function Timeline({rows,enter}) {
    if (!rows.length) return <p className="text-center py-4">Keine Gespräche für diese Auswahl.</p>
    return <ol className="timeline">{rows.map(row=>{
        const editable=!row.archived && row.format!=='legacy' && ['Entwurf','Geplant'].includes(row.status)
        return <li key={row.id}>
            <time dateTime={row.date}>{display(row.date)}</time>
            <div className="event">
                <div className="spread"><b>{row.kind}</b><span className="stage" data-stage={row.status}>{row.status}</span></div>
                {row.subject!==row.kind && <p>{row.subject}</p>}
                <div className="spread"><div><strong>{row.customer}</strong> · {row.number}
                    <br/><small>Berater · {row.author}{row.restricted && ' · Nur Freigaben'}{row.archived && ' · Archiv'}</small></div>
                    <button className="btn btn-outline-secondary" onClick={()=>enter(row)}>
                        {editable?'Fortsetzen':'Details'} →</button></div>
            </div>
        </li>
    })}</ol>
}

export function Filters({options,value,change,customers}) {
    const bind = key => ({value:value[key],onChange:e=>change({...value,[key]:e.target.value})})
    return <div className="historyFilters">
        <label>Suche<input className="form-control" type="search" maxLength={200} placeholder="Kunde, Nummer, Anlass, Berater" {...bind('q')}/></label>
        {customers && <label>Kunde<select className="form-select" {...bind('customer_id')}><option value="">Alle Kunden</option>
            {customers.map(c=><option key={c.id} value={c.id}>{c.last_name}, {c.first_name} · {c.customer_number}</option>)}</select></label>}
        <label>Gesprächsart<select className="form-select" {...bind('kind')}><option value="">Alle Arten</option>
            {['Erstgespräch',...options.kinds,'Beratung'].map(k=><option key={k}>{k}</option>)}</select></label>
        <label>Status<select className="form-select" {...bind('status')}><option value="">Alle</option>
            {options.statuses.map(k=><option key={k}>{k}</option>)}</select></label>
        <label>Von<input type="date" className="form-control" {...bind('from')}/></label>
        <label>Bis<input type="date" className="form-control" {...bind('to')}/></label>
        <button className="btn btn-link" onClick={()=>change(empty)}>Zurücksetzen</button>
    </div>
}

export function NewAdvice({kinds,create,busy}) {
    const [today]=useState(()=>new Date().toLocaleDateString('sv-SE'))
    return <form className="newAdvice" onSubmit={e=>{
        e.preventDefault()
        create(Object.fromEntries(new FormData(e.currentTarget)))
    }}>
        <h3 className="h5">Beratung anlegen</h3>
        <p>Freigegebene Ziele, Erwartungen und Vereinbarungen aus dem letzten passenden Erstgespräch werden übernommen.</p>
        <div className="fields">
            <label>Gesprächsart<select name="kind" className="form-select">{kinds.map(k=><option key={k}>{k}</option>)}</select></label>
            <label>Gesprächsdatum<input name="date" required type="date" defaultValue={today} className="form-control"/></label>
            <label>Gesprächsanlass<input name="subject" required maxLength={255} className="form-control"/></label>
            <label>Startstatus<select name="status" className="form-select"><option>Entwurf</option><option>Geplant</option></select></label>
        </div>
        <button disabled={busy} className="btn btn-primary">Gespräch anlegen</button>
    </form>
}

export function AdviceForm({record,busy,save,changed}) {
    const [data,setData] = useState({...record.fields,date:record.date,subject:record.subject,
        shared:record.shared,notes:record.notes,revision:record.revision})
    const editable=!record.archived && ['Geplant','Entwurf'].includes(record.status)
    function bind(key) {
        return {value:data[key] || '',onChange:e=>{
            setData({...data,[key]:e.target.value})
            changed(true)
        }}
    }
    function submit(e) {
        e.preventDefault()
        const status=e.nativeEvent.submitter?.value || 'Entwurf'
        if (['Abgeschlossen','Abgebrochen'].includes(status) &&
            !window.confirm('Als „'+status+'“ festschreiben? Nur noch Nachträge bei abgeschlossenen Gesprächen möglich.')) return
        save({...data,status})
    }
    return <form onSubmit={submit}>
        {record.source && <details className="source007">
            <summary>Freigaben aus dem Erstgespräch vom {display(record.source.date)}</summary>
            <Summary data={record.source.answers} results={record.source.results}/>
        </details>}
        <fieldset disabled={!editable || busy}>
            <div className="fields">
                <label>Gesprächsdatum<input type="date" required className="form-control" {...bind('date')}/></label>
                <label>Gesprächsanlass<input required maxLength={255} className="form-control" {...bind('subject')}/></label>
                {Object.entries(labels).map(([k,label])=><label key={k}>{label}
                    <textarea rows={3} className="form-control" maxLength={k==='wishes'?2500:1200} {...bind(k)}/></label>)}
                <label>Folgetermin<input className="form-control" type="datetime-local" {...bind('followup')}/></label>
                {!record.restricted && <label>Interne Gesprächsnotizen<textarea rows={3} className="form-control" maxLength={1200} {...bind('notes')}/></label>}
            </div>
            {!record.restricted && <label><input type="checkbox" checked={data.shared}
                onChange={e=>{setData({...data,shared:e.target.checked});changed(true)}}/> Beratungsinhalte nach Abschluss für nachfolgende Berater freigeben. Interne Notizen bleiben geschützt.</label>}
        </fieldset>
        {editable && <div className="spread mt-3">
            <button disabled={busy} className="btn btn-primary" value="Entwurf">Entwurf speichern</button>
            <button disabled={busy} className="btn btn-outline-secondary" value="Geplant">Als geplant speichern</button>
            <button disabled={busy} className="btn btn-outline-danger" value="Abgebrochen">Gespräch abbrechen</button>
            <button disabled={busy} className="btn btn-primary" value="Abgeschlossen">Abschließen</button>
        </div>}
    </form>
}

export function Addenda({record,busy,append,changed}) {
    return <section className="additions">
        <h3 className="h5">Nachträge</h3>
        {record.addenda.map(a=><article key={a.id}><b>{a.author}</b> · {new Date(a.created).toLocaleString('de-DE')} · {a.shared?'Freigegeben':'Intern'}
            <p>{a.body}</p></article>)}
        {!record.archived && <form onSubmit={e=>{
            e.preventDefault()
            const form=new FormData(e.currentTarget)
            append({body:form.get('body'),shared:form.has('shared')})
        }} onChange={()=>changed(true)}>
            <label className="w-100">Ergänzung zum Abschluss
                <textarea required maxLength={1200} className="form-control" name="body"/></label>
            <div className="spread mt-2"><label><input type="checkbox" name="shared"/> Für weitere berechtigte Berater freigeben</label>
                <button disabled={busy} className="btn btn-primary">Nachtrag festschreiben</button></div>
        </form>}
    </section>
}

function Detail({record,close,run,busy,error,openFirst,notice}) {
    const dialog = useRef(null)
    const [insuranceOpened,setInsuranceOpened] = useState(false)
    const [dirty,changed] = useState(false)
    const version=record.revision+'-'+record.addenda.length
    useEffect(()=>{
        const el=dialog.current
        el.showModal()
        return ()=>el.close()
    },[])
    useEffect(()=>{
        if (!dirty) return
        function warn(e) {e.preventDefault();e.returnValue=true}
        window.addEventListener('beforeunload',warn)
        return ()=>window.removeEventListener('beforeunload',warn)
    },[dirty])
    function leave() {
        if (!busy && (!dirty || window.confirm('Ungespeicherte Eingaben verwerfen?'))) close()
    }
    async function send(data,addition=false) {
        if(await run(()=>api(endpoint(record)+(addition?'/addenda':''),addition?'POST':'PATCH',data),
            addition?'Nachtrag gespeichert.':'Gespräch gespeichert.')) changed(false)
        dialog.current?.scrollTo(0,0)
    }
    return <dialog className="consultDialog" ref={dialog} onCancel={e=>{e.preventDefault();leave()}} aria-label="Gesprächsdetails">
        <div className="spread"><span className="eyebrow">{record.customer} · {record.number}</span>
            <button className="btn btn-outline-secondary" onClick={leave}>Zurück zum Verlauf</button></div>
        <h2>{record.kind}</h2>
        <p>{display(record.date)} · {record.author} · {record.status}{record.restricted && ' · Nur Freigaben'}</p>
        <small>Nur fiktive Angaben. Keine Gesundheitsdaten eingeben.</small>
        {error && <p className="alert alert-danger" role="alert">{error}</p>}
        {notice && !dirty && <p className="alert alert-success" role="status">{notice}</p>}
        {record.format==='first' && <button className="btn btn-primary d-block mt-3" disabled={busy || dirty} onClick={openFirst}>Erstgespräch öffnen</button>}
        {record.format==='legacy' && <article><h3>{record.subject}</h3><p>{record.notes}</p><small>Altbestand · schreibgeschützt</small></article>}
        {record.format==='advice' && <AdviceForm key={version} {...{record,changed,busy}} save={data=>send(data)}/>}
        {record.format==='advice' && <details className="mt-3" onToggle={e=>{if(e.currentTarget.open)setInsuranceOpened(true)}}>
            <summary>Versicherungsspiegel öffnen</summary>
            {insuranceOpened && <Insurance key={record.customer_id} cid={record.customer_id}/>}
        </details>}
        {record.status==='Abgeschlossen' && <Addenda key={'add'+version} {...{record,changed,busy}} append={data=>send(data,true)}/>}
    </dialog>
}

export default function History({customer,openMeeting,signOut}) {
    const [filters,setFilters]=useState(empty)
    const [customers,setCustomers]=useState([])
    const [data,setData]=useState({kinds:[],statuses:[],rows:null})
    const [record,setRecord]=useState(null)
    const [adding,setAdding]=useState(false)
    const [busy,setBusy]=useState(false)
    const [error,setError]=useState('')
    const [notice,setNotice]=useState('')
    const cid=customer?.id
    const base='/api/customers/'+cid
    function fail(e) {
        if(e.status===401) return signOut()
        if(e.status===404) setRecord(null)
        setError(e.status?e.message:'Verbindung fehlgeschlagen.')
    }
    const report=useEffectEvent(fail)
    useEffect(()=>{
        if(record) return
        let live=true
        async function refresh(){
            const q=new URLSearchParams(filters)
            if(cid) q.set('customer_id',cid)
            else if(!filters.customer_id) q.delete('customer_id')
            try {
                const result=await api('/api/history?'+q)
                if(live) setData(result)
            } catch(e) {if(live) {setData(d=>({...d,rows:[]}));report(e)}}
        }
        const timer=setTimeout(refresh,180)
        window.addEventListener('focus',refresh)
        const interval=setInterval(refresh,30000)
        return ()=>{live=false;clearTimeout(timer);clearInterval(interval);window.removeEventListener('focus',refresh)}
    },[cid,filters,record])
    useEffect(()=>{
        if(cid) return
        let live=true
        async function refreshCustomers(){
            try {
                const list=await api('/api/customers?status=all')
                if(live) setCustomers(list.customers)
            } catch(e){if(live) report(e)}
        }
        refreshCustomers()
        window.addEventListener('focus',refreshCustomers)
        const timer=setInterval(refreshCustomers,30000)
        return ()=>{live=false;clearInterval(timer);window.removeEventListener('focus',refreshCustomers)}
    },[cid])
    useEffect(()=>{
        if(!record) return
        let live=true
        async function check() {
            try {
                const latest=await api(endpoint(record))
                if(live && latest.restricted!==record.restricted) setRecord(null)
            } catch(e){if(live) report(e)}
        }
        const timer=setInterval(check,30000)
        window.addEventListener('focus',check)
        return ()=>{live=false;clearInterval(timer);window.removeEventListener('focus',check)}
    },[record])
    async function run(action,message='') {
        setBusy(true)
        setError('')
        setNotice('')
        try {
            const result=await action()
            if(result) setRecord(result)
            setAdding(false)
            setNotice(message)
            return true
        } catch(e){fail(e);return false}
        finally{setBusy(false)}
    }
    function openFirst(row) {
        return run(async()=>{
            const root='/api/customers/'+row.customer_id
            const [file,meeting]=await Promise.all([api(root),api(root+'/meetings/'+row.id)])
            openMeeting({customer:file.customer,record:meeting})
            window.scrollTo(0,0)
        })
    }
    function change(next) {
        setError('')
        setData(d=>({...d,rows:null}))
        setFilters({...next})
    }
    return <section className="history">
        <div className="spread">
            <div><p className="eyebrow">{customer?customer.customer_number:'Alle zugänglichen Akten'}</p>
                <h1>Beratungshistorie</h1></div>
            {customer && !customer.is_archived && <button className="btn btn-primary" disabled={busy || !data.kinds.length}
                onClick={()=>setAdding(!adding)}>{adding?'Schließen':'+ Neue Beratung'}</button>}
        </div>
        {adding && <NewAdvice kinds={data.kinds} busy={busy} create={body=>run(()=>api(base+'/advice','POST',body),'Gespräch angelegt.')}/>}
        {error && !record && <div role="alert" className="alert alert-danger">{error}</div>}
        <div className="panel"><Filters options={data} value={filters} change={change} customers={cid?null:customers}/></div>
        {record && <Detail {...{record,error,run,busy,notice}} openFirst={()=>openFirst(record)}
            close={()=>{setRecord(null);change(filters)}}/>}
        {data.rows===null ? <p role="status">Verlauf wird geladen …</p> :
            <><p className="mt-4"><b>{data.rows.length} {data.rows.length===1?'Gespräch':'Gespräche'}</b> · Neueste zuerst</p>
                <Timeline rows={data.rows} enter={row=>{
                    if(busy) return
                    if(row.format==='first' && row.status!=='Abgeschlossen') openFirst(row)
                    else run(()=>api(endpoint(row)))
                }}/></>}
    </section>
}
