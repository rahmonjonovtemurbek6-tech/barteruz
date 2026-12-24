<script setup>
import { onMounted, ref } from 'vue'
import { s, cartCount, load } from './store'
import AppIcon from './components/AppIcon.vue'
const showSplash = ref(true)
onMounted(() => {
  load()
  window.setTimeout(() => { showSplash.value = false }, 1900)
})
const links = [['/', 'Bosh sahifa', 'home'], ['/categories', 'Kategoriyalar', 'grid'], ['/new', "E'lon", 'plus'], ['/cart', 'Savatcha', 'cart'], ['/favorites', 'Sevimlilar', 'heart'], ['/profile', 'Profil', 'user']]
</script>
<template>
  <Transition name="splash">
    <section v-if="showSplash" class="splash-screen" aria-label="BarterUz yuklanmoqda">
      <div class="splash-glow splash-glow-one"></div>
      <div class="splash-glow splash-glow-two"></div>
      <div class="splash-content">
        <div class="splash-mark"><AppIcon name="recycle" :size="48" :stroke-width="1.8" /></div>
        <div class="splash-wordmark">Barter<span>Uz</span></div>
        <p class="splash-tagline">Sot yoki barter qil!</p>
        <div class="splash-loader"><span></span></div>
      </div>
      <span class="splash-caption">BUYUMINGIZGA YANGI IMKONIYAT</span>
    </section>
  </Transition>
  <header class="top">
    <RouterLink to="/" class="logo"><AppIcon name="recycle" :size="27" />Barter<b>Uz</b></RouterLink>
    <nav class="nav">
      <RouterLink v-for="[to, t, i] in links" :key="to" :to="to" class="tab">
        <span class="ic"><AppIcon :name="i" :size="20" /></span><span class="tx">{{ t }}</span>
        <em v-if="to === '/cart' && cartCount">{{ cartCount }}</em>
        <em v-if="to === '/favorites' && s.favs.length">{{ s.favs.length }}</em>
      </RouterLink>
    </nav>
    <a v-if="s.user?.is_staff" href="/admin/" class="btn ghost sm adm">Admin</a>
    <RouterLink v-if="!s.user" to="/login" class="btn sm enter">Kirish</RouterLink>
    <RouterLink v-else to="/profile" class="avatar" :title="s.user.name">{{ s.user.name[0].toUpperCase() }}</RouterLink>
  </header>
  <main><RouterView /></main>
</template>
