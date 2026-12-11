<!-- src/components/AnimalGallery.vue -->
<template>
  <div class="gallery">
    <div class="gallery-header">
      <h2 class="gallery-title">Alle Tiere kennenlernen</h2>
      <p class="gallery-hint">Tippe auf ein Tier, um mehr zu erfahren.</p>
    </div>

    <div class="gallery-grid">
      <button
        v-for="animal in animals"
        :key="animal.name"
        type="button"
        class="gallery-card"
        @click="$emit('showProfile', animal.name)"
      >
        <span class="gallery-image-wrap">
          <img
            :src="animal.imageUrl"
            :alt="animal.name"
            class="gallery-img"
          />
        </span>
        <span class="gallery-body">
          <strong class="gallery-name">{{ animal.name }}</strong>
        </span>
      </button>
    </div>

    <button class="btn ghost back-button" @click="$emit('back')">← Zurück</button>
  </div>
</template>

<script setup>
defineProps({
  animals: { type: Array, required: true }
});

defineEmits(['showProfile', 'back']);
</script>

<style scoped>
.gallery {
  padding: 30px clamp(18px, 4vw, 40px) 0;
  animation: fadeIn .3s ease;
}
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.gallery-header { margin-bottom: 26px; }
.gallery-title { font-size: clamp(40px, 8vw, 72px); line-height: .95; margin: 0 0 10px; }
.gallery-hint { font-size: 17px; }

.gallery-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
  gap: 28px 20px;
}
.gallery-card {
  position: relative;
  display: block;
  width: 100%;
  padding: 8px 8px 0;
  border: var(--b);
  border-radius: 0;
  background: var(--white);
  color: var(--black);
  text-align: left;
  box-shadow: 6px 6px 0 var(--black);
  transform: rotate(var(--r, 0deg));
  transition: transform .22s, box-shadow .22s;
  animation: deal .55s cubic-bezier(.2, .9, .3, 1.2) both;
}
.gallery-card:nth-child(4n + 1) { --r: -1.4deg; }
.gallery-card:nth-child(4n + 2) { --r: 1.1deg; }
.gallery-card:nth-child(4n + 3) { --r: -.6deg; }
.gallery-card:nth-child(4n + 4) { --r: 1.6deg; }
.gallery-card:nth-child(2) { animation-delay: .04s; }
.gallery-card:nth-child(3) { animation-delay: .08s; }
.gallery-card:nth-child(4) { animation-delay: .12s; }
.gallery-card:nth-child(n + 5) { animation-delay: .16s; }
.gallery-card:hover,
.gallery-card:focus-visible {
  transform: rotate(0) translate(-3px, -4px) scale(1.04);
  box-shadow: 11px 11px 0 var(--black);
  z-index: 2;
}
@keyframes deal {
  from { opacity: 0; transform: translateY(50px) rotate(-10deg); }
  to { opacity: 1; transform: rotate(var(--r, 0deg)); }
}
.gallery-image-wrap {
  display: block;
  aspect-ratio: 1;
  overflow: hidden;
  background: var(--cream);
  border: var(--b2);
}
.gallery-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: grayscale(1) contrast(1.12) brightness(1.05);
  mix-blend-mode: multiply;
  transition: filter .3s, transform .4s;
}
.gallery-card:hover .gallery-img,
.gallery-card:focus-visible .gallery-img {
  filter: none;
  mix-blend-mode: normal;
  transform: scale(1.06);
}
.gallery-body { display: block; padding: 10px 2px 12px; }
.gallery-name { display: block; font: 400 26px/1.05 var(--disp); overflow-wrap: anywhere; }
.back-button { margin-top: 34px; }

@media (max-width: 520px) {
  .gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 14px; }
  .gallery-name { font-size: 22px; }
}
</style>
