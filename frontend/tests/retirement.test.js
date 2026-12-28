import {test} from 'node:test'
import assert from 'node:assert/strict'
import {display,durationParts,durationMonths,blank,example,harmonize,latestOnly,euros} from '../src/retirement.js'

test('Leere Angaben bleiben unbekannt, Demo enthält explizite Nullen',()=>{
    assert.equal(blank('A').market,undefined)
    const [a,b]=example()
    assert.deepEqual([a.rate,b.rate,a.months,b.market,a.inflation,b.gamma],['100','125','360','0','0','0'])
})
test('Übernahme zeigt Änderungen und erhält Honorare, Quelle und Tarif',()=>{
    const plans=example()
    Object.assign(plans[1],{fee:'120',gamma:'1,2'})
    const {changes,next}=harmonize(plans,0,[1],['rate','fee','gamma','name'])
    assert.match(changes[0],/125 € → 100 €/)
    assert.deepEqual(next[1],{...plans[1],rate:'100'})
    assert.equal(plans[1].rate,'125')
})
test('Bestandsplan und abweichende Renditebasis schützen',()=>{
    const plans=example()
    Object.assign(plans[1],{basis:'net',mode:'Bestand'})
    assert.equal(harmonize(plans,0,[1],['market','rate']).skipped.length,2)
})
test('Eingabe entwertet die laufende Antwort vor dem nächsten Abruf',()=>{
    const begin=latestOnly(), first=begin(), second=begin()
    assert.equal(first(),false)
    assert.equal(second(),true)
    begin()
    assert.equal(second(),false)
})
test('Anzeige erhält die vom Server gelieferten Centstellen',()=>{
    assert.equal(euros('2324.67'),'2.324,67 €')
    assert.equal(euros('-9000.00'),'-9.000 €')
    assert.equal(euros(null),'offen')
})

test('Dauern in Jahren mit exaktem Rest erhalten gespeicherte Monatswerte',()=>{
    for(let n=0;n<=1200;n++){
        const {years,rest}=durationParts(String(n))
        assert.equal(durationMonths(years,rest),String(n))
    }
    assert.equal(durationMonths('',0),'')
    assert.equal(durationMonths('1200',0),'14400')
    assert.equal(durationMonths('2,5',0),'30')
    assert.equal(durationMonths('1,25',0),'15')
    assert.equal(durationMonths('1,2',0),'1,2')
    assert.equal(display('months','360'),'30 Jahre')
    assert.equal(display('duration','13'),'1 Jahr und 1 Monat')
    assert.equal(display('spread','12'),'1 Jahr')
    assert.equal(display('cap','300'),'25 Jahre')
    assert.equal(display('term','18'),'1 Jahr und 6 Monate')
    const plans=example()
    plans[1].duration='240'
    assert.match(harmonize(plans,0,[1],['duration']).changes[0],/20 Jahre → 30 Jahre/)
})
