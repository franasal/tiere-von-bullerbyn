# Bullerbyn Pig ID

## Live-Version auf veganbullerbyn.de

Die App läuft auf https://veganbullerbyn.de/tiere-erkennen/ in einem iframe. Die Dateien liegen auf dem WordPress-Server unter `/tiere-erkennungsapp/` (nicht GitHub Pages).

```bash
npm run build:wp          # baut nach dist-wordpress/ mit Basis /tiere-erkennungsapp/
```

Dafür muss `.env.local` mit den Firebase-Werten da sein, sonst sind die Besucher*innennotizen in der gebauten App abgeschaltet. Den Inhalt von `dist-wordpress/` dann nach `/tiere-erkennungsapp/` hochladen (alte `assets/` vorher löschen).

Der iframe-Code auf der WordPress-Seite muss nicht geändert werden. `src/lib/embed.js` hält den Rahmen selbst auf der Höhe des Inhalts (sonst springt die Seite beim Tippen nach oben) und legt Pop-ups in den sichtbaren Teil. Zum Testen: `npm run dev`, dann `/tiere-von-bullerbyn/dev/wordpress-embed.html` öffnen.

## Admin-Zugang

Das Admin-Panel (5× auf das Logo tippen) entsperrt man mit dem Firebase-Admin-Konto: Firebase prüft das Passwort, in der App steht keins. Ein `VITE_ADMIN_PASSWORD` gibt es nicht mehr und gehört auch nicht in `.env.local`.

Die Firestore-Regeln lassen jedes nicht anonyme Konto Notizen löschen. Deshalb in der Firebase-Konsole unter Authentication → Settings → User actions „Enable create (sign-up)“ ausschalten, damit sich niemand selbst ein Konto anlegen kann.

## Gruppenbilder

Oben auf jeder Tiergruppe steht eine Collage aus den echten Fotos: Jedes Tier ist ausgeschnitten, in schwarzer Tinte auf Cremepapier angeglichen und als Papier-Sticker gepackt, ein Tier groß in der Mitte, die anderen drumherum. Die Bilder liegen in `public/animal-images/collage/` (`<gruppe>.webp` für breite Bildschirme, `<gruppe>-schmal.webp` fürs Handy).

Nach einem neuen oder geänderten Tierfoto neu bauen:

```sh
npm run build:collage
```

Das braucht einen Mac (das Ausschneiden macht macOS selbst, wie „Motiv kopieren“ in Fotos) und Python mit Pillow und numpy (`python3 -m pip install pillow numpy`, oder `PYTHON=/pfad/zu/python npm run build:collage`). Einzelne Tiere lassen sich in `scripts/collage/collage.py` unter `TWEAKS` anders setzen, zum Beispiel `'Susi': {'hero': True}` für das große Tier, `badge` für ein rundes Porträt oder `scale` für die Größe.

## Design

Seit Dezember 2026 im Stil der neuen Vegan.Bullerbyn-Website (Entwurf vgn.earth/neuevbullerbyn): Fredericka the Great + Barlow (selbst gehostet in `src/assets/fonts/`, keine Anfragen an Google), Schwarz / Creme `#F7E8D1` / Grau `#54595F`, harte Kanten, versetzte Schatten, gerissene Papierkante. Gemeinsame Bausteine (`.btn`, `.k`, `.tag`, `.stamp`, `.overlay`, `.dialog`, `.sheet-*`) stehen in `src/style.css`. Kein Dunkelmodus mehr.

The app supports shared visitor notes backed by Firebase Auth, App Check, and Firestore.

## Characteristic Ratings

The profile "Steckbrief" ratings now come from one central file:

- [`animalCharacteristics.js`](/home/franasa/bullerbyn-schweine/pig-id-vue/src/data/animalCharacteristics.js)

That file contains both the shared characteristic definitions and all per-animal 5-point scores, so collaborators can edit the whole ranking system in one place.

## Firebase Wiring

Create a separate Firebase project for this app, then enable:

1. `Authentication -> Sign-in method -> Anonymous`
2. `Authentication -> Sign-in method -> Email/Password`
3. `Firestore Database`
4. `App Check`

Copy `.env.example` to `.env.local` and fill in the values from your Firebase web app config.

```bash
cp .env.example .env.local
```

Set `VITE_FIREBASE_ADMIN_EMAIL` to the dedicated moderator email. The admin lock screen (5× tap on the logo) then asks only for that account's password and signs in with Firebase; without it, the lock screen also asks for the email.
Set `VITE_FIREBASE_RECAPTCHA_SITE_KEY` to your reCAPTCHA v3 site key for App Check.

## Firestore Structure

Notes are stored under:

```text
notes/{animalKey}/entries/{noteId}
```

## Moderation Flow

1. Visitors are signed in anonymously.
2. New notes are created with `status: "approved"` and appear immediately.
3. App Check adds a reCAPTCHA-backed attestation to web requests.
4. Admins open the hidden admin panel and can delete notes when needed.

## Security Rules

Deploy [`firestore.rules`](/home/franasa/bullerbyn-schweine/pig-id-vue/firestore.rules) and [`firestore.indexes.json`](/home/franasa/bullerbyn-schweine/pig-id-vue/firestore.indexes.json) to Firebase. The rules enforce:

- anonymous-auth-backed writes
- note length, author length, and link blocking
- server timestamp enforcement for `createdAt`
- path consistency between `notes/{animalKey}` and payload
- only non-anonymous users can delete notes

With the Firebase CLI configured for this repo, deployment is:

```bash
firebase login
firebase use tiere-von-bullerbyn
firebase deploy --only firestore:rules,firestore:indexes
```

## App Check

Set up reCAPTCHA v3 for App Check in Firebase and add the site key to `VITE_FIREBASE_RECAPTCHA_SITE_KEY`. Then enable App Check enforcement for:

- `Cloud Firestore`
- `Authentication` if you want to reduce scripted anonymous-auth abuse further

Firebase App Check docs:

- https://firebase.google.com/docs/app-check
- https://firebase.google.com/docs/app-check/web/recaptcha-provider

## Rate Limit

The UI limits notes to 3 per device per day. This is enforced client-side by Firebase UID plus a local fallback counter.

If you need hard server-side rate limiting later, add a Cloud Function or another backend-controlled write path. Firestore rules alone are not a strong quota mechanism for this case.
