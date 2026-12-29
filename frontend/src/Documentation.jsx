import {useEffect, useRef, useState} from 'react'
import {api} from './api'
import {hints,day,dateTime,toggle,stepFor} from './documentFields'
import './Documentation.css'

const steps = ['Gespräch & Beteiligte','Bestand & Bedarf','Empfehlung & Entscheidung','Hinweise & Prüfung']
export function DocumentList({rows,archived,open,download,correct}) {
    return <section className="panel docs">
        <div className="docs-line"><div><p className="eyebrow">Beratungsdokumentation</p>
            <h2>Dokumente zur Beratung</h2></div>
            {!archived&&<button className="btn btn-primary" onClick={()=>open()}>+ Neue Dokumentation</button>}</div>
        {!rows.length&&<div className="docs-empty"><strong>Noch keine Dokumentation</strong>
            <p>Wähle ein Gespräch aus der Akte und erstelle eine PDF für die externe Unterschrift.</p></div>}
        {rows.map(d=><article className="docs-row" key={d.id}>
            <div><small>{d.number} · Version {d.version} {d.previous?'· Korrektur':''}</small>
                <h3>{d.topic||'Ohne Titel'}</h3>
                <small>{day(d.day)} · {d.author}{d.finished?' · Fertiggestellt am '+dateTime(d.finished):''}</small>
                {d.shared&&<div><small>Zur Übergabe freigegeben</small></div>}</div>
            <span className={d.finished?'docs-pill final':'docs-pill'}>{d.finished?'Endfassung':'Entwurf'}</span>
            <div className="docs-actions">{d.finished?<>{d.own&&!archived&&!rows.some(r=>r.previous===d.id)&&
                <button className="btn btn-light" onClick={()=>correct(d)}>Korrektur anlegen</button>}
                <button className="btn btn-primary" onClick={()=>download(d)}>PDF herunterladen</button></>:
                <button className="btn btn-outline-secondary" onClick={()=>open(d)}>{archived?'Ansehen':'Fortsetzen'}</button>}</div>
        </article>)}
    </section>
}

function Field({id,label,value,onChange,options,area=false,type='text',problem,wide=false,max=4000}) {
    const props={id:'doc-'+id, 'aria-label':label, 'aria-invalid':!!problem,
        value:value??'',onChange:e=>onChange(e.target.value)}
    return <label className={area||wide?'docs-wide':''}>{label}
        {options?<select className="form-select" {...props}><option value="">Bitte auswählen</option>
            {options.map(o=><option key={o}>{o}</option>)}</select>:
            area?<textarea rows="3" maxLength={max} className="form-control" {...props}/>:
            <input maxLength={max} type={type} className="form-control" {...props}/>}
        {problem&&<small className="docs-error">{problem}</small>}</label>
}

