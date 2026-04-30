import math
from loguru import logger
from config.settings import K_RISK

RISK_FORMULA_DISCLAIMER = (
    "WARNING: The empirical risk formula is an uncited heuristic. "
    "It is strictly suitable only for relative risk comparison between mission profiles "
    "and must NEVER be cited or utilized as a predictive health or biological risk estimate."
)

def compute_risk_index(
    total_dose_gy: float, 
    average_let: float, 
    duration_days: float, 
    hze_bio_weight: float = 20.0
) -> float:
    """
    Computes a purely comparative, empirical biological risk index based on total dose, LET, and dose rate.
    
    Formula: Risk_Index = K_RISK * Dose * (1 + LET/100) * sqrt(DoseRate)
    """
    logger.warning(RISK_FORMULA_DISCLAIMER)
    logger.debug(f"Received hze_bio_weight: {hze_bio_weight}")
    
    # SCIENCE_REVIEW: hze_bio_weight is reserved for future extension.
    # Currently, biological efficacy is generalized using the (1 + LET/100) spectrum
    # mapping across the entire field. The specific HZE-only RBE multiplier is intentionally
    # ignored here to prevent double-counting biological penalization against the 
    # flux-weighted LET score.
    
    if duration_days <= 0 or total_dose_gy <= 0:
        return 0.0
        
    dose_rate = total_dose_gy / duration_days
    
    # empirical heuristic formula
    risk = K_RISK * total_dose_gy * (1.0 + average_let / 100.0) * math.sqrt(dose_rate)
    
    return risk

if __name__ == "__main__":
    from tool2_sim.environment import get_environment_flux
    from tool2_sim.shielding import apply_shielding
    from tool2_sim.dose import compute_total_dose
    from tool2_sim.let import compute_average_let
    import pandas as pd
    
    # Ensure stable console outputs 
    import sys
    logger.remove()
    logger.add(sys.stderr, level="ERROR")
    
    envs = ["LEO", "Lunar Surface", "Mars Transit", "Deep Space"]
    duration = 180.0
    thickness = 10.0
    material = "aluminum"
    
    results = []
    
    for env_name in envs:
        raw_env = get_environment_flux(env_name)
        shielded_env = apply_shielding(raw_env, material, thickness)
        
        dose_res = compute_total_dose(shielded_env, duration)
        total_gy = dose_res["total_gy"]
        
        avg_let = compute_average_let(dose_res["breakdown"])
        
        risk = compute_risk_index(total_gy, avg_let, duration)
        
        results.append({
            "Environment": env_name,
            "Total Dose (Gy)": f"{total_gy:.4f}",
            "Avg LET (keV/μm)": f"{avg_let:.2f}",
            "Risk Index": f"{risk:.6f}"
        })
        
    df = pd.DataFrame(results)
    
    print("\n--- 180-DAY 10 g/cm² ALUMINUM RISK CALIBRATION ---")
    print(df.to_string(index=False))
    print("--------------------------------------------------\n")
