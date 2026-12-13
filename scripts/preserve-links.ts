// Keep previously shared URLs working after a clean Quarto build.
// The organized sources remain the only copies to edit.
const aliases: Record<string, string> = {
  "assets/Maps/peppertree-site-visits-thrips-detections.html": "assets/interactive-maps/peppertree-site-visits-thrips-detections.html",
  "assets/Maps/total-thrips-released-by-county.html": "assets/interactive-maps/total-thrips-released-by-county.html",
  "files/James-Moran-Resume.pdf": "files/cv/james-moran-cv.pdf",
  "files/P2P.pdf": "files/presentations/biological-control-and-eutrophication.pdf",
  "files/papers/tree-health-field-assessment.pdf": "files/presentations/tree-health-field-assessment.pdf",
  "files/orange-creek-priority-map.pdf": "files/maps/orange-creek-priority-map.pdf",
  "files/maple-leafcutter-moth.pdf": "files/fact-sheets/maple-leafcutter-purple.pdf",
  "files/maple-leafcutter-purple-dec-2026.pdf": "files/fact-sheets/maple-leafcutter-purple.pdf",
  "files/maple-leafcutter-moth-uf.pdf": "files/fact-sheets/maple-leafcutter-uf-ifas.pdf",
  "files/chicago-gi/chicago-workflow-diagram.R": "code/chicago/chicago-workflow-diagram.R",
  "files/chicago-gi/chicago-map-and-regression.R": "code/chicago/chicago-map-and-regression.R",
  "files/chicago-gi/urban-heat-island-diagram.R": "code/chicago/urban-heat-island-diagram.R",
  "files/gis-programming/assignment-02.py": "code/gis-programming/assignment-02-factorial.py",
  "files/gis-programming/assignment-03.py": "code/gis-programming/assignment-03-road-network-node-degree.py",
  "files/gis-programming/assignment-04.py": "code/gis-programming/assignment-04-kernel-density.py",
  "files/gis-programming/assignment-05.py": "code/gis-programming/assignment-05-spatial-inventory.py",
  "files/gis-programming/assignment-06.py": "code/gis-programming/assignment-06-parcel-proximity.py",
  "files/gis-programming/assignment-07.py": "code/gis-programming/assignment-07-gps-polygons.py",
  "files/gis-programming/assignment-08.py": "code/gis-programming/assignment-08-inundation-scenarios.py",
  "files/gis-programming/assignment-09.py": "code/gis-programming/assignment-09-k-means-clustering.py",
  "files/gis-programming/assignment-10-ports.ipynb": "code/gis-programming/assignment-10-us-ports.ipynb",
  "files/gis-programming/assignment-11.py": "code/gis-programming/assignment-11-gps-track-analysis.py",
  "files/gis-programming/assignment-12.py": "code/gis-programming/assignment-12-park-convex-hulls.py"
};
const output = Deno.env.get("QUARTO_PROJECT_OUTPUT_DIR") || "docs";
for (const [oldPath, currentPath] of Object.entries(aliases)) {
  const target = output + "/" + oldPath;
  await Deno.mkdir(target.slice(0, target.lastIndexOf("/")), { recursive: true });
  await Deno.copyFile(output + "/" + currentPath, target);
}
