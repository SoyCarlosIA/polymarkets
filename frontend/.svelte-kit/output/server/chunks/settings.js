import { w as writable } from "./index.js";
const defaults = {
  automationMode: false,
  maxPositionSize: 100,
  slippageGuardPct: 0.02
};
function loadSettings() {
  return defaults;
}
const settings = writable(loadSettings());
settings.subscribe((val) => {
});
export {
  settings as s
};
