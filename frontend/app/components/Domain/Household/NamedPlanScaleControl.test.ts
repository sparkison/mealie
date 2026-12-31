import { mount } from "@vue/test-utils";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { defineComponent } from "vue";
import NamedPlanScaleControl from "./NamedPlanScaleControl.vue";
import { MEALPLAN_SCALE_SAVE_DELAY_MS } from "~/composables/use-mealplan-scale";
import type { ReadNamedPlanEntry } from "~/lib/api/types/meal-plan";
import { makeRecipeSummary } from "~/tests/factories";

const RecipeScaleEditButton = defineComponent({
  name: "RecipeScaleEditButton",
  props: {
    modelValue: { type: Number, required: true },
    recipeServings: { type: Number, required: true },
    editScale: Boolean,
  },
  emits: ["update:modelValue"],
  template: "<div />",
});

const entry = {
  id: "my-entry-id",
  planId: "my-plan-id",
  entryType: "dinner",
  recipeId: "my-recipe-id",
  recipeScale: 1.5,
  recipe: makeRecipeSummary({ id: "my-recipe-id", name: "Pancakes", recipeServings: 4 }),
} as ReadNamedPlanEntry;

function mountControl() {
  const onScaleChange = vi.fn();
  const wrapper = mount(NamedPlanScaleControl, {
    props: { entry, onScaleChange },
    global: { stubs: { RecipeScaleEditButton } },
  });

  return { wrapper, onScaleChange, button: wrapper.findComponent(RecipeScaleEditButton) };
}

describe("NamedPlanScaleControl", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  test("shows the entry's scale against the recipe's servings", () => {
    const { button } = mountControl();

    expect(button.props()).toMatchObject({ modelValue: 1.5, recipeServings: 4, editScale: true });
  });

  test("saves the scale once it has settled", async () => {
    const { button, onScaleChange } = mountControl();

    await button.vm.$emit("update:modelValue", 1.75);
    await button.vm.$emit("update:modelValue", 2);
    expect(onScaleChange).not.toHaveBeenCalled();

    vi.advanceTimersByTime(MEALPLAN_SCALE_SAVE_DELAY_MS);
    expect(onScaleChange).toHaveBeenCalledExactlyOnceWith(2);
  });
});
