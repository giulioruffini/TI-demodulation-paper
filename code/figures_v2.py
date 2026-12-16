"""v2 figures: concept schematic, bifurcation+sigmoid, 2-D map,
carrier independence (+ synapse transfer function), operating-point law."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import figstyle
import overlap
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from jr_demod import Sigm, Sigm1, Sigm2, A, a, v0, e0, r, P_HOPF
import os, figstyle; figstyle.apply()
FIGS = os.environ.get("TN_FIGDIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(FIGS, exist_ok=True)

NEB=figstyle.NEBLUE; NEB2="#2f7ec4"; NEL=figstyle.NEBLUE_L; NER=figstyle.NERED; GR=figstyle.NEGRAY
d = np.load("analyses_v2.npz")

# ============================================================== FIG 1: concept
def concept():
    fig = plt.figure(figsize=(11.5, 4.4)); ax = fig.add_axes([0,0,1,1]); ax.axis("off")
    ax.set_xlim(0,100); ax.set_ylim(0,44)
    stages = [
        (2 , "Local polarization\n$s(t)$", "carrier $f_c$\nenvelope $\\Omega$", NEL),
        (27, "Nonlinear\ndetector", "firing-rate sigmoid\n$\\sigma(v)$,  curvature $\\sigma''$", NEB2),
        (52, "Tuned\nresonator", "2nd-order synapses\nnear Hopf,  $f_0$", NEB2),
        (77, "Demodulated\noutput @ $\\Omega$", "alpha rhythm\nrecovered", NEL),
    ]
    w=20; h=16; y=11
    for x,title,sub,col in stages:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.4,rounding_size=1.2",
                     fc=col, ec=NEB, lw=1.6, alpha=0.9))
        ax.text(x+w/2, y+h-2.6, title, ha="center", va="top", fontsize=10,
                weight="bold", color="white" if col==NEB2 else NEB)
        ax.text(x+w/2, y+2.6, sub, ha="center", va="bottom", fontsize=8.2,
                color="white" if col==NEB2 else "#0a3050")
    for x0 in [2+w, 27+w, 52+w]:
        ax.add_patch(FancyArrowPatch((x0+0.4,y+h/2),(x0+3.6,y+h/2),
                     arrowstyle="-|>", mutation_scale=16, lw=2, color=GR))
    # radio analogy strip
    ax.text(50,41,"The cortical column as an AM radio receiver",ha="center",
            fontsize=12, weight="bold", color=NEB)
    analog=["RF signal","square-law /\ndiode detector","RLC tank\n(tuned)","audio (message)"]
    for (x,_,_,_),lab in zip(stages,analog):
        ax.text(x+w/2, y-3.0, lab, ha="center", va="center", fontsize=8,
                style="italic", color=GR)
    # mini waveforms above boxes: AM -> rectified -> filtered -> recovered envelope
    def wav(xc, kind, tag):
        axx=fig.add_axes([xc/100-0.066, 0.69, 0.13, 0.17]); axx.axis("off")
        tt=np.linspace(0,1,500); env=1+0.8*np.cos(2*np.pi*2*tt); am=env*np.cos(2*np.pi*22*tt)
        if   kind=="am":     s=am
        elif kind=="rect":   s=am**2                                   # detector output (rectified)
        elif kind=="ripple": s=np.cos(2*np.pi*2*tt)+0.16*np.cos(2*np.pi*22*tt)  # post-tank
        else:                s=np.cos(2*np.pi*2*tt)                    # recovered envelope
        axx.plot(tt,s,color=NEB,lw=1.0); axx.margins(y=0.15)
    wav(12,"am","Local polarization"); wav(37,"rect","rectified"); wav(62,"ripple","filtered"); wav(87,"sine","envelope @ $\\Omega$")
    figstyle.scale_text(fig, placed_frac=1)
    overlap.check(fig, placed_frac=1, name="figures_v2.py")
    fig.savefig(f"{FIGS}/fig_concept.png",dpi=300); fig.savefig(f"{FIGS}/fig_concept.pdf")
    print("wrote fig_concept")

# ============================================ FIG 2: bifurcation + sigmoid/sigma''
def bifurcation_sigmoid():
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.0))
    # --- (a) full Jansen-Rit continuation (AUTO), data from Raul de Palma ---
    # Solid branches are stable, dashed branches unstable. The paper uses v = y1 - y2.
    b = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jr_bifurcation.npz"),
                allow_pickle=True)
    def _branch(p, y, stable, color, label=None):
        # Preserve continuation order through folds. Gaps in each mask break the line
        # wherever the branch changes stability.
        ax[0].plot(p, np.where(stable, y, np.nan), color=color, lw=1.5, zorder=3, label=label)
        ax[0].plot(p, np.where(stable, np.nan, y), color=color, lw=1.5,
                   linestyle=(0, (4, 2.5)), zorder=2)
    # The alpha branch is bounded by two Hopf points; the SNIC belongs to lc1.
    alpha_hopf = (89.829, P_HOPF)
    ax[0].axvspan(*alpha_hopf, color=NEL, alpha=0.14, lw=0, zorder=0)
    _branch(b["fp_p"], b["fp_v"], b["fp_stable"], NEB, "fixed point")
    lc_lab = "limit cycle"
    for pre in ("lc1", "lc2"):
        st = b[f"{pre}_stable"]
        for ext in ("min", "max"):
            _branch(b[f"{pre}_p"], b[f"{pre}_{ext}"], st, NER, lc_lab); lc_lab = None
    for lab, val in zip(b["bif_label"], b["bif_value"]):    # bifurcation markers + rotated labels
        if not (-70 < val < 345):
            continue
        ax[0].axvline(val, color=GR, ls="--", lw=0.8, alpha=0.55, zorder=1)
        ax[0].text(val + 3.5, -5.2, str(lab), rotation=90, fontsize=7.6, va="bottom", color=GR)
    ax[0].text(210, 4.6, "alpha limit cycle", color=NEB, fontsize=7.5,
               ha="center", style="italic")
    ax[0].text(322, 2.4, "stable focus\n$f_0\\approx11.16$ Hz", color=GR,
               fontsize=7.8, ha="left", va="center", style="italic")
    ax[0].set_xlim(-70, 345); ax[0].set_ylim(-5.7, 12.5)
    ax[0].set_xlabel(r"external input  $p$  (s$^{-1}$)"); ax[0].set_ylabel("LFP $v=y_1-y_2$ (mV)")
    ax[0].legend(loc="upper left", fontsize=7.5, handlelength=1.4, handletextpad=0.4,
                 frameon=True, facecolor="white", framealpha=1, edgecolor="none")
    figstyle.panel(ax[0], "a")

    vv=np.linspace(-2,16,400)
    axb=ax[1]; axt=axb.twinx()
    axb.plot(vv, Sigm(vv), color=NEB, lw=2, label="$\\sigma(v)$")
    axt.plot(vv, Sigm2(vv), color=NER, lw=1.6, ls="--", label="$\\sigma''(v)$")
    axt.axhline(0, color=GR, lw=0.6)
    axb.axvline(v0, color=GR, ls=":", lw=1)   # marks inflection v0 (sigma''=0); the caption explains it,
                                              # so no in-plot label -- it collided with the descending sigma'' curve
    # These are field-free fixed points, including the unstable branch.
    # Resolve the six nearby equilibria without covering either curve.
    zoom = axb.inset_axes([.635, .54, .32, .25])
    zoom.plot(vv, Sigm(vv), color=NEB, lw=1.1)
    zoom.set(xlim=(7.68, 8.67), ylim=(3.6, 4.1), xticks=[], yticks=[])
    for spine in zoom.spines.values():
        spine.set(visible=True, color=GR, linewidth=.55)
    for vop, p in zip(d["v_ref"], d["p_ref"]):
        for axis, size in ((axb, 2.3), (zoom, 5.7)):
            axis.plot(vop, Sigm(vop), "o", mec=NEB, mew=.8,
                      mfc=NEB2 if p>P_HOPF else "white", ms=size)
    axb.indicate_inset_zoom(zoom, edgecolor=GR, linewidth=.6, alpha=.72)
    axb.set_xlabel("membrane potential $v$ (mV)")
    axb.set_ylabel("$\\sigma(v)$  (s$^{-1}$)", color=NEB)
    axt.set_ylabel(r"$\sigma''(v)$ (s$^{-1}$ mV$^{-2}$)", color=NER)
    l1,la1=axb.get_legend_handles_labels(); l2,la2=axt.get_legend_handles_labels()
    axb.legend(l1+l2, la1+la2, fontsize=8, frameon=False, loc="upper left")
    figstyle.panel(axb, "b")
    # enlarged type makes dense ticks collide; thin them instead of shrinking it
    from matplotlib.ticker import MaxNLocator
    ax[0].set_xticks([0, 100, 200, 300])
    axb.xaxis.set_major_locator(MaxNLocator(5))
    axb.yaxis.set_major_locator(MaxNLocator(5))
    axt.yaxis.set_major_locator(MaxNLocator(5))
    fig.tight_layout(w_pad=6.0)     # keep panel (b)'s y-labels off panel (a)
    figstyle.scale_text(fig, placed_frac=1, max_scale=1.5)
    overlap.check(fig, placed_frac=1, name="figures_v2.py")
    fig.savefig(f"{FIGS}/fig_bifurcation_sigmoid.png",dpi=300)
    fig.savefig(f"{FIGS}/fig_bifurcation_sigmoid.pdf"); print("wrote fig_bifurcation_sigmoid")

# ===================================================== FIG 3: 2-D resonance map
def resonance_map():
    fig, ax = plt.subplots(figsize=(7.2,4.3))
    fmap=d["f_map"]; pmap=d["p_map"]; Amap=d["A_map"]
    ext=[fmap[0],fmap[-1],pmap[0],pmap[-1]]
    im=ax.imshow(Amap, origin="lower", aspect="auto", extent=ext, cmap="viridis", interpolation="bilinear")
    ax.axvline(11.1, color="white", ls=":", lw=1)
    ax.annotate("near Hopf\n(high Q)", xy=(8.7, 320), color="white", fontsize=8.5, va="bottom")
    ax.annotate("far from Hopf", xy=(8.7, 396), color="white", fontsize=8.5, va="top")
    ax.set_xlabel("envelope frequency  $\\Omega/2\\pi$  (Hz)")
    ax.set_ylabel("external input  $p$  (Hz)")
    fig.colorbar(im, label="response @ $\\Omega$ (mV)")
    fig.tight_layout()
    figstyle.scale_text(fig, placed_frac=0.74)
    overlap.check(fig, placed_frac=0.74, name="figures_v2.py")
    fig.savefig(f"{FIGS}/fig_resonance_map.png",dpi=300)
    fig.savefig(f"{FIGS}/fig_resonance_map.pdf"); print("wrote fig_resonance_map")

# ====================================== FIG 4: carrier independence + synapse TF
def carrier_independence():
    # Rate and voltage have different units; compare their normalized carrier profiles.
    fig, ax = plt.subplots(1, 2, figsize=(11,4.0))
    fc=d["fc_grid"]
    ax[0].semilogx(fc, d["A_ci_cl"]/d["A_ci_cl"][-1], "o-", color=NEB, label="closed-loop JR (near Hopf)")
    ax[0].semilogx(fc, d["A_ci_ol"]/d["A_ci_ol"][-1], "s--", color=NER, ms=4, label="open-loop detector")
    ax[0].axvline(d["F0"], color=NER, ls=":", lw=1); ax[0].text(d["F0"]*1.05, 1.18,
        "$f_0$", color=NER, fontsize=9)
    ax[0].set_ylim(0.94, 1.21)
    ax[0].set_xlabel("carrier frequency  $f_c$  (Hz)")
    ax[0].set_ylabel("response / response at 300 Hz")
    ax[0].legend(fontsize=8, frameon=False); ax[0].spines[["top","right"]].set_visible(False)

    w=2*np.pi*np.logspace(0,3,400)
    H=(A*a)/np.abs((1j*w+a)**2)          # excitatory 2nd-order synapse |H(w)|
    H=H/(A/a)   # exact DC gain
    ax[1].loglog(w/(2*np.pi), H, color=NEB, lw=2)
    ax[1].axvline(a/(2*np.pi), color=GR, ls=":", lw=1)
    ax[1].axvspan(8,13, color=NER, alpha=0.12)
    ax[1].axvline(100, color=NEB2, ls="--", lw=1)
    ax[1].set_xlabel("frequency (Hz)"); ax[1].set_ylabel(r"$|H_s(\omega)|/|H_s(0)|$")
    figstyle.panel(ax[0], "a"); figstyle.panel(ax[1], "b")
    fig.tight_layout()
    figstyle.scale_text(fig, placed_frac=1)
    overlap.check(fig, placed_frac=1, name="figures_v2.py")
    fig.savefig(f"{FIGS}/fig_carrier_independence.png",dpi=300)
    fig.savefig(f"{FIGS}/fig_carrier_independence.pdf"); print("wrote fig_carrier_independence")

# ================================================ FIG 5: operating-point law (signed)
def operating_point():
    fig, ax = plt.subplots(figsize=(7.6,4.4))
    vg=d["vgrid"]
    ax.axhline(0, color=GR, lw=0.6)
    ax.plot(vg, d["A_ol_signed"], color=NEB, lw=2, label="measured (signed, in-phase) $A_\\Omega$")
    ax.plot(vg, d["A_theory_signed"], "--", color=NER, lw=1.6,
            label="$\\frac{1}{2}\\sigma''(v^*)\\,\\varepsilon^2 m$  (theory)")
    ax.axvline(v0, color=GR, ls=":", lw=1)
    ax.annotate("inflection $v_0$:\n$\\sigma''=0$, sign flips", xy=(v0,0),
                xytext=(v0-6.5, ax.get_ylim()[0]*0.55),
                fontsize=8, color=GR, arrowprops=dict(arrowstyle="->", color=GR, lw=0.8))
    yref=np.interp(d["v_ref"], vg, d["A_ol_signed"])
    ax.plot(d["v_ref"], yref, "o", color="#1a9850", ms=6, label="JR operating points ($p$=265–395)")
    ax.set_xlabel("operating point  $v^*$  (mV)   [indexed by PEIX]")
    ax.set_ylabel(r"open-loop rate at $\Omega$ (s$^{-1}$)")
    ax.legend(fontsize=8.5, frameon=False, loc="upper right"); ax.spines[["top","right"]].set_visible(False)
    fig.tight_layout()
    figstyle.scale_text(fig, placed_frac=0.74)
    overlap.check(fig, placed_frac=0.74, name="figures_v2.py")
    fig.savefig(f"{FIGS}/fig_operating_point.png",dpi=300)
    fig.savefig(f"{FIGS}/fig_operating_point.pdf"); print("wrote fig_operating_point")

if __name__=="__main__":
    concept(); bifurcation_sigmoid(); resonance_map()
    carrier_independence(); operating_point()
    print("v2 figures done.")
