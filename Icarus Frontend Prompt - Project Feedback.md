# Agent Prompt: Project Icarus — Frontend Build

## ORCHESTRATION RULES

- Build one component at a time. Show me the output before moving to the next.
- Never use Streamlit. This is a React + Vite application.
- Never use generic fonts (Inter, Roboto, Arial). Never use purple gradients on white.
- Every component must work before you move to the next one.
- Run `npm run build` after every major component to catch errors early.
- The Space Simulator uses pre-computed JSON lookup tables — no Python backend, no API calls.
- Deploy target is Vercel. Keep this in mind for all build decisions.

---

## Project Identity

**Name:** Project Icarus
**Tagline:** "How close can we fly?"
**Subtitle:** A dual-tool computational suite for space radiation biodosimetry and mission risk simulation.
**Mythology framing:** Icarus flew too close to the sun and paid the biological price. This project quantifies exactly what that price is.

---

## Tech Stack

```
React 18 + Vite
Tailwind CSS (for layout utilities only)
Framer Motion (all animations)
Recharts (bar charts, line charts)
Plotly.js via react-plotly.js (volcano plots, heatmaps, SHAP plots)
react-router-dom v6 (tab navigation)
react-intersection-observer (scroll-triggered animations)
react-countup (animated metric counters)
react-range or @radix-ui/react-slider (simulator sliders)
```

---

## Visual Identity

### Aesthetic Direction
Refined dark scientific instrument. Think mission control meets editorial design. Not cyberpunk, not neon, not generic "dark mode SaaS". The reference is Anthropic's website — clean, confident, typographically precise, with motion that feels intentional not decorative.

### Color Palette (CSS variables — define in `index.css`)
```css
:root {
  --bg-primary: #080808;
  --bg-secondary: #0f0f0f;
  --bg-card: #141414;
  --bg-card-hover: #1a1a1a;
  --border: #1f1f1f;
  --border-accent: #2a2a2a;

  --text-primary: #f0ede8;        /* warm off-white, not pure white */
  --text-secondary: #8a8580;      /* muted warm grey */
  --text-tertiary: #4a4845;       /* very muted */

  --accent-primary: #e8624a;      /* solar orange-red — Icarus's sun */
  --accent-secondary: #c4956a;    /* warm gold */
  --accent-blue: #4a8fe8;         /* data blue for charts */
  --accent-glow: rgba(232, 98, 74, 0.12);

  --success: #5a9e6f;
  --warning: #c4956a;
  --danger: #e8624a;

  --grain-opacity: 0.035;
}
```

### Typography
```css
/* Import in index.html */
/* Display: Cormorant Garamond — elegant, editorial, unusual for a tech app */
/* Body: DM Mono — technical, precise, readable */
/* Data labels: DM Sans — clean utility */

--font-display: 'Cormorant Garamond', serif;
--font-body: 'DM Mono', monospace;
--font-ui: 'DM Sans', sans-serif;
```

Import from Google Fonts:
```
https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300;1,400&family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap
```

### Grain Texture Overlay
Apply a subtle film grain to the entire app using an SVG filter. This is the single detail that elevates the aesthetic from "dark mode app" to "designed artifact":

```css
/* In App.css, on body or #root */
body::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 9999;
  pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
  opacity: var(--grain-opacity);
}
```

### Animation Principles
- Page load: staggered fade-up reveals, 60ms delay between elements
- Scroll entry: elements animate in when they enter viewport (use react-intersection-observer)
- Hover: cards lift with `translateY(-2px)` + border brightens, 150ms ease
- Metrics: count up from 0 on first viewport entry (react-countup)
- Tab transitions: crossfade, 200ms
- Charts: animate on mount, bars grow up, lines draw in
- NO: bouncing, spinning loaders, excessive parallax, jarring transitions

---

## Repository Setup

### Step 1: Initialize Git and React app

