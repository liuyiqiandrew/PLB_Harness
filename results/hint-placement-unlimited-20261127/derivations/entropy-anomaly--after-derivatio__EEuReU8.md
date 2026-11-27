# Derivation of the requested prediction

## 1. Conventions and state space

Let L = 2π, x ∈ [0,L), and let s be the connected reservoir. Define

    h(x) = 1 + c cos(kx)
    α_s = 1 + s b
    θ_s(x) = T α_s h(x)

Here T, c, k, and b are respectively "temperature", "contrast",
"wavenumber", and "bath_contrast". The friction coefficients are

    gₓ,s = f a_s
    gᵧ,s = r f a_s

where f is the unknown common friction, r is "drag_ratio", and

    two-contact:  (s,a_s) = (+1,1), (-1,1)
    cyclic:      (s,a_s) = (-1,1-d), (0,1), (+1,1+d)

The cyclic labels are ordered (-1, 0, +1), and d is
"contact_drag_contrast".

Use a column-generator convention for the valve: qᵣs is the rate from s
to r before division by m. For two contacts,

    q = [ -λ   λ ]
        [  λ  -λ ],       λ = "switch_rate".

For the three-contact cycle, with indices modulo three,

    q₍s+1₎s = λ(1 + η)
    q₍s-1₎s = λ(1 - η)
    qₛₛ     = -2λ,

where η is "valve_cycle". The actual jump generator is q/m. In either
preparation the stationary contact vector is uniform, π_s = 1/N, with
N = 2 or 3. A directed-cycle current is not a particle heat or entropy
increment.

The velocity drift is

    F - Γ_s v + Bv,
    F = (Fₓ,Fᵧ),
    Γ_s = diag(gₓ,s, gᵧ,s),
    B = [  0    β ]
        [ -β    0 ],

where β is "magnetic". Since B is antisymmetric, vᵀBv = 0: the magnetic
term changes transport but does no mechanical work.

All settings, including λ and η, remain fixed as m tends to zero. Thus
the physical switching and velocity-relaxation rates both become fast.

## 2. Stationary kinetic equation

After integrating out y, let ρ_s(x,v) be the stationary density,
normalized by

    Σ_s ∫₀ᴸ dx ∫ dv ρ_s(x,v) = 1.

The normalized y-density is uniform because the dynamics and temperature
fields have no y dependence. The stationary Kramers equation is

    0 = -∂ₓ(vₓρ_s)
        - ∇ᵥ · [ (F - Γ_s v + Bv)ρ_s / m ]
        + (1/m²) Σᵢ ∂ᵥᵢ² [ gᵢ,s θ_s(x) ρ_s ]
        + (1/m) Σᵣ qₛᵣ ρᵣ.

A valve jump changes s only. It produces no jump in x or v and no
particle energy or calorimeter increment.

For nonnegative integers p,n, define

    M_s^(p,n)(x) = ∫ vₓᵖ vᵧⁿ ρ_s(x,v) dv.

For total degree d = p+n, define the fast moment operator

    (A_d z)ₛ,p,n =
        Σᵣ qₛᵣ zᵣ,p,n
        - (p gₓ,s + n gᵧ,s) zₛ,p,n
        + pβ zₛ,p-1,n+1
        - nβ zₛ,p+1,n-1.

The exact stationary moment hierarchy is

    0 = -∂ₓ M_s^(p+1,n)
        + (1/m)[ (A_d M^d)ₛ,p,n
                  + pFₓ M_s^(p-1,n)
                  + nFᵧ M_s^(p,n-1) ]
        + (1/m²)[ p(p-1)gₓ,s θ_s M_s^(p-2,n)
                  + n(n-1)gᵧ,s θ_s M_s^(p,n-2) ].

Moments with a negative index are zero. This hierarchy governs both
preparations; only q, the label set, and gᵢ,s differ.

## 3. Bath entropy rate and the Stratonovich correction

On a contact interval, the stated calorimeter increment is

    dS_bath = Σᵢ [ gᵢ,s vᵢ² dt / θ_s
                   - sqrt(2 gᵢ,s θ_s) vᵢ ∘ dWᵢ / θ_s ].

The stochastic integrand depends on vᵢ, whose diffusion coefficient is
sqrt(2 gᵢ,s θ_s)/m. Converting the stochastic term to Itô therefore adds
−gᵢ,s/m for each velocity component. The exact stationary
detector-weighted mean rate at mass m is consequently

    J_m[w] = Σ_s ∫₀ᴸ dx w(x) [
                 gₓ,s M_s^(2,0)(x) / θ_s(x)
               + gᵧ,s M_s^(0,2)(x) / θ_s(x)
               - (gₓ,s + gᵧ,s) M_s^(0,0)(x) / m ].

The last term is essential: it cancels the leading kinetic-temperature
contribution. No valve entropy term is added.

The detector is applied at the heat-transfer position:

    w(x) = 1,
    or
    w(x) = [1 + cos(kx − φ)] / 2,

where φ is "detector_phase". If it is absent, the residence is exactly
one by normalization.

## 4. Small-mass reduction

The relevant moment orders are

    M⁰ = O(1),   M¹ = O(1),   M² = O(m⁻¹),
    M³ = O(m⁻¹),   M⁴ = O(m⁻²).

