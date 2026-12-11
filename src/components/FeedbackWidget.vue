<template>
  <div :class="['feedback-root', { 'feedback-root--inline': inline }]">
    <button class="btn ghost sm feedback-launcher" @click="openPanel = true">
      Feedback senden
    </button>

    <transition name="feedback-fade">
      <div v-if="openPanel" class="overlay feedback-overlay" @click.self="closePanel">
        <section class="dialog feedback-panel" role="dialog" aria-modal="true" aria-label="Feedback senden">
          <div class="feedback-header">
            <div>
              <h2>Feedback senden</h2>
              <p>Öffnet eine vorbereitete E-Mail an dev@vgn.earth.</p>
            </div>
            <button class="x-btn feedback-close" @click="closePanel" aria-label="Schließen">
              ×
            </button>
          </div>

          <div class="feedback-type-switch">
            <button
              :class="['feedback-type-button', { active: feedbackType === 'general' }]"
              @click="setType('general')"
            >
              Allgemein
            </button>
            <button
              :class="['feedback-type-button', { active: feedbackType === 'animal' }]"
              @click="setType('animal')"
            >
              Zu einem Tier
            </button>
          </div>

          <label class="feedback-field">
            <span>Titel</span>
            <input v-model.trim="title" type="text" placeholder="Kurz zusammenfassen" />
          </label>

          <label v-if="feedbackType === 'animal'" class="feedback-field">
            <span>Tier</span>
            <select v-model="selectedAnimalName">
              <option value="">Bitte auswählen</option>
              <option v-for="animal in animalNames" :key="animal" :value="animal">
                {{ animal }}
              </option>
            </select>
          </label>

          <label class="feedback-field">
            <span>Beschreibung</span>
            <textarea
              v-model.trim="message"
              rows="6"
              placeholder="Was ist passiert, was ist falsch oder was sollte verbessert werden?"
            />
          </label>

          <div class="feedback-note">
            Beim Absenden öffnet sich dein E-Mail-Programm mit vorausgefülltem Betreff und Text.
          </div>

          <div class="feedback-actions">
            <button class="btn ghost feedback-secondary" @click="closePanel">Abbrechen</button>
            <button class="btn feedback-primary" :disabled="!canSubmit" @click="submitFeedback">
              E-Mail öffnen
            </button>
          </div>
        </section>
      </div>
    </transition>
  </div>
</template>

<script>
const FEEDBACK_EMAIL = 'dev@vgn.earth';

export default {
  name: 'FeedbackWidget',
  props: {
    inline: {
      type: Boolean,
      default: false
    },
    animalNames: {
      type: Array,
      default: () => []
    },
    selectedAnimal: {
      type: String,
      default: ''
    },
    currentView: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      openPanel: false,
      feedbackType: 'general',
      title: '',
      message: '',
      selectedAnimalName: ''
    };
  },
  computed: {
    canSubmit() {
      if (!this.title || !this.message) {
        return false;
      }

      if (this.feedbackType === 'animal' && !this.selectedAnimalName) {
        return false;
      }

      return true;
    }
  },
  watch: {
    selectedAnimal: {
      immediate: true,
      handler(value) {
        if (value && !this.selectedAnimalName) {
          this.selectedAnimalName = value;
        }
      }
    }
  },
  methods: {
    closePanel() {
      this.openPanel = false;
    },
    setType(nextType) {
      this.feedbackType = nextType;
      if (nextType === 'animal' && this.selectedAnimal && !this.selectedAnimalName) {
        this.selectedAnimalName = this.selectedAnimal;
      }
    },
    buildMailtoUrl() {
      const computedTitle = this.feedbackType === 'animal' && this.selectedAnimalName
        ? `Feedback: ${this.selectedAnimalName} - ${this.title}`
        : `Feedback: ${this.title}`;
      const bodyLines = [
        `Type: ${this.feedbackType}`,
        `Animal: ${this.selectedAnimalName || '-'}`,
        `View: ${this.currentView || '-'}`,
        `Page: ${window.location.href}`,
        '',
        this.message
      ];

      const params = new URLSearchParams({
        subject: computedTitle,
        body: bodyLines.join('\n')
      });

      return `mailto:${FEEDBACK_EMAIL}?${params.toString()}`;
    },
    submitFeedback() {
      if (!this.canSubmit) {
        return;
      }

      window.location.href = this.buildMailtoUrl();
      this.closePanel();
    }
  }
};
</script>

<style scoped>
.feedback-root { display: inline-flex; }

.feedback-panel {
  width: min(560px, 100%);
  padding: 22px 20px 20px;
  text-align: left;
}
.feedback-header { padding-right: 52px; margin-bottom: 18px; }
.feedback-header h2 { font-size: clamp(30px, 6vw, 40px); margin: 0 0 6px; }
.feedback-header p { margin: 0; font-size: 15px; color: var(--gray); overflow-wrap: anywhere; }

.feedback-type-switch {
  display: flex;
  gap: 3px;
  margin-bottom: 16px;
  padding: 0;
  background: var(--black);
  border: var(--b);
}
.feedback-type-button {
  flex: 1 1 0;
  min-height: 44px;
  padding: 8px 10px;
  border: 0;
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  font: 600 12.5px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
}
.feedback-type-button:hover { background: var(--cream); }
.feedback-type-button.active { background: var(--black); color: var(--cream); }

.feedback-field { display: grid; gap: 6px; margin-bottom: 14px; }
.feedback-field span {
  font: 600 12px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .09em;
  color: var(--black);
}
.feedback-field input,
.feedback-field select,
.feedback-field textarea {
  width: 100%;
  padding: 11px 13px;
  border: var(--b);
  border-radius: 0;
  background: var(--cream3);
  color: var(--black);
  font: 400 17px/1.4 var(--txt);
}
.feedback-field textarea { resize: vertical; min-height: 120px; }
.feedback-field input:focus,
.feedback-field select:focus,
.feedback-field textarea:focus { outline: 3px dashed var(--black); outline-offset: 2px; }

.feedback-note {
  margin-bottom: 18px;
  padding: 10px 12px;
  border: 2px dashed var(--black);
  background: var(--cream3);
  font-size: 14px;
  line-height: 1.45;
  color: var(--dark);
}
.feedback-actions { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 12px; }

.feedback-fade-enter-active,
.feedback-fade-leave-active { transition: opacity .18s ease; }
.feedback-fade-enter-from,
.feedback-fade-leave-to { opacity: 0; }
</style>
