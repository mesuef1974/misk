<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import DesignCard from "@/components/DesignCard.vue";
import ProductCard from "@/components/ProductCard.vue";
import { currentLocale } from "@/i18n";
import { localized, storeError } from "@/domain/store";
import { storeService, type StoreOccasionDetail } from "@/services/store";
import { useOccasionsStore } from "@/stores/occasions";

const props = defineProps<{ slug: string }>();
const { t, locale } = useI18n();
const occasions = useOccasionsStore();

const detail = ref<StoreOccasionDetail | null>(null);
const loadError = ref("");
let ticket = 0;

const name = computed(() => (detail.value ? localized(detail.value.name, detail.value.name_en) : ""));
const empty = computed(() => Boolean(detail.value) && !detail.value!.templates.length && !detail.value!.designs.length);

async function load(): Promise<void> {
  const mine = ++ticket;
  loadError.value = "";
  detail.value = null;
  try {
    const result = await storeService.occasion(props.slug, currentLocale());
    if (mine === ticket) detail.value = result;
  } catch (error) {
    if (mine === ticket) loadError.value = storeError(error, t("errors.unexpected")).message;
  }
}

// القائمة للتنقّل بين المناسبات وحدها: تعذّرها لا يمنع الصفحة.
onMounted(() => occasions.ensureLoaded());
watch(() => props.slug, load, { immediate: true });
// رسالة «غير موجودة» من الخادم بلغة الطلب: تُعاد عند تبديل اللغة.
watch(locale, () => loadError.value && load());
</script>

<template>
  <div class="page-head">
    <h1>{{ name || (loadError ? t("store.occasion.heading") : t("store.occasion.loading")) }}</h1>
    <span v-if="detail?.in_season" class="season">{{ t("store.occasion.inSeason") }}</span>
  </div>

  <nav v-if="occasions.occasions.length > 1" class="occasions" :aria-label="t('store.occasion.all')">
    <RouterLink
      v-for="occasion in occasions.occasions"
      :key="occasion.slug"
      class="chip"
      :to="{ name: 'occasion', params: { slug: occasion.slug } }"
      :aria-current="occasion.slug === slug ? 'page' : undefined"
    >
      {{ localized(occasion.name, occasion.name_en) }}
    </RouterLink>
  </nav>

  <div v-if="loadError" class="notice" role="alert">
    {{ loadError }}
    <button type="button" class="btn retry" @click="load()">{{ t("store.products.retry") }}</button>
  </div>

  <template v-else-if="detail">
    <section v-if="detail.templates.length" aria-labelledby="occasion-products">
      <h2 id="occasion-products">{{ t("store.occasion.products") }}</h2>
      <ul class="product-grid">
        <li v-for="product in detail.templates" :key="product.slug"><ProductCard :product="product" /></li>
      </ul>
    </section>

    <section v-if="detail.designs.length" aria-labelledby="occasion-designs">
      <h2 id="occasion-designs">{{ t("store.occasion.designs") }}</h2>
      <ul class="product-grid">
        <li v-for="design in detail.designs" :key="design.slug"><DesignCard :design="design" /></li>
      </ul>
    </section>

    <div v-if="empty" class="empty">
      <div class="inner">
        <div class="mark" aria-hidden="true"></div>
        <p>{{ t("store.occasion.empty") }}</p>
        <RouterLink class="btn" :to="{ name: 'products' }">{{ t("store.home.allProducts") }}</RouterLink>
      </div>
    </div>
  </template>
</template>

<style scoped>
h2 { font-size: 20px; margin-block: 0 12px; }
.retry { margin-inline-start: 12px; }
.season { color: var(--accent); font-weight: 700; }
.occasions { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
  padding-block: 6px;
  padding-inline: 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: inherit;
  text-decoration: none;
}
.chip[aria-current="page"] { background: var(--brand-soft); border-color: var(--accent); font-weight: 700; }
</style>
