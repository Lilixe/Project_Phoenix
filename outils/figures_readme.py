"""Figures du README (docs/img/) : pression sur la peau, coupe de symétrie, polaire Phoenix.

    python outils/figures_readme.py            # les trois figures
    python outils/figures_readme.py --polaire  # la polaire seule (pas besoin du cas OpenFOAM)

Les deux vues de pression lisent le dernier temps de cas_openfoam/ (cas de référence Phoenix,
50 m/s, alpha 0, dérapage 0) : seules les frontières sont chargées, pas le maillage volumique.
La polaire lit resultats/polaire_Phoenix_50ms.csv.
"""

import pathlib  # chemins
import sys      # arguments

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # graphiques
from matplotlib.colors import LinearSegmentedColormap
import numpy as np                                  # calcul numérique

PROJET = pathlib.Path(__file__).resolve().parent.parent
SORTIE = PROJET / "docs" / "img"
U_INF, RHO, P_AMB = 50.0, 1.225, 101325.0
Q_INF = 0.5 * RHO * U_INF ** 2

ENCRE, ENCRE_2, GRILLE, SERIE = "#191919", "#666666", "#e7e7e7", "#257de0"
# Divergente : deux pôles bleu / rouge, milieu gris neutre (Cp = 0)
CP_CMAP = LinearSegmentedColormap.from_list("cp", ["#0b3d91", "#257de0", "#efefef", "#e0533a", "#8f1d0e"])
CP_LIM = (-1.0, 1.0)


def style_axes(ax):
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(ENCRE_2)
    ax.tick_params(colors=ENCRE_2, labelsize=9)
    ax.grid(color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def polaire():
    d = np.genfromtxt(PROJET / "resultats" / "polaire_Phoenix_50ms.csv", delimiter=";", names=True, skip_header=2)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), dpi=150)
    trace = dict(color=SERIE, linewidth=2, marker="o", markersize=6,
                 markeredgecolor="white", markeredgewidth=1.5)
    for ax, (x, y, tx, ty, titre) in zip(axes, [
        (d["alpha"], d["Cz"], "angle of attack α (°)", "lift coefficient CL", "Lift curve"),
        (d["Cx"], d["Cz"], "drag coefficient CD (external skin)", "lift coefficient CL", "Drag polar"),
        (d["alpha"], d["finesse"], "angle of attack α (°)", "lift-to-drag ratio L/D", "Lift-to-drag ratio"),
    ]):
        style_axes(ax)
        ax.plot(x, y, **trace)
        ax.set_xlabel(tx, color=ENCRE_2, fontsize=9)
        ax.set_ylabel(ty, color=ENCRE_2, fontsize=9)
        ax.set_title(titre, loc="left", color=ENCRE, fontsize=11)
    i = int(np.argmax(d["finesse"]))
    axes[2].annotate(f"max {d['finesse'][i]:.1f} at α = {d['alpha'][i]:.0f}°", (d["alpha"][i], d["finesse"][i]),
                     xytext=(8, -4), textcoords="offset points", color=ENCRE, fontsize=9)
    fig.suptitle("Phoenix — RANS k-ω SST, 50 m/s, sideslip 0°, engine running  "
                 "(S = 0.878 m², external skin forces)", x=0.01, ha="left", color=ENCRE, fontsize=10)
    fig.tight_layout()
    fig.savefig(SORTIE / "Phoenix_polar.png", facecolor="white")
    plt.close(fig)


def frontieres():
    import pyvista as pv
    r = pv.OpenFOAMReader(str(PROJET / "cas_openfoam" / "case.foam"))
    r.disable_all_patch_arrays()
    for nom in ("patch/jet", "patch/symetrie"):
        r.enable_patch_array(nom)
    r.cell_to_point_creation = True
    r.set_active_time_value(r.time_values[-1])
    b = r.read()["boundary"]
    peau, sym = b["jet"], b["symetrie"]
    for m in (peau, sym):
        m.point_data["Cp"] = (m.point_data["p"] - P_AMB) / Q_INF
    return peau, sym


