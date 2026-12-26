"""Illustrative, falsifiable physics checks for Drift. Python 3 + NumPy.
No patient records, fitted assay, or simulated clinical accuracy are used.
All inputs are hypotheses unless noted. Outputs are NOT medical measurements.
"""
from pathlib import Path
import csv, json
import numpy as np

OUT=Path(__file__).resolve().parent
KB=1.380649e-23                       # J/K
GAMMA=2*np.pi*42.577478518e6          # proton, rad/s/T
T=310.0                               # K
ETA=1.2e-3                            # Pa s, illustrative plasma
D_NM=np.array([22.,10.,50.])           # LDL, HDL, larger nuisance class
B=np.array([0,12000,24000,38000,58000.]) # s/mm^2
A=np.array([130.,40.,20.])
Z=np.array([100.,70.,20.])
T1=.71                                # s, serum fatty-acid methyl proxy [Baumstark 2019]
T2=.063                               # s, same proxy. Neither is the C-18 T1/T2 in vivo.
FLOW=20.                              # mm/s, illustrative
GAP=8.                                # mm, centres of selected bands, not coil centres
TE=.050                               # s, hypothetical relaxation interval
DT=.050                               # s, displacement comparison for film, not a gradient time

def diffusivity(nm,viscosity=ETA):
    return KB*T/(3*np.pi*viscosity*nm*1e-9) # m²/s

def kernel(b,diameters=D_NM,viscosity=ETA):
    return np.exp(-np.outer(b,diffusivity(diameters,viscosity)*1e6))

def diagnose(K):
    inv=np.linalg.pinv(K)
    return dict(condition_number=float(np.linalg.cond(K)),
                singular_values=np.linalg.svd(K,compute_uv=False).tolist(),
                sd_gain=np.sqrt(np.diag(inv@inv.T)).tolist())

def pattern(b,ms):
    # Signed effective gradient +1,-1,-1,+1. No ramp, hardware, heating or safety model.
    delta=ms/1000
    amplitude=np.sqrt(b*1.e6*3/(4*GAMMA**2*delta**3))
    g=np.repeat(np.array([1.,-1.,-1.,1.]),1000)*amplitude
    h=delta/1000.
    tt=(np.arange(len(g))+.5)*h
    q=GAMMA*h*(np.cumsum(g)-g/2)
    actual=h*np.sum(q*q)/1e6
    m0=h*np.sum(g)
    m1=h*np.sum(g*tt)
    # phase from residual acceleration a, ideal point trajectory x=a*t^2/2
    kacc=GAMMA*h*np.sum(g*tt**2)*.5
    return dict(b_s_mm2=float(b),lobe_ms=float(ms),duration_ms=float(4*ms),
                peak_T_m=float(amplitude),numeric_b=float(actual),
                M0_Ts_m=float(m0),M1_Ts2_m=float(m1),
                accel_phase_per_m_s2=float(kacc))

def diffusion_only():
    D=diffusivity(D_NM)
    K=kernel(B)
    bstar=np.log(D[1]/D[0])/(D[1]-D[0])/1e6
    ideal=kernel([bstar])[0]
    shift=[20.,10.,50.]
    true=kernel(B,np.array(shift))@A
    approx=np.linalg.lstsq(K,true,rcond=None)[0]
    return dict(diameter_nm=D_NM.tolist(),D_m2_s=D.tolist(),
                rms_um_50ms=(np.sqrt(2*D*DT)*1e6).tolist(),
                advection_um_50ms=FLOW*DT*1e3,contrast_max_b=float(bstar),
                attenuation_at_bstar=ideal.tolist(),
                two_class=diagnose(K[:,:2]),three_class=diagnose(K),
                equal_total_A=A.tolist(),equal_total_B=Z.tolist(),
                equal_visibility_difference_at_38000=float(K[3]@(A-Z)),
                assumed_classes_nm=D_NM.tolist(),shifted_classes_nm=shift,
                unconstrained_fit_after_size_shift=approx.tolist(),
                residual_relative=float(np.linalg.norm(K@approx-true)/np.linalg.norm(true)))

def spectral_bound():
    # Favourable thought experiment. Assume equal response per unit mass in channel
    # one and a second spectral feature with independent, known relative responses.
    # The feature weights are illustrative only. A scalar fitted from the first
    # channel would add no new information. Channel noise is independent and equal.
    K=kernel(B)
    out=[]
    for fraction in [0.,.05,.10,.20,.40,.60,1.0]:
        w=np.array([1.,1.-.6*fraction,1.+.6*fraction])
        # Divide by sqrt(2) for fixed total acquisition effort.
        H=np.vstack((K,K*w))/np.sqrt(2)
        out.append(dict(separation=fraction,weights=w.tolist(),**diagnose(H)))
    return out

def scale():
    vol_mm3=np.pi*(3./2.)**2*4.      # cylinder in a 4 mm read band
    vol_plasma_uL=vol_mm3*(1-.45)
    # 190 mg/dL = 1.90 g/L. Cholesterol equivalents, MW 386.65 g/mol
    moles=1.90/386.65*vol_plasma_uL*1e-6
    return dict(assumed_vessel_diameter_mm=3.,assumed_band_length_mm=4.,
                assumed_hematocrit=.45,blood_uL=float(vol_mm3),
                plasma_uL=float(vol_plasma_uL),sterol_equivalent_nmol=float(moles*1e9),
                transit_s=GAP/FLOW,tag_survival_8mm=float(np.exp(-GAP/FLOW/T1)),
                tag_survival_28mm=float(np.exp(-28/FLOW/T1)),
                echo_survival_50ms=float(np.exp(-TE/T2)),
                relaxation_only_fraction=float(np.exp(-GAP/FLOW/T1-TE/T2)),
                scale_error_assume_45_actual_40=float((1-.40)/(1-.45)-1),
                nominal_readouts=80,readout_budget_s=90/80)

