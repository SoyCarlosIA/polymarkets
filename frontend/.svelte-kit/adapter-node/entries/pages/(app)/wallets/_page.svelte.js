import { i as head, a as ensure_array_like, c as attr_class, e as escape_html } from "../../../../chunks/renderer.js";
import "@sveltejs/kit/internal";
import "../../../../chunks/exports.js";
import "../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../chunks/root.js";
import "../../../../chunks/state.svelte.js";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    let sortBy = "score";
    head("hsdg0", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Wallet Leaderboard · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="page svelte-hsdg0"><div class="page-header svelte-hsdg0"><div><h1 class="svelte-hsdg0">Wallet Leaderboard</h1> `);
    {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--></div> <div class="sort-controls svelte-hsdg0"><span class="sort-label svelte-hsdg0">Sort by</span> <!--[-->`);
    const each_array = ensure_array_like(["score", "roi_30d", "win_rate_30d", "total_volume"]);
    for (let $$index = 0, $$length = each_array.length; $$index < $$length; $$index++) {
      let col = each_array[$$index];
      $$renderer2.push(`<button${attr_class("sort-btn svelte-hsdg0", void 0, { "active": sortBy === col })}>${escape_html(col.replace("_30d", "").replace("_", " "))}</button>`);
    }
    $$renderer2.push(`<!--]--></div></div> `);
    {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="loading svelte-hsdg0">Scoring wallets…</div>`);
    }
    $$renderer2.push(`<!--]--></div>`);
  });
}
export {
  _page as default
};
