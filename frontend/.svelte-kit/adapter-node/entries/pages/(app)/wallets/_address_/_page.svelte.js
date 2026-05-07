import { d as store_get, i as head, u as unsubscribe_stores, e as escape_html } from "../../../../../chunks/renderer.js";
import { p as page } from "../../../../../chunks/stores.js";
import "@sveltejs/kit/internal";
import "../../../../../chunks/exports.js";
import "../../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../../chunks/root.js";
import "../../../../../chunks/state.svelte.js";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    let address;
    address = store_get($$store_subs ??= {}, "$page", page).params.address;
    head("5qj3x9", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>${escape_html(address.slice(0, 10))}… · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="page svelte-5qj3x9"><div class="breadcrumb svelte-5qj3x9"><a href="/wallets" class="svelte-5qj3x9">← Leaderboard</a></div> `);
    {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="loading svelte-5qj3x9">Loading wallet…</div>`);
    }
    $$renderer2.push(`<!--]--></div>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
export {
  _page as default
};
