<template>
  <div class="container">
    <!-- Admin Mode -->
    <AdminMode
      v-if="adminMode && adminUnlocked"
      :animal-info="animalInfo"
      @back="adminMode = false"
      @lock="lockAdminAccess"
    />

    <AdminAccessGate
      v-else-if="adminMode"
      @back="adminMode = false"
      @unlock="handleAdminUnlock"
    />

    <!-- Start screen -->
    <AnimalStart
      v-else-if="appView === 'start'"
      :available-species="availableSpecies"
      :animal-info="animalInfo"
      @select="selectAnimal"
      @toggleAdmin="adminMode = !adminMode"
    />

    <!-- Gallery browse mode -->
    <AnimalGallery
      v-else-if="appView === 'gallery'"
      :animals="galleryAnimals"
      @showProfile="showProfile"
      @back="navigateBack"
    />

    <!-- Animal profile (from gallery) -->
    <AnimalProfile
      v-else-if="appView === 'profile'"
      :name="profileAnimal"
      :image-url="getAnimalImage(profileAnimal)"
      :appearance="getAppearance(profileAnimal)"
      :story="getStory(profileAnimal)"
      :unique-traits="getUniqueTraitsFor(profileAnimal)"
      :similar-animals="getSimilarAnimalsFor(profileAnimal)"
      :characteristics="getCharacteristics(profileAnimal)"
      :background-facts="getBackgroundFacts(profileAnimal)"
      :besonderheiten="getBesonderheiten(profileAnimal)"
      @back="navigateBack"
      @showProfile="showProfile"
    />

    <!-- Identification flow -->
    <div v-else-if="appView === 'identify'" class="identify-view">
      <header class="identify-head tear-cream2">
        <span class="stamp">{{ resultName ? 'Gefunden!' : showComparison ? 'Fast geschafft' : 'Wer ist das?' }}</span>
        <h1 class="identify-title">
          <template v-if="selectedAnimal === 'pigs'">Schweine</template>
          <template v-else>{{ formatSpecies(selectedAnimal) }}</template>
        </h1>
        <!-- every animal of this group as a cut-out group photo, built by npm run build:collage -->
        <picture v-if="groupCollage" class="head-collage">
          <source media="(max-width: 640px)" :srcset="groupCollage.narrow" />
          <img
            :src="groupCollage.wide"
            :alt="groupCollage.alt"
            decoding="async"
            @error="collageBroken = selectedAnimal"
          />
        </picture>
      </header>

      <div class="identify-body">
      <ChoicesTrail :steps="steps" @undoTo="undoTo" />

      <!-- Comparison view for 2-3 similar candidates -->
      <template v-if="showComparison">
        <ComparisonView
          :candidates="comparisonCandidates"
          :differentiating-traits="comparisonTraits"
          @select="selectFromComparison"
        />
        <div class="navigation-buttons three-col">
          <button class="btn ghost sm back-button" @click="goBack">← Zurück</button>
          <button class="btn light sm restart-button" @click="restart">Nochmal</button>
          <button class="btn light sm reset-button" @click="reset">Start</button>
        </div>
      </template>

      <!-- Result -->
      <template v-else-if="resultName">
        <ResultCard
          :name="resultName"
          :image-url="getAnimalImage(resultName)"
          :appearance="getAppearance(resultName)"
          :story="getStory(resultName)"
          :unique-traits="getUniqueTraitsFor(resultName)"
          :similar-animals="getSimilarAnimalsFor(resultName)"
          :characteristics="getCharacteristics(resultName)"
          :background-facts="getBackgroundFacts(resultName)"
          :besonderheiten="getBesonderheiten(resultName)"
          @showProfile="showProfileFromResult"
        />
        <div class="navigation-buttons three-col">
          <button class="btn ghost sm back-button" @click="goBack">← Zurück</button>
          <button class="btn light sm restart-button" @click="restart">Nochmal</button>
          <button class="btn light sm reset-button" @click="reset">Start</button>
        </div>
      </template>

      <!-- Decision tree questions -->
      <DecisionTree
        v-else
        :current-node="currentQuestionNode"
        :path="path"
        :species="selectedAnimal"
        :show-nav="true"
        @advance="advance"
        @back="goBack"
        @reset="reset"
      />

      <div v-if="!showComparison && !resultName && currentCandidateCards.length > 1" class="candidate-gallery">
        <span class="candidate-label eyebrow">Noch möglich ({{ currentCandidateCards.length }})</span>
        <div class="candidate-thumbs">
          <div
            v-for="candidate in currentCandidateCards"
            :key="candidate.name"
            class="candidate-thumb"
            :title="candidate.name"
          >
            <img
              :src="candidate.imageUrl"
              :alt="candidate.name"
              class="thumb-img"
            />
            <span class="thumb-name">{{ candidate.name }}</span>
          </div>
        </div>
      </div>

      <button class="more browse-link" @click="appView = 'gallery'; pushHistoryState('gallery')">
        Alle {{ formatSpecies(selectedAnimal) }} kennenlernen →
      </button>
      </div>
    </div>

    <footer class="app-footer">
      <FeedbackWidget
        inline
        :animal-names="feedbackAnimalNames"
        :selected-animal="feedbackSelectedAnimal"
        :current-view="feedbackViewLabel"
      />

      <p class="app-credit">
        Mit tierischer Liebe entwickelt von
        <a
          class="app-credit__link"
          href="https://vgn.earth/"
          target="_blank"
          rel="noreferrer"
        >
          <img
            class="app-credit__logo"
            src="https://franasal.github.io/assets/img/vgn-dev-icon.png"
            alt=""
          />
          <span class="app-credit__name">vgn.dev</span>
        </a>
      </p>
    </footer>
  </div>
