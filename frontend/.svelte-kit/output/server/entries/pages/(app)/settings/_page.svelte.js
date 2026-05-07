import { i as head, b as attr, d as store_get, e as escape_html, u as unsubscribe_stores } from "../../../../chunks/renderer.js";
import { s as settings } from "../../../../chunks/settings.js";
import "@sveltejs/kit/internal";
import "../../../../chunks/exports.js";
import "../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../chunks/root.js";
import "../../../../chunks/state.svelte.js";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    let polygonKey = "";
    let clobApiKey = "";
    let clobSecret = "";
    let clobPassphrase = "";
    let saving = false;
    head("15kgmsr", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Settings · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="page svelte-15kgmsr"><h1 class="svelte-15kgmsr">Settings</h1> <section class="section svelte-15kgmsr"><h2 class="svelte-15kgmsr">Trading Configuration</h2> <div class="config-row svelte-15kgmsr"><div class="config-item svelte-15kgmsr"><label for="max-size" class="svelte-15kgmsr">Max position size (USDC)</label> <input id="max-size" type="number" min="1"${attr("value", store_get($$store_subs ??= {}, "$settings", settings).maxPositionSize)} class="svelte-15kgmsr"/></div> <div class="config-item svelte-15kgmsr"><label for="slippage" class="svelte-15kgmsr">Slippage guard (%)</label> <input id="slippage" type="number" min="0" max="10" step="0.1"${attr("value", store_get($$store_subs ??= {}, "$settings", settings).slippageGuardPct)} class="svelte-15kgmsr"/></div></div></section> <section class="section svelte-15kgmsr"><h2 class="svelte-15kgmsr">Polymarket Credentials</h2> <p class="desc svelte-15kgmsr">Credentials are encrypted with AES-256 (Fernet) before storage. They are never returned by the API.</p> <div class="cred-grid svelte-15kgmsr"><label class="svelte-15kgmsr">Polygon Private Key <input type="password"${attr("value", polygonKey)} placeholder="0x…" autocomplete="off" class="svelte-15kgmsr"/></label> <label class="svelte-15kgmsr">CLOB API Key <input type="password"${attr("value", clobApiKey)} placeholder="Enter key…" autocomplete="off" class="svelte-15kgmsr"/></label> <label class="svelte-15kgmsr">CLOB Secret <input type="password"${attr("value", clobSecret)} placeholder="Enter secret…" autocomplete="off" class="svelte-15kgmsr"/></label> <label class="svelte-15kgmsr">CLOB Passphrase <input type="password"${attr("value", clobPassphrase)} placeholder="Enter passphrase…" autocomplete="off" class="svelte-15kgmsr"/></label></div> `);
    {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--> <button class="save-btn svelte-15kgmsr"${attr("disabled", saving, true)}>${escape_html("Save credentials")}</button></section></div>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
export {
  _page as default
};
