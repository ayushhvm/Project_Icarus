import { useState, useMemo, useEffect } from 'react';
import { motion } from 'framer-motion';
import SectionHeader from '../components/SectionHeader';
import MetricCard from '../components/MetricCard';
import DisclaimerBanner from '../components/DisclaimerBanner';
import { useStaticData } from '../hooks/useStaticData';
import { ShieldAlert, Globe, Rocket, AlertTriangle } from 'lucide-react';
import LoadingState from '../components/LoadingState';
import { computeFullRiskProfile } from '../utils/riskCalculator';
import RiskGauge from '../components/ui/RiskGauge';

/* SCIENCE_REVIEW
 * Health outcome models implemented here:
 * 1. Excess Lifetime Cancer Risk (ELCR): Linear No-Threshold (LNT) approximation derived from ICRP Pub 103 (5% per Sv) modulated by a simplified NASA NSCR-inspired radiation weighting factor (Q) based on LET:
 *    - Q=1 for sparsely ionizing (LET < 5 keV/um)
 *    - Q=2 for mixed intermediate (5-20 keV/um)
 *    - Q=5 for HZE-dominated (LET > 20 keV/um)
 * 2. Cataract Risk: ICRP 2011 revised threshold for lens of eye (0.5 Gy).
 * 3. CNS Effects: Threshold approximation based on NASA HRP risk models for cognitive decrement (1.0 Gy).
 * 4. Acute Radiation Syndrome (ARS): Assumed non-applicable (chronic exposure) as deep space missions do not typically cross the 1-2 Gy acute threshold within hours unless there's an unshielded SPE.
 */

