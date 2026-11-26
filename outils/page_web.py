"""Page web 3D autonome : une scène VTK incluse dans ParaView Glance, la visionneuse web de Kitware.

Dans la page, chaque objet s'affiche, se masque et se recolore séparément (panneau de gauche).
Souris : clic gauche pour tourner, Maj + clic gauche pour déplacer, molette pour zoomer.
"""

import base64          # inclusion de la scène dans la page
import io              # archive de la scène en mémoire
import json            # description de la scène
import pathlib         # chemins des fichiers
import tempfile        # dossier temporaire de l'export
import urllib.request  # téléchargement de la visionneuse
import zipfile         # archive de la scène

import matplotlib     # palettes de couleur
import numpy as np    # calcul numérique
import pyvista as pv  # maillages
import vtk            # export de la scène


GLANCE = pathlib.Path(__file__).with_name("ParaViewGlance.html")  # page de base de la visionneuse (15 Mo)
GLANCE_URL = "https://kitware.github.io/glance/app/ParaViewGlance.html"


def ecrire_page_web(chemin, objets, echelles, camera):
    """Écrit la page web `chemin`.

    objets   : {nom affiché: (maillage, champ de couleur, champs gardés, opacité)}
    echelles : {champ: dict(cmap=palette matplotlib, clim=[min, max])}
    camera   : (position, point visé), z vers le haut
    """
    if not GLANCE.exists():  # téléchargée une seule fois
        urllib.request.urlretrieve(GLANCE_URL, GLANCE)

    # Scène VTK : un acteur par objet, allégé des champs inutiles
    rendu = vtk.vtkRenderer()
    scene = vtk.vtkRenderWindow()
    scene.SetOffScreenRendering(1)
    scene.AddRenderer(rendu)
    for maillage, champ, gardes, opacite in objets.values():
        maillage = maillage.copy() if isinstance(maillage, pv.PolyData) else maillage.extract_surface()
        maillage.cell_data.clear()
        for inutile in set(maillage.point_data.keys()) - set(gardes):
            del maillage.point_data[inutile]
        for garde in gardes:
            maillage.point_data[garde] = maillage.point_data[garde].astype(np.float32)
        mappeur = vtk.vtkPolyDataMapper()
        mappeur.SetInputData(maillage)
        mappeur.SetScalarModeToUsePointFieldData()
        mappeur.SelectColorArray(champ)
        acteur = vtk.vtkActor()
        acteur.SetMapper(mappeur)
        acteur.GetProperty().SetOpacity(opacite)
        rendu.AddActor(acteur)

    position, vise = camera
    rendu.GetActiveCamera().SetPosition(*position)
    rendu.GetActiveCamera().SetFocalPoint(*vise)
    rendu.GetActiveCamera().SetViewUp(0, 0, 1)
    rendu.ResetCameraClippingRange()
    scene.Render()

    with tempfile.TemporaryDirectory() as dossier:
        dossier = pathlib.Path(dossier) / "scene"
        export = vtk.vtkJSONSceneExporter()
        export.SetFileName(str(dossier))
        export.SetInput(scene)
        export.Write()

        # Noms des objets et échelles de couleur, que l'export ne renseigne pas
        index = json.loads((dossier / "index.json").read_text())
        for entree, (nom, (_, champ, _, _)) in zip(index["scene"], objets.items(), strict=True):
            entree["name"] = nom
            entree["mapper"].update(colorByArrayName=champ, colorMode=1, scalarMode=3)
        index["lookupTables"] = {champ: _echelle(**reglages) for champ, reglages in echelles.items()}
        (dossier / "index.json").write_text(json.dumps(index), encoding="utf-8")

        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zip_scene:
            for fichier in sorted(dossier.rglob("*")):
                if fichier.is_file():
                    zip_scene.write(fichier, fichier.relative_to(dossier).as_posix())

    # La scène est chargée par un script ajouté à la fin de la page de la visionneuse
    page = GLANCE.read_text(encoding="utf-8")
    fin = page.rindex("</body>")
    script = (
        "<script>\n"
        f'Glance.importBase64Dataset("resultats.vtkjs", "{base64.b64encode(archive.getvalue()).decode()}", '
        "glanceInstance.proxyManager);\n"
        "glanceInstance.showApp();\n"
        "</script>\n"
    )
    pathlib.Path(chemin).write_text(page[:fin] + script + page[fin:], encoding="utf-8")


def _echelle(cmap, clim, n=9):
    """Échelle de couleur au format des scènes ParaView : n couleurs de la palette entre clim[0] et clim[1]."""
    couleurs = matplotlib.colormaps[cmap](np.linspace(0, 1, n))
    return dict(clamping=True, colorSpace=0, hSVWrap=False, alpha=1, vectorComponent=0, vectorSize=-1,
                vectorMode=0, indexedLookup=0,
                nodes=[[float(v), *map(float, c[:3]), 0.5, 0] for v, c in zip(np.linspace(*clim, n), couleurs)])
