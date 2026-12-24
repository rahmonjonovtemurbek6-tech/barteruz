import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
export default defineConfig({ plugins: [vue()], server: { proxy: Object.fromEntries(['/api', '/admin', '/static', '/media'].map(k => [k, 'http://localhost:8000'])) } })