```bash
# In the radiation_rebuild root directory
mkdir icarus-frontend
cd icarus-frontend
npm create vite@latest . -- --template react
npm install

# Install all dependencies
npm install framer-motion recharts react-plotly.js plotly.js react-router-dom \
  react-intersection-observer react-countup @radix-ui/react-slider \
  tailwindcss postcss autoprefixer

npx tailwindcss init -p

# Initialize git
git init
git add .
git commit -m "feat: initialize Project Icarus frontend"

# Create GitHub repo (use gh CLI if available)
gh repo create project-icarus --public --source=. --remote=origin --push
```

### Step 2: Vercel Configuration

Create `vercel.json` in `icarus-frontend/`:
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite",
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
}
```

Create `.env.example`:
```
VITE_APP_NAME=Project Icarus
```

---

## Data Layer

### Pre-computed JSON Generation

Before building the frontend, run this Python script from `radiation_rebuild/` to export all pre-computed results as JSON files that the React app will consume:

**Create `scripts/export_frontend_data.py`:**

```python
"""
Export all pre-computed pipeline results to icarus-frontend/public/data/
React app reads these as static JSON — no backend needed.
"""
import json
import pandas as pd
import numpy as np
from pathlib import Path

OUTPUT_DIR = Path("icarus-frontend/public/data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def export_all():
    # 1. Metadata
    meta = pd.read_parquet("data/interim/metadata.parquet")
    meta.to_json(OUTPUT_DIR / "metadata.json", orient="records")

    # 2. LODO results (fold F1 scores, predictions, confusion matrix)
    # Load from data/processed/lodo_results.parquet or equivalent
    # Export as: { fold_f1: [], mean_f1: float, std_f1: float, confusion_matrix: [] }

    # 3. DE results (top genes per fold, volcano plot data)
    # Export as: { genes: [], log2fc: [], pval: [], fdr_qval: [], significant: [] }

    # 4. SHAP values
    # Export as: { genes: [], mean_abs_shap: [], direction: [] }

    # 5. Pathway enrichment
    # Export as: { kegg: [], go: [] } with pathway, pval, overlap fields

    # 6. Consensus genes (appears in ≥7/10 folds)
    # Export as: { genes: [], vote_count: [], mean_shap: [] }

    # 7. Simulator lookup table
    # Pre-compute dose/LET/risk for all combinations:
    environments = ["LEO", "Lunar Surface", "Mars Transit", "Deep Space"]
    durations = list(range(30, 730, 30))   # 30 to 720 days
    materials = ["aluminum", "polyethylene", "water"]
    thicknesses = [1, 2, 5, 10, 15, 20, 30]  # g/cm²

    lookup = []
    from tool2_sim.environment import get_environment_flux
    from tool2_sim.shielding import apply_shielding
    from tool2_sim.dose import compute_dose_rate
    from tool2_sim.let import compute_average_let
    from tool2_sim.risk_model import compute_risk_index

    for env in environments:
        for mat in materials:
            for thick in thicknesses:
                flux = get_environment_flux(env)
                attenuated = apply_shielding(flux, mat, thick)
                dose_rate = compute_dose_rate(attenuated)
                let = compute_average_let(attenuated)
                for dur in durations:
                    dose = dose_rate * dur
                    risk = compute_risk_index(dose, let, dose_rate, 0)
                    lookup.append({
                        "environment": env,
                        "material": mat,
                        "thickness": thick,
                        "duration": dur,
                        "dose_gy": round(dose, 4),
                        "let_kev_um": round(let, 4),
                        "risk_index": round(risk["risk_index"], 8),
                    })

    with open(OUTPUT_DIR / "simulator_lookup.json", "w") as f:
        json.dump(lookup, f)

    print("✅ All frontend data exported to icarus-frontend/public/data/")

if __name__ == "__main__":
    export_all()
```

Run this before building the frontend:
```bash
cd radiation_rebuild
source .venv/bin/activate
python scripts/export_frontend_data.py
```

### Frontend Data Hook

Create `icarus-frontend/src/hooks/useData.js`:
```javascript
import { useState, useEffect } from 'react'

export function useData(filename) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch(`/data/${filename}`)
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false) })
      .catch(e => { setError(e); setLoading(false) })
  }, [filename])

  return { data, loading, error }
}
```

---

## Application Structure

```
icarus-frontend/src/
├── main.jsx
├── App.jsx                    # Router + layout shell
├── index.css                  # CSS variables, grain, global styles
│
├── components/
│   ├── layout/
│   │   ├── Navigation.jsx     # Top nav with tab links + Icarus logo
│   │   └── PageShell.jsx      # Consistent page wrapper with fade-in
│   │
│   ├── ui/
│   │   ├── MetricCard.jsx     # Animated number card
│   │   ├── SectionHeader.jsx  # Consistent section titles
│   │   ├── DisclaimerBanner.jsx  # Tool 2 warning banner
│   │   ├── LoadingState.jsx   # Skeleton loader
│   │   └── Tooltip.jsx        # Custom dark tooltip
│   │
│   └── charts/
│       ├── VolcanoPlot.jsx    # Plotly volcano
│       ├── HeatmapChart.jsx   # Plotly heatmap
│       ├── ShapPlot.jsx       # SHAP beeswarm/bar
│       ├── ConfusionMatrix.jsx
│       ├── PermutationHistogram.jsx
│       └── FoldBarChart.jsx
│
├── pages/
│   ├── MissionControl.jsx     # Tab 1 — Hero/Overview
│   ├── TheData.jsx            # Tab 2 — Dataset exploration
│   ├── Expression.jsx         # Tab 3 — DE + volcano
│   ├── MLResults.jsx          # Tab 4 — Model performance
│   ├── Interpretation.jsx     # Tab 5 — SHAP + pathways
│   └── Simulator.jsx          # Tab 6 — Space simulator + bridge
│
└── hooks/
    ├── useData.js
    └── useInView.js           # Scroll animation trigger
