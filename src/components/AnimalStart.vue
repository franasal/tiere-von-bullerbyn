<!-- src/components/AnimalStart.vue -->
<template>
  <div class="start-screen">
    <header class="start-hero tear-cream2">
      <div class="start-hero__text">
        <img
          src="https://veganbullerbyn.de/wp-content/webp-express/webp-images/uploads/2023/03/logo_gross.png.webp"
          alt="Vegan Bullerbyn Logo"
          class="start-logo"
          @click="handleTitleTap"
        />
        <span class="stamp">Wer ist wer?</span>
        <h1 class="start-title">
          <span class="start-title__a">Die Tiere</span>
          <span class="start-title__b">von Veganien</span>
        </h1>
        <p class="start-mission">
          Jedes Tier hier hat eine Geschichte. Lerne sie kennen, erkenne sie wieder
          und erfahre, was sie besonders macht.
        </p>
      </div>
      <div class="stickers" aria-hidden="true">
        <span
          v-for="(sticker, i) in stickers"
          :key="sticker.name"
          :class="['sticker', `sticker--${i + 1}`]"
        >
          <img :src="sticker.photo" alt="" @error="handleImageError" />
          <b>{{ sticker.name }}</b>
        </span>
      </div>
    </header>

    <div v-if="tickerNames.length" class="ticker" aria-hidden="true">
      <div class="ticker__track">
        <template v-for="copy in 2" :key="copy">
          <template v-for="name in tickerNames" :key="`${copy}-${name}`">
            <span>{{ name }}</span><i>✺</i>
          </template>
        </template>
      </div>
    </div>

    <section class="pick" aria-labelledby="pick-title">
      <h2 id="pick-title" class="start-prompt">Wen m&ouml;chtest du kennenlernen?</h2>
      <p class="pick__hint">Wähle eine Tiergruppe. Wir fragen dich nach ein paar Merkmalen, bis klar ist, wer vor dir steht.</p>

      <div class="animal-grid">
        <button
          v-for="card in speciesCards"
          :key="card.key"
          type="button"
          :class="['animal-card', `animal-card--${card.key}`]"
          :style="{ '--r': card.tilt }"
          @click="$emit('select', card.key)"
        >
          <span class="animal-card__photo">
            <img v-if="card.photo" :src="card.photo" alt="" loading="lazy" @error="handleImageError" />
            <span v-else class="animal-emoji">{{ card.emoji }}</span>
          </span>
          <span class="animal-label">{{ card.label }}</span>
          <span v-if="card.count" class="animal-card__count">{{ card.count }} Tiere</span>
        </button>

        <!-- Platzhalter: die Menschen vom Hof kommen später dazu -->
        <div class="soon" :style="{ '--r': '1.4deg' }">
          <button type="button" class="animal-card animal-card--soon" @click="showComingSoon">
            <span class="animal-card__photo">
              <span class="animal-emoji">🧑‍🤝‍🧑</span>
            </span>
            <span class="animal-label">Menschen</span>
            <span class="animal-card__count">Demnächst</span>
          </button>
          <span class="soon__note" role="status">
            <span v-if="comingSoonShown" class="stamp">Demnächst verfügbar!</span>
          </span>
        </div>
      </div>
    </section>

    <section class="shared-notes reveal">
      <div class="shared-notes__header">
        <span class="k">Gästebuch</span>
        <h2 class="shared-notes__title">Stimmen von Besucher*innen</h2>
        <p class="shared-notes__copy">Eindr&uuml;cke und Begegnungen aus dem Lebenshof.</p>
      </div>

      <p v-if="!firebaseEnabled" class="shared-notes__status">
        Besucher*innennotizen sind gerade nicht verfügbar.
      </p>
      <p v-else-if="feedError" class="shared-notes__status">
        {{ feedError }}
      </p>
      <p v-else-if="feedLoading" class="shared-notes__status">
        Einträge werden geladen ...
      </p>
      <div
        v-else-if="recentNotes.length"
        class="carousel"
        @pointerenter="pauseCarousel"
        @pointerleave="resumeCarousel"
      >
        <div
          ref="carouselViewport"
          class="carousel__viewport"
          @scroll="handleCarouselScroll"
        >
          <article
            v-for="note in recentNotes"
            :key="note.id"
            class="shared-note-card"
          >
            <img
              :src="getAnimalImage(note)"
              :alt="note.animalName"
              class="shared-note-card__image"
              @error="handleImageError"
            />
            <div class="shared-note-card__body">
              <div class="shared-note-card__meta">
                <span class="shared-note-card__animal">{{ note.animalName }}</span>
                <span class="shared-note-card__date">{{ formatDate(note.createdAt) }}</span>
              </div>
              <p :id="`note-text-${note.id}`" class="shared-note-card__text">{{ noteText(note) }}</p>
              <button
                v-if="isLongNote(note)"
                type="button"
                class="more shared-note-card__more"
                :aria-expanded="isNoteOpen(note)"
                :aria-controls="`note-text-${note.id}`"
                @click="toggleNote(note)"
              >
                {{ isNoteOpen(note) ? 'Weniger anzeigen' : 'Weiterlesen' }}
              </button>
              <p class="shared-note-card__author">{{ formatAuthor(note.author) }}</p>
            </div>
          </article>
        </div>

        <div v-if="recentNotes.length > 1" class="carousel__dots">
          <button
            v-for="(note, i) in recentNotes"
            :key="note.id"
            type="button"
            class="carousel__dot"
            :class="{ 'carousel__dot--active': i === activeSlide }"
            :aria-label="`Kommentar ${i + 1} von ${recentNotes.length}`"
            @click="goToSlide(i)"
          />
        </div>
      </div>
      <p v-else class="shared-notes__status">
        Noch keine Einträge vorhanden.
      </p>
    </section>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import {
  formatVisitorNoteAuthor,
  formatVisitorNoteDate,
  useRecentVisitorNotes
} from '../composables/useSharedNotes.js';