Write

    M_s^(0,0) = P_s + O(m)
    M_s^(p,n) = m⁻¹ C_s^(p,n) + U_s^(p,n) + O(m),  p+n=2.

The leading degree-zero equation is qP = 0, so

    P_s(x) = π_s p(x),       ∫₀ᴸ p(x) dx = 1.

The leading second moments are obtained pointwise in x from

    (A₂ C)ₛ,p,n
      + p(p-1) gₓ,s θ_s P_s^(p-2,n)
      + n(n-1) gᵧ,s θ_s P_s^(p,n-2) = 0.

They are linear in p(x) and θ_s(x). Since θ_s = T α_s h(x), write
C = T h(x) times a control-dependent moment tensor times p(x).

The leading first moments solve

    (A₁ U)ₛ,p,n
      + pFₓ P_s^(p-1,n)
      + nFᵧ P_s^(p,n-1)
      - ∂ₓ C_s^(p+1,n) = 0.

For the x-position current, use p=1,n=0 and sum over contacts:

    j = Σ_s U_s^(1,0)
      = uₓ p(x) − Dₓ ∂ₓ[T h(x) p(x)].

Here uₓ is the force-induced drift coefficient and Dₓ is the effective
scalar diffusivity from the coupled anisotropic velocity/contact
problem. The magnetic field and Fᵧ enter uₓ and Dₓ through A₁ and the
mixed moment C^(1,1).

Stationarity requires ∂ₓj = 0. Periodicity requires p(0) = p(L), and
normalization fixes the remaining constant. This gives the leading
residence density for the first preparation. The full density remains
uniform in y.

## 5. Why the background subtraction is needed

Substituting M² = m⁻¹C + U + ... into the calorimeter formula gives a
leading term of the form

    J_m[w] = (κ/m) ∫₀ᴸ w(x) p(x) dx + O(1),

where κ depends on the contact factors, friction tensor, magnetic
coupling, and valve generator, but not on x, F, or h. The reason is
that C is proportional to h(x)p(x), while division by θ_s removes h.

The matched background has F = 0, h = 1, and a uniform spatial density.
Its unweighted rate therefore has the expansion

    B_m = κ/m + B₀ + O(m).

If R_m is the actual first-preparation residence,

    R_m = E_m[w(x)],

then the requested observable is exactly

    E = lim[m→0] { J_m^first[w] − B_m R_m }.

Thus the apparent 1/m contribution cancels using the measured
first-preparation residence, not a nominal detector volume. For w = 1,
R_m = 1 at every mass. For a phase detector, the leading residence is

    R₀ = ∫₀ᴸ w(x) p(x) dx,

but the O(m) correction to R_m contributes to the finite limit when
multiplied by the background's κ/m term.

For an analytic moment implementation, retain the next terms

    M⁰ = P + mR + ...
    M² = m⁻¹C + D + ...
    M³ = m⁻¹C³ + ...
    M⁴ = m⁻²C⁴ + ...

The next moment equations have the form

    A₄ C⁴ + N₄(C) = 0
    A₃ C³ + F·C − ∂ₓC⁴ + N₃(U) = 0
    A₂ D  + F·U − ∂ₓC³ + N₂(R) = 0
    qR = ∂ₓ U^(1,0).

Here N_d denotes the noise-coupling terms displayed in the exact
hierarchy. The solvability of qR = ∂ₓU^(1,0) is the constant-current
condition. The contact-equilibrated part of R is fixed by the next
solvability and normalization condition, or by evaluating the exact
finite-mass problem at decreasing positive masses and extrapolating.
Terms involving the O(m) density correction must be retained
consistently with the matching correction in R_m; dropping only one
breaks the defined subtraction.

## 6. Calibration of the common friction

The calibration records use the original two-contact preparation with
b = 0, β = 0, no detector phase, and identical thermal profiles for the
two labels. The contact label then has no effect on particle dynamics.
Rescaling the common friction gives the limiting unweighted relation

    E_i(f) = a_i / f,       a_i = E_i(1).

The unknown f is shared by all 192 records. With record values y_i and
independent uncertainties σ_i, fit f in [0.7, 1.6] by minimizing

    χ²(f) = Σᵢ [ (a_i/f − y_i) / σ_i ]².

Equivalently, fit z = 1/f by weighted least squares, enforce
z ∈ [1/1.6, 1/0.7], and store f = 1/z. Prediction uses this single
fitted friction for every experiment, including cyclic-valve inputs.

## 7. Assumptions used

1. The stationary particle/contact process exists and is ergodic for all
   allowed inputs; periodicity removes boundary terms.
2. x and y are angular coordinates on the periodic square, with
   normalized uniform y-distribution.
3. The Wiener processes and valve jumps have the specified independence;
   q is constant in x and v.
4. The prescribed temperature fields and valve are external. Only
   particle heat delivered to the connected bath enters the calorimeter.
5. Stationarity and measurement precede the m → 0 limit, at fixed
   controls. Mass is not fitted and is not a prediction input.
6. Detector weighting is applied to the transfer location and changes
   neither the dynamics nor the measured state.
