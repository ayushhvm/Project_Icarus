import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger
from config.settings import SPENVIS_RAW_FILE, SPENVIS_HZE_Z_RANGE
from tool2_sim import TOOL2_DISCLAIMER

def parse_spenvis_gcr(filepath: Path = SPENVIS_RAW_FILE) -> pd.DataFrame:
    """
    Parses a SPENVIS output file containing GCR differential fluxes (ISO 15390).
    Extracts the Energy (MeV/n) and flux for Proton, Helium, and HZE (Z=3 to Z=26).
    """
    logger.warning(TOOL2_DISCLAIMER)
    
    # SCIENCE_REVIEW: SPENVIS differential flux formatting is historically dense.
    # The file contains one giant comma-separated chunk at the very end.
    # Col 0: Energy (MeV/n)
    # Col 1: H Integral Flux
    # Col 2: H Differential Flux
    # Col 3: He Integral
    # ... up to Uranium.
    # SCIENCE_REVIEW: sub-10 MeV/n bins follow ISO 15390 floor behavior (fluxes are artificially flat). 
    # This may slightly inflate integrated flux calculations in low-shielding scenarios.
    
    # We are extracting exactly the Energy + Differential Flux columns.
    
    if not filepath.exists():
        logger.error(f"Cannot find SPENVIS file at {filepath}")
        raise FileNotFoundError(f"Missing {filepath}")
        
    logger.info(f"Parsing SPENVIS GCR flux file: {filepath}")
    
    # Find where the data matrix starts
    data_lines = []
    with open(filepath, 'r') as f:
        in_data = False
        for line in f:
            if "DFlux" in line and "SPECIES" in line:
                in_data = True
                continue
            
            if in_data:
                # Basic string filtering for comma separated scientific notation block
                if ',' in line and ('E+' in line or 'E-' in line):
                    data_lines.append([float(x) for x in line.split(',') if x.strip() != ''])
                    
    if not data_lines:
        logger.error("Failed to parse numeric SPENVIS block.")
        return pd.DataFrame()
        
    raw_array = np.array(data_lines)
    
    # Col 0 is Energy.
    # Differential flux cols start at 2 and step by 2 up to the total columns.
    # H is col 2, He is col 4, Li is col 6 ...
    
    energy_mev = raw_array[:, 0]
    proton_flux = raw_array[:, 2]
    helium_flux = raw_array[:, 4]
    
    # HZE is the sum of differential fluxes for Z=3 (Li, col 6) through Z=26 (Fe, col 52)
    # Col mapping: Z -> col index = Z * 2
    hze_flux = np.zeros_like(energy_mev)
    for z in SPENVIS_HZE_Z_RANGE:
        col_idx = z * 2
        if col_idx < raw_array.shape[1]:
            hze_flux += raw_array[:, col_idx]
            
    df = pd.DataFrame({
        "energy_mev": energy_mev,
        "proton_flux": proton_flux,
        "helium_flux": helium_flux,
        "hze_flux": hze_flux
    })
    
    logger.info("Successfully extracted differential fluxes. HZE summed iteratively for Li through Fe.")
    logger.info("Returning standard DataFrame scaled at particle/(m^2 sr s MeV/n).")
    return df

if __name__ == "__main__":
    df = parse_spenvis_gcr()
    if not df.empty:
        print(df.head())
