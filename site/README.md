# Moon-Lander for Blood documentation

The [builder](builder/main.blood) renders a static site with
[Blood Web](https://github.com/anomalyco/blood-web/tree/e0bcb2ca9cf91076653179434d17bd2b7ecc718e).
Its [workspace](workspace.blood) pins Blood 0.0.28 and its
[lock file](package.lock) pins the web packages separately from the framework.
Only pages with copy buttons load the Blood Web tap runtime.

## Build locally

From the repository root with Git, mise and Python 3.10+ available, run

```sh
cd site
blood_local() { mise x github:anomalyco/blood@0.0.28 -- blood "$@"; }
blood_local pkg fetch
blood_local --frozen check
blood_local --frozen lint
blood_local --frozen run lander_docs.main
python3 check.py
```

Run `pkg fetch` first to populate the local cache from the committed lock
file. Frozen commands require those packages to be present. CI checks that
fetching leaves the lock file unchanged.

The build replaces `dist/moon-lander-blood/`. Serve its parent directory
to keep the project path intact, for example with
`python3 -m http.server --bind 127.0.0.1 --directory dist 8000`.
Open [the overview](http://127.0.0.1:8000/moon-lander-blood/).

## Maintain the guides

Add tested examples to [examples/quickstart](../examples/quickstart) and load
their source from the builder. Update the [guides](builder/guides.blood)
and capability links when adding a public namespace. Keep the portable
model in the [suite](https://github.com/moonrockz/moon-lander-suite).
Check the [binding coverage](../docs/coverage.md) when changing the suite pin.

## Publish

[Blood CI](../.github/workflows/ci.yml) builds the site and verifies the
sitemap, links, assets and copyable examples. Each push to `main` publishes
the verified project directory to [GitHub Pages](https://moonrockz.github.io/moon-lander-blood/)
after all checks pass. Pull requests only run verification.

To republish without a new commit, run Blood CI on `main` with
`publish_docs` enabled. Leave it unchecked for a verification-only run.
The repository uses GitHub Actions as its Pages source.

## Artwork and licenses

The [lander mark](public/lander.svg), orbit, star field and horizon are
SVG assets. [Space Grotesk](public/space-grotesk-LICENSE.txt) comes from
`@fontsource-variable/space-grotesk` 6.0.2 (Latin, normal).
The output includes [Blood Web's license](public/blood-web-LICENSE.txt).

The [Blood mascot](public/mascot.webp) uses the
[Scala mascot](https://github.com/moonrockz/moon-lander-scala/blob/main/website/static/img/mascot.png)
as the reference for the built-in image generation tool. The generated
transparent PNG was encoded with `cwebp -q 94`.

<details>
<summary>Generation prompt</summary>

Create the Blood edition of the supplied Moon-Lander for Scala mascot for the Moonrockz documentation site. Use the reference as the character and brand model. Preserve the exuberant pink rabbit with long ears, white muzzle, white space suit, gold faceted lunar lander with jointed legs and flat feet, bold deep navy cartoon outlines and crisp high-contrast cel shading. New pose, a confident joyful wave with one gloved hand, leaning slightly to the viewer's left, the other hand at the controls. Replace the Scala logo on the central front white metal panel with one simple glossy ruby-red teardrop emblem pointing up. Add small crimson trim accents to the lander. Premium, clean, vibrant retro space-program mascot illustration. Center the full lander and rabbit in a square with slight margins, all feet and ears visible. Transparent background. No badge, stars, scenery, text, lettering, numbers, shadow on ground, or border.

</details>