const props = defineProps({
  availableSpecies: { type: Array, required: true },
  animalInfo: { type: Object, default: () => ({}) }
});

const emit = defineEmits(['select', 'browse', 'toggleAdmin']);

const {
  notes: recentNotesRaw,
  loading: feedLoading,
  error: feedError,
  firebaseEnabled
} = useRecentVisitorNotes(computed(() => Object.keys(props.animalInfo || {})), 10);

const tapCount = ref(0);
let tapTimer = null;

function handleTitleTap() {
  tapCount.value++;
  clearTimeout(tapTimer);
  tapTimer = setTimeout(() => { tapCount.value = 0; }, 1500);
  if (tapCount.value >= 5) {
    tapCount.value = 0;
    emit('toggleAdmin');
  }
}

const comingSoonShown = ref(false);
let comingSoonTimer = null;

function showComingSoon() {
  comingSoonShown.value = true;
  clearTimeout(comingSoonTimer);
  comingSoonTimer = setTimeout(() => { comingSoonShown.value = false; }, 2200);
}

const speciesData = {
  pigs:   { emoji: '🐷', label: 'Schweine', members: ['pig', 'wild_boar'] },
  cow:    { emoji: '🐮', label: 'Rinder', members: ['cow'] },
  goat:   { emoji: '🐐', label: 'Ziegen', members: ['goat'] },
  sheep:  { emoji: '🐑', label: 'Schafe', members: ['sheep'] },
  equine: { emoji: '🫏', label: 'Esel & Ponys', members: ['equine'] },
  dog:    { emoji: '🐶🐱', label: 'Hunde & Katzen', members: ['dog', 'cat'] }
};

function getEmoji(key) { return speciesData[key]?.emoji || '🐾'; }
function getLabel(key) { return speciesData[key]?.label || key; }

const tilts = ['-1.6deg', '1.2deg', '-.8deg', '1.8deg', '-1.2deg', '.9deg'];

function animalsOf(key) {
  const members = speciesData[key]?.members || [key];
  return Object.values(props.animalInfo || {}).filter((animal) => members.includes(animal?.species));
}

// one card per group: a photo of the first animal that has one, and how many live here
const speciesCards = computed(() =>
  props.availableSpecies.map((key, i) => {
    const animals = animalsOf(key);
    const withPhoto = animals.find((animal) => animal.image_url);
    return {
      key,
      label: getLabel(key),
      emoji: getEmoji(key),
      count: animals.length,
      photo: withPhoto ? resolveImageUrl(withPhoto.image_url) : '',
      tilt: tilts[i % tilts.length]
    };
  })
);

// names for the ticker band, shuffled once per visit
const tickerNames = computed(() => {
  const names = Object.values(props.animalInfo || {}).map((animal) => animal?.name).filter(Boolean);
  return shuffle(names).slice(0, 24);
});

