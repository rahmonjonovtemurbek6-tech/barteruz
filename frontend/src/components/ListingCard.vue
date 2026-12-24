<script setup>
import { money } from '../api'
import { isFav, toggleFav, addCart } from '../store'
defineProps({ item: Object })
</script>
<template>
  <article class="card">
    <div class="thumb">
      <span class="badge" :class="item.type">{{ item.type === 'barter' ? 'Barter' : 'Sotiladi' }}</span>
      <button class="heart" :class="{ on: isFav(item.id) }" @click="toggleFav(item.id)" aria-label="Sevimli">♥</button>
      <img v-if="item.image" :src="item.image" :alt="item.title" loading="lazy" /><span v-else class="emoji">{{
        item.emoji }}</span>
    </div>
    <div class="info">
      <h3>{{ item.title }}</h3>
      <p class="price">{{ money(item.price) }}</p>
      <RouterLink :to="`/listing/${item.id}`" class="details-link">
        Batafsil →
      </RouterLink>
      <p class="meta"><span>📍 {{ item.city }}</span><span>{{ item.hoursAgo ? item.hoursAgo + ' soat oldin' : 'hozir'
          }}</span></p>
      <button class="btn sm" @click="addCart(item.id)">Savatchaga</button>
    </div>
  </article>
</template>
