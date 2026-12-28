import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'
import {contractCount,contractDetails,basis,fields,standard,difference,illustration,savingsTransfer,demoContracts,demoPlan} from '../src/insuranceData.js'

const vite=await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom'})
const {ContractEditor,PlanEditor}=await vite.ssrLoadModule('/src/InsuranceForms.jsx')
const {Presentation,Comparison}=await vite.ssrLoadModule('/src/InsuranceView.jsx')
await vite.close()
const html=(component,props)=>renderToStaticMarkup(createElement(component,props))
const options={frequencies:['Monatlich'],states:['Aktiv'],reviews:['Zu prüfen'],ratings:['Unbekannt'],
    actions:['Wechseln','Anpassen'],decisions:['Offen','Angenommen'],acceptance:['Ausstehend']}
const contracts=demoContracts.map((c,i)=>({...c,id:i+1,revision:1,notes:'Privatbeispiel',number:'InterneNummer'}))
const data=demoPlan(contracts)
const view={...data,created:'2026-12-16',customer:'Lina Beispiel',monthly:['27','23','-4.00'],before:'324',
    after:'276',delta:'-48',percent:'-14.81',sectors:[{sector:'Hausrat',before:'180',after:'204',delta:'24'}],
    rows:[{current:contracts[0],proposal:data.actions[0],sector:'Privathaftpflicht',delta:'-72',monthly:[12,6,-6],
        differences:data.actions[0].features.map(f=>({...f,new:f.value,old:'Unbekannt'}))}]}

test('Sparten, eigene Merkmale und getrennte Prüffelder im Vertragseditor',()=>{
    assert.equal(Object.keys(fields).length,18)
    for(const sector of Object.keys(fields)){
        const form=html(ContractEditor,{data:{sector,features:standard(sector)},options})
        for(const label of fields[sector]) assert.ok(form.includes(label))
        assert.match(form,/Vertragsstatus/)
        assert.match(form,/Prüfstatus/)
    }
    const form=html(ContractEditor,{data:{sector:'Musikinstrument',features:[{label:'Reise',value:'Unbekannt'}]},options})
    assert.match(form,/Musikinstrument/)
    assert.match(form,/Reise/)
    assert.match(form,/Unbekannt/)
})

test('Unabhängige Konzepte übergeben Vertragsrevisionen und getrennte Entscheidungen',()=>{
    assert.deepEqual(basis(contracts),{'1':1,'2':1})
    const second=demoPlan(contracts)
    second.actions[0].decision='Angenommen'
    assert.equal(data.actions[0].decision,'Offen')
    const form=html(PlanEditor,{data,options,contracts})
    for(const label of ['Kundenentscheidung','Annahme durch Versicherer','Umsetzung bestätigt','Bewertung','Schlussstand'])
        assert.ok(form.includes(label))
})

test('Kundenmodus zeigt beide Leistungsrichtungen und keine Verwaltungsdaten',()=>{
    const output=html(Presentation,{view,plan:true})
    for(const label of ['Verbesserung','Verschlechterung','Ersparnis','Mehrkosten','Vollbild','Ausstehend'])
        assert.ok(output.includes(label))
    assert.doesNotMatch(output,/Privatbeispiel|InterneNummer/)
    assert.match(html(Comparison,{view:{...view,delta:null}}),/Unvollständige Berechnung/)
    assert.equal(difference(null),'Unvollständig')
    assert.match(difference(0),/Unverändert/)
})

test('Nur echte Ersparnis übertragbar, Beispiel mit Monatsende und Nullzins',()=>{
    assert.equal(savingsTransfer(view).monthly,'4.00')
    for(const v of [null,'0.00','1.00']) assert.equal(savingsTransfer({monthly:[0,0,v]}),null)
    assert.deepEqual(illustration(4,20,0),{paid:960,total:960,gain:0})
    assert.ok(illustration(4,20,3).gain>0)
    assert.equal(illustration(4,0,3),null)
    assert.equal(illustration(4,20,''),null)
})

test('Vertragsanzahl verwendet nur für eins die Einzahl',()=>{
    assert.equal(contractCount(0),'0 Verträge')
    assert.equal(contractCount(1),'1 Vertrag')
    assert.equal(contractCount(2),'2 Verträge')
})

test('Trennzeichen stehen nur zwischen vorhandenen Angaben',()=>{
    assert.equal(contractDetails('Mustersee','Basis','42'),'Mustersee · Basis · 42')
    assert.equal(contractDetails('Mustersee','  ','42'),'Mustersee · 42')
    assert.equal(contractDetails('Mustersee',null,undefined),'Mustersee')
    assert.equal(contractDetails('',null,'42'),'42')
    assert.equal(contractDetails(null,'  '),'')
    const proposal={...data.actions[0],start:''}
    const output=html(Comparison,{view:{...view,rows:[{...view.rows[0],proposal}]},plan:true})
    assert.match(output,/Jährlich<p>/)
})
