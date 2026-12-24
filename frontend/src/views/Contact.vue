<script setup>
import { reactive, ref } from 'vue'
import { api } from '../api'
const f = reactive({ name: '', message: '' }), msg = ref(''), bad = ref(false)
const send = async () => {
  try { await api('/contact', { method: 'POST', body: f }); msg.value = 'Xabar yuborildi'; bad.value = false; f.name = f.message = '' }
  catch (e) { msg.value = e.message; bad.value = true }
}
</script>
<template>
  <h2 class="title">✈ Aloqa</h2>
  <div class="two">
    <div class="panel"><p>📞 +998 90 123 45 67<br><small>Dushanba – Shanba, 09:00–21:00</small></p><p>📍 Toshkent, O'zbekiston</p><p>✉ info@barteruz.uz</p></div>
    <div class="panel"><input class="in" v-model="f.name" placeholder="Ismingiz *" /><textarea class="in" rows="4" v-model="f.message" placeholder="Xabaringiz *"></textarea>
      <button class="btn block" @click="send">Xabar yuborish →</button><p :class="bad ? 'err' : 'ok'">{{ msg }}</p></div>
  </div>
</template>
