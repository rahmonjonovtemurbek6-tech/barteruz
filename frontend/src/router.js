import { createRouter, createWebHistory } from 'vue-router'
import { token } from './api'
const v = n => () => import(`./views/${n}.vue`)
const auth = { auth: true }
export const router = createRouter({ history: createWebHistory(), scrollBehavior: () => ({ top: 0 }), routes: [
  { path: '/', component: v('Home') }, { path: '/categories', component: v('Categories') },
  { path: '/login', component: v('Login') }, { path: '/contact', component: v('Contact') },
  { path: '/cart', component: v('Cart'), meta: auth }, { path: '/favorites', component: v('Favorites'), meta: auth },
  { path: '/checkout', component: v('Checkout'), meta: auth }, { path: '/orders', component: v('Orders'), meta: auth },
  { path: '/profile', component: v('Profile'), meta: auth }, { path: '/new', component: v('NewListing'), meta: auth },
  { path: '/listing/:id', component: v('Detail') },
] })
router.beforeEach(to => (to.meta.auth && !token.get() ? { path: '/login', query: { next: to.fullPath } } : true))
