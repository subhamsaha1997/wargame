"""Compare both screens at the same gain under one fixed Gaussian model."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from common import setup, output
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm


def monthly_rate(flags):
    """Return the mean and standard error of independent monthly rates."""
    monthly = flags.mean(axis=1)
    se = monthly.std(ddof=1) / np.sqrt(monthly.size) if monthly.size > 1 else np.nan
    return float(monthly.mean()), float(se)


def main():
    args = setup("Cone and gain-aligned screens under the same model")
    c = np.array([1.0, 0.1])
    cov = np.array([[1.0, -0.8], [-0.8, 1.0]])
    inv = np.linalg.inv(cov)
    alpha, target = 0.05, 0.8
    z = norm.isf(alpha)
    margin = z + norm.ppf(target)
    sigma = float(np.sqrt(c @ cov @ c))
    unconstrained = cov @ c / sigma

    result = minimize(
        lambda d: -c @ d,
        np.array([0.5, 0.0]),
        bounds=[(0, None), (0, None)],
        constraints=[{"type": "ineq", "fun": lambda d: 1 - d @ inv @ d}],
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    if not result.success:
        raise RuntimeError(f"Cone optimization failed: {result.message}")
    cone = result.x / np.sqrt(result.x @ inv @ result.x)
    sigma_cone = float(c @ cone)
    cone_weight = inv @ cone
    gain_frontier = sigma * margin
    cone_frontier = sigma_cone * margin
    if sigma_cone <= 0 or gain_frontier > 3 or cone_frontier > 3:
        raise ValueError("The example requires positive gain and box feasibility")

    # Common random numbers give paired comparisons across gains and tests.
    noise = args.rng.multivariate_normal(np.zeros(2), cov, (args.runs, args.windows))
    aligned_noise = noise @ c / sigma
    cone_noise = noise @ cone_weight
    rows = []
    for gain in np.linspace(0.0, 3.0, 61):
        feasible = gain * cone / sigma_cone
        reference = gain * unconstrained / sigma
        aligned_shift = float(c @ feasible / sigma)
        cone_shift = float(cone_weight @ feasible)
        reference_shift = float(c @ reference / sigma)
        aligned_mc, aligned_se = monthly_rate(aligned_noise + aligned_shift > z)
        cone_mc, cone_se = monthly_rate(cone_noise + cone_shift > z)
        reference_mc, reference_se = monthly_rate(aligned_noise + reference_shift > z)
        rows.append((
            gain, aligned_mc, aligned_se, norm.cdf(aligned_shift - z),
            cone_mc, cone_se, norm.cdf(cone_shift - z),
            reference_mc, reference_se, norm.cdf(reference_shift - z),
            *feasible, *reference, gain_frontier, cone_frontier, sigma, sigma_cone,
        ))

    output(
        args, "Same-model comparison of gain-aligned and cone-aligned screens",
        ["gain", "aligned-feasible-mc", "aligned-feasible-se", "aligned-feasible-analytic",
         "cone-feasible-mc", "cone-feasible-se", "cone-feasible-analytic",
         "aligned-unrestricted-mc", "aligned-unrestricted-se", "aligned-unrestricted-analytic",
         "feasible-delta-1", "feasible-delta-2", "unrestricted-delta-1",
         "unrestricted-delta-2", "aligned-frontier", "cone-frontier",
         "sigma-aligned", "sigma-cone"],
        rows,
        [
            "c=(1,0.1); covariance=[[1,-0.8],[-0.8,1]]; tau=0; alpha=0.05; target=0.8.",
            "Feasible deviations follow the cone direction in the box [0,3]^2; gain=0 is the null.",
            "Unrestricted reference has a negative second coordinate for positive gain and is not feasible.",
            "Two tests use the same feasible deviations and common Gaussian residual draws.",
            "Monthly proportions use independent windows; replications use common noise across gains.",
            "Unrestricted and feasible gain-aligned power coincide because their modeled gains match.",
            "Frontiers assume the stated box; gain-aligned frontier is its exact worst-case value here.",
        ],
    )


if __name__ == "__main__":
    main()
