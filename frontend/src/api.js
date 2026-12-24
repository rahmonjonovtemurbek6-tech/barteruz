export const token = { get: () => localStorage.getItem('t'), set: v => (v ? localStorage.setItem('t', v) : localStorage.removeItem('t')) }
export async function api(path, { method = 'GET', body } = {}) {
  const h = {}, t = token.get(), form = body instanceof FormData
  if (t) h.Authorization = 'Token ' + t
  if (body && !form) h['Content-Type'] = 'application/json'
  const r = await fetch('/api' + path, { method, headers: h, body: body && (form ? body : JSON.stringify(body)) })
  const d = r.status === 204 ? null : await r.json().catch(() => ({}))
  if (r.status === 401 && t) { token.set(null); window.dispatchEvent(new Event('logout')) }
  if (!r.ok) throw new Error(d?.error || d?.detail || 'Xatolik')
  return d
}
export const money = n => n.toLocaleString('ru-RU').replace(/\s/g, ' ') + " so'm"

// BarterUz World API helpers
export const worldApi = {
  matches: () => api('/ai/matches'),
  offers: (body) => api('/barter/offers', body ? { method: 'POST', body } : {}),
  decideOffer: (id, decision) => api(`/barter/offers/${id}/decision`, { method: 'POST', body: { decision } }),
  conversations: (userId) => api('/chat/conversations', userId ? { method: 'POST', body: { user_id: userId } } : {}),
  messages: (id, body) => api(`/chat/conversations/${id}/messages`, body ? { method: 'POST', body: { body } } : {}),
  confirmExchange: (id) => api(`/exchanges/${id}/confirm`, { method: 'POST' }),
  disputeExchange: (id, reason) => api(`/exchanges/${id}/dispute`, { method: 'POST', body: { reason } }),
  review: (exchange_id, rating, comment = '') => api('/reviews', { method: 'POST', body: { exchange_id, rating, comment } }),
  notifications: () => api('/notifications'),
  readNotification: (id) => api(`/notifications/${id}/read`, { method: 'POST' }),
  report: (body) => api('/reports', { method: 'POST', body }),
  qrProfile: () => api('/profile/qr'),
  registerDevice: (token, platform = 'web') => api('/devices', { method: 'POST', body: { token, platform } }),
  adminStats: () => api('/admin/stats'),
}
