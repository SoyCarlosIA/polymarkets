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
    let confirm = "";
    let loading = false;
    head("ydeots", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Register · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="auth-page svelte-ydeots"><div class="auth-card svelte-ydeots"><div class="brand svelte-ydeots"><svg width="28" height="28" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="14" r="14" fill="var(--accent)"></circle><path d="M8 14.5L12.5 19L20 10" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"></path></svg> <span>Polymarket Intelligence</span></div> <h1 class="svelte-ydeots">Create account</h1> <form class="svelte-ydeots"><label class="svelte-ydeots">Email <input type="email"${attr("value", email)} required="" autocomplete="email" placeholder="you@example.com" class="svelte-ydeots"/></label> <label class="svelte-ydeots">Password <input type="password"${attr("value", password)} required="" autocomplete="new-password" placeholder="Min 8 characters" class="svelte-ydeots"/></label> <label class="svelte-ydeots">Confirm password <input type="password"${attr("value", confirm)} required="" autocomplete="new-password" placeholder="••••••••" class="svelte-ydeots"/></label> `);
    {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--> <button type="submit"${attr("disabled", loading, true)} class="svelte-ydeots">${escape_html("Create account")}</button></form> <p class="footer-link svelte-ydeots">Already have an account? <a href="/login">Sign in</a></p></div></div>`);
  });
}
export {
  _page as default
};
