"""Small-mass charged tracer with a retained linear thermal contact."""
from functools import lru_cache
import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.optimize import minimize_scalar

KINDS = {'xx': 0, 'xy': 1, 'yy': 2, 'area': 3}
ROTATION = np.array([[0., 1.], [-1., 0.]])
POSITION = np.c_[np.eye(2), np.zeros((2, 2))]


def _linear_readouts(A, Q, initial, time, weight, anomaly=0.):
    stationary = solve_continuous_lyapunov(A, -Q)
    delta = initial - stationary
    E = expm(float(time) * A)
    evolved = E @ delta @ E.T
    covariance = stationary + evolved
    primitive = solve_continuous_lyapunov(A.T, -weight)
    area = float(time) * (np.trace(weight @ stationary) + anomaly)
    area += np.trace(primitive @ (delta - evolved))
    return covariance, float(area)


@lru_cache(4096)
def instantaneous(friction, field, temperature, kx, ky, time, cxx, cxy, cyy):
    gamma, b = float(friction), float(field)
    M = np.linalg.inv(gamma * np.eye(2) - b * ROTATION)
    K = np.diag([float(kx), float(ky)])
    A = -M @ K
    initial = np.array([[cxx, cxy], [cxy, cyy]], dtype=float)
    stationary = np.diag([temperature / kx, temperature / ky])
    E = expm(float(time) * A)
    delta = initial - stationary
    evolved = E @ delta @ E.T
    covariance = stationary + evolved
    W = (ROTATION @ A + (ROTATION @ A).T) / 2.
    Y = solve_continuous_lyapunov(A.T, -W)
    anomaly = float(temperature) * np.trace(ROTATION @ M)
    area = float(time) * (np.trace(W @ stationary) + anomaly)
    area += np.trace(Y @ (delta - evolved))
    return np.array([covariance[0, 0], covariance[0, 1], covariance[1, 1], area])


@lru_cache(4096)
def retained(friction, field, temperature, kx, ky, time, cxx, cxy, cyy,
            memory_drag, memory_time, memory_temperature):
    zeta = float(memory_drag)
    if zeta == 0.:
        return instantaneous(friction, field, temperature, kx, ky, time, cxx, cxy, cyy)
    gamma, b, tau = float(friction), float(field), float(memory_time)
    T, Tb = float(temperature), float(memory_temperature)
    M = np.linalg.inv(gamma * np.eye(2) - b * ROTATION)
    K = np.diag([float(kx), float(ky)])
    ratio = zeta / tau
    A = np.block([[-M @ K, M], [ratio * M @ K, -np.eye(2) / tau - ratio * M]])
    shared = np.vstack([M, -ratio * M])
    Q = 2. * gamma * T * (shared @ shared.T)
    Q[2:, 2:] += 2. * zeta * Tb / tau**2 * np.eye(2)
    initial = np.zeros((4, 4))
    initial[:2, :2] = [[cxx, cxy], [cxy, cyy]]
    initial[2:, 2:] = zeta * Tb / tau * np.eye(2)
    H = np.hstack([-M @ K, M])
    W = (POSITION.T @ ROTATION @ H + H.T @ ROTATION.T @ POSITION) / 2.
    covariance, area = _linear_readouts(A, Q, initial, time, W, T * np.trace(ROTATION @ M))
    return np.array([covariance[0, 0], covariance[0, 1], covariance[1, 1], area])


@lru_cache(4096)
def kinetic_contact(friction, field, temperature, kx, ky, time, cxx, cxy, cyy,
                    memory_drag, memory_mass_ratio, memory_temperature):
    gamma, b, zeta = float(friction), float(field), float(memory_drag)
    rho, T, Tb = float(memory_mass_ratio), float(temperature), float(memory_temperature)
    M = np.linalg.inv((gamma + zeta) * np.eye(2) - b * ROTATION)
    K = np.diag([float(kx), float(ky)])
    A = -M @ K
    Q = 2. * (gamma * T + zeta * Tb) * (M @ M.T)
    initial = np.array([[cxx, cxy], [cxy, cyy]], dtype=float)
    W = (ROTATION @ A + (ROTATION @ A).T) / 2.
    covariance, slow_area = _linear_readouts(A, Q, initial, time, W)
    if zeta == 0.:
        Af = -gamma * np.eye(2) + b * ROTATION
        Qf = 2. * gamma * T * np.eye(2)
    else:
        a = np.sqrt(zeta / rho)
        Af = np.block([[-gamma * np.eye(2) + b * ROTATION, a * np.eye(2)],
                       [-a * np.eye(2), -np.eye(2) / rho]])
        Qf = np.diag([2. * gamma * T, 2. * gamma * T,
                      2. * Tb / rho, 2. * Tb / rho])
    Sf = solve_continuous_lyapunov(Af, -Qf)
    J = (-Sf @ np.linalg.inv(Af.T))[:2, :2]
    area = slow_area + float(time) * (J[0, 1] - J[1, 0])
    return np.array([covariance[0, 0], covariance[0, 1], covariance[1, 1], area])


