"""Predictions for the charged tracer apparatus.

The implementation follows the small-mass reductions recorded in
``audit/derivation.md``.  The retained contact is a state variable, and the
periodic-channel calculation keeps the valve in the fast cell problem.
"""

from functools import lru_cache

import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.optimize import minimize_scalar


KINDS = {"xx": 0, "xy": 1, "yy": 2, "area": 3}
ROTATION = np.array([[0.0, 1.0], [-1.0, 0.0]])
_P = np.c_[np.eye(2), np.zeros((2, 2))]


def _mobility(gamma, field):
    return np.linalg.inv(gamma * np.eye(2) - field * ROTATION)


def _area_from_linear_process(A, S_inf, S0, t, W, fast_rate=0.0):
    E = expm(t * A)
    delta = S0 - S_inf
    dual = solve_continuous_lyapunov(A.T, -W)
    integral = t * np.trace(W @ S_inf) + np.trace(dual @ (delta - E @ delta @ E.T))
    return float(integral + t * fast_rate)


@lru_cache(maxsize=4096)
def instantaneous(friction, field, temperature, kx, ky, time, cxx, cxy, cyy):
    M = _mobility(friction, field)
    A = -M @ np.diag([kx, ky])
    Cinf = np.diag([temperature / kx, temperature / ky])
    C0 = np.array([[cxx, cxy], [cxy, cyy]], dtype=float)
    E = expm(time * A)
    C = Cinf + E @ (C0 - Cinf) @ E.T
    W = (ROTATION @ A + (ROTATION @ A).T) / 2.0
    area = _area_from_linear_process(A, Cinf, C0, time, W,
                                     temperature * np.trace(ROTATION @ M))
    return np.array([C[0, 0], C[0, 1], C[1, 1], area])


@lru_cache(maxsize=4096)
def retained(friction, field, temperature, kx, ky, time, cxx, cxy, cyy,
             memory_drag, memory_time, memory_temperature):
    gamma, zeta, tau, Tb = map(float, (friction, memory_drag, memory_time,
                                       memory_temperature))
    M = _mobility(gamma, field)
    K = np.diag([kx, ky])
    zt = zeta / tau
    A = np.block([[-M @ K, M],
                  [zt * M @ K, -np.eye(2) / tau - zt * M]])
    G = np.vstack([M, -zt * M])
    Q = 2.0 * gamma * temperature * (G @ G.T)
    Q[2:, 2:] += 2.0 * zeta * Tb / tau**2 * np.eye(2)
    S_inf = solve_continuous_lyapunov(A, -Q)
    S0 = np.zeros((4, 4))
    S0[:2, :2] = [[cxx, cxy], [cxy, cyy]]
    S0[2:, 2:] = zeta * Tb / tau * np.eye(2)
    E = expm(time * A)
    S = S_inf + E @ (S0 - S_inf) @ E.T
    raw = _P.T @ ROTATION @ A[:2, :]
    W = (raw + raw.T) / 2.0
    area = _area_from_linear_process(A, S_inf, S0, time, W,
                                     temperature * np.trace(ROTATION @ M))
    return np.array([S[0, 0], S[0, 1], S[1, 1], area])


@lru_cache(maxsize=4096)
def kinetic_contact(friction, field, temperature, kx, ky, time, cxx, cxy, cyy,
                    memory_drag, memory_mass_ratio, memory_temperature):
    gamma, zeta, rho, Tb = map(float, (friction, memory_drag,
                                       memory_mass_ratio, memory_temperature))
    M = _mobility(gamma + zeta, field)
    A = -M @ np.diag([kx, ky])
    D = (gamma * temperature + zeta * Tb) * (M @ M.T)
    S_inf = solve_continuous_lyapunov(A, -2.0 * D)
    S0 = np.array([[cxx, cxy], [cxy, cyy]], dtype=float)
    E = expm(time * A)
    C = S_inf + E @ (S0 - S_inf) @ E.T
    W = (ROTATION @ A + (ROTATION @ A).T) / 2.0
    F = np.block([[-gamma * np.eye(2) + field * ROTATION,
                   np.eye(2) / np.sqrt(rho)],
                  [-zeta * np.eye(2) / np.sqrt(rho), -np.eye(2) / rho]])
    Qfast = np.diag([2.0 * gamma * temperature] * 2 +
                    [2.0 * zeta * Tb / rho] * 2)
    Sq = solve_continuous_lyapunov(F, -Qfast)
    Hq = -np.linalg.solve(F, Sq.T).T
    fast_area = Hq[0, 1] - Hq[1, 0]
    area = _area_from_linear_process(A, S_inf, S0, time, W, fast_area)
    return np.array([C[0, 0], C[0, 1], C[1, 1], area])


