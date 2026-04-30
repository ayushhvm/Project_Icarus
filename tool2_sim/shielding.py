import math
from loguru import logger
from tool2_sim import TOOL2_DISCLAIMER

from config.settings import MU_COEFFICIENTS

def compute_attenuation(material: str, thickness_g_cm2: float, particle: str) -> float:
    """
    Computes purely exponential Beer-Lambert attenuation factor for a specific particle.
    Returns the scaling factor to apply to incident flux.
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    if material not in MU_COEFFICIENTS:
        logger.error(f"Unknown material: {material}. Defaulting to aluminum.")
        material = "aluminum"
        
    mu = MU_COEFFICIENTS[material].get(particle, 0.015)
    return math.exp(-mu * thickness_g_cm2)


def apply_shielding(flux_dict: dict, material: str, thickness_g_cm2: float) -> dict:
    """
    Takes an environment flux dict and attenuates it.
    Input structure example: {"flux": 5.0e3, "energy_mev": 1000.0, "bio_weight": 20.0}
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    attenuated = {}
    
    # SCIENCE_REVIEW: Beer-Lambert shielding oversimplification
    # This purely subtracts primaries without creating forward-scattered secondaries.
    # It severely underestimates dose behind thick shields where fragmentation dominates.
    
    for particle, props in flux_dict.items():
        if not isinstance(props, dict): continue
            
        att_factor = compute_attenuation(material, thickness_g_cm2, particle)
        
        # Build new dictionary to avoid mutating the original
        new_props = props.copy()
        new_props["flux"] = props["flux"] * att_factor
        
        # If 'bio_weight' exists, we attenuate it by the identical factor
        if "bio_weight" in new_props:
            new_props["bio_weight"] = props["bio_weight"] * att_factor
            
            # SCIENCE_REVIEW: HZE bio_weight attenuation shortcut.
            # Physically, RBE (biological weight) should *increase* as particles 
            # slow down (increased LET). However, in our heuristic Tool 2 model, 
            # shielding fragments heavy primary ions (like Fe) into lighter, lower-LET 
            # fragments (protons, alphas). By attenuating the bio_weight identically to 
            # flux, we empirically penalize the overarching biological damage capacity 
            # as the heavy ion beam "hardens" or degrades into lesser species.
            
        attenuated[particle] = new_props
        
    return attenuated

if __name__ == "__main__":
    import pprint
    
    thickness = 10.0
    material = "aluminum"
    
    print("\n--- ATTENUATION FACTORS FOR 10 g/cm^2 ALUMINUM ---")
    f_p = compute_attenuation(material, thickness, "proton")
    f_he = compute_attenuation(material, thickness, "helium")
    f_hze = compute_attenuation(material, thickness, "hze")
    
    mu_p = MU_COEFFICIENTS[material]["proton"]
    mu_he = MU_COEFFICIENTS[material]["helium"]
    mu_hze = MU_COEFFICIENTS[material]["hze"]

    print(f"Proton (μ={mu_p}): exp(-{mu_p} * 10) = {f_p:.4f} ({(1-f_p)*100:.1f}% blocked)")
    print(f"Helium (μ={mu_he}): exp(-{mu_he} * 10) = {f_he:.4f} ({(1-f_he)*100:.1f}% blocked)")
    print(f"HZE    (μ={mu_hze}): exp(-{mu_hze} * 10) = {f_hze:.4f} ({(1-f_hze)*100:.1f}% blocked)")
