# PROJECT SYNTHESIS — revision J, final state

**This document gathers every settled figure of the project**, discipline by discipline, in
the notation of the annex. It is meant to be read **alongside** *Annex — glossary, formulas,
units and conventions*: each section points to the annex paragraph that defines the quantities
it uses, gives their formula and their unit. A reader new to the field should start with annex
§1 ("the ten ideas"), then come back here.

**Notation.** As in the annex, subscripts are written inline, with no special typography:
`Cz` reads "C sub z", `Clβ` "C sub l beta", `xcg` "x sub cg".

> **A note on symbols.** This translation keeps the project's own symbols, which follow French
> aerodynamic convention: `Cz` is the lift coefficient (`CL` in English usage) and `Cx` the
> drag coefficient (`CD`). They are kept unchanged because they are what the OpenFOAM
> post-processing actually prints and what every French document of the file uses — renaming
> them here would break the correspondence. Numbers use the English convention: a period for
> the decimal separator, a comma for thousands.

**Status of this document.** It contains **settled** values only. Intermediate figures,
abandoned options and errors corrected along the way live in the campaign documents, which
keep their value as a logbook. Where it contradicts an earlier document, this one and
*Reference rev J — definitive synthesis* prevail. **The annex was aligned on these values on
30/11**; §18 says on what.

Configuration described: **revision J — direct nozzle, mixed lay-up, reflective lining of the
rear bay, stainless lip ring, yaw gyro.**

---

## 1. Identity card — the fifteen figures to remember

| | value | → annex |
|---|---|---|
| length / span / height | **1,998 / 1,400 / 485 mm** | §3.1 |
| reference area `S` | **0.878 m²** | §5 |
| aspect ratio `A` | **2.23** | §3.1 |
| reference chord `c` (MAC) | **0.7196 m** | §5 |
| turbine | **KingTech K-142G4**, 140 N nominal | §3.5 |
| mass, saddle full / cells full | **9,914 / 13,227 g** | §15 |
| centre of gravity `xcg`, saddle full | **1,256.4 mm** | §3.4 |
| neutral point `xF` | **1,306.6 mm** | §8 |
| static margin `SM` | **6.97 % of MAC** | §8 |
| installed thrust at 50 / 104 m/s | **111.3 / 79.5 N** | §10 |
| maximum speed `Vmax` | **103 m/s · 371 km/h** | §9 |
| trimmed stall `Vs` | **57 / 63 / 69 km/h** | §9 |
| sustained turn at 130 km/h | **4.01 g, radius 34 m** | §9 |
| Dutch roll damping `ζ` | **0.081 to 0.110** (criterion 0.08) | §14 |
| flutter speed | **491 m/s, i.e. 4.8 × `Vmax`** | §13 |

**Status: external shape frozen, every analysis item closed.** No remaining calculation can
force a redesign.

---

## 2. The three conventions without which everything reads wrong

→ **annex §2** for the full conventions, **§7** for moment transfer.

**2.1 The axis system.** `x` from the nose towards the nozzle, 0 to 2,000 mm; `y` to the
right, ±700 mm; `z` upwards, **zero on the turbine axis**. Every dimension in the file refers
to it. This is not the classical flight-mechanics frame, but the moment coefficients are still
given in the usual flight-mechanics sign convention.

**2.2 The moment reference point.** The CFD gives moments at **`xref` = 1,191.5 mm**,
inherited from revision D. The real centre of gravity is at **1,256.4 mm**. Every raw `Cm`
must therefore be transferred:

> `Cm(xcg) = Cm(xref) + CN · (xcg − xref) / c` = `Cm(1191.5) + 0.0902 · CN`

The gap between the two points is worth **9.02 % of MAC in static margin**: more than the
margin itself. Two traps come with it, both met for real: **`Cmδ` is not invariant** (it goes
from +0.0104 to +0.0084 per degree between the two points, a 20 % shift), and **`Clβ` must be
transferred in `z`**, the CG sitting 10.6 mm below the calculation axis.

**2.3 The sign of the net force.**

> **net force = drag − installed thrust**, positive rearwards

Negative, thrust is left over; zero, that is the definition of `Vmax`; positive, the aircraft
decelerates. **The +1.9 N measured at 104 m/s is therefore excess drag**: 104 m/s is above the
maximum speed, which is 103 m/s. Reading this sign the wrong way round is what had 105 m/s
announced for three days.

---

## 3. Geometry — frozen

→ **annex §3.1** for shape vocabulary, **§5** for reference quantities.

