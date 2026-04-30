from loguru import logger
from tool2_sim import TOOL2_DISCLAIMER
from config.settings import K_DOSE

def compute_total_dose(attenuated_env: dict, duration_days: float) -> dict:
    """
    Computes cumulative absorbed dose (Gy) over a mission duration.
    Input `attenuated_env` should contain post-shielding flux values.
    
    Formula: Dose_particle = Flux_at * Energy * K_DOSE[particle] * duration_days
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    results = {"total_gy": 0.0, "breakdown": {}}
    
    # SCIENCE_REVIEW: Linear dose scaling.
    # K_DOSE scalars were empirically tuned so that Mars Transit, 180 days, 
    # 10 g/cm² aluminum yields ~0.55 Gy, consistent with published NASA GCR 
    # dose estimates for deep space transit. These are calibration constants, 
    # not derived from first principles.
    
    for particle, props in attenuated_env.items():
        if particle not in K_DOSE:
            continue
            
        flux = props.get("flux", 0.0)
        energy_mev = props.get("energy_mev", 0.0)
        
        scalar = K_DOSE[particle]
        dose = flux * energy_mev * scalar * duration_days
        
        results["breakdown"][particle] = dose
        results["total_gy"] += dose
        
    return results

if __name__ == "__main__":
    from tool2_sim.environment import get_environment_flux
    from tool2_sim.shielding import apply_shielding
    
    env = get_environment_flux("Mars Transit")
    env_shielded = apply_shielding(env, material="aluminum", thickness_g_cm2=10.0)
    
    duration = 180.0
    dose_results = compute_total_dose(env_shielded, duration)
    
    print("\n--- MARS TRANSIT CALIBRATION CHECK ---")
    print("Environment = Mars Transit")
    print("Shielding   = 10 g/cm^2 Aluminum")
    print(f"Duration    = {duration} days")
    print("-" * 38)
    
    for p, d in dose_results["breakdown"].items():
        flux_val = env_shielded[p]["flux"]
        en_val = env_shielded[p]["energy_mev"]
        k_val = K_DOSE[p]
        print(f"{p.capitalize():<6} Dose = ({flux_val:.2e} flux) * ({en_val} MeV) * ({k_val}) * ({duration}d)")
        print(f"       = {d:.2f} Gy")
        
    print("-" * 38)
    print(f"TOTAL DOSE  = {dose_results['total_gy']:.4f} Gy")
