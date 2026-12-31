import { defineNuxtModule } from "nuxt/kit";

/**
 * Fork only. Browsers that stay on Chromium 108, such as the Samsung Family Hub fridge browser, do not
 * have the array methods below. Vuetify calls toSorted() at startup, and without it the page is blank.
 * Upstream does not support these browsers: https://github.com/mealie-recipes/mealie/issues/9178
 *
 * The script is inline in the head because it must run before the app's module scripts.
 * Nuxt loads each file in modules/ automatically, so nuxt.config.ts does not refer to this one.
 */
export default defineNuxtModule({
  meta: { name: "legacy-browser-polyfills" },
  setup(_options, nuxt) {
    nuxt.options.app.head.script ??= [];
    nuxt.options.app.head.script.unshift({
      type: "text/javascript",
      innerHTML: `(function(){
var proto=Array.prototype;
function define(name,fn){if(!proto[name])Object.defineProperty(proto,name,{value:fn,writable:true,configurable:true})}
define("toSorted",function(compare){return Array.from(this).sort(compare)});
define("toReversed",function(){return Array.from(this).reverse()});
define("toSpliced",function(){var copy=Array.from(this);copy.splice.apply(copy,arguments);return copy});
define("with",function(index,value){var copy=Array.from(this);var i=Math.trunc(index)||0;if(i<0)i+=copy.length;if(i<0||i>=copy.length)throw new RangeError("Invalid index");copy[i]=value;return copy});
})()`,
    });
  },
});