def compensated(b,duration_ms):
    """Ideal moment-compensated comparison. First three time moments vanish.
    Integrate q(t)^2 analytically over each constant segment, independently
    of the midpoint sum used by pattern(). No hardware behavior is modelled.
    """
    duration=duration_ms/1000
    r=(2-np.sqrt(2))/4
    t=duration*np.array([0,r,.5,1-r,1.])
    signs=np.array([1.,-1.,1.,-1.])
    # q(t) / (gamma G) has units of time and is linear between boundaries
    q=np.r_[0.,np.cumsum(signs*np.diff(t))]
    area=np.dot(np.diff(t),q[:-1]**2+q[:-1]*q[1:]+q[1:]**2)/3
    G=np.sqrt(b*1e6/area)/GAMMA
    moments=[float(G*np.dot(signs,np.diff(t**(k+1)))/(k+1)) for k in range(4)]
    # Independent numerical check of b and gradient moments
    tt=(np.arange(200000)+.5)*duration/200000.
    g=np.interp(tt,t,q)
    numeric_b=np.mean((G*GAMMA*g)**2)*duration/1e6
    assert abs(numeric_b-b)<1e-4
    assert np.allclose(moments[:3],0,rtol=0,atol=1e-14)
    return dict(b_s_mm2=b,duration_ms=duration_ms,peak_T_m=float(G),
                signs=signs.astype(int).tolist(),switch_times_ms=(1000*t[1:-1]).tolist(),
                numeric_b=float(numeric_b),moments_SI= moments,
                accel_phase_per_m_s2=GAMMA*moments[2]/2,jerk_phase_per_m_s3=GAMMA*moments[3]/6)

def motion_check():
    """Example of a nuisance signal that changes across matched-b readouts.
    A single acceleration changes phase, a distribution can reduce magnitude.
    The assumed through-ensemble SD is hypothetical, not a human measurement.
    """
    std=.002 # m/s² along one encoding axis
    b=38000
    data=[]
    for t in [8,10]:
        w=pattern(b,t)
        phi=w['accel_phase_per_m_s2']*std
        loss=float(np.exp(-.5*phi**2))
        q=compensated(b,4*t)
        data.append(dict(b_s_mm2=b,encoding_ms=4*t,acceleration_sd_m_s2=std,
                         first_order_coherence=loss,
                         sample_A_signal_if_dispersed=float((kernel([b])@A)[0])*loss,
                         second_order_waveform=q))
    return dict(pairs=data,upper_b=compensated(58000,40),
                field_offsets_Hz={str(t):float(t*.14*GAMMA/(2*np.pi*1e6)) for t in [1.5,3,7,14.1]})

def noise_budget():
    """Conditional illustration for sample A, based on the older NCEP goals.
    Per-weight noise after averaging, scaled to the same units as S(0)=190.
    These figures are neither therapeutic targets nor achieved performance.
    """
    gain=np.array(diagnose(kernel(B))['sd_gain'][:2])
    limits=np.array([.04*A[0],1.7])
    sigma=limits/gain
    separation=(kernel(B)@(A-Z))[3]
    return dict(assumed_target_sd=limits.tolist(),max_row_sd=sigma.tolist(),
                baseline_over_row_sd=(sum(A)/sigma).tolist(),
                pair_separation_fraction=float(separation/sum(A)),
                historical_hdl_total_error_at_40_mg_dl=.05*40+1.96*1.7)


def main():
    K=kernel(B);d=diffusion_only();s=scale()
    pulses=[pattern(b,t) for b in B for t in [8,10]]
    assert sum(A)==sum(Z)==190
    assert all(abs(q['M0_Ts_m'])<1e-10 and abs(q['M1_Ts2_m'])<1e-10 for q in pulses)
    assert all(abs(q['b_s_mm2']-q['numeric_b'])<.02 for q in pulses)
    assert np.allclose(np.linalg.pinv(K)@K,np.eye(3))
    assert round(d['rms_um_50ms'][0],1)==1.3 and d['advection_um_50ms']==1000
    result={'limits':'Optimistic single-compartment bounds only. No measured signals, accuracy, field safety or inference model.',
            'inputs':{'T_K':T,'eta_Pa_s':ETA,'order':['LDL','HDL','larger nuisance'],'b_s_mm2':B.tolist(),
                      'velocity_mm_s':FLOW,'tag_gap_mm':GAP,'proxy_T1_s':T1,'proxy_T2_s':T2},
            'diffusion_only':d,'scale':s,'waveforms':pulses,'motion_stress':motion_check(),
            'noise_budget':noise_budget(),'synthetic_spectral_sensitivity':spectral_bound()}
    (OUT/'bounds.json').write_text(json.dumps(result,indent=2)+'\n')
    with (OUT/'contrast.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('b_s_per_mm2','ldl_attenuation','hdl_attenuation','other_attenuation','A_signal','B_signal','difference'))
        for b,row in zip(B,K):
            writer.writerow([int(b)]+[round(float(u),8) for u in [*row,row@A,row@Z,row@(A-Z)]])
    print(json.dumps([d,s,pulses[6],pulses[7]],indent=2))

if __name__=='__main__':main()
