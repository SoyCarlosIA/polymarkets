import { i as head, b as attr, e as escape_html } from "../../../../chunks/renderer.js";
import "@sveltejs/kit/internal";
import "../../../../chunks/exports.js";
import "../../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../../chunks/root.js";
import "../../../../chunks/state.svelte.js";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    let email = "";
    let password = "";
    let loading = false;
    head("8k30lk", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Login · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="auth-page svelte-8k30lk"><div class="auth-card svelte-8k30lk"><div class="brand svelte-8k30lk"><svg width="28" height="28" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="14" r="14" fill="var(--accent)"></circle><path d="M8 14.5L12.5 19L20 10" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"></path></svg> <span>Polymarket Intelligence</span></div> <h1 class="svelte-8k30lk">Sign in</h1> <form class="svelte-8k30lk"><label class="svelte-8k30lk">Email <input type="email"${attr("value", email)} required="" autocomplete="email" placeholder="you@example.com" class="svelte-8k30lk"/></label> <label class="svelte-8k30lk">Password <input type="password"${attr("value", password)} required="" autocomplete="current-password" placeholder="••••••••" class="svelte-8k30lk"/></label> `);
    {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--> <button type="submit"${attr("disabled", loading, true)} class="svelte-8k30lk">${escape_html("Sign in")}</button></form> <p class="footer-link svelte-8k30lk">No account? <a href="/register">Create one</a></p></div></div>`);
  });
}
export {
  _page as default
};