export function EditorFields({step,f,sources,change,issues={},meeting,choose}) {
    const set = (key,value)=>change({...f,[key]:value})
    const update = (key,i,values)=>set(key,f[key].map((p,j)=>j===i?{...p,...values}:p))
    const remove = (key,i)=>set(key,f[key].filter((_,j)=>j!==i))
    const input = (k,label,props={})=><Field id={k} label={label} value={f[k]} problem={issues[k]}
        onChange={v=>set(k,v)} max={200} {...props}/>
    const long = (key,label)=>input(key,label,{area:true,max:4000})
    const selected = sources.meetings.find(m=>m.id===meeting)
    if(step===0)return <>
        <h3>Gespräch aus dieser Akte</h3>
        <label className="docs-wide">Gespräch auswählen<select id="doc-meeting" aria-label="Gespräch auswählen" className="form-select" value={meeting||''}
            onChange={e=>choose(Number(e.target.value))}><option value="">Bitte auswählen</option>
            {sources.meetings.map(m=><option key={m.id} value={m.id}>{day(m.day)} · {m.topic} · {m.kind} · {m.status}</option>)}</select></label>
        {!sources.meetings.length&&<p className="docs-note">Lege zuerst ein Gespräch in der Beratungshistorie an.</p>}
        {input('day','Gesprächsdatum',{type:'date'})}{input('place','Ort oder Kanal')}
        {input('start','Beginn',{type:'time'})}{input('end','Ende',{type:'time'})}
        {input('type','Beratungsart',{options:['Erstberatung','Folgeberatung']})}{input('initiator','Initiator')}
        {input('topic','Anlass und Thema',{wide:true,max:4000})}
        {selected?.wish&&<button className="docs-link" onClick={()=>set('wish',selected.wish)}>Freigegebenen Kundenwunsch übernehmen</button>}
        {long('wish','Kundenwunsch')}
        <h3>Kundendaten</h3><small className="docs-wide">Änderungen gelten nur für dieses Dokument. Felder ohne Zusatz sind erforderlich.</small>
        {input('customer','Kundenname')}{input('customerEmail','E-Mail Kunde (optional)')}
        {input('address','Anschrift (optional)',{wide:true,max:4000})}
        <h3>Beraterprofil</h3>
        {input('advisor','Beratername')}{input('advisorEmail','E-Mail Berater (optional)')}
        {input('company','Firma')}{input('status','Vermittlerstatus')}
        <h3 id="doc-people" tabIndex="-1">Weitere Beteiligte (optional)</h3>
        {f.people.map((p,i)=><div className="docs-block" key={i}>
            {['name','role'].map((k,j)=><Field key={k} id={'people.'+i+'.'+k} label={j?'Rolle':'Name'} max={120}
                problem={issues['people.'+i+'.'+k]} value={p[k]} onChange={v=>update('people',i,{[k]:v})}/>)}
            <label><input type="checkbox" checked={!!p.sign} onChange={e=>update('people',i,{sign:e.target.checked})}/> Unterschriftsplatz vorsehen</label>
            <button className="docs-link" onClick={()=>remove('people',i)}>Person entfernen</button></div>)}
        {f.people.length<6&&<button className="docs-link" onClick={()=>set('people',[...f.people,{}])}>+ Person ergänzen</button>}
    </>
    if(step===1)return <>
        <h3>Ziele und Prioritäten</h3>
        {sources.meetings.filter(m=>m.goals).map(m=><div className="docs-note" key={m.id}>
            <strong>Freigegebenes Ziel · {day(m.day)}</strong><p>{m.goals}</p>
            <button className="docs-link" onClick={()=>set('goals',[f.goals,m.goals].filter(Boolean).join('\n'))}>Ziel übernehmen</button></div>)}
        {long('goals','Ziele (optional)')}{long('needs','Bedarf')}{long('priority','Prioritäten')}
        <label className="docs-wide"><input type="checkbox" checked={!!f.investmentCase}
            onChange={e=>set('investmentCase',e.target.checked)}/> Geldanlage oder Altersvorsorge besprochen</label>
        {f.investmentCase&&<>{long('investment','Anlageziel')}{input('horizon','Zeithorizont',{max:4000})}</>}
        <h3>Bestehende Absicherung</h3>
        {input('stock','Bestandsangabe',{wide:true,options:['Nicht erhoben','Keine Absicherung','Verträge ausgewählt'],
            onChange:v=>change({...f,stock:v,contracts:v==='Verträge ausgewählt'?f.contracts:[]})})}
        {f.stock==='Verträge ausgewählt'&&<>
            {!sources.contracts.length&&<p className="docs-note">Keine aktuellen Verträge in dieser Akte.</p>}
            {sources.contracts.map(c=>{
                const i=f.contracts.findIndex(r=>r.id===c.id)
                const id='stock.'+c.id+'.service'
                return <div key={c.id} className="docs-block">
                    <label className="docs-wide"><input type="checkbox" checked={i>=0}
                        onChange={()=>i>=0?remove('contracts',i):set('contracts',[...f.contracts,{id:c.id,revision:c.revision,service:''}])}/>
                        {' '}{[c.sector,c.company,c.tariff].filter(Boolean).join(' · ')}</label>
                    {i>=0&&c.benefits.length>0&&<label className="docs-wide">Leistungsmerkmal übernehmen (optional)
                        <select className="form-select" value="" onChange={e=>update('contracts',i,{service:e.target.value})}>
                            <option value="">Merkmal nach Prüfung auswählen</option>
                            {c.benefits.map((b,j)=><option key={j}>{b}</option>)}
                        </select></label>}
                    {i>=0&&<Field id={id} label="Kurzleistung" max={650} wide problem={issues[id]} value={f.contracts[i].service}
                        onChange={v=>update('contracts',i,{service:v})}/>}</div>
            })}
            {f.contracts.some(x=>!sources.contracts.some(c=>c.id===x.id&&c.revision===x.revision))&&
                <button className="docs-link" onClick={()=>set('contracts',[])}>Geänderten Bestand neu auswählen</button>}
        </>}
    </>
    if(step===2)return <>
        {sources.comparisons.length>0&&<><h3>Vergleichsergebnisse (optional)</h3>
            <small className="docs-wide">Nur ausgewählte Werte abgeschlossener Vergleiche für diese PDF freigeben. Daraus entsteht keine Empfehlung.</small>
            {sources.comparisons.map(c=><label key={c.key} className="docs-note">
                <input type="checkbox" checked={f.comparisons.includes(c.key)} onChange={()=>set('comparisons',toggle(f.comparisons,c.key))}/>
                {' '}{c.reference} · {c.name} · Eingezahlt {c.paid} · Endkapital vor Steuern {c.closing}</label>)}</>}
        <h3>Beratungsergebnis</h3>
        {input('recommendation','Art der Empfehlung',{wide:true,options:['Mit Empfehlung','Ohne konkrete Empfehlung'],
            onChange:v=>{
                if(f.products.length&&!window.confirm('Produkte aus diesem Entwurf entfernen?'))return
                change({...f,recommendation:v,products:v==='Mit Empfehlung'?[{}]:[]})
            }})}
        {f.recommendation==='Ohne konkrete Empfehlung'&&<>{long('noReason','Warum keine Empfehlung?')}{long('next','Nächste Schritte')}</>}
        {f.products.map((p,i)=>{
            function field(k,label,props={}){
                const id='products.'+i+'.'+k
                return <Field {...{id,label}} value={p[k]} problem={issues[id]} onChange={v=>update('products',i,{[k]:v})} {...props}/>
            }
            return <div className="docs-block" key={i}>
                <div className="docs-line docs-wide"><strong>Produkt {i+1}</strong>
                    <button className="docs-link" onClick={()=>remove('products',i)}>Produkt entfernen</button></div>
                {field('company','Gesellschaft')}{field('tariff','Tarif')}{field('number','Angebots- oder Vertragsnummer (optional)',{wide:true})}
                {field('premium','Beitrag in Euro')}{field('period','Zahlweise',{options:['Monatlich','Vierteljährlich','Halbjährlich','Jährlich','Einmalig']})}
                {field('benefit','Leistung',{area:true})}{field('alternatives','Besprochene Alternativen',{area:true})}
                {field('reason','Individuelle Begründung',{area:true})}
                {field('decision','Kundenentscheidung',{wide:true,options:['Zugestimmt','Abgelehnt','Abweichend entschieden','Noch offen']})}
                {p.decision==='Abweichend entschieden'&&field('deviation','Abweichende Entscheidung',{area:true})}
                {field('grounds','Gründe der Kundenseite'+(['Abgelehnt','Abweichend entschieden'].includes(p.decision)?'':' (optional)'),{area:true})}
                {field('next','Nächste Schritte',{area:true})}
            </div>
        })}
        {f.recommendation==='Mit Empfehlung'&&f.products.length<10&&
            <button className="docs-link" onClick={()=>set('products',[...f.products,{}])}>+ Weiteres Produkt</button>}
    </>
    return <>
        <h3>Besprochene Hinweise</h3>
        <small className="docs-wide">Nur tatsächlich erteilte Hinweise auswählen und individuell erläutern.</small>
        {Object.entries(hints).map(([k,label])=><div className="docs-block" key={k}>
            <label className="docs-wide"><input type="checkbox" checked={f.given.includes(k)} onChange={()=>set('given',toggle(f.given,k))}/> {label}</label>
            {f.given.includes(k)&&long(k,'Hinweis zu '+label)}</div>)}
    </>
}

