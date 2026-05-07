import { i as head, b as attr } from "../../../../chunks/renderer.js";
import "@sveltejs/kit/internal";
import "../../../../chunks/exports.js";
import "../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../chunks/root.js";
import "../../../../chunks/state.svelte.js";
import "../../../../chunks/MarketTable.svelte_svelte_type_style_lang.js";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    let search = "";
    let category = "";
    head("1behrdv", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Markets · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="page svelte-1behrdv"><div class="page-header svelte-1behrdv"><h1 class="svelte-1behrdv">Markets</h1> <div class="filters svelte-1behrdv"><input type="search"${attr("value", search)} placeholder="Search markets…" class="svelte-1behrdv"/> `);
    $$renderer2.select(
      { value: category, class: "" },
      ($$renderer3) => {
        $$renderer3.option({ value: "" }, ($$renderer4) => {
          $$renderer4.push(`All categories`);
        });
        $$renderer3.option({ value: "crypto" }, ($$renderer4) => {
          $$renderer4.push(`Crypto`);
        });
        $$renderer3.option({ value: "politics" }, ($$renderer4) => {
          $$renderer4.push(`Politics`);
        });
        $$renderer3.option({ value: "sports" }, ($$renderer4) => {
          $$renderer4.push(`Sports`);
        });
      },
      "svelte-1behrdv"
    );
    $$renderer2.push(`</div></div> `);
    {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="loading svelte-1behrdv">Loading markets…</div>`);
    }
    $$renderer2.push(`<!--]--></div>`);
  });
}
export {
  _page as default
};