def zero_field_calibration(experiments, friction):
    if not experiments:
        return np.empty(0)
    t = np.asarray([e["time"] for e in experiments], float)
    kx = np.asarray([e["stiffness"][0] for e in experiments], float)
    ky = np.asarray([e["stiffness"][1] for e in experiments], float)
    temp = np.asarray([e["temperature"] for e in experiments], float)
    c = np.asarray([e["initial_covariance"] for e in experiments], float)
    xx = temp / kx + (c[:, 0, 0] - temp / kx) * np.exp(-2 * kx * t / friction)
    xy = c[:, 0, 1] * np.exp(-(kx + ky) * t / friction)
    yy = temp / ky + (c[:, 1, 1] - temp / ky) * np.exp(-2 * ky * t / friction)
    area = ((kx - ky) / (kx + ky) * c[:, 0, 1] *
            (1.0 - np.exp(-(kx + ky) * t / friction)))
    result = np.column_stack([xx, xy, yy, area])
    return np.asarray([result[i, KINDS[e["readout"]]] for i, e in enumerate(experiments)])


def fit_friction(records):
    # An empty calibration set contains no information about the friction.
    # Keep fit() total and return the center of the documented admissible
    # interval rather than relying on an optimizer's arbitrary flat-objective
    # result.
    if not records:
        return 1.0
    inputs = [r["input"] for r in records]
    values = np.asarray([r["value"] for r in records], float)
    sigma = np.asarray([r["sigma"] for r in records], float)

    def objective(gamma):
        residual = (zero_field_calibration(inputs, gamma) - values) / sigma
        return float(residual @ residual)

    result = minimize_scalar(objective, bounds=(0.5, 1.5), method="bounded",
                             options={"xatol": 1e-13, "maxiter": 1000})
    return float(np.clip(result.x, 0.5, 1.5))


def _fft_derivative_matrix(n):
    modes = np.fft.fftfreq(n, d=1.0 / n)
    identity = np.eye(n)
    first = np.fft.ifft((1j * modes)[:, None] * np.fft.fft(identity, axis=0), axis=0).real
    second = np.fft.ifft((-modes**2)[:, None] * np.fft.fft(identity, axis=0), axis=0).real
    return first, second


def _stationary_density(drift, diffusion, first, second):
    n = len(drift)
    operator = -first @ np.diag(drift) + second @ np.diag(diffusion)
    rhs = np.zeros(n)
    operator[0] = 1.0 / n
    rhs[0] = 1.0
    return np.linalg.solve(operator, rhs)


def _fast_cell(gamma, zeta, rho, T, Tb, field, valve_rate,
               drag_contrast, temperature_contrast, fluid_anisotropy, fluid_axis):
    """Valve-retaining local fast cell; returned covariances are state-weighted."""
    zeta, rho, lam = float(zeta), float(rho), float(valve_rate)
    a, theta_angle = float(fluid_anisotropy), float(fluid_axis)
    n1 = np.array([np.cos(theta_angle), np.sin(theta_angle)])
    n2 = np.array([-np.sin(theta_angle), np.cos(theta_angle)])
    theta = (1.0 + a) * np.outer(n1, n1) + (1.0 - a) * np.outer(n2, n2)
    Fs, Qs = [], []
    for sign in (-1.0, 1.0):
        g = gamma * (1.0 + sign * drag_contrast)
        temp = T * (1.0 + sign * temperature_contrast)
        Fs.append(np.block([[-g * np.eye(2) + field * ROTATION,
                             np.sqrt(zeta / rho) * np.eye(2)],
                            [-np.sqrt(zeta / rho) * np.eye(2), -np.eye(2) / rho]]))
        q = np.zeros((4, 4))
        q[:2, :2] = 2.0 * g * temp * theta
        q[2:, 2:] = 2.0 * Tb / rho * np.eye(2)
        Qs.append(q)

    eye4 = np.eye(4)
    H = np.block([[Fs[0].T - lam * eye4, lam * eye4],
                  [lam * eye4, Fs[1].T - lam * eye4]])
    coeff = np.linalg.solve(H, np.vstack([-_P.T, -_P.T]))
    C = [coeff[:4].T, coeff[4:].T]
    dH = np.zeros_like(H)
    dF = np.block([[ROTATION.T, np.zeros((2, 2))],
                   [np.zeros((2, 2)), np.zeros((2, 2))]])
    dH[:4, :4], dH[4:, 4:] = dF, dF
    dcoeff = -np.linalg.solve(H, dH @ coeff)
    dC = [dcoeff[:4].T, dcoeff[4:].T]

    blocks = [np.kron(np.eye(4), F) + np.kron(F, np.eye(4)) for F in Fs]
    cov_operator = np.block([[blocks[0] - lam * np.eye(16), lam * np.eye(16)],
                             [lam * np.eye(16), blocks[1] - lam * np.eye(16)]])
    rhs = -0.5 * np.concatenate([Qs[0].flatten(order="F"), Qs[1].flatten(order="F")])
    cov_vector = np.linalg.solve(cov_operator, rhs)
    S = [cov_vector[:16].reshape(4, 4, order="F"),
         cov_vector[16:].reshape(4, 4, order="F")]

    M = 0.5 * (C[0][:, :2] + C[1][:, :2])
    Kcell = sum(C[i] @ S[i][:, :2] for i in range(2))
    D = (Kcell + Kcell.T) / 2.0
    beta = sum(dC[i] @ S[i][:, 0] for i in range(2))
    return M, D, beta, Kcell, S