function Editor({base,initial,sources,close,run,busy,error,archived}) {
    const [doc,setDoc]=useState(initial)
    const [f,setForm]=useState(initial.form)
    const [meeting,setMeeting]=useState(initial.meeting)
    const [step,setStep]=useState(0)
    const [dirty,mark]=useState(!doc.id)
    const [issues,setIssues]=useState({})
    const [proof,setProof]=useState(null)
    const [shared,share]=useState(false)
    const dialog=useRef(null)
    useEffect(()=>{
        const el=dialog.current
        el.showModal()
        return ()=>el.close()
    },[])
    useEffect(()=>()=>{if(proof)URL.revokeObjectURL(proof.url)},[proof])
    useEffect(()=>{
        if(!dirty)return
        function warn(e){e.preventDefault();e.returnValue=true}
        window.addEventListener('beforeunload',warn)
        return ()=>window.removeEventListener('beforeunload',warn)
    },[dirty])
    useEffect(()=>{if(error)dialog.current.scrollTop=0},[error])

    function change(next){
        setForm(next)
        setProof(null)
        mark(true)
        setIssues({})
    }
    function choose(id){
        const m=sources.meetings.find(row=>row.id===id)
        setMeeting(id)
        change({...f,day:m?.day||'',topic:m?.topic||'',type:m?.type||'',start:m?.start||'',end:'',wish:''})
    }
    function go(index,key){
        setStep(index)
        dialog.current.scrollTop=0
        if(key)requestAnimationFrame(()=>{
            const field=document.getElementById('doc-'+key)
            field?.focus()
            field?.scrollIntoView({block:'center'})
        })
    }
    function leave(){
        if(!busy&&(!dirty||window.confirm('Ungespeicherte Eingaben verwerfen?')))close()
    }
    async function save(){
        if(archived||!dirty)return doc
        if(!meeting){
            go(0,'meeting')
            throw new Error('Zuerst ein Gespräch aus dieser Akte auswählen.')
        }
        const body={form:f,meeting}
        const row=doc.id?await api(base+'/'+doc.id,'PUT',{...body,revision:doc.revision}):await api(base,'POST',body)
        setDoc(row)
        setForm(row.form)
        setIssues(row.issues)
        mark(false)
        return row
    }
    function navigate(index){
        run(async()=>{await save();go(index)})
    }
    async function preview(){
        const current=await save()
        const res=await api(base+'/'+current.id+'/preview','POST',{revision:current.revision})
        setIssues(res.issues)
        const bytes=Uint8Array.from(atob(res.pdf),c=>c.charCodeAt(0))
        const url=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}))
        setProof({url,preview:res.preview})
        requestAnimationFrame(()=>document.getElementById('doc-preview')?.scrollIntoView({block:'start'}))
    }
    async function finish(){
        if(!proof?.preview||dirty||!window.confirm('PDF geprüft? Diese Version verbindlich schreibschützen? '+
            (shared?'Die Endfassung wird für nachfolgende Berater freigegeben.':'Sie bleibt nur für dich sichtbar, solange du zuständig bist.')))return
        await api(base+'/'+doc.id+'/finalize','POST',{revision:doc.revision,preview:proof.preview,shared,confirm:true})
        close('Endfassung gespeichert. Die PDF steht zum Download bereit.')
    }
    return <dialog className="docs docs-editor" ref={dialog} onCancel={e=>{e.preventDefault();leave()}} aria-label="Dokumentation bearbeiten">
        <div className="docs-head docs-line"><div><small>{doc.id?doc.number+' · Version '+doc.version:'Neue Dokumentation'}</small>
            <h2>{f.customer||'Beratungsdokumentation'}</h2></div>
            <span role="status">{archived?'Archiviert':busy?'Wird verarbeitet …':dirty?'Ungespeichert':'✓ Gespeichert'}</span>
            <button disabled={busy} className="btn btn-light" onClick={leave}>Zur Liste</button></div>
        <fieldset disabled={busy}>
            <nav aria-label="Dokumentationsschritte">{steps.map((label,i)=>
                <button key={i} onClick={()=>navigate(i)} aria-current={step===i?'step':undefined}><b>{i+1}</b>{label}</button>)}</nav>
            <div className="docs-main">
                {error&&<p role="alert" className="alert alert-danger">{error}</p>}
                <p className="eyebrow">Schritt {step+1} von 4</p><h2>{steps[step]}</h2>
                <p className="docs-help">Nur fiktive Angaben verwenden. Keine Gesundheitsdaten oder internen Vermerke eintragen.</p>
                <fieldset disabled={archived} className="docs-grid">
                    <EditorFields {...{step,f,sources,change,issues,meeting,choose}}/>
                </fieldset>
                {step===3&&!archived&&<>
                    <div className="docs-check" id="doc-preview">
                        <div className="docs-line"><h3>PDF prüfen</h3>
                            <button className="btn btn-outline-secondary" onClick={()=>run(preview)}>PDF-Vorschau</button></div>
                        {Object.keys(issues).length>0&&<div className="docs-problems">
                            <strong>Bitte noch ergänzen</strong>
                            {Object.entries(issues).map(([k,msg])=><button key={k} className="docs-link"
                                onClick={()=>go(stepFor(k),k)}>Schritt {stepFor(k)+1} · {msg} →</button>)}</div>}
                        {proof?<><a href={proof.url} target="_blank" rel="noreferrer">Entwurf separat öffnen ↗</a>
                            <iframe title="PDF-Entwurf" src={proof.url}/></>:
                            <p>Die Vorschau speichert deine Angaben und zeigt die tatsächlichen PDF-Seiten als Entwurf.</p>}
                    </div>
                    <label><input type="checkbox" checked={shared} onChange={e=>share(e.target.checked)}/> Endfassung für nachfolgende zuständige Berater freigeben</label>
                    <p className="docs-help">Der Download ist keine Unterschrift. Die dokumentierte Entscheidung bleibt erhalten.</p>
                </>}
            </div>
            <div className="docs-foot docs-line">
                <button disabled={!step} className="btn btn-light" onClick={()=>navigate(step-1)}>Zurück</button>
                {!archived&&<button className="docs-link" disabled={!dirty} onClick={()=>run(save)}>Entwurf speichern</button>}
                {step<3?<button className="btn btn-primary" onClick={()=>navigate(step+1)}>Weiter →</button>:
                    !archived&&<button className="btn btn-primary" disabled={!proof?.preview||dirty} onClick={()=>run(finish)}>Finalisieren</button>}
            </div>
        </fieldset>
    </dialog>
}

