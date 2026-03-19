import trimesh
import numpy as np
import io
from pathlib import Path


def parse_cad_file(file_bytes: bytes, filename: str) -> dict:
    ext = Path(filename).suffix.lower()

    if ext not in [".stl", ".obj"]:
        raise ValueError(f"Unsupported format: {ext}. Use .stl or .obj")

    mesh = trimesh.load(
        io.BytesIO(file_bytes),
        file_type=ext.strip("."),
        force="mesh"
    )

    if mesh is None or mesh.is_empty:
        raise ValueError("Could not parse file or mesh is empty")

    volume       = float(mesh.volume) if mesh.is_watertight else None
    surface_area = float(mesh.area)
    bounds       = mesh.bounds.tolist()
    extents      = mesh.extents.tolist()
    center_mass  = mesh.center_mass.tolist()

    bbox = {
        "x_min":  round(bounds[0][0], 4),
        "y_min":  round(bounds[0][1], 4),
        "z_min":  round(bounds[0][2], 4),
        "x_max":  round(bounds[1][0], 4),
        "y_max":  round(bounds[1][1], 4),
        "z_max":  round(bounds[1][2], 4),
        "length": round(extents[0], 4),
        "width":  round(extents[1], 4),
        "height": round(extents[2], 4),
    }

    mesh_stats = {
        "vertex_count":  len(mesh.vertices),
        "face_count":    len(mesh.faces),
        "edge_count":    len(mesh.edges),
        "is_watertight": bool(mesh.is_watertight),
        "is_convex":     bool(mesh.is_convex),
        "euler_number":  int(mesh.euler_number),
    }

    density   = 7850
    volume_m3 = (volume * 1e-9) if volume else None
    mass_kg   = round(density * volume_m3, 4) if volume_m3 else None

    mass_props = {
        "density_kg_m3": density,
        "volume_mm3":    round(volume, 4) if volume else None,
        "volume_m3":     round(volume_m3, 9) if volume_m3 else None,
        "mass_kg":       mass_kg,
        "surface_area_mm2": round(surface_area, 4),
        "center_of_mass": {
            "x": round(center_mass[0], 4),
            "y": round(center_mass[1], 4),
            "z": round(center_mass[2], 4),
        }
    }

    shape_type = classify_shape(extents, mesh_stats)
    features   = detect_advanced_features(mesh, extents, mesh_stats)
    tolerances = suggest_tolerances(shape_type, extents, features)
    machining  = recommend_machining(shape_type, features, extents)
    quality    = compute_quality_score(mesh_stats, features, volume, surface_area)

    return {
        "filename":                 filename,
        "file_format":              ext.strip(".").upper(),
        "bounding_box":             bbox,
        "mesh_stats":               mesh_stats,
        "mass_properties":          mass_props,
        "shape_classification":     shape_type,
        "detected_features":        features,
        "tolerance_suggestions":    tolerances,
        "machining_recommendation": machining,
        "design_quality":           quality,
        "analysis_status":          "success"
    }


def classify_shape(extents: list, mesh_stats: dict) -> str:
    l, w, h = sorted(extents, reverse=True)
    if l == 0:
        return "unknown"
    ratio_lw = l / max(w, 0.001)
    ratio_lh = l / max(h, 0.001)

    if ratio_lw > 5 and ratio_lh > 5:
        return "shaft_or_rod"
    elif ratio_lw < 1.3 and ratio_lh < 1.3:
        return "cubic_block"
    elif ratio_lw < 2 and ratio_lh > 3:
        return "plate_or_disc"
    elif mesh_stats["is_convex"]:
        return "convex_solid"
    else:
        return "complex_geometry"