```

---

## Navigation Component

```jsx
// Navigation.jsx
// Fixed top bar. Left: ICARUS logotype in Cormorant Garamond italic.
// Right: tab links — Mission Control | Data | Expression | ML Results | Interpretation | Simulator
// Active tab: accent-primary color + thin underline
// Hover: text brightens, 150ms transition
// Background: bg-primary with subtle bottom border
// On scroll: adds backdrop-blur and slight shadow
```

The ICARUS logotype should be styled as:
- Font: Cormorant Garamond italic 300 weight
- Letter spacing: 0.3em
- Color: var(--text-primary)
- A small solar/radiation symbol (○ or ⊙) before the word, in accent-primary color

---

## Tab 1: Mission Control (Hero)

### Layout
Full viewport height hero section followed by scrollable content.

### Hero Section
- **Background:** Deep black with an animated particle field — small dots moving slowly, representing cosmic rays. Use a canvas element with requestAnimationFrame. Particles should be sparse (80-120 dots), moving at different speeds and sizes. Some should occasionally "pulse" brighter, representing HZE particle hits.
- **Center content:**
  - Small label: `RADIATION BIODOSIMETRY SUITE` in DM Mono, letter-spaced, accent-secondary color
  - Main title: `PROJECT` on one line, `ICARUS` on next line — massive Cormorant Garamond, 300 weight, ~120px on desktop
  - Tagline: `"How close can we fly?"` — italic, text-secondary
  - Thin horizontal rule in accent-primary
  - Two-line description of what the project does
  - CTA: `EXPLORE THE DATA ↓` — minimal button, accent-primary border

- **Animation:** Title letters animate in one by one with staggered fade-up (Framer Motion). The particle field starts sparse and gradually populates over 3 seconds.

### Stats Bar (below hero, on scroll)
Four animated metric cards in a row:
```
F1 Score          p-value           Mars Transit      Consensus Genes
0.84 ± 0.13      < 0.001           0.55 Gy           121
5-class LODO CV   Permutation n=500  180d / 10g Al     ≥7/10 folds
```
Each card: dark border, number counts up with react-countup on viewport entry, subtle glow on the number in accent-primary.

### Two-Tool Explainer
Below stats: two cards side by side.
- **Tool 1:** Icon (DNA helix or gene), title "Transcriptomic Biodosimetry", 2-sentence description, key result
- **Tool 2:** Icon (planet/orbit), title "Mission Radiation Simulator", 2-sentence description, key result
Cards have hover lift animation and accent-primary left border.

### Pipeline Flow Diagram
A horizontal animated flow showing:
`GEO Data → LODO CV → DE Selection → Random Forest → SHAP → Pathway Enrichment`
Nodes connected by animated dashed lines that draw in on scroll. Each node is a small pill/badge.

---

## Tab 2: The Data

### Donor Resolution Table
A styled table showing the Phase 1 donor identity pivot:
- Columns: Rep, 6hr Gender, 6hr Age, 24hr Gender, 24hr Age, Resolution, Donor ID
- Rows where donor was SPLIT: highlight the mismatch cells in accent-primary/10 background
- Rows where donor matched: subtle success color
- Animate rows in sequentially on mount

### PCA Plot
Interactive Plotly scatter plot:
- Two views switchable via toggle: "Color by Dose" / "Color by Donor"
- Dose colors: a gradient from cool blue (0 Gy) through warm orange (8 Gy)
- Dark background chart: `plot_bgcolor: '#0f0f0f'`, `paper_bgcolor: 'transparent'`
- Custom hover template showing sample ID, dose, timepoint, donor

### Dataset Summary Cards
Inline stats: 50 samples, 10 donors, 2 timepoints, 5 dose classes, 41,094 probes → 12,200 genes per fold

---

## Tab 3: Differential Expression

### Fold Selector
A minimal segmented control: `Fold 1` through `Fold 10` — clicking updates all charts on the page with that fold's DE data.

### Volcano Plot
Interactive Plotly scatter:
- X axis: log2 Fold Change
- Y axis: -log10(FDR q-value)
- Points colored: significant (accent-primary), not significant (text-tertiary at 30% opacity)
- Named genes annotated: DDB2, FDXR, CDKN1A, GADD45A, SESN1, MDM2, BBC3 — show gene name labels on these points always
- Hover: show gene symbol, log2FC, FDR q-value
- Threshold lines: dashed horizontal at FDR=0.05, dashed vertical at ±1 log2FC

### Gene Heatmap
Plotly heatmap — top 30 DE genes × all samples:
- X axis: samples grouped and labeled by dose then timepoint
- Y axis: gene symbols
- Colorscale: custom dark — deep blue (low) → black (zero) → deep red (high)
- Annotation strip above showing dose class per sample column

### Summary Stats
Below charts: `443 genes at FDR < 0.05` | `Top gene: DDB2 (p=1.02e-10)` | `Known markers confirmed ✓`

---

## Tab 4: ML Results

### Hero Metric — the F1 score
Large centered display:
```
MEAN MACRO F1
0.84 ± 0.13
10-fold Leave-One-Donor-Out Cross-Validation
Random Forest | 150 DE genes per fold | Zero data leakage
```
Number animates up with react-countup. The ± 0.13 is shown in text-secondary.

### Per-Fold F1 Bar Chart
Recharts bar chart — 10 bars, one per fold:
- Bars in accent-blue, with the worst fold (0.73) slightly dimmed, best fold (1.0) in accent-primary
- Horizontal reference line at 0.84 (mean)
- Horizontal reference line at 0.20 (random chance for 5-class) in text-tertiary dashed
- Animate bars growing up on mount

### 5-class vs 4-class Comparison
Two metric cards side by side:
```
5-Class Prediction          4-Class (High Dose Merged)
F1 = 0.84 ± 0.13           F1 = 0.9641
Full dose discrimination    Biological saturation limit
```
With explanatory text: "The confusion between 5.0 and 8.0 Gy is irreducible — it reflects transcriptomic saturation at high doses in the Agilent microarray platform, not a modeling failure."

### Confusion Matrix
Plotly heatmap — 5×5:
- Colorscale: 0 = near-black, high = accent-primary
- Axis labels: 0.0, 0.5, 2.0, 5.0, 8.0 Gy
- Diagonal should be clearly dominant
- Annotation showing perfect scores for 0, 0.5, 2 Gy

### Permutation Test
Two-panel section:
- **Left:** Histogram of null distribution (1000 permuted F1 scores) in Recharts — bars in text-tertiary, vertical line marking observed F1 = 0.84 in accent-primary with label
- **Right:** Result card: `p < 0.001` in large accent-primary text, `0 of 500 permutations exceeded observed F1`, explanation of what this means

### Model Selection
Simple donut or bar: `Random Forest: 10/10 folds` — RF won every fold's nested GridSearch.

---

## Tab 5: Interpretation

### SHAP Bar Chart
Horizontal bar chart — top 20 genes by mean absolute SHAP:
- Bars in accent-primary gradient
- Gene names on Y axis in DM Mono
- Sorted descending
- Animate bars extending left-to-right on viewport entry
- Hover: show mean |SHAP| value

### Gene Vote Heatmap
Plotly heatmap — consensus genes × folds:
- Shows which genes were selected in which folds
- Color: selected (accent-primary) / not selected (bg-card)
- Genes sorted by vote count descending
- Title: "Feature Stability Across LODO Folds — Jaccard Similarity: 0.66"

### Pathway Enrichment
Two sections clearly labeled:

**Confirmatory Findings** (labeled with ✓ EXPECTED):
- p53 Signaling — p=2.74e-12
- G1 DNA Damage Checkpoint — p=8.78e-6
- DNA Damage Response via p53 — p=2.12e-5
- Cell Cycle — p=2.67e-3
- Apoptosis — p=2.97e-3

Displayed as horizontal bars with -log10(p) as width, in accent-blue.

**Novel / Non-Canonical Findings** (labeled with ★ NOTEWORTHY):
- NF-κB Signaling — p=6.61e-3 — annotated: "Secondary inflammatory cascade post-DNA damage"
- UV Response — p=1.22e-4 — annotated: "Shared NER pathway components (DDB2, XPC)"
- Cytokine-cytokine receptor — p=4.59e-3 — annotated: "Immune activation signature"

Displayed in accent-secondary color.

**Artifact (clearly labeled)**:
- EBV Infection — annotated: "Immune gene overlap artifact — not a radiation finding"
In text-tertiary, visually de-emphasized.

### Biology Summary Card
A prose card at the bottom:
> "The model learned radiation biology, not dataset artifacts. p53 signaling emerges as the dominant pathway (p=10⁻¹²), with DDB2, FDXR, and CDKN1A as the highest-impact features — all internationally recognized core components of the human DNA damage response network. The NF-κB finding represents a secondary inflammatory signature consistent with immune activation following genotoxic stress."

---

## Tab 6: Space Simulator

### Disclaimer Banner
Persistent amber banner at top — cannot be dismissed:
```
⚠ HEURISTIC MODEL — All outputs are estimates based on simplified physics.
Beer-Lambert shielding does not model nuclear fragmentation.
Risk index is not an ICRP or NASA NSCR model. Do not use for mission planning.
```
Style: amber/warning background, DM Mono text, small but unmissable.

### Mission Configuration Panel
Left panel (40% width):

**Environment Selector** — four cards in a 2×2 grid:
- LEO, Lunar Surface, Mars Transit, Deep Space
- Each with a small icon (ISS, moon, mars, stars)
- Selected: accent-primary border + subtle glow
- Hover: border brightens

**Duration Slider**
- Range: 30 to 730 days
- Label: `MISSION DURATION: {n} DAYS`
- Tick marks at 180 (Mars transit), 365 (1 year), 548 (ISS record)
- Custom styled slider thumb in accent-primary

**Shielding Material** — segmented control:
`Aluminum | Polyethylene | Water`

**Shielding Thickness Slider**
- Range: 1 to 30 g/cm²
- Label: `SHIELDING: {n} g/cm²`
- Reference line at 10 g/cm² (standard spacecraft)

All controls read from the pre-computed `simulator_lookup.json` — no computation in the browser. On any control change, filter the lookup table and update results instantly.

### Results Panel
Right panel (60% width):

Three large metric displays, updating instantly on control change:
```
ABSORBED DOSE          AVG LET              RISK INDEX
X.XX Gy               X.XX keV/μm          X.XXe-X
Absorbed radiation     Stopping power        Heuristic index
```
Numbers animate with a subtle transition when they change (not a full count-up, just a smooth crossfade).

Below: a dose context bar showing where this dose falls relative to known reference points:
```
|----●----|---------|---------|---------|
0        0.5       2.0       5.0       8.0 Gy
         ↑
    Your mission
