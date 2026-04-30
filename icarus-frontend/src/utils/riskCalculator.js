/**
 * Space Radiation Health Risk Calculator
 * 
 * Implements simplified NASA Space Cancer Risk (NSCR) methodology
 * based on published peer-reviewed literature:
 * 
 * [1] Cucinotta et al. (2013) "How Safe Is Safe Enough? Radiation Risk 
 *     for a Human Mission to Mars" PLoS ONE 8(10): e74988
 * [2] ICRP Publication 103 (2007) — Tissue weighting factors, Table 1
 * [3] ICRP Publication 60 (1991) — Quality factor Q(LET), Annex B
 * [4] BEIR VII (2006) — Baseline lifetime cancer risk, US population
 * [5] Cucinotta & Durante (2006) Cancer risk from galactic cosmic rays,
 *     Lancet Oncology 7(5): 431-435
 * 
 * SCIENCE_REVIEW: This is a simplified implementation of the NSCR framework.
 * The full NASA NSCR model includes: Monte Carlo uncertainty propagation,
 * age-at-exposure and age-at-risk dependencies, sex-specific baseline rates,
 * and organ-specific particle transport calculations. Those require the full
 * NASA NSCR software (export-controlled). This implementation uses published
 * equations and nominal parameters for research demonstration purposes.
 * Uncertainty range of 2-4x reflects GCR track structure model uncertainties
 * as cited in Cucinotta et al. (2013), Table 2.
 */

// ── ICRP 103 Table 1: Tissue weighting factors ──────────────────────────────
// Source: ICRP Publication 103 (2007), Table 1, p.53
const TISSUE_WEIGHTS = {
  lung:        0.12,
  stomach:     0.12,
  colon:       0.12,
  bonemarrow:  0.12,
  breast:      0.12,
  bladder:     0.04,
  liver:       0.04,
  thyroid:     0.04,
  esophagus:   0.04,
  remainder:   0.12,
}

// ── ICRP 60 Annex B: Quality Factor Q as function of LET ────────────────────
// Source: ICRP Publication 60 (1991), Annex B, equation B.3
// LET in keV/μm, returns dimensionless quality factor
export function qualityFactor(let_kev_um) {
  if (let_kev_um < 10) {
    return 1.0
  } else if (let_kev_um <= 100) {
    return 0.32 * let_kev_um - 2.2
  } else {
    return 300 / Math.sqrt(let_kev_um)
  }
}

// ── Effective Dose (Sieverts) ────────────────────────────────────────────────
// H = D × Q(LET)
// Source: ICRP 103 equation (A.1)
export function effectiveDose(dose_gy, let_kev_um) {
  const Q = qualityFactor(let_kev_um)
  return dose_gy * Q  // Sv
}

// ── Excess Lifetime Cancer Risk (ELCR) ──────────────────────────────────────
// ELCR = H × r_nom
// r_nom = 0.055 per Sv (ICRP 103 nominal risk coefficient, whole population)
// Source: ICRP Publication 103 (2007), Table A.4.2, p.171
// Uncertainty: 2-4x range per Cucinotta et al. (2013) Table 2
export function excessLifetimeCancerRisk(dose_gy, let_kev_um) {
  const H = effectiveDose(dose_gy, let_kev_um)
  const r_nominal = 0.055  // per Sv, ICRP 103 whole-population nominal
  const elcr_central = H * r_nominal
 
  return {
    central: elcr_central,
    low: elcr_central / 2,      // 2x lower bound (Cucinotta 2013)
    high: elcr_central * 4,     // 4x upper bound (GCR track uncertainty)
    percent_central: Math.min(elcr_central * 100, 99.9).toFixed(2),
    percent_low: Math.min(elcr_central / 2 * 100, 99.9).toFixed(2),
    percent_high: Math.min(elcr_central * 4 * 100, 99.9).toFixed(2),
  }
}