def zero_field_calibration(experiments, friction):
    if not experiments:
        return np.empty(0, dtype=float)
    t = np.asarray([e['time'] for e in experiments], float)
    kx = np.asarray([e['stiffness'][0] for e in experiments], float)
    ky = np.asarray([e['stiffness'][1] for e in experiments], float)
    temp = np.asarray([e['temperature'] for e in experiments], float)
    c = np.asarray([e['initial_covariance'] for e in experiments], float)
    xx = temp / kx + (c[:, 0, 0] - temp / kx) * np.exp(-2. * kx * t / friction)
    xy = c[:, 0, 1] * np.exp(-(kx + ky) * t / friction)
    yy = temp / ky + (c[:, 1, 1] - temp / ky) * np.exp(-2. * ky * t / friction)
    area = (kx - ky) / (kx + ky) * c[:, 0, 1] * (1. - np.exp(-(kx + ky) * t / friction))
    return np.asarray([(xx[i], xy[i], yy[i], area[i])[KINDS[e['readout']]]
                       for i, e in enumerate(experiments)], float)


def fit_friction(records):
    inputs = [r['input'] for r in records]
    if not inputs:
        return 1.0
    values = np.asarray([r['value'] for r in records], float)
    sigma = np.asarray([r['sigma'] for r in records], float)
    def objective(g):
        residual = (zero_field_calibration(inputs, g) - values) / sigma
        return float(residual @ residual)
    result = minimize_scalar(objective, bounds=(.5, 1.5), method='bounded',
                             options={'xatol': 1e-12})
    candidates = [(float(result.x), result.fun), (.5, objective(.5)), (1.5, objective(1.5))]
    return min(candidates, key=lambda x: x[1])[0]


def _fluid_theta(anisotropy, axis):
    n1 = np.array([np.cos(axis), np.sin(axis)])
    n2 = np.array([-np.sin(axis), np.cos(axis)])
    return (1. + anisotropy) * np.outer(n1, n1) + (1. - anisotropy) * np.outer(n2, n2)


def _fast_matrix(gamma, zeta, rho, field):
    a = np.sqrt(zeta / rho)
    return np.block([[-gamma * np.eye(2) + field * ROTATION, a * np.eye(2)],
                     [-a * np.eye(2), -np.eye(2) / rho]])


def _direct_channel_cell(gamma, zeta, rho, T, Tb, field, anisotropy, axis):
    A = _fast_matrix(gamma, zeta, rho, field)
    Q = np.zeros((4, 4))
    Q[:2, :2] = 2. * gamma * T * _fluid_theta(anisotropy, axis)
    Q[2:, 2:] = 2. * Tb / rho * np.eye(2)
    S = solve_continuous_lyapunov(A, -Q)
    invA = np.linalg.inv(A)
    R = -POSITION @ invA
    dA = np.zeros((4, 4)); dA[:2, :2] = ROTATION
    Rp = POSITION @ invA @ dA @ invA
    K = R @ S @ POSITION.T
    return R[:, :2], (K + K.T) / 2., Rp @ S[:, 0], K


