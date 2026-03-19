import os
os.environ["DDE_BACKEND"] = "pytorch"

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import deepxde as dde
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io
import base64
from app.services.pinn.cache import get_cached_result, save_to_cache


def solve_heat_conduction(
    length: float   = 1.0,
    width: float    = 1.0,
    t_left: float   = 100.0,
    t_right: float  = 0.0,
    t_top: float    = 0.0,
    t_bottom: float = 0.0,
    epochs: int     = 5000
) -> dict:

    # ── Check Cache First ────────────────────────────────────
    params = {
        "length": length, "width": width,
        "t_left": t_left, "t_right": t_right,
        "t_top": t_top, "t_bottom": t_bottom,
        "epochs": epochs
    }
    cached = get_cached_result("heat_conduction", params)
    if cached:
        return cached

    # ── PDE ──────────────────────────────────────────────────
    def pde(x, y):
        dy_xx = dde.grad.hessian(y, x, i=0, j=0)
        dy_yy = dde.grad.hessian(y, x, i=1, j=1)
        return dy_xx + dy_yy

    geom = dde.geometry.Rectangle([0, 0], [length, width])

    def boundary_left(x, on_boundary):
        return on_boundary and np.isclose(x[0], 0)
    def boundary_right(x, on_boundary):
        return on_boundary and np.isclose(x[0], length)
    def boundary_top(x, on_boundary):
        return on_boundary and np.isclose(x[1], width)
    def boundary_bottom(x, on_boundary):
        return on_boundary and np.isclose(x[1], 0)

    bc_left   = dde.DirichletBC(geom, lambda x: t_left,   boundary_left)
    bc_right  = dde.DirichletBC(geom, lambda x: t_right,  boundary_right)
    bc_top    = dde.DirichletBC(geom, lambda x: t_top,    boundary_top)
    bc_bottom = dde.DirichletBC(geom, lambda x: t_bottom, boundary_bottom)

    data = dde.data.PDE(
        geom, pde,
        [bc_left, bc_right, bc_top, bc_bottom],
        num_domain=1000,
        num_boundary=200,
        num_test=500
    )

    net   = dde.nn.FNN([2] + [50] * 4 + [1], "tanh", "Glorot uniform")
    model = dde.Model(data, net)
    model.compile("adam", lr=1e-3)
    model.train(epochs=epochs, display_every=1000)

    # ── Predict on Grid ──────────────────────────────────────
    nx, ny = 20, 20
    x_vals = np.linspace(0, length, nx)
    y_vals = np.linspace(0, width,  ny)
    xx, yy = np.meshgrid(x_vals, y_vals)
    pts    = np.column_stack([xx.ravel(), yy.ravel()])
    T_pred = model.predict(pts).reshape(ny, nx)

    heatmap_b64 = generate_heatmap(T_pred, x_vals, y_vals, t_left, t_right)

    T_max    = float(np.max(T_pred))
    T_min    = float(np.min(T_pred))
    T_mean   = float(np.mean(T_pred))
    T_center = float(T_pred[ny//2, nx//2])
    grad_x   = float(np.mean(np.gradient(T_pred, axis=1)))
    grad_y   = float(np.mean(np.gradient(T_pred, axis=0)))

    result = {
        "problem_type": "heat_conduction_2d",
        "equation":     "∇²T = 0 (Laplace / Steady-state heat)",
        "domain":       {"length": length, "width": width},
        "boundary_conditions": {
            "left":   f"{t_left}°C",
            "right":  f"{t_right}°C",
            "top":    f"{t_top}°C",
            "bottom": f"{t_bottom}°C"
        },
        "results": {
            "T_max_celsius":    round(T_max,    2),
            "T_min_celsius":    round(T_min,    2),
            "T_mean_celsius":   round(T_mean,   2),
            "T_center_celsius": round(T_center, 2),
            "thermal_gradient": {
                "x_direction": round(grad_x, 4),
                "y_direction": round(grad_y, 4),
                "unit":        "°C/unit_length"
            }
        },
        "temperature_field": T_pred.tolist(),
        "heatmap_base64":    heatmap_b64,
        "training_epochs":   epochs,
        "backend":           "PyTorch",
        "solver":            "DeepXDE PINN v1.0",
        "status":            "success"
    }

    # ── Save to Cache ────────────────────────────────────────
    save_to_cache("heat_conduction", params, result)
    return result


def generate_heatmap(T_pred, x_vals, y_vals, t_left, t_right) -> str:
    fig, ax = plt.subplots(figsize=(8, 6))
    xx, yy  = np.meshgrid(x_vals, y_vals)
    cf = ax.contourf(xx, yy, T_pred, levels=50, cmap="hot")
    plt.colorbar(cf, ax=ax, label="Temperature (°C)")
    ax.contour(xx, yy, T_pred, levels=10, colors="white", alpha=0.3)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.set_title(
        f"2D Heat Conduction — PINN Solution\n"
        f"Left={t_left}°C | Right={t_right}°C"
    )
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def solve_fluid_flow(
    length: float        = 1.0,
    viscosity: float     = 0.001,
    pressure_grad: float = -1.0,
    channel_height: float= 0.1,
    epochs: int          = 3000
) -> dict:

    # ── Check Cache First ────────────────────────────────────
    params = {
        "viscosity":      viscosity,
        "pressure_grad":  pressure_grad,
        "channel_height": channel_height,
        "epochs":         epochs
    }
    cached = get_cached_result("fluid_flow", params)
    if cached:
        return cached

    dp_dx = pressure_grad
    mu    = viscosity
    H     = channel_height

    def pde(x, y):
        d2u_dy2 = dde.grad.hessian(y, x, i=0, j=0)
        return mu * d2u_dy2 - dp_dx

    geom = dde.geometry.Interval(0, H)
    bc1  = dde.DirichletBC(
        geom, lambda x: 0,
        lambda x, on: on and np.isclose(x[0], 0)
    )
    bc2  = dde.DirichletBC(
        geom, lambda x: 0,
        lambda x, on: on and np.isclose(x[0], H)
    )

    data  = dde.data.PDE(geom, pde, [bc1, bc2], num_domain=100, num_boundary=20)
    net   = dde.nn.FNN([1] + [32] * 3 + [1], "tanh", "Glorot uniform")
    model = dde.Model(data, net)
    model.compile("adam", lr=1e-3)
    model.train(epochs=epochs, display_every=1000)

    y_vals       = np.linspace(0, H, 50).reshape(-1, 1)
    u_pred       = model.predict(y_vals).flatten()
    u_analytical = (1/(2*mu)) * (-dp_dx) * (
        H * y_vals.flatten() - y_vals.flatten()**2
    )

    u_max_pred       = float(np.max(u_pred))
    u_max_analytical = float((-dp_dx * H**2) / (8 * mu))
    error_pct        = abs(
        u_max_pred - u_max_analytical
    ) / (u_max_analytical + 1e-10) * 100

    # ── Velocity Profile Plot ────────────────────────────────
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.plot(u_pred,       y_vals.flatten(), "b-",  label="PINN",       linewidth=2)
    ax.plot(u_analytical, y_vals.flatten(), "r--", label="Analytical", linewidth=2)
    ax.set_xlabel("Velocity (m/s)")
    ax.set_ylabel("Channel Height (m)")
    ax.set_title("1D Poiseuille Flow — PINN vs Analytical")
    ax.legend()
    ax.grid(True, alpha=0.3)
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    plot_b64 = base64.b64encode(buf.read()).decode("utf-8")

    result = {
        "problem_type": "poiseuille_flow_1d",
        "equation":     "μ·d²u/dy² = dP/dx",
        "parameters": {
            "viscosity":         mu,
            "pressure_gradient": dp_dx,
            "channel_height":    H,
        },
        "results": {
            "max_velocity_pinn":       round(u_max_pred,       6),
            "max_velocity_analytical": round(u_max_analytical, 6),
            "error_percent":           round(error_pct,        2),
            "accuracy_percent":        round(100 - error_pct,  2),
            "flow_assessment": (
                "✅ Excellent" if error_pct < 5  else
                "⚠️ Good"      if error_pct < 15 else
                "❌ Poor — increase epochs"
            ),
            "velocity_profile": u_pred.tolist(),
            "y_positions":      y_vals.flatten().tolist(),
        },
        "velocity_plot_base64": plot_b64,
        "training_epochs":      epochs,
        "backend":              "PyTorch",
        "solver":               "DeepXDE PINN v1.0",
        "status":               "success"
    }

    save_to_cache("fluid_flow", params, result)
    return result