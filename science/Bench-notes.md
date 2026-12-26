# Drift | When should the scanner refuse a reading?

**Status** — This is a proposed instrument and a numerical feasibility study. No signal has been measured with the proposed arrangement. There is no measured accuracy, safety profile, scan time, detection limit or proof of miniaturization. All example readings are fictional. No part of this project should guide care.

The useful test is whether the signal can distinguish two *different distributions of the same total cholesterol*. Population correlations can predict plausible values even when an instrument has no class-specific information. The first experiment deliberately removes that shortcut.

## What would be measured

LDL-C and HDL-C are the concentrations of cholesterol carried by the two lipoprotein classes, usually given in mg/dL or mmol/L of serum or plasma. Both carry cholesterol and cholesteryl esters. A class can have many small particles or fewer cholesterol-rich particles. Estimating diameter alone does not determine how much cholesterol is present.

The proposed design combines three kinds of evidence.

1. **Where the signal came from.** Identify a short, straight segment of a superficial vein using the water signal. A local transmitter would label an upstream band of spins magnetically, including lipid spins. A downstream receiver would compare an otherwise matched control acquisition with a tagged one. The difference could suppress stationary skin, fat and muscle. Water would be a timing and motion reference. A water tag alone cannot transfer chemical specificity to the lipids.
2. **How the particles moved.** Apply diffusion weighting on two axes transverse to the vein. Vary the time profile while holding diffusion weighting and echo time fixed. Ideal, freely diffusing spheres give the same attenuation either way. A disagreement could flag a reading corrupted by nonuniform motion, exchange, restrictions or instrument error.
3. **What the particles carry.** Collect a local proton spectrum at each weighting. Fit the cholesterol C-18 methyl region, additional fatty-acid features and choline features together with the motion data. Calibrate free and esterified cholesterol against the reference measurand. A generic lipid peak could mostly measure triglycerides. Each additional feature has to demonstrate that it reduces uncertainty about the split.

The research idea is to combine a local moving-blood difference spectrum with a controlled change in acceleration sensitivity and an explicit test of whether different LDL-C and HDL-C splits still fit. The ingredients have research precedents. The combination is a design hypothesis. Its novelty as a patent claim has not been investigated.

## A forward model for the bench

A simplified expression for the difference between the matched control and tagged proton spectra is

```
Y(k, ν) = C(k) Vp Σj cj ∫ pj(d) Rj(ν,d,T) exp[−bk D(d)] M(k,d) dd
          + Bleak(k, ν) + ε(k, ν)
```

Here k indexes timing, axis and diffusion weighting. The symbols have the following roles.

- Vp is plasma volume inside the sensitive region. C includes the tag contrast, coil response, transit distribution and relaxation. Components with different relaxation require class-specific terms inside the sum.
- cj is cholesterol-equivalent concentration and pj is a *cholesterol-mass-weighted* diameter distribution normalized within class j. R is a spectral response per unit cholesterol. It can depend on composition, visibility, temperature, relaxation and instrument settings. The integral is a schematic initial model. Triglycerides and other independently varying cargo need separate response terms.
- M is the generally complex response to bulk motion, gradients and within-voxel dispersion. Bleak includes residual static tissue, water and signals from moving cells. The tag also labels red cells. Subtraction cannot erase their moving membranes.
- ε includes thermal noise and correlated errors. Fit the complex signal with an empirically measured covariance. Magnitude data can have a positive noise floor at high diffusion weighting.

A sealed external standard can monitor gain and drift. It cannot determine local plasma volume, coil loading or tagging efficiency. An independent estimate of the active vessel geometry and plasma fraction is essential. A 3 mm cylindrical vein over a 4 mm read band gives 28.27 µL of whole blood. At 45% hematocrit the volume of plasma is about 15.55 µL. At 190 mg/dL that is about 76.4 nmol of cholesterol equivalents before any signal losses. Assuming 45% when the true hematocrit is 40% overstates concentration by 9.1% through this mechanism alone. Hold back absolute numbers until a noninvasive volume correction has been validated across the intended range.

The mesh reserves space for coils whose centers are 28 mm apart. The selected magnetic bands are intended to be 8 mm apart, so the field of each coil must cover an off-center band with acceptable sensitivity and isolation. Map that overlap first. Travel over 8 mm at 20 mm/s takes 0.4 s. A 4 mm band passes the receiver in 0.2 s. Partial arrival, depth changes and dispersion reduce the effective volume. Measure transit and tag efficiency independently of the lipid estimates.

## Can motion imitate the split?

All numbers here come from the included [model](model.py). Run it with Python 3 and NumPy to regenerate [the numerical output](bounds.json) and [the five-weight comparison](contrast.csv). The program checks the moments, independently checks integrated diffusion weighting and verifies recovery when the data exactly obey the assumed model.