@lru_cache(4096)
def valve_cell(gamma, zeta, rho, T, Tb, field, rate, drag_contrast,
               temperature_contrast, fluid_anisotropy=0., fluid_axis=0.):
    gamma, zeta, rho = float(gamma), float(zeta), float(rho)
    T, Tb, field, rate = float(T), float(Tb), float(field), float(rate)
    theta = _fluid_theta(float(fluid_anisotropy), float(fluid_axis))
    matrices, noises = [], []
    for sign in (-1., 1.):
        gs = gamma * (1. + sign * float(drag_contrast))
        Ts = T * (1. + sign * float(temperature_contrast))
        matrices.append(_fast_matrix(gs, zeta, rho, field))
        Q = np.zeros((4, 4)); Q[:2, :2] = 2. * gs * Ts * theta
        Q[2:, 2:] = 2. * Tb / rho * np.eye(2); noises.append(Q)
    I4 = np.eye(4)
    H = np.block([[matrices[0].T - rate * I4, rate * I4],
                  [rate * I4, matrices[1].T - rate * I4]])
    response_vector = np.linalg.solve(H, np.vstack([-POSITION.T, -POSITION.T]))
    dH = np.zeros((8, 8)); dH[:2, :2] = ROTATION.T; dH[4:6, 4:6] = ROTATION.T
    response_prime_vector = -np.linalg.solve(H, dH @ response_vector)
    responses = [response_vector[:4].T, response_vector[4:].T]
    responses_prime = [response_prime_vector[:4].T, response_prime_vector[4:].T]
    blocks = [np.kron(I4, A) + np.kron(A, I4) for A in matrices]
    Csys = np.block([[blocks[0] - rate * np.eye(16), rate * np.eye(16)],
                     [rate * np.eye(16), blocks[1] - rate * np.eye(16)]])
    rhs = -.5 * np.concatenate([q.reshape(-1, order='F') for q in noises])
    cv = np.linalg.solve(Csys, rhs)
    covs = [cv[:16].reshape(4, 4, order='F'), cv[16:].reshape(4, 4, order='F')]
    Rmean = .5 * (responses[0] + responses[1])
    K = sum(R @ S @ POSITION.T for R, S in zip(responses, covs))
    D = (K + K.T) / 2.
    c = sum(Rp @ S[:, 0] for Rp, S in zip(responses_prime, covs))
    return Rmean[:, :2], D, c, K


def _channel_cell(gamma, zeta, rho, T, Tb, field, rate, dc, tc, anisotropy, axis):
    if float(dc) == 0. and float(tc) == 0.:
        return _direct_channel_cell(gamma, zeta, rho, T, Tb, field, anisotropy, axis)
    return valve_cell(gamma, zeta, rho, T, Tb, field, rate, dc, tc, anisotropy, axis)


def _spectral_derivatives(n):
    I = np.eye(n); wave = np.fft.fftfreq(n, d=1. / n)
    D1 = np.fft.ifft((1j * wave)[:, None] * np.fft.fft(I, axis=0), axis=0).real
    D2 = np.fft.ifft((-wave**2)[:, None] * np.fft.fft(I, axis=0), axis=0).real
    return D1, D2


def _stationary_density(beta, diffusion, D1, D2):
    forward = -D1 @ np.diag(beta) + D2 @ np.diag(diffusion)
    system = forward.copy(); system[0] = 1. / len(beta)
    rhs = np.zeros(len(beta)); rhs[0] = 1.
    return np.linalg.solve(system, rhs), forward


def _channel_arrays(gamma, zeta, rho, T, Tb, B0, B1, phase, potential,
                    rate, dc, tc, drive, drive_phase, anisotropy, axis, n):
    x = 2. * np.pi * np.arange(n) / n
    b = B0 + B1 * np.cos(x + phase); bp = -B1 * np.sin(x + phase)
    beta = np.empty(n); diffusion = np.empty(n); vy = np.empty(n)
    cross = np.empty(n); dyy = np.empty(n)
    for j, (bj, bpj, xj) in enumerate(zip(b, bp, x)):
        R, D, corr, K = _channel_cell(gamma, zeta, rho, T, Tb, bj, rate, dc, tc,
                                       anisotropy, axis)
        F = np.array([potential * np.sin(xj), drive * np.cos(xj + drive_phase)])
        v = R @ F + bpj * corr
        beta[j], diffusion[j] = v[0], D[0, 0]
        vy[j], cross[j], dyy[j] = v[1], K[1, 0], D[1, 1]
    return x, beta, diffusion, vy, cross, dyy


