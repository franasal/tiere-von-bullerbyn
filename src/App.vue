<script setup>
import AnimalIdentifier from './components/AnimalIdentifier.vue'

// Light only, like the website. Older visits may have left the dark theme switched on.
try {
  localStorage.removeItem('pig-id-theme')
} catch {
  // ignore storage errors
}
</script>

<template>
  <AnimalIdentifier />
</template>
