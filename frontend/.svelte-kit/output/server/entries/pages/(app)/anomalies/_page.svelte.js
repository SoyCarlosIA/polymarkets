import { d as store_get, i as head, a as ensure_array_like, c as attr_class, h as stringify, e as escape_html, u as unsubscribe_stores } from "../../../../chunks/renderer.js";
import { a as anomalyFeed } from "../../../../chunks/anomalies.js";
import { formatDistanceToNow } from "date-fns";
function _page($$renderer, $$props) {
  $$renderer.component(($$renderer2) => {
    var $$store_subs;
    let filtered;
    const typeLabels = {
      VOLUME_SPIKE: "Volume Spike",
      OB_IMBALANCE: "Order Book Imbalance",
      PRICE_IMPACT: "Price Impact Anomaly"
    };
    let filterSeverity = 0;
    filtered = store_get($$store_subs ??= {}, "$anomalyFeed", anomalyFeed).filter((a) => a.severity >= 1);
    head("ijwx2n", $$renderer2, ($$renderer3) => {
      $$renderer3.title(($$renderer4) => {
        $$renderer4.push(`<title>Anomalies · Polymarket Intelligence</title>`);
      });
    });
    $$renderer2.push(`<div class="page svelte-ijwx2n"><div class="page-header svelte-ijwx2n"><h1 class="svelte-ijwx2n">Anomaly Feed</h1> <div class="filters svelte-ijwx2n">`);
    $$renderer2.select(
      { value: filterSeverity, class: "" },
      ($$renderer3) => {
        $$renderer3.option({ value: 0 }, ($$renderer4) => {
          $$renderer4.push(`All severities`);
        });
        $$renderer3.option({ value: 3 }, ($$renderer4) => {
          $$renderer4.push(`Severity ≥ 3`);
        });
        $$renderer3.option({ value: 4 }, ($$renderer4) => {
          $$renderer4.push(`Severity ≥ 4`);
        });
        $$renderer3.option({ value: 5 }, ($$renderer4) => {
          $$renderer4.push(`Severity 5 only`);
        });
      },
      "svelte-ijwx2n"
    );
    $$renderer2.push(`</div></div> <div class="panel svelte-ijwx2n">`);
    if (filtered.length === 0) {
      $$renderer2.push("<!--[0-->");
      $$renderer2.push(`<div class="empty svelte-ijwx2n">No anomalies detected yet. Monitoring all markets…</div>`);
    } else {
      $$renderer2.push("<!--[-1-->");
      $$renderer2.push(`<table class="svelte-ijwx2n"><thead class="svelte-ijwx2n"><tr><th class="svelte-ijwx2n">Type</th><th class="svelte-ijwx2n">Severity</th><th class="svelte-ijwx2n">Z-score</th><th class="svelte-ijwx2n">Market</th><th class="svelte-ijwx2n">Time</th></tr></thead><tbody class="svelte-ijwx2n"><!--[-->`);
      const each_array = ensure_array_like(filtered);
      for (let $$index = 0, $$length = each_array.length; $$index < $$length; $$index++) {
        let event = each_array[$$index];
        $$renderer2.push(`<tr${attr_class(`severity-${stringify(event.severity)}`, "svelte-ijwx2n")}><td class="type-cell svelte-ijwx2n">${escape_html(typeLabels[event.anomaly_type] ?? event.anomaly_type)}</td><td class="svelte-ijwx2n"><span${attr_class(`sev-badge sev-${stringify(event.severity)}`, "svelte-ijwx2n")}>S${escape_html(event.severity)}</span></td><td class="mono svelte-ijwx2n">${escape_html(event.z_score?.toFixed(2) ?? "—")}</td><td class="mono market svelte-ijwx2n">${escape_html(event.market_id?.slice(0, 14) ?? "—")}</td><td class="time svelte-ijwx2n">${escape_html(formatDistanceToNow(new Date(event.ts), { addSuffix: true }))}</td></tr>`);
      }
      $$renderer2.push(`<!--]--></tbody></table>`);
    }
    $$renderer2.push(`<!--]--></div></div>`);
    if ($$store_subs) unsubscribe_stores($$store_subs);
  });
}
export {
  _page as default
};
