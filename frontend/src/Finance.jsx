import { groups, limits, euro, calculate } from './finance.js'

function Fields({fields,data,set}) {
    return <div className="fields">{Object.entries(fields).map(([key,label]) => {
        const [min,max] = limits[key] || [0,100000000]
        const step = ['years','horizon'].includes(key) ? 1 : 0.01
        return <label key={key}>{label}{!limits[key] && ' (€)'}
            <input className="form-control" type="number" min={min} max={max} step={step}
                required={!!limits[key]} value={data[key] ?? ''} readOnly={!set}
                onChange={event => set?.(key,event.target.value)}/>
        </label>
    })}</div>
}

export function Bars({rows}) {
    const scale = Math.max(1,...rows.map(row => row[1]))
    return <div className="bars">{rows.map(([name,value],i) =>
        <div key={name}><div className="spread"><span>{name}</span><b>{euro(value)}</b></div>
            <div className="track"><div style={{width:Math.max(0,value/scale*100)+'%',background:i%2?'#37618a':'#00857e'}}/></div>
        </div>)}</div>
}

function Metric({title,value}) {
    return <div className="metric">{title}<strong>{euro(value)}</strong></div>
}

export function Finance({step,data,set,model,snapshot,customer=false}) {
    const r = snapshot || calculate(data,model)
    const input = index => !customer && <Fields fields={groups[index]} {...{data,set}}/>
    const num = k => Number(data[k] || 0)
    const content = [
        <><Metric title="Monatlich übrig oder fehlend" value={r.surplus}/>
            <Bars rows={[[ 'Einnahmen',r.income],['Ausgaben',r.costs]]}/>
            Ø Nettogehalt {euro(r.net)} bei {data.salaries} Gehältern pro Jahr. Weitere Einnahmen zählen zusätzlich.</>,
        <><Metric title="Nettovermögen heute" value={r.wealth}/>
            <Bars rows={[['Vermögenswerte',num('assets')],['Schulden',num('debts')]]}/>
            Ein eigenes Haus ist Vermögen. Der offene Kredit ist eine Schuld. Die Rate belastet den monatlichen Haushalt.</>,
        <><Metric title="Einkommenslücke bei längerer Krankheit" value={r.loss}/>
            <Bars rows={[['Ø Netto',r.net],['Beispiel bei '+data.replacement+' %',r.substitute]]}/>
            Für laufende Ausgaben fehlen monatlich {euro(r.shortfall)}, wenn weitere Einnahmen bleiben.
            <hr/>Bei dauerhaftem Verlust der Arbeitskraft
            <Bars rows={[['Gewünschter Schutz',num('target')],['Bereits vorhanden',num('covered')]]}/>
            <b>Ungedeckter Wunsch {euro(r.protection)}</b>
            <p>Die Quote ist frei gewählt. Kein berechneter Krankengeldanspruch und keine Produktempfehlung.</p></>,
        <><Metric title="Modellrente brutto pro Monat" value={r.pension}/>
            {r.points.toLocaleString('de-DE',{maximumFractionDigits:3})} Punkte pro Jahr × {num('years')} Jahre × {euro(model.point)}
            <Bars rows={[['Nettowunsch heute',num('wish')],['Bruttorente im Modell',r.pension],['Weitere Nettoeinkünfte',num('extra')]]}/>
            <b>Mindestens offen in heutiger Kaufkraft · {euro(r.gap)}</b>
            <p>Steuern und Beiträge sind noch nicht abgezogen. Die Nettolücke kann größer sein. Bitte die Renteninformation mitbringen.</p>
            <small>Vergleichsmodell {model.year} mit konstantem relativen Einkommen, {data.salaries} Gehältern, Jahresgrenze {euro(model.ceiling)} und vorläufigem Durchschnitt {euro(model.average)}. Rentenwert ab Juli 2026. Keine Prognose.</small></>,
        <><Metric title={'Nominaler Monatsbedarf in '+num('horizon')+' Jahren'} value={r.future}/>
            <Bars rows={[['Heute',num('wish')],['Später',r.future]]}/>
            Bei angenommenen {num('inflation').toLocaleString('de-DE')} % Inflation jährlich kostet ein Einkauf für 100 € dann {euro(r.basket)}.
            Mit 100 € bekommst du noch {r.purchasing.toFixed(1).replace('.',',')} % des Warenkorbs.
            <p>Gleicher Lebensstandard bei höheren Preisen. Die Rentenlücke rechnen wir separat in heutiger Kaufkraft.</p></>,
    ]
    return <div className={customer?'':'financeGrid'}>
        {!customer && <div><p>Monatswerte in Euro, soweit nicht anders angegeben. Leere Beträge zählen als null.</p>
            {input(step-3)}
            {step===5 && <small>Beispielquote aus der Vorlage, individuell veränderbar. Keine Gesundheitsangaben.</small>}
            {step===6 && <small>Die Anzahl der Gehälter wird aus dem Haushalt übernommen.</small>}
        </div>}
        <div className="chart">{content[step-3]}</div>
    </div>
}