| | value |
|---|---|
| overall length | **1,998 mm** |
| span `b` | **1,400 mm** (y ±700) |
| overall height | **485 mm** *(measured on the model)* |
| reference area `S` | **0.878 m² = 87.8 dm²** |
| aspect ratio `A = b²/S` | **2.23** |
| mean aerodynamic chord `c` | **719.6 mm**, MAC leading edge at **1,093.4 mm** |
| envelope volume | **59.82 L** |

**Delta wing.** Leading-edge sweep `Λ` **50°**, root chord on the centreline 1,044 mm, tip
chord 210 mm (taper ratio `λ` = 0.20), trailing edge at x 1,813. NACA section at **9 %
thickness**, tapering below y 180. **Anhedral `Γ` 6°**, root at z −20. Leading-edge root
extension (LERX) apex at x 480, junction with the leading edge at y 180 — it is what gives
**no `Cz` maximum before 21°**. Elevons hinged at **78 % chord**, from y 130 to 686, in two
segments per half-wing, hence four servos.

**Twin fins.** 15 dm² total, cant 20°, height 360 mm, chord 302 at the root and 115 at the
tip, sweep 45°, root at x 1,480, y ±90. **Rudders are required**: they are how the yaw gyro
acts (§10).

**Faired caret inlet.** Lip at x 648, planform sweep 50°, profile sweep 18°, mouth
**3,409 mm² geometric / 3,130 mm² actually open** per side. The inner edge of the bore cuts
**into the skin** (−4 mm at the lip, −24 mm at x 840); cowl protrusion 39 mm. Duct lateral
offset 75 mm, maximum bend slope 11.3°.

**Direct nozzle.** Ø52 at the jet plane (x 1,610) → Ø53 at the base (x 2,000), length 390 mm,
**base annulus 72.6 cm²**.

**Bay vents.** Three flush slots with a 14 mm hood, back at 9°, mouths
672 + 672 + 912 = **22.6 cm²**.

**Checks on the frozen model**: 57,476 triangles, watertight, 1 connected component, 1 void
region, **6 continuous free air paths out of 6**.

### Reference quantities — fixed for the whole file

| symbol | name | value | → annex |
|---|---|---|---|
| `S` | reference area | 0.878 m² | §5, §6 |
| `b` | span | 1.400 m | §5, §6 |
| `c` | mean aerodynamic chord | 0.7196 m | §5, §6 |
| `xref` | moment reference point | 1.1915 m | §7 |
| `xcg` | centre of gravity, saddle full | **1.2564 m** | §8 |
| `zcg` | height of the centre of gravity | **−0.0106 m** | §7 |
| `xF` | neutral point | 1.3066 m | §8 |
| `ρ` | air density | 1.225 kg/m³ | §16 |

---

## 4. Clean aerodynamics — measured

→ **annex §6** for coefficient definitions, **§6.2** for the derivatives.

**Polar at 50 m/s**, seven angles of attack computed, moments at the reference point:

| `α` | 0° | 6° | 9° | 12° | 18° | 21° |
|---|---|---|---|---|---|---|
| `Cz` | 0.009 | 0.297 | 0.454 | 0.602 | 0.809 | 0.871 |
| `Cx` | 0.016 | 0.027 | 0.051 | 0.093 | 0.234 | 0.305 |
| L/D `Cz/Cx` | 0.6 | **10.9** | 8.9 | 6.5 | 3.5 | 2.9 |
| `Cm` at 1,191.5 | −0.009 | −0.049 | −0.077 | −0.102 | −0.137 | −0.140 |
| `DC60` | 0.089 | 0.167 | 0.166 | 0.207 | 0.132 | **0.383** |

**No `Cz` maximum before 21°, and `dCm/dα` stays negative everywhere up to 18°**: the aircraft
is stable in pitch across its whole envelope. *(The 15° point was under-converged and was never
re-run; it is excluded.)* Lift slope `Czα` = +2.98/rad, `Cmα` = −0.18/rad.

Induced drag dominates from 9° angle of attack onwards — a direct consequence of an aspect
ratio of 2.23 — and it is what caps the lift-to-drag ratio at 10.9.

### Sideslip — three angles of attack measured at β 8°

| | `α` 3° | `α` 8° | `α` 14° |
|---|---|---|---|
| `Cz` | 0.157 | 0.403 | 0.677 |
| `Clβ` /rad | −0.0120 | −0.0332 | **−0.0607** |
| `Cnβ` /rad | +0.1656 | +0.1600 | **+0.1106** |
| `DC60` | 0.235 | 0.248 | 0.270 |

**`Cyβ` = −0.693/rad**, measured and confirmed by the transfer of `Cnβ` (−0.695).

