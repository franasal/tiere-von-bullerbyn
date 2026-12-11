<!-- src/components/ComparisonView.vue -->
<template>
  <div class="comparison">
    <h2 class="comparison-title">Wer von diesen ist es?</h2>
    <p class="comparison-hint">Vergleiche die Unterschiede und wähle das passende Tier.</p>

    <div class="comparison-cards">
      <div
        v-for="c in candidates"
        :key="c.name"
        class="compare-card"
      >
        <img :src="c.imageUrl" :alt="c.name" class="compare-img" />
        <strong class="compare-name">{{ c.name }}</strong>
        <ul class="compare-traits">
          <li v-for="t in differentiatingTraits" :key="t.key" class="compare-trait">
            <span class="ct-icon" aria-hidden="true">{{ t.icon }}</span>
            <span class="ct-body">
              <span class="ct-label">{{ t.label }}</span>
              <span class="ct-value">{{ t.values[c.name] }}</span>
            </span>
          </li>
        </ul>
        <button class="btn select-button" @click="$emit('select', c.name)">
          Das ist es!
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  candidates: { type: Array, required: true },
  differentiatingTraits: { type: Array, required: true }
});

defineEmits(['select']);
</script>

<style scoped>
.comparison { animation: fadeIn .3s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.comparison-title { font-size: clamp(34px, 6.4vw, 52px); margin: 0 0 8px; }
.comparison-hint { font-size: 17px; margin: 0 0 24px; }
.comparison-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 24px 18px;
}
.compare-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 8px 8px 14px;
  background: var(--white);
  border: var(--b);
  box-shadow: 6px 6px 0 var(--black);
}
.compare-card:nth-child(odd) { transform: rotate(-.8deg); }
.compare-card:nth-child(even) { transform: rotate(.8deg); }
.compare-img {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border: var(--b2);
  background: var(--cream);
}
.compare-name { font: 400 30px/1 var(--disp); color: var(--black); padding: 0 4px; }
.compare-traits { list-style: none; margin: 0; padding: 0 4px; display: grid; gap: 8px; flex: 1 1 auto; }
.compare-trait {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding-top: 8px;
  border-top: 2px solid var(--black);
}
.ct-icon { font-size: 18px; line-height: 1.2; flex-shrink: 0; }
.ct-body { display: flex; flex-direction: column; min-width: 0; line-height: 1.25; }
.ct-label {
  font: 600 10.5px/1.25 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--gray);
}
.ct-value { font: 500 16px/1.25 var(--txt); color: var(--black); overflow-wrap: anywhere; }
.select-button { margin: 4px 4px 0; }
</style>
