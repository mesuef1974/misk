import { computed, ref } from "vue";
import { defineStore } from "pinia";
import { errorMessage } from "@/api/client";
import { storeService, type StoreOccasion } from "@/services/store";

/** قائمة المناسبات: تُجلب مرة وتشترك فيها الرئيسية («في موسمه الآن») وصفحة المناسبة. */
export const useOccasionsStore = defineStore("occasions", () => {
  const occasions = ref<StoreOccasion[]>([]);
  const loaded = ref(false);
  const loadError = ref("");
  let pending: Promise<void> | null = null;

  const inSeason = computed(() => occasions.value.filter((occasion) => occasion.in_season));

  function load(): Promise<void> {
    pending ??= (async () => {
      loadError.value = "";
      try {
        occasions.value = await storeService.occasions();
        loaded.value = true;
      } catch (error) {
        loadError.value = errorMessage(error);
      } finally {
        pending = null;
      }
    })();
    return pending;
  }

  function ensureLoaded(): Promise<void> {
    return loaded.value ? Promise.resolve() : load();
  }

  return { occasions, inSeason, loaded, loadError, load, ensureLoaded };
});
