const retirement = ['Monatlicher Beitrag','Rentenbeginn','Garantierte Rente','Garantierter Rentenfaktor','Aktueller Vertragswert','Kosten']
export const fields = {
    Privathaftpflicht:['Deckungssumme','Selbstbeteiligung','Schlüsselverlust','Forderungsausfalldeckung','Bestleistungsgarantie'],
    Hausrat:['Versicherungssumme','Elementarschäden','Fahrraddiebstahl','Selbstbeteiligung'],
    Wohngebäude:['Versicherungswert','Elementarschäden','Grobe Fahrlässigkeit'],
    Rechtsschutz:['Deckungssumme','Bausteine','Selbstbeteiligung','Wartezeit'],
    Kfz:['Haftpflichtdeckung','Teilkasko oder Vollkasko','Selbstbeteiligung Teilkasko','Selbstbeteiligung Vollkasko','Jahresfahrleistung','Schadenfreiheitsklasse'],
    Unfall:['Invaliditätssumme','Progression','Unfallrente'],
    Berufsunfähigkeit:['Monatliche BU-Rente','Versicherungsendalter','Leistungsendalter','Beitragsdynamik','Garantierte Leistungsdynamik','Arbeitsunfähigkeitsklausel','Nachversicherungsmöglichkeiten','Zahlbeitrag','Bruttobeitrag'],
    Grundfähigkeitsversicherung:['Monatliche Rente','Endalter','Versicherte Grundfähigkeiten','Prognosezeitraum','Zusatzbausteine','Leistungsauslöser'],
    Risikolebensversicherung:['Todesfallsumme','Summenverlauf','Endalter'],
    'Private Krankenversicherung':['Selbstbeteiligung','Tarifbausteine','Erstattungssätze'],
    Krankenzusatzversicherung:['Tarifbausteine','Höchstbeträge','Wartezeit'],
    Pflegeversicherung:['Tagegeld','Leistungsstufen','Beitragsbefreiung'],
    Altersvorsorge:retirement, 'Betriebliche Altersvorsorge':retirement, Basisrente:retirement,
    Tierhalterhaftpflicht:['Deckungssumme','Selbstbeteiligung','Mietsachschäden'],
    Tierkrankenversicherung:['Erstattungssatz','Jahreslimit','Selbstbeteiligung'],
    'Sonstige Versicherungen':[],
}

export const standard = sector => (Object.hasOwn(fields,sector)?fields[sector]:[]).map(label=>({label,value:''}))
export const basis = contracts => Object.fromEntries(contracts.map(c=>[c.id,c.revision]))
export const eur = value => value == null ? 'Unvollständig' :
    Number(value).toLocaleString('de-DE',{style:'currency',currency:'EUR'})
export const difference = value => value == null ? 'Unvollständig' : Number(value)===0?'Unverändert':
    eur(Math.abs(value)) + (value<0?' Ersparnis':' Mehrkosten')

export function savingsTransfer(view) {
    const delta = view.monthly[2]
    return delta != null && Number(delta)<0 ? {monthly:delta.slice(1),currency:'EUR',asOf:view.created} : null
}

export function illustration(rate,years,percent) {
    if(![rate,years,percent].every(x=>String(x).trim() && Number.isFinite(Number(x))) ||
        rate<0 || rate>999999999 || !Number.isInteger(+years) || years<1 || years>60 || percent<0 || percent>20) return null
    const months=years*12
    const growth=Math.log1p(percent/100)/12
    const paid=rate*months
    const total=growth ? rate*Math.expm1(growth*months)/Math.expm1(growth) : paid
    return {paid,total,gain:total-paid}
}

export const demoContracts = [
    {sector:'Privathaftpflicht',company:'Musterbucht',tariff:'Basis',premium:'12',frequency:'Monatlich',
        features:[{label:'Deckungssumme',value:'10 Mio. €'},{label:'Selbstbeteiligung',value:'0 €'}]},
    {sector:'Hausrat',company:'Beispielhafen',tariff:'Kompakt',premium:'90',frequency:'Halbjährlich',
        features:[{label:'Fahrraddiebstahl',value:'500 €'}]},
]
export function demoPlan(contracts) {
    return {name:'Beispiel · Schutz im Alltag',cost:'25',next:'Angebote prüfen und Annahme abwarten.',
        actions:[
            {contract:contracts[0].id,action:'Wechseln',company:'Fiktivsee',tariff:'Weitblick',premium:'72',frequency:'Jährlich',
                reason:'Höhere Deckung bei niedrigerem Beitrag.',advantages:'Mehr Deckung',risks:'Eigenanteil steigt',
                conditions:'Schriftliche Annahme ausstehend',acceptance:'Ausstehend',decision:'Offen',source:'Fiktives Angebot A',
                features:[{label:'Deckungssumme',value:'20 Mio. €',rating:'Verbesserung'},
                    {label:'Selbstbeteiligung',value:'100 €',rating:'Verschlechterung'}]},
            {contract:contracts[1].id,action:'Anpassen',company:'Beispielhafen',tariff:'Rad Plus',premium:'51',frequency:'Vierteljährlich',
                reason:'Das Fahrrad soll höher abgesichert sein.',risks:'Mehrbeitrag',decision:'Offen',source:'Fiktives Angebot B',
                features:[{label:'Fahrraddiebstahl',value:'2.500 €',rating:'Verbesserung'}]},
        ]}
}

export function contractCount(count) {
    return count + (count === 1 ? ' Vertrag' : ' Verträge')
}

export function contractDetails(...parts) {
    return parts.map(part => String(part ?? '').trim()).filter(Boolean).join(' · ')
}
