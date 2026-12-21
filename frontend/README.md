# Frontend: @plone-collective/volto-pins

The Volto add-on lives in `packages/volto-pins`; this folder is its development workspace (generated with
Cookieplone's `frontend_addon` template). See the repository's main README for what the add-on does.

## Develop

Needs Node 22 and pnpm (through corepack), and a Plone backend with collective.pins (see below).

```
make install        # fetches Volto (version in mrs.developer.json) and installs everything
pnpm start          # Volto on http://localhost:3000, proxying to http://localhost:8080/Plone
```

To point Volto at another site: `RAZZLE_DEV_PROXY_API_PATH=http://localhost:8080/Volto pnpm start`.

Checks:

```
pnpm lint && pnpm stylelint && pnpm prettier
pnpm test           # unit tests (Vitest)
pnpm i18n           # update the translation catalogs in packages/volto-pins/locales
```

## End-to-end test

`e2e/test_volto.py` signs in, pins pages, stars, moves and sorts them on `/pinned-pages`, uses the block, and
checks that signed-out visitors see none of it. It needs a backend and Volto running:

1. In a Plone 6.2 environment with this repository installed (`pip install -e ".[test]"` at the repository root),
   create an instance and the test site, then start it on port 8080:

   ```
   mkwsgiinstance -d instance -u admin:admin
   zconsole run instance/etc/zope.conf frontend/e2e/make_site.py
   runwsgi instance/etc/zope.ini
   ```

2. Start Volto against it: `RAZZLE_DEV_PROXY_API_PATH=http://localhost:8080/Volto pnpm start`
3. `pip install playwright && playwright install chromium`, then `python frontend/e2e/test_volto.py`
   (`SCREENSHOTS=<dir>` saves screenshots along the way).

CI runs the same steps (`.github/workflows/frontend.yml`).

## Release to npm

First set the version in `packages/volto-pins/package.json` and the date in its `CHANGELOG.md`, and push that.
Then, from a clone where the workspace has been installed (`make install` in this folder), signed in to npm
(`npm login`) with an account that can publish under `@plone-collective`:

```
cd packages/volto-pins
pnpm publish --access public
```

Use `pnpm publish`, not `npm publish`: the add-on's `package.json` uses pnpm workspace versions (`workspace:*`,
`catalog:`), which pnpm replaces with real version numbers when it publishes and npm would publish as they are.
If pnpm stops because the working copy isn't clean, check `git status`; if only files from the install changed,
add `--no-git-checks`.
