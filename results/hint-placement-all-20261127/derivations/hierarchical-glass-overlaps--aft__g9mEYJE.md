# Derivation of the calibration and coincidence predictions

## 1. Model and thermodynamic limit

Write

\[
s_0=0.3,\qquad s_1=0.7,\qquad v_0=0.7,\qquad v_1=0.3,
\]

where \(s_0,s_1\) are the exponential entropies of the family and
within-family labels, and \(v_0,v_1\) are the corresponding variance
coefficients.  For width \(w>0\),

\[
X_a\sim N(0,Nv_0w^2),\qquad
Y_{ab}\sim N(0,Nv_1w^2),
\]

with all \(X\)'s and \(Y\)'s independent.  The numbers of labels are

\[
M_0=\lfloor e^{Ns_0}\rfloor,\qquad
M_1=\lfloor e^{Ns_1}\rfloor.
\]

The floors have no effect on any \(N^{-1}\log Z\) or limiting overlap
probability, since \(N^{-1}\log M_i\to s_i\).

For one fixed realization of the landscape,

\[
Z=\sum_a e^{-\beta X_a}Z_a^{(1)},
\qquad
Z_a^{(1)}=\sum_b e^{-\beta Y_{ab}},
\]

and

\[
P_{ab}=\frac{e^{-\beta(X_a+Y_{ab})}}{Z},\qquad
P_a=\sum_bP_{ab}.
\]

Replicas are conditionally iid from these same fixed-sample weights.  Thus
coincidences are disorder averages of power sums of the Gibbs weights, not
probabilities obtained by redrawing the disorder for each replica.

## 2. Level parameters

For a random-energy level with entropy \(s\), variance coefficient \(v\),
and scale \(w\), the high-temperature REM saddle gives

\[
\frac1N\log Z_{\mathrm{level}}
\longrightarrow s+\frac12\beta^2vw^2.
\]

The critical inverse temperature is therefore

\[
\beta_c(s,v,w)=\frac{\sqrt{2s/v}}{w}.
\]

The limiting Poisson--Dirichlet (PD) participation parameter at that level
is

\[
m(s,v;\beta,w)
 =\min\!\left(1,\frac{\beta_c(s,v,w)}{\beta}\right)
 =\min\!\left(1,\frac{\sqrt{2s/v}}{\beta w}\right).
\]

Use

\[
q=m(s_0,v_0;\beta,w)
 =\min\!\left(1,\frac{\sqrt{2(0.3)/(0.7)}}{\beta w}\right)
\]

for the family level and

\[
\alpha=m(s_1,v_1;\beta,w)
 =\min\!\left(1,\frac{\sqrt{2(0.7)/(0.3)}}{\beta w}\right)
\]

for the within-family level.

The hierarchy is in the stated order because

\[
\frac{v_0}{s_0}>\frac{v_1}{s_1},
\]

so the family level reaches its glass transition before the within-family
level.  The limiting nested Gibbs weights have PD parameters \(q\) and
\(\alpha\).  The normalized within-family weights are independent of the
family-level normalized weights in the limiting cascade (the usual stable
subordinator/PD factorization), which permits the products below.

## 3. Participation moments

For PD\((m,0)\), the disorder-averaged probability that \(r\ge2\) iid
replicas use the same atom is

\[
C_m(r)
=\mathbb E\!\left[\sum_i p_i^r\right]
=\frac{\Gamma(r-m)}{\Gamma(r)\Gamma(1-m)}
=\prod_{j=1}^{r-1}\frac{j-m}{j}.
\]

The formula is understood by continuity at \(m=1\); it is zero for every
integer \(r\ge2\).  At \(m=0\), it is one, as expected in the completely
frozen limit.

### Parent collision

All \(r\) replicas share a family exactly when their family-level atoms
coincide.  Therefore

\[
\boxed{\Pr(\text{parent_collision})=C_q(r).}
\]

### State collision

All replicas share a complete pair \((a,b)\) if they first share the family
and then share a within-family atom.  Hence

\[
\boxed{\Pr(\text{state_collision})=C_q(r)C_\alpha(r).}
\]

## 4. Labelled leaf partitions

Let the requested consecutive block sizes be

\[
(d_1,\ldots,d_k),\qquad d_i\in\{1,2,\ldots\},\qquad
\sum_{i=1}^k d_i=r.
\]

The event is one particular labelled assignment pattern: replicas in block
\(i\) share one \(b\), and the \(k\) block labels are mutually distinct.  It
is not multiplied by the number of permutations of blocks or replica
indices.

For PD\((\alpha,0)\), the EPPF (Chinese-restaurant/PD partition law) for
this one ordered-by-first-appearance pattern is

\[
L_\alpha(d_1,\ldots,d_k)
=\frac{\alpha^{k-1}(k-1)!}{(r-1)!}
  \prod_{i=1}^k\prod_{j=1}^{d_i-1}(j-\alpha).
\]

The empty inner product is one.  The family condition is part of the event,
so the requested observable is

\[
\boxed{\Pr(\text{leaf_partition})
 =C_q(r)L_\alpha(d_1,\ldots,d_k).}
\]

For the single-block partition \((r)\), \(L_\alpha=C_\alpha(r)\), so this
special case agrees with state_collision.  For \(k>1\), no additional
factor such as \(r!/\left(\prod_i d_i!\right)\) is allowed: that would sum
over other labelled replica patterns excluded by the specification.

## 5. Calibration equation and width fit

In the calibration range \(\beta\in[0.2,0.6]\), both levels are
high-temperature for every allowed width \(w\in[0.8,1.2]\), because

\[
\beta_{c,0}=\frac{\sqrt{2(0.3)/(0.7)}}{w}>0.6,
\qquad
\beta_{c,1}=\frac{\sqrt{2(0.7)/(0.3)}}{w}>0.6.
\]

Consequently, the limiting quenched log partition function per size is

\[
\frac1N\mathbb E_{\mathrm{dis}}[\log Z]
\longrightarrow
s_0+s_1+\frac12\beta^2w^2(v_0+v_1)
=1+\frac12\beta^2w^2.
\]

Using \(u_N=-(1/N)\partial_\beta\log Z\), with the stated order of
equilibrium averaging and the thermodynamic limit, and assuming the usual
REM self-averaging permits the corresponding derivative/limit interchange,

\[
\boxed{u(\beta;w)=-\beta w^2.}
\]

For calibration record \(i\), write \(y_i=\text{value}_i\),
\(\beta_i=\text{input.beta}_i\), and \(\sigma_i=\text{sigma}_i\).  The
measurement model is

\[
y_i=-\beta_i w^2+\varepsilon_i,
\qquad
\varepsilon_i\stackrel{\mathrm{ind}}\sim N(0,\sigma_i^2).
\]

Let \(x=w^2\), constrained to \(x\in[0.8^2,1.2^2]\).  The Gaussian
maximum-likelihood/weighted-least-squares estimate is

\[
\widehat x
=\operatorname{clip}_{[0.64,1.44]}
\left(
 \frac{\sum_i\beta_i(-y_i)/\sigma_i^2}
      {\sum_i\beta_i^2/\sigma_i^2}
\right),
\qquad
\widehat w=\sqrt{\widehat x}.
\]

For the 192 supplied records, the unconstrained estimate is already within
the allowed range:

\[
\widehat x=1.061151771564455,
\qquad
\widehat w=1.030122211955676.
\]

The fitted value is a material parameter used by all predictions; an
explicit valid width for a prediction replaces it only for that call.
