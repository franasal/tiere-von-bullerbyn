<template>
  <div class="admin-gate">
    <div class="gate-card">
      <span class="k gate-kicker">Geschützter Bereich</span>
      <h2 class="gate-title">Admin Panel</h2>
      <p class="gate-copy">
        Fotos pflegen und Besucher*innennotizen moderieren.
        Melde dich mit dem Firebase-Admin-Konto an.
      </p>

      <form class="gate-form" @submit.prevent="submit">
        <template v-if="!loginInfo.adminEmail && !loginInfo.devPassword">
          <label class="gate-label" for="admin-email">E-Mail</label>
          <input
            id="admin-email"
            v-model.trim="email"
            class="gate-input"
            type="email"
            autocomplete="username"
          />
        </template>
        <label class="gate-label" for="admin-password">Passwort</label>
        <div class="password-row">
          <input
            id="admin-password"
            v-model="password"
            class="gate-input"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="current-password"
            placeholder="Admin-Passwort"
          />
          <button
            type="button"
            class="btn ghost sm toggle-visibility"
            @click="showPassword = !showPassword"
          >
            {{ showPassword ? 'Verbergen' : 'Anzeigen' }}
          </button>
        </div>
        <p v-if="error" class="gate-error" role="alert">{{ error }}</p>
        <button class="btn block gate-button" type="submit" :disabled="busy">
          {{ busy ? 'Wird geprüft …' : 'Admin entsperren' }}
        </button>
      </form>

      <div class="gate-status">
        <p v-if="loginInfo.devPassword" class="status-warn">
          Lokale Entwicklung ohne Firebase: Passwort „{{ loginInfo.devPassword }}“.
        </p>
        <p v-else-if="!loginInfo.firebaseEnabled" class="status-error">
          Firebase ist nicht eingerichtet. Ohne Firebase bleibt das Admin-Panel gesperrt.
        </p>
        <p class="status-note">
          Das Passwort prüft Firebase. In der App selbst steht kein Passwort.
        </p>
      </div>

      <button class="btn ghost block back-button" type="button" @click="$emit('back')">← Zurück</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { getAdminLoginInfo, unlockAdmin } from '../composables/useAdminAuth.js';

const emit = defineEmits(['back', 'unlock']);

const loginInfo = getAdminLoginInfo();
const email = ref('');
const password = ref('');
const error = ref('');
const busy = ref(false);
const showPassword = ref(false);

async function submit() {
  if (busy.value) return;
  error.value = '';
  busy.value = true;

  try {
    await unlockAdmin(password.value, loginInfo.adminEmail || email.value);
    password.value = '';
    emit('unlock');
  } catch (unlockError) {
    error.value = unlockError.message;
  } finally {
    busy.value = false;
  }
}
</script>

<style scoped>
.admin-gate {
  display: flex;
  justify-content: center;
  padding: 34px clamp(18px, 4vw, 40px) 0;
  animation: fadeIn .25s ease;
}
.gate-card {
  width: 100%;
  max-width: 460px;
  padding: 22px 20px 22px;
  background: var(--white);
  border: var(--b);
  box-shadow: 10px 10px 0 var(--black);
}
.gate-kicker { margin-bottom: 12px; }
.gate-title { font-size: clamp(34px, 6vw, 44px); margin: 0 0 8px; }
.gate-copy { margin: 0 0 18px; font-size: 16px; line-height: 1.45; }
.gate-form { display: flex; flex-direction: column; gap: 10px; }
.password-row { display: flex; gap: 10px; }
.gate-label {
  font: 600 12px/1.2 var(--txt);
  text-transform: uppercase;
  letter-spacing: .09em;
  color: var(--black);
}
.gate-input {
  width: 100%;
  padding: 11px 13px;
  border: var(--b);
  border-radius: 0;
  background: var(--cream3);
  color: var(--black);
  font: 400 17px/1.3 var(--txt);
}
.gate-input:focus { outline: 3px dashed var(--black); outline-offset: 2px; }
.toggle-visibility { flex-shrink: 0; }
.gate-button { margin-top: 6px; }
.back-button { margin-top: 18px; }
.gate-error {
  margin: 0;
  padding: 8px 10px;
  border: var(--b2);
  background: var(--cream);
  font-weight: 600;
  color: var(--black);
}
.gate-status {
  margin-top: 18px;
  padding: 12px 14px;
  border: 2px dashed var(--black);
  background: var(--cream3);
}
.status-ok,
.status-warn,
.status-error,
.status-note { margin: 0; font-size: 14px; line-height: 1.45; color: var(--dark); }
.status-warn,
.status-error { font-weight: 600; color: var(--black); }
.status-note { margin-top: 6px; color: var(--gray); }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
@media (max-width: 520px) {
  .password-row { flex-direction: column; }
}
</style>
