"""Reproduce the controls in Figs. 8c and S8 and the QIF checks in Sec. S4.7.

From the project root, run python code/verify_receiver_controls.py [jr|ping|qif].
The integrations take several minutes. No results or figures are overwritten.
"""
import argparse
import numpy as np


def jr_control(settling, dt):
    from jr_demod import Sigm1, fixed_point_state, integrate, rhs

    p = np.array([330.0])
    omega = np.array([2 * np.pi * 11.1])
    rest = fixed_point_state(p)
    v = rest[:, 1] - rest[:, 2]
    tangent = (v, Sigm1(v))
    result = []
    for lin in (None, tangent):
        np.testing.assert_allclose(rhs(rest, p, 0.0, lin), 0.0, atol=1e-9)
        amplitude = integrate(p, omega, 1.0, 1.0, 100.0, settling, 3.0, dt,
                              wave="twotone", lin=lin, initial_state=rest)[0]
        np.testing.assert_array_equal(rest, fixed_point_state(p))
        result.append(amplitude)
    full, linearized = result
    print(f"JR   settle {settling:g} s  step {1000*dt:g} ms  v* {v[0]:.7f} mV  "
          f"full {full:.8g} mV  tangent {linearized:.8g} mV  "
          f"ratio {full/linearized:.8g}", flush=True)
    return full / linearized


def check_jr():
    ratio = jr_control(60, 2e-4)
    np.testing.assert_allclose(ratio, 225.34, atol=0.01)
    for settle, dt in [(90, 2e-4), (60, 1e-4)]:
        np.testing.assert_allclose(jr_control(settle, dt), ratio, rtol=1e-4, atol=0)


def ping_screen(eta, df, start, duration, dt):
    from nmm2_ping import lockin_map

    # Start times are measured from the initial conditions. The second
    # recording continues from the first without resetting the carrier.
    screens = []
    for block in np.array_split(eta, int(np.ceil(len(eta) * duration / dt / 420000))):
        amp, peaks = lockin_map(block, df, A=8.0, fc_Hz=300.0, t_settle=start,
                                t_meas=duration, dt=dt, return_fout=True)
        if not (np.isfinite(amp).all() and np.isfinite(peaks).all()):
            raise ValueError("Nonfinite PING response")
        screens.append(np.abs(peaks - df) < 0.3)
    screen = np.vstack(screens)
    print(f"PING start {start:g} ms  duration {duration:g} ms  step {dt:g} ms  "
          f"points {screen.sum()}  odd frequencies {screen[:, 1::2].sum()}", flush=True)
    return screen


def check_ping():
    from nmm2_ping import common_drive_hopf

    onset, frequency = common_drive_hopf()
    print(f"PING onset {onset:.7g}, frequency {frequency:.5g} Hz", flush=True)
    eta = np.linspace(-4.0, 12.0, 65)
    eta = eta[eta > onset]  # The dominance screen is defined above onset.
    df = np.arange(30.0, 111.0)
    first = ping_screen(eta, df, 800, 1500, 0.05)
    later = ping_screen(eta, df, 2300, 3000, 0.05)
    np.testing.assert_equal([first.sum(), later.sum(), (first & later).sum()], [27, 28, 27])
    np.testing.assert_array_equal(ping_screen(eta, df, 800, 1500, 0.025), first)


def qif_measurements(eta, df, peak, dt):
    import qif_raster as qif

    duration = np.ceil(0.8 * df) * 1000 / df
    total = 800 + duration
    start = int((total - duration) / dt)
    old_wave, old_peak = qif.WAVE, qif.VPEAK
    try:
        qif.WAVE, qif.VPEAK = "twotone", peak
        q = qif.qif_run(eta, 35, 300, df, 8000, 8000, total, dt, duration, nrec=0)
    finally:
        qif.WAVE, qif.VPEAK = old_wave, old_peak
    ac = qif.lockin(q["ts"], q["re_t"], df, start)
    metrics = np.array([q["rmean"], ac, q["VS"]])
    print(f"QIF eta {eta}  cutoff {peak}  step {dt} ms  "
          f"mean and lock-in (per ms), pooled vector strength {metrics}", flush=True)
    return metrics


def check_qif():
    for eta, df in [(0.85, 55), (1.5, 42)]:
        # Axes are time step, spike cutoff, metric. Compare each condition
        # with its own plotted trace, never with the other background drive.
        runs = np.array([[qif_measurements(eta, df, peak, dt)
                          for peak in (100, 200, 400)] for dt in (0.0025, 0.00125)])
        changes = 100 * (runs / runs[0, 0] - 1)
        largest = np.abs(changes).max(axis=(0, 1))
        print(f"Maximum absolute changes (%) {largest}", flush=True)
        np.testing.assert_array_less(largest[:2], [3, 2.2])
        np.testing.assert_array_less(np.abs(changes[1, 0, 1:]), [0.3, 1.2])
        if eta == 0.85:
            np.testing.assert_allclose(runs[:, :, 2], [[.115, .168, .193], [.114, .159, .186]],
                                       atol=.0005, rtol=0)
            np.testing.assert_allclose(changes[0, 1, 2], 46.1, atol=0.1, rtol=0)
            np.testing.assert_array_less(abs(changes[0, 1, 1]), 1.0)
        else:
            np.testing.assert_allclose([runs[:, :, 2].min(), runs[:, :, 2].max()], [.127, .130],
                                       atol=.0005, rtol=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", choices=("jr", "ping", "qif", "all"), nargs="?", default="all")
    args = parser.parse_args()
    if args.control in ("jr", "all"):
        check_jr()
    if args.control in ("ping", "all"):
        check_ping()
    if args.control in ("qif", "all"):
        check_qif()