const Simulator = () => {
  const { data, loading, error } = useStaticData('simulator_lookup.json');
  
  const [env, setEnv] = useState('Deep Space');
  const [material, setMaterial] = useState('aluminum');
  const [duration, setDuration] = useState(180);
  const [thickness, setThickness] = useState(10);

  // Extract unique values for UI controls
  const environments = useMemo(() => {
    if (!data) return [];
    return [...new Set(data.map(d => d.environment))];
  }, [data]);

  const durations = useMemo(() => {
    if (!data) return [];
    return [...new Set(data.map(d => d.duration_days))].sort((a, b) => a - b);
  }, [data]);

  const thicknesses = useMemo(() => {
    if (!data) return [];
    return [...new Set(data.map(d => d.thickness_g_cm2))].sort((a, b) => a - b);
  }, [data]);

  // Find nearest values when slider moves
  const getNearest = (arr, val) => {
    if (!arr.length) return val;
    return arr.reduce((prev, curr) => Math.abs(curr - val) < Math.abs(prev - val) ? curr : prev);
  };

  const currentDuration = getNearest(durations, duration);
  const currentThickness = getNearest(thicknesses, thickness);

  // Find the exact matching simulation state
  const currentState = useMemo(() => {
    if (!data) return null;
    return data.find(d => 
      d.environment === env && 
      d.material === material &&
      d.duration_days === currentDuration && 
      Math.abs(d.thickness_g_cm2 - currentThickness) < 0.1
    );
  }, [data, env, material, currentDuration, currentThickness]);

  if (loading) return <LoadingState message="Loading deterministic physics simulator..." />;
  if (error || !data) return <div className="text-danger">Error loading simulator engine.</div>;

  // Compute risk profile whenever dose or LET changes
  const riskProfile = currentState ? computeFullRiskProfile(
    currentState.dose_gy,
    currentState.let_kev_um,
    duration
  ) : null;

  return (
    <div className="flex flex-col gap-12 pb-20 pt-6 animate-fade-in">
      <DisclaimerBanner level="warning">
        <strong className="text-warning mr-2">HEURISTIC MODEL —</strong> All outputs are estimates based on simplified physics. Beer-Lambert shielding does not model nuclear fragmentation. Risk index is not an ICRP or NASA NSCR model. Do not use for mission planning.
      </DisclaimerBanner>

      <section>
        <SectionHeader 
          title="Mission Radiation Simulator" 
          subtitle="A physics-informed engine integrating GCR environments (SPENVIS data), material attenuation, and the transcriptomic machine learning model to estimate deep space mission risks."
          icon={Globe}
        />
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mt-8">
          
          {/* Controls Panel */}
          <div className="lg:col-span-1 bg-bg-card border border-border p-6 rounded-xl flex flex-col gap-8 shadow-md">
            <div>
              <label className="text-sm font-ui text-text-secondary uppercase tracking-wider block mb-3 flex items-center gap-2">
                <Rocket className="w-4 h-4 text-accent-secondary" /> Mission Profile
              </label>
              <div className="flex flex-col gap-2">
                {environments.map(e => (
                  <button
                    key={e}
                    onClick={() => setEnv(e)}
                    className={`text-left px-4 py-3 rounded-lg font-ui text-sm transition-all ${
                      env === e 
                        ? 'bg-accent-secondary/20 border border-accent-secondary text-accent-secondary' 
                        : 'bg-bg-secondary/50 border border-transparent text-text-tertiary hover:text-text-primary'
                    }`}
                  >
                    {e}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="text-sm font-ui text-text-secondary uppercase tracking-wider block mb-3 flex items-center gap-2">
                <ShieldAlert className="w-4 h-4 text-accent-primary" /> Shielding Material
              </label>
              <div className="flex bg-bg-secondary/50 rounded-lg p-1 border border-border">
                {['aluminum', 'polyethylene', 'water'].map(m => (
                  <button
                    key={m}
                    onClick={() => setMaterial(m)}
                    className={`flex-1 py-2 text-xs font-ui capitalize transition-all rounded ${
                      material === m 
                        ? 'bg-bg-card shadow text-text-primary font-bold border border-border/50' 
                        : 'text-text-tertiary hover:text-text-secondary'
                    }`}
                  >
                    {m}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="text-sm font-ui text-text-secondary uppercase tracking-wider flex justify-between mb-3">
                <span>Duration (Days)</span>
                <span className="text-accent-primary font-bold">{currentDuration} d</span>
              </label>
              <input 
                type="range" 
                min={durations[0] || 30} 
                max={durations[durations.length - 1] || 990} 
                step={30}
                value={duration} 
                onChange={(e) => setDuration(Number(e.target.value))}
                className="w-full accent-accent-primary bg-bg-secondary h-2 rounded-lg appearance-none cursor-pointer"
              />
            </div>

            <div>
              <label className="text-sm font-ui text-text-secondary uppercase tracking-wider flex justify-between mb-3">
                <span>Thickness</span>
                <span className="text-accent-primary font-bold">{currentThickness.toFixed(1)} g/cm²</span>
              </label>
              <input 
                type="range" 
                min={thicknesses[0] || 1} 
                max={thicknesses[thicknesses.length - 1] || 50} 
                step={1}
                value={thickness} 
                onChange={(e) => setThickness(Number(e.target.value))}
                className="w-full accent-accent-primary bg-bg-secondary h-2 rounded-lg appearance-none cursor-pointer"
              />
            </div>
            
            <div className="mt-auto pt-6 border-t border-border">
              <div className="flex items-start gap-3 text-text-tertiary text-xs font-ui leading-relaxed">
                <ShieldAlert className="w-4 h-4 shrink-0 text-accent-secondary mt-0.5" />
                <p>
                  Shielding beyond 20-30 g/cm² provides diminishing returns for continuous GCR spectra due to the generation of highly ionizing secondary particles (spallation).
                </p>
              </div>
            </div>
          </div>

          {/* Results Panel */}
          <div className="lg:col-span-2 flex flex-col gap-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <MetricCard 
                label="Cumulative Dose" 
                value={currentState?.dose_gy || 0} 
                decimals={3}
                suffix=" Gy"
                description="Physical absorbed energy"
                duration={0.8}
              />
              <MetricCard 
                label="Effective LET" 
                value={currentState?.let_kev_um || 0} 
                decimals={2}
                suffix=" keV/μm"
                description="Biological damage density"
                duration={0.8}
              />
              <MetricCard 
                label="Risk Index" 
                value={currentState?.risk_index || 0} 
                decimals={6}
                description="Empirical composite risk"
                duration={0.8}
              />
            </div>
            
            <div className="bg-bg-secondary/30 border border-border p-8 rounded-xl shadow-inner mt-2 flex flex-col items-center justify-center relative overflow-hidden">
              <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-accent-primary to-accent-secondary opacity-50"></div>
              
              <AlertTriangle className={`w-12 h-12 mb-4 ${currentState?.ml_class_gy > 0 ? 'text-danger' : 'text-success'}`} />
              
              <div className="text-sm font-ui text-text-secondary uppercase tracking-widest mb-2">Predicted Transcriptomic Signature</div>
              
              <div className="text-6xl font-display text-text-primary drop-shadow-md my-4">
                {currentState?.ml_class_gy?.toFixed(1) || '0.0'} <span className="text-3xl text-text-tertiary">Gy</span>
              </div>
              
              <p className="text-text-tertiary font-ui text-sm max-w-md text-center mt-4">
                If an astronaut were exposed to this simulated environment, the Random Forest model predicts their gene expression would cluster with the <strong className="text-text-primary">{currentState?.ml_class_gy?.toFixed(1)} Gy</strong> ex-vivo ground-truth profile.
              </p>
            </div>

            {/* Health Risk Profile */}
            {riskProfile && (
              <div style={{ marginTop: '16px', borderTop: '1px solid var(--border)', paddingTop: '24px' }}>
                
                {/* Effective Dose Header */}
                <div style={{ marginBottom: '16px' }}>
                  <span style={{ fontFamily: 'var(--font-ui)', fontSize: '11px', color: 'var(--text-tertiary)', letterSpacing: '0.1em' }}>
                    HEALTH RISK PROFILE
                  </span>
                  <div style={{ display: 'flex', gap: '24px', marginTop: '8px' }}>
                    <span style={{ fontFamily: 'var(--font-body)', fontSize: '13px', color: 'var(--text-secondary)' }}>
                      Effective Dose: <span style={{ color: 'var(--text-primary)' }}>{riskProfile.effectiveDose_sv} Sv</span>
                    </span>
                    <span style={{ fontFamily: 'var(--font-body)', fontSize: '13px', color: 'var(--text-secondary)' }}>
                      Quality Factor Q: <span style={{ color: 'var(--text-primary)' }}>{riskProfile.qualityFactor}</span>
                    </span>
                  </div>
                </div>

                {/* Cancer Risk — most prominent */}
                <div style={{
                  background: 'var(--bg-card)',
                  border: '1px solid var(--border-accent)',
                  borderRadius: '8px',
                  padding: '20px',
                  marginBottom: '12px',
                }}>
                  <div style={{ fontFamily: 'var(--font-ui)', fontSize: '11px', color: 'var(--text-secondary)', letterSpacing: '0.1em', marginBottom: '8px' }}>
                    EXCESS LIFETIME CANCER RISK (ELCR)
                  </div>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
                    <span style={{ fontFamily: 'var(--font-display)', fontSize: '48px', fontWeight: 300, color: 'var(--accent-primary)' }}>
                      {riskProfile.cancerRisk.percent_central}%
                    </span>
                    <span style={{ fontFamily: 'var(--font-body)', fontSize: '13px', color: 'var(--text-tertiary)' }}>
                      range: {riskProfile.cancerRisk.percent_low}% – {riskProfile.cancerRisk.percent_high}%
                    </span>
                  </div>
                  <p style={{ fontFamily: 'var(--font-body)', fontSize: '11px', color: 'var(--text-tertiary)', margin: '8px 0 0 0' }}>
                    ICRP 103 nominal risk coefficient (0.055 Sv⁻¹) × effective dose. 
                    Uncertainty range 2–4× per Cucinotta et al. (2013).
                  </p>
                </div>

                {/* Four outcome gauges in 2x2 grid */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '16px' }}>
                  <RiskGauge
                    title="Cataract Risk"
                    level={riskProfile.cataract.level}
                    label={riskProfile.cataract.label}
                    detail={riskProfile.cataract.detail}
                    citation="ICRP Publication 118 (2012)"
                  />
                  <RiskGauge
                    title="CNS / Cognitive Effects"
                    level={riskProfile.cns.level}
                    label={riskProfile.cns.label}
                    detail={riskProfile.cns.detail}
                    citation="Cucinotta et al. (2014) Life Sci Space Res"
                  />
                  <RiskGauge
                    title="Acute Radiation Syndrome"
                    level={riskProfile.ars.level}
                    label={riskProfile.ars.label}
                    detail={riskProfile.ars.detail}
                    citation="NCRP Report 156 (2010)"
                  />
                  <RiskGauge
                    title="Cardiovascular Risk"
                    level={riskProfile.cardiovascular.level}
                    label={riskProfile.cardiovascular.label}
                    detail={riskProfile.cardiovascular.detail}
                    citation="Delp et al. (2016) Sci Reports"
                  />
                </div>

                {/* Mandatory citation footer */}
                <div style={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border)',
                  borderRadius: '6px',
                  padding: '12px',
                  fontFamily: 'var(--font-body)',
                  fontSize: '10px',
                  color: 'var(--text-tertiary)',
                  lineHeight: 1.6,
                }}>
                  ⚠ Risk estimates implement ICRP 103 tissue weighting, ICRP 60 quality factors, and Cucinotta et al. (2013) NSCR methodology. 
                  Population-level estimates only — individual risk depends on age, sex, genetic factors, and prior exposure. 
                  Not validated for clinical or operational use. Uncertainty range reflects GCR track structure model limitations. Upper bound capped at 99.9% — values approaching this range indicate mission parameters beyond survivable radiation limits.
                </div>
              </div>
            )}
          </div>

        </div>
      </section>
    </div>
  );
};

export default Simulator;