**`Cnβ` holds up to 8° then collapses**: −0.0011 per degree from 3 to 8°, **−0.0082 per degree
from 8 to 14°**. This is the fin being masked by the fuselage and the wing at high angle of
attack, and it is **the sizing constraint behind the whole of §10**. `Clβ` at zero lift is
+0.0015/rad raw, i.e. zero; transferred in `z` to the real CG, **−0.0038**.

### Elevons

| | at the reference point | **at the real CG** |
|---|---|---|
| `Cmδ` per degree | +0.0104 | **+0.0084** |
| `Czδ` per degree | −0.0219 | −0.0219 *(invariant)* |

Trim-drag law, fitted on a single measured deflection: **`ΔCx_trim` = 9.2·10⁻⁵ · δ²**.

---

## 5. Neutral point, static margin, trimmed polar

→ **annex §8**.

> `xF = xref − c · (dCm/dα)/(dCN/dα)` · `SM = (xF − xcg)/c` · `δ = −Cm(xcg)/Cmδ`

**Neutral point `xF` = 1,306.6 mm**, fitted over 0-12°. The **local** neutral point per segment
is 1,306 mm (0-12°), 1,299 mm (12-18°) and **1,218 mm** (18-21°). That abrupt 81 mm forward
shift is **pitch-up**: the primary reason for the 18° ceiling, the second being `DC60` at 0.383.

**Trimmed polar, cells empty, `xcg` 1,256.4:**

| `α` | clean `Cz` | elevon `δ` | **trimmed `Cz`** | trim drag |
|---|---|---|---|---|
| 6° | 0.297 | **2.6°** | 0.240 | 0.8 N |
| 9° | 0.454 | **4.2°** | 0.362 | **2.2 N** |
| 12° | 0.602 | 5.6° | 0.479 | 3.9 N |
| **18°** | 0.809 | **7.2°** | **0.651** | 6.4 N |
| 21° | 0.871 | 6.6° | **0.725** | 5.5 N |

**Cells full, `xcg` 1,228.9**: with the CG 28 mm further forward, trim costs twice as much —
**10.0° at 18°** for 12.5 N, and a maximum trimmed `Cz` of 0.654.

**0.38° of elevon per degree of angle of attack.** Trim drag in cruise is **2.2 N, i.e. 10 % of
the external zero-lift drag** — not the 7.9 N measured at 8° of deflection, the law being
quadratic: (8/4.2)² = 3.6.

**Trimming costs 18 % of lift.** That is the whole gap between the clean polar, which is what
the CFD produces, and the trimmed polar, which is what the aircraft actually does.

---

## 6. Masses, balance, inertias

→ **annex §15** for inertias, **§3.4** for balance.

| configuration | mass | `xcg` | `SM` | `zcg` | limit `n` | `T/W` |
|---|---|---|---|---|---|---|
| empty | 8,563 g | 1,257.7 | 6.80 % | −14.5 | — | — |
| **saddle full, cells empty** | **9,914 g** | **1,256.4** | **6.97 %** | −10.6 | **10.3 g** | **1.15** |
| cells at 50 % | 11,571 g | 1,240.7 | 9.16 % | — | 8.8 g | 0.99 |
| cells full | 13,227 g | 1,228.9 | 10.79 % | −18.4 | 7.7 g | 0.86 |

**Usable CG range 1,220 to 1,270 mm. The 5 % margin floor is reached at `xcg` = 1,270.6 mm,
i.e. 14.2 mm of travel left.** The CG **moves aft by 28 mm** as the cells empty: **the minimum
margin is at the end of the flight**, not at take-off. Lateral CG −1.5 mm.

**Inertias**, corrected for the mixed lay-up:

| | saddle full | cells full |
|---|---|---|
| `Ixx` (roll) | **0.214** | **0.378** |
| `Iyy` (pitch) | 1.550 | 1.615 |
| `Izz` (yaw) | 1.704 | 1.926 |
| `Ixz` (product) | +0.028 | +0.035 |

in kg·m². `Ixx` is **17 to 27 % lower** than with a uniform D2 lay-up: the 301 g removed are
all outboard of y 340, hence on a long arm, and inertia depends on the **square** of the
distance to the axis.

**Voxel clash check at a 4 mm pitch over 52 items: 313,009 voxels, zero undeclared
interference, zero item outside the envelope.**

**The 52 installed items weigh 5,807 g**: propulsion 1,915, structure 978, landing gear 940,
avionics 787, fuel system 582, servos 360, intake 245. The rest of the empty mass, **2,756 g**,
is the lay-up: 528 g per wing panel, 1,108 g of fuselage skin, 250 g of fins, 300 g of finish.

