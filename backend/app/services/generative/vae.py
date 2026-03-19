import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io
import base64


class VAEEncoder(nn.Module):
    """Encodes a design into latent space."""
    def __init__(self, input_dim: int, latent_dim: int = 16):
        super().__init__()
        self.fc1     = nn.Linear(input_dim, 256)
        self.fc2     = nn.Linear(256, 128)
        self.fc_mu   = nn.Linear(128, latent_dim)
        self.fc_logv = nn.Linear(128, latent_dim)

    def forward(self, x):
        h     = F.relu(self.fc1(x))
        h     = F.relu(self.fc2(h))
        mu    = self.fc_mu(h)
        logv  = self.fc_logv(h)
        return mu, logv


class VAEDecoder(nn.Module):
    """Decodes latent vector back to design."""
    def __init__(self, latent_dim: int, output_dim: int):
        super().__init__()
        self.fc1 = nn.Linear(latent_dim, 128)
        self.fc2 = nn.Linear(128, 256)
        self.fc3 = nn.Linear(256, output_dim)

    def forward(self, z):
        h = F.relu(self.fc1(z))
        h = F.relu(self.fc2(h))
        return torch.sigmoid(self.fc3(h))


class DesignVAE(nn.Module):
    """Full VAE for design generation."""
    def __init__(self, design_dim: int, latent_dim: int = 16):
        super().__init__()
        self.encoder   = VAEEncoder(design_dim, latent_dim)
        self.decoder   = VAEDecoder(latent_dim, design_dim)
        self.latent_dim= latent_dim

    def reparameterize(self, mu, logvar):
        """Reparameterization trick for backprop through sampling."""
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std

    def forward(self, x):
        mu, logvar = self.encoder(x)
        z          = self.reparameterize(mu, logvar)
        recon      = self.decoder(z)
        return recon, mu, logvar

    def generate(self, n_samples: int = 4):
        """Generate n random design variants."""
        with torch.no_grad():
            z       = torch.randn(n_samples, self.latent_dim)
            designs = self.decoder(z)
        return designs.numpy()


def vae_loss(recon_x, x, mu, logvar):
    """VAE loss = reconstruction loss + KL divergence."""
    recon_loss = F.binary_cross_entropy(recon_x, x, reduction="sum")
    kl_loss    = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    return recon_loss + 0.001 * kl_loss


def train_vae_on_designs(
    designs: list,
    nely: int,
    nelx: int,
    latent_dim: int = 16,
    epochs: int     = 200
) -> DesignVAE:
    """Train VAE on a set of topology optimization results."""
    design_dim = nely * nelx

    # Convert designs to tensors
    X = torch.tensor(
        np.array(designs).reshape(-1, design_dim),
        dtype=torch.float32
    )

    model     = DesignVAE(design_dim, latent_dim)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

    model.train()
    for epoch in range(epochs):
        optimizer.zero_grad()
        recon, mu, logvar = model(X)
        loss = vae_loss(recon, X, mu, logvar)
        loss.backward()
        optimizer.step()

        if epoch % 50 == 0:
            print(f"VAE Epoch {epoch}: loss={loss.item():.2f}")

    model.eval()
    return model


