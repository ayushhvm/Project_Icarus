from tool2_sim.spenvis_parser import parse_spenvis_gcr

df = parse_spenvis_gcr()
print("--- SPENVIS FLUX DATA (HEAD) ---")
print(df.head(10).to_string())
print("\n--- SPENVIS FLUX DATA (TAIL) ---")
print(df.tail(10).to_string())
print("\n--- SUMMARY STATS ---")
print(f"Max Proton Flux: {df['proton_flux'].max():.4f} at {df.loc[df['proton_flux'].idxmax(), 'energy_mev']} MeV")
print(f"Max Helium Flux: {df['helium_flux'].max():.4f} at {df.loc[df['helium_flux'].idxmax(), 'energy_mev']} MeV")
print(f"Max HZE Flux: {df['hze_flux'].max():.4f} at {df.loc[df['hze_flux'].idxmax(), 'energy_mev']} MeV")
