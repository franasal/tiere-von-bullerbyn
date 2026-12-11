// vite.config.js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// GitHub Pages serves the app under /tiere-von-bullerbyn/. The live version on veganbullerbyn.de lies in
// /tiere-erkennungsapp/ (shown in an iframe on /tiere-erkennen/): build that one with `npm run build:wp`.
export default defineConfig({
  base: process.env.BASE_PATH || '/tiere-von-bullerbyn/',
  plugins: [vue()]
})
