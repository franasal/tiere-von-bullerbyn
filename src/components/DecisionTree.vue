<!-- src/components/DecisionTree.vue -->
<template>
  <div>

    <div v-if="currentNode && currentNode.result">
      <slot name="result" :name="currentNode.result"></slot>
    </div>

    <Transition name="question-fade" mode="out-in" v-else>
      <div v-if="currentNode" :key="currentNode.key || currentNode.question">
        <div
          v-if="currentNode.questionImage && currentNode.key === 'sex'"
          class="question-box"
        >
          <span class="k">Frage {{ answeredCount + 1 }}</span>
          <p v-if="currentNode.categoryHint" class="category-hint">{{ currentNode.categoryHint }}</p>
          <p class="question">{{ currentNode.question }}</p>
          <div class="question-visual question-visual--stacked">
            <p v-if="currentNode.questionImageLabel" class="question-visual-label">
              {{ currentNode.questionImageLabel }}
            </p>
            <div class="question-visual-media">
              <img
                :src="currentNode.questionImage"
                :alt="currentNode.questionImageAlt || currentNode.question"
                class="question-visual-image"
                role="button"
                tabindex="0"
                @click="openImagePreview(currentNode.questionImage)"
                @keydown.enter.prevent="openImagePreview(currentNode.questionImage)"
                @keydown.space.prevent="openImagePreview(currentNode.questionImage)"
              />
              <div
                v-if="currentNode.questionImageCredit"
                class="question-visual-credit-overlay"
              >
                © {{ currentNode.questionImageCredit }}
              </div>
            </div>
            <p v-if="currentNode.questionImageCaption" class="question-visual-caption">
              {{ currentNode.questionImageCaption }}
            </p>
          </div>
          <p v-if="currentNode.helpText" class="help-text">{{ currentNode.helpText }}</p>
        </div>
        <div
          v-else
          class="question-box"
          :class="{ 'question-box--with-visual': currentNode.questionImage }"
        >
          <div class="question-copy">
            <span class="k">Frage {{ answeredCount + 1 }}</span>
            <p v-if="currentNode.categoryHint" class="category-hint">{{ currentNode.categoryHint }}</p>
            <p class="question">{{ currentNode.question }}</p>
            <p v-if="currentNode.helpText" class="help-text">{{ currentNode.helpText }}</p>
          </div>
          <div
            v-if="currentNode.questionImage"
            class="question-visual"
          >
            <p v-if="currentNode.questionImageLabel" class="question-visual-label">
              {{ currentNode.questionImageLabel }}
            </p>
            <img
              :src="currentNode.questionImage"
              :alt="currentNode.questionImageAlt || currentNode.question"
              class="question-visual-image"
              role="button"
              tabindex="0"
              @click="openImagePreview(currentNode.questionImage)"
              @keydown.enter.prevent="openImagePreview(currentNode.questionImage)"
              @keydown.space.prevent="openImagePreview(currentNode.questionImage)"
            />
            <p v-if="currentNode.questionImageCaption" class="question-visual-caption">
              {{ currentNode.questionImageCaption }}
            </p>
          </div>
        </div>
        <div v-if="currentNode.key === 'fallbackResult' && currentNode.optionCards" class="option-card-grid">
          <button
            v-for="(branch, option) in currentNode.options"
            :key="option"
            type="button"
            class="option-card"
            @click="$emit('advance', option, branch)"
          >
            <img
              :src="currentNode.optionCards[option]?.imageUrl"
              :alt="currentNode.optionCards[option]?.title || formatLabel(option)"
              class="option-card-image"
            />
            <span class="option-card-title">{{ currentNode.optionCards[option]?.title || formatLabel(option) }}</span>
          </button>
        </div>
        <div v-else class="options">
          <template v-for="(branch, option) in currentNode.options" :key="option">
            <button
              v-if="option !== unknownOption"
              class="option-button"
              @click="$emit('advance', option, branch)"
            >
              {{ formatLabel(option) }}
            </button>
          </template>
          <button
            v-if="unknownOption in (currentNode.options || {})"
            class="skip-button"
            @click="$emit('advance', unknownOption, currentNode.options[unknownOption])"
          >
            {{ formatLabel(unknownOption) }}
          </button>
        </div>
      </div>
    </Transition>

    <div
      v-if="previewImage"
      class="overlay cue-preview-overlay"
      @click.self="closeImagePreview"
    >
      <div class="dialog cue-preview-dialog" role="dialog" aria-modal="true">
        <button
          type="button"
          class="x-btn cue-preview-close"
          aria-label="Bild schließen"
          @click="closeImagePreview"
        >
          &times;
        </button>
        <img
          :src="previewImage"
          :alt="currentNode?.questionImageAlt || currentNode?.question || 'Hinweisfoto'"
          class="cue-preview-image"
        />
      </div>
    </div>

    <ProgressBar
      v-if="totalSteps > 0"
      :answered="answeredCount"
      :total="totalSteps"
      :percent="progress"
      :species="species"
      class="tree-progress"
    />

    <div v-if="showNav" class="navigation-buttons">
      <template v-if="path.length > 0">
        <button class="btn ghost sm back-button" @click="$emit('back')">← Zurück</button>
        <button class="btn light sm reset-button" @click="$emit('reset')">Startseite</button>
      </template>
      <template v-else>
        <button class="btn light sm reset-button full-width" @click="$emit('reset')">Startseite</button>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import ProgressBar from './ProgressBar.vue';
