<template>
  <div class="characteristics">
    <h3 class="sec-title">Steckbrief</h3>
    <div class="char-rows">
      <div class="char-row" v-for="char in charList" :key="char.key">
        <span class="char-icon" aria-hidden="true">{{ char.icon }}</span>
        <span class="char-label">{{ char.label }}</span>
        <div class="char-bar-track">
          <div
            class="char-bar-fill"
            :style="{ width: (char.value / CHARACTERISTIC_SCALE_MAX * 100) + '%' }"
          />
          <span
            v-for="step in CHARACTERISTIC_SCALE_MAX - 1"
            :key="`${char.key}-limit-${step}`"
            class="char-bar-limit"
            :style="{ left: (step / CHARACTERISTIC_SCALE_MAX * 100) + '%' }"
          />
        </div>
      </div>
    </div>
    <div v-if="besonderheiten" class="besonderheiten">
      <span class="besonderheiten-label">Besonderheit</span>
      <span class="besonderheiten-text">{{ besonderheiten }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import {
  CHARACTERISTIC_DEFINITIONS,
  CHARACTERISTIC_SCALE_MAX
} from '../data/animalCharacteristics.js';

const props = defineProps({
  characteristics: { type: Object, default: () => ({}) },
  besonderheiten: { type: String, default: '' }
});

const charList = computed(() =>
  CHARACTERISTIC_DEFINITIONS.map((definition) => ({
    ...definition,
    value: props.characteristics?.[definition.key] || 0
  }))
);
</script>

<style scoped>
.characteristics { width: 100%; }
.char-rows { display: grid; gap: 12px; }
.char-row {
  display: grid;
  grid-template-columns: 26px minmax(0, 11rem) minmax(0, 1fr);
  align-items: center;
  gap: 10px;
}
.char-icon { font-size: 20px; line-height: 1; text-align: center; }
.char-label {
  font: 600 12.5px/1.25 var(--txt);
  text-transform: uppercase;
  letter-spacing: .07em;
  color: var(--black);
}
/* five boxes, filled in black */
.char-bar-track {
  position: relative;
  height: 18px;
  border: var(--b2);
  background: var(--white);
  overflow: hidden;
}
.char-bar-fill {
  position: absolute;
  inset: 0 auto 0 0;
  background: repeating-linear-gradient(-45deg, var(--black) 0 5px, var(--dark) 5px 10px);
  transition: width .6s var(--ease);
}
.char-bar-limit {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: var(--black);
  transform: translateX(-50%);
}
.besonderheiten {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 8px 10px;
  margin-top: 18px;
  padding: 12px 14px;
  border: 2px dashed var(--black);
  background: var(--cream3);
}
.besonderheiten-label {
  font: 600 12px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--black);
}
.besonderheiten-text { font-size: 17px; line-height: 1.45; color: var(--dark); }

@media (max-width: 460px) {
  .char-row { grid-template-columns: 24px minmax(0, 1fr); gap: 4px 10px; }
  .char-bar-track { grid-column: 2 / 3; }
}
</style>
