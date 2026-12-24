
<script setup>
import AppIcon from '../components/AppIcon.vue'
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api'
import { s } from '../store'
import ListingCard from '../components/ListingCard.vue'

const route = useRoute()
const items = ref([])
const q = ref('')

let seq = 0
const fetchAll = async () => {
  const n = ++seq
  const result = await api('/listings?' + new URLSearchParams({
    q: q.value,
    category: route.query.cat || ''
  }))
  if (n === seq) items.value = result
}

watch(() => route.query.cat, fetchAll, { immediate: true })
</script>

<template>
  <div class="home-page">

    <section class="hero">
      <div class="hero-content">
        <h1>Keraksiz narsangni <span>sot yoki</span> barter qil!</h1>

        <p>
          Endi ishlatilmayotgan buyumlaringizni boshqa foydalanuvchilarga
          sotish yoki almashtirish juda oson!
        </p>

        <div class="hero-buttons">
          <RouterLink to="/new" class="btn">+ E'lon joylash</RouterLink>
          <RouterLink to="/contact" class="btn ghost">
            Qanday ishlaydi?
          </RouterLink>
        </div>
      </div>

      <img class="orb" src="/img/hero.png" alt="BarterUz" />
    </section>

    <h2 class="h">
      Kategoriyalar
      <RouterLink to="/categories">Barchasi</RouterLink>
    </h2>

    <div class="cats">
      <RouterLink
        v-for="c in s.cats.slice(0, 6)"
        :key="c.id"
        :to="{ path: '/', query: { cat: c.id } }"
        class="cat"
      >
        <i>
          <AppIcon :name="c.icon" :size="26" />
        </i>
        {{ c.name }}
      </RouterLink>
    </div>

    <h2 class="h">
      Mashhur e'lonlar
      <a
        v-if="$route.query.cat"
        @click.prevent="$router.push('/')"
        href="#"
      >
        Filtrni tozalash
      </a>
    </h2>

    <input
      class="in search"
      v-model="q"
      @input="fetchAll"
      placeholder="Qidirish..."
    />

    <div class="grid">
      <ListingCard
        v-for="i in items"
        :key="i.id"
        :item="i"
      />
    </div>

    <p v-if="!items.length" class="empty">
      Hech narsa topilmadi.
    </p>

  </div>
</template>

<style scoped>
.home-page {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  box-sizing: border-box;
  min-width: 0;
}

/* HERO BANNER */
.hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  min-height: 220px;
  padding: 30px;
  overflow: hidden;
  box-sizing: border-box;
  border: 1px solid #513078;
  border-radius: 18px;
  background: linear-gradient(120deg, #1d1030, #0e0918);
}

.hero-content {
  position: relative;
  z-index: 2;
  flex: 1;
  min-width: 0;
}

.hero h1 {
  max-width: 600px;
  margin: 0 0 12px;
  font-size: clamp(25px, 3.5vw, 42px);
  line-height: 1.15;
  color: white;
}

.hero h1 span {
  color: #bd79ff;
}

.hero p {
  max-width: 470px;
  color: #c6b5d8;
  font-size: 14px;
  line-height: 1.6;
}

.hero-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}

.orb {
  width: 42%;
  max-width: 440px;
  max-height: 220px;
  object-fit: contain;
}

/* HEADINGS */
.h {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin: 25px 0 12px;
  font-size: 19px;
  color: white;
}

.h a {
  color: #bd79ff;
  font-size: 12px;
  text-decoration: none;
  white-space: nowrap;
}

/* CATEGORIES */
.cats {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 10px;
}

.cat {
  min-width: 0;
  min-height: 75px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 8px;
  padding: 10px 5px;
  box-sizing: border-box;
  border: 1px solid #493064;
  border-radius: 11px;
  background: #171020;
  color: white;
  text-align: center;
  font-size: 12px;
  text-decoration: none;
  transition: .2s;
}

.cat:hover {
  border-color: #a855f7;
  background: #29163d;
}

.cat i {
  color: #b66aff;
}

/* SEARCH */
.search {
  width: 100%;
  box-sizing: border-box;
  margin-bottom: 12px;
  background: #130c1d;
  color: white;
  border: 1px solid #493064;
  border-radius: 9px;
  padding: 12px;
  outline: none;
}

.search:focus {
  border-color: #a855f7;
}

/* PRODUCTS */
.grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
  align-items: stretch;
  min-width: 0;
}

.grid > * {
  min-width: 0;
  max-width: 100%;
}

.empty {
  text-align: center;
  color: #b99bce;
  padding: 30px 10px;
}

/* TABLET */
@media (max-width: 950px) {
  .grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .cats {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .hero {
    min-height: 190px;
  }
}

/* SMALL TABLET */
@media (max-width: 650px) {
  .home-page {
    padding: 13px;
  }

  .hero {
    padding: 20px;
    min-height: 180px;
    gap: 8px;
  }

  .orb {
    width: 38%;
  }

  .hero h1 {
    font-size: 25px;
  }

  .hero p {
    font-size: 12px;
  }

  .grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 9px;
  }

  .cats {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

/* PHONE */
@media (max-width: 480px) {
  .home-page {
    padding: 10px;
  }

  .hero {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    padding: 18px;
    min-height: auto;
  }

  .hero h1 {
    font-size: 26px;
  }

  .hero p {
    font-size: 12px;
  }

  .orb {
    width: 100%;
    max-width: 270px;
    max-height: 145px;
    align-self: center;
  }

  .hero-buttons {
    gap: 7px;
  }

  .hero-buttons .btn {
    padding: 10px 12px;
    font-size: 12px;
  }

  .h {
    font-size: 16px;
    margin-top: 20px;
  }

  .cats {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 7px;
  }

  .cat {
    min-height: 70px;
    font-size: 10px;
  }

  .cat i :deep(svg) {
    width: 21px;
    height: 21px;
  }

  .grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 9px;
  }

  .search {
    padding: 11px;
  }
}

/* VERY SMALL PHONE */
@media (max-width: 340px) {
  .hero h1 {
    font-size: 22px;
  }

  .hero-buttons {
    flex-direction: column;
    align-items: stretch;
  }

  .cats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