export default function Documentation({customer,failed}){
    const base='/api/customers/'+customer.id+'/documents'
    const [rows,setRows]=useState(null)
    const [editor,setEditor]=useState(null)
    const [error,setError]=useState('')
    const [message,setMessage]=useState('')
    const [busy,setBusy]=useState(false)
    const [refresh,reload]=useState(0)
    useEffect(()=>{
        let active=true
        api(base).then(res=>{if(active)setRows(res.rows)}).catch(e=>{if(active)setError(e.message)})
        return ()=>{active=false}
    },[base,refresh])

    async function run(action){
        setBusy(true);setError('');setMessage('')
        try{await action()}catch(e){
            if([401,403,404].includes(e.status)){setEditor(null);setRows(null);failed(e)}
            else setError(e.message)
        }finally{setBusy(false)}
    }
    async function open(d){
        const sources=await api(base+'/sources')
        const initial=d?await api(base+'/'+d.id):{form:{...sources.profile,contracts:[],products:[],comparisons:[],people:[],given:[]}}
        setEditor({sources,initial})
    }
    function close(message=''){
        setEditor(null);setError('');setMessage(message);reload(n=>n+1)
    }
    function correct(d){
        if(window.confirm('Neue Version für Korrekturen anlegen? Die bisherige PDF bleibt erhalten.')){
            run(async()=>open(await api(base+'/'+d.id+'/correct','POST',{revision:d.revision})))
        }
    }
    async function download(d){
        const blob=await api(base+'/'+d.id+'/pdf')
        const a=document.createElement('a')
        a.href=URL.createObjectURL(blob)
        a.download=d.number+'-V'+d.version+'.pdf'
        a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    }
    return <>
        {!editor&&error&&<p role="alert" className="alert alert-danger">{error}</p>}
        {message&&<p role="status" className="alert alert-success">{message}</p>}
        {rows&&<fieldset disabled={busy}><DocumentList rows={rows} archived={customer.is_archived}
            open={d=>run(()=>open(d))} download={d=>run(()=>download(d))} correct={correct}/></fieldset>}
        {editor&&<Editor {...editor} {...{base,run,close,busy,error}} archived={customer.is_archived}/>}
    </>
}
