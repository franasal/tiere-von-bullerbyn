<!-- src/components/AnimalProfile.vue -->
<template>
  <article class="profile sheet" ref="profileEl">
    <!-- photo + name -->
    <div class="sheet-hero">
      <div class="sheet-photo">
        <span class="sheet-tape" aria-hidden="true"></span>
        <ExpandableImage
          :src="imageUrl"
          :alt="name"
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
            :image-alt="MALE_PIG_GUIDE_name"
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

    <button class="btn ghost block back-button" @click="$emit('back')">← Zurück zur Galerie</button>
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

defineEmits(['back', 'showProfile']);

const profileEl = ref(null);

onMounted(() => {
  profileEl.value?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});
</script>

<style scoped>
.profile {
  width: min(100%, 680px);
  margin: 0 auto;
  padding: 30px clamp(18px, 4vw, 32px) 0;
  animation: fadeIn .3s ease;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
.back-button { margin-top: 30px; }
</style>
