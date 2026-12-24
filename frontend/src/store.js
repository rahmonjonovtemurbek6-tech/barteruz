import { reactive, computed } from 'vue'
import { api, token } from './api'
import { router } from './router'
export const s = reactive({ cart: [], favs: [], cats: [], user: null })
export const cartCount = computed(() => s.cart.reduce((n, i) => n + i.qty, 0))
export const cartTotal = computed(() => s.cart.reduce((n, i) => n + i.qty * i.listing.price, 0))
export const isFav = id => s.favs.some(f => f.id === id)
export const logout = () => { token.set(null); s.user = null; s.cart = []; s.favs = [] }
window.addEventListener('logout', logout)
export const load = async () => {
  s.cats = await api('/categories')
  if (token.get()) { try { [s.user, s.cart, s.favs] = await Promise.all([api('/auth/me'), api('/cart'), api('/favorites')]) } catch { logout() } }
}
export const signIn = async (mode, body) => { const r = await api('/auth/' + mode, { method: 'POST', body }); token.set(r.token); await load() }
const guard = fn => (...a) => (s.user ? fn(...a) : router.push('/login'))
export const addCart = guard(async id => { s.cart = await api('/cart', { method: 'POST', body: { id } }) })
export const setQty = async (id, qty) => { s.cart = await api('/cart/' + id, { method: 'PATCH', body: { qty } }) }
export const removeCart = async id => { s.cart = await api('/cart/' + id, { method: 'DELETE' }) }
export const clearCart = async () => { s.cart = await api('/cart', { method: 'DELETE' }) }
export const toggleFav = guard(async id => { s.favs = await api('/favorites/' + id, { method: 'POST' }) })