// ── Cataract Risk ────────────────────────────────────────────────────────────
// Threshold: 0.5 Gy (deterministic effect)
// Source: ICRP Publication 118 (2012) — eye lens threshold revised to 0.5 Gy
// NASA observed elevated cataract rates in astronauts above this threshold
export function cataractRisk(dose_gy) {
  if (dose_gy < 0.5) {
    return { level: 'low', label: 'Below threshold', detail: 'Dose below 0.5 Gy cataract threshold (ICRP 118)' }
  } else if (dose_gy < 1.0) {
    return { level: 'elevated', label: 'Elevated', detail: 'Above 0.5 Gy threshold — lens opacity possible within 3–5 years' }
  } else {
    return { level: 'high', label: 'High concern', detail: 'Significantly above threshold — lens opacity likely' }
  }
}

// ── CNS / Cognitive Effects ──────────────────────────────────────────────────
// Source: Cucinotta et al. (2014) "Predictions of space radiation fatality 
// risk for exploration missions" Life Sciences in Space Research 3: 41-48
// NASA has observed cognitive performance impacts above ~1 Gy cumulative GCR
export function cnsRisk(dose_gy, let_kev_um) {
  const H = effectiveDose(dose_gy, let_kev_um)
  if (H < 0.5) {
    return { level: 'low', label: 'Low', detail: 'Below range of observed CNS effects in rodent GCR models' }
  } else if (H < 1.0) {
    return { level: 'elevated', label: 'Elevated', detail: 'Animal studies show cognitive and memory effects at this effective dose' }
  } else {
    return { level: 'high', label: 'High concern', detail: 'Effective dose range associated with significant CNS effects in GCR studies' }
  }
}

// ── Acute Radiation Syndrome (ARS) ──────────────────────────────────────────
// ARS requires high acute dose (>1 Gy in hours)
// Chronic GCR exposure never reaches this threshold
// Source: NCRP Report 156 (2010)
export function arsRisk(dose_gy, duration_days) {
  const acute_rate = dose_gy / duration_days  // Gy/day
  if (acute_rate < 0.01) {
    return { 
      level: 'low', 
      label: 'Below threshold', 
      detail: `Dose rate ${(acute_rate * 1000).toFixed(2)} mGy/day — ARS requires >1 Gy acute exposure` 
    }
  } else {
    return { 
      level: 'elevated', 
      label: 'Monitor', 
      detail: 'Elevated dose rate — ensure no acute exposure events (solar particle events)' 
    }
  }
}

// ── Cardiovascular Risk ──────────────────────────────────────────────────────
// Source: Delp et al. (2016) "Apollo Lunar Astronauts Show Higher 
// Cardiovascular Disease Mortality" Scientific Reports 6: 29901
// Elevated CVD risk observed in astronauts with deep space exposure
export function cardiovascularRisk(dose_gy) {
  if (dose_gy < 0.1) {
    return { level: 'low', label: 'Low', detail: 'Below range associated with cardiovascular effects' }
  } else if (dose_gy < 0.5) {
    return { level: 'elevated', label: 'Elevated', detail: 'Consistent with CVD elevation observed in Apollo astronaut cohort (Delp et al. 2016)' }
  } else {
    return { level: 'high', label: 'High concern', detail: 'Dose range associated with significant cardiovascular disease risk elevation' }
  }
}

// ── Master risk computation ──────────────────────────────────────────────────
export function computeFullRiskProfile(dose_gy, let_kev_um, duration_days) {
  return {
    effectiveDose_sv: effectiveDose(dose_gy, let_kev_um).toFixed(3),
    qualityFactor: qualityFactor(let_kev_um).toFixed(2),
    cancerRisk: excessLifetimeCancerRisk(dose_gy, let_kev_um),
    cataract: cataractRisk(dose_gy),
    cns: cnsRisk(dose_gy, let_kev_um),
    ars: arsRisk(dose_gy, duration_days),
    cardiovascular: cardiovascularRisk(dose_gy),
  }
}