def generate_design_variants(
    base_design: np.ndarray,
    nely: int,
    nelx: int,
    n_variants: int = 4,
    volfrac: float  = 0.4
) -> dict:
    """
    Generate multiple design variants using VAE.
    Takes one SIMP result and creates n variations.
    """

    # ── Generate synthetic training data ─────────────────────
    # We create variations of the base design for VAE training
    training_designs = []
    for _ in range(50):
        noise    = np.random.normal(0, 0.1, base_design.shape)
        variant  = np.clip(base_design + noise, 0, 1)
        training_designs.append(variant)
    training_designs.append(base_design)

    # ── Train VAE ─────────────────────────────────────────────
    print("Training VAE on design variants...")
    vae       = train_vae_on_designs(
        training_designs, nely, nelx,
        epochs=150
    )

    # ── Generate variants ─────────────────────────────────────
    raw_variants = vae.generate(n_variants)
    variants     = []

    for i, v in enumerate(raw_variants):
        design = v.reshape(nely, nelx)

        # Apply volume fraction constraint
        threshold = np.percentile(design, (1 - volfrac) * 100)
        design_binary = (design > threshold).astype(float)
        design_smooth = design.copy()

        # Score each variant
        score = score_design(design_binary, nely, nelx)

        variants.append({
            "variant_id":      i + 1,
            "design_matrix":   design_smooth.tolist(),
            "design_binary":   design_binary.tolist(),
            "score":           score,
            "material_used":   round(float(np.mean(design_binary)) * 100, 1),
            "weight_saved":    round((1 - float(np.mean(design_binary))) * 100, 1)
        })

    # ── Sort by score ─────────────────────────────────────────
    variants.sort(key=lambda x: x["score"]["total"], reverse=True)
    for i, v in enumerate(variants):
        v["rank"] = i + 1

    # ── Generate comparison image ─────────────────────────────
    comparison_img = generate_variants_image(
        variants, base_design, nely, nelx
    )

    return {
        "n_variants":       n_variants,
        "variants":         variants,
        "best_variant_id":  variants[0]["variant_id"],
        "comparison_image": comparison_img,
        "vae_latent_dim":   16,
        "status":           "success"
    }


def score_design(design: np.ndarray, nely: int, nelx: int) -> dict:
    """Score a design on multiple criteria."""

    # Connectivity score — prefer connected structures
    solid          = design > 0.5
    connectivity   = float(np.mean(solid[:, 0]) + np.mean(solid[:, -1])) / 2

    # Symmetry score
    flipped        = np.flipud(design)
    symmetry       = float(1 - np.mean(np.abs(design - flipped)))

    # Smoothness score — prefer smooth boundaries
    from scipy.ndimage import laplace
    roughness      = float(np.mean(np.abs(laplace(design))))
    smoothness     = float(1 / (1 + roughness * 10))

    # Material efficiency
    mat_used       = float(np.mean(solid))
    efficiency     = float(1 - abs(mat_used - 0.4))

    total = round(
        0.4 * connectivity +
        0.2 * symmetry     +
        0.2 * smoothness   +
        0.2 * efficiency,
        3
    )

    return {
        "total":        total,
        "connectivity": round(connectivity, 3),
        "symmetry":     round(symmetry,     3),
        "smoothness":   round(smoothness,   3),
        "efficiency":   round(efficiency,   3)
    }


def generate_variants_image(
    variants: list,
    base_design: np.ndarray,
    nely: int,
    nelx: int
) -> str:
    """Generate side-by-side comparison of all variants."""
    n    = len(variants)
    cols = min(n + 1, 5)
    fig, axes = plt.subplots(1, cols, figsize=(cols * 3, 4))
    fig.patch.set_facecolor("#0a0a0f")

    if cols == 1:
        axes = [axes]

    # Original design
    axes[0].imshow(1 - base_design, cmap="gray",
                   interpolation="nearest", aspect="auto")
    axes[0].set_title("Original\n(SIMP)", color="white", fontsize=9)
    axes[0].axis("off")

    # Variants
    for i, variant in enumerate(variants[:cols-1]):
        design = np.array(variant["design_binary"])
        score  = variant["score"]["total"]
        rank   = variant["rank"]

        axes[i+1].imshow(1 - design, cmap="gray",
                         interpolation="nearest", aspect="auto")
        axes[i+1].set_title(
            f"Variant {variant['variant_id']}\n"
            f"Rank #{rank} | Score: {score:.2f}",
            color="#00e5ff" if rank == 1 else "white",
            fontsize=9
        )
        axes[i+1].axis("off")

        # Gold border for best
        if rank == 1:
            for spine in axes[i+1].spines.values():
                spine.set_edgecolor("#ffd700")
                spine.set_linewidth(3)

    plt.suptitle(
        "AI-Generated Design Variants (VAE)",
        color="white", fontsize=12,
        fontweight="bold", y=1.02
    )
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=100,
                bbox_inches="tight", facecolor="#0a0a0f")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")