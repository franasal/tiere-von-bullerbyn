<!-- src/components/ResultCard.vue -->
<template>
  <article class="result-card sheet" ref="card">
    <div class="confetti-container" v-if="showConfetti" aria-hidden="true">
      <span v-for="n in 22" :key="n" class="confetti-piece" :style="confettiStyle(n)" />
    </div>

    <!-- photo + name -->
    <div class="sheet-hero">
      <div class="sheet-photo">
        <span class="sheet-tape" aria-hidden="true"></span>
        <ExpandableImage
          :src="imageUrl"
          :alt="`Bild von ${name}`"
          img-class="sheet-photo__img"
          button-class="sheet-photo__btn"
        />
      </div>
      <h2 class="sheet-name">{{ name }}</h2>
    </div>

    <!-- Erscheinung + Geschichte -->
    <div v-if="appearance || story" class="sheet-texts">
      <section v-if="appearance" class="sheet-text">
        <span class="k">Erscheinung</span>
        <p>{{ appearance }}</p>
      </section>
      <section v-if="story" class="sheet-text">
        <span class="k">Geschichte</span>
        <p>{{ story }}</p>
      </section>
    </div>

    <div v-if="characteristics && Object.keys(characteristics).length" class="sheet-section">
      <AnimalCharacteristics
        :characteristics="characteristics"
        :besonderheiten="besonderheiten"
      />
    </div>

    <div v-if="backgroundFacts && Object.keys(backgroundFacts).length" class="sheet-section">
      <AnimalBackgroundFacts :facts="backgroundFacts" />
    </div>

    <!-- "So erkennst du mich" -->
    <section v-if="uniqueTraits && uniqueTraits.length" class="sheet-section sheet-recog">
      <h3 class="sec-title">So erkennst du mich</h3>
      <div class="sheet-traits">
        <div v-for="t in uniqueTraits" :key="t.key" class="sheet-trait">
          <span class="sheet-trait__icon" aria-hidden="true">{{ t.icon }}</span>
          <div class="sheet-trait__body">
            <span class="sheet-trait__label">{{ t.label }}</span>
            <span class="sheet-trait__value">{{ t.value }}</span>
          </div>
          <TraitInfoButton
            v-if="t.key === 'sex'"
            class="trait-info-inline"
            :image-src="MALE_PIG_GUIDE_IMAGE"
            :image-alt="MALE_PIG_GUIDE_`Bild von ${name}`"
            :caption="MALE_PIG_GUIDE_CAPTION"
            credit="Bild adaptiert von Jo-Anne McArthur / We Animals."
            label="Hilfe zum Geschlecht anzeigen"
          />
        </div>
      </div>
    </section>

    <div class="sheet-section">
      <AnimalNoteCarousel :animal-name="name" />
    </div>

    <div class="sheet-section">
      <VisitorNotes :animal-name="name" />
    </div>
  </article>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import ExpandableImage from './ExpandableImage.vue';
import AnimalCharacteristics from './AnimalCharacteristics.vue';
import AnimalBackgroundFacts from './AnimalBackgroundFacts.vue';
import AnimalNoteCarousel from './AnimalNoteCarousel.vue';
import TraitInfoButton from './TraitInfoButton.vue';
import VisitorNotes from './VisitorNotes.vue';
import {
  MALE_PIG_GUIDE_ALT,
  MALE_PIG_GUIDE_CAPTION,
  MALE_PIG_GUIDE_IMAGE
} from '../data/pigSexGuide.js';

defineProps({
  name: { type: String, required: true },
  imageUrl: { type: String, required: true },
  appearance: { type: String, default: '' },
  story: { type: String, default: '' },
  uniqueTraits: { type: Array, default: () => [] },
  similarAnimals: { type: Array, default: () => [] },
  characteristics: { type: Object, default: () => ({}) },
  backgroundFacts: { type: Object, default: () => ({}) },
  besonderheiten: { type: String, default: '' }
});

defineEmits(['showProfile']);

const card = ref(null);
const showConfetti = ref(false);

// paper scraps in the website's colours instead of rainbow confetti
const SCRAPS = ['#000', '#f7e8d1', '#54595f', '#fff', '#7a7a7a'];

function confettiStyle(n) {
  const left = 6 + (n * 17) % 88;
  const delay = (n * 0.05).toFixed(2);
  const width = 7 + (n % 4) * 3;
  const height = 5 + (n % 3) * 4;
  const drift = -40 + (n * 13) % 80;
  return {
    '--drift': drift + 'px',
    background: SCRAPS[n % SCRAPS.length],
    left: left + '%',
    width: width + 'px',
    height: height + 'px',
    animationDelay: delay + 's'
  };
}

onMounted(() => {
  showConfetti.value = true;
  setTimeout(() => { showConfetti.value = false; }, 1800);
  card.value?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});
</script>

<style scoped>
.result-card {
  position: relative;
  margin-bottom: 8px;
  animation: resultReveal .55s cubic-bezier(.2, 1.3, .4, 1) both;
}
@keyframes resultReveal {
  from { opacity: 0; transform: translateY(24px) rotate(-2deg) scale(.96); }
  to { opacity: 1; transform: none; }
}

.confetti-container {
  position: absolute;
  inset: 0 0 auto 0;
  height: 520px;
  pointer-events: none;
  overflow: hidden;
  z-index: 5;
}
.confetti-piece {
  position: absolute;
  top: -12px;
  outline: 1px solid rgba(0, 0, 0, .55);
  opacity: 0;
  animation: confettiFall 1.6s cubic-bezier(.2, .6, .4, 1) forwards;
}
@keyframes confettiFall {
  0% { opacity: 1; transform: translateY(0) rotate(0deg); }
  100% { opacity: 0; transform: translateY(420px) translateX(var(--drift, 0px)) rotate(540deg); }
}
</style>
