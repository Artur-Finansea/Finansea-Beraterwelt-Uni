import {useEffect, useRef, useState} from 'react'
import {contractDetails, difference, eur, illustration, savingsTransfer} from './insuranceData'

export function Totals({view,plan}) {
    return <div className="ins-totals">
        <div>Heute pro Monat<strong>{eur(view.monthly[0])}</strong>{eur(view.before)} im Jahr</div>
        {plan && <><div>Vorschlag pro Monat<strong>{eur(view.monthly[1])}</strong>{eur(view.after)} im Jahr</div>
            <div>Jährliche Veränderung<strong>{difference(view.delta)}</strong>
                {difference(view.monthly[2])} monatlich {view.percent!=null && ' · '+view.percent.replace('.',',')+' %'}</div></>}
    </div>
}

function Saving({view}) {
    const transfer=savingsTransfer(view)
    const [rate,setRate]=useState(transfer?.monthly || '')
    const [years,setYears]=useState('20')
    const [percent,setPercent]=useState('3')
    const value=illustration(rate,years,percent)
    if(!transfer) return null
    return <details className="ins-box"><summary>Was könnte aus der Ersparnis entstehen?</summary>
        <div className="ins-grid">{[['Sparrate in €',rate,setRate],['Laufzeit in Jahren',years,setYears],['Rendite pro Jahr in %',percent,setPercent]].map(
            ([label,v,set])=><label key={label}>{label}<input className="form-control" type="number" step="any" value={v} onChange={e=>set(e.target.value)}/></label>)}</div>
        <button className="btn btn-link" onClick={()=>setRate(transfer.monthly)}>Ersparnis übernehmen</button>
        {value?<p>Einzahlungen <b>{eur(value.paid)}</b> · Wertzuwachs <b>{eur(value.gain)}</b> · Kapital <b>{eur(value.total)}</b></p>:
            <p>Positive Rate, 1 bis 60 ganze Jahre und 0 bis 20 % eingeben.</p>}
        <small>Unverbindliches Szenario bei konstanter effektiver Jahresrendite, Einzahlung zum Monatsende. Ohne Kosten, Steuern und Inflation.</small>
    </details>
}

