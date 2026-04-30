from loguru import logger
from tool2_sim import TOOL2_DISCLAIMER
from config.settings import LET_VALUES

def compute_average_let(dose_breakdown: dict) -> float:
    """
    Computes purely analytical dose-weighted average LET (Linear Energy Transfer) 
    in keV/μm across the specified particle field.
    
    Formula: LET_avg = sum(Dose_i * LET_i) / sum(Dose_i)
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    total_weighted_let = 0.0
    total_dose = sum(dose_breakdown.values())
    
    if total_dose <= 0:
        return 0.0
        
    for particle, dose in dose_breakdown.items():
        if particle not in LET_VALUES:
            continue
            
        let_point = LET_VALUES[particle]
        total_weighted_let += (dose * let_point)
        
    return total_weighted_let / total_dose

# SCIENCE_REVIEW: LET is energy-dependent. 
# Fixed-point approximations ignore beam hardening effects where low-energy secondary 
# fragments dramatically skew the LET spectrum inside the shielded target.
# Tabulated LET(E) curves from NIST PSTAR/ASTAR would vastly improve accuracy.

if __name__ == "__main__":
    test_doses = {
        "proton": 0.49,
        "helium": 0.05,
        "hze": 0.01
    }
    
    avg_let = compute_average_let(test_doses)
    print("\n--- LET COMPUTATION CALIBRATION ---")
    print(f"Given Test Doses: {test_doses}")
    print(f"Dose-Weighted Average LET: {avg_let:.2f} keV/μm")
