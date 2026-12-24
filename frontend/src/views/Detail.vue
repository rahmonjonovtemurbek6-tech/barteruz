
<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, money, worldApi } from '../api'
import { s } from '../store'

const route = useRoute()
const router = useRouter()
const item = ref(null)
const conversation = ref(null)
const messages = ref([])
const message = ref('')
const error = ref('')
const loading = ref(false)

async function loadItem() {
  item.value = null
  error.value = ''
  conversation.value = null
  try {
    item.value = await api('/listings/' + route.params.id)
  } catch (e) {
    error.value = e.message
  }
}

async function openChat() {
  if (!s.user) {
    router.push({ path: '/login', query: { next: route.fullPath } })
    return
  }

  try {
    const sellerId = item.value.seller_id
    if (!sellerId || sellerId === s.user.id) {
      error.value = 'Sotuvchi bilan chat ochib bo‘lmadi.'
      return
    }
    conversation.value = await worldApi.conversations(sellerId)
    await loadMessages()
  } catch (e) {
    error.value = e.message
  }
}

async function loadMessages() {
  if (!conversation.value?.id) return
  const result = await worldApi.messages(conversation.value.id)
  messages.value = Array.isArray(result) ? result : result.results || []
}

async function sendMessage() {
  if (!message.value.trim() || loading.value) return
  loading.value = true
  try {
    await worldApi.messages(conversation.value.id, message.value.trim())
    message.value = ''
    await loadMessages()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

onMounted(loadItem)
watch(() => route.params.id, loadItem)
</script>

<template>
  <div class="detail-page">
    <RouterLink to="/" class="back-link">← Bosh sahifa</RouterLink>

    <p v-if="error" class="err">{{ error }}</p>
    <p v-if="!item && !error" class="empty">Yuklanmoqda...</p>

    <template v-if="item">
      <div class="detail-grid">
        <div class="product-photo">
          <img v-if="item.image" :src="item.image" :alt="item.title">
          <span v-else>{{ item.emoji || '📦' }}</span>
          <span class="product-badge" :class="item.type">
            {{ item.type === 'barter' ? 'Barter' : 'Sotiladi' }}
          </span>
        </div>

        <div class="panel product-details">
          <span class="category-label">{{ s.cats.find(c => c.id === item.category)?.name || item.category }}</span>
          <h1>{{ item.title }}</h1>
          <div class="detail-price">{{ money(item.price) }}</div>

          <div class="detail-meta">
            <span>📍 {{ item.city }}</span>
            <span>🕒 {{ item.hoursAgo || 0 }} soat oldin</span>
          </div>

          <div class="detail-divider"></div>

          <h3>Mahsulot haqida</h3>
          <p class="description">
            {{ item.description || 'Tavsif mavjud emas.' }}
          </p>

          <div class="seller-box">
            <div class="seller-avatar">
              {{ (item.seller_name || 'S')[0].toUpperCase() }}
            </div>
            <div>
              <b>{{ item.seller_name || 'Sotuvchi' }}</b>
              <p>BarterUz foydalanuvchisi</p>
            </div>
          </div>

          <button
            v-if="item.owner !== s.user?.id"
            class="btn block"
            @click="openChat"
          >
            ✉ Sotuvchiga yozish
          </button>
          <p v-else class="owner-note">Bu sizning e'loningiz.</p>
        </div>
      </div>

      <section v-if="conversation" class="panel chat-panel">
        <div class="between">
          <h2>💬 Sotuvchi bilan chat</h2>
          <span class="status">Online chat</span>
        </div>

        <div class="chat-messages">
          <div v-for="m in messages" :key="m.id"
            class="chat-message"
            :class="{ mine: m.sender_id === s.user?.id }">
            {{ m.body }}
          </div>
          <p v-if="!messages.length" class="empty">
            Birinchi xabarni yuboring!
          </p>
        </div>

        <form class="chat-send" @submit.prevent="sendMessage">
          <input v-model="message" class="in"
            placeholder="Xabar yozing..." maxlength="3000">
          <button class="btn" :disabled="loading || !message.trim()">
            Yuborish
          </button>
        </form>
      </section>
    </template>
  </div>
</template>

<style scoped>
.detail-page { padding: 8px 0 30px; }
.back-link { display:inline-block; color:var(--p2); margin-bottom:20px; }
.detail-grid { display:grid; grid-template-columns:1.1fr 1fr; gap:20px; align-items:start; }
.product-photo {
  position:relative; min-height:390px; border-radius:16px;
  border:1px solid var(--line); background:linear-gradient(145deg,#241052,#100824);
  display:grid; place-items:center; overflow:hidden; font-size:100px;
}
.product-photo img { width:100%; height:390px; object-fit:contain; }
.product-badge { position:absolute; top:15px; left:15px; padding:6px 12px; border-radius:8px; background:var(--p); font-size:12px; font-weight:700; }
.product-badge.barter { background:#2563eb; }
.product-details { padding:24px; }
.category-label { color:var(--p2); font-size:12px; text-transform:uppercase; }
.product-details h1 { font-size:clamp(23px,3vw,32px); margin:12px 0; }
.detail-price { font-size:26px; font-weight:800; color:var(--p2); }
.detail-meta { display:flex; flex-wrap:wrap; gap:15px; margin:16px 0; color:var(--mut); font-size:13px; }
.detail-divider { height:1px; background:var(--line); margin:18px 0; }
.description { color:#d4c8ed; margin-top:8px; white-space:pre-wrap; }
.seller-box { display:flex; align-items:center; gap:12px; margin-top:25px; padding:14px; background:#0f0822; border:1px solid var(--line); border-radius:12px; }
.seller-avatar { width:45px; height:45px; border-radius:50%; background:linear-gradient(135deg,var(--p),var(--p2)); display:grid; place-items:center; font-size:20px; font-weight:700; }
.seller-box p { color:var(--mut); font-size:12px; }
.owner-note { color:var(--mut); margin-top:15px; }
.chat-panel { margin-top:22px; }
.chat-panel h2 { font-size:19px; }
.chat-messages { min-height:180px; max-height:350px; overflow-y:auto; margin:18px 0; padding:15px; background:#0b0618; border:1px solid var(--line); border-radius:12px; }
.chat-message { width:fit-content; max-width:80%; padding:10px 14px; margin:8px 0; background:#24144d; border-radius:12px; overflow-wrap:anywhere; }
.chat-message.mine { margin-left:auto; background:linear-gradient(90deg,var(--p),#7c3aed); }
.chat-send { display:flex; gap:10px; }
.chat-send .in { margin:0; flex:1; min-width:0; }
@media(max-width:760px) {
  .detail-grid { grid-template-columns:1fr; gap:14px; }
  .product-photo { min-height:260px; }
  .product-photo img { height:260px; }
  .product-details { padding:17px; }
  .chat-send { flex-wrap:wrap; }
  .chat-send .btn { width:100%; }
}
</style>
