# Route inventory

The static scan suggests literal routes and links; it does not prove runtime reachability.

- [Next.js App Router](https://nextjs.org/docs/app/getting-started/project-structure): app or src/app page files; parentheses are groups, brackets parameters, @ slots. Separate handlers from screens; resolve layouts and redirects.
- [Next.js Pages Router](https://nextjs.org/docs/pages/building-your-application/routing/pages-and-layouts): index maps to the parent segment. Exclude pages/api and framework files. Test dynamic routes only with safe fixture values.
- [React Router](https://reactrouter.com/start/framework/routing): read nested routes, index, prefix and parameter scopes. The scanner only sees literals.
- [SvelteKit](https://svelte.dev/docs/kit/routing): plus-page files under routes. Review grouped and optional parameters.
- Static HTML: inventory pages and internal hrefs. If a dialog or tab is not a URL route, document it as a state.

Compare source candidates to measured links. Document unlinked routes as orphan questions (or intentional entry points, with evidence). Unobserved or out-of-scope links are not passed.
