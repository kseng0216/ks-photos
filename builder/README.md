# KS Lelong website builder (kslelong.pages.dev)

Daily update (找盤部):
1. `python3 builder/strip.py <full Sarawak data.json> swk <folder that holds its img/>` (same for Sabah with `sbh` when its data changes).
   Copies only photos not already in builder/img/<state>/, writes public-only builder/data/<state>.json.
2. `python3 builder/gen.py site`
3. Commit and push to main. Cloudflare Pages publishes the `site` folder automatically.

Never commit the full internal data.json (scores, evidence, notes) to this repo.
