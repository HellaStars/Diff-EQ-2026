#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 27 13:23:46 2026

@author: HellaStars
@email: lwalorsc@msudenver,edu
"""

import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import scipy.integrate as scip
import PlotterSav as CT

#Making a directory for the files
# Clear previous figures and ensure directory exists
if os.path.exists('Plots'): #actually removing the plots so I don't have a billion plots :)
    shutil.rmtree('Plots')
os.makedirs('Plots') #dir

#==============================================================================
#Equatuions
#===============================================================================
#Baseline (SIMIODE)
#y is current state, t is seconds, a for transmission, and r for recovery
def sir(y,t,a,r):
    S,I,R = y
    dS = -a *S *I
    dI = a * S * I - (r * I)
    dR = r*I
    return[dS,dI,dR]
#SIRS model (adds reinfected rate)
def sirs(y,t,a,r,b):
    S,I,R = y
    dS= -a* S* I + (b * R)
    dI= a* S * I - (r* I)
    dR = r * I - (b * R)
    return[dS,dI,dR]
#SIRSD model (adds death)
def sirsd(y,t,a,r,b,c):
    S,I,R,D = y
    dS= -a* S* I + (b * R)
    dI= a* S * I - (r* I)-(c*I)
    dR = r * I - (b * R)
    dD= c * I
    return[dS,dI,dR,dD]
#==============================================================================
#SIMIODE data
#==============================================================================

S0_sim = 0.99
I0_sim = 0.01
R0_sim = 0.0
y0_sim = [S0_sim, I0_sim, R0_sim] #Has to be set up this way for odeint

r_sim = 0.2
t_sim = np.linspace(0, 30, 300)

# List of 'a' values to test:
# 0.15 -> decreasing a (R0 < 1, disease declines)
# 0.5  -> decreasing a (slower spread, lower peak)
# 1.0  -> PDF baseline (Figure 3)
# 2.0  -> increasing a (faster spread, higher peak)
a_values = [0.15, 0.5, 1.0, 2.0]

#==============================================================================
# Ebola Data (2014-2016 West Africa - SIRSD)
#==============================================================================

# Initial conditions (normalized population fractions)
S0_ebola = 0.9999
I0_ebola = 0.0001
R0_ebola = 0.0
D0_ebola = 0.0
y0_ebola = [S0_ebola, I0_ebola, R0_ebola, D0_ebola]

# Parameters (per day)
# Average infectious period ~10 days -> total exit rate (r + c) = 0.1
# ~50% case fatality rate -> split evenly between recovery (r) and death (c)
r_ebola = 0.05     # recovery rate
c_ebola = 0.05     # death rate
a_ebola = 0.18     # transmission rate (gives R0 = a / (r + c) = 1.8)
b_ebola = 0.0      # re-infection rate (survivors retain long-term immunity)

# Time span: 365 days (1 year)
t_ebola = np.linspace(0, 365, 1000)

#==============================================================================
# PERSONA! 3 apathy syndrom
#To sum it up, at the start of Persona 3 there is a sickness befalling the
#Japanese populous, 
#==============================================================================
#SIRSD model (adds permenent lost in Tartarus)
def sirsd_p3(y, t, a, r, b, c, n):
    S, I, R, D = y
    if t < 240:
        n_eff, r_eff, c_eff, b_eff = n, 0.0, c, 0.0       # Apr - Nov: baseline Dark Hour
    elif t < 300:
        n_eff, r_eff, c_eff, b_eff = n * 4, 0.0, c, 0.0   # Dec - Jan: Nyx approaching surge
    else:
        n_eff, r_eff, c_eff, b_eff = 0.0, 0.5, 0.0, 0.0   # Post-Jan 31: Nyx sealed, Lost recover
    
    dSdt = -a * S * I + b_eff * R - n_eff * S
    dIdt = a * S * I - r_eff * I - c_eff * I + n_eff * S
    dRdt = r_eff * I - b_eff * R
    dDdt = c_eff * I
    return [dSdt, dIdt, dRdt, dDdt]

#==============================================================================
# Persona 3 Data (Lore-Accurate - Nyx-Driven)
#==============================================================================
S0_p3 = 1.0  # Nyx is not an illness; it's an external affliction
I0_p3 = 0.0
R0_p3 = 0.0
D0_p3 = 0.0
y0_p3 = [S0_p3, I0_p3, R0_p3, D0_p3]

# Parameters (per day)
a_p3 = 0.0      # no person-to-person transmission
r_p3 = 0.0      # recovery rate (handled piecewise after day 300)
b_p3 = 0.0      # return to S rate (handled piecewise after day 300)
c_p3 = 0.002    # slow permanent coma rate (most afflicted remain "the Lost")
n_p3 = 0.0004   # baseline spontaneous Nyx/Shadow affliction rate

# Time span: 365 days (shows full year + post-Jan 31 recovery)
t_p3 = np.linspace(0, 365, 1000)

#==============================================================================
# Persona 3 Data (Doctors' Prediction 1: Initial 1-Year Forecast)
#==============================================================================
S0_doc = 0.99
I0_doc = 0.01   # 1% already showing symptoms at day 0
R0_doc = 0.0
D0_doc = 0.0
y0_doc = [S0_doc, I0_doc, R0_doc, D0_doc]

a_doc = 0.02    # low assumed transmission rate
r_doc = 0.0     # no known cure
b_doc = 0.0
c_doc = 0.002   # observed fatality rate

t_doc = np.linspace(0, 365, 1000)


#==============================================================================
# SIMIODE Data Processing
# sol = odeint(function_name, y0, t, args=(param1, param2, ...))
#==============================================================================
sol_sira = {}
for a in a_values:
    sol_sira[a] = scip.odeint(sir, y0_sim, t_sim, args=(a, r_sim))

sol_sir = scip.odeint(sir, y0_sim, t_sim, args=(1.0, r_sim))
sol_ebola = scip.odeint(sirsd, y0_ebola, t_ebola, args=(a_ebola, r_ebola, b_ebola, c_ebola))
sol_p3 = scip.odeint(sirsd_p3, y0_p3, t_p3, args=(a_p3, r_p3, b_p3, c_p3, n_p3))
sol_doc = scip.odeint(sirsd, y0_doc, t_doc, args=(a_doc, r_doc, b_doc, c_doc))

S_sir, I_sir, R_sir = sol_sir.T
S_ebola, I_ebola, R_ebola, D_ebola = sol_ebola.T
S_p3, I_p3, R_p3, D_p3 = sol_p3.T
S_doc, I_doc, R_doc, D_doc = sol_doc.T

#==============================================================================
# Persona 3 Data (Doctors' Prediction 2: Post-Surge Forecast from Day 300)
#==============================================================================
idx_200 = np.argmin(np.abs(t_p3 - 200))
y0_doc2 = sol_p3[idx_200]

a_doc2 = 0.05   # panicked, higher transmission rate fitted to the surge
r_doc2 = 0.0    # still no known cure
b_doc2 = 0.0
c_doc2 = 0.002

t_doc2 = np.linspace(200, 565, 1000)  # 1-year forecast starting at day 200

sol_doc2 = scip.odeint(sirsd, y0_doc2, t_doc2, args=(a_doc2, r_doc2, b_doc2, c_doc2))
S_doc2, I_doc2, R_doc2, D_doc2 = sol_doc2.T

#==============================================================================
# Plots
#==============================================================================
# 1. SIMIODE Baseline SIR
p1 = CT.Plotter(
    t_sim,
    {'Susceptible (S)': S_sir, 'Infected (I)': I_sir, 'Recovered (R)': R_sir},
    title='SIMIODE Baseline SIR (a = 1.0, r = 0.2)',
    xlabel='Time (days)',
    ylabel='Population Fraction'
)
p1.save('Plots/simiode_baseline.png')

# 2. SIMIODE Varying 'a' (Infected curves)
sira_curves = {f'a = {a}': sol_sira[a].T[1] for a in a_values}
p2 = CT.Plotter(
    t_sim,
    sira_curves,
    title='SIMIODE SIR: Effect of Varying Transmission Rate (a)',
    xlabel='Time (days)',
    ylabel='Infected Population Fraction (I)'
)
p2.save('Plots/simiode_varying_a.png')

# 3. Ebola (2014-2016 West Africa - SIRSD)
p3 = CT.Plotter(
    t_ebola,
    {'Susceptible (S)': S_ebola, 'Infected (I)': I_ebola, 'Recovered (R)': R_ebola, 'Deceased (D)': D_ebola},
    title='Ebola Outbreak (2014-2016) - SIRSD Model',
    xlabel='Time (days)',
    ylabel='Population Fraction'
)
p3.save('Plots/ebola_sirsd.png')

# 4. Persona 3: Lore-Accurate Apathy Syndrome (SIRSD + Nyx)
p4 = CT.Plotter(
    t_p3,
    {'Susceptible (S)': S_p3, 'Apathy Syndrome / The Lost (I)': I_p3, 'Recovered (R)': R_p3, 'Deaths from Shadows (D)': D_p3},
    title='Apathy Syndrome (Lore-Accurate: Nyx Driven)',
    xlabel='Time (days)',
    ylabel='Population Fraction'
)
p4.save('Plots/p3_lore_accurate.png')

# 5. Persona 3: Doctors' Prediction 1 (Initial 1-Year Forecast)
p5 = CT.Plotter(
    t_doc,
    {'Susceptible (S)': S_doc, 'Apathy Syndrome (I)': I_doc, 'Recovered (R)': R_doc, 'Deceased / Fatalities (D)': D_doc},
    title="Doctors' Prediction 1: Initial 1-Year Forecast",
    xlabel='Time (days)',
    ylabel='Population Fraction'
)
p5.save('Plots/p3_doc_pred1.png')

# 6. Persona 3: Doctors' Prediction 2 (Post-Surge 1-Year Forecast from Day 300)
p6 = CT.Plotter(
    t_doc2,
    {'Susceptible (S)': S_doc2, 'Apathy Syndrome (I)': I_doc2, 'Recovered (R)': R_doc2, 'Deceased / Fatalities (D)': D_doc2},
    title="Doctors' Prediction 2: Post-Surge 1-Year Forecast (From Day 200)",
    xlabel='Time (days)',
    ylabel='Population Fraction'
)
p6.save('Plots/p3_doc_pred2.png')

p6.show()

peak_idx = np.argmax(I_ebola)
print(f"Peak I: {I_ebola[peak_idx]:.4f} on day {t_ebola[peak_idx]:.1f}")
print(f"Final S: {S_ebola[-1]:.4f}, R: {R_ebola[-1]:.4f}, D: {D_ebola[-1]:.4f}")