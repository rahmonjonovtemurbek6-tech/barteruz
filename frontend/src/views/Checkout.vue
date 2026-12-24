<script setup>
import { reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, money } from '../api'
import { s, cartTotal, load } from '../store'
const router = useRouter(), f = reactive({ name: '', phone: '', address: '', payment: 'click' }), err = ref('')
watch(() => s.user, u => u && Object.assign(f, { name: u.name, phone: u.phone, address: u.address }), { immediate: true })
const submit = async () => {
  try { await api('/orders', { method: 'POST', body: f }); await load(); router.push('/orders') } catch (e) { err.value = e.message }
}
</script>
<template>
  <h2 class="title">🎁 Buyurtmani rasmiylashtirish</h2>
  <div class="two">
    <div class="panel">
      <h3>Shaxsiy ma'lumotlar</h3>
      <input class="in" v-model="f.name" placeholder="Ism familiya *" />
      <input class="in" v-model="f.phone" placeholder="Telefon raqam *" inputmode="tel" />
      <input class="in" v-model="f.address" placeholder="Manzil *" />
      <h3>To'lov usuli</h3>
      <label v-for="p in ['click', 'payme', 'cash']" :key="p" class="radio"><input type="radio" v-model="f.payment" :value="p" />{{ { click: 'Click', payme: 'Payme', cash: 'Naqd pul' }[p] }}</label>
    </div>
    <div class="panel">
      <h3>Buyurtma tarkibi</h3>
      <div v-for="{ listing: l, qty } in s.cart" :key="l.id" class="mini"><span class="pic sm"><img v-if="l.image" :src="l.image" alt="" /><template v-else>{{ l.emoji }}</template></span><b>{{ l.title }} ×{{ qty }}</b><p class="price">{{ money(l.price * qty) }}</p></div>
      <div class="between"><small>Jami summa:</small><b class="price">{{ money(cartTotal) }}</b></div>
      <p v-if="err" class="err">{{ err }}</p>
      <button class="btn block" @click="submit">Buyurtmani tasdiqlash →</button>
    </div>
  </div>
</template>
