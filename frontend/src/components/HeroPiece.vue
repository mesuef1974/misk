<script setup lang="ts">
// رسم الواجهة: قطعة مقوّسة محفورة باسم مثال. زينة إلى أن تتوفر صور القطع: مخفي عن قارئ الشاشة.
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
  <div class="hero-piece" aria-hidden="true">
    <svg viewBox="0 0 300 400">
      <path class="plate" d="M20 390 V150 A130 130 0 0 1 280 150 V390 Z" />
      <path class="frame" d="M38 372 V152 A112 112 0 0 1 262 152 V372 Z" />
      <text class="name" x="150" y="228" text-anchor="middle">{{ t("store.home.sampleName") }}</text>
      <path class="rule" d="M95 258 H205" />
    </svg>
  </div>
</template>

<style scoped>
.hero-piece {
  display: grid; place-items: center; min-block-size: 420px; padding: 32px;
  border-radius: calc(var(--radius) * 4); background: var(--day-soft);
}
svg { inline-size: min(100%, 320px); filter: drop-shadow(0 24px 30px color-mix(in srgb, var(--day-ink) 25%, transparent)); }
.plate { fill: var(--day-surface); stroke: var(--champagne); stroke-width: 2; }
.frame { fill: none; stroke: var(--day-accent); }
.rule { stroke: var(--champagne); stroke-width: 2; }
.name { fill: var(--day-accent); font-family: var(--font-heading); font-size: 62px; font-weight: 600; }
@media (max-width: 860px) {
  .hero-piece { min-block-size: 0; padding: 20px; }
  svg { inline-size: min(100%, 200px); }
}
</style>
