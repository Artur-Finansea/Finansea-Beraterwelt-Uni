export async function api(path, method = 'GET', body = {}) {
    const options = { method, credentials: 'same-origin', cache: 'no-store' }
    if (method !== 'GET') {
        const { csrf } = await api('/api/auth/csrf')
        options.headers = { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf }
        options.body = JSON.stringify(body)
    }
    const response = await fetch(path, options)
    if (response.ok && response.headers.get('Content-Type')?.startsWith('application/pdf')) return response.blob()
    if (response.status === 204) return null
    const data = await response.json().catch(() => ({}))
    if (!response.ok) {
        const error = new Error(data.error || 'Anfrage fehlgeschlagen.')
        error.status = response.status
        throw error
    }
    return data
}