def detect_advanced_features(mesh, extents: list, mesh_stats: dict) -> dict:
    features = {
        "thin_walls_detected":  False,
        "sharp_edges_detected": False,
        "symmetry_likely":      False,
        "hollow_detected":      False,
        "holes_detected":       0,
        "fillet_likelihood":    "none",
        "chamfer_likelihood":   "none",
        "undercuts_detected":   False,
        "surface_complexity":   "simple",
        "re_entrant_features":  False,
    }

    max_dim = max(extents)

    if mesh.is_watertight and mesh.volume > 0:
        sa_vol_ratio = mesh.area / mesh.volume
        features["thin_walls_detected"] = bool(sa_vol_ratio > 0.5)
        features["hollow_detected"]     = bool(sa_vol_ratio > 1.0)

    dist = np.linalg.norm(mesh.center_mass - mesh.centroid)
    features["symmetry_likely"] = bool(dist < max_dim * 0.05)

    euler = mesh_stats["euler_number"]
    if euler < 2:
        features["holes_detected"] = max(0, (2 - euler) // 2)

    try:
        angles    = trimesh.graph.face_adjacency(mesh=mesh, return_pairs=False)
        angle_arr = np.array(angles)

        sharp_count = int(np.sum(angle_arr < np.radians(30)))
        features["sharp_edges_detected"] = bool(sharp_count > 5)

        smooth_transitions = int(np.sum(
            (angle_arr > np.radians(160)) & (angle_arr < np.radians(179))
        ))
        fillet_ratio = smooth_transitions / max(len(angle_arr), 1)
        if fillet_ratio > 0.3:
            features["fillet_likelihood"] = "high"
        elif fillet_ratio > 0.1:
            features["fillet_likelihood"] = "medium"
        else:
            features["fillet_likelihood"] = "low"

        chamfer_transitions = int(np.sum(
            (angle_arr > np.radians(120)) & (angle_arr < np.radians(150))
        ))
        chamfer_ratio = chamfer_transitions / max(len(angle_arr), 1)
        if chamfer_ratio > 0.2:
            features["chamfer_likelihood"] = "high"
        elif chamfer_ratio > 0.05:
            features["chamfer_likelihood"] = "medium"
        else:
            features["chamfer_likelihood"] = "low"

    except Exception:
        pass

    if mesh_stats["face_count"] > 10000:
        features["surface_complexity"] = "very_complex"
    elif mesh_stats["face_count"] > 2000:
        features["surface_complexity"] = "complex"
    elif mesh_stats["face_count"] > 200:
        features["surface_complexity"] = "moderate"
    else:
        features["surface_complexity"] = "simple"

    normals  = mesh.face_normals
    downward = np.sum(normals[:, 2] < -0.7)
    ratio    = downward / max(len(normals), 1)
    features["re_entrant_features"] = bool(ratio > 0.15)
    features["undercuts_detected"]  = bool(ratio > 0.25)

    return features


def suggest_tolerances(shape_type: str, extents: list, features: dict) -> dict:
    max_dim = max(extents)

    if max_dim < 30:
        linear_tol = "±0.1 mm (ISO 2768-f)"
    elif max_dim < 120:
        linear_tol = "±0.2 mm (ISO 2768-m)"
    elif max_dim < 400:
        linear_tol = "±0.3 mm (ISO 2768-c)"
    else:
        linear_tol = "±0.5 mm (ISO 2768-v)"

    suggestions = {
        "linear_tolerance":   linear_tol,
        "angular_tolerance":  "±30' (ISO 2768-m)",
        "surface_roughness":  "Ra 1.6 μm (general)",
        "flatness":           f"±{round(max_dim * 0.001, 3)} mm",
        "cylindricity":       "N/A",
        "position_tolerance": f"±{round(max_dim * 0.002, 3)} mm",
    }

    if shape_type == "shaft_or_rod":
        suggestions["fit_recommendation"] = "h6/H7 clearance fit"
        suggestions["surface_roughness"]  = "Ra 0.8 μm (shaft surface)"
        suggestions["cylindricity"]       = f"±{round(max_dim * 0.0005, 4)} mm"

    if features.get("holes_detected", 0) > 0:
        suggestions["hole_tolerance"]     = "H7 (standard hole fit)"
        suggestions["position_tolerance"] = f"±{round(max_dim * 0.001, 3)} mm (tight)"

    if features.get("thin_walls_detected"):
        suggestions["wall_thickness_note"] = "Thin walls detected — verify min 1.5mm wall"

    return suggestions


def recommend_machining(shape_type: str, features: dict, extents: list) -> dict:
    processes   = []
    notes       = []
    difficulty  = "medium"
    setup_count = 1

    if shape_type == "shaft_or_rod":
        processes = ["CNC Turning", "Cylindrical Grinding"]
        notes.append("Suitable for lathe operations")
    elif shape_type == "plate_or_disc":
        processes = ["CNC Milling", "Surface Grinding"]
        notes.append("Face milling recommended for flatness")
    elif shape_type == "cubic_block":
        processes = ["CNC Milling (3-axis)"]
        notes.append("Standard 3-axis milling sufficient")
    else:
        processes = ["CNC Milling (5-axis)", "EDM"]
        difficulty = "hard"
        notes.append("Complex geometry may require 5-axis machining")

    if features.get("holes_detected", 0) > 0:
        processes.append("Drilling / Boring")
        notes.append(f"{features['holes_detected']} hole(s) detected")

    if features.get("undercuts_detected"):
        processes.append("EDM / Special Tooling")
        difficulty = "hard"
        notes.append("Undercuts require special tooling or EDM")
        setup_count += 1

    if features.get("thin_walls_detected"):
        notes.append("Thin walls — use high-speed machining with coolant")
        difficulty = "hard"

    if features.get("fillet_likelihood") == "high":
        notes.append("Fillets detected — use ball-end mill for finishing")

    return {
        "recommended_processes":   processes,
        "difficulty":              difficulty,
        "estimated_setups":        setup_count,
        "notes":                   notes,
        "raw_material_suggestion": suggest_raw_material(shape_type, extents)
    }


def suggest_raw_material(shape_type: str, extents: list) -> str:
    if shape_type == "shaft_or_rod":
        return f"Round bar stock ⌀{round(max(extents[0], extents[1]) * 1.1, 1)} mm"
    elif shape_type == "plate_or_disc":
        return f"Plate stock {round(extents[0]*1.1,1)} × {round(extents[1]*1.1,1)} × {round(extents[2]*1.1,1)} mm"
    else:
        return f"Block stock {round(extents[0]*1.1,1)} × {round(extents[1]*1.1,1)} × {round(extents[2]*1.1,1)} mm"


def compute_quality_score(mesh_stats: dict, features: dict, volume, surface_area) -> dict:
    score  = 100
    issues = []
    tips   = []

    if not mesh_stats["is_watertight"]:
        score -= 20
        issues.append("Mesh is not watertight — open surfaces detected")
        tips.append("Fix open edges in CAD software before manufacturing")

    if features.get("thin_walls_detected"):
        score -= 15
        issues.append("Thin walls may cause manufacturing issues")
        tips.append("Increase wall thickness to minimum 1.5mm")

    if features.get("undercuts_detected"):
        score -= 10
        issues.append("Undercuts increase manufacturing complexity")
        tips.append("Redesign to eliminate undercuts if possible")

    if features.get("sharp_edges_detected"):
        score -= 5
        issues.append("Sharp edges detected — stress concentration risk")
        tips.append("Add fillets (R ≥ 0.5mm) to sharp edges")

    if mesh_stats["face_count"] < 10 and not mesh_stats["is_convex"]:
        score -= 10
        issues.append("Very low polygon count — model may lack detail")
        tips.append("Refine mesh in CAD for accurate analysis")

    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D"

    return {
        "score":                score,
        "grade":                grade,
        "issues":               issues,
        "tips":                 tips,
        "manufacturing_ready":  score >= 75
    }