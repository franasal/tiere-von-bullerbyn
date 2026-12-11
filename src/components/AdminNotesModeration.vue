<template>
  <section class="panel-section">
    <h3 class="section-title">Notizen verwalten</h3>
    <p class="panel-copy">
      Besucher*innen sehen neue Notizen sofort. Hier könnt ihr Einträge bei Bedarf wieder löschen.
    </p>

    <p v-if="!firebaseEnabled" class="notes-error">
      Firebase ist noch nicht konfiguriert.
    </p>

    <template v-else>
      <div class="notes-toolbar">
        <p v-if="adminReady" class="panel-copy toolbar-copy">
          Angemeldet als {{ adminUser?.email || 'Admin' }}.
        </p>
      </div>

      <p v-if="authError" class="notes-error">{{ authError }}</p>
      <p v-if="!adminReady" class="notes-error">
        Nicht bei Firebase angemeldet: Notizen sind sichtbar, löschen geht nicht.
        Sperre das Panel mit „Log out“ und entsperre es neu.
      </p>
      <p v-if="notesError" class="notes-error">{{ notesError }}</p>
      <p v-if="loading" class="notes-empty">Notizen werden geladen ...</p>
      <p v-else-if="!groupedNotes.length" class="notes-empty">Noch keine Notizen vorhanden.</p>

      <div v-else class="pending-groups">
        <div v-for="group in groupedNotes" :key="group.animalName" class="pending-group">
          <div class="pending-group-header">
            <strong>{{ group.animalName }}</strong>
            <span>{{ group.notes.length }} Notizen</span>
          </div>

          <article v-for="note in group.notes" :key="note.id" class="pending-note-card">
            <div class="pending-note-meta">
              <span>{{ formatAuthor(note.author) }}</span>
              <span>{{ formatDate(note.createdAt) }}</span>
            </div>
            <p class="pending-note-text">{{ note.text }}</p>
            <div class="pending-note-actions">
              <button
                class="remove-btn"
                :disabled="actionId === note.id || !adminReady"
                @click="deleteNote(note)"
              >
                Löschen
              </button>
            </div>
          </article>
        </div>
      </div>
    </template>
  </section>
</template>

<script setup>
import { formatVisitorNoteAuthor, useAdminNotesModeration } from '../composables/useSharedNotes.js';

// angemeldet wird schon am Sperrbildschirm (useAdminAuth.js)
const props = defineProps({
  animalInfo: { type: Object, required: true }
});

const {
  adminUser,
  adminReady,
  loading,
  actionId,
  authError,
  notesError,
  groupedNotes,
  firebaseEnabled,
  deleteNote
} = useAdminNotesModeration(props.animalInfo);

const formatAuthor = formatVisitorNoteAuthor;

function formatDate(value) {
  if (!value) return 'Gerade eben';

  const date = typeof value.toDate === 'function' ? value.toDate() : new Date(value);
  if (Number.isNaN(date.getTime())) return '';

  return date.toLocaleString('de-DE', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}
</script>

<style scoped>
.login-btn {
  width: 100%;
  margin-top: .75rem;
}

.notes-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .75rem;
  margin-top: .5rem;
}

.toolbar-copy {
  margin: 0;
}

.notes-error {
  margin: .65rem 0 0;
  color: #c62828;
  font-size: .8rem;
}

.notes-empty {
  margin: .75rem 0 0;
  color: #8d6e63;
  font-size: .82rem;
}

.pending-groups {
  display: grid;
  gap: .75rem;
  margin-top: .8rem;
}

.pending-group {
  padding: .75rem;
  border: 1px solid #f0e7e1;
  border-radius: 10px;
  background: linear-gradient(180deg, #fff, #fbf7f3);
}

.pending-group-header {
  display: flex;
  justify-content: space-between;
  gap: .5rem;
  margin-bottom: .5rem;
  color: #5d4037;
  font-size: .82rem;
}

.pending-note-card {
  padding: .6rem;
  border: 1px solid #eadfd8;
  border-radius: 8px;
  background: #fffdfa;
}

.pending-note-card + .pending-note-card {
  margin-top: .45rem;
}

.pending-note-meta {
  display: flex;
  justify-content: space-between;
  gap: .5rem;
  margin-bottom: .35rem;
  font-size: .74rem;
  color: #8d6e63;
}

.pending-note-text {
  margin: 0;
  color: #3e2723;
  font-size: .84rem;
  line-height: 1.45;
  white-space: pre-wrap;
}

.pending-note-actions {
  display: flex;
  gap: .4rem;
  margin-top: .55rem;
}

@media (max-width: 520px) {
  .notes-toolbar,
  .pending-note-meta,
  .pending-note-actions {
    flex-direction: column;
    align-items: stretch;
  }
}
/* ── Neues Design (Dezember 2026): gleiche Farben, Schriften und Kanten wie der Rest der App ── */
.panel-section, .pending-group, .pending-note-card {
  background: var(--white) !important;
  border: var(--b) !important;
  border-radius: 0 !important;
  box-shadow: 6px 6px 0 var(--black) !important;
}
.admin-title, .section-title { font-family: var(--disp); font-weight: 400; color: var(--black); }
.admin-title { font-size: clamp(34px, 6vw, 46px); }
.section-title { font-size: 26px; }
.admin-kicker, .animal-status, .admin-hint, .panel-copy, .trait-hint { color: var(--gray); }
.animal-header { background: var(--cream) !important; border-radius: 0 !important; color: var(--black); }
.tab-btn, .filter-btn, .action-btn, .lock-btn, .back-button, .url-save-btn, .upload-btn, .remove-btn {
  border: var(--b2) !important;
  border-radius: 0 !important;
  background: var(--white) !important;
  color: var(--black) !important;
  box-shadow: 3px 3px 0 var(--black);
  font-family: var(--txt);
  font-weight: 600;
}
.tab-btn.active, .filter-btn.active, .action-btn, .url-save-btn {
  background: var(--black) !important;
  color: var(--cream) !important;
}
.remove-btn:hover, .lock-btn:hover, .back-button:hover, .tab-btn:hover:not(.active), .filter-btn:hover:not(.active) {
  background: var(--cream) !important;
}
.desc-input, .url-input, .login-input {
  border: var(--b2) !important;
  border-radius: 0 !important;
  background: var(--cream3) !important;
  color: var(--black) !important;
  font-family: var(--txt);
}
.admin-thumb, .preview-img { border-radius: 0 !important; border: var(--b2) !important; }
.status-dot.done { background: var(--black); }
.status-dot.missing { background: var(--white); border: 2px solid var(--black); }
</style>
