# ANNEX — glossary, formulas, units and conventions

Companion document to the Phoenix file. It gathers **the whole vocabulary, every formula
and every convention** of the project, so that a reader from outside the field can open any
technical document and understand it without looking anything up elsewhere.

**Notation**: subscripts are written inline, with no special typography. `Cz` reads "C sub z",
`Clβ` "C sub l beta". Exponents are written `^`: `Re^0.8`.

> **A note on this translation.** The project's own symbols are kept, and they follow French
> aerodynamic convention: `Cz` is the lift coefficient (`CL` in English usage), `Cx` the drag
> coefficient (`CD`). They are kept because they are what the OpenFOAM post-processing prints
> and what every French document of the file uses. Each dictionary entry gives the **English
> term first**, with the French term the drawings and scripts actually use in brackets.
> Numbers follow the English convention: period for decimals, comma for thousands.

> **Revised on 30/11/2026.** The illustrative values were aligned on the definitive balance
> (gyro included): `xcg` 1.2564 m, transfer +0.0902·`CN`, margin 6.97 %, 52 installed items,
> tube growth 2.75 mm. §13 further specifies that its `b` is the semi-chord of the
> **representative section** of the flutter calculation, not half the MAC. The formulas and
> definitions are unchanged.

### Contents

| | | |
|---|---|---|
| **§1** | The ten ideas that are enough | *read this first* |
| **§2** | Axes and sign conventions | *trap no. 1 of the file* |
| **§3** | **Dictionary** — 3.1 shapes · 3.2 forces · 3.3 controls · 3.4 stability · 3.5 propulsion · 3.6 structure · 3.7 aeroelasticity and heat · 3.8 computation · 3.9 project jargon | *the core* |
| **§4** | Units, conversions and traps | |
| **§5** | Reference quantities | |
| **§6-15** | The formulas, by discipline | |
| **§16** | Constants and materials | |
| **§17** | How to read a CFD results readout | *worked example* |
| **§18** | **Symbol index** and notation collisions | *to look a symbol up* |

---

## 1. The ten ideas that are enough to understand the file

**1. An aircraft is four forces.** **Lift** holds it up, **weight** pulls it down, **thrust**
drives it forward, **drag** holds it back. In steady flight, lift = weight and thrust = drag.

**2. We never work in newtons, always in coefficients.** A force depends on speed and on the
size of the aircraft; a coefficient does not. That is what allows two geometries to be
compared, and a speed to be predicted from a calculation run at another one. Every "C
something" in the file is a coefficient. *(→ §6)*

**3. Dynamic pressure is the common currency.** `q = ½ρV²`. Multiplied by the wing area and
by a coefficient, it gives a force. It grows as the **square** of speed: doubling the speed
quadruples the loads. That is why going from 50 to 104 m/s changes everything.

**4. The centre of gravity decides stability.** There is a point, the **neutral point**, where
changes in lift act. If the centre of gravity is **ahead** of it, the aircraft is stable: it
returns on its own. The distance between the two, divided by the chord, is the **static
margin**. Here 7.0 %, against an accepted floor of 5 %. *(→ §8)*

**5. Stabilising costs lift.** To hold equilibrium, the control surfaces must push downwards.
The trimmed aircraft therefore lifts 18 % less than the "clean" aircraft computed in the
numerical wind tunnel. That is the difference between the *clean polar* and the *trimmed
polar*.

**6. A jet engine does not deliver its nominal thrust.** You must subtract **ram drag** (the
air you slow down as you swallow it brakes you by that much), **internal drag** (friction in
the ducts) and installation effects. The manufacturer's 140 N become 111 N at 50 m/s and 80 N
at 104 m/s. *(→ §10)*

**7. The compressor dislikes distorted air.** If the pressure is not uniform at its face, it
can **surge** — stall, and flame out. That non-uniformity is measured by an index, **DC60**.
Beyond 0.30 it is risky.

**8. Anything light and flexible can flutter.** **Flutter** is a self-sustaining vibration
that feeds on energy from the flow and destroys a structure in seconds. Here the margin is
4.8 times the maximum speed: it is not an issue. The real risk is **free play** in the
controls. *(→ §13)*

**9. Dutch roll is a coupled rocking motion.** The aircraft oscillates in yaw and in roll at
the same time. It must damp out: the criterion is **ζ ≥ 0.08**. Here it is met, but only
just, and a yaw gyro is needed. *(→ §14)*

**10. Everything is connected.** Lightening the wing moves the centre of gravity forward,
which increases the margin, which reduces the trim deflection, which reduces trim drag, which
raises the speed — and simultaneously reduces roll inertia, which changes the Dutch roll. That
is why every figure is recomputed together.

---

## 2. Axes and sign conventions

### 2.1 Geometric axis system of the project

| axis | direction | range |
|---|---|---|
| **x** | rearwards, from the nose tip | 0 to 2,000 mm |
| **y** | to the pilot's right | ±700 mm |
| **z** | upwards, **zero on the turbine axis** | −80 to +90 mm |

This is the frame of the CAD model, the CFD model and the installation model. Every dimension
in the file — "the spar at x 1,150", "the fins at y ±90" — refers to it.

> **Careful**: this is not the classical flight-mechanics frame, which takes x forward and z
> down. The moment coefficients are nonetheless given in the usual flight-mechanics sign
> convention (§2.2). This is standard practice: geometry is described in the aircraft frame,
> loads in the flight frame.

### 2.2 Signs of angles and moments

| quantity | symbol | positive when |
|---|---|---|
| angle of attack | α | the nose rises relative to the relative wind |
| sideslip | β | the wind comes from the right |
| pitching moment | Cm | **nose-up** |
| rolling moment | Cl | **right wing down** |
| yawing moment | Cn | **nose to the right** |
| elevon deflection | δ | **trailing edge up**, hence nose-up |

**What a stable aircraft must satisfy:** `dCm/dα < 0` in pitch (if it pitches up, a nose-down
moment pulls it back); `Cnβ > 0` in yaw (it weathercocks back into the wind); `Clβ < 0` in
roll (the "dihedral effect", which lifts the low wing).

### 2.3 Net force: the trickiest convention in the file

> **net force = drag − installed thrust**, counted positive rearwards

- **negative** → thrust is left over, the aircraft accelerates;
- **zero** → equilibrium speed, which is the definition of Vmax;
- **positive** → drag wins, the aircraft decelerates.

**Check against the two measured points**, which validates the convention to within 0.06 N:

| | drag | installed thrust | net computed | net measured |
|---|---|---|---|---|
| 50 m/s | 20.4 N | 111.3 N | **−90.9 N** | −90.8 N |
| 104 m/s | 81.4 N | 79.5 N | **+1.9 N** | +1.9 N |

**What this changes:** the +1.9 N at 104 m/s is excess *drag*. 104 m/s is therefore **above**
the maximum speed, which is 103 m/s. Reading this sign backwards is what had 105 m/s announced
for three days.

---

## 3. Dictionary

Each entry gives: **the English term** *(the French term used in the drawings and scripts)*,
the symbol and the unit if there is one, what it is, and **→** what it is worth or what it
decides in this project. Cross-references *(§n)* point to the matching formula.

### 3.1 Shapes and areas

**Airfoil** *(profil)* — The shape of the wing section, seen from the side. It is what creates
lift by accelerating the air over the upper surface.
→ Here a NACA section at **9 % thickness**: the wing is 9 cm thick for every 100 cm of chord.

**Chord** *(corde)* — `c`, in m. The distance from leading edge to trailing edge at a given
spanwise station. It varies along a swept wing.
→ 1,044 mm on the centreline, 210 mm at the tip.

**Mean aerodynamic chord, MAC** *(corde aérodynamique moyenne)* — `c`, in m. The chord of a
fictitious rectangular wing that would have the same moment as the real wing. It is **the**
reference length for pitch: the static margin and every Cm refer to it. *(§5)*
→ **719.6 mm**. Its leading edge is at x 1,093.4 mm.

**Span** *(envergure)* — `b`, in m. From tip to tip. Reference length for roll and yaw.
→ **1,400 mm**.

**Reference area** *(surface de référence)* — `S`, in m². The wing area used as the
denominator of every coefficient. It is conventional: the part buried in the fuselage is
included.
→ **0.878 m²**, i.e. 87.8 dm².