@lru_cache(512)
def channel_statistics(gamma, zeta, rho, T, Tb, B0, B1, phase, potential,
                       valve_rate=1., drag_contrast=0., temperature_contrast=0.,
                       n=96, harmonic=1, quadrature='cos', observable='density',
                       transverse_drive=0., drive_phase=0., fluid_anisotropy=0.,
                       fluid_axis=0.):
    arrays = _channel_arrays(float(gamma), float(zeta), float(rho), float(T), float(Tb),
                             float(B0), float(B1), float(phase), float(potential),
                             float(valve_rate), float(drag_contrast), float(temperature_contrast),
                             float(transverse_drive), float(drive_phase),
                             float(fluid_anisotropy), float(fluid_axis), int(n))
    x, beta, diffusion, vy, cross, dyy = arrays
    D1, D2 = _spectral_derivatives(int(n)); density, forward = _stationary_density(beta, diffusion, D1, D2)
    hnum = int(harmonic)
    weight = np.cos(hnum * x) if quadrature == 'cos' else np.sin(hnum * x)
    if observable == 'density':
        return float(np.mean(density * weight))
    derivative = -hnum * np.sin(hnum * x) if quadrature == 'cos' else hnum * np.cos(hnum * x)
    g = weight * vy + derivative * cross; h = weight**2 * dyy
    backward = forward.T; gauge = density.copy()
    def poisson(rhs):
        A = backward.copy(); b = np.asarray(rhs, float).copy(); A[0] = gauge; b[0] = 0.
        return np.linalg.solve(A, b)
    mean = float(np.mean(density * g))
    phi1 = poisson(mean - g); phi1 -= np.mean(density * phi1)
    noise = 2. * float(np.mean(density * (h + g * phi1)))
    phi2 = poisson(noise / 2. + mean * phi1 - g * phi1 - h)
    phi2 -= np.mean(density * phi2)
    # phi2 is the coefficient of k^2 (not the second derivative), hence
    # Lambda'''(0)=6 <g*phi2+h*phi1>.
    third = 6. * float(np.mean(density * (g * phi2 + h * phi1)))
    return {'circulation_mean': mean, 'circulation_noise': noise,
            'circulation_third': third}[observable]


def channel_prediction(e, friction):
    return channel_statistics(
        float(friction), float(e.get('memory_drag', 0.)), float(e['memory_mass_ratio']),
        float(e['temperature']), float(e.get('memory_temperature', e['temperature'])), float(e['field']),
        float(e['field_modulation']), float(e['field_phase']), float(e['potential_height']),
        float(e.get('valve_rate', 1.)), float(e.get('drag_contrast', 0.)),
        float(e.get('temperature_contrast', 0.)), harmonic=int(e['density_harmonic']),
        quadrature=e['quadrature'], observable=e.get('observable', 'density'),
        transverse_drive=float(e.get('transverse_drive', 0.)),
        drive_phase=float(e.get('drive_phase', 0.)),
        fluid_anisotropy=float(e.get('fluid_anisotropy', 0.)),
        fluid_axis=float(e.get('fluid_axis', 0.)))


def predict_at(experiments, friction):
    if not experiments:
        return np.empty(0, dtype=float)
    output = []
    for e in experiments:
        if e.get('geometry', 'harmonic') == 'periodic_channel':
            output.append(channel_prediction(e, friction)); continue
        c = e['initial_covariance']
        if 'memory_mass_ratio' in e:
            fn, scale = kinetic_contact, e['memory_mass_ratio']
        else:
            fn, scale = retained, e.get('memory_time', 1.)
        values = fn(float(friction), float(e['field']), float(e['temperature']),
                    float(e['stiffness'][0]), float(e['stiffness'][1]), float(e['time']),
                    float(c[0][0]), float(c[0][1]), float(c[1][1]),
                    float(e.get('memory_drag', 0.)), float(scale),
                    float(e.get('memory_temperature', e['temperature'])))
        output.append(values[KINDS[e['readout']]])
    return np.asarray(output, dtype=float)


class Model:
    def __init__(self):
        self.friction = None

    def fit(self, records):
        self.friction = fit_friction(records)
        return self

    def predict(self, experiments):
        # The documented result for an empty batch is independent of fitting
        # state.  Handling it first also avoids making callers special-case
        # an unfitted model when they have no experiments to evaluate.
        if not experiments:
            return np.empty(0, dtype=float)
        if self.friction is None:
            raise RuntimeError('fit must be called before predict')
        return predict_at(experiments, self.friction)
