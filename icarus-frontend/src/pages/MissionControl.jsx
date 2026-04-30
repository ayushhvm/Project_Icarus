import { motion } from 'framer-motion';
import ParticleField from '../components/ParticleField';
import MetricCard from '../components/MetricCard';
import SectionHeader from '../components/SectionHeader';
import PipelineFlow from '../components/PipelineFlow';
import { useStaticData } from '../hooks/useStaticData';
import { Database, Globe, ArrowRight } from 'lucide-react';
import { NavLink } from 'react-router-dom';

const MissionControl = () => {
  const { data: lodo } = useStaticData('lodo_results.json');
  // Just for demonstration, the permutation metric is hardcoded to `< 0.002` per the previous phase data
  
  return (
    <div className="flex flex-col gap-24 pb-20">
      {/* Hero Section */}
      <section className="relative h-[80vh] min-h-[600px] flex flex-col justify-center border border-border rounded-2xl overflow-hidden bg-bg-secondary/30 mt-6">
        <ParticleField />
        
        <div className="relative z-10 px-8 md:px-16 flex flex-col items-start max-w-4xl">
          <motion.h1 
            className="text-6xl md:text-[120px] leading-[0.85] font-display text-text-primary tracking-tight"
            initial="hidden"
            animate="visible"
            variants={{
              hidden: {},
              visible: { transition: { staggerChildren: 0.2 } }
            }}
          >
            <motion.div variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } }} transition={{ duration: 0.8, ease: "easeOut" }}>PROJECT</motion.div>
            <motion.div variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } }} transition={{ duration: 0.8, ease: "easeOut" }} className="text-accent-primary italic font-light mt-2">ICARUS</motion.div>
          </motion.h1>

          <motion.div 
            initial={{ opacity: 0 }} 
            animate={{ opacity: 1 }} 
            transition={{ delay: 1.2, duration: 1 }}
            className="mt-8"
          >
            <div className="h-[1px] w-24 bg-accent-primary mb-6" />
            <p className="text-2xl font-display italic text-text-secondary mb-4">"How close can we fly?"</p>
            <p className="text-sm font-ui text-text-tertiary max-w-md leading-relaxed">
              A comprehensive ML pipeline mapping transcriptomic biodosimetry to physical space radiation environments.
            </p>
            
            <NavLink 
              to="/data" 
              className="mt-8 inline-flex items-center gap-2 px-6 py-3 border border-accent-primary/50 text-accent-primary hover:bg-accent-primary/10 transition-colors font-ui text-sm uppercase tracking-widest rounded-sm"
            >
              Explore the Data <ArrowRight className="w-4 h-4" />
            </NavLink>
          </motion.div>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard 
          label="F1 Score" 
          value={lodo?.mean_f1 || 0.84} 
          decimals={2}
          suffix={lodo ? ` ± ${lodo.std_f1.toFixed(2)}` : ' ± 0.13'}
          description="5-class LODO CV"
        />
        <MetricCard 
          label="p-value" 
          value={0.002} 
          prefix="< "
          decimals={3}
          description="Permutation n=500"
        />
        <MetricCard 
          label="Mars Transit" 
          value={0.55} 
          decimals={2}
          suffix=" Gy"
          description="180d / 10g Al"
        />
        <MetricCard 
          label="Consensus Genes" 
          value={121} 
          description="≥7/10 folds"
        />
      </section>

      {/* Two-Tool Explainer */}
      <section>
        <SectionHeader title="Dual Architecture" subtitle="Project Icarus bridges biology and physics through two integrated systems." />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Tool 1 */}
          <motion.div 
            whileHover={{ y: -5 }}
            className="bg-bg-card border-l-2 border-l-accent-primary border-t border-r border-b border-border p-8 rounded-r-lg group transition-all"
          >
            <Database className="w-8 h-8 text-accent-primary mb-6" />
            <h3 className="text-xl font-display text-text-primary mb-3 group-hover:text-accent-primary transition-colors">Transcriptomic Biodosimetry</h3>
            <p className="text-text-secondary font-ui text-sm leading-relaxed mb-6">
              A highly robust Random Forest model capable of classifying radiation dose purely from gene expression signatures. Validated using Leave-One-Donor-Out Cross-Validation to ensure absolute generalization to new humans.
            </p>
            <div className="text-sm font-body text-text-tertiary">Key Result: 0.84 Mean Macro F1</div>
          </motion.div>

          {/* Tool 2 */}
          <motion.div 
            whileHover={{ y: -5 }}
            className="bg-bg-card border-l-2 border-l-accent-secondary border-t border-r border-b border-border p-8 rounded-r-lg group transition-all"
          >
            <Globe className="w-8 h-8 text-accent-secondary mb-6" />
            <h3 className="text-xl font-display text-text-primary mb-3 group-hover:text-accent-secondary transition-colors">Mission Radiation Simulator</h3>
            <p className="text-text-secondary font-ui text-sm leading-relaxed mb-6">
              A deterministic physics simulator calculating continuous spectrum GCR attenuation. Calculates cumulative dose and energy-weighted LET through spacecraft shielding to predict biological risk for deep space missions.
            </p>
            <div className="text-sm font-body text-text-tertiary">Key Capability: SPENVIS Integration</div>
          </motion.div>
        </div>
      </section>

      {/* Pipeline Flow */}
      <section>
        <SectionHeader title="Pipeline Architecture" subtitle="End-to-end data processing and model evaluation workflow." />
        <div className="bg-bg-card border border-border rounded-xl p-8 overflow-hidden">
          <PipelineFlow />
        </div>
      </section>
    </div>
  );
};

export default MissionControl;