**Aspect ratio** *(allongement)* — `A = b²/S`, dimensionless. A measure of the slenderness of
the wing. A high aspect ratio reduces induced drag; a low one gives a gentle stall and
vortex lift.
→ **2.23**, very low. A glider is at 20, an airliner at 9. That is the delta's trade.

**Sweep** *(flèche)* — `Λ`, in degrees. The angle by which the leading edge is inclined
rearwards. It delays compressibility effects and **pushes torsional divergence away**.
→ **50°** at the leading edge. 45° on the fins.

**Dihedral / anhedral** *(dièdre / anhédral)* — `Γ`, in degrees. The angle by which the wings
rise (dihedral) or fall (anhedral) going outboard. Dihedral increases roll stability, anhedral
reduces it.
→ **6° of anhedral**, to offset the effective dihedral brought by the high wing.

**Leading edge / trailing edge** *(bord d'attaque / bord de fuite)* — The front and the back of
the section.

**Root / tip** *(emplanture / saumon)* — The base of the wing, at the fuselage, and its outer
end.
→ Structural root at **y 110 mm**; tip at y 700.

**Leading-edge root extension, LERX, strake** *(becquet, chine)* — A pointed extension of the
leading edge forwards along the fuselage. At high angle of attack it generates a stable vortex
that adds lift and **delays the stall**.
→ Apex at x 480, junction at y 180. It is what makes **no Cz maximum before 21°** possible.

**Taper ratio** *(effilement)* — `λ = c_tip / c_root`, dimensionless. A measure of how the
chord reduces towards the tip.
→ 210/1,044 = **0.20**.

### 3.2 Forces and flow

**Lift** *(portance)* — `L`, in N; coefficient `Cz` (`CL` in English usage). The force
perpendicular to the relative wind that holds the aircraft up. *(§6)*
→ Cz runs from 0.009 at 0° angle of attack to 0.871 at 21°.

**Drag** *(traînée)* — `D`, in N; coefficient `Cx` (`CD` in English usage). The force opposing
forward motion. It splits into **skin friction**, **form drag** (separations) and **induced**
drag (below).
→ Cx from 0.016 to 0.305. External zero-lift drag: **21.2 N at 50 m/s**.

**Induced drag** *(traînée induite)* — The share of drag that is the price of lift: the wing
leaves two tip vortices behind it, and the energy they carry away is lost. It grows as
`Cz²/A` — hence **strongly on a low-aspect-ratio wing**.
→ With A = 2.23 it dominates drag from 9° angle of attack onwards, and explains a
lift-to-drag ratio of only 10.9.

**Side force** *(effort latéral)* — `Y`, in N; coefficient `Cy`. The lateral force, created
mostly by the fins and the fuselage side in sideslip.
→ `Cyβ = −0.693 /rad`, measured.

**Normal force** *(effort normal)* — `CN`. The component perpendicular to **the aircraft
axis**, as opposed to lift, which is perpendicular **to the wind**. At low angle of attack the
two coincide; at 18° they differ by 4 %. *(§6, §7)*
→ It is CN, not Cz, that appears in moment transfer.

**Pitching / rolling / yawing moment** *(moment de tangage / de roulis / de lacet)* —
Coefficients `Cm`, `Cl`, `Cn`. The three couples that rotate the aircraft about its three axes:
pitch raises or lowers the nose, roll banks it, yaw swings the nose sideways.

**Angle of attack, AoA** *(incidence)* — `α`, in degrees. The angle between the wing and the
relative wind. It is the control parameter for lift.
→ Useful envelope **0 to 18°**. Beyond that, pitch-up and inlet distortion.

**Sideslip angle** *(dérapage)* — `β`, in degrees. The angle between the aircraft axis and the
relative wind seen from above: the aircraft "flies crabbed".
→ Measured at **β 8°** at three angles of attack.

**Lift-to-drag ratio, L/D** *(finesse)* — `Cz/Cx`, dimensionless. How many times lift exceeds
drag: aerodynamic efficiency.
→ Maximum at 6° angle of attack: **10.9**.

**Drag polar** *(polaire)* — The curve of drag against lift, or the full Cz-Cx-Cm table against
angle of attack. It is the aerodynamic identity card.
→ Seven angles of attack measured at 50 m/s. *Clean polar* = no deflection; *trimmed polar* =
with the deflection needed for equilibrium.

**Dynamic pressure** *(pression dynamique)* — `q = ½ρV²`, in Pa. The kinetic energy per unit
volume of the oncoming air. *(§6)*
→ 1,531 Pa at 50 m/s, **6,625 Pa at 104 m/s** — 4.3 times more.

**Total pressure, stagnation pressure** *(pression totale)* — `pt`, in Pa. The pressure the air
would have if brought to rest without loss: static + dynamic. Its **loss** along a duct
measures the quality of that duct.
→ Loss from inlet to compressor face: 581 Pa at 50 m/s, **929 Pa at 104 m/s**.

**Mach number** *(nombre de Mach)* — `M = V/a`, dimensionless, where `a` is the speed of sound.
Beyond 0.3 the air ceases to be incompressible; beyond 0.8 shocks appear.
→ The aircraft flies at **Mach 0.30 at most**, hence incompressible. But the **jet** exits at
**Mach 0.69**: that is why the jet boundary condition was sending pressure waves back.

**Reynolds number** *(nombre de Reynolds)* — `Re = ρVD/μ`, dimensionless. The ratio of inertial
to viscous forces. It tells whether the flow is laminar or turbulent, and governs friction.
*(§11)*
→ In the thrust tube: **2.0·10⁵**, firmly turbulent.

**Boundary layer** *(couche limite)* — `δ`, in mm. The thin layer of air slowed by friction
against the skin. Poor in energy, it degrades the pressure at the compressor face if it is
swallowed.
→ 13.8 mm at x 700 on the flank. The faired inlet swallows it entirely — and that is less
serious than expected.

**Separation** *(décollement)* — When the flow no longer follows the wall and forms a dead
zone, or even a reverse flow. It costs drag and creates unsteadiness.
→ **4.8 cm² of reverse flow** on the fuselage side of the inlet, at 104 m/s.

**Vortex** *(tourbillon)* — A rolled-up region of flow. On a delta it is created by the leading
edge and the LERX, and it **adds** lift rather than costing it.

**Wake** *(sillage)* — The trail of disturbed, slowed air left behind a body.

**Stall** *(décrochage)* — The loss of lift when the angle of attack becomes too large and the
flow separates massively. *(§9)*
→ Trimmed stall speed: **57 to 69 km/h** depending on fuel carried.

### 3.3 Controls and piloting

**Control surface** *(gouverne)* — Any moving surface used to fly the aircraft. It works by
changing the local camber of the section, hence the local lift, hence a moment about the centre
of gravity.

**Elevator** *(profondeur)* — The pitch control surface, which raises or lowers the nose.

**Aileron** *(aileron)* — The roll control surface, which banks the aircraft. They come in pairs
and work in opposition.

**Elevon** *(elevon)* — A **single surface that does both**: a contraction of *elevator* and
*aileron*. Both elevons move together for pitch, in opposition for roll. It is the obligatory
solution on a tailless delta.
→ Hinge at **78 % chord**, from y 130 to 686, **two segments per half-wing**, hence four
servos.

**Rudder** *(gouvernail de direction)* — The yaw control surface, on the fin.
→ One per fin, servos at x 1,500-1,560. **Required**: they are how the yaw gyro, made
mandatory by the lateral modes, acts.

**Deflection** *(braquage)* — `δ`, in degrees. How far the surface is turned.
→ Counted **up** here: trailing edge upwards.

**Trim** *(équilibrage)* — The deflection needed for the moments to sum to zero, so that the
aircraft flies with no stick force. *(§8)*
→ **2.6° at 6° angle of attack, 7.2° at 18°**, cells empty.

**Trim drag** *(traînée de trim)* — The extra drag caused by that deflection. It grows as the
**square** of the deflection.
→ **2.2 N in cruise**, i.e. 10 % of zero-lift drag.

**Hinge and hinge moment** *(charnière, moment de charnière)* — `Ch`. The axis the surface turns
about, and the couple the air exerts to bring it back flat. That couple is what the servo must
overcome. *(§13)*
→ **21 kg·cm per servo** at 8° deflection and 104 m/s, 39 kg·cm at 15°.

**Free play, backlash** *(jeu)* — The dead movement of the surface when you waggle it by hand
with the servo locked. Dangerous: across the play band the stiffness is **zero**, which allows
a flutter limit cycle whatever the frequencies.
→ **Limit: 0.5° total measured at the trailing edge.** It is the only genuinely open flutter
mechanism on this machine.

**Dual rate** — A radio setting that reduces the maximum throw on command.
→ To be armed **beyond 70 m/s**: full throw there asks more than the servos can give.

**Exponential, expo** — A setting that softens the control around neutral while keeping full
throw at the extremes.
→ 30 % recommended on the first flights, the aircraft being very quick in roll.

**Gyro, yaw damper** *(gyro, amortisseur de lacet)* — An angular-rate sensor that drives the
rudder automatically in proportion to yaw rate. It adds damping where the aerodynamics does not
supply enough.
→ **Mandatory**, gain ≈ 6° of rudder per rad/s.

### 3.4 Stability and modes

**Centre of gravity, CG** *(centre de gravité)* — `xcg`, in mm. The balance point of the
aircraft. Its position decides stability and the trim deflection.
→ **1,256.4 mm** cells empty, 1,228.9 full. It moves **aft** by 28 mm as fuel burns.

**Neutral point, aerodynamic centre** *(foyer)* — `xF`, in mm. The point where the *change* in
lift acts when the angle of attack changes. **It is a property of the shape**, not of the
loading: it does not move when a battery is moved. *(§8)*
→ **1,306.6 mm**. It moves sharply forward beyond 18° — down to 1,218 mm — and that forward
shift is what creates pitch-up.

**Static margin** *(marge statique)* — `SM = (xF − xcg)/c`, in % of MAC. The distance between
CG and neutral point. Positive = stable. The larger it is, the "heavier" and safer the
aircraft feels, but the more trim costs. *(§8)*
→ **6.97 %**, against a floor of 5 % corresponding to a CG at 1,270.6 mm.

**Pitch-up** *(cabrage)* — The tendency of some swept wings to pitch up of their own accord at
high angle of attack, because the tip stalls before the root and the neutral point jumps
forward. Dangerous because it is self-aggravating.
→ It is the primary reason for the **18° ceiling**.

**Stability derivative** *(dérivée de stabilité)* — The slope of a coefficient with respect to a
variable. The subscript says what it is differentiated against: `Clβ` = roll created by
sideslip. *(§6.2)*

**Dutch roll** *(roulis hollandais)* — A coupled oscillatory mode: the nose swings right and
left (yaw) while the wings rise and fall (roll). The name comes from Dutch skating. It must
damp out. *(§14)*
→ Frequency ≈ 1.4 Hz, damping **0.081 to 0.110** depending on state, against a criterion of
0.08.

**Damping ratio** *(taux d'amortissement)* — `ζ` (zeta), dimensionless. 0 = sustained
oscillation; 1 = return without overshoot. In practice, how fast a rocking motion dies away.
→ **Criterion adopted: ζ ≥ 0.08.**

**|φ/β|** — The ratio of roll amplitude to sideslip amplitude in the Dutch roll. Above 1 it
looks like a **wing rock**; below 0.3, like a simple nose wag.
→ **0.93 to 1.09** at approach speed: it will be visible.

**Spiral mode** *(mode spiral)* — A slow, non-oscillatory mode: if the aircraft banks slightly
and nothing is corrected, it settles gently into a spiral. Divergent is acceptable if it is
slow.
→ Divergent, **doubling time 26 to 37 s**: of no consequence for an attentive pilot.

**Roll subsidence** *(amortissement en roulis)* — `τ` (tau), in s. The time constant of the roll
response. Small = quick.
→ **0.05 to 0.17 s**: very quick, hence the reduced throws on the first flights.

**Short-period oscillation** *(oscillation d'incidence)* — The fast pitch mode: a disturbance in
angle of attack damps out in less than a second. *(§14.3)*
→ 0.84 to 2.13 Hz, ζ from 0.41 to 0.62. **No problem at all.**

**Phugoid** *(phugoïde)* — The slow exchange between speed and altitude: the aircraft climbs
and descends while slowing and accelerating, over tens of seconds. Not studied here, always
flyable.

### 3.5 Propulsion

**Turbojet, micro gas turbine** *(turboréacteur, micro-turbine)* — An engine that compresses
air, heats it by burning kerosene, then expands it through a turbine and a nozzle. Thrust comes
from accelerating the air mass flow.
→ KingTech K-142G4: 140 N nominal, 1,300 g, 440 g/min of kerosene, 750 °C at exit.

**Mass flow rate** *(débit massique)* — `ṁ`, in kg/s. The mass of air crossing the engine per
second. The central quantity of the whole propulsion balance. *(§10)*
→ **0.322 kg/s** of air swallowed, 0.3293 kg/s of gas ejected — the difference is the fuel.

**Gross thrust** *(poussée brute)* — `ṁ_jet × V_jet`, in N. The momentum ejected, before any
deduction.
→ **137.1 N**.

**Ram drag, momentum drag** *(traînée de captation)* — `ṁ_air × V∞`, in N. The air swallowed
arrived at flight speed and ends up slowed inside: that deceleration is a rearward force, to be
subtracted. **It grows with flight speed.**
→ 16.1 N at 50 m/s, **33.5 N at 104 m/s**. It is the entire thrust difference between the two.

**Installed thrust** *(poussée installée)* — What actually remains: gross − ram − internal drag.
→ **111.3 N at 50 m/s, 79.5 N at 104 m/s.**

**Air intake, inlet, duct** *(entrée d'air, manche)* — The duct that brings air from outside to
the compressor. Its job is to slow the air while losing as little total pressure as possible,
and to deliver it **uniform**.

**Inlet mouth, capture area** *(bouche)* — The entry section. Too small it chokes, too large it
spills.
→ 3,409 mm² geometric, **3,130 mm² actually open** per side.

**Lip, cowl lip** *(lèvre)* — The leading edge of the air intake. Its internal radius decides
whether the flow stays attached when it has to turn to get in.
→ A 10 mm nose, **internal radius 3 mm** — too thin for the spillage at 104 m/s.

**Mass-flow ratio, MFR** *(rapport de captation)* — Dimensionless: `A_capture / A_mouth`. The
fraction of the mouth actually used. Below 1 = the excess air goes around the lip. *(§10)*
→ 0.74 at 50 m/s, **0.40 at 104 m/s**.

**Spillage** *(débordement)* — The air that arrives in front of the mouth but flows around it.
It loads the lip and can make it separate on the inside.
→ **21.5 cm² out of 34.1** spill at 104 m/s. That is the cause of all the distortion.

**Compressor face, AIP (aerodynamic interface plane)** *(face compresseur)* — The entry plane of
the compressor wheel. It is where total pressure, distortion and swirl are judged.
→ Ø82 mm at x 1,375.

**Distortion, DC60** *(distorsion)* — Dimensionless. The non-uniformity of total pressure at the
compressor face: the poorest 60° sector is taken and its deficit divided by the local dynamic
pressure. It eats into the **surge margin**. *(§10)*
→ **0.092 at 50 m/s, 0.229 at 104 m/s.** Risk threshold 0.30.

**Swirl** *(giration)* — In degrees. The rotation angle of the air at the compressor face. Heavy
swirl mismatches the blades.
→ Mean **3.4 to 4.1°** (good), peaks of 24° in the vortex cores (with no measurable
consequence).

**Surge** *(pompage)* — Compressor stall: the flow reverses abruptly and the engine can flame
out. It is the risk that distortion increases.

**Surge margin** *(marge de pompage)* — The reserve before surge. **It is at its minimum at full
power** — hence the rule: high distortion plus full throttle is the box to avoid.

**Nozzle** *(tuyère)* — The exit duct that accelerates the gas. *Direct* = a plain tube;
*ejector* = a wider tube that entrains secondary air to dilute and cool the jet.
→ **Direct nozzle** Ø52 → Ø53, which returned 21 N relative to the ejector.

**Base** *(culot)* — The flat rear end of the aircraft, around the nozzle. A low-pressure region
that costs drag.
→ Base annulus **72.6 cm²**, through which the bay air exits.

**Vent, louvre** *(ouïe)* — An opening that admits cooling air into the engine compartment.
→ Three vents, **22.6 cm²** of mouth, flow 0.112 to 0.127 kg/s.

**Scoop** *(écope)* — A small hood above a vent, which captures air from outside the boundary
layer.
→ 14 mm hoods, backs at 9°.

**Header tank, surge tank** *(UAT)* — A small buffer tank between the main tank and the engine,
which guarantees feed during manoeuvres even if the main tank unports.
→ Dorsal, 60 g, x 1,265-1,360.

### 3.6 Structure

**Spar** *(longeron)* — The main beam of the wing, running from root to tip, which carries
**all the bending**. It is the part that stops the wing folding.
→ **Swept**, from (y 110, x 1,150) to (y 700, x 1,666). A straight spar would have left the
wing beyond y 420.

**Spar cap, flange** *(semelle de longeron)* — The two fibre strips, top and bottom of the spar,
one working in tension and the other in compression. **That is where the bending goes.** *(§12)*
→ 7.5 to 15 mm² of section; only 5.3 mm² would be needed for strength.

**Web, shear web** *(âme)* — The vertical panel joining the two caps and transmitting shear.

**Rib** *(nervure)* — A transverse part that gives the section its shape and stops the skin
buckling.

**Frame, former, bulkhead** *(cadre)* — The fuselage equivalent of a rib: a ring that holds the
section.
→ F1, F2, F3, F5 (x 1,587), F6 (x 1,760).

**Firewall** *(pare-feu)* — The frame that isolates the engine compartment from the rest.
→ x 1,368.

**Torsion box, torque box** *(caisson de torsion)* — The closed tube formed by the two spars and
the two skins. **A closed tube is enormously stiffer in torsion than an open section** — by a
factor of a thousand, typically. *(§12)*
→ From 27.5 % to 78 % chord. `GJ` = 37,000 N·m² at the root.

**Wing joiner** *(clé d'aile)* — A tube or blade running through the fuselage to connect the two
half-wings and pass the bending moment from one to the other.
→ **Impossible here**: the air ducts occupy the centreline at every spar station. The moment
goes through a bolted **centre box** instead.

**Skin** *(peau)* — The covering. It gives the shape, carries torsion and contributes to
bending.

**Lay-up, laminate** *(drapage, stratifié)* — The stack of fibre plies that makes up a composite
part. To state "the lay-up" is to state how many plies, in which orientation, in which order.
→ **Mixed lay-up**: 2 plies per face out to y 340, 1 ply beyond.

**Ply** *(pli)* — One layer of cloth or fibre. Its orientation decides what it carries: **0/90°
for bending, ±45° for torsion and shear.**

**Unidirectional, UD** *(unidirectionnel)* — Fibres all parallel. Very stiff along their
direction, almost nothing across. Used for spar caps.
→ `E` = 135 GPa along the fibres.

**Sandwich core** *(âme de sandwich)* — A foam or honeycomb between two thin skins. It separates
them, which multiplies local stiffness for negligible weight, and stops the skin buckling.
→ Rohacell 51 foam, 2 to 3 mm, 52 kg/m³.

**Limit load / ultimate load** *(charge limite / charge ultime)* — The limit load is the highest
expected in service: the structure must take it **without permanent deformation**. The ultimate
is the limit times a safety factor: the structure must hold it **without breaking**, even
deformed. *(§12)*
→ **1,000 N limit, 2,250 N ultimate** (factor 2.25).

**Load factor** *(facteur de charge)* — `n`, expressed in "g". The ratio of lift to weight.
n = 4 means everything weighs four times as much. *(§9)*
→ The same 1,000 N load gives **10.3 g empty and 7.7 g full**: the load factor depends on mass.

**Bending / torsion / shear** *(flexion / torsion / cisaillement)* — The three ways to load a
beam: bend it, twist it, shear it.

**Shear flow** *(flux de cisaillement)* — `q`, in N/mm. The shear force per unit length of wall:
the natural quantity for a thin skin. *(§12)*
→ 3.5 N/mm at the root, i.e. 7 MPa in a 0.5 mm skin against 80 allowable.

**Buckling** *(flambage)* — The sudden collapse of a thin part in compression, well before its
stress limit. It, and not strength, is what sets a skin thickness.

**Bending / torsional stiffness** *(raideur de flexion / de torsion)* — `EI` and `GJ`, in N·m².
How much force it takes to bend or twist through a given angle. **They are what decide
flutter**, not strength.

**Peel** *(pelage)* — The failure mode in which a bonded joint opens from the edge, the two
parts separating like a peeled adhesive. **It is the mode in which an epoxy adhesive is at its
weakest**, which is why a built-in moment is never carried by a flat bonded joint: continuous
fibres are made to work instead.
→ It is the argument that ruled out the butt joint at the fin root.

**Inertia relief** *(allègement d'inertie)* — The weight of the wing itself and of its fuel
opposes lift and **reduces** the root bending moment. Counter-intuitive consequence: it is the
**light** aircraft that sizes the structure.
→ Wing fuel removes **22 %** of the root bending moment.

**Schrenk distribution** *(répartition de Schrenk)* — A classical method for estimating the
spanwise lift distribution: the average of the real planform and an ellipse of the same area.
Simple and surprisingly faithful. *(§12)*

**Retractable landing gear, retract** *(train rentrant)* — The retracting undercarriage.
→ **421 N per main leg** in the sizing case.

### 3.7 Aeroelasticity and heat

**Aeroelasticity** *(aéroélasticité)* — Everything that arises from the coupling between the
deformation of the structure and the aerodynamic forces. A wing that twists changes its lift,
which changes its twist.

**Flutter** *(flottement)* — A self-sustaining vibration: two structural modes — typically
bending and torsion — synchronise and draw energy from the flow. **Beyond the critical speed
the amplitude grows to failure within seconds**, with no warning. *(§13)*
→ Critical speed **491 m/s** in the worst case, against 103 m/s of maximum speed.

**Divergence** *(divergence)* — The wing twists under lift, which increases lift, which
increases the twist… to failure. Static, unlike flutter.
→ Not applicable: **aft sweep** twists the wing nose-down, i.e. in the stabilising direction.

**Elastic axis, shear centre** *(axe élastique, centre de cisaillement)* — The line along which
an applied force bends the wing **without twisting it**. Its position relative to the sectional
centre of gravity decides flutter.
→ Between 28 and 50 % chord depending on the assumption — and the result varies by only 11 %.

**Reduced frequency** *(fréquence réduite)* — `k = ωb/V`, dimensionless. A measure of how much
"time" the flow has to adapt to the motion. Small k = quasi-steady, large k = strongly
unsteady. **`b` here is the section semi-chord, 0.193 m.**

**Mass ratio** *(rapport de masse)* — `μ = m/(πρb²)`, dimensionless. How heavy the wing is
relative to the air it displaces. A low μ makes flutter more likely.
→ 5.6 here, which is low — but offset by very high frequencies.

**Compliance** *(compliance)* — The inverse of stiffness. A compliant control circuit lets the
surface give way under the aerodynamic load. *(§13)*
→ **23 % of elevon authority lost** at 104 m/s with a soft servo.

**Conduction / convection / radiation** *(conduction / convection / rayonnement)* — The three
modes of heat transfer: by contact within matter, by a moving fluid, and by electromagnetic
waves. **Radiation does not see the air**: that is why more ventilation does not protect a part
facing a hot wall.

**Heat transfer coefficient** *(coefficient d'échange)* — `h`, in W/m²·K. How many watts cross
per m² and per degree of difference. It sums up all of convection. *(§11)*
→ **440 ± 50 W/m²·K** on the gas side in the tube, 44 on the bay side.

**Nusselt / Prandtl / Stanton numbers** — Three dimensionless groups of heat transfer. `Nu` =
the exchange relative to pure conduction; `Pr` = the ratio of momentum diffusion to heat
diffusion (0.72 for air); `St` = the exchange relative to the enthalpy flux. *(§11)*

**Emissivity** *(émissivité)* — `ε` (epsilon), from 0 to 1. The ability of a surface to radiate
— and symmetrically to absorb. 1 = black body, 0.05 = polished aluminium. *(§11)*
→ A single aluminium shield divides the radiative coupling **by 23**.

**Heat shield** *(écran thermique)* — An intermediate wall that intercepts radiation.
→ A Ø104 ceramic shield around the turbine, plus a reflective lining of the rear bay.

**Recovery temperature** *(température de récupération)* — `Tr`, in K. What a perfectly
insulated wall licked by a fast gas reads: more than static, less than total. **It is the
physical ceiling on wall temperature.** *(§11)*
→ 742 °C, against 702 measured.

**Adiabatic wall** *(paroi adiabatique)* — A computational condition in which no heat crosses
the wall. It gives the conditions **on the gas side**, but not the heat to be rejected: that
must be computed separately.

**Thermal expansion** *(dilatation thermique)* — `α`, in 1/K. The relative elongation per
degree. Ignoring the expansion of a hot part restrained at both ends means buckling it or
tearing out its fixings. *(§11)*
→ The thrust tube grows **2.75 mm** longer: it therefore has only one support plane.

**Glass transition temperature, Tg** *(température de transition vitreuse)* — The temperature at
which an epoxy resin softens and loses its stiffness. **It, and not melting, is what limits a
composite.**
→ 100 to 130 °C for a common epoxy. Hence all the attention paid to radiation from the tube.

### 3.8 The vocabulary of computation

**CFD (computational fluid dynamics)** — Numerical simulation of flow. The air volume is cut
into millions of small cells and the equations of motion are solved in them.
→ Software used: **OpenFOAM**, open source.

**RANS (Reynolds-averaged Navier-Stokes)** — The family of methods used here: the **mean** flow
is solved and turbulence is modelled rather than computed. Fast, but blind to genuinely
unsteady phenomena.
→ That is why a DC60 that refuses to settle signals a separation the method cannot represent.

**Mesh, grid** *(maillage)* — The division of the volume into cells. Its fineness decides
accuracy and run time.

**Iteration and convergence** *(itération, convergence)* — The calculation advances by
successive approximations. It has **converged** when the quantities stop moving. A run stopped
"at the iteration ceiling" has not necessarily converged.
→ The 104 m/s cases ran 1,500 to 2,000 iterations; the global forces are steady to ±0.3 N, the
compressor face is not.

**Field** *(champ)* — The set of values of a quantity at every point of the mesh at a given
instant. "The last field" = the last iteration; "the mean field" = the average over the last N.

**Patch and boundary condition** *(patch, condition limite)* — A patch is a named surface of the
model; the boundary condition says what happens on it. The two key patches here are
`engine_face` (an outlet at imposed mass flow, simulating suction) and `jet_inlet` (an inlet at
imposed speed and temperature, simulating ejection).

**Post-processing** *(post-traitement)* — The extraction of the useful quantities from the raw
fields: forces, moments, mass flows, DC60. **It is where the moment reference point is set**,
and it is where a method error produces wrong figures with nothing to announce it.

**Voxel and voxelisation** *(voxel, voxélisation)* — A voxel is an elementary cube of space. To
voxelise a model is to fill it with cubes in order to detect interferences between parts
mechanically.
→ A **4 mm** pitch for the installation check: **52 items, 313,009 voxels**, zero undeclared
interference.

**STL and STEP** — Two geometry exchange formats. STL describes a surface by triangles (good for
computation, bad for CAD); STEP describes the exact surfaces (good for CAD).

### 3.9 Jargon specific to this project

**Revision** *(révision)* — A frozen version of the geometry, designated by a letter during
development: rev D, E, G, H, I, then J. **Revision J is the definitive aircraft, and it now
carries its name: Phoenix.** The earlier letters are left untouched in the campaign notes and
in `archives/`, which record how it was reached. **PhoenixE** denotes the same geometry with
the elevons deflected.
→ **Phoenix is the final version**, frozen.

**Case and series** *(cas, série)* — A *case* is one calculation point (one angle of attack, one
sideslip, one speed). A *series* is a batch of cases run together.

**Saddle tank, "the saddle"** *(réservoir-selle, la selle)* — The main tank, which straddles the
air duct in the shape of a horse's saddle.
→ 1.67 L usable, i.e. **3.1 minutes** of flight on its own.

**Leading-edge cells, "the cells"** *(cellules de bord d'attaque)* — The flexible tanks housed in
the wing leading edge, between the nose skin and the spar.
→ 4.09 L, from y 118 to y 340.

**Bay** *(baie)* — The engine compartment, between the firewall and the base. Ventilated by the
vents.

**Lay-up D1 / D2 / mixed** *(drapage D1 / D2 / mixte)* — The three lay-ups compared. D1 = minimum
(1 ply per face, 2 mm core); D2 = standard (2 plies, 3 mm core); **mixed** = D2 out to y 340 and
D1 beyond, which is the lay-up adopted.

**Moment reference point** *(point de réduction)* — The point at which the calculation expresses
the moments: here x 1,191.5 mm, inherited from revision D and **never updated**. Hence the need
to transfer. *(§7)*

**Placard** — The one-page document listing the flight limitations, to be stuck inside the
transport box. An aviation term.

---

## 4. Units, conversions and traps

| | |
|---|---|
| 1 m/s | 3.6 km/h |
| 100 km/h | 27.78 m/s |
| 1 N | 0.102 kgf; 1 kgf = 9.80665 N |
| **1 kg·cm** (servo torque) | **0.0981 N·m** — 40 kg·cm = 3.92 N·m |
| 1 bar | 100,000 Pa |
| 1 dm² | 100 cm² = 0.01 m² |
| 1 L | 1,000 cm³ |
| °C → K | K = °C + 273.15 |
| 1 rad | 57.2958° |
| 1 kg·m² | 10⁷ g·cm² |

**Compound units met in the file:** `N·m²` for the stiffnesses EI and GJ; `W/m²·K` for heat
transfer coefficients; `kg·m²` for inertias; `Pa·s` for viscosity; `1/rad` for stability
derivatives.

**Four traps met for real in this project:**

1. **Derivatives are given per degree or per radian** — a factor of 57.2958. `Clβ = −0.00021/°`
   is the same as `−0.0120/rad`. The mode calculations require radians.
2. **The installation model works in mm, kg and N.** In that system `ω² = (K/M)×1000`:
   forgetting the factor gives frequencies wrong by √1000 ≈ 31.6. An error actually made, and
   corrected, in the flutter calculation.
3. **Inertia per unit span is in kg·m, not kg·m²**: it is an inertia divided by a length.
4. **Several symbols denote two things** depending on the chapter. The full list is at
   **§18.2** — that is the page to consult before copying a formula from one chapter into
   another.

---

## 5. Reference quantities of the project

A coefficient only means something together with the quantities it refers to. **These are fixed
for the whole file.**

| symbol | name | value | what it serves |
|---|---|---|---|
| `S` | reference area | **0.878 m²** | denominator of every force coefficient |
| `b` | span | **1.400 m** | denominator of roll and yaw |
| `c` | mean aerodynamic chord | **0.7196 m** | denominator of pitch |
| `xref` | OpenFOAM reference point | **1.1915 m** | where the calculation gives the moments |
| `xcg` | real centre of gravity | **1.2564 m** | where the moments have physical meaning |
| `zcg` | height of the centre of gravity | **−0.0106 m** | the z transfer of `Clβ` |
| `xF` | neutral point | **1.3066 m** | measured, fitted over 0-12° |
| `ρ` | air density | **1.225 kg/m³** | standard atmosphere, sea level |

> **MAC of a tapered wing**
> `c = (2/3)·c_root·(1 + λ + λ²)/(1 + λ)`, with `λ = c_tip / c_root`

---

## 6. Aerodynamic coefficients

### 6.1 Definitions

> `q = ½ · ρ · V²` **[Pa]**

ρ in kg/m³, V in m/s. **Every** aerodynamic force is proportional to q.

> `Cz = L/(q·S)` · `Cx = D/(q·S)` · `Cy = Y/(q·S)` **[dimensionless]**

> `Cm = M/(q·S·c)` · `Cl = L_roll/(q·S·b)` · `Cn = N/(q·S·b)`

Note that **pitch refers to the chord, roll and yaw to the span**.

> `CN = Cz·cos α + Cx·sin α`      `L/D = Cz / Cx`

### 6.2 Stability derivatives and what they decide here

| derivative | what it measures | value | what it decides here |
|---|---|---|---|
| `Czα` | lift per radian of angle of attack | +2.98 /rad | the slope of the polar |
| `Cmα` | moment per radian of angle of attack | −0.18 /rad | pitch stability |
| `Clβ` | roll created by sideslip | −0.012 to −0.061 /rad | the anhedral, and the wing rock |
| `Cnβ` | yaw created by sideslip | +0.166 to +0.111 /rad | **the damping criterion: its collapse at high angle of attack is what imposes the 1.4 Vs approach** |
| `Cyβ` | side force in sideslip | −0.693 /rad | the fin loads and the moment transfers |
| `Clp` | roll damping | −0.22 *(calibrated)* | roll quickness |
| `Cnr` | yaw damping | −0.10 *(calibrated)* | **Dutch roll damping, hence the gyro** |
| `Cmq` | pitch damping | −1.20 *(estimated)* | the short-period mode — no stake, the margin is enormous |
| `Cmδ` | elevon effectiveness | +0.0084 /° | the trim deflection |
| `Czδ` | lift lost per degree of elevon | −0.0219 /° | the 18 % of lift that trim costs |
| `Chδ` | hinge moment | ≈ −0.5 /rad | servo torque **and stiffness** |

> **The fall of `Cnβ` is not linear** — and that is the whole point. It is **−0.0011 per degree
> of angle of attack from 3 to 8°**, then **−0.0082 per degree from 8 to 14°**, seven times
> steeper. Interpolating linearly between the two bounds +0.166 and +0.111 therefore
> underestimates the degradation beyond 8°, which is exactly the approach envelope. Beyond 14°
> the law is **extrapolated**: yaw behaviour at the stall is unknown.

The rate derivatives (`p`, `q`, `r`) are non-dimensionalised by a time factor: `p·b/(2V)` in
roll and yaw, `q·c/(2V)` in pitch.

---

## 7. Moment transfer — the most-used formula in the file

A moment only means something together with the point it is computed about. OpenFOAM computes
at x 1,191.5 mm, the real centre of gravity is at 1,256.4 mm: **every raw Cm must be
transferred.**

> `Cm(x) = Cm(xref) + CN · (x − xref) / c`
> here: **ΔCm = +0.0902 · CN**

> `Cn(x) = Cn(xref) + Cyβ · (x − xref) / b`
> `Cl(z) = Cl(0) + Cyβ · zcg / b`

**Three traps met for real:**

1. **Moving the reference point aft changes the static margin** by exactly `Δx/c`. Between
   1,191.5 and 1,256.4 that is **9.02 % of MAC** — not a detail, it is more than the margin
   itself.
2. **`Cmδ` is not invariant.** The elevon also changes lift, so the transfer term does not
   cancel between two calculations: Cmδ goes from +0.0104 at the post-processing point to
   **+0.0084** at the CG, a 20 % difference.
3. **`Clβ` must be transferred in z.** The CG is 10.6 mm below the calculation axis, which makes
   it **more negative by 0.0053** — a correction that had never been applied. It takes `Clβ` at
   zero lift from +0.0015/rad raw, i.e. zero, to **−0.0038**.

---

## 8. Neutral point, static margin, trim

> `xF = xref − c · (dCm/dα) / (dCN/dα)` **[m]**

The neutral point is **independent of the reference point**: it is a property of the shape.
→ **1,306.6 mm**, fitted over 0-12°. The *local* neutral point per segment is 1,306 (0-12°),
1,299 (12-18°) and **1,218 mm** (18-21°). That abrupt forward shift is pitch-up, and it is what
sets the 18° ceiling.

> `SM = (xF − xcg) / c` **[% of MAC]**

→ **6.97 %**. Floor 5 %, reached at xcg = 1,270.6 mm, i.e. **14.2 mm of travel**.

> `δ = − Cm(xcg) / Cmδ` **[°]**
> `Cz_trimmed = Cz_clean + Czδ · δ`
> `ΔCx_trim = k · δ²`, with **k = 9.2·10⁻⁵** here

**Trim drag grows as the square of the deflection.** That is why the 7.9 N measured at 8° is
worth only 2.2 N at the 4.2° trim deflection: the ratio is (8/4.2)² = 3.6.

---

## 9. Performance

> `Vs = √( 2·m·g / (ρ·S·Cz_max) )` **[m/s]**

The **trimmed** `Cz_max` is used, not the clean one: 0.725 and not 0.871, hence 57 km/h and not
52.

> `n = Cz·q·S / (m·g)` **[in "g"]**      `R = V² / ( g·√(n² − 1) )` **[m]**

**Sustained turn**: the one thrust allows to be held indefinitely, that is, such that the total
drag — trim drag included — does not exceed installed thrust.
→ **4.01 g and 34 m at 130 km/h**, cells empty.

> `wing loading = m/S` **[g/dm²]**      `T/W = F_installed/(m·g)`

T/W > 1 means a vertical climb is possible. → 1.15 cells empty, 0.86 full.

---

## 10. Propulsion and air intake

> `F_gross = ṁ_jet · V_jet`
> `ram drag = ṁ_air · V∞`
> `F_installed = F_gross − ram − internal drag`

→ At 104 m/s: 137.1 − 33.5 − 24 = **79.6 N**.

> `T_static = T_total − V²/(2·cp)` **[K]**
> `ρ = p/(R·T)`, with R = 287 J/kg·K
> `Mach = V / √(γ·R·T_static)`, γ ≈ 1.33 for burnt gases

> `A_capture = ṁ / (ρ·V∞)` **[m²]**      `mass-flow ratio = A_capture / A_mouth`

→ 0.74 at 50 m/s, **0.40 at 104 m/s**. **What this changes**: 63 % of the mouth spills, the
streamtube has to turn through some fifty degrees around a 1 mm edge, and it separates.

> `DC60 = ( pt_mean − pt_min over 60° ) / q_face`

→ **Risk threshold 0.30.** Measured 0.089 at 50 m/s, 0.229 at 104 m/s. **What this changes**:
the manoeuvring envelope is clean, but full throttle in level flight at the fast end is the box
to avoid, since that is where surge margin is at its minimum.

---

## 11. Heat

### 11.1 Convection

> `Re = ρ·V·D / μ` **[dimensionless]** — Reynolds number
> `Nu = 0.023 · Re^0.8 · Pr^0.4` **(Dittus-Boelter)**
> `h = Nu · k / D` **[W/m²·K]**

Pr ≈ 0.72 for air, `k` = conductivity of the fluid. *(The 0.4 exponent applies to a fluid being
heated, 0.3 to a fluid being cooled; here the gas is cooled, and the difference is 3 % — below
the uncertainty.)*

> `St = h / (ρ·V·cp)` and `St ≈ Cf/2` **(Reynolds analogy)**

Heat exchange and friction come from the same turbulent mechanism. **What this changes**: `h`
can be deduced from a **measured** friction, which is how the 440 W/m²·K were confirmed from
the 9 N recorded on the tube — three independent methods to within ±11 %.

### 11.2 Radiation

> `q = ε·σ·(T1⁴ − T2⁴)` **[W/m²]**, σ = 5.670·10⁻⁸ W/m²·K⁴
> `h_rad = ε·σ·(T1² + T2²)·(T1 + T2)` **[W/m²·K]**

**Temperatures are in kelvin** — that is the classic mistake.

> direct coupling: `1/(1/ε1 + 1/ε2 − 1)`
> with one shield: `1/[(1/ε1 + 1/εs − 1) + (1/εs + 1/ε2 − 1)]`

**What this changes**: a single aluminium shield divides the coupling **by 23** compared with a
matt surface. That is 35 g, against a physical impossibility had one tried to cool the tube with
air.

### 11.3 Balances

> `Q = ṁ · cp · ΔT` **[W]**

With cp = 1,005 J/kg·K, 0.127 kg/s carries **128 W per kelvin**. → 2.9 kW only heat the bay air
by 23 K.

> `Tr = T_static + r·(T_total − T_static)`, `r = Pr^(1/3) ≈ 0.90`
> `ΔL = α · L · ΔT` **[m]**

→ **The value retained for the thrust tube is 2.75 mm**: 390 mm of stainless steel at a 423 °C
mean wall temperature. The formula is very sensitive to that mean — the same part would give
3.1 mm at 483 °C, and 1.5 mm in titanium, whose expansion coefficient is half as large. **It is
the mean wall temperature that must be quoted with the result**, never the result alone.

---

## 12. Structure

> `ultimate load = limit load × safety factor`
> `n_limit = limit load / (m·g)`

→ 1,000 N × 2.25 = **2,250 N**, i.e. 10.3 g cells empty and 7.7 g full. **What this changes**:
the same aircraft does not have the same load factor at different masses — so the placard must
give three values, not one.

> **Schrenk**: `c_eff(y) = ½ · [ c(y) + (4S/πb)·√(1 − (2y/b)²) ]`

> `σ = M / (A_cap · h)` **[Pa]**      `EI = Σ Ei · Ai · zi²` **[N·m²]**

Bending stiffness grows as the **square** of the height: a spar placed where the section is
thick is worth more than a heavier spar elsewhere.

> **Bredt**: `GJ = 4·Am² / ∮(ds/(G·t))` **[N·m²]**      `q = T / (2·Am)` **[N/m]**

`Am` = the area **enclosed** by the mid-line of the walls. Stiffness grows as the **square of
the enclosed area**: a wide, deep box is intrinsically stiff, which is why 76 mm of height is
enough here to give 37,000 N·m².

> `f1 = (1.8751)²/(2π) · √( EI/(m·L⁴) )` **[Hz]**

Note the `L⁴`: **a short wing is extremely stiff.** That is what explains this wing's 150 Hz
and, at the end of the chain, the complete absence of a flutter problem.

### Built-in fin or tail root

> bearing couple over the built-in depth: `H = M / h_e` **[N]**
> pull-off at the blending fillet: `p = q / R` **[Pa]**, `q` = the tension line in N/mm

**What this changes**: a built-in moment is not carried by an end bond, which would work in
**peel** (§3.6), but by a **bearing couple** over the built-in height. `p = q/R` then says that
it is the **fillet radius** that sets the margin: at R 8 mm it is 7, at R 3 mm it falls to 2.6
for the same load. → 61.1 N·m ultimate at the fin root, `h_e` ≥ 100 mm, R ≥ 8 mm.

---

## 13. Aeroelasticity

> **The `b` of this chapter is not the span.** It is the **semi-chord of the representative
> section** retained for the flutter calculation, i.e. **0.193 m** — neither the 1.400 m of
> span, nor the 0.360 m of half-MAC. Confusing the three throws out every reduced parameter
> below.

| symbol | name | definition | value here |
|---|---|---|---|
| `b` | semi-chord of the representative section | — | **0.193 m** |
| `k` | reduced frequency | ω·b/V | 0.01 to 4 |
| `μ` | mass ratio | m/(π·ρ·b²) | 5.6 |
| `rα²` | reduced radius of gyration | Iα/(m·b²) | 0.40 |
| `xα` | CG – elastic axis offset | (xcg − xea)/b | **+0.27** |
| `a` | position of the elastic axis | (xea − c/2)/b | −0.30 |
| `σ` | frequency ratio | ω_bending/ω_torsion | 0.44 |

**`xα` positive** means that the sectional centre of gravity sits **behind** the elastic axis —
the configuration that favours flutter. The normal remedy is to mass-balance the control
surface, which is **impossible on an elevon hinged at the trailing edge**: hence the reliance on
stiffness and on free-play control.

> **Theodorsen function**, Jones approximation
> `C(k) ≈ 1 − 0.165/(1 − 0.0455i/k) − 0.335/(1 − 0.3i/k)`

It describes the **lag** of lift behind the motion. Without that lag there is no flutter: it is
the heart of the calculation.

The **k-method** solves the flutter determinant for a series of reduced frequencies and looks
for zero artificial damping, `g = 0`. → **491 m/s** in the worst case.

> `δ_achieved = δ_commanded / (1 + K_aero/K_servo)`
> `K_aero = |Chδ| · q · S_surface · c_surface` **[N·m/rad]**

**What this changes**: with a soft servo, 23 % of the commanded deflection is eaten by the
elasticity of the circuit at 104 m/s. **Servos are chosen on stiffness as much as on torque** —
which appeared in no specification before this calculation.

---

## 14. Flight dynamics

### 14.1 Four-state lateral model

States: `β` sideslip, `p` roll rate, `r` yaw rate, `φ` bank angle.

> `β̇ = (Yβ/(m·V))·β − r + (g/V)·φ`
> `ṗ = L'β·β + L'p·p + L'r·r`
> `ṙ = N'β·β + N'p·p + N'r·r`
> `φ̇ = p`

The **primed** derivatives account for the product of inertia `Ixz`, which couples roll and
yaw:

> `L' = (L + (Ixz/Izz)·N) / (Ixx·(1 − Ixz²/(Ixx·Izz)))`
> `N' = (N + (Ixz/Ixx)·L) / (Izz·(1 − Ixz²/(Ixx·Izz)))`

The **eigenvalues** `λ` of the 4×4 matrix give the three modes: one complex pair — the Dutch
roll — and two real ones, the spiral mode and roll subsidence.

### 14.2 Reading the modes

| quantity | formula | what it tells you |
|---|---|---|
| natural frequency | `ωn` = modulus of λ | how quick the mode is |
| **damping ratio** | `ζ = −Re(λ) / ωn` | **criterion ≥ 0.08** |
| half-amplitude time | `t½ = ln2 / Re(λ)` in absolute value | time for the oscillation to halve |
| doubling time | `T2 = ln2 / Re(λ)` if Re > 0 | divergent mode — here the spiral |
| roll-to-sideslip ratio | `φ/β` in modulus | **> 1 = visible wing rock** |
| roll time constant | `τ = 1 / Re(λ)` in absolute value | roll quickness |

### 14.3 Short-period oscillation

> `ωsp ≈ √(−Mα)`, with `Mα = q·S·c·Cmα/Iyy`
> `2·ζ·ωsp ≈ −( Mq + Zα/(m·V) )`

→ 0.84 to 2.13 Hz, ζ from 0.41 to 0.62. Very healthy.

---

## 15. Inertias

> `I = Σ mi·di²` **[kg·m²]**      **Huygens**: `I = I_cg + m·d²`
> `radius of gyration: kgyr = √(I/m)` **[m]**

`Ixx` = **roll** inertia (the arm is the distance to the longitudinal axis, so mostly the span),
`Iyy` = **pitch**, `Izz` = **yaw**, `Ixz` = product of inertia, which couples roll and yaw.

**What this changes, concretely**: roll inertia depends on the **square** of the distance to the
axis. The 301 g saved by the mixed lay-up are all outboard of y 340, hence on a long arm: they
remove **26 % of Ixx for 3 % of the mass**. Likewise, stopping the fuel cells at y 340 rather
than y 420 saves 56 % of the added roll inertia for 1.8 minutes of endurance.

→ Final values, saddle full: `Ixx` **0.214**, `Iyy` 1.550, `Izz` 1.704, `Ixz` +0.028.
Cells full: 0.378 / 1.615 / 1.926 / +0.035, in kg·m².

---

## 16. Constants and properties used

### Physics

| | |
|---|---|
| `g` | 9.80665 m/s² |
| `ρ` air at sea level | 1.225 kg/m³ |
| `p_amb` | 101,325 Pa |
| `T_amb` | 288.15 K (15 °C) |
| `R` (air) | 287 J/kg·K |
| `cp` | 1,005 J/kg·K (air); 1,150 (burnt gases) |
| `Pr` (air) | 0.72 |
| `σ` Stefan-Boltzmann | 5.670·10⁻⁸ W/m²·K⁴ |
| `μ(T)` Sutherland | 1.458·10⁻⁶·T^1.5/(T + 110.4) Pa·s |

### Materials

| material | E (GPa) | G (GPa) | ρ (kg/m³) | α (10⁻⁶/K) | T max |
|---|---|---|---|---|---|
| UD carbon | 135 | — | 1,550 | ≈ 0 | 120-150 °C |
| 0/90 carbon cloth | 58 | 4.5 | 1,500 | — | 120-150 °C |
| ±45 carbon cloth | 16 | 24 | 1,500 | — | 120-150 °C |
| glass-epoxy | 25 | 4 | 1,900 | — | 120 °C |
| Rohacell 51 foam | 0.07 | 0.019 | 52 | — | 180 °C |
| 4130 steel | 205 | 80 | 7,850 | 12 | — |
| stainless 304/321 | 193 | 77 | 7,900 | **17.3** | 870 °C |
| titanium | 110 | 44 | 4,500 | **8.6** | 400 °C |
| aluminium | 70 | 26 | 2,700 | 23 | 150 °C |
| kerosene | — | — | 810 | — | — |

**Emissivities**: oxidised stainless 0.6 · polished stainless 0.15 · **polished aluminium
0.05** · matt paint 0.9 · composite 0.9.

---

## 17. How to read a CFD readout from this project

A typical result:

```
Case: Phoenix, alpha 0°, 50 m/s
Cx 0.0152   Cz 0.009   Cm −0.009   (moments at x 1,191.5)
Installed thrust 111.3 N   Net force −90.8 N
DC60 0.092   swirl 3.4° / 23.6°   vent flow 0.125 kg/s
```

**Reads as follows.** At 50 m/s the drag is `Cx·q·S = 0.0152 × 1,531 × 0.878 = 20.4 N` against
111.3 N of installed thrust, hence **90.9 N in hand**: the aircraft accelerates briskly. The
`Cm` of −0.009 is **at the post-processing point**; transferred to the real CG it becomes
`−0.009 + 0.0902 × 0.009 = −0.008`, still nose-down, so a little up-elevon will be needed to
trim. The DC60 of 0.092 is very good, against a 0.30 threshold. The vent flow of 0.125 kg/s is
enough to reject the 2.9 kW of the bay with a 23 K temperature rise.

**The three reflex checks before using a result:**

1. **About which point are the moments reduced?** If it is 1,191.5, they must be transferred —
   and that is **9.02 % of MAC** of static margin at stake.
2. **Has the run converged?** A DC60 standard deviation of 0.030 over the last iterations, as at
   104 m/s, signals a genuinely unsteady separation: the mean remains usable, the instantaneous
   value does not.
3. **Which mass, which fuel state?** A load factor, a stall speed or a turn radius means nothing
   without the fill state of the cells.

> **A fourth reflex, on the file side**: `parametres.py` holds the default values of the
> post-processing, and they are not all up to date — `x_cg` there is 1.2589 m instead of 1.2564,
> `z_cg` is 0, so the z transfer of `Clβ` is **not** applied by the code, and the engine block
> still describes a JetCat P100-RX. The campaigns override these values through `campagne.py`; a
> run launched by hand does not.

---

## 18. Symbol index

### 18.1 In alphabetical order

| symbol | quantity | unit | § |
|---|---|---|---|
| `a` | position of the elastic axis, reduced | — | 13 |
| `A` | aspect ratio | — | 3.1, 5 |
| `Am` | area enclosed by the box | m² | 12 |
| `b` | span *(or section semi-chord in aeroelasticity)* | m | 5, 13 |
| `c` | chord, mean aerodynamic chord | m | 5 |
| `Cf` | friction coefficient | — | 11 |
| `Ch`, `Chδ` | hinge moment and its derivative | —, 1/rad | 13 |
| `Cl`, `Cm`, `Cn` | rolling, pitching, yawing moments | — | 6 |
| `CN` | normal force | — | 6, 7 |
| `cp` | specific heat capacity | J/kg·K | 10, 11 |
| `Cx`, `Cy`, `Cz` | drag, side force, lift | — | 6 |
| `D` | drag *(or hydraulic diameter)* | N, m | 6, 11 |
| `DC60` | distortion index | — | 10 |
| `E`, `G` | Young's and shear moduli | Pa | 12, 16 |
| `EI`, `GJ` | bending and torsional stiffness | N·m² | 12 |
| `f1` | first natural frequency | Hz | 12 |
| `g` | acceleration due to gravity | m/s² | 9, 16 |
| `h` | heat transfer coefficient *(or height)* | W/m²·K, m | 11, 12 |
| `h_e` | built-in depth | m | 12 |
| `Ixx`…`Ixz` | inertias and product of inertia | kg·m² | 15 |
| `k` | reduced frequency *(or conductivity, or trim-drag coefficient)* | —, W/m·K, — | 13, 11, 8 |
| `L` | lift *(or rolling moment, or length)* | N, N·m, m | 6, 12 |
| `M` | pitching moment *(or Mach number)* | N·m, — | 6, 10 |
| `ṁ` | mass flow rate | kg/s | 10 |
| `n` | load factor | "g" | 9, 12 |
| `Nu`, `Pr`, `St`, `Re` | Nusselt, Prandtl, Stanton, Reynolds numbers | — | 11 |
| `p`, `q`, `r` | roll, pitch, yaw rates | rad/s | 14 |
| `pt` | total pressure | Pa | 10 |
| `q` | dynamic pressure *(or shear flow, or pitch rate)* | Pa, N/m, rad/s | 6, 12, 14 |
| `R` | gas constant *(or turn radius, or fillet radius)* | J/kg·K, m | 9, 10, 12 |
| `rα²` | reduced radius of gyration | — | 13 |
| `S` | reference area | m² | 5 |
| `SM` | static margin | % of MAC | 8 |
| `T` | temperature *(or torque)* | K, N·m | 11, 12 |
| `t½`, `T2` | half-amplitude time, doubling time | s | 14 |
| `V`, `Vs`, `Vmax` | speed, stall speed, maximum speed | m/s | 9 |
| `xcg`, `xF`, `xref` | centre of gravity, neutral point, reference point | m | 5, 8 |
| `zcg` | height of the centre of gravity | m | 5, 7 |
| `xα` | CG – elastic axis offset, reduced | — | 13 |
| `α` | angle of attack *(or thermal expansion)* | °, 1/K | 2.2, 11 |
| `β` | sideslip | ° | 2.2 |
| `γ` | ratio of specific heats | — | 10 |
| `Γ` | dihedral / anhedral | ° | 3.1 |
| `δ` | deflection *(or boundary-layer thickness)* | °, m | 2.2, 3.2 |
| `ε` | emissivity | — | 11 |
| `ζ` | damping ratio | — | 14 |
| `λ` | taper ratio *(or eigenvalue)* | — | 3.1, 14 |
| `Λ` | sweep | ° | 3.1 |
| `μ` | dynamic viscosity *(or mass ratio)* | Pa·s, — | 11, 13 |
| `ρ` | density | kg/m³ | 5, 16 |
| `σ` | stress *(or Stefan-Boltzmann, or frequency ratio)* | Pa, W/m²·K⁴, — | 12, 11, 13 |
| `τ` | shear stress *(or roll time constant)* | Pa, s | 12, 14 |
| `φ` | bank angle | ° | 14 |
| `ω`, `ωn` | angular frequency, natural frequency | rad/s | 14 |

### 18.2 Symbols that denote more than one thing

Aeronautical notation is historically overloaded. **Here are the real collisions in this file —
to be checked before copying a formula from one chapter into another:**

| symbol | in aerodynamics / structure | in heat transfer / aeroelasticity |
|---|---|---|
| `b` | span (1.400 m) | **semi-chord of the representative section** (0.193 m) in §13 |
| `k` | trim-drag coefficient (9.2·10⁻⁵) | **reduced frequency** in §13, **conductivity** in §11 |
| `L` | lift | **rolling moment**, and **length** in §12 |
| `M` | pitching moment | **Mach number** in §10 |
| `q` | dynamic pressure | **shear flow** in §12, **pitch rate** in §14 |
| `R` | turn radius | **gas constant** in §10, **fillet radius** in §12 |
| `T` | torque | **temperature** in §11 |
| `α` | angle of attack | **thermal expansion** in §11 |
| `δ` | control deflection | **boundary-layer thickness** in §3.2 |
| `λ` | taper ratio | **eigenvalue** in §14 |
| `μ` | — | **viscosity** in §11, **mass ratio** in §13 |
| `σ` | stress | **Stefan-Boltzmann** in §11, **frequency ratio** in §13 |
| `τ` | shear | **roll time constant** in §14 |

> The most dangerous is **`b`**. Three lengths compete for this symbol: the span (1.400 m), the
> semi-chord of the flutter section (**0.193 m**) and the half-MAC (0.360 m), which is used
> nowhere but which one computes spontaneously on reading "c/2". Taking the span for the
> semi-chord throws `μ` and `rα²` out by a factor of 52. Next comes **`q`**, which appears in
> both senses a few lines apart in §12.