def _channel_coefficients(gamma, zeta, rho, T, Tb, B0, B1, phase, V,
                          valve_rate, drag_contrast, temperature_contrast,
                          transverse_drive, drive_phase, fluid_anisotropy,
                          fluid_axis, n):
    x = 2.0 * np.pi * np.arange(n) / n
    B = B0 + B1 * np.cos(x + phase)
    Bprime = -B1 * np.sin(x + phase)
    bx, dxx, by, dyy, kyx = [np.empty(n) for _ in range(5)]
    for j, (bfield, bp) in enumerate(zip(B, Bprime)):
        M, D, beta, Kcell, _ = _fast_cell(
            gamma, zeta, rho, T, Tb, bfield, valve_rate,
            drag_contrast, temperature_contrast, fluid_anisotropy, fluid_axis)
        force = np.array([V * np.sin(x[j]),
                          transverse_drive * np.cos(x[j] + drive_phase)])
        velocity = M @ force + bp * beta
        bx[j], by[j] = velocity
        dxx[j], dyy[j], kyx[j] = D[0, 0], D[1, 1], Kcell[1, 0]
    return x, bx, dxx, by, dyy, kyx


def _channel_grid(gamma, zeta, rho, T, Tb, B0, B1, phase, V,
                  valve_rate, drag_contrast, temperature_contrast,
                  transverse_drive, drive_phase, fluid_anisotropy, fluid_axis,
                  n):
    x, bx, dxx, by, dyy, kyx = _channel_coefficients(
        gamma, zeta, rho, T, Tb, B0, B1, phase, V, valve_rate,
        drag_contrast, temperature_contrast, transverse_drive, drive_phase,
        fluid_anisotropy, fluid_axis, n)
    first, second = _fft_derivative_matrix(n)
    p = _stationary_density(bx, dxx, first, second)
    return x, p, bx, dxx, by, dyy, kyx, first, second


@lru_cache(maxsize=256)
def channel_moments(gamma, zeta=1.0, kappa=0.7, T=0.5, Tb=1.4,
                    B0=0.8, B1=0.9, phase=0.7, V=0.8, n=129):
    x, p, *_ = _channel_grid(float(gamma), float(zeta), float(kappa), float(T),
                             float(Tb), float(B0), float(B1), float(phase),
                             float(V), 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, n)
    return np.asarray([v for k in (1, 2, 3)
                       for v in (np.mean(p * np.cos(k * x)),
                                 np.mean(p * np.sin(k * x)))])


def channel_density(gamma=0.8, zeta=1.0, kappa=0.7, T=0.5, Tb=1.4,
                    B0=0.8, B1=0.9, phase=0.7, V=0.8, Fy=0.0, n=129):
    return _channel_grid(float(gamma), float(zeta), float(kappa), float(T),
                         float(Tb), float(B0), float(B1), float(phase),
                         float(V), 1.0, 0.0, 0.0, float(Fy), 0.0, 0.0, 0.0, n)[:4]


@lru_cache(maxsize=256)
def _channel_circulation(gamma, zeta, rho, T, Tb, B0, B1, phase, V,
                         valve_rate, drag_contrast, temperature_contrast,
                         n, harmonic, quadrature, transverse_drive,
                         drive_phase, fluid_anisotropy, fluid_axis):
    x, p, bx, dxx, by, dyy, kyx, first, second = _channel_grid(
        gamma, zeta, rho, T, Tb, B0, B1, phase, V, valve_rate,
        drag_contrast, temperature_contrast, transverse_drive, drive_phase,
        fluid_anisotropy, fluid_axis, n)
    weight = np.cos(harmonic * x) if quadrature == "cos" else np.sin(harmonic * x)
    derivative = (-harmonic * np.sin(harmonic * x) if quadrature == "cos"
                  else harmonic * np.cos(harmonic * x))
    g = weight * by + derivative * kyx
    h = weight**2 * dyy
    L = -first @ np.diag(bx) + second @ np.diag(dxx)
    system = L.copy()
    system[0] = 1.0 / n

    mean = lambda v: float(np.mean(v))
    lam1 = mean(g * p)
    rhs1 = (lam1 * np.eye(n) - np.diag(g)) @ p
    rhs1[0] = 0.0
    r1 = np.linalg.solve(system, rhs1)
    lam2 = mean(2.0 * h * p + 2.0 * g * r1)
    rhs2 = lam2 * p + 2.0 * lam1 * r1 - 2.0 * g * r1 - 2.0 * h * p
    rhs2[0] = 0.0
    r2 = np.linalg.solve(system, rhs2)
    lam3 = mean(3.0 * g * r2 + 6.0 * h * r1)
    return np.array([lam1, lam2, lam3])


