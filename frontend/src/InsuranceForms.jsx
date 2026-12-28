import {contractDetails,fields,standard} from './insuranceData'

export function Input({label,value='',set,choices,type='text',limit=150}) {
    const props={value:value??'',onChange:e=>set(e.target.value)}
    return <label>{label}
        {choices?<select className="form-select" {...props}>{choices.map(x=>
            <option key={x} value={x}>{x||'Bitte wählen'}</option>)}</select>:
            type==='area'?<textarea className="form-control" rows="2" maxLength={1200} {...props}/>:
            <input className="form-control" maxLength={limit} type={type} {...props}/>}
    </label>
}

function controls(data,set) {
    return (key,label,type,choices)=><Input key={key} {...{label,type,choices}} value={data[key]}
        set={v=>set({...data,[key]:v})}/>
}

function Sector({data,set}) {
    const custom='Eigene Sparte'
    const value=Object.hasOwn(fields,data.sector)?data.sector:custom
    return <><Input label="Versicherungssparte" choices={[...Object.keys(fields),custom]} value={value}
        set={s=>{
            if(data.features?.some(f=>f.value) && !window.confirm('Leistungsfelder durch die neue Sparte ersetzen?')) return
            set({...data,sector:s===custom?'':s,features:standard(s)})
        }}/>
        {value===custom && controls(data,set)('sector','Eigene Bezeichnung')}</>
}

function Terms({data,set,options}) {
    const field=controls(data,set)
    return <>
        {field('company','Versicherer')}{field('tariff','Tarif')}
        {field('premium','Beitrag je Zahlung in € · leer = unbekannt')}
        {field('frequency','Zahlweise','',options.frequencies)}
        {field('start','Versicherungsbeginn','date')}
        {field('source','Quelle · AVB, Angebotsdatum, Dokument')}
    </>
}

function Features({data,set,options,current,proposal=false}) {
    const list=data.features || []
    const update=features=>set({...data,features})
    return <div><h3>Leistungsmerkmale</h3>
        <small>Leere Werte gelten als unbekannt. Bewertungen legt der Berater fest.</small>
        {list.map((f,i)=>{
            const change=(key,v)=>update(list.map((item,j)=>j===i?{...f,[key]:v}:item))
            return <div className="ins-grid ins-feature" key={i}>
                <Input label="Merkmal" value={f.label} limit={120} set={v=>change('label',v)}/>
                {proposal && <span>Bisher<br/>{current?.features.find(x=>x.label===f.label)?.value || 'Unbekannt'}</span>}
                <Input label={proposal?'Vorschlag':'Leistung'} value={f.value} limit={500} set={v=>change('value',v)}/>
                {proposal && <Input label="Bewertung" choices={options.ratings} value={f.rating || 'Unbekannt'} set={v=>change('rating',v)}/>}
                <div><button className="btn btn-link" onClick={()=>update(list.map((x,j)=>j===i?{...x,value:'Unbekannt',rating:'Unbekannt'}:x))}>Unbekannt</button>
                    <button className="btn btn-link text-danger" onClick={()=>update(list.filter((_,j)=>j!==i))}>Entfernen</button></div>
            </div>
        })}
        <button className="btn btn-outline-secondary" onClick={()=>update([...list,{label:'',value:''}])}>+ Merkmal</button>
    </div>
}

export function ContractEditor({data,set,options}) {
    const field=controls(data,set)
    return <>
        <div className="ins-grid"><Sector {...{data,set}}/><Terms {...{data,set,options}}/>
            {field('status','Vertragsstatus','',options.states)}
            {field('review','Fachlicher Prüfstatus','',options.reviews)}
            {field('reviewed','Letzte Prüfung','date')}
        </div>
        <h3>Verwaltung · intern</h3>
        <div className="ins-grid">
            {field('number','Versicherungsscheinnummer')}{field('holder','Versicherungsnehmer')}
            {field('person','Versicherte Person')}{field('end','Versicherungsablauf','date')}
            {field('notice','Kündigungsfrist oder nächster Termin')}{field('service','Betreuungsstatus')}
            {field('agreements','Besondere Vereinbarungen','area')}{field('exclusions','Ausschlüsse','area')}
            {field('notes','Private Notizen · nur für mich','area')}
        </div>
        <Features {...{data,set,options}}/>
    </>
}

