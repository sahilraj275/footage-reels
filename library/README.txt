FOOTAGE SHOT LIBRARY (user, 2026-12-05: keep every shot, a later song may match it)

- One copy of every clip we ever fetched or downloaded, sorted by theme folder:
  moon_stars, night_road_city, rain_water, sunset_sun, flowers, lamps_lights, home_window, birds_animals, trees_nature, other.
- catalog.csv (opens in Excel): what is in it, status (USED = in a delivered reel, shortlisted, candidate), which reel +
  word it was used on, size, seconds, source link, author, licence, the search words and stock tags.
- sheets/<theme>.jpg: numbered thumbnails; green label = already used in a reel. Candidates are named after the search
  that found them, so trust the picture, not the name.
- Files are hard links to input/<Song>/...: no extra disk space; deleting input/ later does not delete the library.
- Rebuild / add new clips after every reel: python engine/build_library.py  (never deletes a clip that only lives here)
- NEVER delete this folder. A USED clip can be reused, but not as the same shot in two reels in a row.