</template>

<script>
import AnimalStart from './AnimalStart.vue';
import DecisionTree from './DecisionTree.vue';
import ResultCard from './ResultCard.vue';
import ChoicesTrail from './ChoicesTrail.vue';
import ComparisonView from './ComparisonView.vue';
import AnimalGallery from './AnimalGallery.vue';
import AnimalProfile from './AnimalProfile.vue';
import AdminMode from './AdminMode.vue';
import AdminAccessGate from './AdminAccessGate.vue';
import FeedbackWidget from './FeedbackWidget.vue';

import {
  loadFromLocalMirror,
  loadFromCache,
  mergeAnimalSources,
  saveCache,
  fetchFromGoogle
} from '../composables/useAnimalData.js';
import {
  isAdminUnlocked,
  lockAdmin
} from '../composables/useAdminAuth.js';
import { scrollAppTop } from '../lib/embed.js';
import { getAnimalCharacteristics } from '../data/animalCharacteristics.js';
import {
  buildPigQuestionNode,
  filterPigCandidates,
  getInitialPigCandidates,
  getNextPigQuestion,
  UNKNOWN_OPTION
} from '../data/pigIdentifier.js';
import {
  getUniqueTraits,
  getSimilarAnimals,
  getDifferentiatingTraits
} from '../data/pigTraitAnalysis.js';
import { getQuestionCueGallery, getCueImageForAnimalAndQuestion } from '../data/pigCues.js';