export function Comparison({view,plan=true}) {
    const [years,setYears]=useState(false)
    const [sectorFilter,filter]=useState('')
    const max=Math.max(1,...view.sectors.flatMap(s=>[Number(s.before),Number(s.after)]))
    return <>
        <Totals {...{view,plan}}/>
        {view.delta==null && <p className="alert alert-warning">Unvollständige Berechnung. Bitte fehlende Beiträge ergänzen.</p>}
        {plan && <><p>Vorschlag mit allen Maßnahmen unabhängig von der Entscheidung. Keine automatische Umsetzung.
            Einmalige Kosten separat: <b>{view.cost==null?'keine Angabe':eur(view.cost)}</b></p>
            <label><input type="checkbox" checked={years} onChange={e=>setYears(e.target.checked)}/> Fünf Jahre bei konstanten Beiträgen</label>
            {years && <p>Vereinfachtes Szenario ohne einmalige Kosten · {difference(view.five)}</p>}</>}
        <details><summary>So rechnen wir</summary>Pro Jahr gilt Zahlbetrag × 12, 4, 2 oder 1. Monatswerte sind Jahreswerte / 12.
            Erst am Ende auf Cent gerundet. Differenz = Vorschlag minus Bestand. Aktive und gekündigte Verträge zählen bis zur Statusänderung.
            Beantragt, beendet und beitragsfrei zählen nicht. Prüfen, zurückstellen und beibehalten ändern den Beitrag nicht.</details>
        <h3>Beiträge nach Sparten</h3>
        <p><span className="ins-key"/> Heute pro Jahr {plan && <><span className="ins-key future"/> Vorschlag pro Jahr</>}</p>
        {view.sectors.map(s=><div key={s.sector} className="ins-sector">
            <div className="spread"><b>{s.sector}</b>{plan && difference(s.delta)}</div>
            {(plan?[s.before,s.after]:[s.before]).map((v,i)=><div key={i} className="ins-bar">
                <div><i className={i?'future':''} style={{width:100*v/max+'%'}}/></div>{eur(v)}</div>)}
        </div>)}
        <div className="spread"><h3>{plan?'Empfohlene Veränderungen':'Deine aktuelle Absicherung'}</h3>
            <label>Vertragsdetails filtern<select className="form-select" value={sectorFilter} onChange={e=>filter(e.target.value)}>
                <option value="">Alle Sparten</option>{view.sectors.map(s=><option key={s.sector}>{s.sector}</option>)}
            </select></label></div>
        {view.rows.filter(r=>!sectorFilter || r.sector===sectorFilter).map(({current:c,proposal:a,sector,differences,delta,monthly},i)=><article className="ins-box" key={i}>
            <div className="spread"><b>{sector} · {a?.action || (plan?'Ohne Maßnahme':'Bestand')}</b>
                {plan && <span>{difference(delta)} / Jahr · {difference(monthly[2])} / Monat</span>}</div>
            <div className="ins-grid">
                {c && <div>Heute · {c.status}<h4>{c.company} {c.tariff}</h4>
                    {eur(c.premium || null)} · {c.frequency} · {c.review}<br/><small>{c.source}</small></div>}
                {a && <div>Vorschlag · {a.decision}<h4>{a.company} {a.tariff}</h4>
                    {['Wechseln','Anpassen','Neu abschließen'].includes(a.action) && contractDetails(eur(a.premium || null),a.frequency,a.start)}
                    <p>Annahme durch Versicherer: {a.acceptance}<br/>Umsetzung: {a.implemented || 'nicht bestätigt'}</p><small>{a.source}</small></div>}
            </div>
            {differences.length>0 && <div className="table-responsive"><table className="table">
                <thead><tr><th>Leistung</th><th>Bisher</th>{a && <><th>Vorschlag</th><th>Bewertung</th></>}</tr></thead>
                <tbody>{differences.map(d=><tr key={d.label}><td>{d.label}</td><td>{d.old}</td>
                    {a && <><td>{d.new}</td><td><strong data-rating={d.rating}>{d.rating}</strong></td></>}</tr>)}</tbody>
            </table></div>}
            {a && [['reason','Begründung'],['advantages','Vorteile'],['risks','Nachteile und Risiken'],['conditions','Offene Voraussetzungen']].map(
                ([k,label])=>a[k] && <p key={k}><b>{label}</b> · {a[k]}</p>)}
        </article>)}
        <small>Unbekannt bedeutet fehlende Information. Der Preis allein bewertet keinen Versicherungsschutz.</small>
        {plan && <><h3>Offene Handlungsfelder und nächste Schritte</h3>
            {view.rows.filter(r=>['Offen','Zurückgestellt'].includes(r.proposal?.decision) || r.proposal?.acceptance==='Ausstehend' ||
                ['Zu prüfen','Optimierungsbedarf','Weitere Unterlagen erforderlich','Noch nicht geprüft'].includes(r.current?.review)).map((r,i)=>
                <p key={i}>{r.sector} · {r.proposal?.conditions || r.proposal?.decision || r.current.review}</p>)}
            <p>{view.next || 'Gemeinsam festlegen'}</p><Saving view={view}/></>}
    </>
}

export function Presentation({view,plan,close}) {
    const ref=useRef(null)
    const [message,setMessage]=useState('')
    useEffect(()=>{
        const node=ref.current
        node.showModal()
        return ()=>node.close()
    },[])
    async function full(){
        try{
            if(document.fullscreenElement) await document.exitFullscreen()
            else await ref.current.firstElementChild.requestFullscreen()
        }catch{setMessage('Vollbild hier nicht verfügbar. Bitte im normalen Browser öffnen.')}
    }
    return <dialog className="ins-show" ref={ref} onCancel={close} aria-label="Kundenpräsentation">
        <div className="ins-stage"><div className="ins-inner">
            <div className="spread"><b className="eyebrow">Finansea · {view.customer}</b>
                <div><button className="btn btn-outline-secondary" onClick={full}>Vollbild</button>
                    <button className="btn btn-link" onClick={close}>Schließen</button></div></div>
            {message && <p>{message}</p>}
            <h1>{plan?'Unser vorgeschlagenes Versicherungskonzept':'Deine aktuelle Absicherung'}</h1>
            {plan && <p>{view.name} · {view.closed?'Abgeschlossen':'Entwurf'} · {view.created.slice(0,10)}</p>}
            <Comparison {...{view,plan}}/>
        </div></div>
    </dialog>
}
