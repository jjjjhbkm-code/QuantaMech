import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io
import base64
from scipy.ndimage import convolve


def simp_topology_optimization(
    nelx: int           = 60,
    nely: int           = 30,
    volume_fraction: float = 0.4,
    penalty: float      = 3.0,
    min_density: float  = 1e-3,
    max_iterations: int = 80,
    load_case: str      = "cantilever"
) -> dict:
    """
    SIMP Topology Optimization.
    Finds optimal material distribution for minimum compliance.

    Args:
        nelx: Number of elements in X direction
        nely: Number of elements in Y direction
        volume_fraction: Target material fraction (0.4 = use 40% material)
        penalty: Penalization factor (usually 3)
        min_density: Minimum density to avoid singularity
        max_iterations: Maximum optimization iterations
        load_case: Type of loading (cantilever, bridge, michell)
    """

    # ── Initialize density field ─────────────────────────────
    x = np.full((nely, nelx), volume_fraction)

    # ── Setup FEA parameters ─────────────────────────────────
    ndof    = 2 * (nelx + 1) * (nely + 1)   # degrees of freedom
    KE      = get_stiffness_matrix()          # element stiffness

    # ── Setup loads and boundary conditions ──────────────────
    f, fixed_dofs, free_dofs = setup_load_case(
        load_case, nelx, nely, ndof
    )

    # ── Optimization history ──────────────────────────────────
    compliance_history = []
    change             = 1.0
    iteration          = 0

    print(f"Starting SIMP optimization: {nelx}x{nely} mesh, "
          f"vf={volume_fraction}, load={load_case}")

    while change > 0.01 and iteration < max_iterations:
        iteration += 1
        x_old = x.copy()

        # ── FEA: Assemble global stiffness ───────────────────
        K = assemble_stiffness(x, KE, nelx, nely, ndof, penalty, min_density)

        # ── Solve: K * u = f ─────────────────────────────────
        u = np.zeros(ndof)
        u = solve_system(K, f, fixed_dofs, free_dofs, ndof)

        # ── Compute compliance (objective) ───────────────────
        compliance = float(f @ u)
        compliance_history.append(compliance)

        # ── Compute sensitivities ────────────────────────────
        dc = compute_sensitivities(x, u, KE, nelx, nely, penalty, min_density)

        # ── Filter sensitivities ─────────────────────────────
        dc = filter_sensitivities(x, dc, nelx, nely, rmin=1.5)

        # ── Update densities (OC method) ─────────────────────
        x  = optimality_criteria(x, dc, volume_fraction, min_density)

        # ── Check convergence ─────────────────────────────────
        change = float(np.max(np.abs(x - x_old)))

        if iteration % 10 == 0:
            print(f"  Iter {iteration:3d} | "
                  f"Compliance={compliance:.4f} | "
                  f"Change={change:.4f}")

    print(f"✅ Optimization done in {iteration} iterations")

    # ── Generate visualizations ───────────────────────────────
    design_img   = generate_design_image(x, load_case, nelx, nely)
    history_img  = generate_history_plot(compliance_history)
    variants     = generate_design_variants(x, volume_fraction)

    # ── Compute metrics ───────────────────────────────────────
    actual_vf    = float(np.mean(x))
    solid_ratio  = float(np.mean(x > 0.5))
    void_ratio   = float(np.mean(x < 0.1))
    final_comp   = compliance_history[-1] if compliance_history else 0
    initial_comp = compliance_history[0]  if compliance_history else 1
    improvement  = (1 - final_comp / (initial_comp + 1e-10)) * 100

    return {
        "load_case":         load_case,
        "mesh":              {"nelx": nelx, "nely": nely},
        "parameters": {
            "volume_fraction": volume_fraction,
            "penalty":         penalty,
            "iterations_run":  iteration,
        },
        "results": {
            "final_compliance":    round(final_comp,  4),
            "initial_compliance":  round(initial_comp, 4),
            "improvement_percent": round(improvement,  2),
            "actual_volume_fraction": round(actual_vf, 4),
            "solid_element_ratio": round(solid_ratio,  4),
            "void_element_ratio":  round(void_ratio,   4),
            "converged":           change <= 0.01,
        },
        "design_image_base64":   design_img,
        "history_image_base64":  history_img,
        "design_variants":       variants,
        "density_matrix":        x.tolist(),
        "compliance_history":    compliance_history,
        "method":                "SIMP Topology Optimization",
        "status":                "success"
    }