export default {
  name: 'AnimalIdentifier',
  components: {
    AnimalStart, DecisionTree, ResultCard, ChoicesTrail,
    ComparisonView, AnimalGallery, AnimalProfile, AdminMode, AdminAccessGate, FeedbackWidget
  },
  data() {
    return {
      animalDataUrl:
        'https://docs.google.com/spreadsheets/d/e/2PACX-1vRSwkMhkHBGiBOUD8ls5SLwKzJxYf0-R0FNcyqHM6hOR4Ftvb62um8QfrwC77VWEoxatrkJV6GRcySP/pub?output=csv',
      decisionTrees: {},
      animalInfo: {},
      currentNode: null,
      currentCandidates: [],
      path: [],
      steps: [],
      selectedAnimal: null,
      availableSpecies: [],
      loading: true,
      resultName: null,
      // New state
      appView: 'start',       // 'start' | 'identify' | 'gallery' | 'profile'
      profileAnimal: null,
      showComparison: false,
      comparisonCandidates: [],
      comparisonTraits: [],
      adminMode: false,
      adminUnlocked: false,
      collageBroken: null,
    };
  },
  computed: {
    currentCandidateCards() {
      if (!this.selectedAnimal || this.showComparison || this.resultName) {
        return [];
      }

      return this.currentCandidates.map((candidate) => ({
        name: candidate.name,
        imageUrl: this.getAnimalImage(candidate.name)
      }));
    },
    groupCollage() {
      const key = this.selectedAnimal;
      if (!key || this.collageBroken === key || !this.galleryAnimals.length) {
        return null;
      }
      const base = (import.meta.env.BASE_URL || '/').replace(/\/$/, '');
      const label = key === 'pigs' ? 'Schweine' : this.formatSpecies(key);
      return {
        wide: `${base}/animal-images/collage/${key}.webp`,
        narrow: `${base}/animal-images/collage/${key}-schmal.webp`,
        alt: `Gruppenbild: alle ${this.galleryAnimals.length} ${label} von Bullerbyn`
      };
    },
    galleryAnimals() {
      const names = Object.keys(this.animalInfo).filter((name) => {
        const species = this.animalInfo[name]?.species;
        if (this.selectedAnimal === 'pigs') {
          return species === 'pig' || species === 'wild_boar';
        }

        if (this.selectedAnimal === 'dog') {
          return species === 'dog' || species === 'cat';
        }

        return species === this.selectedAnimal;
      });

      return names.map((name) => ({
        name,
        imageUrl: this.getAnimalImage(name)
      }));
    },
    questionCueGroups() {
      if (
        this.selectedAnimal !== 'pigs' ||
        this.showComparison ||
        this.resultName ||
        !this.currentNode ||
        !this.currentCandidates.length
      ) {
        return [];
      }

      const candidateNames = this.currentCandidates.map((candidate) => candidate.name);
      return getQuestionCueGallery(candidateNames, this.currentNode.key, {
        maxPigs: 4,
        maxImagesPerPig: 2
      });
    },
    currentQuestionNode() {
      if (!this.currentNode) {
        return null;
      }

      if (this.currentNode.questionImage || !this.questionCueGroups.length) {
        return this.currentNode;
      }

      const hintImage = this.questionCueGroups[0]?.images?.[0];
      if (!hintImage) {
        return this.currentNode;
      }

      return {
        ...this.currentNode,
        questionImage: hintImage,
        questionImageAlt: 'Hinweisfoto',
        questionImageLabel: 'Hinweis'
      };
    },
    feedbackAnimalNames() {
      return Object.values(this.animalInfo)
        .map((animal) => animal.name)
        .sort((a, b) => a.localeCompare(b, 'de'));
    },
    feedbackSelectedAnimal() {
      if (this.resultName && this.animalInfo[this.resultName]) {
        return this.resultName;
      }

      if (this.profileAnimal && this.animalInfo[this.profileAnimal]) {
        return this.profileAnimal;
      }

      return '';
    },
    feedbackViewLabel() {
      if (this.appView === 'profile') {
        return `profile:${this.profileAnimal || '-'}`;
      }

      if (this.appView === 'identify' && this.selectedAnimal) {
        return `identify:${this.selectedAnimal}`;
      }

      return this.appView;
    }
  },
  watch: {
    appView() {
      scrollAppTop();
    },
    resultName(next) {
      if (!next) return;
      scrollAppTop();
    }
  },
  async mounted() {
    this.adminUnlocked = isAdminUnlocked();

    // Browser back button support
    this._onPopState = (event) => {
      const state = event.state;
      if (!state || !state.view) {
        // No state = initial entry, go to start
        this._skipPush = true;
        this.reset();
        this._skipPush = false;
        return;
      }
      this._skipPush = true;
      if (state.view === 'start') {
        this.reset();
      } else if (state.view === 'gallery') {
        this.appView = 'gallery';
      } else if (state.view === 'profile') {
        this.profileAnimal = state.profileAnimal || null;
        this.appView = 'profile';
      } else if (state.view === 'identify') {
        this.appView = 'identify';
        const stepCount = state.stepCount ?? 0;
        if (stepCount === 0 && this.steps.length === 0) {
          // Already at first question, go back to start
          this.reset();
        } else if (stepCount < this.steps.length) {
          this.undoTo(stepCount - 1);
        } else if (stepCount === 0 && this.steps.length > 0) {
          this.undoTo(-1);
        }
      }
      this._skipPush = false;
    };
    window.addEventListener('popstate', this._onPopState);
    // Replace current entry with start state
    history.replaceState({ view: 'start' }, '');

    const local = await loadFromLocalMirror();
    const cached = loadFromCache();

    if (cached) {
      const merged = mergeAnimalSources(cached, local);
      this.animalInfo = merged.info;
      this.availableSpecies = merged.species;
      this.loading = false;
      this.$nextTick(() => this.backgroundRefresh());
    } else {
      this.animalInfo = local.info;
      this.availableSpecies = local.species;
      this.loading = false;
      this.$nextTick(() => this.backgroundRefresh());
    }

    await this.loadDecisionTrees();
  },
  beforeUnmount() {
    if (this._onPopState) {
      window.removeEventListener('popstate', this._onPopState);
    }
  },
  methods: {
    pushHistoryState(view, extra = {}) {
      if (this._skipPush) return;
      history.pushState({ view, ...extra }, '');
    },

    navigateBack() {
      window.history.back();
    },

    handleAdminUnlock() {
      this.adminUnlocked = true;
    },

    async lockAdminAccess() {
      await lockAdmin();
      this.adminUnlocked = false;
      this.adminMode = false;
    },

    async backgroundRefresh() {
      try {
        const fresh = await fetchFromGoogle(this.animalDataUrl);
        if (Object.keys(fresh.info).length) {
          const local = await loadFromLocalMirror();
          const merged = mergeAnimalSources(fresh, local);
          this.animalInfo = merged.info;
          this.availableSpecies = merged.species;
          saveCache(merged.info, merged.species);
          await this.loadDecisionTrees();
        }
      } catch (e) {
        console.warn('Google refresh failed:', e?.message || e);
      }
    },

    async loadDecisionTrees() {
      this.decisionTrees = {};
      for (const species of this.availableSpecies) {
        if (species === 'pigs') continue;
        try {
          const tree = await import(`../assets/trees/${species}.json`);
          this.decisionTrees[species] = tree.default;
        } catch {
          console.warn(`Kein Entscheidungsbaum für ${species} gefunden.`);
        }
      }
    },

    selectAnimal(species) {
      this.selectedAnimal = species;
      this.appView = 'identify';
      this.path = [];
      this.steps = [];
      this.pushHistoryState('identify', { stepCount: 0 });
      this.resultName = null;
      this.showComparison = false;

      if (species === 'pigs') {
        this.recomputePigState();
        return;
      }

      const tree = this.decisionTrees[species] || null;
      this.currentCandidates = this.getTreeCandidates(tree);
      this.currentNode = this.enrichTreeNode(tree, this.currentCandidates.length);
    },

    showProfile(name) {
      this.profileAnimal = name;
      this.appView = 'profile';
      this.pushHistoryState('profile', { profileAnimal: name });
    },

    showProfileFromResult(name) {
      // Navigate to profile from result card's "similar animals"
      this.profileAnimal = name;
      this.appView = 'profile';
      this.pushHistoryState('profile', { profileAnimal: name });
    },

    advance(option, branch) {
      if (!this.currentNode) return;

      if (this.selectedAnimal === 'pigs') {
        if (this.currentNode.key === 'conflict') {
          this.steps = [];
          this.recomputePigState();
          return;
        }

        const next = branch ?? null;
        if (next && typeof next === 'object' && 'result' in next) {
          this.resultName = next.result;
          this.currentNode = null;
          return;
        }

        const optionLabel = this.currentNode.optionLabels?.[option] || this.formatLabel(option);
        this.steps.push({
          question: this.currentNode.question,
          questionKey: this.currentNode.key,
          mode: this.currentNode.mode || 'direct',
          optionKey: option,
          optionLabel,
          compareValue: this.currentNode.compareValue,
          compareLabel: this.currentNode.compareLabel
        });
        this.pushHistoryState('identify', { stepCount: this.steps.length });
        this.recomputePigState();
        return;
      }

      const optionLabel = this.currentNode.optionLabels?.[option] || this.formatLabel(option);
      const questionText = typeof this.currentNode === 'object' ? this.currentNode.question : '';
      this.steps.push({
        question: questionText,
        questionKey: this.currentNode.key || '',
        optionKey: option,
        optionLabel
      });
      this.pushHistoryState('identify', { stepCount: this.steps.length });
      this.path.push(option);
      const next = branch ?? null;

      if (typeof next === 'string') {
        this.resultName = next;
        this.currentNode = null;
        this.currentCandidates = [];
      } else if (next && typeof next === 'object' && 'result' in next) {
        this.resultName = next.result;
        this.currentNode = null;
        this.currentCandidates = [];
      } else {
        const nextCandidates = this.getTreeCandidates(next);
        this.currentCandidates = nextCandidates;
        this.currentNode = this.enrichTreeNode(next, nextCandidates.length);
      }
    },

    reset() {
      this.currentNode = null;
      this.currentCandidates = [];
      this.path = [];
      this.steps = [];
      this.resultName = null;
      this.showComparison = false;
      this.comparisonCandidates = [];
      this.comparisonTraits = [];
      this.selectedAnimal = null;
      this.appView = 'start';
      this.pushHistoryState('start');
    },

    restart() {
      this.currentNode = null;
      this.currentCandidates = [];
      this.path = [];
      this.steps = [];
      this.resultName = null;
      this.showComparison = false;
      this.comparisonCandidates = [];
      this.comparisonTraits = [];
      if (this.selectedAnimal === 'pigs') {
        this.recomputePigState();
      } else {
        const tree = this.decisionTrees[this.selectedAnimal] || null;
        const candidates = this.getTreeCandidates(tree);
        this.currentCandidates = candidates;
        this.currentNode = this.enrichTreeNode(tree, candidates.length);
      }
    },

    goBack() {
      if (!this.steps.length) return;
      this.undoTo(this.steps.length - 2);
    },

    undoTo(index) {
      this.resultName = null;
      this.showComparison = false;

      if (index < 0) {
        this.steps = [];
        this.path = [];
        if (this.selectedAnimal === 'pigs') {
          this.recomputePigState();
        } else {
          const tree = this.decisionTrees[this.selectedAnimal];
          const candidates = this.getTreeCandidates(tree);
          this.currentCandidates = candidates;
          this.currentNode = this.enrichTreeNode(tree, candidates.length);
        }
        return;
      }

      this.steps = this.steps.slice(0, index + 1);

      if (this.selectedAnimal === 'pigs') {
        this.recomputePigState();
        return;
      }

      this.path = this.steps.map((s) => s.optionKey);
      let node = this.decisionTrees[this.selectedAnimal];
      for (const step of this.path) {
        const next = node.options?.[step];
        node = typeof next === 'string' ? { result: next } : next;
      }
      const candidates = this.getTreeCandidates(node);
      this.currentCandidates = candidates;
      this.currentNode = this.enrichTreeNode(node, candidates.length);
    },

    selectFromComparison(name) {
      this.resultName = name;
      this.showComparison = false;
      this.currentNode = null;
    },

    recomputePigState() {
      let candidates = getInitialPigCandidates();

      this.steps.forEach((step) => {
        candidates = filterPigCandidates(candidates, step);
      });

      this.currentCandidates = candidates;
      this.path = this.steps.map((step) => step.optionKey);
      this.showComparison = false;

      if (!candidates.length) {
        this.resultName = null;
        this.currentNode = {
          key: 'conflict',
          question: 'Diese Merkmalskombination passt gerade zu keinem Schwein.',
          options: { [UNKNOWN_OPTION]: {} },
          optionLabels: { [UNKNOWN_OPTION]: 'Neu einschätzen' },
          estimatedRemaining: 1,
          helpText: 'Gehe einen Schritt zurück oder beginne die Einschätzung neu.'
        };
        return;
      }

      if (candidates.length === 1) {
        this.resultName = candidates[0].name;
        this.currentNode = null;
        return;
      }

      // Check if we should show comparison view (2-3 candidates, no more useful questions)
      const nextQuestion = getNextPigQuestion(candidates, this.steps);

      if (candidates.length <= 3 && !nextQuestion) {
        this.triggerComparison(candidates);
        return;
      }

      // Also trigger comparison if only 2 candidates and remaining questions won't help much
      if (candidates.length === 2 && nextQuestion) {
        const names = candidates.map((c) => c.name);
        const diffTraits = getDifferentiatingTraits(names);
        if (diffTraits.length <= 2) {
          this.triggerComparison(candidates);
          return;
        }
      }

      this.resultName = null;

      if (nextQuestion) {
        const node = buildPigQuestionNode(
          nextQuestion.question,
          candidates,
          nextQuestion.values,
          this.steps.length
        );
        this.currentNode = node;
        return;
      }

      // Fallback: let user pick
      this.currentNode = {
        key: 'fallbackResult',
        question: 'Mehrere Schweine passen noch. Welches passt am ehesten?',
        options: Object.fromEntries(candidates.map((c) => [c.name, { result: c.name }])),
        optionLabels: Object.fromEntries(candidates.map((c) => [c.name, c.name])),
        optionCards: Object.fromEntries(
          candidates.map((c) => [
            c.name,
            {
              title: c.name,
              imageUrl: this.getAnimalImage(c.name)
            }
          ])
        ),
        estimatedRemaining: 1,
        helpText: 'Die bisherigen Merkmale reichen noch nicht für eine eindeutige Entscheidung.'
      };
    },

    triggerComparison(candidates) {
      const names = candidates.map((c) => c.name);
      this.comparisonCandidates = candidates.map((c) => ({
        name: c.name,
        imageUrl: this.getAnimalImage(c.name)
      }));
      this.comparisonTraits = getDifferentiatingTraits(names);
      this.showComparison = true;
      this.resultName = null;
      this.currentNode = null;
    },

    // Enrich a decision-tree node from the JSON trees with helpText (candidate count)
    enrichTreeNode(node, candidateCount) {
      if (!node || node.result) return node;
      const speciesLabel = this.formatSpecies(this.selectedAnimal);
      return {
        ...node,
        helpText: `${candidateCount} ${speciesLabel} passen aktuell noch.`
      };
    },

    // Trait analysis helpers
    getUniqueTraitsFor(name) {
      return getUniqueTraits(name);
    },

    getSimilarAnimalsFor(name) {
      return getSimilarAnimals(name).map((sim) => ({
        ...sim,
        imageUrl: this.getAnimalImage(sim.name)
      }));
    },

    getAnimalImage(name) {
      const imageUrl = this.animalInfo[name]?.image_url;
      if (!imageUrl) {
        const base = import.meta.env.BASE_URL || '/';
        return `${base.replace(/\/$/, '')}/animal-images/placeholder.svg`;
      }

      if (imageUrl.startsWith('/')) {
        const base = import.meta.env.BASE_URL || '/';
        return `${base.replace(/\/$/, '')}${imageUrl}`;
      }

      return imageUrl;
    },
    getAppearance(name) {
      return this.animalInfo[name]?.appearance_description || '';
    },
    getStory(name) {
      return this.animalInfo[name]?.general_description || '';
    },
    getCharacteristics(name) {
      return getAnimalCharacteristics(name);
    },
    getBackgroundFacts(name) {
      return this.animalInfo[name]?.rescue_meta || {};
    },
    getBesonderheiten(name) {
      return this.animalInfo[name]?.besonderheiten || '';
    },
    collectResultsFromNode(node) {
      if (!node) return [];
      if (typeof node === 'string') return [node];
      if (typeof node === 'object' && node.result) return [node.result];

      const names = [];
      for (const branch of Object.values(node.options || {})) {
        names.push(...this.collectResultsFromNode(branch));
      }
      return [...new Set(names)];
    },
    getTreeCandidates(node) {
      return this.collectResultsFromNode(node).map((name) => ({ name }));
    },

    formatSpecies(key) {
      const map = {
        pigs: 'Schweine',
        goat: 'Ziegen',
        sheep: 'Schafe',
        equine: 'Esel & Ponys',
        cow: 'Rinder',
        dog: 'Hunde & Katzen'
      };
      return map[key] || key;
    },
    formatLabel(option) {
      const map = {
        unknown: 'Nicht sicher / nicht sichtbar',
        '': 'Keine', left: 'Links', right: 'Rechts', none: 'Keine sichtbar',
        hängend: 'Hängend', normal: 'Normal', ohne_spitzen: 'Ohne Spitzen',
        short: 'Kurz', long_with_hair: 'Lang mit Haaren', long_without_hair: 'Lang',
        flecken_gesicht: 'Flecken im Gesicht', flecken_genau_abgegrenzt: 'Flecken abgegrenzt',
        grau_rücken: 'Grau am Rücken', komplett_gefleckt: 'Komplett gefleckt', rosa: 'Rosa',
        halb_schwarz_rosa_klein: 'Halb schwarz, halb rosa',
        schwarz_weiss_borsten_groß: 'Schwarz/weiße Borsten (groß)',
        stoßzähne_buckel_helle_borsten: 'Stoßzähne + Buckel + helle Borsten',
        nur_schwarz_borsten_im_nacken: 'Schwarz + Borsten im Nacken'
      };
      return map[option] || option;
    }
  }
};
</script>

