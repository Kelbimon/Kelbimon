# Moonwatch

I built a little kingdom around my GitHub activity. The four original islands hold 2,699 contributions. The outer harbors grow with commits GitHub credits to me, starting December 22, 2026.

Each commit lights a lantern on the newest island. Every tenth commit turns a row of lights into a building or an upgrade. At 500, the keep is complete. The next commit starts another island.

[GitHub Actions](https://github.com/Kelbimon/Kelbimon/actions/workflows/moonwatch.yml) checks every six hours and on pushes to this profile. It keeps the highest visible commit count for each calendar year. Quiet days leave the town intact. Only aggregate totals are stored in the [growth record](https://github.com/Kelbimon/Kelbimon/blob/moonwatch/counts.json).

The counters use UTC. The seven-day count includes today and the six previous days. The next unlock shows how many more commits the newest island needs.

I rendered the town and construction stages in Blender. The workflow combines them with a 20-second loop, so it can run without a GPU. The [moonwatch branch](https://github.com/Kelbimon/Kelbimon/tree/moonwatch) keeps the count history, current stats and latest 60 fps AVIF with a 12 fps WebP fallback.

Water adapted from [Sierra Water by Rehan](https://patch.gg/rehan/sierra-water) under the [MIT license](Sierra-LICENSE.txt). I changed the wave timing and lighting for the four seasons and added wakes and reflections for the harbor.