def get_stiffness_matrix() -> np.ndarray:
    """Return 8x8 element stiffness matrix for plane stress."""
    E  = 1.0
    nu = 0.3
    k  = np.array([
         1/2-nu/6,  1/8+nu/8, -1/4-nu/12, -1/8+3*nu/8,
        -1/4+nu/12, -1/8-nu/8,  nu/6,       1/8-3*nu/8
    ])
    KE = E / (1 - nu**2) * np.array([
        [ k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7]],
        [ k[1], k[0], k[7], k[6], k[5], k[4], k[3], k[2]],
        [ k[2], k[7], k[0], k[5], k[6], k[3], k[4], k[1]],
        [ k[3], k[6], k[5], k[0], k[7], k[2], k[1], k[4]],
        [ k[4], k[5], k[6], k[7], k[0], k[1], k[2], k[3]],
        [ k[5], k[4], k[3], k[2], k[1], k[0], k[7], k[6]],
        [ k[6], k[3], k[4], k[1], k[2], k[7], k[0], k[5]],
        [ k[7], k[2], k[1], k[4], k[3], k[6], k[5], k[0]]
    ])
    return KE


def setup_load_case(load_case, nelx, nely, ndof):
    """Setup loads and boundary conditions for different cases."""
    f         = np.zeros(ndof)
    fixed_dofs= []

    if load_case == "cantilever":
        # Fixed left wall, load at right center
        load_node = (nelx) * (nely + 1) + nely // 2
        f[2 * load_node + 1] = -1.0

        for i in range(nely + 1):
            fixed_dofs += [2*i, 2*i+1]

    elif load_case == "bridge":
        # Fixed bottom corners, load at top center
        load_node = (nelx // 2) * (nely + 1)
        f[2 * load_node + 1] = -1.0

        # Fix bottom left and right corners
        fixed_dofs += [0, 1]
        fixed_dofs += [
            2 * nelx * (nely + 1),
            2 * nelx * (nely + 1) + 1
        ]

    elif load_case == "michell":
        # Simply supported beam with center load
        load_node = (nelx // 2) * (nely + 1) + nely
        f[2 * load_node + 1] = -1.0

        for i in range(nely + 1):
            fixed_dofs += [2*i, 2*i+1]
        for i in range(nely + 1):
            fixed_dofs += [
                2 * nelx * (nely + 1) + 2*i + 1
            ]
    else:
        # Default cantilever
        load_node = (nelx) * (nely + 1) + nely // 2
        f[2 * load_node + 1] = -1.0
        for i in range(nely + 1):
            fixed_dofs += [2*i, 2*i+1]

    fixed_dofs = list(set(fixed_dofs))
    free_dofs  = list(
        set(range(ndof)) - set(fixed_dofs)
    )
    return f, fixed_dofs, free_dofs


def assemble_stiffness(x, KE, nelx, nely, ndof, penalty, min_density):
    """Assemble global stiffness matrix."""
    from scipy.sparse import lil_matrix
    K = lil_matrix((ndof, ndof))

    for ely in range(nely):
        for elx in range(nelx):
            n1  = (nely + 1) * elx       + ely
            n2  = (nely + 1) * (elx + 1) + ely
            edof= np.array([
                2*n1,   2*n1+1,
                2*n2,   2*n2+1,
                2*n2+2, 2*n2+3,
                2*n1+2, 2*n1+3
            ])
            density = (
                min_density +
                (1 - min_density) * x[ely, elx] ** penalty
            )
            ke = density * KE
            for i in range(8):
                for j in range(8):
                    K[edof[i], edof[j]] += ke[i, j]

    return K.tocsr()


def solve_system(K, f, fixed_dofs, free_dofs, ndof):
    """Solve K*u=f with boundary conditions."""
    from scipy.sparse.linalg import spsolve
    u          = np.zeros(ndof)
    K_free     = K[np.ix_(free_dofs, free_dofs)]
    f_free     = f[free_dofs]
    u[free_dofs] = spsolve(K_free, f_free)
    return u


def compute_sensitivities(x, u, KE, nelx, nely, penalty, min_density):
    """Compute compliance sensitivities."""
    dc = np.zeros((nely, nelx))

    for ely in range(nely):
        for elx in range(nelx):
            n1   = (nely + 1) * elx       + ely
            n2   = (nely + 1) * (elx + 1) + ely
            edof = np.array([
                2*n1, 2*n1+1, 2*n2, 2*n2+1,
                2*n2+2, 2*n2+3, 2*n1+2, 2*n1+3
            ])
            ue = u[edof]
            dc[ely, elx] = (
                -penalty *
                (min_density + (1-min_density) * x[ely,elx]**(penalty-1)) *
                (ue @ KE @ ue)
            )
    return dc


def filter_sensitivities(x, dc, nelx, nely, rmin=1.5):
    """Apply sensitivity filter to avoid checkerboard patterns."""
    dcf  = np.zeros_like(dc)
    rmin_int = int(np.floor(rmin))

    for ely in range(nely):
        for elx in range(nelx):
            total = 0.0
            for ely2 in range(
                max(ely - rmin_int, 0),
                min(ely + rmin_int + 1, nely)
            ):
                for elx2 in range(
                    max(elx - rmin_int, 0),
                    min(elx + rmin_int + 1, nelx)
                ):
                    fac = rmin - np.sqrt(
                        (elx-elx2)**2 + (ely-ely2)**2
                    )
                    if fac > 0:
                        total           += fac * x[ely2, elx2]
                        dcf[ely, elx]   += fac * x[ely2, elx2] * dc[ely2, elx2]
            dcf[ely, elx] /= (x[ely, elx] * total + 1e-10)
    return dcf


def optimality_criteria(x, dc, vf, min_density, move=0.2):
    """Update densities using Optimality Criteria method."""
    l1, l2 = 0.0, 1e9
    xnew   = np.zeros_like(x)

    while (l2 - l1) / (l2 + l1) > 1e-3:
        lmid = 0.5 * (l1 + l2)
        xnew = np.maximum(
            min_density,
            np.maximum(
                x - move,
                np.minimum(
                    1.0,
                    np.minimum(
                        x + move,
                        x * np.sqrt(-dc / (lmid + 1e-10))
                    )
                )
            )
        )
        if np.mean(xnew) > vf:
            l1 = lmid
        else:
            l2 = lmid
    return xnew


def generate_design_image(x, load_case, nelx, nely) -> str:
    """Generate optimized design visualization."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Raw density plot
    axes[0].imshow(
        1 - x, cmap="gray",
        interpolation="nearest",
        aspect="auto"
    )
    axes[0].set_title(
        f"Optimized Topology\n({load_case.capitalize()})",
        fontsize=12
    )
    axes[0].set_xlabel("X elements")
    axes[0].set_ylabel("Y elements")
    axes[0].axis("off")

    # Thresholded binary design
    x_binary = (x > 0.5).astype(float)
    axes[1].imshow(
        1 - x_binary, cmap="gray",
        interpolation="nearest",
        aspect="auto"
    )
    axes[1].set_title(
        "Binary Design (threshold=0.5)",
        fontsize=12
    )
    axes[1].axis("off")

    plt.suptitle(
        "QuantaMech — AI Generative Design",
        fontsize=14, fontweight="bold"
    )
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def generate_history_plot(compliance_history) -> str:
    """Plot compliance convergence history."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(compliance_history, "b-", linewidth=2)
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Compliance (lower = stiffer)")
    ax.set_title("Optimization Convergence History")
    ax.grid(True, alpha=0.3)
    ax.fill_between(
        range(len(compliance_history)),
        compliance_history,
        alpha=0.2
    )

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def generate_design_variants(x, volume_fraction) -> list:
    """Generate 3 design variants at different thresholds."""
    variants = []
    thresholds = [0.3, 0.5, 0.7]

    for thresh in thresholds:
        binary      = (x > thresh).astype(float)
        material_use = float(np.mean(binary))
        variants.append({
            "threshold":        thresh,
            "material_usage":   round(material_use, 3),
            "weight_reduction": round((1 - material_use) * 100, 1),
            "description": (
                "Lightweight design"  if thresh == 0.7 else
                "Balanced design"     if thresh == 0.5 else
                "Conservative design"
            )
        })
    return variants