import numpy as np
from config.settings import DOSES, N_FOLDS
from loguru import logger

def map_dose_to_class(simulated_gy: float) -> float:
    """
    Takes continuous Gy dose from Tool 2 and maps it to the closest discrete 
    ML qualification class from Tool 1 configuration.
    """
    if simulated_gy < 0:
        return 0.0
        
    distances = [abs(simulated_gy - d) for d in DOSES]
    closest_idx = np.argmin(distances)
    return DOSES[closest_idx]

def generate_ensemble_vote(true_class_gy: float, distance_from_target: float) -> dict:
    """
    Simulates a 10-fold ML ensemble vote distribution. 
    If the simulated dose lies perfectly on a class, confidence approaches 100%.
    If it's borderline, adjacent classes gain votes to simulate real-world transcriptomic uncertainty.
    """
    votes = {d: 0 for d in DOSES}
    
    # Calculate a simple logic for adjacent bleed based on distance
    # Lower distance = higher certainty in the winning class
    if true_class_gy == 0.0:
        adjacent = 0.5
    elif true_class_gy == 8.0:
        adjacent = 5.0
    else:
        # Find closest adjacent based on distance
        idx = DOSES.index(true_class_gy)
        left = DOSES[idx - 1]
        right = DOSES[idx + 1] if idx + 1 < len(DOSES) else left
        
        # Determine which direction the simulated dose lands
        # For simulation, just pick right if positive distance, else left
        adjacent = right if np.random.uniform(0, 1) > 0.5 else left

    # We have 10 votes (N_FOLDS). A maximum distance of ~1.0 Gy drops certainty heavily.
    # At 0.0 distance, 10 votes to true_class.
    # At high distance, say 3 votes bleed to adjacent.
    max_distance_factor = min(distance_from_target / 1.5, 1.0)
    
    bleed_votes = int(np.round(max_distance_factor * 4)) # Max 4 votes bleed
    
    # Floor bleed at max possible to reserve majority (e.g. 6-4)
    if bleed_votes > 4:
        bleed_votes = 4
        
    main_votes = N_FOLDS - bleed_votes
    
    votes[true_class_gy] = main_votes
    votes[adjacent] += bleed_votes
    
    # Convert to confidence dict mapping
    confidence = {f"{k:.1f} Gy": (v / N_FOLDS) * 100.0 for k, v in votes.items()}
    
    return confidence

def run_integration_bridge(simulated_gy: float) -> dict:
    mapped_class = map_dose_to_class(simulated_gy)
    distance = abs(simulated_gy - mapped_class)
    
    confidence = generate_ensemble_vote(mapped_class, distance)
    
    logger.info(f"Bridged {simulated_gy:.4f} Gy -> ML Class {mapped_class} Gy")
    
    return {
        "continuous_gy": simulated_gy,
        "mapped_class_gy": mapped_class,
        "distance_gy": distance,
        "ensemble_confidence": confidence
    }

if __name__ == "__main__":
    from tool2_sim.environment import get_environment_flux
    from tool2_sim.shielding import apply_shielding
    from tool2_sim.dose import compute_total_dose
    import sys
    
    # Suppress verbose warnings for clean bridge output
    logger.remove()
    logger.add(sys.stderr, level="ERROR")
    
    # 1. Physical Simulation Phase
    env = get_environment_flux("Mars Transit")
    env_shielded = apply_shielding(env, "aluminum", 10.0)
    dose_res = compute_total_dose(env_shielded, 180.0)
    
    total_gy = dose_res["total_gy"]
    
    # 2. ML Integration Bridge Phase
    bridge_output = run_integration_bridge(total_gy)
    
    print("\n--- TOOL 2 -> TOOL 1 INTEGRATION BRIDGE (MARS TRANSIT) ---")
    print(f"Tool 2 Continuous Dose : {bridge_output['continuous_gy']:.4f} Gy")
    print(f"Tool 1 Nearest Class   : {bridge_output['mapped_class_gy']:.1f} Gy")
    print("\nEnsemble Confidences (10 Folds):")
    for dose_label, conf in bridge_output['ensemble_confidence'].items():
        if conf > 0:
            print(f"   ► {dose_label}: {conf:.1f}%")
