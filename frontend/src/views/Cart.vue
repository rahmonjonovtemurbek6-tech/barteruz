<script setup>
import { s, cartTotal, setQty, removeCart, clearCart } from '../store'
import { money } from '../api'
</script>
<template>
  <div class="between"><h2 class="title">🛒 Savatcha</h2><a v-if="s.cart.length" href="#" class="link" @click.prevent="clearCart">Savatchani tozalash 🗑</a></div>
  <p v-if="!s.cart.length" class="empty">Savatcha bo'sh. <RouterLink to="/">E'lonlarni ko'rish</RouterLink></p>
  <div v-for="{ listing: l, qty } in s.cart" :key="l.id" class="line">
    <div class="pic"><img v-if="l.image" :src="l.image" :alt="l.title" /><template v-else>{{ l.emoji }}</template></div>
    <div class="grow"><b>{{ l.title }}</b><p class="price">{{ money(l.price) }}</p></div>
    <div class="qty"><button @click="setQty(l.id, qty - 1)">−</button><span>{{ qty }}</span><button @click="setQty(l.id, qty + 1)">+</button></div>
    <p class="price sum">{{ money(l.price * qty) }}</p>
    <button class="icon" @click="removeCart(l.id)" aria-label="O'chirish">🗑</button>
  </div>
  <div class="between foot">
    <RouterLink to="/" class="btn ghost">← Xarid davom ettirish</RouterLink>
    <div class="total"><small>Jami summa:</small><b>{{ money(cartTotal) }}</b>
      <RouterLink v-if="s.cart.length" to="/checkout" class="btn">Buyurtma berish →</RouterLink></div>
  </div>
</template>
