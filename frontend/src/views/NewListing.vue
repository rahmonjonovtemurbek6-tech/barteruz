<script setup>
import { reactive, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'
import { s } from '../store'
const r = useRouter(), err = ref(''), busy = ref(false), file = ref(null)
const f = reactive({ title: '', description: '', price: '', city: 'Toshkent', category: 'other', type: 'sale' })
const preview = computed(() => (file.value ? URL.createObjectURL(file.value) : ''))
const pick = e => {
  const x = e.target.files[0]
  if (x && x.size > 5 * 1024 * 1024) { err.value = 'Rasm 5 MB dan oshmasin'; e.target.value = ''; return }
  err.value = ''; file.value = x || null
}
const post = async () => {
  const fd = new FormData(); Object.entries(f).forEach(([k, v]) => fd.append(k, v)); if (file.value) fd.append('image', file.value)
  busy.value = true
  try { await api('/listings', { method: 'POST', body: fd }); r.push('/profile') } catch (e) { err.value = e.message } finally { busy.value = false }
}
</script>
<template>
  <h2 class="title">＋ E'lon joylash</h2>
  <div class="two">
    <div class="panel">
      <input class="in" v-model="f.title" placeholder="Buyum nomi *" maxlength="120" />
      <textarea class="in" rows="4" v-model="f.description" placeholder="Tavsif: holati, kafolat, nimaga almashtirasiz…"></textarea>
      <input class="in" v-model="f.price" type="number" min="1" inputmode="numeric" placeholder="Narxi (so'm) *" />
      <input class="in" v-model="f.city" placeholder="Shahar" />
      <select class="in" v-model="f.category"><option v-for="c in s.cats" :key="c.id" :value="c.id">{{ c.icon }} {{ c.name }}</option></select>
      <label class="radio"><input type="radio" v-model="f.type" value="sale" />Sotiladi</label>
      <label class="radio"><input type="radio" v-model="f.type" value="barter" />Barter (almashtiraman)</label>
    </div>
    <div class="panel">
      <h3>Rasm</h3>
      <img v-if="preview" :src="preview" class="pv" alt="" />
      <input class="in" type="file" accept="image/*" @change="pick" />
      <p v-if="err" class="err">{{ err }}</p>
      <button class="btn block" :disabled="busy" @click="post">{{ busy ? 'Yuklanmoqda…' : "E'lonni joylash" }}</button>
    </div>
  </div>
</template>
