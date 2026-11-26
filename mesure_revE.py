"""Mesures des campagnes rev E et suivantes, à lancer juste après main.py : le calcul suivant écrase les champs bruts.

Sections du tube et de la baie (débit, pression statique, température) depuis cas_openfoam, écrites en JSON.

    python mesure_revE.py <fichier de sortie> <débit du jet en kg/s>
"""

import json
import pathlib
import sys

import numpy as np
import pyvista as pv

case = pathlib.Path("cas_openfoam")
sortie, debit_jet = pathlib.Path(sys.argv[1]), float(sys.argv[2])
calcul = json.loads((case / "parametres.json").read_text())
p_amb = calcul["p_amb"]
entier = 2 if calcul["demi_avion"] else 1

lecteur = pv.POpenFOAMReader(str(case / "case.foam"))
lecteur.set_active_time_value(lecteur.time_values[-1])
fluide = lecteur.read()["internalMesh"]


def section(x, y):
    """Bilan de la zone connexe de la coupe x (m) qui contient le point (x, y, 0), ou None si ce point est dans la matière."""
    if not pv.PolyData(np.array([[x, y, 0.0]])).sample(fluide)["vtkValidPointMask"].astype(bool)[0]:
        return None
    coupe = fluide.slice(normal="x", origin=(x, 0, 0)).connectivity("closest", closest_point=(x, y, 0.0))
    coupe = coupe.compute_cell_sizes(length=False, volume=False)
    A, rho, Ux = coupe["Area"], coupe.cell_data["rho"], coupe.cell_data["U"][:, 0]
    p, T = coupe.cell_data["p"] - p_amb, coupe.cell_data["T"] - 273.15
    q = rho * Ux * A
    return dict(aire_mm2=float(entier * A.sum() * 1e6), debit=float(entier * q.sum()),
                p=float(np.average(p, weights=A)), p_min=float(p.min()), p_max=float(p.max()),
                T=float(np.average(T, weights=np.abs(q) + 1e-12)), T_max=float(T.max()))


mesures = dict(
    geometrie=calcul["geometrie"], debit_jet=debit_jet,
    tube={str(x): section(x, 0.001) for x in (1.70, 1.80, 1.90, 1.98)},
    baie={str(x): section(x, y) for x, y in ((1.60, 0.075), (1.70, 0.073), (1.80, 0.068), (1.90, 0.06))},
    sortie_baie=section(1.994, 0.053),
)
mesures["debit_tube"] = mesures["tube"]["1.7"]["debit"]
mesures["debit_secondaire"] = mesures["debit_tube"] - debit_jet
sortie.write_text(json.dumps(mesures, indent=1), encoding="utf-8")
print(json.dumps(mesures))
