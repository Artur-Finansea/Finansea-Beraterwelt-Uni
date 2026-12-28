export const steps = ['Produkte','Sparverhalten','Kosten','Fonds und Annahmen','Honorare','Ergebnis']
export const groups = [
    ['name','type','remuneration','asset','mode','source','company','edition','layer'],
    ['rate','interval','months','duration','timing','dynamic','lump','extras','asof','initial','transfer','first','plan'],
    ['alphaMode','alpha','spread','cap','assessed','beta','gamma','piece','entry','extraCost','load'],
    ['market','basis','inflation','fund','trade'],
    ['fee','location','service','financing','term','principal','interest','fees','settlement'],
    [],
]
export const transferable = ['rate','interval','months','duration','timing','dynamic','market','inflation']
const existing = p => p.mode==='Bestand'
const loan = p => p.financing==='Ja'
const staticBase = p => p.alphaMode==='static'
export const fields = {
    name:['Produktname','Text'], company:['Gesellschaft','Text','Optional'], edition:['Tarifstand','Text','Optional'],
    layer:['Vorsorgeschicht','Text','Nur zur Beschreibung'], source:['Beleg / Quelle','Text','Tarifunterlage ohne Kundendaten'],
    type:['Produktart',['Police','Depot']], remuneration:['Vergütung',['Brutto','Netto','Direkt']],
    asset:['Anlage',['Fonds','ETF'],'Vollständig fondsgebunden'], mode:['Vertrag',['Neu','Bestand']],
    rate:['Sparbeitrag','€','Je Zahlung',p=>!existing(p)],
    interval:['Zahlweise',{'1':'Monatlich','3':'Vierteljährlich','6':'Halbjährlich','12':'Jährlich'}],
    months:['Laufzeit','Jahre','Gesamte Vertragsdauer'], duration:['Beitragsdauer','Jahre','Wie lange wird eingezahlt?'],
    timing:['Fälligkeit',{late:'Am Ende',early:'Zu Beginn'},'Je Zahlungsperiode'],
    dynamic:['Dynamik','%','Ab dem zweiten Jahr',p=>!existing(p)],
    lump:['Einmalanlage','€','Zum Start'], extras:['Zuzahlungen','Text','Monat:Betrag · z. B. 6:200; 9:50 oder 0'],
    initial:['Altvermögen','€','Bestand am Stichtag',existing], transfer:['Übertragungswert','€','Bei Fortführung wie Altvermögen',existing],
    asof:['Stichtag','Datum','Beginn der Betrachtung',existing], first:['Erste Erhöhung','Mon.','Im Plan berücksichtigt',existing],
    plan:['Beitragsplan','Text','Inkl. Dynamik · 1:100; 2:100 oder 0',existing],
    alphaMode:['Abschlusskosten',{amount:'Festbetrag',static:'Beitragssumme'}],
    alpha:['Alpha','€','Einmalig oder Anteil der Beitragssumme'],
    spread:['Verteilung','Jahre','0 = sofortiger Abzug'], cap:['Bewertungsdauer','Jahre','Maximale Dauer für die Beitragssumme',staticBase],
    assessed:['Bewertungssumme','€','Belegter Bestandswert',p=>existing(p)&&staticBase(p)],
    beta:['Beta','%','Je Sparbeitrag'], gamma:['Gamma','%','Nominal pro Jahr auf Kapital vor später Rate'],
    piece:['Stückkosten','€','Pro Jahr, monatlich verteilt'], entry:['Einmalgeld','%','Auf die Einmalanlage'],
    extraCost:['Zuzahlungskosten','%','Je Zuzahlung'], load:['Kaufkosten','%','Auf verbleibendes Kaufbudget'],
    market:['Marktrendite','%','Effektiv pro Jahr'], inflation:['Inflation','%','Pro Jahr'],
    basis:['Renditebasis',{gross:'Vor Fondskosten',net:'Nach Fondskosten'},'Enthaltene Kosten werden nicht erneut abgezogen'],
    fund:['Fondskosten','%','Nominal pro Jahr',p=>p.basis!=='net'], trade:['Transaktionskosten','%','Je Kauf nach Beitragskosten'],
    fee:['Einmalhonorar','€','Bei Finanzierung der Kreditbetrag'], service:['Betreuung','€','Pro Monat'],
    location:['Zahlungsort',{external:'Extern',internal:'Im Vertrag'},'Für beide Honorare'],
    financing:['Finanzierung',['Nein','Ja'],'Extern, konstante Monatsraten'],
    term:['Finanzierungsdauer','Jahre','Monatliche Raten ab Vertragsbeginn',loan], principal:['Tilgung','€','Je Rate',loan],
    interest:['Zinsen','€','Je Rate',loan], fees:['Gebühren','€','Je Rate',loan],
    settlement:['Restablösung','€','Belegter Betrag bei Ablauf',loan],
}
export function blank(name) {
    return {name, mode:'Neu', interval:'1', timing:'late', alphaMode:'amount', basis:'gross', financing:'Nein', location:'external'}
}
export function example() {
    return ['100','125'].map((rate,i)=>({...blank(i?'Vertrag B':'Vertrag A'),type:'Police',asset:'Fonds',
        remuneration:'Brutto',source:'Fiktives Beispiel',rate,months:'360',duration:'360',
        ...Object.fromEntries('dynamic lump extras alpha spread beta gamma piece entry extraCost load market inflation fund trade fee service'.split(' ').map(k=>[k,'0']))}))
}
export function active(k,p) { return !fields[k][3] || fields[k][3](p) }
// Nur die Darstellung wechselt die Einheit. Die API erhält weiterhin ganze Monate.
export function durationParts(value) {
    if (!value) return {years:'', rest:0}
    if (!/^[0-9]+$/.test(value)) return {years:value,rest:0}
    const months=Number(value)
    return {years:String(Math.floor(months/12)), rest:months%12}
}
export function durationMonths(years,rest) {
    if (years==='') return ''
    const months=Number(years.replace(',','.'))*12
    if (!/^[0-9]+([,.][0-9]{1,2})?$/.test(years)||!Number.isInteger(months)) return years
    return String(months+Number(rest))
}
export function display(k,v) {
    if (v && fields[k][1]==='Jahre') {
        const {years,rest}=durationParts(v)
        const main=years==='1'?'1 Jahr':years+' Jahre'
        return rest ? main+' und '+rest+(rest===1?' Monat':' Monate') : main
    }
    const unit=fields[k][1]
    return v ? (typeof unit==='object' ? unit[v]||v : v+(['Text','Datum'].includes(unit)?'':' '+unit)) : 'offen'
}
export function harmonize(products,source,targets,keys) {
    const changes=[], skipped=[], from=products[source]
    const next=products.map((p,i)=>{
        if(i===source||!targets.includes(i)) return p
        const copy={...p}
        for(const k of keys.filter(k=>transferable.includes(k))){
            const label=p.name+' · '+fields[k][0]
            if(!from[k]||!active(k,p)||!active(k,from)||
                ((p.mode==='Bestand'||from.mode==='Bestand')&&!['inflation','market'].includes(k))||
                (k==='market' && p.basis!==from.basis)||
                (k==='months' && Number(from.months)<Number(keys.includes('duration')?from.duration:p.duration))||
                (k==='duration' && Number(from.duration)>Number(keys.includes('months')?from.months:p.months))){
                skipped.push(label+' – fehlender Wert, abweichende Basis oder unpassende Laufzeit')
            }else if(p[k]!==from[k]){
                changes.push(label+' · '+display(k,p[k])+' → '+display(k,from[k]))
                copy[k]=from[k]
            }
        }
        return copy
    })
    return {next,changes,skipped}
}
export function latestOnly(){
    let version=0
    return ()=>{const id=++version; return ()=>id===version}
}
export function euros(value) {
    if(value==null) return 'offen'
    const [int,dec]=value.split('.')
    return int.replace(/\B(?=(\d{3})+(?!\d))/g,'.')+(dec&&dec!=='00'?','+dec:'')+' €'
}
