const costs = {housing:'Wohnen inkl. Hausrate', living:'Lebenshaltung', mobility:'Mobilität',
    leisure:'Freizeit', insurance:'Versicherungen', loans:'Weitere Kreditraten', otherCosts:'Sonstiges'}
export const groups = [
    {net:'Nettogehalt je Zahlung', salaries:'Gehälter pro Jahr', other:'Weitere Nettoeinnahmen', ...costs},
    {assets:'Vermögen zum heutigen Wert', debts:'Offene Restschulden'},
    {replacement:'Beispielhafte Ersatzquote (%)', target:'Gewünschter Nettoschutz', covered:'Vorhandener Nettoschutz'},
    {wish:'Gewünschter Nettobetrag heute', gross:'Bruttogehalt je Zahlung', years:'Beitragsjahre insgesamt', extra:'Weitere Netto-Alterseinkünfte heute'},
    {horizon:'Jahre bis zur Rente', inflation:'Inflation pro Jahr (%)'},
]
export const numberKeys = groups.flatMap(group => Object.keys(group))
export const limits = {salaries:[1,24], years:[0,65], replacement:[0,100], horizon:[0,80], inflation:[0,15]}
export const euro = value => value.toLocaleString('de-DE',{style:'currency',currency:'EUR'})

export function calculate(data, model) {
    const n = key => Number(data[key] || 0)
    const net = n('net') * n('salaries') / 12
    const income = net + n('other')
    const expenses = Object.keys(costs).reduce((sum,k) => sum+n(k),0)
    const substitute = net * n('replacement') / 100
    const points = Math.min(n('gross')*n('salaries'),model.ceiling) / model.average
    const pension = points*n('years')*model.point
    const factor = (1+n('inflation')/100)**n('horizon')
    return {net,income,costs:expenses,surplus:income-expenses,wealth:n('assets')-n('debts'),
        substitute,loss:net-substitute,shortfall:Math.max(0,expenses-substitute-n('other')),
        protection:Math.max(0,n('target')-n('covered')),points,pension,
        gap:Math.max(0,n('wish')-pension-n('extra')),future:n('wish')*factor,
        basket:100*factor,purchasing:100/factor}
}