**Gyro**: PowerBox iGyro SAT II, 7 g, 20 × 20 × 8 mm, installed at x 620-640, y 0, z +30 to
+38, plugged into the SR2 already on the parts list. The 7 g placed at x 630 move the CG
**forward** by 0.6 mm: it is the only item in the file whose addition improves the balance.

---

## 7. Fuel

→ **annex §3.9** for "the saddle" and "the cells".

| | gross | **usable** | mass | endurance alone |
|---|---|---|---|---|
| saddle tank | 1,853 cm³ | **1.67 L** | 1,351 g | **3.1 min** |
| leading-edge cells, y 118-340 | 4,648 cm³ | **4.09 L** | 3,313 g | 7.5 min |
| **total** | | **5.76 L** | **4,664 g** | **10.6 min** |

**1.67 L is 3.1 minutes: the wing cells are not optional.** Their span stops at y 340 rather
than y 420 — this costs 1.8 min of endurance and saves **56 % of the added roll inertia**.
Consumption 440 g/min.

**Mandatory feed order**: cells → saddle (collector) → header tank → engine.

---

## 8. Propulsion and air intake

→ **annex §10** for all formulas, **§3.5** for the vocabulary.

**KingTech K-142G4**: 140 N nominal, 1,300 g, Ø92 × 235 mm, 440 g/min, EGT max 750 °C.

| | value |
|---|---|
| air mass flow `ṁ_air` | **0.322 kg/s** |
| gas mass flow at the jet `ṁ_jet` | **0.3293 kg/s** |
| compressor face | Ø82 at x 1,375, 5,280.4 mm² |
| jet plane | Ø52 at x 1,610, 2,123.5 mm² |
| jet speed / temperature / Mach | **416.3 m/s**, 947.8 K static, **Mach 0.69** |
| **gross thrust** `ṁ_jet · V_jet` | **137.1 N** |

### Installed balance, at the two measured speeds

| | 50 m/s | 104 m/s |
|---|---|---|
| ram drag `ṁ_air · V∞` | 16.1 N | **33.5 N** |
| thrust on the engine faces | 121 N | 103.6 N |
| internal drag | 15.9 N | 24 N |
| **installed thrust** | **111.3 N** | **79.5 N** |
| external drag `Cx · q · S` | 20.4 N | 81.4 N |
| **net force** | **−90.8 N** | **+1.9 N** |

**The whole thrust gap between the two speeds is ram drag.** Going from the ejector to the
direct nozzle returned **21 N of internal drag** (37.0 → 15.9) and took installed thrust from
86.2 to 111 N. `q` is 1,531 Pa at 50 m/s and **6,625 Pa at 104 m/s**: 4.3 times more.

### Air intake — validated, with one operating limit

| | 50 m/s | **104 m/s** |
|---|---|---|
| mass-flow ratio `A_capture/A_mouth` | 0.74 | **0.40** |
| **`DC60`, mean field** | **0.092** | **0.229** |
| `DC60`, instantaneous | 0.091 ± 0.002 | **0.234 ± 0.030** |
| reverse flow on the fuselage side | none | **4.8 cm²** |
| mean / maximum swirl | 3.4° / 23.6° | 4.1° / 23.8° |
| total-pressure loss, inlet → face | 581 Pa | 929 Pa |

**The mouth is too large for the mass flow at high speed**: 21.5 cm² out of 34.1 spill at
104 m/s, and the streamtube has to turn through some fifty degrees around a 1 mm edge, where it
separates. Law fitted on two points: `DC60 ≈ 0.403 · spillage − 0.013`.

**The whole manoeuvring envelope is clean** — degradation only starts beyond **70 m/s** — and
the performance cost is only **1 to 3 N**. Surge-risk threshold: 0.30; the worst measured point
stays at 0.229. **Swirl is not an issue**: the 23.6° maximum is present at the cleanest point,
so it is uncorrelated with `DC60`.

**Possible remedy, purely internal**: take the internal lip radius from 3 to 6-8 mm on the
fuselage side. **Do not reduce the mouth** — that would unfreeze the external shape.

---

## 9. Performance

→ **annex §9**.

> `Vs = √(2mg/(ρ·S·Cz_max))` using the **trimmed** `Cz_max` · `n = Cz·q·S/(mg)` ·
> `R = V²/(g·√(n²−1))`

| | value |
|---|---|
| **`Vmax` in level flight** | **103 m/s · 371 km/h** (102.6 trimmed) |
| vertical dive, full / half / idle throttle | 147 / 128 / **114 m/s** |
| **trimmed stall `Vs`** | **57 / 63 / 69 km/h** |
| wing loading `m/S` | 112.9 to 150.6 g/dm² |
| `T/W` | 1.15 / 0.99 / 0.86 |
| endurance | 3.1 / 6.8 / **10.6 min** |

