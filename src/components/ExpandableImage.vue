<template>
  <button
    type="button"
    :class="buttonClass"
    :aria-label="ariaLabel"
    @click="openPreview"
  >
    <img
      :src="src"
      :alt="alt"
      :class="imgClass"
    />
  </button>

  <Teleport to="body">
    <div
      v-if="isOpen"
      class="overlay image-lightbox"
      @click.self="closePreview"
    >
      <div class="dialog image-lightbox__frame" role="dialog" aria-modal="true">
        <button
          type="button"
          class="x-btn image-lightbox__close"
          aria-label="Bild schließen"
          @click="closePreview"
        >
          &times;
        </button>
        <img
          :src="src"
          :alt="alt"
          :class="expandedImgClass"
        />
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onBeforeUnmount, ref } from 'vue';

const props = defineProps({
  src: { type: String, required: true },
  alt: { type: String, default: '' },
  imgClass: { type: [String, Array, Object], default: '' },
  buttonClass: { type: [String, Array, Object], default: 'expandable-image' },
  expandedImgClass: { type: [String, Array, Object], default: 'image-lightbox__image' }
});

const isOpen = ref(false);

const ariaLabel = computed(() => {
  const base = props.alt?.trim() || 'Bild';
  return `${base} vergrößern`;
});

function onKeydown(event) {
  if (event.key === 'Escape') {
    closePreview();
  }
}

function openPreview(event) {
  event.stopPropagation();
  isOpen.value = true;
  window.addEventListener('keydown', onKeydown);
}

function closePreview() {
  isOpen.value = false;
  window.removeEventListener('keydown', onKeydown);
}

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown);
});
</script>

<style scoped>
.expandable-image {
  display: block;
  padding: 0;
  border: 0;
  background: transparent;
  cursor: zoom-in;
}
.image-lightbox__frame { width: min(860px, 100%); padding: 12px; }
.image-lightbox__image {
  display: block;
  width: 100%;
  max-height: calc(var(--vp-h) - 80px);
  object-fit: contain;
  background: var(--white);
}
</style>
