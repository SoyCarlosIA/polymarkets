

export const index = 0;
let component_cache;
export const component = async () => component_cache ??= (await import('../entries/fallbacks/layout.svelte.js')).default;
export const imports = ["_app/immutable/nodes/0.BpUlVTox.js","_app/immutable/chunks/aHPNGoJz.js","_app/immutable/chunks/BXwyh1Yn.js","_app/immutable/chunks/CD92FyKL.js"];
export const stylesheets = [];
export const fonts = [];
