<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api, money } from '../api'
import { s, logout, load } from '../store'
const r = useRouter(), p = ref({}), mine = ref([]), msg = ref('')
const fetchMine = async () => { mine.value = await api('/listings/mine') }
const save = async () => { p.value = await api('/profile', { method: 'PUT', body: p.value }); s.user = p.value; msg.value = 'Saqlandi' }
const del = async l => { if (confirm(`"${l.title}" o'chirilsinmi?`)) { await api('/listings/' + l.id, { method: 'DELETE' }); await fetchMine(); load() } }
const out = () => { logout(); r.push('/') }
onMounted(async () => { p.value = await api('/profile'); fetchMine() })
</script>
<template>
  <div class="two profile">
    <aside class="panel center"><div class="avatar big">{{ (p.name || '?')[0] }}</div><b>{{ p.name }}</b><small>@{{ p.username }}</small>
      <RouterLink to="/orders" class="btn ghost block">Buyurtmalarim</RouterLink><RouterLink to="/favorites" class="btn ghost block">Sevimlilar</RouterLink>
      <RouterLink to="/contact" class="btn ghost block">Aloqa</RouterLink>
      <a v-if="p.is_staff" href="/admin/" class="btn block">Admin panel</a>
      <button class="btn ghost block" @click="out">Chiqish</button></aside>
    <section>
      <div class="panel"><h3>Profil ma'lumotlari</h3>
        <label class="fld">Ism familiya<input class="in" v-model="p.name" /></label>
        <label class="fld">Telefon<input class="in" v-model="p.phone" inputmode="tel" /></label>
        <label class="fld">Manzil<input class="in" v-model="p.address" /></label>
        <button class="btn" @click="save">Saqlash</button><span class="ok">{{ msg }}</span></div>
      <h2 class="h">Mening e'lonlarim <RouterLink to="/new">＋ Yangi e'lon</RouterLink></h2>
      <p v-if="!mine.length" class="empty">Hali e'lon joylamagansiz.</p>
      <div v-for="l in mine" :key="l.id" class="line">
        <div class="pic"><img v-if="l.image" :src="l.image" alt="" /><template v-else>{{ l.emoji }}</template></div>
        <div class="grow"><b>{{ l.title }}</b><p class="price">{{ money(l.price) }}</p><p v-if="!l.isActive" class="meta">Admin tomonidan yashirilgan</p></div>
        <button class="icon" @click="del(l)" aria-label="O'chirish">🗑</button>
      </div>
    </section>
  </div>
</template>
