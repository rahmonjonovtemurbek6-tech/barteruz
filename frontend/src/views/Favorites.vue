<script setup>import { s } from '../store'; import ListingCard from '../components/ListingCard.vue'</script>
<template>
  <h2 class="title">♥ Sevimlilar</h2>
  <p v-if="!s.favs.length" class="empty">Hali sevimlilar yo'q.</p>
  <div class="grid"><ListingCard v-for="i in s.favs" :key="i.id" :item="i" /></div>
</template>