**There is no thrust reserve at the fast end**: the net force is zero at 103 m/s.

**Sustained turn**, trim drag included:

| | 108 km/h | **130 km/h** | 180 km/h |
|---|---|---|---|
| **cells empty** | 3.20 g / 30 m | **4.01 g / 34 m** | 6.15 g / 42 m |
| cells at 50 % | 2.57 g / 39 m | 3.23 g / 43 m | 4.94 g / 53 m |
| cells full | 2.15 g / 48 m | 2.70 g / 53 m | 4.13 g / 64 m |

**The 40 m turn radius that had blocked the project since revision C is beaten in trimmed
flight** — but the 34 m figure is an **end-of-flight** performance, cells empty.

---

## 10. Flight mechanics — the item that makes the gyro mandatory

→ **annex §14** for the four-state model and how to read the modes.

**Measured** derivatives: `Clβ`, `Cnβ` (three angles of attack), `Cyβ`. Damping derivatives
**calibrated** then frozen: `Clp` −0.2195, `Cnr` −0.1000, `Clr` +0.0325, `Cnp` −0.020. Three
targets were fitted; the fourth — the doubling time of the spiral mode — came out right without
being forced, which is the only consistency check available.

### Dutch roll — criterion `ζ ≥ 0.08`

| state | `Vs` | 1.3 `Vs` | **1.4 `Vs`** |
|---|---|---|---|
| cells empty | 57 km/h | 74 km/h → **0.103** | 80 km/h → **0.110** |
| cells at 50 % | 63 km/h | 82 km/h → **0.089** | 89 km/h → **0.096** |
| cells full | 69 km/h | 90 km/h → **0.081** | 97 km/h → **0.087** |

1.3 `Vs` just scrapes past the criterion, but **the instruction remains 1.4 `Vs`**: 0.081 beats
the criterion by only 1 %, less than the uncertainty on the four calibrated derivatives.
Frequency ≈ 1.4 Hz. `|φ/β|` is **0.93 to 1.09** at 1.4 `Vs`: the wing rocking **will be
visible**.

**Adding fin area is counterproductive**: +50 % of area *lowers* `ζ` from 0.078 to 0.073,
because the added area raises `Cnβ`, and therefore the natural frequency, faster than it raises
damping. **A yaw damper is the only remedy**: `ΔCnr` = −0.05 brings `ζ` to 0.104, which calls
for **≈ 6° of rudder per rad/s** — a modest gain, well within reach of the installed gyro.

The same gyro also protects the fin root in a dive: β 8° at 104 m/s is equivalent to β 4° at
147 m/s, and it is the gyro that keeps β below 4° in that case.

### Other modes

| mode | value | assessment |
|---|---|---|
| spiral | divergent, `T2` **26 to 37 s** | of no consequence for an attentive pilot |
| roll subsidence `τ` | **0.05 to 0.17 s** | very quick → reduced throws and expo on early flights |
| short-period | `ζ` 0.41 to 0.62, 0.84 to 2.13 Hz | no problem at all |

**Anhedral stays at 6°, definitively.**

---

## 11. Structure

→ **annex §12** for Schrenk, Bredt, `EI`, `GJ`, **§3.6** for the vocabulary.

**Limit load 1,000 N, ultimate 2,250 N** (factor 2.25), i.e. **10.3 g cells empty, 8.8 g half
full, 7.7 g full**. The same aircraft does not have the same load factor at different masses:
the placard must give three values, not one.

**It is the light aircraft that sizes the structure** — the inertia-relief effect: leading-edge
fuel removes **22 % of the root bending moment** (178.9 N·m ultimate cells empty against 139.7
full).

### Box architecture

| part | definition |
|---|---|
| main spar | straight in planform from (y 110, x 1,150) to (y 700, x 1,666), sweep 41.2°, **developed length 786.3 mm**, web 75 → 19 mm |
| rear spar | on the hinge line, **developed length 582.5 mm**, web 36 → 10 mm |
| **no wing joiner** | impossible: the ducts occupy the centreline at every spar station |
| centre box | decks at z +50 and −52, webs at y ±102, from x 1,150 to 1,364; root couple **1,055 N limit / 2,373 N ultimate** over 75 mm of height |
| tandem pickups | centre box and frame F5 (x 1,587), base 325 mm |
| frame F6 | x 1,760; brings the fin-root load down to 356 N per frame instead of 879 |
| fin webs | one per side, x 1,480-1,800, y ±90 |

