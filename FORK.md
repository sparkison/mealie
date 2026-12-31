# sparkison/mealie fork

This fork tracks upstream [`mealie-recipes/mealie`](https://github.com/mealie-recipes/mealie) `mealie-next` and adds:

- **Custom meal plans**: named, undated plans that can be applied to a week
- **Servings saved back** to the meal plan or custom plan entry a recipe was opened from
- **Samsung Family Hub support**: `frontend/modules/legacy-browser-polyfills.ts` adds the array methods that browsers on Chromium 108 don't have. Without them the page is blank. Upstream won't support these browsers ([#9178](https://github.com/mealie-recipes/mealie/issues/9178))

Meal plan servings scale and on-the-fly shopping lists were upstreamed in [#8701](https://github.com/mealie-recipes/mealie/pull/8701). The fork's favorites filter on the recipe explorer was dropped in favour of upstream's own ([#9329](https://github.com/mealie-recipes/mealie/pull/9329)).

`sparkison` is the only long-lived branch. Every push to it runs the tests and publishes `ghcr.io/sparkison/mealie:dev` (`.github/workflows/fork-dev-build.yml`).

## Upstream sync

`.github/workflows/fork-upstream-sync.yml` runs daily (or from the Actions tab):

1. Merges upstream `mealie-next` into a `sync/upstream` branch.
2. Runs `dev/scripts/fork_migrations.py` to keep the alembic chain linear (see below).
3. Opens a PR into `sparkison` and merges it once the Fork Dev Build checks pass, which publishes a new image.

Anything that needs a person (merge conflicts, a migration chain the script doesn't recognise, failing tests) is reported in one issue labelled `upstream-sync`. The next successful sync closes it.

### Resolving a sync by hand

```sh
git switch sparkison && git pull
git fetch upstream && git merge upstream/mealie-next
python3 dev/scripts/fork_migrations.py   # after resolving conflicts, before committing
mise run py:test && mise run ui:check
git push
```

## Migrations

Upstream requires a single alembic chain whose files sort by name in chain order (`tests/unit_tests/test_alembic.py`), and existing databases are stamped somewhere along this fork's version of that chain. So:

- **Every fork migration's revision goes in `dev/scripts/fork_migrations.txt`.** Create one as usual (`mise run py:migrate -- "message"`), then add its revision there.
- **Never edit or remove a fork migration once it has been deployed**, since databases depend on it being in their history. Make new ones skip what already exists if they might overlap with upstream later.
- After merging upstream, `fork_migrations.py` restores fork migrations the merge deleted, re-points upstream's newest migration to come after a run of fork migrations that ends at the tip (so databases already past the fork migrations still run it), and renames fork files to keep the filename order. It never renames upstream files, and stops with an error on anything else.

The fork migrations (`d1e2f3a4b5c6`, `e2f3a4b5c6d7`) sit between upstream's `4395a04f7784` and `c7427796f7b6`, whose `down_revision` is edited to `e2f3a4b5c6d7`. Keep that edit if a merge ever touches it.

### When upstream adopts a fork feature

Upstream's version of a fork migration usually lands at the tip of its chain, possibly under the fork's revision id, while fork databases already ran the fork's copy earlier in the chain. Merge it by hand:

1. Take upstream's migration file, remove the fork's copy and its revision from `fork_migrations.txt`, and re-chain anything that followed it.
2. Patch upstream's file so it skips what already exists (comment it as a fork patch), since fork databases will run it again.
3. Run the merged migrations against a copy of a fork database before pushing.

`a8f3b2c1d4e5` (meal plan recipe scale, upstreamed in #8701) went through this: upstream's file is patched to skip an existing `recipe_scale` column.

## Checks upstream runs on every PR

The sync PR runs upstream's own CI, so fork code has to pass upstream's rules too. They tighten over time, and a failure here blocks every sync until it's fixed. Run `mise run py:check` and `mise run ui:check` before pushing fork code; the ones most likely to catch you out are `mise run py:semgrep` and the frontend's raw-HTML rule (use `<SafeInlineHtml>` / `<SafeMarkdown>`, never `v-html`). Under `mealie/routes/`, raise `not_found()` / `forbidden()` from `mealie/routes/_base/permissions.py` instead of `HTTPException(404 / 403)`, and declare permissions with `dependencies=[require(Perm.X)]` instead of checking `user.can_*` in a handler (upstream #8769).

## Local development

```sh
mise run setup   # dependencies
mise run py      # backend, using .env
mise run ui      # frontend
```

Use a separate database for experiments (for example `DB_ENGINE=sqlite mise run py`): once a database has run a migration this branch doesn't have, this branch can no longer start against it.
