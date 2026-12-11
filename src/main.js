import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import { startEmbed } from './lib/embed.js'

startEmbed()
createApp(App).mount('#app')
