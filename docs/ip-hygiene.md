# Re-Tekken — IP Hygiene Checklist

**Rule:** Re-Tekken is an **original** 3D arena fighting game. Inspiration = classic arena-fighter *feel* (walls, juggles, broad archetypes). Not a remake, fangame, or roster clone.

## Banned in content

Do **not** use any of the following in movelist strings, VO, art, store copy, tags, ASO, commit messages, or docs that ship with the game:

- Tekken character names or near-homophones
- Bandai Namco stage names or logos
- Famous Tekken move trademarks
- Third-party fighter likenesses, family dynasties, or “almost the same” designs
- Traced or reused Tekken (or other proprietary) meshes, animations, audio, or UI

## Allowed

- Original public names and codenames from `docs/re-tekken-roster-bible.md`
- Genre-level mood references kept **internal** (not shipped as “this is like X”)
- Clearly licensed third-party store assets / fonts / music with credits

## Review gates

1. **Art:** silhouette / color-block / select-grid tests + IP pass before public builds.
2. **Design:** move names and VO scripts checked against banned strings.
3. **Store:** no trademark stuffing in titles, subtitles, or keywords.
4. **Contributions:** quarantine and replace suspicious content — never ship “temporary” infringing placeholders.

## Credits

Ship Godot’s MIT copyright/license notice and any third-party notices in credits or docs.

Living companion to the production plan and roster bible. Update when creative freezes names or legal review adds banned strings.
