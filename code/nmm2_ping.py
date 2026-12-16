"""
Exact mean-field NMM2 PING (pyramidal--interneuron gamma) under an AM field.

Third model in TN0484, after the heuristic single-column Jansen--Rit (NMM1) and the
laminar LaNMM (NMM1): here the firing-rate nonlinearity is *derived* (the quadratic
v^2 term of the Montbrio--Pazo--Roxin mean field), not a postulated sigmoid. We show
the same mechanism --- square-law demodulation of an AM field, resonantly amplified
near a Hopf bifurcation --- in the exact next-generation theory, now at gamma.

Model: two-population E--I push--pull motif with second-order (AMPA/GABA) synapses,
in the exact (dimensional) MPR form used by Raul Palma's AUTO continuation
(qifnmm.f90) and direct integration (ping_nmm2.py):

    tau_e r_e' = Delta/(pi tau_e) + 2 r_e v_e
    tau_e v_e' = eta - (pi tau_e r_e)^2 + v_e^2 + F(t)  + tau_e * C (A_ee s_e - A_ei s_i)
    tau_i r_i' = Delta/(pi tau_i) + 2 r_i v_i
    tau_i v_i' = eta - (pi tau_i r_i)^2 + v_i^2         + tau_i * C (A_ie s_e - A_ii s_i)

with tau=(tau_e,tau_a,tau_i,tau_g)=(15,10,7.5,2.5), A=(A_ee,A_ei,A_ie,A_ii)=(1,1,1,2),
global coupling C=15, Delta=1, and second-order synapses s_e=K_a[r_e] (tau_a),
s_i=K_g[r_i] (tau_g), each obeying tau^2 s'' + 2 tau s' + s = r.

IMPORTANT (vs. the earlier reconstruction): the bifurcation parameter is the common
background drive **eta** (in BOTH populations) --- there is NO separate excitatory
current "I". On this branch the field-free Jacobian gives a Hopf bifurcation
at eta = 1.11045 (onset frequency 53.97 Hz, rounded). Every
tau-scaling of the canonical MPR form is kept: the (pi tau r)^2 curvature term, the
Delta/(pi tau) rate term, and the tau-scaled synaptic coupling. Time unit ~ 1 ms, so
frequencies are in Hz (cycles/time-unit x 1000). The AM electric field enters the
excitatory membrane current, F(t)=A[1+cos Omega t]cos(w_c t) (MPR coupling
delta V = lambda.E), and is rectified by the exact quadratic v_e^2 term.

State (vectorized over a parameter grid):
   0 r_e  1 v_e   2 r_i  3 v_i   4 s_e 5 z_e (AMPA, K[r_e])   6 s_i 7 z_i (GABA, K[r_i])

The onset calculation uses the PING Jacobian in ping_fast_carrier_check.py.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import figstyle; figstyle.apply()
import overlap
from matplotlib.colors import LogNorm

# --- NMM2-PING parameters (Raul Palma AUTO model qifnmm.f90 / ping_nmm2.py) ---
TAU_E, TAU_A, TAU_I, TAU_G = 15.0, 10.0, 7.5, 2.5
A_EE, A_EI, A_IE, A_II = 1.0, 1.0, 1.0, 2.0      # synaptic weights A=(1,1,1,2)
C = 15.0                                          # global coupling
DEL = 1.0                                         # Delta (half-width)
PI = np.pi
FIGDIR = os.environ.get("TN_FIGDIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")



# --- applied-field waveform -------------------------------------------------
# 'am'      : A(1 + cos Om t) cos(wc t)        -- the modulated-carrier surrogate
# 'twotone' : A[cos(w1 t) + cos(w2 t)],  w2-w1 = Om  -- the physical TI waveform
# At m = 1 the two share their peak amplitude (2A) and their leading quadratic
# component at Omega; they differ in DC and in the second harmonic (the surrogate
# emits a 2*Omega line at 25% of the fundamental, two tones emit none).
WAVE = 'am'

def _field(t, A, wO, wc):
    if A == 0.0:
        return 0.0
    if WAVE == 'am':
        return A*(1.0 + np.cos(wO*t))*np.cos(wc*t)
    if WAVE == 'twotone':
        return A*(np.cos((wc - wO/2.0)*t) + np.cos((wc + wO/2.0)*t))
    raise ValueError(f"unknown WAVE {WAVE!r}")

def _rhs(y, t, eta, A, wO, wc):
    """RHS of the 8-D system, vectorized over the last axis. eta is the common
    background drive (bifurcation parameter); F drives the E membrane current."""
    r_e, v_e, r_i, v_i, s_e, z_e, s_i, z_i = y
    F = _field(t, A, wO, wc)
    return np.array([
        (DEL/(PI*TAU_E) + 2*r_e*v_e)/TAU_E,
        (eta - (PI*TAU_E*r_e)**2 + v_e**2 + F)/TAU_E + C*(A_EE*s_e - A_EI*s_i),
        (DEL/(PI*TAU_I) + 2*r_i*v_i)/TAU_I,
        (eta - (PI*TAU_I*r_i)**2 + v_i**2)/TAU_I   + C*(A_IE*s_e - A_II*s_i),
        z_e/TAU_A, (r_e - 2*z_e - s_e)/TAU_A,
        z_i/TAU_G, (r_i - 2*z_i - s_i)/TAU_G,
    ])


def _init(n):
    """Small-amplitude (from-rest) init on the stable-focus side."""
    y = np.zeros((8, n)); y[0]=0.05; y[1]=-2.0; y[2]=0.05; y[3]=-2.0; y[4]=0.05; y[6]=0.05
    return y


def _rk4(y, t, dt, *args):
    k1=_rhs(y,t,*args); k2=_rhs(y+0.5*dt*k1,t+0.5*dt,*args)
    k3=_rhs(y+0.5*dt*k2,t+0.5*dt,*args); k4=_rhs(y+dt*k3,t+dt,*args)
    return y+(dt/6.0)*(k1+2*k2+2*k3+k4)


# ============================================================
# field-free bifurcation scan (to locate the gamma Hopf in eta)
# ============================================================
def bifurcation(etagrid, T=2000.0, dt=0.02, t_meas=500.0):
    """Field-free min/max of r_e vs eta; returns (re_min, re_max, f_onset_Hz)."""
    etagrid = np.asarray(etagrid, float); n = len(etagrid); y = _init(n)
    nset = int((T-t_meas)/dt); nmeas = int(t_meas/dt)
    t = 0.0
    for _ in range(nset): y = _rk4(y, t, dt, etagrid, 0.0, 0.0, 0.0); t += dt
    rmin = np.full(n, np.inf); rmax = np.full(n, -np.inf); buf = []
    for k in range(nmeas):
        y = _rk4(y, t, dt, etagrid, 0.0, 0.0, 0.0); t += dt
        rmin = np.minimum(rmin, y[0]); rmax = np.maximum(rmax, y[0])
        if k % 4 == 0: buf.append(y[0].copy())
    buf = np.array(buf); amp = rmax - rmin
    # onset frequency: first oscillating eta, dominant freq of r_e
    f_onset = np.nan
    osc = np.where(amp > 1e-3)[0]
    if len(osc):
        j = osc[0]; x = buf[:, j] - buf[:, j].mean()
        fr = np.fft.rfftfreq(len(x), d=dt*4); P = np.abs(np.fft.rfft(x*np.hanning(len(x))))
        f_onset = fr[1+np.argmax(P[1:])]*1000.0
    return rmin, rmax, f_onset


# ============================================================
# AM-driven lock-in over a (Delta f, eta) grid
# ============================================================
def dominant_frequency(windowed, dt, pad=8):
    """Dominant non-DC frequency of each windowed rate trace. dt is in ms.

    A 1.5 s record puts odd Hz halfway between the original bins. Sample the
    same spectrum more finely and fit a parabola to the peak and its two
    neighbors. Padding improves peak localization, not spectral resolution.
    Process columns in blocks to bound the extra FFT storage.
    """
    nfft = pad * len(windowed)
    freq = np.empty(windowed.shape[1])
    for start in range(0, len(freq), 16):
        block = windowed[:, start:start+16].T
        mag = np.abs(np.fft.rfft(block, n=nfft, axis=1))
        k = 1 + np.argmax(mag[:, 1:], axis=1)
        interior = (k > 1) & (k < mag.shape[1] - 1)
        j = np.flatnonzero(interior)
        q = k[j]
        left, mid, right = mag[j, q-1], mag[j, q], mag[j, q+1]
        denom = left - 2*mid + right
        peak = k.astype(float)
        peak[j] += np.divide(0.5*(left-right), denom, out=np.zeros_like(left), where=denom < 0)
        freq[start:start+len(k)] = peak * (1000.0 / (dt*nfft))
    return freq


def common_drive_hopf():
    """Upper growth rate crosses zero on the high-rate PING branch."""
    from scipy.optimize import bisect
    from ping_fast_carrier_check import ping_equilibrium, ping_jacobian

    def leading_mode(eta):
        x = ping_equilibrium(C, eta)
        eig = np.linalg.eigvals(ping_jacobian(x, C))
        return eig[eig.real.argmax()]

    onset = bisect(lambda eta: leading_mode(eta).real, 1.0, 1.25)
    return onset, abs(leading_mode(onset).imag) * 1000 / (2 * PI)


def lockin_map(etagrid, dfgrid_Hz, A=8.0, fc_Hz=300.0, t_settle=800.0, t_meas=1500.0, dt=0.05,
               return_fout=False):
    """Lock-in amplitude of r_e at the envelope frequency, over the outer grid
    (etagrid x dfgrid). Returns array of shape (len(etagrid), len(dfgrid_Hz)).

    With return_fout=True also returns the dominant (largest non-DC) output
    frequency of r_e in Hz, on the same grid. Lock-in amplitude cannot
    distinguish a forced response at Delta f from genuine frequency capture,
    because both put power at Delta f. The screen
    |f_out - Delta f| < 0.3 Hz identifies frequency dominance, not phase capture."""
    EE, DD = np.meshgrid(etagrid, dfgrid_Hz, indexing="ij")
    eta = EE.ravel().copy(); dfflat = DD.ravel().copy()
    n = eta.size; y = _init(n)
    wc = 2*PI*(fc_Hz/1000.0); wO = 2*PI*(dfflat/1000.0)
    nset = int(t_settle/dt); nmeas = int(t_meas/dt); t = 0.0
    for _ in range(nset): y = _rk4(y, t, dt, eta, A, wO, wc); t += dt
    buf = np.empty((nmeas, n)); ts = np.empty(nmeas)
    for k in range(nmeas):
        y = _rk4(y, t, dt, eta, A, wO, wc); t += dt
        buf[k] = y[0]; ts[k] = t
    w = np.hanning(nmeas)[:, None]
    bar = (w*buf).sum(0)/w.sum()
    c = np.cos(wO[None, :]*ts[:, None]); s = np.sin(wO[None, :]*ts[:, None])
    Iq = 2*(w*(buf-bar)*c).sum(0)/w.sum(); Qq = 2*(w*(buf-bar)*s).sum(0)/w.sum()
    amp = np.sqrt(Iq**2+Qq**2).reshape(EE.shape)
    if not return_fout:
        return amp
    fout = dominant_frequency(w*(buf-bar), dt).reshape(EE.shape)
    return amp, fout


def lockin_curve(eta0, dfgrid_Hz, A=8.0, fc_Hz=300.0, t_settle=800.0, t_meas=1500.0, dt=0.05):
    """Resonance curve at a single eta (vectorized over Delta f)."""
    return lockin_map(np.array([eta0]), dfgrid_Hz, A=A, fc_Hz=fc_Hz,
                      t_settle=t_settle, t_meas=t_meas, dt=dt)[0]


# ============================================================
# figures: resonance curves (analog of JR Fig. res) + map (analog of Fig. map)
# ============================================================
def make_figures(A=8.0, fc_Hz=300.0):
    os.makedirs(FIGDIR, exist_ok=True)
    # eta cropped to where the physics happens (Hopf near 1.1) and sampled
    # ~4x finer: the old -5..30 grid at ~1 unit spacing left >40% of the panel
    # empty and rendered the ridge as disconnected tiles.
    etagrid = np.linspace(-4.0, 12.0, 65)
    dfgrid = np.linspace(30.0, 110.0, 81)
    eta_hopf, f_onset = common_drive_hopf()
    print(f"gamma Hopf at eta={eta_hopf:.6f}, onset f0={f_onset:.2f} Hz")
    # Keep the integration and lock-in unchanged. A row block fits in memory
    # without storing all 5,265 traces and trigonometric arrays together.
    rows = [lockin_map(e, dfgrid, A=A, fc_Hz=fc_Hz, return_fout=True)
            for e in np.array_split(etagrid, 5)]
    M, FOUT = (np.vstack(values) for values in zip(*rows))
    dominant = (np.abs(FOUT - dfgrid[None, :]) < 0.3) & (etagrid[:, None] > eta_hopf)
    print(f"dominant at {dominant.sum()} grid points on the oscillatory side")

    # ---- Fig.: resonance map in stable-focus and autonomous regimes --------------
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    # Keep the color values and the markers centered on the same samples.
    im = ax.pcolormesh(dfgrid, etagrid, M, shading="nearest", cmap="viridis", rasterized=True,
                       norm=LogNorm(vmin=max(M.max()*1e-3, 1e-5), vmax=M.max()))
    i, j = np.nonzero(dominant)
    ax.scatter(dfgrid[j], etagrid[i], s=11, c="white", edgecolors="#273453",
               linewidths=0.55, zorder=3)
    if np.isfinite(eta_hopf):
        ax.axhline(eta_hopf, color="w", ls="--", lw=1)
        ax.text(dfgrid[-1]-5, eta_hopf+0.4, "Hopf", color="w", ha="right", fontsize=8)
    ax.set_xticks(np.arange(30, 111, 10))
    ax.set_xlabel(r"$\Delta f$ (Hz)")
    ax.set_ylabel(r"$\bar\eta$")
    plt.colorbar(im, ax=ax, label=r"$r_E$ amplitude at $\Delta f$ (ms$^{-1}$)")
    fig.tight_layout()
    figstyle.scale_text(fig, placed_frac=0.72)
    overlap.check(fig, placed_frac=0.72, name="nmm2_ping.py")
    fig.savefig(os.path.join(FIGDIR, "fig_nmm2_map.png"), dpi=300)
    fig.savefig(os.path.join(FIGDIR, "fig_nmm2_map.pdf"), dpi=300); plt.close(fig)

    # ---- Fig.: resonance curves (stable side | limit-cycle side) ----
    stable = [-2.0, 0.0, 0.7, 0.9]
    cycle = [2.0, 5.0, 11.0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=False)
    for e0 in stable:
        a1.plot(dfgrid, lockin_curve(e0, dfgrid, A=A, fc_Hz=fc_Hz), label=f"$\\bar\\eta={e0:g}$")
    figstyle.panel(a1, "a")
    a1.set_xlabel(r"envelope frequency $\Delta f$ (Hz)")
    a1.set_ylabel(r"lock-in response at $\Delta f$ (a.u.)")
    a1.legend(fontsize=8, title="approaching Hopf")
    for e0 in cycle:
        a2.plot(dfgrid, lockin_curve(e0, dfgrid, A=A, fc_Hz=fc_Hz), label=f"$\\bar\\eta={e0:g}$")
    figstyle.panel(a2, "b")
    a2.set_xlabel(r"envelope frequency $\Delta f$ (Hz)")
    a2.legend(fontsize=8)
    for axis in (a1, a2):
        axis.set_xlim(dfgrid[0], dfgrid[-1])
        axis.set_xticks([40, 60, 80, 100])
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    figstyle.scale_text(fig, placed_frac=1)
    overlap.check(fig, placed_frac=1, name="nmm2_ping.py")
    fig.savefig(os.path.join(FIGDIR, "fig_nmm2_resonance.png"), dpi=300)
    fig.savefig(os.path.join(FIGDIR, "fig_nmm2_resonance.pdf")); plt.close(fig)
    print("wrote fig_nmm2_resonance and fig_nmm2_map")
    return eta_hopf, f_onset


if __name__ == "__main__":
    make_figures()
