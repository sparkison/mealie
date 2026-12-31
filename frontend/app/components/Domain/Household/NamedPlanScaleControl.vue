<template>
  <RecipeScaleEditButton
    v-model="scale"
    :recipe-servings="recipeServings"
    edit-scale
  />
</template>

<script setup lang="ts">
import RecipeScaleEditButton from "~/components/Domain/Recipe/RecipeScaleEditButton.vue";
import { useMealPlanScale } from "~/composables/use-mealplan-scale";
import type { PlanEntryOut, ReadNamedPlanEntry } from "~/lib/api/types/meal-plan";

const props = defineProps<{
  entry: ReadNamedPlanEntry;
  onScaleChange: (scale: number) => void;
}>();

const { scale, recipeServings } = useMealPlanScale(
  // only the recipe and scale are read, which both kinds of entry have
  () => props.entry as unknown as PlanEntryOut,
  ({ recipeScale }) => props.onScaleChange(recipeScale ?? 1),
);
</script>