The film's 50 ms example concerns displacement. It does not imply a 50 ms ideal diffusion separation or a complete pulse sequence. For absolute temperature T, viscosity η and diameter d, use the Stokes–Einstein approximation D = kT/(3πηd). One-dimensional root mean square displacement is √(2DΔt). This ignores crowding, particle shape, viscosity changes, restricted motion and red-cell collisions.

At 310 K and 1.2 mPa·s the assumed LDL and HDL diameters of 22 and 10 nm give diffusivities of 1.72 and 3.78 × 10⁻¹¹ m²/s. Over 50 ms the spreads are 1.31 and 1.95 µm. At 20 mm/s the average fluid travels 1,000 µm. These displacements have different directions and statistical meanings. A gradient with zero first moment can cancel constant velocity.

For an ideal signed effective gradient g(t), including the sign change at any refocusing pulse, let q(t) = γ∫g(t)dt and b = ∫q(t)²dt. The simplest four equal segments with signs +, −, −, + make the zeroth and first moments vanish. Each segment lasts δ. The ideal b in SI units is (4/3)γ²G²δ³. These are mathematical waveforms with instantaneous changes. A real pulse sequence would need finite ramps, RF pulses, selection, refocusing, spoiling, acquisition and full engineering and safety review.

Two nominal 190 mg/dL samples have LDL-C, HDL-C and all other cholesterol equal to (130, 40, 20) and (100, 70, 20). The other class has assumed diameter 50 nm. With equal signal per unit mass in all classes, the ideal b = 38,000 s/mm² signals are 92.11 and 83.63. Their difference is 8.48 on a 190-unit baseline, or 4.46%. Both values exclude relaxation.

| At b = 38,000 s/mm² | 32 ms encoding | 40 ms encoding |
|---|---:|---:|
| First-moment-nulled peak gradient | 0.882 T/m | 0.631 T/m |
| Phase per m/s² of constant acceleration | 241.6 rad | 337.6 rad |
| Remaining coherence in the stress test | 89.0% | 79.6% |
| Sample A signal with dispersed accelerations | 81.97 | 73.33 |
| Second-moment-nulled alternative, peak gradient | 1.266 T/m | 0.906 T/m |

A single constant acceleration shifts phase. A distribution of accelerations can also reduce magnitude. For the stress test, assume a zero-mean Gaussian dispersion of 0.002 m/s² along the encoding axis, constant for each spin during each encoding. This is a sensitivity example, with no claim about typical human values. If the acceleration phase coefficient is k, the attenuation is exp[−(kσ)²/2]. **The two timings for the same sample differ by 8.63 signal units, slightly more than the ideal difference between samples A and B.**

A useful alternative is to compare two encodings of the *same length*, echo time and b, one of which also cancels constant acceleration. For an ideal four-segment waveform with signs +, −, +, −, switches at fractions (2−√2)/4, 1/2 and (2+√2)/4 of the duration cancel the first three moments, starting at order zero. At 40 ms the price is a roughly 44% higher ideal peak gradient. The maximum modelled b of 58,000 s/mm² at 40 ms would need 1.119 T/m with this alternative. Test this as a replacement for one timing pair on the bench. Simply adding more readouts would breach the proposed time budget.

Agreement still cannot exclude a nuisance common to both encodings. This includes random motion with a diffusion-like spectrum. The same-sample test therefore checks one failure mode. It cannot certify a patient result.

## How much precision would be needed?

For the five illustrative weights and three fixed sizes the model matrix is Kij = exp(−bi Dj). For equal independent row noise with standard deviation σ, least-squares covariance is σ²(KᵀK)⁻¹. The standard deviation gains for LDL and HDL are 22.32 and 10.91. To meet historical example imprecision values of 5.2 mg/dL for LDL-C at 130 and 1.7 mg/dL for HDL-C at 40, the tighter requirement on σ is 0.156 signal units after averaging. Relative to the ideal 190-unit baseline, that implies a ratio of about 1,220 to one. This is a conditional requirement for a particular estimator. No such signal-to-noise ratio has been achieved here.

The second-channel calculation in `bounds.json` is a deliberately favorable sensitivity test. A duplicate spectrum adds no independent contrast at fixed effort. Even a second channel with known, invented class weights of 1, 0.76 and 1.24 only improves the matrix condition number from 75.0 to 54.3 in this example. Measure actual responses and their variability before selecting an estimator.

In the noiseless mismatch example the true LDL diameter changes from 22 to 20 nm. Keeping the fitting model fixed yields LDL-C 134.17, HDL-C 46.43 and other cholesterol 9.41 mg/dL instead of 130, 40 and 20. The relative residual norm is only 0.018%. The HDL-C error of 6.43 mg/dL exceeds even the historical single-result comparison band of 5.33 mg/dL at 40. A small fitting residual must never be the only release criterion.