```
With labels: "Background (1yr)", "Chest X-ray", "CT Scan", "Radiation therapy" etc. at relevant Gy values.

### Environment Comparison Table
A styled table showing all four environments at the current duration and shielding:
```
Environment    Dose (Gy)    LET (keV/μm)    Risk Index    vs LEO
LEO            X.XX         X.XX            X.XXe-X       1×
Lunar Surface  X.XX         X.XX            X.XXe-X       Xx
Mars Transit   X.XX         X.XX            X.XXe-X       Xx
Deep Space     X.XX         X.XX            X.XXe-X       Xx
```
Selected environment row highlighted. "vs LEO" column shows relative multiplier in accent-primary.

### The Bridge Section
Separated by a thin rule. Title: `TRANSCRIPTOMIC PREDICTION`

```
Tool 2 simulated dose → Tool 1 ML classifier

Simulated Dose:    0.55 Gy
Nearest Class:     0.5 Gy
Ensemble Vote:     100% (10/10 folds)
```

Prose explanation: "If a crew member were exposed to this simulated dose, our transcriptomic biodosimetry classifier — trained on irradiated human blood samples — would assign dose class 0.5 Gy with 100% confidence across all 10 LODO validation folds."

The dose class mapping shown as a visual scale with the predicted class highlighted.

---

## Build & Deploy Instructions

### Local Development
```bash
cd icarus-frontend
npm run dev
# Opens at localhost:5173
```

### Production Build
```bash
npm run build
# Outputs to dist/
```

### Deploy to Vercel
```bash
# Option 1: Vercel CLI
npm i -g vercel
vercel --prod

