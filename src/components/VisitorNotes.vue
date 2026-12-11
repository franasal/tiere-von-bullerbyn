<template>
  <div class="visitor-notes">
    <div class="notes-intro">
      <div>
        <h3 class="sec-title">Besucher*innennotizen</h3>
        <p class="notes-hint">Kurze Eindrücke, Begegnungen und kleine Momente mit {{ animalName }}.</p>
      </div>
      <span v-if="firebaseEnabled && notes.length" class="tag notes-count">{{ notes.length }} Einträge</span>
    </div>

    <p v-if="!firebaseEnabled" class="notes-status notes-status-error">
      Besucher*innennotizen sind gerade nicht verfügbar.
    </p>
    <p v-else-if="remainingToday <= 1" class="notes-status">
      Heute kannst du noch {{ remainingToday }} {{ remainingToday === 1 ? 'Notiz' : 'Notizen' }} schreiben.
    </p>

    <form v-if="firebaseEnabled" class="note-form" @submit.prevent="handleSubmit">
      <textarea
        v-model="newNote"
        class="note-input"
        :placeholder="`Was möchtest du über ${animalName} teilen?`"
        rows="3"
        maxlength="500"
      />
      <div class="note-form-row">
        <input
          v-model="authorName"
          class="author-input"
          placeholder="Dein Name (optional)"
          maxlength="30"
        />
        <button
          type="submit"
          class="btn note-submit"
          :disabled="submitting || newNote.trim().length < 10"
        >
          {{ submitting ? 'Speichert ...' : 'Speichern' }}
        </button>
      </div>
      <p class="notes-helper">10 bis 500 Zeichen. Name optional.</p>
    </form>

    <template v-if="firebaseEnabled">
      <p v-if="error" class="notes-status notes-status-error">{{ error }}</p>
      <p v-else-if="loading" class="notes-empty">Notizen werden geladen ...</p>
      <p v-else class="notes-empty">Dein Eintrag erscheint danach oben im Besucher*innen-Block.</p>
    </template>
  </div>
</template>

<script setup>
import { ref, toRef } from 'vue';
import {
  useVisitorNotes
} from '../composables/useSharedNotes.js';

const props = defineProps({
  animalName: { type: String, required: true }
});

const maxNotesPerDay = 3;
const newNote = ref('');
const authorName = ref('');
const animalNameRef = toRef(props, 'animalName');

const {
  notes,
  loading,
  submitting,
  error,
  remainingToday,
  firebaseEnabled,
  addNote
} = useVisitorNotes(animalNameRef);

async function handleSubmit() {
  try {
    await addNote(newNote.value, authorName.value);
    newNote.value = '';
    authorName.value = '';
  } catch {
    // Error is surfaced through composable state.
  }
}
</script>

<style scoped>
.visitor-notes {
  padding: 18px 18px 20px;
  background: var(--cream);
  border: var(--b);
  box-shadow: 8px 8px 0 var(--black);
}
.notes-intro {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.notes-intro .sec-title { margin-bottom: 6px; }
.notes-count { flex-shrink: 0; }
.notes-hint,
.notes-status,
.notes-helper,
.notes-empty { margin: 0; font-size: 15px; line-height: 1.45; color: var(--gray); }
.notes-status {
  margin: 4px 0 12px;
  padding: 10px 12px;
  border: 2px dashed var(--black);
  background: var(--cream3);
  color: var(--black);
}
.notes-status-error { border-style: solid; }
.notes-empty { margin-top: 10px; }

.note-form { display: grid; gap: 10px; margin-top: 4px; }
.note-input,
.author-input {
  width: 100%;
  padding: 12px 14px;
  border: var(--b);
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  font: 400 17px/1.45 var(--txt);
}
.note-input { resize: vertical; min-height: 96px; }
.note-input::placeholder,
.author-input::placeholder { color: var(--text); }
.note-input:focus,
.author-input:focus { outline: 3px dashed var(--black); outline-offset: 2px; }
.note-form-row { display: flex; gap: 10px; }
.author-input { flex: 1 1 auto; }
.note-submit { flex: 0 0 auto; }
.notes-helper { font-size: 13px; }

@media (max-width: 420px) {
  .note-form-row { flex-direction: column; }
}
</style>
