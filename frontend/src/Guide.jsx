import { Finance } from './Finance.jsx'
import { calculate, euro } from './finance.js'
import { levels, states, labels, questions, docs, phases, phase, steps } from './guideData'

function House({data,set}) {
    return <><div className="house">{levels.map(([title,items],i) =>
        <section key={title}><b>0{i+1} · {title}</b>
            <div className="fields">{Object.entries(items).map(([k,label]) =>
                <label key={k}>{label}
                    {set ? <select className="form-select" value={data.house?.[k] || states[0]}
                        onChange={e => set('house',{...data.house,[k]:e.target.value})}>
                        {states.map(s => <option key={s}>{s}</option>)}</select>
                        : <strong>{data.house?.[k] || states[0]}</strong>}
                </label>)}</div>
        </section>)}</div><small>Gemeinsame Orientierung, keine vollständige Bedarfsanalyse nach DIN 77230.</small></>
}

export function Summary({data,results}) {
    return <div className="recap">{Object.entries(labels).map(([k,label]) => {
        if (k==='house') return data.house && <House key={k} data={data}/>
        if (k==='numbers') return results && <section key={k}><b>Monatliche Modellwerte</b>
            <p>Überschuss {euro(results.surplus)} · Einkommenslücke {euro(results.loss)} · Offener Schutzwunsch {euro(results.protection)}</p>
            <p>Rente brutto {euro(results.pension)} · Rentenlücke heute mindestens {euro(results.gap)} · Bedarf später nominal {euro(results.future)}</p></section>
        if (!data[k]?.length) return null
        let value = data[k]
        if (k==='documents') value = value.map(id=>docs[id]).join(' · ')
        if (k==='followup' || k==='deadline') value = value.slice(0,10).split('-').reverse().join('.')+' '+value.slice(11)
        return <section key={k}><b>{label}</b><p>{value}</p></section>
    })}</div>
}

function Checks({name,options,data,set}) {
    const chosen = data[name] || []
    return <div className="fields">{Object.entries(options).map(([key,title]) =>
        <label key={key}><input type="checkbox" checked={chosen.includes(key)}
            onChange={e=>set(name,e.target.checked?[...chosen,key]:chosen.filter(k=>k!==key))}/> {title}</label>)}</div>
}

export function Guide({step,data,set,model,results,customer=false}) {
    function texts(...keys) {
        return <div className="fields">{keys.map(k=><label key={k}>{questions[k]}
            <textarea className="form-control" rows={3} maxLength={800} value={data[k] || ''}
                onChange={e=>set(k,e.target.value)}/></label>)}</div>
    }
    const showNumbers = !customer || !!results
    return <>
        <p className="eyebrow">{phases[phase(step)]} · {step+1} / {steps.length}</p>
        <h1>{steps[step][1]}</h1><p className="lead">{steps[step][2]}</p>
        {step===0 && <>
            <div className="journey">{phases.map((title,i)=><div key={title}><span>0{i+1}</span>{title}</div>)}</div>
            <h2>So arbeiten wir bei Finansea</h2>
            <p>Ich begleite dich als feste Ansprechperson. Als Makler vergleichen wir Angebote verschiedener Anbieter, erklären Unterschiede und ziehen bei Bedarf Fachleute hinzu. Auch im Leistungsfall unterstützen wir dich.</p>
            <p>Eine Bank oder ein Vertreter kann auf das Angebot bestimmter Häuser beschränkt sein. Wir erklären, welche Anbieter wir einbeziehen und wie unsere Vergütung zustande kommt.</p>
            <p>Heute lernen wir uns kennen. Die vollständige Bestandsaufnahme und die Prüfung einzelner Verträge folgen erst bei einer Zusammenarbeit.</p></>}
        {!customer && step===1 && texts('work','personal','changes')}
        {!customer && step===2 && texts('experience','expectations','goals','security')}
        {customer && step===2 && <Summary data={{goals:data.goals,expectations:data.expectations,security:data.security}}/>}
        {step>=3 && step<=7 && showNumbers && <Finance {...{step,data,set,model,customer}} snapshot={results}/>}
        {step===4 && <div className="journey">{['Einkommen absichern','Direkt nach Gehaltseingang sparen','Kredite und Versicherungen prüfen'].map((t,i)=><div key={t}><span>0{i+1}</span>{t}</div>)}</div>}
        {step===8 && (!customer || data.house) && <House {...{data,set}}/>}
        {step===9 && <>
            {!customer && <>
                {texts('review','existing','agreement','concerns')}
                <label>Weitere Zusammenarbeit<select className="form-select" value={data.decision || ''} onChange={e=>set('decision',e.target.value)}>
                    <option value="">Bitte wählen</option>{['Ja','Nein','Noch offen'].map(s=><option key={s}>{s}</option>)}</select></label>
                <h2>Benötigte Unterlagen</h2><Checks name="documents" options={docs} {...{data,set}}/>
                <div className="fields">{['deadline','followup'].map(k=><label key={k}>{labels[k]}
                    <input type={k==='deadline'?'date':'datetime-local'} className="form-control" value={data[k] || ''} onChange={e=>set(k,e.target.value)}/></label>)}</div>
                <small>Der Folgetermin soll frühestens am Tag nach der Unterlagenfrist liegen.</small>
                <h2>Freigabe</h2><p>Nur angekreuzte Inhalte erscheinen in der Präsentation und sind nach Abschluss für nachfolgende Berater sichtbar. Interne Notizen bleiben geschützt.</p>
                <Checks name="share" options={labels} {...{data,set}}/>
            </>}
            <h2>Was wir festhalten</h2><Summary data={data} results={results || (!customer && model && calculate(data,model))}/>
            <p>Wenn wir weitermachen, nehmen wir zunächst deine Unterlagen auf. Danach prüfen wir Bestand und Bedarf und besprechen die Ergebnisse gemeinsam.</p>
            <h2>Vielen Dank für dein Vertrauen.</h2>
        </>}
    </>
}
