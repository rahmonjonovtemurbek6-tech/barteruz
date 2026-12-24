<script setup>

import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { signIn } from '../store'
import { api } from '../api'

const r = useRouter()
const route = useRoute()
const reg = ref(false)
const err = ref('')
const f = reactive({
  name: '',
  username: '',
  password: '',
  phone: '',
  code: ''
})

const link = ref('')
const getCode = async () => {
  // oynani bosilgan zahoti ochamiz, aks holda brauzer bloklaydi
  const tab = window.open('', '_blank')
  if (tab) tab.opener = null
  try {
    err.value = ''
    link.value = (await api('/auth/request-code', { method: 'POST', body: { phone: f.phone } })).telegram_url
    if (tab) tab.location.href = link.value
  } catch (e) {
    tab?.close()
    err.value = e.message
  }
}

const go = async () => {
  if (reg.value && !f.code) return getCode()
  try {
    err.value = ''
    await signIn(reg.value ? 'register' : 'login', f)
    r.push(route.query.next || '/')
  } catch (e) {
    err.value = e.message
  }
}

</script>

<template>
  <div class="panel narrow">
    <h2 class="title">
      {{ reg ? "Ro'yxatdan o'tish" : 'Kirish' }}
    </h2>

    <input v-if="reg" class="in" v-model="f.name"
      placeholder="Ism familiya" />

    <input class="in" v-model="f.username"
      placeholder="Login *" />

    <input class="in" v-model="f.password"
      type="password" placeholder="Parol * (kamida 6 belgi)" />

    <template v-if="reg">
      <input class="in" v-model="f.phone"
        type="tel" placeholder="Telefon raqam (+998...)" />

      <button type="button" class="btn ghost block" @click="getCode">Telegramdan kod olish</button>
      <a v-if="link" :href="link" target="_blank" rel="noopener" class="btn block">Telegram botni ochish</a>

      <input class="in" v-model="f.code"
        inputmode="numeric" maxlength="6"
        placeholder="6 xonali Telegram kodi" />
    </template>

    <p v-if="err" class="err">{{ err }}</p>

    <button class="btn block" @click="go">
      {{ reg ? "Ro'yxatdan o'tish" : 'Kirish' }}
    </button>

    <p class="empty">
      <a href="#" class="link"
        @click.prevent="reg = !reg; err = ''">
        {{ reg ? 'Akkauntim bor' : "Akkaunt yo'qmi? Ro'yxatdan o'ting" }}
      </a>
    </p>
  </div>
</template>

