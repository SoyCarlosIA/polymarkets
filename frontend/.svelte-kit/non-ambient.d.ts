
// this file is generated — do not edit it


declare module "svelte/elements" {
	export interface HTMLAttributes<T> {
		'data-sveltekit-keepfocus'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-noscroll'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-preload-code'?:
			| true
			| ''
			| 'eager'
			| 'viewport'
			| 'hover'
			| 'tap'
			| 'off'
			| undefined
			| null;
		'data-sveltekit-preload-data'?: true | '' | 'hover' | 'tap' | 'off' | undefined | null;
		'data-sveltekit-reload'?: true | '' | 'off' | undefined | null;
		'data-sveltekit-replacestate'?: true | '' | 'off' | undefined | null;
	}
}

export {};


declare module "$app/types" {
	type MatcherParam<M> = M extends (param : string) => param is (infer U extends string) ? U : string;

	export interface AppTypes {
		RouteId(): "/(auth)" | "/(app)" | "/" | "/(app)/anomalies" | "/(auth)/login" | "/(app)/markets" | "/(auth)/register" | "/(app)/settings" | "/(app)/signals" | "/(app)/wallets" | "/(app)/wallets/[address]";
		RouteParams(): {
			"/(app)/wallets/[address]": { address: string }
		};
		LayoutParams(): {
			"/(auth)": Record<string, never>;
			"/(app)": { address?: string };
			"/": { address?: string };
			"/(app)/anomalies": Record<string, never>;
			"/(auth)/login": Record<string, never>;
			"/(app)/markets": Record<string, never>;
			"/(auth)/register": Record<string, never>;
			"/(app)/settings": Record<string, never>;
			"/(app)/signals": Record<string, never>;
			"/(app)/wallets": { address?: string };
			"/(app)/wallets/[address]": { address: string }
		};
		Pathname(): "/" | "/anomalies" | "/login" | "/markets" | "/register" | "/settings" | "/signals" | "/wallets" | `/wallets/${string}` & {};
		ResolvedPathname(): `${"" | `/${string}`}${ReturnType<AppTypes['Pathname']>}`;
		Asset(): "/favicon.svg" | string & {};
	}
}