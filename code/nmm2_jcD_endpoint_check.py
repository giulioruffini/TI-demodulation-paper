"""Variational equations for the PING endpoint in Fig. S10."""
import nmm2_jcA as J
import ping_fast_carrier_check as P


def jac(y, C):
    return P.ping_jacobian(y, C)


def step_pair(y, d, t, dt, eta, C, Amp, Om, wc):
    """RK4 on the state and on a tangent vector d (linearized about the stage states)."""
    a = (eta, C, Amp, Om, wc)
    k1 = J.rhs(y, t, *a);            l1 = jac(y, C) @ d
    y2 = y + .5 * dt * k1;           k2 = J.rhs(y2, t + .5 * dt, *a); l2 = jac(y2, C) @ (d + .5 * dt * l1)
    y3 = y + .5 * dt * k2;           k3 = J.rhs(y3, t + .5 * dt, *a); l3 = jac(y3, C) @ (d + .5 * dt * l2)
    y4 = y + dt * k3;                k4 = J.rhs(y4, t + dt, *a);      l4 = jac(y4, C) @ (d + dt * l3)
    return y + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4), d + (dt / 6) * (l1 + 2 * l2 + 2 * l3 + l4)