`GJ` at the root = **37,000 N·m²**, box from 27.5 % to 78 % chord. Shear flow 3.5 N/mm at the
root, i.e. 7 MPa in a 0.5 mm skin against 80 allowable.

**Lay-up**: neither bending, nor torsion, nor flutter sizes it — only 5.3 mm² of spar cap would
be needed for strength, against the 7.5 to 15 retained. **Selected: mixed lay-up**, D2 out to
y 340 and D1 beyond, **528 g per panel**, i.e. 301 g less than a uniform D2, which returns
5.8 mm of CG travel, 0.03 of `T/W` and **26 % of roll inertia**.

### Other items

| item | value |
|---|---|
| **fin root** | **61.1 N·m ultimate** at β 8° / 104 m/s — the highest local load on the machine *(joint now drawn, §12)* |
| elevons | 21 kg·cm per servo at 8° / 104 m/s, 39 at 15° → **four 40 kg·cm servos, chosen on stiffness** |
| **landing gear** | **421 N per main leg** at 2.5 m/s cells full, 312 N empty — **never checked against a retract datasheet** |
| thrust tube | grows **2.75 mm** longer; **a single** support plane at x 1,657, both ends free |

---

## 12. Fin-root joint — pre-sized on 30/11

→ **annex §12** and **§3.6**. Detailed document: *Fin-root joint — revision J*.

This was the last item with no drawing at all. It now has a **principle and a hand
pre-sizing**, not a validation.

| | limit | ultimate (×2.25) |
|---|---|---|
| load per fin, β 8° / 104 m/s | 181 N | **407 N** |
| root moment (150 mm arm) | 27.2 N·m | **61.1 N·m** |
| full-throttle dive without gyro (β 8° / 147 m/s) | — | 122 N·m |
| root torsion (centre of pressure at 10 % chord) | — | 12.3 N·m |

**Principle retained: fin built in and bonded through continuous laminate, not a butt-bonded
joint.** A flat joint is ruled out, because the moment would open the tension side in **peel**,
the mode in which an epoxy adhesive is weakest. The solution is that the adhesive is not what
works: the fin box runs continuously through the skin down to a base plate at z −45
(**embedment `h_e` ≥ 100 mm**), a laminated fillet of **radius ≥ 8 mm** covered by 2 plies of
200 g/m² carbon twill and 1 ply of glass with an **overlap ≥ 40 mm**, the web tied to frames F5
and F6 by glass angles, a UD cap on the bottom edge, a base plate in 8 mm aircraft plywood, and
four Ø3 carbon rods as fuses against loss of bond through vibration. Nothing removable.

| check | result | allowable | margin |
|---|---|---|---|
| skin bending stress, 61.1 N·m | **25.3 MPa** | ≈ 200 MPa | **≈ 8** |
| same at the 122 N·m case | 50.6 MPa | ≈ 200 MPa | ≈ 4 |
| bearing pressure on the slot edge | 0.20 MPa | a few MPa | > 10 |
| lap shear over 40 mm | 0.29 MPa | ≈ 8 MPa | > 25 |
| pull-off at the R 8 fillet | **1.4 MPa** | ≈ 10 MPa | **≈ 7** *(2.6 at R 3)* |
| torsional shear flow | 1.2 N/mm | — | negligible |

**The joint is not limited by strength but by workmanship**: the fillet radius, the continuity
of the fibres through the slot, the overlap. At R 3 instead of R 8, the pull-off margin falls
from 7 to 2.6.

**Validation test, to be done before the first flight**: a 120 mm wide coupon, same lay-up,
built in over 100 mm, loaded to 407 N at 150 mm from the root, then pushed to 122 N·m, then
1,000 cycles between 0 and 50 % of limit. Rejection criterion: any crack in the fillet or any
visible disbond before 61.1 N·m.

---

## 13. Aeroelasticity — closed

→ **annex §13** for Theodorsen, the k-method and the reduced parameters.

| lay-up | cells | bending `f` | torsion `f` | **flutter `V`** | `V/Vmax` |
|---|---|---|---|---|---|
| **D1 minimum** | **full** | 137 Hz | 334 Hz | **491 m/s** | **4.8** |
| D2 standard | full | 174 Hz | 315 Hz | 500 m/s | 4.9 |
| D1 minimum | empty | 150 Hz | 472 Hz | 720 m/s | 7.0 |

**The critical case is the full wing**: fuel adds torsional inertia without stiffness, and it
**lowers** the flutter speed by 32 % — the opposite of what the loads document claimed. Even
against the full-throttle vertical dive (147 m/s), **3.3 times the margin** remains.

