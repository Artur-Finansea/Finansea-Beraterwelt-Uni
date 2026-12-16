import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createElement} from 'react'
import {renderToStaticMarkup} from 'react-dom/server'
import {createServer} from 'vite'

const vite=await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom'})
const {Timeline,AdviceForm,Addenda,Filters,NewAdvice}=await vite.ssrLoadModule('/src/History.jsx')
const {Workspace}=await vite.ssrLoadModule('/src/App.jsx')
await vite.close()

const html=(component,props)=>renderToStaticMarkup(createElement(component,props))
const kinds=['Bestandsaufnahme','Bedarfsanalyse','Ergebnisgespräch','Vertragsberatung','Jahresgespräch','Sonstiges Kundengespräch']
const statuses=['Geplant','Entwurf','Abgeschlossen','Abgebrochen']
const record={id:1,status:'Entwurf',date:'2026-12-15',kind:kinds[1],subject:'Rücklagen',format:'advice',
    author:'Artur',customer:'Lina Beispiel',number:'K-000001',shared:false,notes:'Internes Beispiel',
    fields:{wishes:'Reise',agreements:'Vergleichen'},revision:2,addenda:[]}

test('Berater erreichen Historie und alle sechs Arten',()=>{
    assert.match(html(Workspace,{user:{role:'berater'}}),/>Beratungshistorie</)
    const form=html(NewAdvice,{kinds})
    for(const k of kinds) assert.ok(form.includes(k))
    assert.match(form,/Gespräch anlegen/)
    assert.doesNotMatch(form,/Abgeschlossen/)
})

test('Suchfeld, Zeitraum, Status und Erstgespräch im Filter',()=>{
    const result=html(Filters,{options:{kinds,statuses},customers:[{id:1,first_name:'Lina',last_name:'Beispiel',customer_number:'K-000001'}],
        value:{q:'Lina',kind:'Erstgespräch',status:'Geplant',from:'',to:'',customer_id:'1'}})
    assert.match(result,/K-000001/)
    assert.match(result,/Lina/)
    assert.match(result,/Erstgespräch/)
    assert.equal(result.match(/type="date"/g).length,2)
    for(const s of statuses) assert.ok(result.includes(s))
})

test('Verlauf zeigt Autor, Erstgespräch und nur bearbeitbare Entwürfe zum Fortsetzen',()=>{
    const result=html(Timeline,{rows:[record,{...record,id:2,kind:'Erstgespräch',format:'first',status:'Abgeschlossen'},
        {...record,id:3,archived:true}]})
    assert.equal(result.match(/Fortsetzen/g).length,1)
    assert.equal(result.match(/Details/g).length,2)
    assert.ok(result.indexOf('Bedarfsanalyse')<result.indexOf('Erstgespräch'))
    assert.match(result,/Artur/)
    assert.match(html(Timeline,{rows:[]}),/Keine Gespräche/)
})

test('Entwurf enthält Übernahme und Speicheraktionen, Abschluss bleibt gesperrt',()=>{
    const edit=html(AdviceForm,{record:{...record,source:{date:record.date,answers:{expectations:'Klarheit'}}}})
    for(const value of ['Entwurf speichern','Abschließen','Gespräch abbrechen','Klarheit','Reise']) assert.ok(edit.includes(value))
    const view=html(AdviceForm,{record:{...record,status:'Abgeschlossen',restricted:true}})
    assert.match(view,/<fieldset disabled/)
    assert.doesNotMatch(view,/Internes Beispiel|Gesprächsnotizen|Entwurf speichern|Abschließen/)
})

test('Nachträge zeigen Autor und unveränderlichen Text, Archiv hat kein Eingabefeld',()=>{
    const item={...record,status:'Abgeschlossen',addenda:[{id:1,body:'Rückfrage geklärt',author:'Marius',created:'2026-12-15T10:00:00Z'}]}
    const view=html(Addenda,{record:item})
    assert.match(view,/Marius/)
    assert.match(view,/Rückfrage geklärt/)
    assert.match(view,/Nachtrag festschreiben/)
    assert.doesNotMatch(html(Addenda,{record:{...item,archived:true}}),/textarea/)
})