function measure(action,c) {
    const offer=['Wechseln','Anpassen','Neu abschließen'].includes(action)
    return {action,contract:c?.id??null,sector:c?.sector || 'Privathaftpflicht',
        acceptance:['Wechseln','Neu abschließen'].includes(action)?'Ausstehend':'Nicht erforderlich',
        decision:'Offen',frequency:'Monatlich',features:offer?(c?c.features.map(f=>({label:f.label,value:''})):standard('Privathaftpflicht')):[]}
}

function Action({data,set,options,contracts}) {
    const current=contracts.find(c=>c.id===data.contract)
    const field=controls(data,set)
    function reset(action,c){
        if(!window.confirm('Maßnahme neu aufbauen? Bisherige Angaben dieser Maßnahme werden zurückgesetzt.')) return
        set(measure(action,c))
    }
    const offer=['Wechseln','Anpassen','Neu abschließen'].includes(data.action)
    return <>
        <div className="ins-grid">
            <Input label="Maßnahme" value={data.action} choices={options.actions.filter(x=>contracts.length || x==='Neu abschließen')}
                set={v=>reset(v,v==='Neu abschließen'?null:current||contracts[0])}/>
            {data.action==='Neu abschließen'?<Sector {...{data,set}}/>:
                <label>Bestandsvertrag<select className="form-select" value={data.contract} onChange={e=>reset(data.action,contracts.find(c=>c.id===Number(e.target.value)))}>
                    {contracts.map(c=><option key={c.id} value={c.id}>#{c.id} · {c.sector} · {c.company} {c.tariff}</option>)}</select></label>}
            {offer && <Terms {...{data,set,options}}/>}
            {field('decision','Kundenentscheidung','',options.decisions)}
            {offer && field('acceptance','Annahme durch Versicherer','',options.acceptance)}
            {(offer || data.action==='Kündigen') && field('implemented','Umsetzung bestätigt am · nur nach tatsächlicher Umsetzung','date')}
        </div>
        <div className="ins-grid">
            {field('reason','Begründung','area')}{field('advantages','Vorteile','area')}
            {field('risks','Nachteile und Risiken','area')}{field('conditions','Offene Voraussetzungen','area')}
        </div>
        {offer && <Features {...{data,set,options,current}} proposal/>}
    </>
}

export function PlanEditor({data,set,options,contracts}) {
    const field=controls(data,set)
    const available=contracts.find(c=>!data.actions.some(a=>a.contract===c.id))
    const update=actions=>set({...data,actions})
    return <>
        <div className="ins-grid">
            {field('name','Konzeptname')}{field('cost','Einmalkosten in € · separat')}
            {field('next','Nächste Schritte','area')}
        </div>
        <small>Alle Konzeptangaben sind für die Kundenansicht vorgesehen. Entscheidungen verändern keine Verträge.</small>
        <p>Umsetzung nur nach Annahme bestätigen. Bestand anschließend separat aktualisieren.</p>
        <label><input type="checkbox" checked={!!data.shared} onChange={e=>set({...data,shared:e.target.checked})}/> Schlussstand für nachfolgende Berater freigeben</label>
        {data.actions.map((a,i)=><details className="ins-box" open key={i}>
            <summary>{contractDetails(i+1,a.action,a.sector)}</summary>
            <Action data={a} {...{options,contracts}} set={v=>update(data.actions.map((x,j)=>i===j?v:x))}/>
            <button className="btn btn-link text-danger" onClick={()=>update(data.actions.filter((_,j)=>i!==j))}>Maßnahme entfernen</button>
        </details>)}
        <button className="btn btn-outline-secondary" onClick={()=>update([...data.actions,
            measure(available?'Anpassen':'Neu abschließen',available)])}>+ Maßnahme</button>
    </>
}
