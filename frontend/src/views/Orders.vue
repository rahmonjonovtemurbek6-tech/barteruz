<script setup>
import { ref, computed, onMounted } from 'vue'
import { api, money } from '../api'
const orders = ref([]), tab = ref('all')
const names = { pending: 'Yetkazilmoqda', done: 'Tugallangan', cancelled: 'Bekor qilingan' }
const shown = computed(() => orders.value.filter(o => tab.value === 'all' || o.status === tab.value))
const count = st => orders.value.filter(o => o.status === st).length
const finish = async o => { Object.assign(o, await api('/orders/' + o.id, { method: 'PATCH', body: { status: 'done' } })) }
onMounted(async () => { orders.value = await api('/orders') })
</script>
<template>
  <h2 class="title">📦 Buyurtmalar tarixi</h2>
  <div class="pills">
    <button :class="{ on: tab === 'all' }" @click="tab = 'all'">Barchasi ({{ orders.length }})</button>
    <button :class="{ on: tab === 'pending' }" @click="tab = 'pending'">Yetkazilmoqda ({{ count('pending') }})</button>
    <button :class="{ on: tab === 'done' }" @click="tab = 'done'">Tugallangan ({{ count('done') }})</button>
  </div>
  <p v-if="!shown.length" class="empty">Buyurtmalar yo'q.</p>
  <div v-for="o in shown" :key="o.id" class="line">
    <div class="pic sm"><img v-if="o.items[0]?.listing.image" :src="o.items[0].listing.image" alt="" /><template v-else>{{ o.items[0]?.listing.emoji }}</template></div>
    <div class="grow"><b>{{ o.items.map(i => i.listing.title).join(', ') }}</b><p class="meta">{{ new Date(o.date).toLocaleString('uz') }}</p></div>
    <span class="status" :class="o.status">{{ names[o.status] }}</span>
    <p class="price">{{ money(o.total) }}</p>
    <a v-if="o.status === 'pending'" href="#" class="link" @click.prevent="finish(o)">Qabul qildim</a>
  </div>
</template>
