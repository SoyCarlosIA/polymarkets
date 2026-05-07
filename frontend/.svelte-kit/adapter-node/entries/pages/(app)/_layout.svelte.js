import { s as ssr_context, a as ensure_array_like, b as attr, c as attr_class, d as store_get, e as escape_html, u as unsubscribe_stores, f as slot } from "../../../chunks/renderer.js";
import "clsx";
import "@sveltejs/kit/internal";
import "../../../chunks/exports.js";
import "../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../chunks/root.js";
import "../../../chunks/state.svelte.js";
import { p as page } from "../../../chunks/stores.js";
import { w as writable } from "../../../chunks/index.js";
import { a as anomalyFeed } from "../../../chunks/anomalies.js";
import { s as settings } from "../../../chunks/settings.js";
function onDestroy(fn) {
  /** @type {SSRContext} */
  ssr_context.r.on_destroy(fn);
}
const wsStatus = writable("disconnected");
const activeHilItem = writable(null);
function Sidebar($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    const navItems = [
      { href: "/", label: "Dashboard", icon: "⬡" },
      { href: "/markets", label: "Markets", icon: "◈" },
      { href: "/wallets", label: "Wallets", icon: "◉" },
      { href: "/anomalies", label: "Anomalies", icon: "◬" },
      { href: "/signals", label: "Signals", icon: "◍" },
      { href: "/settings", label: "Settings", icon: "⊞" }
    ];
    $$renderer2.push(`<nav class="sidebar svelte-6dohdz"><div class="brand svelte-6dohdz"><svg width="22" height="22" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="14" r="14" fill="var(--accent)"></circle><path d="M8 14.5L12.5 19L20 10" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"></path></svg> <span>Poly<strong class="svelte-6dohdz">Intel</strong></span></div> <ul class="nav-list svelte-6dohdz"><!--[-->`);
    const each_array = ensure_array_like(navItems);
    for (let $$index = 0, $$length = each_array.length; $$index < $$length; $$index++) {
      let item = each_array[$$index];
      $$renderer2.push(`<li><a${attr("href", item.href)}${attr_class("svelte-6dohdz", void 0, {
        "active": store_get($$store_subs ??= {}, "$page", page).url.pathname === item.href || store_get($$store_subs ??= {}, "$page", page).url.pathname.startsWith(item.href) && item.href !== "/"
      })}><span class="icon svelte-6dohdz">${escape_html(item.icon)}</span> ${escape_html(item.label)}</a></li>`);
    }
    $$renderer2.push(`<!--]--></ul> <button class="logout-btn svelte-6dohdz"><span>↳</span> Sign out</button></nav>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
function Header($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    let unacknowledged;
    const statusLabels = {
      connected: "Live",
      connecting: "Connecting",
      disconnected: "Offline",
      error: "Error"
    };
    unacknowledged = store_get($$store_subs ??= {}, "$anomalyFeed", anomalyFeed).filter((a) => a.severity >= 3).length;
    $$renderer2.push(`<header class="header svelte-hv3zzy"><div class="left svelte-hv3zzy"><div${attr_class("ws-status svelte-hv3zzy", void 0, {
      "connected": store_get($$store_subs ??= {}, "$wsStatus", wsStatus) === "connected",
      "error": store_get($$store_subs ??= {}, "$wsStatus", wsStatus) === "error"
    })}><span class="dot svelte-hv3zzy"></span> ${escape_html(statusLabels[store_get($$store_subs ??= {}, "$wsStatus", wsStatus)] ?? store_get($$store_subs ??= {}, "$wsStatus", wsStatus))}</div> `);
    if (unacknowledged > 0) {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="alert-badge svelte-hv3zzy"><span class="svelte-hv3zzy">⚠</span> ${escape_html(unacknowledged)} alert${escape_html(unacknowledged !== 1 ? "s" : "")}</div>`);
    } else {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--></div> <div class="right svelte-hv3zzy"><button${attr_class("auto-toggle svelte-hv3zzy", void 0, {
      "active": store_get($$store_subs ??= {}, "$settings", settings).automationMode
    })}${attr("title", store_get($$store_subs ??= {}, "$settings", settings).automationMode ? "Automation ON — click to switch to HIL mode" : "HIL mode — click to enable full automation")}><span class="toggle-dot svelte-hv3zzy"></span> ${escape_html(store_get($$store_subs ??= {}, "$settings", settings).automationMode ? "Auto" : "HIL")}</button></div></header>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
function HILDrawer($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    let item;
    let countdown = 0;
    let timer = null;
    let sizeOverride = null;
    let priceOverride = null;
    let acting = false;
    onDestroy(() => {
      if (timer) clearInterval(timer);
    });
    function formatCountdown(s) {
      const m = Math.floor(s / 60);
      const sec = s % 60;
      return `${m}:${String(sec).padStart(2, "0")}`;
    }
    function confidencePct(c) {
      return c !== null ? `${Math.round(c * 100)}%` : "—";
    }
    item = store_get($$store_subs ??= {}, "$activeHilItem", activeHilItem);
    if (item) {
      sizeOverride = null;
      priceOverride = null;
      countdown = item.expires_in_seconds;
      if (timer) clearInterval(timer);
      timer = setInterval(
        () => {
          countdown = Math.max(0, countdown - 1);
          if (countdown === 0 && timer) {
            clearInterval(timer);
            timer = null;
          }
        },
        1e3
      );
    }
    if (
      // keep drawer open on error
      item
    ) {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="drawer-backdrop svelte-9am0ca" role="button" tabindex="-1" aria-label="Dismiss"><div class="drawer svelte-9am0ca" role="dialog" aria-modal="true" tabindex="-1"><div class="drawer-header svelte-9am0ca"><div class="strategy-badge svelte-9am0ca">${escape_html(item.strategy ?? "Signal")}</div> <div class="confidence svelte-9am0ca">Confidence <strong${attr_class("svelte-9am0ca", void 0, { "high": item.confidence && item.confidence > 0.7 })}>${escape_html(confidencePct(item.confidence))}</strong></div> <div${attr_class("countdown svelte-9am0ca", void 0, { "urgent": countdown < 30 })}>Expires ${escape_html(formatCountdown(countdown))}</div></div> <div class="market-question svelte-9am0ca">${escape_html(item.market_id ? `Market ${item.market_id.slice(0, 10)}…` : "Unknown market")}</div> <div class="signal-row svelte-9am0ca"><div${attr_class("direction svelte-9am0ca", void 0, {
        "long": item.direction === "LONG",
        "short": item.direction === "SHORT"
      })}>${escape_html(item.direction === "LONG" ? "▲ BUY YES" : "▼ BUY NO")}</div> `);
      if (item.expected_edge) {
        $$renderer2.push("<!--[0-->");
        $$renderer2.push(`<div class="edge svelte-9am0ca">Edge: <strong class="svelte-9am0ca">+${escape_html((item.expected_edge * 100).toFixed(1))}%</strong></div>`);
      } else {
        $$renderer2.push("<!--[-1-->");
      }
      $$renderer2.push(`<!--]--></div> <div class="inputs-row svelte-9am0ca"><label class="svelte-9am0ca">Size (USDC) <input type="number" min="1" step="1"${attr("value", sizeOverride)}${attr("placeholder", String(item.recommended_size ?? 100))} class="svelte-9am0ca"/></label> <label class="svelte-9am0ca">Limit price <input type="number" min="0.01" max="0.99" step="0.0001"${attr("value", priceOverride)}${attr("placeholder", String(item.recommended_price ?? "—"))} class="svelte-9am0ca"/></label></div> <div class="actions svelte-9am0ca"><button class="btn-reject svelte-9am0ca"${attr("disabled", acting, true)}>Reject</button> <button class="btn-approve svelte-9am0ca"${attr("disabled", countdown === 0, true)}>${escape_html("Approve")}</button></div></div></div>`);
    } else {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]-->`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
function _layout($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    let cleanups = [];
    onDestroy(() => {
      cleanups.forEach((fn) => fn());
    });
    $$renderer2.push(`<div class="app-shell svelte-1v2axqk">`);
    Sidebar($$renderer2);
    $$renderer2.push(`<!----> <div class="main-area svelte-1v2axqk">`);
    Header($$renderer2);
    $$renderer2.push(`<!----> <main class="content svelte-1v2axqk"><!--[-->`);
    slot($$renderer2, $$props, "default", {});
    $$renderer2.push(`<!--]--></main></div></div> `);
    HILDrawer($$renderer2);
    $$renderer2.push(`<!---->`);
  });
}
export {
  _layout as default
};
