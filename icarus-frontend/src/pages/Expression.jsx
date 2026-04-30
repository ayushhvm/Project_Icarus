import { useState } from 'react';
import { motion } from 'framer-motion';
import SectionHeader from '../components/SectionHeader';
import VolcanoPlot from '../components/charts/VolcanoPlot';
import GeneHeatmap from '../components/charts/GeneHeatmap';
import MetricCard from '../components/MetricCard';
import { useStaticData } from '../hooks/useStaticData';
import { Settings2, GitPullRequest } from 'lucide-react';

const Expression = () => {
  const [activeFold, setActiveFold] = useState(1);
  const { data: deResults, loading: deLoading } = useStaticData('de_results.json');
  
  const totalGenes = deResults ? deResults.length : 0;
  const sigGenes = deResults ? deResults.filter(d => d.significant).length : 0;
  
  const folds = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

  return (
    <div className="flex flex-col gap-16 pb-20 pt-6 animate-fade-in">
      {/* Header and Fold Selector */}
      <section className="flex flex-col md:flex-row md:items-start justify-between gap-8">
        <div className="flex-1">
          <SectionHeader 
            title="Differential Expression" 
            subtitle="Analyze the transcriptomic response to radiation. The pipeline selects the most predictive biomarkers dynamically per cross-validation fold." 
            icon={GitPullRequest} 
          />
        </div>
        
        {/* Fold Selector */}
        <div className="bg-bg-card border border-border p-4 rounded-lg min-w-[280px]">
          <div className="flex items-center gap-2 mb-3 text-text-secondary font-ui text-sm uppercase tracking-wide">
            <Settings2 className="w-4 h-4" /> CV Fold Selector
          </div>
          <div className="flex flex-wrap gap-2">
            {folds.map(fold => (
              <button
                key={fold}
                onClick={() => setActiveFold(fold)}
                disabled={fold !== 1} // Demo currently only has Fold 1 exported
                className={`w-10 h-10 rounded font-ui text-sm flex items-center justify-center transition-colors ${
                  activeFold === fold 
                    ? 'bg-accent-primary text-bg-primary font-bold shadow-[0_0_10px_var(--accent-glow)]' 
                    : fold === 1 
                      ? 'bg-bg-secondary text-text-secondary hover:text-text-primary hover:border hover:border-border cursor-pointer'
                      : 'bg-bg-secondary/30 text-text-tertiary cursor-not-allowed opacity-50'
                }`}
              >
                F{fold}
              </button>
            ))}
          </div>
          <p className="text-xs text-text-tertiary font-ui mt-3">
            Showing biomarkers extracted when Donor 01 is held out.
          </p>
        </div>
      </section>

      {/* Summary Stats Bar */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard 
          label="Total Assayed" 
          value={totalGenes} 
          description="Genes surviving QC"
          duration={1.5}
        />
        <MetricCard 
          label="Significant DEGs" 
          value={sigGenes} 
          description="FDR q < 0.05"
          duration={1.5}
        />
        <MetricCard 
          label="Downselected" 
          value={150} 
          description="Features passed to Random Forest"
          duration={1.5}
        />
        <MetricCard 
          label="FDR Threshold" 
          value={0.05} 
          decimals={2}
          prefix="< "
          description="Benjamini-Hochberg"
          duration={1.5}
        />
      </section>

      {/* Volcano Plot */}
      <section>
        <SectionHeader 
          title="Significance Landscape (Volcano Plot)" 
          subtitle="Visualizing the magnitude (Log2 Fold Change) against statistical significance (-Log10 FDR). Genes highlighted in orange passed the FDR < 0.05 threshold." 
        />
        <div className="mt-6">
          <VolcanoPlot />
        </div>
      </section>

      {/* Gene Heatmap */}
      <section>
        <SectionHeader 
          title="Top 30 Predictive Signatures" 
          subtitle="Z-scored expression matrix of the highest-ranked predictive genes across all 50 samples. Notice the clear dose-dependent upregulation in key canonical markers like DDB2 and FDXR." 
        />
        <div className="mt-6">
          <GeneHeatmap />
        </div>
      </section>
    </div>
  );
};

export default Expression;
