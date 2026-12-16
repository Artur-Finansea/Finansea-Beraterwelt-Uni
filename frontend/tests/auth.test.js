import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { api } from '../src/api.js'

const vite = await createServer({ server: { middlewareMode: true, hmr: false }, appType: 'custom' })
const { Workspace, Login, Dashboard } = await vite.ssrLoadModule('/src/App.jsx')
const { CustomerForm, CustomerTable } = await vite.ssrLoadModule('/src/Customers.jsx')
await vite.close()

test('Kundenformular bietet nur der Administration aktive Berater an', () => {
    const advisors = [
        {id: 1, role:'admin', is_active:true, full_name:'Administration'},
        {id: 2, role:'berater', is_active:true, full_name:'Aktiver Berater'},
        {id: 3, role:'berater', is_active:false, full_name:'Gesperrter Berater'},
    ]
    const form = admin => renderToStaticMarkup(createElement(CustomerForm, {admin, advisors, row:{}}))
    assert.match(form(true), /Aktiver Berater/)
    assert.doesNotMatch(form(true), /Gesperrter Berater|Administration/)
    assert.doesNotMatch(form(false), /advisor_id/)
    assert.match(form(false), /name="first_name"/)
    assert.match(form(false), /name="last_name"/)
})

test('Tabelle zeigt Nummer, Archivstatus, Aktenzugang und leere Auswahl', () => {
    const table = rows => renderToStaticMarkup(createElement(CustomerTable, {rows}))
    const html = table([{id:1, customer_number:'K-000001', is_archived:true}])
    assert.match(html, /K-000001/)
    assert.match(html, /Archiviert/)
    assert.match(html, /Akte öffnen/)
    assert.match(table([]), /Keine Kunden/)
})

test('Dashboard zeigt einen Ladezustand und kennzeichnet geplante Bereiche', () => {
    const html = renderToStaticMarkup(createElement(Dashboard, {user:{full_name:'Demo'}}))
    assert.match(html, /Aktive Kunden/)
    assert.match(html, /…/)
    assert.match(html, /Beratungsgespräche/)
    assert.equal(html.match(/In Planung/g).length, 1)
})

test('Login maskiert das Passwort und sperrt den Button beim Laden', () => {
    const html = renderToStaticMarkup(createElement(Login, {busy:true}))
    assert.match(html, /type="password"/)
    assert.match(html, /Anzeigen/)
    assert.match(html, /disabled/)
    assert.match(html, /Anmeldung läuft/)
})

test('Regulärer Build enthält selbst bei übergebenen Demo-Daten keine Schnellwahl', () => {
    const html = renderToStaticMarkup(createElement(Login, {
        demoAccounts: [{alias: 'admin', label: 'Administrator'}],
    }))
    assert.doesNotMatch(html, /Schnelllogin|Administrator/)
})

test('Lokale Schnellwahl benötigt die Backend-Liste und behält das Passwortformular', async () => {
    const local = await createServer({
        server: { middlewareMode: true, hmr: false }, appType: 'custom',
        define: { 'import.meta.env.VITE_LOCAL_DEMO': JSON.stringify('true') },
    })
    try {
        const { Login: DemoLogin } = await local.ssrLoadModule('/src/App.jsx')
        assert.doesNotMatch(renderToStaticMarkup(createElement(DemoLogin)), /Schnelllogin/)
        const demoAccounts = ['Administrator', 'Artur', 'Marius'].map(label => ({alias:label, label}))
        const html = renderToStaticMarkup(createElement(DemoLogin, {demoAccounts, busy:true}))
        assert.match(html, /Schnelllogin – Demo-Modus/)
        for (const {label} of demoAccounts) assert.ok(html.includes('>' + label + '</button>'))
        assert.match(html, /type="password"/)
        assert.match(html, /<fieldset[^>]*disabled/)
    } finally {
        await local.close()
    }
})

test('Benutzerverwaltung nur im Admin-Menü', () => {
    const menu = role => renderToStaticMarkup(createElement(Workspace, {user:{role, full_name:'Demo'}}))
    assert.match(menu('admin'), />Benutzer</)
    assert.doesNotMatch(menu('berater'), />Benutzer</)
    assert.match(menu('berater'), /Mein Profil/)
})

test('Schreibzugriffe holen CSRF und melden Serverfehler', async t => {
    const mock = t.mock.method(globalThis, 'fetch', async path =>
        path.endsWith('csrf') ? Response.json({csrf:'test'}) : Response.json({error:'Abgewiesen'}, {status:403}))
    await assert.rejects(api('/api/auth/logout', 'POST'), {status:403, message:'Abgewiesen'})
    assert.equal(mock.mock.calls[0].arguments[0], '/api/auth/csrf')
    const options = mock.mock.calls[1].arguments[1]
    assert.equal(options.headers['X-CSRF-Token'], 'test')
    assert.equal(options.credentials, 'same-origin')
})
