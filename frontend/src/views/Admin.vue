
<script setup>
import { ref } from 'vue'
import AppIcon from '../components/AppIcon.vue'

const active = ref('dashboard')

const menu = [
  { id: 'dashboard', name: 'Dashboard', icon: 'home' },
  { id: 'users', name: 'Foydalanuvchilar', icon: 'users' },
  { id: 'products', name: 'E’lonlar', icon: 'package' },
  { id: 'barters', name: 'Barterlar', icon: 'repeat' }
]

const stats = [
  { title: 'Foydalanuvchilar', value: '0', icon: 'users' },
  { title: 'E’lonlar', value: '0', icon: 'package' },
  { title: 'Barterlar', value: '0', icon: 'repeat' },
  { title: 'Kutilayotganlar', value: '0', icon: 'clock' }
]
</script>

<template>
  <div class="admin">
    <aside class="sidebar">
      <RouterLink to="/" class="brand">
        <AppIcon name="recycle" :size="27" />
        Barter<b>Uz</b>
      </RouterLink>

      <p class="menu-title">ADMIN MENU</p>

      <button
        v-for="item in menu"
        :key="item.id"
        class="menu-item"
        :class="{ active: active === item.id }"
        @click="active = item.id"
      >
        <AppIcon :name="item.icon" :size="19" />
        {{ item.name }}
      </button>

      <div class="sidebar-bottom">
        <RouterLink to="/" class="back">
          <AppIcon name="arrow-left" :size="18" />
          Saytga qaytish
        </RouterLink>
      </div>
    </aside>

    <main class="content">
      <header class="topbar">
        <div>
          <h1>{{ menu.find(x => x.id === active)?.name }}</h1>
          <p>BarterUz boshqaruv paneli</p>
        </div>
        <span class="admin-badge">ADMIN</span>
      </header>

      <section v-if="active === 'dashboard'">
        <div class="stats">
          <div v-for="stat in stats" :key="stat.title" class="stat-card">
            <div class="stat-icon">
              <AppIcon :name="stat.icon" :size="23" />
            </div>
            <p>{{ stat.title }}</p>
            <h2>{{ stat.value }}</h2>
          </div>
        </div>

        <div class="welcome">
          <h2>BarterUz Admin Panel</h2>
          <p>Saytingiz boshqaruv paneliga xush kelibsiz.</p>
        </div>
      </section>

      <section v-else class="empty">
        <AppIcon name="database" :size="42" />
        <h2>{{ menu.find(x => x.id === active)?.name }}</h2>
        <p>Bu bo‘limni backend API bilan ulash kerak.</p>
      </section>
    </main>
  </div>
</template>


<style scoped>
.admin {
  min-height: 100vh;
  display: flex;
  background: #0d0915;
  color: #f5edff;
  font-family: inherit;
}

.sidebar {
  width: 245px;
  flex-shrink: 0;
  padding: 25px 16px;
  background: #150d20;
  border-right: 1px solid #30203e;
  display: flex;
  flex-direction: column;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
  color: white;
  font-size: 24px;
  font-weight: 800;
  text-decoration: none;
  padding: 5px 10px 35px;
}

.brand b { color: #a855f7; }

.menu-title {
  color: #8e7a9e;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.5px;
  padding: 0 12px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 13px;
  margin: 4px 0;
  border: 0;
  border-radius: 11px;
  background: transparent;
  color: #c8b8d8;
  cursor: pointer;
  text-align: left;
}

.menu-item.active,
.menu-item:hover {
  background: #7135ad33;
  color: #c084fc;
}

.sidebar-bottom { margin-top: auto; }

.back {
  display: flex;
  gap: 10px;
  padding: 13px;
  color: #c8b8d8;
  text-decoration: none;
}

.content {
  flex: 1;
  min-width: 0;
  padding: 32px;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 30px;
}

.topbar h1 { margin: 0; font-size: 27px; }
.topbar p { color: #a998b9; }

.admin-badge {
  padding: 8px 15px;
  border: 1px solid #8546bb;
  border-radius: 20px;
  color: #c084fc;
  font-size: 12px;
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.stat-card,
.welcome,
.empty {
  padding: 22px;
  border: 1px solid #332341;
  border-radius: 17px;
  background: #171020;
  min-width: 0;
}

.stat-icon { color: #b66aff; }
.stat-card p { color: #a998b9; font-size: 13px; }
.stat-card h2 { font-size: 28px; margin: 8px 0 0; }

.welcome {
  margin-top: 22px;
  background: linear-gradient(120deg, #29123d, #171020);
}

.welcome p { color: #c6b3d7; }

.empty {
  min-height: 250px;
  display: grid;
  place-content: center;
  justify-items: center;
  color: #b66aff;
  text-align: center;
}

/* Planshet */
@media (max-width: 1000px) {
  .sidebar { width: 200px; }
  .content { padding: 22px; }
  .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

/* Telefon */
@media (max-width: 600px) {
  .admin { flex-direction: column; }

  .sidebar {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    border-right: 0;
    border-bottom: 1px solid #30203e;
  }

  .brand { padding: 5px 8px 12px; font-size: 21px; }

  .menu-title,
  .sidebar-bottom { display: none; }

  .sidebar {
    display: flex;
  }

  .sidebar::after {
    content: '';
    display: none;
  }

  .menu-item {
    width: auto;
    flex: 1;
    justify-content: center;
    padding: 10px 5px;
    font-size: 11px;
    gap: 5px;
  }

  .content { padding: 16px; }

  .topbar { margin-bottom: 20px; }
  .topbar h1 { font-size: 21px; }
  .topbar p { font-size: 12px; }

  .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }

  .stat-card { padding: 14px; }
  .stat-card h2 { font-size: 23px; }
  .stat-card p { font-size: 11px; }

  .welcome { padding: 17px; }
}

/* Juda kichik ekran */
@media (max-width: 360px) {
  .menu-item { font-size: 0; }
  .menu-item :deep(svg) { width: 21px; height: 21px; }
  .stats { grid-template-columns: 1fr; }
}
</style>