// three photo stickers around the title
const stickers = computed(() => {
  const withPhoto = Object.values(props.animalInfo || {}).filter((animal) => animal?.image_url);
  return shuffle(withPhoto).slice(0, 3).map((animal) => ({
    name: animal.name,
    photo: resolveImageUrl(animal.image_url)
  }));
});

const seed = Math.random();
function shuffle(list) {
  // stable for the whole visit, so the stickers don't jump when the data refreshes
  return [...list].sort((a, b) => hash(String(a?.name ?? a)) - hash(String(b?.name ?? b)));
}
function hash(value) {
  let h = Math.floor(seed * 2 ** 31);
  for (let i = 0; i < value.length; i++) h = Math.imul(h ^ value.charCodeAt(i), 2654435761);
  return h >>> 0;
}
const recentNotes = computed(() => recentNotesRaw.value.filter((note) => note.animalName));
const animalInfoByNormalizedKey = computed(() => {
  const entries = Object.entries(props.animalInfo || {});
  return Object.fromEntries(entries.map(([name, info]) => [normalizeName(name), info]));
});
const animalInfoByNormalizedName = computed(() => {
  const entries = Object.entries(props.animalInfo || {});
  return Object.fromEntries(entries.map(([name, info]) => [normalizeName(name), info]));
});

function resolveImageUrl(url) {
  if (!url) {
    const base = import.meta.env.BASE_URL || '/';
    return `${base.replace(/\/$/, '')}/animal-images/placeholder.svg`;
  }
  if (url.startsWith('/')) {
    const base = import.meta.env.BASE_URL || '/';
    return `${base.replace(/\/$/, '')}${url}`;
  }
  return url;
}

function getAnimalImage(note) {
  const name = typeof note === 'string' ? note : note?.animalName;
  const animalKey = typeof note === 'string' ? '' : note?.animalKey;
  const direct = props.animalInfo?.[name]?.image_url;
  if (direct) return resolveImageUrl(direct);

  if (animalKey) {
    const byKey = animalInfoByNormalizedKey.value[animalKey];
    if (byKey?.image_url) return resolveImageUrl(byKey.image_url);
  }

  const normalized = animalInfoByNormalizedName.value[normalizeName(name)];
  return resolveImageUrl(normalized?.image_url);
}

// long notes show a preview; "Weiterlesen" opens the full text and stops the carousel
const NOTE_PREVIEW = 140;
const openNoteId = ref(null);

function isLongNote(note) {
  return String(note?.text || '').trim().length > NOTE_PREVIEW;
}

function noteText(note) {
  return isNoteOpen(note) ? String(note.text || '').trim() : truncateText(note.text);
}

function isNoteOpen(note) {
  return openNoteId.value === note.id;
}

function toggleNote(note) {
  if (isNoteOpen(note)) {
    openNoteId.value = null;
    startCarousel();
  } else {
    openNoteId.value = note.id;
    stopCarousel();
  }
}

function truncateText(value) {
  const text = String(value || '').trim();
  if (text.length <= NOTE_PREVIEW) return text;
  const cut = text.slice(0, NOTE_PREVIEW - 2);
  const space = cut.lastIndexOf(' ');
  return `${(space > 80 ? cut.slice(0, space) : cut).trimEnd()} …`;
}

const formatDate = formatVisitorNoteDate;
const formatAuthor = formatVisitorNoteAuthor;
const carouselViewport = ref(null);

