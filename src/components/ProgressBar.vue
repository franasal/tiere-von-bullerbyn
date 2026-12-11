<!-- src/components/ProgressBar.vue -->
<template>
  <div class="progress-wrap" role="progressbar"
    :aria-valuenow="Math.round(percent*100)" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-track">
      <div class="progress-fill" :style="{ width: (percent*100).toFixed(1) + '%' }">
        <span
          class="progress-animal"
          :class="{ 'progress-animal--mirrored': shouldMirror }"
          v-if="percent > 0"
        >
          {{ speciesEmoji }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  answered: { type: Number, required: true },
  total: { type: Number, required: true },
  percent: { type: Number, required: true },
  species: { type: String, default: '' }
});

const speciesEmojiMap = {
  pigs: '🐷',
  cow: '🐮',
  goat: '🐐',
  sheep: '🐑',
  equine: '🫏',
  dog: '🐾'
};

const speciesEmoji = computed(() => speciesEmojiMap[props.species] || '🐾');
const shouldMirror = computed(() =>
  props.species === 'goat' || props.species === 'sheep' || props.species === 'equine'
);
</script>

<style scoped>
.progress-wrap {
  padding-top: 14px;
}
.progress-track {
  position: relative;
  width: 100%;
  height: 16px;
  border: var(--b2);
  background:
    repeating-linear-gradient(90deg, transparent 0 18px, rgba(0, 0, 0, .08) 18px 20px),
    var(--white);
}
.progress-fill {
  position: relative;
  height: 100%;
  min-width: 0;
  background:
    repeating-linear-gradient(-45deg, var(--black) 0 6px, var(--dark) 6px 12px);
  transition: width .45s var(--ease);
}
.progress-animal {
  position: absolute;
  right: -12px;
  top: 0;
  transform: translateY(-62%);
  font-size: 26px;
  line-height: 1;
}
.progress-animal--mirrored {
  transform: translateY(-62%) scaleX(-1);
}
</style>