# Option 2: GitHub integration
# Push to GitHub, connect repo in Vercel dashboard
# Vercel auto-detects Vite, builds and deploys automatically
# Every git push triggers a new deployment
```

### Environment Variables on Vercel
In Vercel dashboard → Settings → Environment Variables:
```
VITE_APP_NAME = Project Icarus
```

---

## Build Order for the Agent

Execute in this exact order. Show output and wait for approval at each step.

1. Run `export_frontend_data.py` — confirm all JSON files generated in `public/data/`
2. Initialize Vite React app, install all dependencies
3. Set up `index.css` with all CSS variables, grain texture, global font imports
4. Build `Navigation.jsx` — show screenshot or describe rendered output
5. Build `MissionControl.jsx` — hero section first, then stats bar, then explainer cards
6. Build shared UI components: `MetricCard`, `SectionHeader`, `DisclaimerBanner`
7. Build chart components one by one: `VolcanoPlot`, `ConfusionMatrix`, `PermutationHistogram`, `ShapPlot`
8. Build `TheData.jsx`
9. Build `Expression.jsx`
10. Build `MLResults.jsx`
11. Build `Interpretation.jsx`
12. Build `Simulator.jsx` — the most complex tab, build controls first then results panel then bridge
13. Wire routing in `App.jsx`
14. Run `npm run build` — fix any errors
15. Initialize GitHub repo and push
16. Deploy to Vercel — share the URL

---

## Quality Gates

Before calling any tab complete:
- [ ] No console errors
- [ ] Animations play correctly on first load
- [ ] All data loads from JSON (no hardcoded values except reference annotations)
- [ ] Responsive at 1280px, 1440px, 1920px desktop widths
- [ ] Disclaimer banner visible on Simulator tab — cannot be missed
- [ ] `npm run build` passes with no errors

---

## The One Thing That Must Be Unforgettable

The particle field on the Mission Control hero — cosmic rays slowly drifting across a black void, occasionally pulsing brighter as HZE particles. This is the visual that connects the mythology (Icarus, the sun) to the science (high-energy particle radiation). Every other design decision serves this moment. Make it exceptional.