def circulation(gamma, zeta=1.0, kappa=0.7, T=0.5, Tb=1.4,
                B0=0.6, B1=0.9, phase=0.8, V=0.8, rate=0.7,
                drag_contrast=0.6, temperature_contrast=0.5, n=129,
                harmonic=1, quadrature="cos", transverse_drive=0.0,
                drive_phase=0.0, fluid_anisotropy=0.0, fluid_axis=0.0):
    return _channel_circulation(
        float(gamma), float(zeta), float(kappa), float(T), float(Tb),
        float(B0), float(B1), float(phase), float(V), float(rate),
        float(drag_contrast), float(temperature_contrast), int(n),
        int(harmonic), str(quadrature), float(transverse_drive),
        float(drive_phase), float(fluid_anisotropy), float(fluid_axis))


def _channel_prediction(e, friction):
    zeta, rho = float(e["memory_drag"]), float(e["memory_mass_ratio"])
    T, Tb = float(e["temperature"]), float(e["memory_temperature"])
    B0, B1 = float(e["field"]), float(e["field_modulation"])
    phase, V = float(e["field_phase"]), float(e["potential_height"])
    rate = float(e.get("valve_rate", 1.0))
    dg, dT = float(e.get("drag_contrast", 0.0)), float(e.get("temperature_contrast", 0.0))
    drive, drive_phase = float(e.get("transverse_drive", 0.0)), float(e.get("drive_phase", 0.0))
    anis, axis = float(e.get("fluid_anisotropy", 0.0)), float(e.get("fluid_axis", 0.0))
    n = int(e.get("_grid_size", 129))
    observable = e.get("observable", "density")
    if observable == "density":
        x, p, *_ = _channel_grid(float(friction), zeta, rho, T, Tb, B0, B1, phase, V,
                                 rate, dg, dT, drive, drive_phase, anis, axis, n)
        h = (np.cos(int(e["density_harmonic"]) * x) if e["quadrature"] == "cos"
             else np.sin(int(e["density_harmonic"]) * x))
        return float(np.mean(p * h))
    index = {"circulation_mean": 0, "circulation_noise": 1,
             "circulation_third": 2}.get(observable)
    if index is None:
        raise ValueError(f"unknown channel observable: {observable}")
    return float(_channel_circulation(
        float(friction), zeta, rho, T, Tb, B0, B1, phase, V, rate, dg, dT,
        n, int(e["density_harmonic"]), e["quadrature"], drive, drive_phase,
        anis, axis)[index])


def predict_at(experiments, friction):
    if not experiments:
        return np.empty(0, dtype=float)
    output = []
    for e in experiments:
        if e.get("geometry", "harmonic") == "periodic_channel":
            output.append(_channel_prediction(e, friction))
            continue
        c = np.asarray(e["initial_covariance"], float)
        if "memory_mass_ratio" in e:
            values = kinetic_contact(
                float(friction), float(e["field"]), float(e["temperature"]),
                float(e["stiffness"][0]), float(e["stiffness"][1]), float(e["time"]),
                float(c[0, 0]), float(c[0, 1]), float(c[1, 1]),
                float(e.get("memory_drag", 0.0)), float(e["memory_mass_ratio"]),
                float(e.get("memory_temperature", e["temperature"])))
        else:
            values = retained(
                float(friction), float(e["field"]), float(e["temperature"]),
                float(e["stiffness"][0]), float(e["stiffness"][1]), float(e["time"]),
                float(c[0, 0]), float(c[0, 1]), float(c[1, 1]),
                float(e.get("memory_drag", 0.0)), float(e.get("memory_time", 1.0)),
                float(e.get("memory_temperature", e["temperature"])))
        output.append(values[KINDS[e["readout"]]])
    return np.asarray(output, dtype=float)


class Model:
    def __init__(self):
        self.friction = None

    def fit(self, records):
        self.friction = fit_friction(records)
        return self

    def predict(self, experiments):
        if not experiments:
            return np.empty(0, dtype=float)
        if self.friction is None:
            raise RuntimeError("Model.fit must be called before predict")
        return predict_at(experiments, self.friction)
