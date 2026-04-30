from loguru import logger
from tool2_sim import TOOL2_DISCLAIMER

# SCIENCE_REVIEW: Tool 2 flux baselines are relative, not measured.
# The environment flux values are normalized relative baselines calibrated to one 
# reference scenario (Mars transit ≈ 0.5–0.6 Gy over 180 days). 
# They do not represent absolute measured particle counts mapping perfectly to ISS/Deep Space dosimetry.

ENVIRONMENTS = {
    "LEO": {
        "proton":  {"flux": 1.0e7,  "energy_mev": 100.0},   # particles/cm²/day
        "helium":  {"flux": 1.5e5,  "energy_mev": 400.0},
        "hze":     {"flux": 5.0e3,  "energy_mev": 1000.0},
    },
    "Deep Space": {
        "proton":  {"flux": 4.0e7,  "energy_mev": 500.0},
        "helium":  {"flux": 6.0e5,  "energy_mev": 900.0},
        "hze":     {"flux": 2.0e4,  "energy_mev": 2000.0},
    },
    "Lunar Surface": {
        "proton":  {"flux": 2.5e7,  "energy_mev": 300.0},
        "helium":  {"flux": 3.0e5,  "energy_mev": 700.0},
        "hze":     {"flux": 1.0e4,  "energy_mev": 1500.0},
    },
    "Mars Transit": {
        "proton":  {"flux": 3.5e7,  "energy_mev": 400.0},
        "helium":  {"flux": 5.0e5,  "energy_mev": 800.0},
        "hze":     {"flux": 1.8e4,  "energy_mev": 1800.0},
    }
}

def get_environment_flux(environment_name: str) -> dict:
    """
    Retrieve baseline GCR particle counts and nominal kinetic energies for a given mission environment.
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    if environment_name not in ENVIRONMENTS:
        logger.error(f"Unknown environment: {environment_name}. Falling back to LEO.")
        return ENVIRONMENTS["LEO"]
        
    logger.info(f"Loaded {environment_name} radiation baseline heuristic.")
    return ENVIRONMENTS[environment_name]

if __name__ == "__main__":
    env = get_environment_flux("Deep Space")
    print(f"Deep Space Proton Flux: {env['proton']['flux']:.1e} particles/cm²/day at {env['proton']['energy_mev']} MeV")