function normalizeName(value) {
  return String(value || '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

function handleImageError(event) {
  event.target.src = resolveImageUrl('');
}

const activeSlide = ref(0);
let carouselTimer = null;
let scrollSyncTimer = null;
const CAROUSEL_INTERVAL = 4500;

function getCardWidth() {
  const viewport = carouselViewport.value;
  const firstCard = viewport?.querySelector('.shared-note-card');
  if (!viewport || !firstCard) return 0;

  const styles = window.getComputedStyle(viewport);
  const gap = Number.parseFloat(styles.columnGap || styles.gap || '0') || 0;
  return firstCard.offsetWidth + gap;
}

function syncActiveSlide() {
  const viewport = carouselViewport.value;
  const step = getCardWidth();
  if (!viewport || !step) return;

  activeSlide.value = Math.round(viewport.scrollLeft / step);
}

function scrollToSlide(index, behavior = 'smooth') {
  const viewport = carouselViewport.value;
  const step = getCardWidth();
  if (!viewport || !step) return;

  const safeIndex = ((index % recentNotes.value.length) + recentNotes.value.length) % recentNotes.value.length;
  activeSlide.value = safeIndex;
  viewport.scrollTo({ left: safeIndex * step, behavior });
}

function nextSlide() {
  if (recentNotes.value.length <= 1) return;
  scrollToSlide(activeSlide.value + 1);
}

function goToSlide(index) {
  openNoteId.value = null;
  pauseCarousel();
  scrollToSlide(index);
  resumeCarousel();
}

function startCarousel() {
  stopCarousel();
  if (recentNotes.value.length <= 1) return;
  carouselTimer = setInterval(nextSlide, CAROUSEL_INTERVAL);
}

function stopCarousel() {
  if (!carouselTimer) return;
  clearInterval(carouselTimer);
  carouselTimer = null;
}

function pauseCarousel() {
  stopCarousel();
}

function resumeCarousel() {
  // don't move on while someone is reading a long note
  if (openNoteId.value) return;
  startCarousel();
}

// swiped to another note: close the open one and carry on
watch(activeSlide, (index) => {
  if (!openNoteId.value || recentNotes.value[index]?.id === openNoteId.value) return;
  openNoteId.value = null;
  startCarousel();
});

function handleCarouselScroll() {
  if (scrollSyncTimer) {
    clearTimeout(scrollSyncTimer);
  }

  scrollSyncTimer = window.setTimeout(() => {
    syncActiveSlide();
    scrollSyncTimer = null;
  }, 90);
}

watch(recentNotes, async () => {
  openNoteId.value = null;
  activeSlide.value = 0;
  await nextTick();
  scrollToSlide(0, 'auto');
  startCarousel();
}, { immediate: true });

let revealObserver = null;

onMounted(() => {
  startCarousel();

  revealObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      }
    },
    { threshold: 0.15 }
  );

  document.querySelectorAll('.reveal').forEach((el) => {
    revealObserver.observe(el);
  });
});

onBeforeUnmount(() => {
  stopCarousel();
  clearTimeout(comingSoonTimer);
  if (scrollSyncTimer) {
    clearTimeout(scrollSyncTimer);
    scrollSyncTimer = null;
  }
  if (revealObserver) {
    revealObserver.disconnect();
    revealObserver = null;
  }
});


</script>
<style scoped>
.start-screen {
  display: flex;
  flex-direction: column;
  text-align: left;
  overflow-x: clip; /* the tilted ticker is wider than the page */
}

/* ---- Reveal scroll animation ---- */
.reveal {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity .7s ease, transform .7s var(--ease);
}
.reveal.visible {
  opacity: 1;
  transform: none;
}

/* ---- Hero ---- */
.start-hero {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, .62fr);
  gap: 12px;
  align-items: center;
  padding: 28px clamp(18px, 4vw, 40px) 64px;
  background: var(--cream);
  border-bottom: 0;
  overflow: hidden;
}
.start-hero__text { position: relative; z-index: 2; }

.start-logo {
  display: block;
  width: 84px;
  height: auto;
  margin: 0 0 14px;
  cursor: default;
  user-select: none;
  -webkit-user-drag: none;
}
.start-hero .stamp { margin-bottom: 16px; }

.start-title { margin: 0 0 18px; }
.start-title__a {
  display: block;
  font-size: clamp(30px, 6vw, 50px);
  line-height: 1;
  color: var(--gray);
}
.start-title__b {
  display: block;
  font-size: clamp(46px, 10.5vw, 94px);
  line-height: .9;
  letter-spacing: -.015em;
}

.start-mission {
  max-width: 34ch;
  font-size: clamp(18px, 2.3vw, 21px);
  line-height: 1.42;
  color: var(--black);
}

/* photo stickers like on the website */
.stickers {
  position: relative;
  height: 100%;
  min-height: 250px;
}
.sticker {
  position: absolute;
  width: clamp(92px, 17vw, 150px);
  aspect-ratio: 1;
  border-radius: 50%;
  border: 5px solid var(--white);
  outline: 3px solid var(--black);
  box-shadow: 5px 6px 0 var(--black);
  background: var(--cream3);
  animation: stickerIn .6s cubic-bezier(.2, 1.6, .4, 1) both;
}
.sticker img {
  display: block;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}