import { UNKNOWN_OPTION } from '../data/pigIdentifier.js';

const unknownOption = UNKNOWN_OPTION;
const previewImage = ref('');

const props = defineProps({
  currentNode: { type: Object, default: null },
  path: { type: Array, required: true },
  species: { type: String, default: '' },
  showNav: { type: Boolean, default: true }
});

function remainingToLeaf(node) {
  if (!node || node.result) return 0;
  let minDepth = Infinity;
  for (const k of Object.keys(node.options || {})) {
    const child = node.options[k];
    minDepth = Math.min(minDepth, 1 + remainingToLeaf(child));
  }
  return Number.isFinite(minDepth) ? minDepth : 1;
}

const answeredCount = computed(() => props.path.length);
const totalSteps = computed(() => {
  if (props.currentNode?.estimatedRemaining) {
    return Math.max(1, answeredCount.value + props.currentNode.estimatedRemaining);
  }
  const rem = remainingToLeaf(props.currentNode);
  return Math.max(1, answeredCount.value + rem);
});
const progress = computed(() => answeredCount.value / totalSteps.value);

function formatLabel(option) {
  if (props.currentNode?.optionLabels?.[option]) {
    return props.currentNode.optionLabels[option];
  }

  const map = {
    '': 'Keine', left: 'Links', right: 'Rechts',
    'hängend': 'Hängend', normal: 'Normal', 'ohne_spitzen': 'Ohne Spitzen',
    short: 'Kurz', long_with_hair: 'Lang mit Haaren', long_without_hair: 'Lang',
    flecken_gesicht: 'Flecken im Gesicht', flecken_genau_abgegrenzt: 'Flecken abgegrenzt',
    grau_rücken: 'Grau am Rücken', komplett_gefleckt: 'Komplett gefleckt', rosa: 'Rosa',
    halb_schwarz_rosa_klein: 'Halb schwarz, halb rosa', schwarz_weiss_borsten_groß: 'Schwarz/weiße Borsten (groß)',
    stoßzähne_buckel_helle_borsten: 'Stoßzähne + Buckel + helle Borsten',
    nur_schwarz_borsten_im_nacken: 'Schwarz + Borsten im Nacken'
  };
  return map[option] || option;
}

function openImagePreview(url) {
  previewImage.value = url || '';
}

function closeImagePreview() {
  previewImage.value = '';
}
</script>

<style scoped>
.tree-progress { margin: 22px 0 4px; }
.mb-4 { margin-bottom: 22px; }

/* the question: a white card like the tour cards on the website */
.question-box {
  position: relative;
  margin-bottom: 22px;
  padding: 18px 20px 20px;
  background: var(--white);
  border: var(--b);
  box-shadow: 8px 8px 0 var(--black);
  transform: rotate(-.6deg);
}
.question-box .k { margin-bottom: 12px; }
.question-box--with-visual {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}
.question-copy { flex: 1 1 auto; min-width: 0; }
.category-hint {
  margin: 0 0 6px;
  font: 600 12px/1.3 var(--txt);
  text-transform: uppercase;
  letter-spacing: .09em;
  color: var(--gray);
}
.question {
  margin: 0;
  font: 400 clamp(26px, 5vw, 34px)/1.08 var(--disp);
  color: var(--black);
  text-wrap: balance;
}
.help-text { margin: 10px 0 0; font-size: 16px; color: var(--gray); }

