#Nelson-Siegel and Svensson spot curves, notation as in the course slides.
#m is maturity in years, tau the decay parameter, yields in percent.
import numpy as np


def slope_loading(m, tau):
    #L1(m; tau) = (1 - e^(-m/tau)) / (m/tau), goes from 1 at m = 0 to 0 at long maturities
    x = m / tau
    return (1 - np.exp(-x)) / x


def curvature_loading(m, tau):
    #Zero at both ends, so it produces a hump (or a dip) in the middle
    return slope_loading(m, tau) - np.exp(-m / tau)


def nelson_siegel(m, b0, b1, b2, tau1):
    return b0 + b1 * slope_loading(m, tau1) + b2 * curvature_loading(m, tau1)


def svensson(m, b0, b1, b2, b3, tau1, tau2):
    #Nelson-Siegel plus a second hump with its own decay tau2
    return nelson_siegel(m, b0, b1, b2, tau1) + b3 * curvature_loading(m, tau2)
