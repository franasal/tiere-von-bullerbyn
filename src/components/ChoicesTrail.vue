<template>
  <div class="steckbrief" v-if="visibleSteps.length">
    <div class="steckbrief-header">
      <span class="steckbrief-title eyebrow">Erkannte Merkmale</span>
    </div>
    <TransitionGroup name="trait-row" tag="ul" class="trait-list">
      <li
        v-for="s in visibleSteps"
        :key="s.originalIndex"
        class="trait-row"
        role="button"
        tabindex="0"
        :title="`Zurück zu „${resolveCategory(s)}“`"
        @click="$emit('undoTo', s.originalIndex)"
        @keydown.enter.prevent="$emit('undoTo', s.originalIndex)"
        @keydown.space.prevent="$emit('undoTo', s.originalIndex)"
      >
        <span class="trait-icon">{{ traitMeta[s.questionKey]?.icon || '?' }}</span>
        <span class="trait-body">
          <span class="trait-category">{{ resolveCategory(s) }}</span>
          <span class="trait-value">{{ resolveLabel(s) }}</span>
        </span>
        <span class="trait-undo" aria-hidden="true">×</span>
      </li>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { traitMeta, UNKNOWN_OPTION } from '../data/pigIdentifier.js';

const props = defineProps({
  steps: { type: Array, required: true }
});
defineEmits(['undoTo']);

const visibleSteps = computed(() =>
  props.steps
    .map((s, i) => ({ ...s, originalIndex: i }))
    .filter((s) => s.optionKey !== UNKNOWN_OPTION)
    .filter((s) => !(s.mode === 'binary' && s.optionKey === 'no'))
);

function resolveLabel(step) {
  if (step.mode === 'binary' && step.optionKey === 'yes') {
    return step.compareLabel;
  }
  return step.optionLabel;
}

function resolveCategory(step) {
  return traitMeta[step.questionKey]?.label || step.question || step.questionKey || 'Merkmal';
}
</script>

<style scoped>
.steckbrief { margin-bottom: 22px; }
.steckbrief-header { margin-bottom: 10px; }

.trait-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.trait-row {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  max-width: 100%;
  padding: 6px 8px 6px 10px;
  border: var(--b2);
  background: var(--cream);
  color: var(--black);
  cursor: pointer;
  box-shadow: 3px 3px 0 var(--black);
  transition: background .15s, color .15s, transform .15s;
}
.trait-row:nth-child(odd) { transform: rotate(-.8deg); }
.trait-row:nth-child(even) { transform: rotate(.8deg); }
.trait-row:hover,
.trait-row:focus-visible {
  background: var(--black);
  color: var(--cream);
  transform: none;
}

.trait-icon { font-size: 18px; line-height: 1; flex-shrink: 0; }
.trait-body { min-width: 0; line-height: 1.15; }
.trait-category {
  display: block;
  font: 600 10.5px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  opacity: .75;
}
.trait-value {
  display: block;
  font: 500 15px/1.2 var(--txt);
}
.trait-undo {
  flex-shrink: 0;
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border: var(--b2);
  border-color: currentColor;
  font: 600 15px/1 var(--txt);
}

.trait-row-enter-active { animation: traitIn .28s cubic-bezier(.2, 1.4, .4, 1); }
.trait-row-leave-active { animation: traitOut .16s ease; }
.trait-row-move { transition: transform .25s ease; }
@keyframes traitIn {
  from { opacity: 0; transform: scale(.6) rotate(-6deg); }
  to { opacity: 1; }
}
@keyframes traitOut {
  to { opacity: 0; transform: scale(.8); }
}
</style>
