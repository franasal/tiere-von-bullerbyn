<template>
  <section v-if="firebaseEnabled" class="animal-note-feed">
    <div class="animal-note-feed__header">
      <div>
        <h3 class="animal-note-feed__title">Was Besucher*innen über {{ animalName }} teilen</h3>
        <p class="animal-note-feed__copy">Beobachtungen und kleine Begegnungen laufen hier automatisch von oben nach unten.</p>
      </div>
      <button
        v-if="notes.length > 1"
        type="button"
        class="btn ghost sm animal-note-feed__toggle"
        @click="collapsed = !collapsed"
      >
        {{ collapsed ? 'Mehr zeigen' : 'Kompakt' }}
      </button>
    </div>

    <p v-if="error" class="animal-note-feed__status animal-note-feed__status--error">{{ error }}</p>
    <p v-else-if="loading" class="animal-note-feed__status">Notizen werden geladen ...</p>
    <p v-else-if="!notes.length" class="animal-note-feed__status">Noch keine Einträge vorhanden.</p>
    <div
      v-else
      ref="viewportRef"
      :class="['animal-note-feed__viewport', { 'animal-note-feed__viewport--collapsed': collapsed }]"
      @pointerenter="pauseAutoScroll"
      @pointerleave="resumeAutoScroll"
    >
      <article
        v-for="note in notes"
        :key="note.id"
        class="animal-note-feed__card"
      >
        <div class="animal-note-feed__meta">
          <span class="animal-note-feed__author">{{ formatAuthor(note.author) }}</span>
          <span class="animal-note-feed__date">{{ formatDate(note.createdAt) }}</span>
        </div>
        <p class="animal-note-feed__text">{{ note.text }}</p>
      </article>
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, toRef, watch } from 'vue';
import {
  formatVisitorNoteAuthor,
  formatVisitorNoteDate,
  useVisitorNotes
} from '../composables/useSharedNotes.js';

const props = defineProps({
  animalName: { type: String, required: true }
});

const animalNameRef = toRef(props, 'animalName');
const viewportRef = ref(null);
const collapsed = ref(true);

const {
  notes,
  loading,
  error,
  firebaseEnabled
} = useVisitorNotes(animalNameRef);

const formatDate = formatVisitorNoteDate;
const formatAuthor = formatVisitorNoteAuthor;

let autoScrollTimer = null;

const shouldAutoScroll = computed(() => notes.value.length > (collapsed.value ? 1 : 3));

function getStepSize() {
  const viewport = viewportRef.value;
  const firstCard = viewport?.querySelector('.animal-note-feed__card');
  if (!viewport || !firstCard) return 0;

  const styles = window.getComputedStyle(viewport);
  const gap = Number.parseFloat(styles.rowGap || styles.gap || '0') || 0;
  return firstCard.offsetHeight + gap;
}

function scrollToTop() {
  viewportRef.value?.scrollTo({ top: 0, behavior: 'smooth' });
}

function advanceScroll() {
  const viewport = viewportRef.value;
  const step = getStepSize();
  if (!viewport || !step) return;

  const maxScrollTop = Math.max(0, viewport.scrollHeight - viewport.clientHeight);
  if (maxScrollTop <= 4) return;

  const nextTop = viewport.scrollTop + step;
  if (nextTop >= maxScrollTop - 4) {
    scrollToTop();
    return;
  }

  viewport.scrollTo({ top: nextTop, behavior: 'smooth' });
}

function stopAutoScroll() {
  if (!autoScrollTimer) return;
  clearInterval(autoScrollTimer);
  autoScrollTimer = null;
}

function startAutoScroll() {
  stopAutoScroll();
  if (!shouldAutoScroll.value) return;
  autoScrollTimer = window.setInterval(advanceScroll, 5200);
}

function pauseAutoScroll() {
  stopAutoScroll();
}

function resumeAutoScroll() {
  startAutoScroll();
}

watch([notes, collapsed], async () => {
  await nextTick();
  scrollToTop();
  startAutoScroll();
}, { immediate: true });

onBeforeUnmount(() => {
  stopAutoScroll();
});
</script>

<style scoped>
.animal-note-feed {
  padding: 18px 18px 20px;
  background: var(--white);
  border: var(--b);
  box-shadow: 8px 8px 0 var(--black);
}
.animal-note-feed__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}
.animal-note-feed__title { font-size: clamp(24px, 4vw, 30px); margin: 0 0 6px; }
.animal-note-feed__copy,
.animal-note-feed__status { margin: 0; font-size: 15px; line-height: 1.45; color: var(--gray); }
.animal-note-feed__status {
  padding: 12px 14px;
  border: 2px dashed var(--black);
  background: var(--cream3);
  color: var(--black);
}
.animal-note-feed__status--error { border-style: solid; background: var(--cream); }
.animal-note-feed__toggle { flex-shrink: 0; }

.animal-note-feed__viewport {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 24.6rem;
  overflow-y: auto;
  padding: 2px 6px 6px 2px;
  scrollbar-width: thin;
}
.animal-note-feed__viewport--collapsed { max-height: 8.4rem; }
.animal-note-feed__card {
  min-height: 7rem;
  padding: 12px 14px;
  background: var(--cream3);
  border: var(--b2);
}
.animal-note-feed__meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 6px;
}
.animal-note-feed__author {
  font: 600 12px/1.3 var(--txt);
  text-transform: uppercase;
  letter-spacing: .07em;
  color: var(--black);
}
.animal-note-feed__date { font: 600 11px/1.3 var(--txt); letter-spacing: .05em; color: var(--gray); }
.animal-note-feed__text { margin: 0; font-size: 16px; line-height: 1.5; color: var(--dark); white-space: pre-wrap; }
</style>