def pression_peau(peau):
    import pyvista as pv
    miroir = peau.reflect((0, 1, 0), point=(0, 0, 0))  # calcul en demi-avion
    miroir.flip_faces(inplace=True)                      # le miroir inverse les normales
    avion = peau.merge(miroir).extract_surface()
    images = []
    for vue in (1, -1):                                  # dessus, dessous
        p = pv.Plotter(off_screen=True, window_size=(1100, 1500))
        p.set_background("white")
        p.add_mesh(avion, scalars="Cp", cmap=CP_CMAP, clim=CP_LIM, show_scalar_bar=False,
                   smooth_shading=True, ambient=0.45, diffuse=0.6, specular=0.0)
        p.camera_position = [(1.0, 0, 6 * vue), (1.0, 0, 0), (-1, 0, 0)]  # nez vers le haut de l'image
        p.enable_parallel_projection()
        p.camera.parallel_scale = 1.06
        images.append(p.screenshot(return_img=True))
        p.close()
    fig = plt.figure(figsize=(10, 7.4), dpi=150)
    for k, (img, titre) in enumerate(zip(images, ["upper surface", "lower surface"])):
        ax = fig.add_axes([0.01 + 0.44 * k, 0.02, 0.43, 0.88])
        ax.imshow(img)
        ax.set_axis_off()
        ax.set_title(titre, loc="left", color=ENCRE_2, fontsize=10)
    barre(fig, [0.9, 0.15, 0.015, 0.6])
    fig.suptitle("Phoenix — surface pressure coefficient Cp, 50 m/s, α = 0°, engine running",
                 x=0.01, ha="left", color=ENCRE, fontsize=11)
    fig.savefig(SORTIE / "Phoenix_cp_surface.png", facecolor="white")
    plt.close(fig)


def pression_symetrie(peau, sym):
    import pyvista as pv
    zone = sym.clip_box((-0.25, 2.6, -0.01, 0.01, -0.45, 0.45), invert=False)
    p = pv.Plotter(off_screen=True, window_size=(2000, 760))
    p.set_background("white")
    p.add_mesh(zone, scalars="Cp", cmap=CP_CMAP, clim=CP_LIM, show_scalar_bar=False, lighting=False)
    p.add_mesh(peau, color="#d9d9d9", smooth_shading=True)  # demi-avion vu du côté plein, devant le plan
    p.camera_position = [(1.17, -8, 0), (1.17, 0, 0), (0, 0, 1)]
    p.enable_parallel_projection()
    p.camera.parallel_scale = 0.40
    img = p.screenshot(return_img=True)
    p.close()
    fig = plt.figure(figsize=(12, 4.6), dpi=150)
    ax = fig.add_axes([0.0, 0.02, 0.91, 0.88])
    ax.imshow(img)
    ax.set_axis_off()
    barre(fig, [0.925, 0.12, 0.012, 0.7])
    fig.suptitle("Phoenix — Cp on the symmetry plane: intake, internal duct and engine exhaust, 50 m/s, α = 0°",
                 x=0.01, ha="left", color=ENCRE, fontsize=11)
    fig.savefig(SORTIE / "Phoenix_cp_symmetry.png", facecolor="white")
    plt.close(fig)


def barre(fig, rect):
    cax = fig.add_axes(rect)
    cb = fig.colorbar(plt.cm.ScalarMappable(matplotlib.colors.Normalize(*CP_LIM), CP_CMAP), cax=cax)
    cb.set_label("Cp", color=ENCRE_2)
    cb.outline.set_visible(False)
    cax.tick_params(colors=ENCRE_2, labelsize=8)


if __name__ == "__main__":
    SORTIE.mkdir(parents=True, exist_ok=True)
    polaire()
    if "--polaire" not in sys.argv:
        peau, sym = frontieres()
        pression_peau(peau)
        pression_symetrie(peau, sym)
    print("figures écrites dans", SORTIE)
