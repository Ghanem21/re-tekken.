# Re-Tekken — Original Roster Bible

**Working title:** Re-Tekken  
**Engine:** Godot 4 (mobile 3D arena fighter)  
**Scope:** Full day-one roster — 25 original playable IDs (`C01`–`C25`)  
**IP rule:** Genre feel only. Zero Tekken character names, near-homophones, stage names, logos, or famous move trademarks.  
**Status:** Creative baseline for art, design, and engineering scaffolding  

**Art presence is first-class.** Kits without phone-readable silhouette, materials, color blocking, and select-screen punch are incomplete. Design for a new/child generation that chooses fighters by look first.

---

## Table of contents

1. [World setting](#1-world-setting)
2. [Visual system (mobile art mandate)](#2-visual-system-mobile-art-mandate)
3. [Summary table](#3-summary-table)
4. [Launch core (C01–C20)](#4-launch-core-c01c20)
5. [Boss / unlock-adjacent (C21–C23)](#5-boss--unlock-adjacent-c21c23)
6. [Secret kits (C24–C25)](#6-secret-kits-c24c25)
7. [IP hygiene notes](#7-ip-hygiene-notes)
8. [Production tracking](#8-production-tracking)

---

## 1. World setting

After a generation of proxy wars along the coastal megacities, rival harbors, alpine rail states, and desert freeholds signed the **Ringward Compact**: aggression may still be settled in public, but only inside sanctioned arenas. The Compact’s sporting arm, the **Aegis Circuit**, runs seasonal **Circuit Bouts** — bounded 3D arenas with clear walls, hard floors, and broadcast-friendly camera rails. Victory buys sponsorship, travel visas, and the right to petition the Compact Council. Defeat buys bruises and, for the reckless, exile from league cities.

This season’s prize is the **Obsidian Cup**, contested across floating piers, quarry bowls, neon markets, and sealed training vaults. Fighters are not mystics of a blood dynasty; they are dockworkers, surveyors, salvagers, engineers, couriers, and a few sanctioned experiments the league would rather not advertise. Props are allowed if they read as character fantasy, not a weapons-fighter genre shift. Non-humanoid entrants exist under strict bio-construct licenses.

Tone target: sun-bleached concrete, salt air, sponsor banners, and the thud of bodies against arena walls — classic arena-fighter *feel* with an original map and cast. Visual target: **broadcast-bright**, toyetic readability, and “I want that one” select-screen energy for younger players without sacrificing competitive clarity.

---

## 2. Visual system (mobile art mandate)

Graphics sell the roster to a new/child generation. Treat every fighter as a collectible figure and a readable competitive avatar at once.

### Non-negotiables

| Rule | Requirement |
|------|-------------|
| **Silhouette first** | Height, bulk, idle pose, and one prop/hair/plate cue must ID the fighter at ~2 cm tall on a phone select grid |
| **Color block second** | 2–3 large blocks max (base / accent / punch). No muddy mid-tones that collapse on OLED at noon glare |
| **Material contrast** | Matte cloth vs gloss plastic/metal vs soft rubber so forms pop under Mobile renderer |
| **Select-screen presence** | Unique idle micro-motion + portrait crop that still reads with UI chrome; “poster” pose for unlock/reveal |
| **Lighting that flatters** | Soft key + cool fill + thin rim; avoid pure black recesses; keep face and hands lit in fight camera |
| **Readable in motion** | Accent color trails on dashes/specials (subtle, pooled VFX); never rely on fine print logos |
| **Kid-magnet without clutter** | Bold shapes, clear “cool factor,” limited sticker noise; one hero detail kids can name |

### Godot 4 mobile look notes (shared)

- Default **Mobile** rendering; ASTC/ETC2; limited dynamic lights in-fight.
- Character materials: clearcoat or simple specular on plastics/metals; cloth uses softer roughness; emissive only as thin accent lines (battery-safe).
- Prefer **baked stage probes** + a fight-rig light triad (key/fill/rim) authored per stage; characters must still read under that triad without custom per-fighter lights.
- Portrait/select: slight ground bounce + rim so silhouettes separate from busy stage thumbs.
- Avoid purple-glow default tropes; each fighter owns a distinct hue family (see per-character blocks).

### Select-grid test

If two adjacent fighters swap places and a child cannot tell them apart in under one second, art is not done.

---

## 3. Summary table

| ID | Public name | Codename | Archetype | Hero color family |
|----|-------------|----------|-----------|-------------------|
| C01 | Calen Orth | Anchor-Ash | All-rounder | Charcoal + amber |
| C02 | Nix Marrow | Rush-Fox | Rushdown / poke | Copper + ink |
| C03 | Sera Quill | Spear-Long | Keep-out / whiff punish | Pale linen + teal edge |
| C04 | Bram Holt | Iron-Hug | Grappler | Rust iron + safety orange |
| C05 | Vesper Kade | Twin-Stance | Stance / transform | Day gold / night violet-blue |
| C06 | Ilya Voss | Mirror-Guard | Counter / parry | Cool silver + cyan glint |
| C07 | Rio Kestrel | Arc-Shot | Zoning-lite | White + electric lime |
| C08 | Duna Marek | Boulder | Heavy / power | Ochre stone + deep umber |
| C09 | Jett Solace | Sky-Reed | Acrobat / aerial | Sky cyan + cloud white |
| C10 | Penny Rook | Trick-Coin | Trickster / mix | Magenta coin + black |
| C11 | Ori Glass | Wire-Tech | Technical execution | Frost glass + circuit orange |
| C12 | Vex Ryn | Glass-Fang | Glass cannon | Bone white + arterial red |
| C13 | Thorn Bast | Bulwark | Tank / armor | Fortress green + brass |
| C14 | Skarn | Beast-Jaw | Animal / beast-style | Tar black + bone ivory |
| C15 | Mara Link | Hook-Chain | Weapon-adjacent | Harbor navy + hook chrome |
| C16 | Asha Wren | Tide-Palm | Rushdown + acrobat | Sea teal + sand |
| C17 | Rafi Sol | Ember-Crown | Heavy + all-rounder | Terracotta + sun gold |
| C18 | Yuri Fenn | Frost-Needle | Keep-out + counter | Ice blue + graphite |
| C19 | Kito Drell | Drum-Pulse | Mix + rushdown | Market yellow + drum red |
| C20 | Nara Oakes | Clay-Forge | Grappler + tank | Clay brown + forge ember |
| C21 | Halcyon Rhee | Sovereign-Veil | Boss — power / install | Slate + broadcast gold |
| C22 | Maris Quench | Depth-Coil | Boss — unique movement | Abyss teal + coil white |
| C23 | Orra Silt | Root-Judge | Boss — control / armor | Wet earth + moss |
| C24 | Echo Null | Ghost-Frame | Secret — novelty | Cyan ghost + void |
| C25 | Lot Masker | Mask-Lottery | Secret — novelty | Carnival cream + mask swap |

---

## 4. Launch core (C01–C20)

### C01 — Calen Orth

| Field | Value |
|-------|-------|
| **Codename** | Anchor-Ash |
| **Archetype** | All-rounder |
| **Playstyle** | Teach the game: balanced normals, honest launchers, no gimmicks required |
| **Signature tools** | Harbor Step; Pier Launcher; Compact Throw; Fair-Trade Counterhit; Tutorial String |
| **Lore hook** | Ex-dock enforcer turned Compact public face; fights so newcomers trust the Circuit is winnable. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Medium height, square shoulders, fists-low upright idle — the cast’s “default hero” outline |
| **Materials** | Matte work jacket, softknit undershirt, lightly scuffed boot rubber, small brushed-metal cuff tags |
| **Color blocking** | Large charcoal torso · amber shoulder stripe · warm skin highlight on face/hands |
| **Select-screen presence** | Steady breathing idle; amber stripe reads at thumbnail; poster pose: open stance, welcoming but ready |
| **Mobile lighting / look** | Friendly soft key from camera-left; amber stripe catches rim; no muddy browns — keep charcoal cool so amber pops on LCD |

---

### C02 — Nix Marrow

| Field | Value |
|-------|-------|
| **Codename** | Rush-Fox |
| **Archetype** | Rushdown / poke |
| **Playstyle** | Close the gap early and never give the screen back |
| **Signature tools** | Sprint Feint; Rib Poke; Sticky Low; Corner Pin; Dash Reset |
| **Lore hook** | Harbor courier who treated alley sprints as training; still runs matches like timed deliveries. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Lean forward-lean idle, slim limbs, hair streak as motion arrow |
| **Materials** | Stretch tech-fabric (slight sheen), rubber sole grips, matte messenger straps |
| **Color blocking** | Ink-black base · copper hair/strap streak · small white shoe flash for foot tracking |
| **Select-screen presence** | Weight-shift idle that sells speed; copper streak is the kid-readable ID; poster: mid-sprint freeze |
| **Mobile lighting / look** | Higher-contrast key; copper needs specular kiss; white shoe flash must survive downscale |

---

### C03 — Sera Quill

| Field | Value |
|-------|-------|
| **Codename** | Spear-Long |
| **Archetype** | Keep-out / whiff punish |
| **Playstyle** | Own mid-range, bait whiffs, cash counter-hits |
| **Signature tools** | Survey Kick; Long Piercer; Whiff Net; Backstep Prod; Wall Measure |
| **Lore hook** | District surveyor who maps arenas by stride; treats every match as geometry. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Tall narrow profile, long coat panels that exaggerate reach; side-on idle |
| **Materials** | Dry linen coat (matte), smooth synthetic leggings, thin lacquered survey baton prop (holstered) |
| **Color blocking** | Pale linen body · teal edge piping · graphite gloves |
| **Select-screen presence** | Minimal motion; coat hem micro-sway; teal piping frames height; poster: extended lead leg measure pose |
| **Mobile lighting / look** | Soft frontal fill so pale linen doesn’t blow out; teal edge needs crisp rim separation from bright stages |

---

### C04 — Bram Holt

| Field | Value |
|-------|-------|
| **Codename** | Iron-Hug |
| **Archetype** | Grappler |
| **Playstyle** | Walk forward, armor through pokes, end rounds with command grabs |
| **Signature tools** | Breakwater Clinch; Armor Shoulder; Okizeme Pin; Salvage Slam; Threat Walk |
| **Lore hook** | Breakwater salvage wrestler who lifts hull plates for a living — and opponents for sport. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Wide torso, short limbs vs bulk, low center of gravity; brace plates thicken the outline |
| **Materials** | Scratched plate steel (gloss chips), canvas straps, padded knuckle rubber |
| **Color blocking** | Rust-iron mass · safety-orange strap Xs · dark grease pant |
| **Select-screen presence** | Slow threat-walk idle; orange X reads instantly; poster: arms open clinch invite |
| **Mobile lighting / look** | Harder key to show plate facets; orange must stay saturated under Mobile tone-map; avoid chrome noise |

---

### C05 — Vesper Kade

| Field | Value |
|-------|-------|
| **Codename** | Twin-Stance |
| **Archetype** | Stance / transform |
| **Playstyle** | Toggle stances to rewrite buttons mid-pressure |
| **Signature tools** | Day Guard; Night Drift; Stance Cancel; Twin Switch Kick; Install Fake |
| **Lore hook** | Twin-city duelist who grew up commuting between rival boroughs — two homes, two kits. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Medium; idle morphs open-palm Day vs tucked Night crouch — two phone-readable outlines |
| **Materials** | Reversible coat: brushed gold-thread side vs velvet-matte night side; soft gloves |
| **Color blocking** | **Day:** warm gold + cream · **Night:** deep violet-blue + silver trim (swap dominates torso) |
| **Select-screen presence** | Auto-cycle Day→Night every few seconds on select; kids see “two looks in one”; poster: split lighting pose |
| **Mobile lighting / look** | Day uses warm key; Night uses cooler fill + thin silver rim; stance swap should feel like a light change, not a mesh pop |

---

### C06 — Ilya Voss

| Field | Value |
|-------|-------|
| **Codename** | Mirror-Guard |
| **Archetype** | Counter / parry |
| **Playstyle** | Absorb, reflect timing, punish greed |
| **Signature tools** | Intent Parry; Guard Break Answer; Reflect Push; Patience Low; Payday Launch |
| **Lore hook** | Former VIP-box security who learned to read telegraphs before fists. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Compact frame, hands-high ready guard, chest mirror shard as diamond cue |
| **Materials** | Brushed silver chest plate (controlled gloss), matte tactical cloth, soft polymer joints |
| **Color blocking** | Cool silver chest · slate body · cyan glint edge on plate |
| **Select-screen presence** | Guard micro-adjust idle; plate flash on select hover; poster: parry-frame freeze with cyan spark |
| **Mobile lighting / look** | Specular on plate only — keep cloth matte; cyan glint as tiny emissive strip (low intensity) for night stages |

---

### C07 — Rio Kestrel

| Field | Value |
|-------|-------|
| **Codename** | Arc-Shot |
| **Archetype** | Zoning-lite |
| **Playstyle** | Limited space control; force approaches, then convert |
| **Signature tools** | Disc Cutter; Arc Bounce; Anti-Air Fan; Approach Tax; Reload Stance |
| **Lore hook** | Ballistics hobbyist banned from league ranges, so the arena became the range. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Slim athletic; one arm extended “ready to throw”; hip disc holster widens side profile |
| **Materials** | Clean white polymer armor bits, matte stretch suit, glossy lime disc prop |
| **Color blocking** | White torso · electric lime disc/trim · dark glove accents |
| **Select-screen presence** | Disc spin idle (slow); lime disc is the toyetic hero prop; poster: throw-release silhouette |
| **Mobile lighting / look** | Bright key without clipping white; lime must stay neon-readable; disc specular ring helps tracking mid-flight |

---

### C08 — Duna Marek

| Field | Value |
|-------|-------|
| **Codename** | Boulder |
| **Archetype** | Heavy / power |
| **Playstyle** | Slow buttons, huge damage, wall carry that ends rounds |
| **Signature tools** | Quarry Drop; Fault Line; Wall Freight; Armor Stomp; Chip Avalanche |
| **Lore hook** | Quarry foreman who once stopped a slide with a shoulder — the Circuit called that tryouts. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Tallest core humanoid bulk; slab shoulders; slow sway idle — “walking cliff” |
| **Materials** | Rough stone-dust coating over hard shell, matte canvas straps, cracked enamel shoulder |
| **Color blocking** | Ochre stone mass · deep umber straps · pale dust highlights on shoulders |
| **Select-screen presence** | Grounded heavy idle; kids ID the mountain shape; poster: fist-down crater pose |
| **Mobile lighting / look** | Top-down key to sell bulk planes; keep ochre warm (not sand-camouflage into desert stages); rim separates from brown arenas |

---

### C09 — Jett Solace

| Field | Value |
|-------|-------|
| **Codename** | Sky-Reed |
| **Archetype** | Acrobat / aerial |
| **Playstyle** | Hopkicks, evasive air paths, awkward grounded timing |
| **Signature tools** | Cable Hop; Reed Kick; Air Cross; Soft Landing Mix; Wall Spring |
| **Lore hook** | Roof-runner from the cable-car wards; still fights like the ground is optional. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Smallest humanoid; long limbs; hair ribbon as motion flag; hop-ready knee bend |
| **Materials** | Lightweight nylon (soft sheen), rubber sole pads, satin ribbon |
| **Color blocking** | Sky cyan suit · cloud-white torso panel · ribbon accent (warm coral tip for contrast) |
| **Select-screen presence** | Bounce-hop idle; ribbon flutters; poster: mid-air split kick |
| **Mobile lighting / look** | Bright airy fill; cyan must not melt into skybox stages — white panel + coral tip fix readability |

---

### C10 — Penny Rook

| Field | Value |
|-------|-------|
| **Codename** | Trick-Coin |
| **Archetype** | Trickster / mix |
| **Playstyle** | High/low dense strings, stance fakes, mental stack overload |
| **Signature tools** | Coin Flip Feint; Soft-Hard String; Empty Jump Threat; Gamble Throw; Reset Grin |
| **Lore hook** | Card-sharp banned from three market halls; the arena is the only table left. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Medium-short; asymmetrical jacket flare; coin prop in fingers |
| **Materials** | Gloss magenta lacquer on jacket panels, matte black underlayers, metallic coin (hero prop) |
| **Color blocking** | Magenta big panel · black negative space · gold coin flash |
| **Select-screen presence** | Coin flip idle loop; magenta is instant kid magnet; poster: wink + coin toss |
| **Mobile lighting / look** | Specular streak across magenta lacquer; coin needs bright specular so it never disappears mid-feint |

---

### C11 — Ori Glass

| Field | Value |
|-------|-------|
| **Codename** | Wire-Tech |
| **Archetype** | Technical execution |
| **Playstyle** | Deep optional routes; simplified specials still work on mobile |
| **Signature tools** | Buffer Ladder; Precision Cancel; Wire Loop; Lab Confirm; Expert Only Route |
| **Lore hook** | Circuit lab tech who reverse-engineered cancel windows and then entered as a fighter. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Angular jacket planes, forearm cable channels, precise upright idle |
| **Materials** | Semi-clear frosted polymer panels, matte lab cloth, thin illuminated cable inlays |
| **Color blocking** | Frost glass body · circuit orange cable lines · graphite joints |
| **Select-screen presence** | Cable pulse idle (dim); orange lines draw the eye on grid; poster: HUD-hand precision pose |
| **Mobile lighting / look** | Frost panels catch soft specular; orange inlays = low emissive (readable, not bloom soup) |

---

### C12 — Vex Ryn

| Field | Value |
|-------|-------|
| **Codename** | Glass-Fang |
| **Archetype** | Glass cannon |
| **Playstyle** | Explode first or fold; weak defense, scary confirms |
| **Signature tools** | Fang Dash; Critical String; Panic Launch; No-Armor Reality; All-In Throw |
| **Lore hook** | Disgraced field medic who bets every round on one clean finish. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Narrow torso, aggressive forward lean, sharp collar points |
| **Materials** | Bone-white hard shell (gloss), soft red medical-tape wraps, matte black under |
| **Color blocking** | Bone white mass · arterial red wraps · black negative cutouts |
| **Select-screen presence** | Tension idle (micro shake); high-contrast read; poster: all-in dash freeze |
| **Mobile lighting / look** | Hard key for “dangerous toy”; red wraps must stay saturated; avoid pink wash |

---

### C13 — Thorn Bast

| Field | Value |
|-------|-------|
| **Codename** | Bulwark |
| **Archetype** | Tank / armor |
| **Playstyle** | Chip, absorb, advance behind armor windows |
| **Signature tools** | Plate Guard; Chip March; Absorb Shoulder; Siege Low; Fortify Install |
| **Lore hook** | Siege engineer who wears living practice plating into sanctioned bouts. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Wide plated torso, forearm shells, squat “absorb” stance |
| **Materials** | Painted fortress plating (semi-matte), brass rivets, rubber seal gaskets |
| **Color blocking** | Fortress green plates · brass rivet dots · dark seal undersuit |
| **Select-screen presence** | Plate settle idle; green tank shape is unmistakable; poster: braced shield-arms |
| **Mobile lighting / look** | Soft broad key so plates read as volumes; brass catches rim sparks; green distinct from Thorn vs stage foliage |

---

### C14 — Skarn

| Field | Value |
|-------|-------|
| **Codename** | Beast-Jaw |
| **Archetype** | Animal / beast-style |
| **Playstyle** | Lunge pressure, bite throws, awkward hurtbox that breaks human spacing |
| **Signature tools** | Jaw Lunge; Beast Low; Maul Throw; Rear Kick; Rage Pant |
| **Lore hook** | Sanctioned bio-construct licensed for the Circuit — proof the Compact’s rules bend for ratings. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Non-humanoid; heavy jaw/head mass, short torso, digitigrade lean — unique grid outline |
| **Materials** | Matte tar hide, ivory enamel teeth/claws, wet-look nose/eye accents |
| **Color blocking** | Tar black body · bone ivory jaw/claws · single amber eye lights |
| **Select-screen presence** | Jaw pant idle; kids pick “the monster”; poster: roar with ivory teeth flare |
| **Mobile lighting / look** | Rim is mandatory (black-on-dark stages); ivory teeth are the readability anchor; amber eyes low emissive |

---

### C15 — Mara Link

| Field | Value |
|-------|-------|
| **Codename** | Hook-Chain |
| **Archetype** | Weapon-adjacent |
| **Playstyle** | Prop extends range and grab fantasy without becoming a weapons fighter |
| **Signature tools** | Hook Snag; Chain Sweep; Reel-In Throw; Prop Feint; Dockyard Mid |
| **Lore hook** | Cargo handler who kept the hook after the docks automated — now it’s part of the kit. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Medium; retractable cargo hook on dominant arm thickens side profile |
| **Materials** | Harbor navy canvas, chrome hook (gloss), chain links with soft metal roughness |
| **Color blocking** | Navy body · chrome hook · hazard-yellow cuff band |
| **Select-screen presence** | Hook retract/extend idle tease; chrome + yellow = toyetic; poster: hook snag pose |
| **Mobile lighting / look** | Chrome specular hotspot tracks the prop; yellow cuff survives thumbnail; navy cool against warm docks |

---

### C16 — Asha Wren

| Field | Value |
|-------|-------|
| **Codename** | Tide-Palm |
| **Archetype** | Rushdown + acrobat (blend) |
| **Playstyle** | Wet-footing pressure: quick advances with hop escapes |
| **Signature tools** | Monsoon Palm; Tide Hop; Salt Low; Surf Dash; Spray Reset |
| **Lore hook** | Monsoon-coast kickboxer who trained on flooded piers where footing lies. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Athletic medium; open-palm idle; wrap trails on forearms |
| **Materials** | Soft cotton wraps, satin sheen sash, rubber foot wraps |
| **Color blocking** | Sea teal wraps · sand torso · white splash accents |
| **Select-screen presence** | Palm-circle idle; teal/sand vacation-poster energy for kids; poster: spray-kick freeze |
| **Mobile lighting / look** | Wet specular on wraps (subtle); keep teal vivid vs blue stages via sand torso contrast |

---

### C17 — Rafi Sol

| Field | Value |
|-------|-------|
| **Codename** | Ember-Crown |
| **Archetype** | Heavy + all-rounder (blend) |
| **Playstyle** | Big buttons with enough normals to stay honest — pilgrimage power |
| **Signature tools** | Ember March; Crown Elbow; Heat Check; Dust Launch; Pilgrim Throw |
| **Lore hook** | Glass-desert pilgrimage fighter who entered the Cup to fund a water route home. |

**Visual direction**

| Layer | Spec |
|-------|-------|
| **Silhouette** | Broad shoulders; cloak collar reads as “crown” from front; solid plant idle |
| **Materials** | Woven terracotta cloth, sun-metal collar plates, dusty matte boots |
| **Color blocking** | Terracotta cloak · sun-gold collar · deep shadow sash |
| **Select-screen presence** | Cloak breathe idle; gold collar = royalty toy read; poster: elbow crown strike |
| **Mobile lighting / look** | Warm key; gold collar specular; terracotta must not merge with desert stage — sash provides dark separator |

---

### C18 — Yuri Fenn

| Field | Value |
|-------|-------|
| **Codename** | Frost-Needle |
| **Archetype** | Keep-out + counter (blend) |
| **Playstyle** | Long pokes into parry-adjacent answers; cold tempo |
| **Signature tools** | Needle Jab; Rail Kick; Frost Parry; Chill Low; Measure Step |
| **Lore hook** | Alpine rail guard who learned spacing on icy platforms with no room for mistakes. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Tall-slim, needle-straight posture, minimal idle motion |
| **Materials** | Smooth ice-coat polymer, graphite matte pants, frosted visor strip |
| **Color blocking** | Ice blue coat · graphite legs · white needle-line trim |
| **Select-screen presence** | Near-still idle (discipline fantasy); clean fashion-poster crop; poster: extended needle jab |
| **Mobile lighting / look** | Cool fill; avoid blue crush — white trim + graphite keep value contrast; thin rim on visor |

---

### C19 — Kito Drell

| Field | Value |
|-------|-------|
| **Codename** | Drum-Pulse |
| **Archetype** | Mix + rushdown (blend) |
| **Playstyle** | Rhythm-gated strings — hit on the pulse or eat the fake |
| **Signature tools** | Pulse String; Offbeat Low; Market Dash; Drum Throw; Tempo Switch |
| **Lore hook** | Market-square percussion fighter; the crowd’s clap is half the toolkit. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Compact muscular; drum-pad bracers widen forearms; bounce idle |
| **Materials** | Soft pad rubber, woven market vest, glossy drum faces |
| **Color blocking** | Market yellow vest · drum red pads · charcoal base |
| **Select-screen presence** | Beat-bounce idle synced to menu bed (if available); loud kid colors; poster: mid-hit drum flourish |
| **Mobile lighting / look** | Bright festive key; yellow/red must stay candy-clear; pad gloss shows “toy instrument” |

---

### C20 — Nara Oakes

| Field | Value |
|-------|-------|
| **Codename** | Clay-Forge |
| **Archetype** | Grappler + tank (blend) |
| **Playstyle** | Armor into clinches; foundry pressure that never leaves midrange |
| **Signature tools** | Forge Clinch; Clay Armor; Anvil Mid; Slag Low; Guild Slam |
| **Lore hook** | Foundry guild champion who settles contract disputes the Compact way — in the ring. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Heavy hips/shoulders, apron flare, hammer-fist idle |
| **Materials** | Heat-stained leather apron, clay-dust skin/armor mix, ember-glass cuff gems |
| **Color blocking** | Clay brown apron · forge-ember cuff glow · soot-black sleeves |
| **Select-screen presence** | Heat-shimmer idle (subtle VFX); sturdy craft fantasy; poster: clinch lift |
| **Mobile lighting / look** | Warm industrial key; ember cuffs low emissive; brown needs soot sleeves so stages don’t eat the silhouette |

---

## 5. Boss / unlock-adjacent (C21–C23)

Stronger kits; unlock or mirror rules without permanent DLC gating. Art bar is higher: bosses must feel like “final poster” characters.

### C21 — Halcyon Rhee

| Field | Value |
|-------|-------|
| **Codename** | Sovereign-Veil |
| **Archetype** | Boss — power / install |
| **Playstyle** | Metered install flips expected ranges; scary once the veil drops |
| **Signature tools** | Veil Install; Commissioner’s Tax; Soft Lock Mid; Decree Throw; Broadcast Finish |
| **Lore hook** | Compromised Circuit commissioner who still enters the Cup to remind fighters who owns the calendar. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Tall executive coat + half-veil cape; commanding stillness |
| **Materials** | Slate suiting (matte), broadcast-gold filigree (gloss), sheer veil fabric |
| **Color blocking** | Slate body · broadcast gold veil trim · white shirt flash at collar |
| **Select-screen presence** | Almost no idle motion (power); gold trim screams boss; unlock poster: veil drop + install flare |
| **Mobile lighting / look** | Studio portrait triad; gold filigree specular; install state adds controlled gold rim (not full-screen bloom) |

---

### C22 — Maris Quench

| Field | Value |
|-------|-------|
| **Codename** | Depth-Coil |
| **Archetype** | Boss — unique movement |
| **Playstyle** | Pressure-coil dashes and delayed rise movement that breaks standard spacing |
| **Signature tools** | Coil Dash; Delayed Breach; Pressure Grab; Ballast Low; Depth Reset |
| **Lore hook** | Submersible pilot who trained in flooded dry docks; movement looks illegal until you read the coils. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Streamlined dive torso, calf coil packs, horizontal “swim” idle lean |
| **Materials** | Wet-suit rubber, white ceramic coil rings, glass viewport chest inset |
| **Color blocking** | Abyss teal suit · coil white rings · pale viewport |
| **Select-screen presence** | Coil breathe/spin idle; rings read as gadget toy; poster: breach-exit splash pose |
| **Mobile lighting / look** | Cool underwater-adjacent fill even on dry stages; white coils are tracking marks mid-dash; wet specular controlled |

---

### C23 — Orra Silt

| Field | Value |
|-------|-------|
| **Codename** | Root-Judge |
| **Archetype** | Boss — control / armor |
| **Playstyle** | Soft locks, armor, and space denial — shrink the option tree |
| **Signature tools** | Root Bind; Silt Armor; Judgment Mid; Slow Bloom; Compact Seal |
| **Lore hook** | Compact treaty elder who treats every bout as a hearing — and every opponent as a defendant. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Broad elder base, rooted stance, drapes widen footprint — hardest outline to rush “past” |
| **Materials** | Wet-earth ceramic plating, moss flocking, matte rope seals |
| **Color blocking** | Wet earth body · moss green drape · bone seal charms |
| **Select-screen presence** | Slow root-growth idle at feet; elder gravity; poster: judgment palm with moss bloom |
| **Mobile lighting / look** | Soft top light; moss needs value pop vs brown; bone charms catch rim so silhouette stays sacred, not muddy |

---

## 6. Secret kits (C24–C25)

High novelty; still original. Unlock art should feel like a rumor come true.

### C24 — Echo Null

| Field | Value |
|-------|-------|
| **Codename** | Ghost-Frame |
| **Archetype** | Secret — novelty rules |
| **Playstyle** | Leaves punishable afterimages; delayed hitboxes and ghost steps |
| **Signature tools** | Echo Step; Afterimage Hit; Null Throw; Desync Feint; Replay Launch |
| **Lore hook** | Experimental replay fighter built from Circuit broadcast latency research — the lab swears it’s “just software.” |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Double-outline idle (afterimage mesh offset); humanoid but “wrong” |
| **Materials** | Semi-translucent shell, scanline emissive veins, void-matte joints |
| **Color blocking** | Cyan ghost body · void black cuts · white scan ticks |
| **Select-screen presence** | Desync flicker idle; unlock feel = glitch toy; poster: stacked afterimage trail |
| **Mobile lighting / look** | Transparency budgeted; cyan emissive thin; always a solid void core so fight camera never loses the body |

---

### C25 — Lot Masker

| Field | Value |
|-------|-------|
| **Codename** | Mask-Lottery |
| **Archetype** | Secret — novelty rules |
| **Playstyle** | Each round draws a mask rule that tweaks movelist weights (bounded, not pure chaos) |
| **Signature tools** | Mask Draw; Carnival Mix; Lottery Throw; Crowd Buff; Curtain Call |
| **Lore hook** | Unlicensed carnival duelist the Circuit keeps “secret” because fans already know the rumor. |

**Visual direction**

| Layer | Spec |
|-------|------|
| **Silhouette** | Carnival coat flare, oversized interchangeable mask, theatrical wide stance |
| **Materials** | Cream brocade (soft sheen), lacquer mask (swappable albedo), satin cape lining |
| **Color blocking** | Carnival cream coat · **mask color changes per round rule** · lining flash (hot pink or teal — pick one lining, vary mask) |
| **Select-screen presence** | Mask-swap teaser idle; maximum kid theater; poster: curtain reveal with three mask options |
| **Mobile lighting / look** | Stage-spot key; mask lacquer always highest specular so the “draw” is readable; cream stays clean, not parchment-mud |

---

## 7. IP hygiene notes

- **Public names and codenames in this bible are original.** Do not remap them onto third-party fighter rosters in docs, art briefs, or commit messages.
- **Banned in content:** Tekken character names, near-homophones, Bandai Namco stage names, and famous Tekken move trademarks (in movelist strings, VO, store copy, or tags).
- **Inspiration ceiling:** classic 3D *arena fighter feel* (walls, juggles, broad archetypes) — not character likeness, family dynasties, or move clones.
- **Art reviews:** silhouette, color-block, and select-grid tests are mandatory IP + readability gates before public builds; moodboards stay genre-level and internal.
- Living checklist target (engineering plan): `docs/ip-hygiene.md` in the game repo when scaffolding begins.

---

## 8. Production tracking

| Bucket | IDs | Notes |
|--------|-----|-------|
| Launch core | C01–C20 | Selectable in arcade/versus when full roster is claimed |
| Boss / unlock-adjacent | C21–C23 | Stronger kits; unlock/mirror — not forever DLC-gated; higher art bar |
| Secret | C24–C25 | Novelty rules + unlock poster moments; still original IP |
| Stable engineering IDs | `c01`…`c25` | Folder and resource keys follow plan; public names may localize later |

**Wave polish (from production plan):** Wave A = C01–C08 · Wave B = C09–C16 · Wave C = C17–C25  

**Art exit per character (scaffold → ship):** graybox silhouette → color-block pass → material pass → select idle + portrait → fight-camera triad check on mid-tier Android.

Creative owns public naming and visual direction; engineering owns ID stability. Update this bible when a public name or hero color freezes for VO/art; keep codenames for git and spreadsheets.

---

*End of roster bible. Companion to `docs/re-tekken-production-plan.md`.*