Reduced parameters of the representative section: `μ` 5.6 · `rα²` 0.40 · `xα` **+0.27** ·
`a` −0.30 · `σ` 0.44, for a **section semi-chord `b` = 0.193 m** — neither the span nor the
half-MAC. **`xα` positive** means the section centre of gravity sits behind the elastic axis —
the configuration that favours flutter, and one that cannot be fixed by mass balancing on an
elevon hinged at the trailing edge. Hence the reliance on stiffness and free-play control. The
elastic axis lies between 28 and 50 % chord depending on the assumption, and the result varies
by only 11 %.

**Divergence**: 1,699 m/s for an equivalent straight wing, **pushed to infinity by sweep**,
which twists the wing nose-down, i.e. in the stabilising direction.

**Control-surface flutter is excluded** by a frequency separation factor of 3 to 7. **The only
open mechanism is free play**: across the play band the stiffness is zero, which allows a limit
cycle whatever the frequencies. **Limit: 0.5° total measured at the trailing edge**, to be
extended to the rudders.

**Servo stiffness**: `δ_achieved = δ_commanded/(1 + K_aero/K_servo)`. A soft 40 kg·cm servo
**loses 23 % of elevon authority** at 104 m/s. Servos are therefore chosen on stiffness as much
as on torque — which appeared in no specification before this calculation.

---

## 14. Thermal

→ **annex §11** for Dittus-Boelter, radiation and the heat balances.

| | 25 m/s | 50 m/s | 104 m/s |
|---|---|---|---|
| exit lip, x 2,000 | **648 °C** over 3 cm² | 458 °C over 2 cm² | 458 °C over 2 cm² |
| inner wall of the tube | 702 °C | 699 °C | — |
| **vent mass flow** | **0.127 kg/s** | 0.125 | **0.112** |

**Ventilation is driven by the jet, not by the airstream**: the flow **falls** as speed rises.
Cooling is therefore available at static and while taxiing, which is exactly where it is
needed.

| | value |
|---|---|
| heat to reject | **≈ 2.9 kW** |
| temperature rise of the bay air | **23 to 26 K** |
| oversizing of the flow | **factor 2.6** |
| outer wall of the tube, 25/50/104 m/s and static | 271 / 387 / 475 / **557 °C** |
| gas-side heat transfer coefficient `h` | **440 ± 50 W/m²·K** *(three methods, ±11 %)* |
| bay-side coefficient | 44 W/m²·K |
| recovery temperature `Tr` | 742 °C, against 702 measured |

**The problem is not air temperature, it is radiation.** The rear tube radiates
**15.9 kW/m²**, and a concentric part 27 mm away would reach 97 to 125 °C — to be compared with
an epoxy `Tg` of 100 to 130 °C. **Radiation does not see the air**: more ventilation does not
protect a part that faces a hot wall.

**Countermeasure: a reflective lining around the bay, 35 g**, which divides the radiative
coupling **by 23**. Holding the tube at 150 °C is physically unreachable — ventilation plateaus
at 306 °C of wall temperature — which is why neighbouring parts are protected instead of
cooling the tube.

**Parts imposed by thermal analysis**: a 20 × 0.5 mm stainless lip ring (28 g); a Ø104 ceramic
shield (150 g), which settles between **186 and 220 °C**; **the existing tube lugs are
sufficient** — their feet settle at 58 °C, no spacer is needed.

**Tube growth: 2.75 mm**, for 390 mm of stainless steel at a 423 °C mean wall temperature. The
figure is very sensitive to that mean, which must always be quoted with it.

---

## 15. Flight limitations

→ detailed document: *Limitations placard and first-flight card — rev J*.

1. Angle of attack **18° maximum**.
2. Limit load **1,000 N** — **10.3 / 8.8 / 7.7 g** depending on fuel state.
3. Approach at **1.4 `Vs`**: **80 / 89 / 97 km/h**.
4. **Yaw gyro mandatory** — gain ≈ 6°/(rad/s).
5. **No landing with the cells full.**
6. No sustained full throttle beyond **90 m/s**.
7. Throttle back in a prolonged dive.
8. **Do not explore the slow stall** — yaw behaviour there is unknown.
9. Elevon free play **< 0.5°**; *dual rate* beyond 70 m/s.
10. Reduced roll throws and 30 % expo on the first flights.

**On first filling the cells, elevon trim must increase by about 0.9°**: the CG moves 28 mm
forward, so more nose-up deflection is needed.

---

## 16. What is not validated

This is the list to re-read before committing money or flying.

