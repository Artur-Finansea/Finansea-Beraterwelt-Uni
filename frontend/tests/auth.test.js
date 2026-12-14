import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'
import { api } from '../src/api.js'

const vite = await createServer({ server: { middlewareMode: true, hmr: false }, appType: 'custom' })
after(() => vite.close())
const { Workspace, Login } = await vite.ssrLoadModule('/src/App.jsx')

test('Login maskiert das Passwort und sperrt den Button beim Laden', () => {
    const html = renderToStaticMarkup(createElement(Login, {busy:true}))
    assert.match(html, /type="password"/)
    assert.match(html, /Anzeigen/)
    assert.match(html, /disabled/)
    assert.match(html, /Anmeldung läuft/)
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
