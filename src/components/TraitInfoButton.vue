<template>
  <div class="trait-info">
    <button
      type="button"
      class="trait-info-button"
      :aria-label="buttonLabel"
      @click.stop="open = true"
    >
      i
    </button>

    <div v-if="open" class="overlay trait-info-overlay" @click.self="open = false">
      <div class="dialog trait-info-dialog" role="dialog" aria-modal="true">
        <button
          type="button"
          class="x-btn trait-info-close"
          aria-label="Schließen"
          @click="open = false"
        >
          ×
        </button>
        <div class="trait-info-image-wrap">
          <img :src="imageSrc" :alt="imageAlt" class="trait-info-image" />
          <div v-if="credit" class="trait-info-credit-overlay">© {{ credit }}</div>
        </div>
        <p v-if="caption" class="trait-info-caption">{{ caption }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';

const props = defineProps({
  imageSrc: { type: String, required: true },
  imageAlt: { type: String, default: '' },
  caption: { type: String, default: '' },
  credit: { type: String, default: '' },
  label: { type: String, default: 'Info anzeigen' }
});

const open = ref(false);
const buttonLabel = computed(() => props.label || 'Info anzeigen');
</script>

<style scoped>
.trait-info { display: inline-flex; }
.trait-info-button {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  padding: 0;
  border: var(--b2);
  border-radius: 50%;
  background: var(--cream);
  color: var(--black);
  font: 600 italic 16px/1 Georgia, serif;
  box-shadow: 2px 2px 0 var(--black);
}
.trait-info-button:hover { background: var(--black); color: var(--cream); }
.trait-info-dialog { width: min(520px, 100%); padding: 12px 12px 16px; }
.trait-info-image-wrap { position: relative; }
.trait-info-image {
  display: block;
  width: 100%;
  max-height: calc(var(--vp-h) - 180px);
  object-fit: contain;
  border: var(--b2);
  background: var(--white);
}
.trait-info-credit-overlay {
  position: absolute;
  right: 8px;
  bottom: 8px;
  max-width: 12rem;
  padding: 3px 6px;
  background: var(--black);
  color: var(--cream);
  font-size: 11px;
  line-height: 1.3;
  text-align: right;
}
.trait-info-caption { margin: 12px 4px 0; font-size: 16px; line-height: 1.45; color: var(--dark); }
</style>
