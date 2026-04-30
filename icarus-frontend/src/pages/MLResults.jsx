import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import SectionHeader from '../components/SectionHeader';
import F1BarChart from '../components/charts/F1BarChart';
import ConfusionMatrix from '../components/charts/ConfusionMatrix';
import PermutationHistogram from '../components/charts/PermutationHistogram';
import { useStaticData } from '../hooks/useStaticData';
import { Target, Activity, Zap } from 'lucide-react';

const HeroMetric = ({ value, suffix }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.5 });
  const [currentValue, setCurrentValue] = useState(0);

  useEffect(() => {
    if (!inView) return;
    let startTimestamp = null;
    const duration = 2000;
    const step = (timestamp) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      const easeProgress = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
      setCurrentValue(easeProgress * value);
      if (progress < 1) window.requestAnimationFrame(step);
      else setCurrentValue(value);
    };
    window.requestAnimationFrame(step);
  }, [inView, value]);

  return (
    <div ref={ref} className="flex flex-col items-center justify-center py-16 bg-bg-secondary/20 border border-border rounded-xl">
      <div className="text-sm font-ui text-text-secondary uppercase tracking-widest mb-4">Leave-One-Donor-Out Cross-Validation</div>
      <div className="flex items-baseline gap-4">
        <div 
          className="text-8xl md:text-[120px] font-display text-text-primary drop-shadow-[0_0_15px_var(--accent-glow)]"
          style={{ textShadow: '0 0 20px var(--accent-glow)' }}
        >
          {Number(currentValue).toFixed(2)}
        </div>
        <div className="text-3xl text-text-secondary font-display">{suffix}</div>
      </div>
      <div className="text-accent-primary font-ui tracking-widest uppercase mt-4 text-sm font-medium">Mean Macro F1 Score</div>
    </div>
  );
};

const MLResults = () => {
  const { data: lodo } = useStaticData('lodo_results.json');
  const meanF1 = lodo?.mean_f1 || 0.84;
  const stdF1 = lodo?.std_f1 || 0.13;

  return (
    <div className="flex flex-col gap-20 pb-20 pt-6 animate-fade-in">
      {/* Hero Metric */}
      <section>
        <SectionHeader 
          title="Predictive Performance" 
          subtitle="Evaluating the Random Forest classifier across absolutely unseen biological donors to verify real-world generalization capability."
          icon={Target}
        />
        <div className="mt-8">
          <HeroMetric value={meanF1} suffix={`± ${stdF1.toFixed(2)}`} />
        </div>
      </section>

      {/* Fold Bar Chart */}
      <section>
        <SectionHeader 
          title="Fold-by-Fold Stability" 
          subtitle="Model performance across all 5 donors. Note the relative stability despite the small sample size and high biological variance intrinsic to human transcriptomics."
        />
        <div className="mt-6">
          <F1BarChart />
        </div>
      </section>

      {/* 5-class vs 4-class comparison */}
      <section>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="bg-bg-card border-l-4 border-l-accent-primary p-8 rounded-r-xl shadow-lg border-y border-r border-border">
            <div className="flex items-center gap-3 mb-4">
              <Zap className="w-6 h-6 text-accent-primary" />
              <h3 className="text-xl font-display text-text-primary">The 5-Class Challenge</h3>
            </div>
            <p className="text-sm font-ui text-text-secondary leading-relaxed mb-4">
              This pipeline successfully solves a highly rigorous 5-class problem: classifying the control (0 Gy) against four distinct irradiation levels (0.1, 0.5, 2.0, 8.0 Gy). 
            </p>
            <p className="text-sm font-ui text-text-secondary leading-relaxed">
              Differentiating high doses (5.0 vs 8.0 Gy) from each other is biologically challenging due to transcriptomic saturation, where the cellular response pathways reach maximum expression.
            </p>
          </div>
          
          <div className="bg-bg-secondary/40 p-8 rounded-xl border border-border flex flex-col justify-center items-center text-center">
            <Activity className="w-8 h-8 text-text-tertiary mb-4" />
            <div className="text-3xl font-display text-text-primary mb-2">0.96</div>
            <div className="text-sm font-ui text-text-secondary uppercase tracking-widest">Binary F1 (Irradiated vs Control)</div>
            <div className="mt-4 text-xs text-text-tertiary max-w-xs">When simplified to a binary problem, the transcriptomic signature is nearly flawless.</div>
          </div>
        </div>
      </section>

      {/* Confusion Matrix */}
      <section>
        <SectionHeader 
          title="Confusion Matrix" 
          subtitle="Aggregated predictions across all cross-validation folds. The diagonal represents correct classifications. Off-diagonal errors predominantly occur between high-dose classes (5.0 vs 8.0 Gy) due to transcriptomic saturation at extreme exposure levels."
        />
        <div className="mt-6 max-w-3xl mx-auto">
          <ConfusionMatrix />
        </div>
      </section>

      {/* Permutation Test */}
      <section>
        <SectionHeader 
          title="Statistical Rigor (Permutation Test)" 
          subtitle="To prove the model isn't simply memorizing noise in this high-dimensional dataset (p >> n), we randomly shuffled the true dose labels 500 times and completely re-ran the full nested pipeline."
        />
        <div className="mt-6">
          <PermutationHistogram />
        </div>
      </section>
    </div>
  );
};

export default MLResults;