The historical NCEP limits tabulated by [Miller et al.](https://doi.org/10.1373/clinchem.2009.142810) are useful context. They describe at least 95% of LDL-C results within 12%, and HDL-C within 13% at or above 42 mg/dL. At lower HDL-C the absolute band is 0.05 × concentration + 1.96 × 1.7 mg/dL. Assess bias and precision separately. These older benchmarks do not establish parity with a specific current laboratory method.

## Field strength, speed and signal

The shell is a form study. Start with a research magnet and an interchangeable local coil fixture. Test spectra with the intended small volume in static conditions, then in controlled flow under a tissue-mimicking load. Compare field strengths before selecting a magnet. For illustration, two features at 0.70 and 0.84 ppm are only 17.9 Hz apart at 3 T and 41.7 Hz apart at 7 T. Measure linewidth, line shape, field uniformity, frequency drift and sensitivity in the actual fixture. High-field serum linewidths cannot simply be reused at a different field.

[Liposcale](https://doi.org/10.1194/jlr.D050120) used removed plasma at 14.1 T. [Baumstark et al.](https://doi.org/10.1194/jlr.M092643) reported different cholesterol C-18 visibility for isolated LDL, HDL2 and HDL3 at 313 K, approximately 39%, 62% and 90%. The 0.71 s and 63 ms relaxation proxies in the model apply to the serum fatty-acid methyl region at 310 K. They do not establish C-18 relaxation in flowing whole blood. The model gives 26% retention from transit and echo decay alone, relative to the initial tagged contrast. Additional effects might leave no usable signal.

Five weights × two axes × two timing profiles × two repeats × two label states gives 80 acquisitions. A 90-second acquisition window permits 1.125 seconds each. The 15-second survey and 15-second qualification windows are targets. Field setup, immobilization, failed surveys, relaxation recovery and retries could make the workflow considerably longer. Measure end-to-end time from positioning to release of a report and publish the distribution.

## A decision that can fail

1. **Bench.** Use blinded, independently reference-characterized material. Test the same-total pair, graded intermediate splits and samples with different totals. Cross the splits with variation in particle size and composition, triglycerides, hematocrit, temperature, flow, depth and overlying lipid signal. Hold out whole material lots and operators. Include stationary, reversed-label, empty-vessel and off-vessel controls. If the split is lost, changes sign or follows a nuisance factor, stop the clinical claim. A longer acquisition can identify a sensitivity bottleneck but cannot satisfy the two-minute requirement.
2. **Lock the release rule.** Fit flexible, nonnegative class distributions constrained by independent calibration. Vary transit, depth, viscosity, line shape, visibility and competing particle fractions over measured bounds. Profile the range of LDL-C and HDL-C compatible with the noise and model uncertainty. Reject if either range exceeds the prespecified error budget, if paired encodings disagree beyond validated limits, or if the sample is outside calibration. Record the reason. Do not impute from age, previous results or population averages.
3. **Before any volunteer.** Establish field containment, exclusion distances, implant screening, RF exposure and heating, nerve stimulation, acoustic exposure, electrical and mechanical safety, immediate limb release, ethics and regulatory clearance. Keep phones outside the controlled field. The files are unsuitable for human use.
4. **Prospective comparison.** Predefine the intended population, reference measurands, treatment of IDL and Lp(a), concentration strata, routine lab comparator and reference laboratory. Use same-visit paired specimens and randomized replicate measurements with repositioning. Keep the reference lab, instrument operators and analysts blinded. Freeze hardware, software and all confidence thresholds before validation. No personal blood draw may be required for calibration in intended use.
5. **Test the actual claim.** Compare both methods with traceable reference procedures. For each analyte require that simultaneous one-sided 95% upper confidence bounds for device minus routine-lab mean absolute error, 95th-percentile absolute error and within-person repeatability SD are all at or below zero. A zero margin is demanding. A study can easily be inconclusive. Power it using independent pilot variance and tail data. Account for correlated visits, site and reference-method uncertainty. Report signed bias and limits of agreement by concentration, triglycerides, medication, vessel depth, physiology and site. Correlation alone cannot demonstrate agreement.
6. **Count failures and trends.** Prespecify minimum first-attempt yield and a maximum time limit before enrollment. Report a joint endpoint for an on-time reading with both results in range against reference, with every failed attempt counted. Also report conditional accuracy, retries, uncertainty coverage and repeat-visit change errors. Compare the rate of false changes against repeat lab testing. Abstention must never create the appearance of accuracy by excluding hard cases.
7. **Phone and ApoB.** A future validated system would bind the result, units, time, quality, uncertainty, device identity and algorithm version to one record. Use authenticated pairing, encrypted local storage and explicit review before export. The demo uses fixed examples only. An ApoB result would need an independently validated particle or protein measurement against a standardized assay, including discordant samples with different particle counts at similar cholesterol mass. Withhold ApoB until that succeeds.

The illustrated brief includes the evidence list and a shorter version of the proposed experiment.