1. **The four lateral damping derivatives are calibrated, not measured.** Comparisons between
   states are reliable; the absolute value of `ζ` is not — and the criterion is grazed with the
   cells full (0.081 against 0.080 required).
2. **`Cmq` = −1.20 is an estimate.** Of no consequence: the margin on the short-period mode is
   enormous.
3. **`Cnβ` beyond 14° is extrapolated.** Yaw behaviour at the stall is **unknown**, hence
   limitation no. 8.
4. **Flutter is computed on a representative section, with 2D aerodynamics.** It is the size of
   the margin (4.8 ×) that makes the result solid, not the fidelity of the model.
5. **The `DC60` = f(spillage) law is fitted on two points.**
6. **The 421 N per main leg has never been compared with a retract datasheet.** **Blocking for
   procurement** — it is the only remaining point that could still force a change of a bought
   part.
7. **The fin-root joint is pre-sized, not validated**: the real embedment dimension has not been
   checked against the CAD, the allowables are workshop orders of magnitude, **the fin's natural
   frequency has not been computed**, and the rudder hinge moments are not in the calculation.
   The coupon test of §12 is to be done before the first flight.

### The four remaining calculations — none blocking

1. **Fix `parametres.py`**: `x_cg` holds 1.2589 m instead of **1.2564**, which distorts the
   transfer term to 0.0937 instead of 0.0902; and `z_cg` is 0, which prevents the
   post-processing from applying the `z` transfer of `Clβ`. The engine block of that file still
   describes the **JetCat P100-RX** (0.23 kg/s, 434.7 m/s, 725 °C) — with no effect on the
   campaigns, which `campagne.py` overrides with the correct K-142G4 values, but wrong for any
   run launched by hand.
2. A 104 m/s case with the **internal lip radius taken to 6-8 mm**.
3. A 104 m/s case with the **ventral vent closed**.
4. A **second elevon deflection at δ −4°**, to free the trim-drag law from a single point.

---

## 17. Where to find what

| what you are looking for | document |
|---|---|
| the vocabulary, the formulas, the units, the symbol index | **Annex — glossary, formulas, units and conventions** |
| every settled figure, and the table of superseded values | **Reference rev J — definitive synthesis** |
| the geometry, the 33 DXF files, the 14 3D parts, the dimensioned parts list | CAD file rev J — model and parts list |
| the limitations and the first-flight card | Limitations placard and first-flight card |
| the fin-root drawing | Fin-root joint — revision J |
| *how* we got here, revision by revision | the campaign notes, from rev D to rev J |

The `RC_CFD` repository holds the scripts, the geometries and the post-processing. The geometry
is regenerated from `geometrie/geomE.py`; the full chain is in §8 of the CAD file.

---

## 18. Agreement with the annex

The annex had been written on 14/11, **before** the gyro was added and the balance corrected.
Its formulas and definitions were right, but six of its illustrative values were out of date.
**It was aligned on 30/11**; the two documents now say the same thing. Record of what changed,
for anyone who may have worked from the older version:

| what the annex said before 30/11 | where | value retained |
|---|---|---|
| `xcg` = 1.2570 m; CG 1,257.0 / 1,229.2 mm | §3.4, §5 | **1.2564 m**; 1,256.4 / 1,228.9 mm |
| `ΔCm` = +0.0910 · `CN` | §7, §17 | **+0.0902 · `CN`** |
| static margin 6.89 %, travel 13.6 mm | §3.4, §8 | **6.97 %**, travel **14.2 mm** |
| 51 items, 312,919 voxels | §3.8 | **52 items, 313,009 voxels** |
| tube growth 3.1 mm | §11.3 | **2.75 mm** *(the formula must be quoted with the mean wall temperature: 423 °C, not 483)* |
| `Cnβ` "+0.166 to +0.111", nothing more | §6.2 | correct, but the fall is **non-linear**: −0.0011/° up to 8°, then −0.0082/° |

Three clarifications were added to the annex on the same occasion:

- **The `b` of the aeroelasticity chapter** is the semi-chord of the **representative section**,
  i.e. **0.193 m** — neither the span (1.400 m) nor the half-MAC (0.360 m), which the "c/2"
  wording invited the reader to compute. Taking the span instead throws `μ` and `rα²` out by a
  factor of 52. This is exactly the collision that §18.2 of the annex names as the most
  dangerous one.
- **A "peel" entry** in the structural glossary, and a *"built-in fin root"* paragraph in §12
  with `H = M/h_e` and `p = q/R`, since that is the reasoning the fin-root drawing rests on.
- **A warning about `parametres.py`** in §17, so that nobody exploits a post-processing run
  without knowing that the `x_cg` and `z_cg` in that file are not the final values.
