// Admin-Zugang
//
// Früher stand das Admin-Passwort als VITE_ADMIN_PASSWORD im JavaScript der App
// und war damit für alle lesbar, die die Datei öffnen. Jetzt prüft Firebase das
// Passwort: Entsperren heißt, sich mit dem Firebase-Admin-Konto anzumelden.
// In der App steht kein Passwort mehr.
//
// Das Merkzeichen in sessionStorage sagt nur, ob das Panel in diesem Tab offen ist.
// Wer es von Hand setzt, sieht die Oberfläche, kann aber nichts löschen: das
// erlauben die Firestore-Regeln nur einem angemeldeten (nicht anonymen) Konto.

import {
  configuredAdminEmail,
  ensureVisitorSession,
  firebaseEnabled,
  signInAdmin,
  signOutFirebase
} from '../lib/firebase.js';

const SESSION_KEY = 'admin_unlocked_v1';

// nur beim lokalen Entwickeln ohne Firebase (npm run dev ohne .env.local);
// fällt beim Produktions-Build weg
const DEV_PASSWORD = import.meta.env.DEV && !firebaseEnabled ? 'bullerbyn-admin' : '';

export function getAdminLoginInfo() {
  return {
    firebaseEnabled,
    adminEmail: configuredAdminEmail,
    devPassword: DEV_PASSWORD
  };
}

export function isAdminUnlocked() {
  return sessionStorage.getItem(SESSION_KEY) === '1';
}

// meldet das Admin-Konto bei Firebase an; wirft einen Fehler mit deutscher Meldung
export async function unlockAdmin(password, email = configuredAdminEmail) {
  if (!password) throw new Error('Bitte das Passwort eingeben.');

  if (DEV_PASSWORD) {
    if (password !== DEV_PASSWORD) throw new Error('Passwort ist nicht korrekt.');
  } else {
    if (!firebaseEnabled) throw new Error('Firebase ist nicht eingerichtet. Das Admin-Panel bleibt gesperrt.');
    if (!email) throw new Error('Bitte die E-Mail-Adresse des Admin-Kontos eingeben.');

    try {
      await signInAdmin(email, password);
    } catch (error) {
      throw new Error(loginMessage(error));
    }
  }

  sessionStorage.setItem(SESSION_KEY, '1');
}

export async function lockAdmin() {
  sessionStorage.removeItem(SESSION_KEY);
  if (DEV_PASSWORD || !firebaseEnabled) return;
  // abmelden und wieder als anonyme Besucher*in weitermachen, damit Notizen gehen
  await signOutFirebase().catch(() => {});
  await ensureVisitorSession().catch(() => {});
}

function loginMessage(error) {
  switch (error?.code) {
    case 'auth/invalid-credential':
    case 'auth/invalid-login-credentials':
    case 'auth/wrong-password':
    case 'auth/user-not-found':
    case 'auth/invalid-email':
      return 'Passwort ist nicht korrekt.';
    case 'auth/too-many-requests':
      return 'Zu viele Versuche. Bitte warte ein paar Minuten.';
    case 'auth/network-request-failed':
      return 'Keine Verbindung zu Firebase. Bitte später noch einmal versuchen.';
    case 'auth/user-disabled':
      return 'Dieses Konto ist gesperrt.';
    default:
      return 'Anmeldung fehlgeschlagen. Bitte später noch einmal versuchen.';
  }
}