<style scoped>
.container {
  position: relative;
  width: min(100%, 900px);
  margin: 0 auto;
  padding: 0 0 8px;
  color: var(--gray);
  background: var(--cream2);
}

/* ---- Footer ---- */
.app-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px 18px;
  margin: 44px clamp(18px, 4vw, 40px) 18px;
  padding-top: 18px;
  border-top: var(--b);
}
.app-credit {
  margin: 0;
  font: 600 12px/1.4 var(--txt);
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--gray);
}
.app-credit__link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-left: 6px;
  padding: 5px 8px;
  border: var(--b2);
  background: var(--white);
  color: var(--black);
  text-decoration: none;
  box-shadow: 3px 3px 0 var(--black);
  transition: transform .14s, box-shadow .14s;
}
.app-credit__link:hover,
.app-credit__link:focus-visible {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 var(--black);
}
.app-credit__logo {
  width: 16px;
  height: 16px;
  display: block;
  object-fit: cover;
}
.app-credit__name { text-transform: none; letter-spacing: .02em; }

/* ---- Identify flow ---- */
.identify-head {
  padding: 26px clamp(18px, 4vw, 40px) 50px;
  background: var(--cream);
}
.identify-head .stamp { margin-bottom: 14px; }

/* group photo: the animals stand on the torn edge of the header */
.head-collage {
  display: block;
  margin: 18px 0 -50px;
}
.head-collage img {
  display: block;
  width: auto;
  max-width: 100%;
  max-height: min(50vh, 430px);
  margin: 0 auto;
}
@media (max-width: 640px) {
  .head-collage { margin-top: 14px; }
  .head-collage img { max-height: 320px; }
}
.identify-title {
  font-size: clamp(50px, 11vw, 96px);
  line-height: .92;
  letter-spacing: -.01em;
}
.identify-body {
  width: min(100%, 680px);
  margin: 0 auto;
  padding: 26px clamp(18px, 4vw, 32px) 0;
}

/* candidates still possible: small photo stickers */
.candidate-gallery { margin: 26px 0 22px; }
.candidate-label { margin-bottom: 10px; }
.candidate-thumbs {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 8px;
}
.candidate-thumb {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 64px;
}
.thumb-img {
  width: 50px;
  height: 50px;
  object-fit: cover;
  border-radius: 50%;
  border: 3px solid var(--white);
  outline: 2px solid var(--black);
  background: var(--cream);
  transform: rotate(-4deg);
}
.candidate-thumb:nth-child(even) .thumb-img { transform: rotate(4deg); }
.thumb-name {
  margin-top: 5px;
  font: 600 10px/1.15 var(--txt);
  text-transform: uppercase;
  letter-spacing: .03em;
  color: var(--black);
  text-align: center;
  white-space: nowrap;
}

.navigation-buttons {
  display: flex;
  gap: 12px;
  margin-top: 22px;
}
.navigation-buttons .btn { flex: 1 1 0; padding-inline: 8px; }

.browse-link { margin-top: 26px; }
</style>