.sticker b {
  position: absolute;
  left: 50%;
  bottom: -14px;
  transform: translateX(-50%) rotate(-4deg);
  background: var(--cream);
  border: var(--b2);
  font: 600 11px/1 var(--txt);
  text-transform: uppercase;
  letter-spacing: .07em;
  padding: 4px 6px;
  white-space: nowrap;
  color: var(--black);
}
.sticker--1 { top: 4%; right: 34%; transform: rotate(-8deg); animation-delay: .1s; }
.sticker--2 { top: 30%; right: 0; transform: rotate(7deg); width: clamp(104px, 20vw, 172px); animation-delay: .25s; }
.sticker--3 { top: 64%; right: 40%; transform: rotate(4deg); width: clamp(80px, 14vw, 124px); animation-delay: .4s; }
@keyframes stickerIn { from { opacity: 0; scale: .3; } to { opacity: 1; scale: 1; } }

/* ---- Ticker ---- */
.ticker {
  position: relative;
  z-index: 4;
  margin: -18px -10px 0;
  padding: 11px 0;
  overflow: hidden;
  background: var(--black);
  color: var(--cream);
  transform: rotate(-1.4deg);
  box-shadow: 0 5px 0 var(--text);
}
.ticker__track {
  display: flex;
  width: max-content;
  animation: tick 70s linear infinite;
}
.ticker span {
  font: 400 clamp(22px, 3.4vw, 32px)/1.1 var(--disp);
  white-space: nowrap;
  padding-right: 22px;
}
.ticker i {
  font-style: normal;
  font-size: 18px;
  padding-right: 22px;
  align-self: center;
  opacity: .7;
}
@keyframes tick { to { transform: translateX(-50%); } }

/* ---- Pick a group ---- */
.pick {
  padding: 46px clamp(18px, 4vw, 40px) 20px;
}
.start-prompt {
  font-size: clamp(34px, 6.4vw, 56px);
  line-height: 1;
  margin: 0 0 12px;
}
.pick__hint {
  max-width: 52ch;
  margin: 0 0 28px;
  font-size: 17px;
}

.animal-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 28px 22px;
}

.animal-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  padding: 8px 8px 0;
  border: var(--b);
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  text-align: left;
  box-shadow: 6px 6px 0 var(--black);
  transform: rotate(var(--r, 0deg));
  transition: transform .22s, box-shadow .22s;
}
.animal-card:hover,
.animal-card:focus-visible {
  transform: rotate(0) translate(-3px, -4px) scale(1.03);
  box-shadow: 11px 11px 0 var(--black);
  z-index: 2;
}
.animal-card:active {
  transform: rotate(0) translate(2px, 2px);
  box-shadow: 3px 3px 0 var(--black);
}
.animal-card__photo {
  display: grid;
  place-items: center;
  aspect-ratio: 1;
  overflow: hidden;
  background: var(--cream);
  border: var(--b2);
}
.animal-card__photo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: grayscale(1) contrast(1.12) brightness(1.05);
  mix-blend-mode: multiply;
  transition: filter .3s, transform .4s;
}
.animal-card:hover img,
.animal-card:focus-visible img {
  filter: none;
  mix-blend-mode: normal;
  transform: scale(1.06);
}
.animal-emoji { font-size: 56px; line-height: 1; }
.animal-label {
  display: block;
  padding: 11px 2px 12px;
  font: 400 clamp(22px, 3.2vw, 28px)/1.05 var(--disp);
  overflow-wrap: anywhere;
}
.animal-card__count {
  position: absolute;
  top: -3px;
  right: -3px;
  z-index: 2;
  background: var(--black);
  color: var(--cream);
  font: 600 11px/1 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  padding: 6px 7px;
}

