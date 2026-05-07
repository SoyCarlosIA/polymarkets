import { e as escape_html, d as store_get, a as ensure_array_like, c as attr_class, h as stringify, u as unsubscribe_stores, i as head } from "../../../chunks/renderer.js";
import "@sveltejs/kit/internal";
import "../../../chunks/exports.js";
import "../../../chunks/utils.js";
import "@sveltejs/kit/internal/server";
import "../../../chunks/root.js";
import "../../../chunks/state.svelte.js";
import { a as anomalyFeed } from "../../../chunks/anomalies.js";
import { formatDistanceToNow } from "date-fns";
import "../../../chunks/MarketTable.svelte_svelte_type_style_lang.js";
function AnomalyFeed($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    const typeLabels = {
      VOLUME_SPIKE: "Vol Spike",
      OB_IMBALANCE: "Book Imbalance",
      PRICE_IMPACT: "Price Impact"
    };
    function timeAgo(ts) {
      try {
        return formatDistanceToNow(new Date(ts), { addSuffix: true });
      } catch {
        return "—";
      }
    }
    $$renderer2.push(`<div class="feed-container svelte-1wkw2kf"><div class="feed-header svelte-1wkw2kf"><h2 class="svelte-1wkw2kf">Anomaly Feed</h2> <span class="count svelte-1wkw2kf">${escape_html(store_get($$store_subs ??= {}, "$anomalyFeed", anomalyFeed).length)}</span></div> `);
    if (store_get($$store_subs ??= {}, "$anomalyFeed", anomalyFeed).length === 0) {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="empty svelte-1wkw2kf">Monitoring all markets…</div>`);
    } else {
      $$renderer2.push("<!--[-1-->");
      $$renderer2.push(`<ul class="feed-list svelte-1wkw2kf"><!--[-->`);
      const each_array = ensure_array_like(store_get($$store_subs ??= {}, "$anomalyFeed", anomalyFeed));
      for (let $$index = 0, $$length = each_array.length; $$index < $$length; $$index++) {
        let event = each_array[$$index];
        $$renderer2.push(`<li${attr_class(`feed-item severity-${stringify(event.severity)}`, "svelte-1wkw2kf")}><div class="item-top svelte-1wkw2kf"><span class="badge svelte-1wkw2kf">${escape_html(typeLabels[event.anomaly_type] ?? event.anomaly_type)}</span> <span class="sev svelte-1wkw2kf">S${escape_html(event.severity)}</span> <span class="time svelte-1wkw2kf">${escape_html(timeAgo(event.ts))}</span></div> <div class="item-bottom svelte-1wkw2kf">`);
        if (event.z_score) {
          $$renderer2.push("<!--[0-->");
          $$renderer2.push(`<span class="mono svelte-1wkw2kf">z=${escape_html(event.z_score.toFixed(2))}</span>`);
        } else {
          $$renderer2.push("<!--[-1-->");
        }
        $$renderer2.push(`<!--]--> `);
        if (event.market_id) {
          $$renderer2.push("<!--[0-->");
          $$renderer2.push(`<span class="market-id svelte-1wkw2kf">${escape_html(event.market_id.slice(0, 12))}…</span>`);
        } else {
          $$renderer2.push("<!--[-1-->");
        }
        $$renderer2.push(`<!--]--></div></li>`);
      }
      $$renderer2.push(`<!--]--></ul>`);
    }
    $$renderer2.push(`<!--]--></div>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    head("h7bcrl", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Dashboard · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="dashboard svelte-h7bcrl"><div class="page-header svelte-h7bcrl"><h1 class="svelte-h7bcrl">Dashboard</h1> <p class="subtitle svelte-h7bcrl">Real-time prediction market intelligence</p></div> <div class="grid-top svelte-h7bcrl"><div class="panel anomaly-panel svelte-h7bcrl">`);
    AnomalyFeed($$renderer2);
    $$renderer2.push(`<!----></div> <div class="panel signals-panel svelte-h7bcrl"><div class="panel-header svelte-h7bcrl"><h2 class="svelte-h7bcrl">Active Signals</h2></div> <div class="empty-state svelte-h7bcrl">Quant strategies active — signals appear here</div></div></div> <div class="panel markets-panel svelte-h7bcrl"><div class="panel-header svelte-h7bcrl"><h2 class="svelte-h7bcrl">Market Watchlist</h2> `);
    {
      $$renderer2.push("<!--[-1-->");
    }
    $$renderer2.push(`<!--]--> <a href="/markets" class="view-all svelte-h7bcrl">View all →</a></div> `);
    {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="loading svelte-h7bcrl">Loading markets…</div>`);
    }
    $$renderer2.push(`<!--]--></div></div>`);
  });
}
export {
  _page as default
};
