<template>
  <section v-if="entries.length" class="background-facts">
    <h3 class="sec-title background-facts__title">Hintergrund</h3>
    <div class="background-facts__grid">
      <article
        v-for="entry in entries"
        :key="entry.key"
        class="background-facts__item"
      >
        <span class="background-facts__icon" aria-hidden="true">{{ entry.icon }}</span>
        <div class="background-facts__body">
          <span class="background-facts__label">{{ entry.label }}</span>
          <span class="background-facts__value">{{ entry.value }}</span>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  facts: { type: Object, default: () => ({}) }
});

const FACT_DEFINITIONS = [
  { key: 'ankunftsalter', label: 'Ankunftsalter', icon: '📅' },
  { key: 'art', label: 'Art', icon: '🐾' },
  { key: 'herkunft', label: 'Herkunft', icon: '🏚️' },
  { key: 'retterin', label: 'Retterin', icon: '💚' },
  { key: 'retter', label: 'Retter', icon: '💚' }
];

const entries = computed(() => FACT_DEFINITIONS
  .map((definition) => ({
    ...definition,
    value: String(props.facts?.[definition.key] || '').trim()
  }))
  .filter((entry) => entry.value));
</script>

<style scoped>
.background-facts { width: 100%; }
/* tiles separated by black lines, like the values grid on the website */
.background-facts__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 3px;
  background: var(--black);
  border: var(--b);
  box-shadow: 8px 8px 0 var(--cream);
}
.background-facts__item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 14px 14px 16px;
  background: var(--white);
}
.background-facts__icon { font-size: 20px; line-height: 1.1; flex-shrink: 0; }
.background-facts__body { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.background-facts__label {
  font: 600 11px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--gray);
}
.background-facts__value { font: 500 17px/1.3 var(--txt); color: var(--black); overflow-wrap: anywhere; }
</style>