/* Platzhalter "Menschen": eigene Zeile, mittig, gestrichelt */
.soon {
  position: relative;
  grid-column: 1 / -1;
  justify-self: center;
  width: calc((100% - 44px) / 3);
}
.animal-card--soon {
  width: 100%;
  border-style: dashed;
  background: var(--cream3);
  box-shadow: 6px 6px 0 var(--gray);
}
.animal-card--soon:hover,
.animal-card--soon:focus-visible { box-shadow: 11px 11px 0 var(--gray); }
.animal-card--soon .animal-card__photo {
  border-style: dashed;
  background: var(--cream2);
}
.animal-card--soon .animal-emoji {
  font-size: clamp(56px, 9vw, 88px);
  filter: grayscale(1) contrast(1.1);
  opacity: .75;
}
.animal-card--soon .animal-label { color: var(--gray); }
.animal-card--soon .animal-card__count { background: var(--gray); }
.soon__note {
  position: absolute;
  inset: 0;
  z-index: 3;
  display: grid;
  place-items: center;
  pointer-events: none;
}
.soon__note .stamp {
  max-width: calc(100% - 16px);
  font-size: 12.5px;
  line-height: 1.25;
  text-align: center;
  background: var(--black);
  color: var(--cream);
  border-color: var(--black);
  box-shadow: 4px 4px 0 var(--cream);
  animation: soon-pop .25s ease-out;
}
@keyframes soon-pop {
  from { transform: rotate(-2deg) scale(.6); opacity: 0; }
}

/* ---- Visitor notes ---- */
.shared-notes {
  margin: 34px clamp(18px, 4vw, 40px) 0;
  padding: 22px clamp(16px, 3vw, 26px) 24px;
  background: var(--white);
  border: var(--b);
  box-shadow: 10px 10px 0 var(--cream);
}
.shared-notes__header { margin-bottom: 16px; }
.shared-notes__header .k { margin-bottom: 12px; }
.shared-notes__title {
  font-size: clamp(30px, 5vw, 42px);
  margin: 0 0 6px;
}
.shared-notes__copy,
.shared-notes__status {
  margin: 0;
  font-size: 16px;
  line-height: 1.5;
}
.shared-notes__status {
  margin-top: 4px;
  padding: 12px 14px;
  border: 2px dashed var(--black);
  background: var(--cream3);
  color: var(--black);
}

.carousel { display: grid; gap: 14px; }
.carousel__viewport {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: 100%;
  gap: 14px;
  overflow-x: auto;
  overflow-y: hidden;
  scroll-snap-type: x mandatory;
  scroll-behavior: smooth;
  scrollbar-width: none;
  touch-action: pan-x;
  -webkit-overflow-scrolling: touch;
}
.carousel__viewport::-webkit-scrollbar { display: none; }
.carousel__dots {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.carousel__dot {
  width: 12px;
  height: 12px;
  padding: 0;
  border: var(--b2);
  border-radius: 0;
  background: var(--white);
  transition: background .2s, transform .2s;
}
.carousel__dot--active {
  background: var(--black);
  transform: rotate(45deg);
}

.shared-note-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  width: 100%;
  min-height: 120px;
  padding: 14px;
  background: var(--cream3);
  border: var(--b2);
  scroll-snap-align: start;
}
.shared-note-card__image {
  width: 58px;
  height: 58px;
  flex-shrink: 0;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--white);
  outline: 2px solid var(--black);
  background: var(--cream);
  transform: rotate(-4deg);
}
.shared-note-card__body { min-width: 0; flex: 1; }
.shared-note-card__meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 4px;
}
.shared-note-card__animal {
  font: 400 24px/1.05 var(--disp);
  color: var(--black);
}
.shared-note-card__date,
.shared-note-card__author {
  font: 600 11.5px/1.3 var(--txt);
  text-transform: uppercase;
  letter-spacing: .07em;
  color: var(--gray);
}
.shared-note-card__more {
  margin: -2px 0 6px;
  font-size: 12.5px;
}
.shared-note-card__text {
  margin: 0 0 6px;
  font-size: 16px;
  line-height: 1.5;
  color: var(--dark);
  white-space: pre-wrap;
}

@media (max-width: 720px) {
  .animal-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px 14px; }
  .soon { width: calc((100% - 14px) / 2); }
}

@media (max-width: 560px) {
  .start-hero {
    grid-template-columns: minmax(0, 1fr);
    padding-bottom: 58px;
  }
  .stickers {
    order: -1;
    min-height: 0;
    height: 112px;
    margin: 0 -6px 10px;
  }
  .start-hero__text { position: static; }
  .start-logo { position: absolute; top: 26px; left: 18px; width: 70px; margin: 0; z-index: 3; }
  .sticker { width: 86px; }
  .sticker--1 { top: 4px; right: 4px; left: auto; }
  .sticker--2 { top: 14px; right: 108px; width: 92px; }
  .sticker--3 { display: none; }
  .animal-card__count { font-size: 10px; }
}

@media (max-width: 300px) {
  .animal-grid { grid-template-columns: minmax(0, 1fr); }
  .soon { width: 100%; }
}
</style>
