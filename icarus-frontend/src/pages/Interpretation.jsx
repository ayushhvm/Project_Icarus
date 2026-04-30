import { motion } from 'framer-motion';
import SectionHeader from '../components/SectionHeader';
import SHAPChart from '../components/charts/SHAPChart';
import PathwayChart from '../components/charts/PathwayChart';
import { Microscope, Network } from 'lucide-react';

const Interpretation = () => {
  return (
    <div className="flex flex-col gap-20 pb-20 pt-6 animate-fade-in">
      {/* SHAP Values */}
      <section>
        <SectionHeader 
          title="Feature Importance (SHAP)" 
          subtitle="Shapley Additive Explanations reveal exactly which genes the Random Forest relies on to make predictions. Features are ranked by their global mean absolute SHAP value across all samples."
          icon={Microscope}
        />
        <div className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 bg-bg-secondary/20 p-6 rounded-xl border border-border">
            <SHAPChart />
          </div>
          <div className="flex flex-col gap-6">
            <div className="bg-bg-card p-6 rounded-lg border-l-4 border-l-accent-primary border-t border-r border-b border-border shadow-md">
              <h3 className="text-lg font-display text-text-primary mb-2">Canonical Markers Dominate</h3>
              <p className="text-sm font-ui text-text-secondary leading-relaxed">
                The machine learning model autonomously independently discovers known canonical radiation response genes. 
                <span className="text-accent-primary font-medium"> DDB2</span> and <span className="text-accent-primary font-medium">FDXR</span> consistently emerge as the most powerful predictive features.
              </p>
            </div>
            <div className="bg-bg-card p-6 rounded-lg border-l-4 border-l-accent-secondary border-t border-r border-b border-border shadow-md">
              <h3 className="text-lg font-display text-text-primary mb-2">Non-linear Feature Utilization</h3>
              <p className="text-sm font-ui text-text-secondary leading-relaxed">
                Unlike simple linear regression, the Random Forest can utilize genes that only activate at specific dose thresholds or timepoints, allowing for highly accurate continuous-spectrum classification.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Pathway Enrichment */}
      <section>
        <SectionHeader 
          title="Pathway Enrichment Analysis" 
          subtitle="To understand the functional biology of the predictive signature, the selected biomarkers were mapped to the KEGG pathway database."
          icon={Network}
        />
        <div className="mt-8 grid grid-cols-1 lg:grid-cols-4 gap-8">
          <div className="lg:col-span-1 flex flex-col gap-6 order-2 lg:order-1">
            <div className="bg-bg-card p-6 rounded-lg border border-border shadow-md">
              <h3 className="text-lg font-display text-text-primary mb-2">p53 Signaling Network</h3>
              <p className="text-sm font-ui text-text-secondary leading-relaxed">
                The massive overrepresentation of the p53 signaling pathway perfectly aligns with known radiation biology. p53 is the "guardian of the genome", orchestrating the cellular response to double-strand DNA breaks induced by ionizing radiation.
              </p>
            </div>
            <div className="bg-bg-card p-6 rounded-lg border border-border shadow-md">
              <h3 className="text-lg font-display text-text-primary mb-2">Apoptosis & Cell Cycle</h3>
              <p className="text-sm font-ui text-text-secondary leading-relaxed">
                Secondary pathways like Apoptosis and Cell Cycle reveal the downstream physiological consequences of the exposure, providing a direct link between the physical dose and the biological risk of tissue degradation.
              </p>
            </div>
          </div>
          <div className="lg:col-span-3 bg-bg-secondary/20 p-6 rounded-xl border border-border order-1 lg:order-2">
            <PathwayChart />
          </div>
        </div>
      </section>
    </div>
  );
};

export default Interpretation;