/* cue photo next to the question: a round sticker you can open */
.question-visual { flex: 0 0 auto; width: 104px; text-align: center; }
.question-visual-media { position: relative; }
.question-visual--stacked { width: 100%; margin-top: 14px; }
.question-visual-label {
  display: inline-block;
  margin: 0 0 10px;
  padding: 4px 7px;
  border: var(--b2);
  background: var(--cream);
  font: 600 11px/1 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--black);
  transform: rotate(-3deg);
}
.question-visual-image {
  display: block;
  width: 92px;
  height: 92px;
  margin: 0 auto;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid var(--white);
  outline: 3px solid var(--black);
  box-shadow: 4px 5px 0 var(--black);
  transform: rotate(5deg);
  cursor: zoom-in;
  transition: transform .2s;
}
.question-visual-image:hover { transform: rotate(0) scale(1.06); }
.question-visual--stacked .question-visual-image {
  width: 100%;
  max-width: 320px;
  height: auto;
  aspect-ratio: 1231 / 819;
  border-radius: 0;
  border: var(--b);
  outline: 0;
  box-shadow: 6px 6px 0 var(--black);
  transform: none;
  object-fit: contain;
  background: var(--white);
}
.question-visual--stacked .question-visual-media { width: fit-content; max-width: 100%; margin: 0 auto; }
.question-visual-credit-overlay {
  position: absolute;
  right: 8px;
  bottom: 8px;
  max-width: 9rem;
  padding: 3px 5px;
  background: var(--black);
  color: var(--cream);
  font-size: 10px;
  line-height: 1.25;
  text-align: right;
  overflow-wrap: anywhere;
}
.question-visual-caption {
  margin: 10px 0 0;
  font-size: 14px;
  line-height: 1.4;
  color: var(--gray);
}
.question-visual--stacked .question-visual-caption { font-size: 15px; }

.cue-preview-dialog { width: min(620px, 100%); padding: 12px; }
.cue-preview-image {
  display: block;
  width: 100%;
  max-height: calc(var(--vp-h) - 80px);
  object-fit: contain;
  background: var(--white);
}

/* answers */
.options { display: flex; flex-direction: column; gap: 12px; }

.option-button {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  width: 100%;
  min-height: 56px;
  padding: 12px 18px;
  border: var(--b);
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  font: 500 18px/1.25 var(--txt);
  text-align: left;
  box-shadow: 5px 5px 0 var(--black);
  transition: transform .14s, box-shadow .14s, background .14s, color .14s;
}
.option-button::after {
  content: "→";
  flex: none;
  font-weight: 600;
  transition: transform .14s;
}
.option-button:hover {
  background: var(--black);
  color: var(--cream);
  transform: translate(-2px, -2px);
  box-shadow: 7px 7px 0 var(--text);
}
.option-button:hover::after { transform: translateX(4px); }
.option-button:active { transform: translate(3px, 3px); box-shadow: 2px 2px 0 var(--black); }

.skip-button {
  width: 100%;
  min-height: 46px;
  margin-top: 4px;
  padding: 10px 16px;
  border: 2px dashed var(--black);
  border-radius: 0;
  background: transparent;
  color: var(--black);
  font: 600 13px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
}
.skip-button:hover { background: var(--cream3); }

/* last resort: pick by photo */
.option-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 22px 16px;
}
.option-card {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  padding: 8px 8px 0;
  border: var(--b);
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  box-shadow: 6px 6px 0 var(--black);
  transition: transform .2s, box-shadow .2s;
}
.option-card:nth-child(odd) { transform: rotate(-1.2deg); }
.option-card:nth-child(even) { transform: rotate(1deg); }
.option-card:hover { transform: rotate(0) translate(-3px, -3px); box-shadow: 10px 10px 0 var(--black); }
.option-card-image {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border: var(--b2);
  background: var(--cream);
}
.option-card-title {
  padding: 10px 2px 12px;
  font: 400 24px/1.05 var(--disp);
  text-align: left;
}

.navigation-buttons { display: flex; gap: 12px; margin-top: 24px; }
.navigation-buttons .btn { flex: 1 1 0; }
.full-width { width: 100%; }

/* question transition */
.question-fade-enter-active { animation: fadeSlideIn .28s var(--ease); }
.question-fade-leave-active { animation: fadeSlideOut .14s ease; }
@keyframes fadeSlideIn {
  from { opacity: 0; transform: translateY(14px) rotate(1.5deg); }
  to { opacity: 1; transform: none; }
}
@keyframes fadeSlideOut {
  from { opacity: 1; }
  to { opacity: 0; transform: translateY(-8px); }
}

@media (max-width: 460px) {
  .question-box { padding: 16px; }
  .question-box--with-visual { flex-direction: column; align-items: stretch; gap: 12px; }
  .question-box--with-visual .question-visual {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    text-align: left;
  }
  .question-box--with-visual .question-visual-image { width: 72px; height: 72px; margin: 0; }
  .question-box--with-visual .question-visual-label { margin: 0; }
}
</style>
