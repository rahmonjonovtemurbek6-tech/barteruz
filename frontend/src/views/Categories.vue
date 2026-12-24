<script setup>
import AppIcon from '../components/AppIcon.vue'
import { s } from '../store'
</script>
<template>
  <h2 class="title">▦ Kategoriyalar</h2>
  <div class="cats big"><RouterLink v-for="c in s.cats" :key="c.id" :to="{ path: '/', query: { cat: c.id } }" class="cat"><i><AppIcon :name="c.icon" :size="26" /></i>{{ c.name }}</RouterLink></div>
</template>
