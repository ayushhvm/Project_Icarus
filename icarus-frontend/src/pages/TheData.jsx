import { motion } from 'framer-motion';
import SectionHeader from '../components/SectionHeader';
import PCAPlot from '../components/charts/PCAPlot';
import { Database, Activity, Clock, Users } from 'lucide-react';

const TheData = () => {
  return (
    <div className="flex flex-col gap-16 pb-20 pt-6 animate-fade-in">
      {/* Introduction */}
      <section>
        <SectionHeader 
          title="Transcriptomic Dataset" 
          subtitle="Project Icarus uses ex-vivo irradiated human peripheral blood samples to identify robust gene expression signatures of radiation exposure." 
          icon={Database} 
        />
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-8">
          <div className="bg-bg-card border border-border p-6 rounded-lg flex items-start gap-4">
            <Users className="w-6 h-6 text-accent-primary shrink-0 mt-1" />
            <div>
              <div className="text-xl font-body text-text-primary mb-1">5 Healthy Donors</div>
              <div className="text-sm font-ui text-text-tertiary">Peripheral blood samples</div>
            </div>
          </div>
          
          <div className="bg-bg-card border border-border p-6 rounded-lg flex items-start gap-4">
            <Activity className="w-6 h-6 text-accent-secondary shrink-0 mt-1" />
            <div>
              <div className="text-xl font-body text-text-primary mb-1">5 Dose Points</div>
              <div className="text-sm font-ui text-text-tertiary">0, 0.1, 0.5, 2, and 8 Gy</div>
            </div>
          </div>
          
          <div className="bg-bg-card border border-border p-6 rounded-lg flex items-start gap-4">
            <Clock className="w-6 h-6 text-accent-primary shrink-0 mt-1" />
            <div>
              <div className="text-xl font-body text-text-primary mb-1">2 Timepoints</div>
              <div className="text-sm font-ui text-text-tertiary">6 and 24 hours post-exposure</div>
            </div>
          </div>
          
          <div className="bg-bg-card border border-border p-6 rounded-lg flex items-start gap-4">
            <Database className="w-6 h-6 text-accent-secondary shrink-0 mt-1" />
            <div>
              <div className="text-xl font-body text-text-primary mb-1">41,000+ Probes</div>
              <div className="text-sm font-ui text-text-tertiary">Agilent Microarray (GSE89496)</div>
            </div>
          </div>
        </div>
      </section>

      {/* PCA Visualization */}
      <section>
        <SectionHeader 
          title="Global Variance (PCA)" 
          subtitle="Principal Component Analysis of the top 5,000 most variable genes. Observe how samples cluster heavily by Dose (especially at higher exposures) and Timepoint, indicating a strong, measurable biological response." 
        />
        
        <div className="bg-bg-secondary/30 border border-border rounded-xl p-4 md:p-6 mt-8">
          <div className="h-[600px] w-full">
            <PCAPlot />
          </div>
        </div>
      </section>

      {/* Experimental Design Note */}
      <section>
        <div className="bg-bg-card border-l-4 border-l-accent-primary p-6 rounded-r-lg">
          <h3 className="text-lg font-display text-text-primary mb-2">Leave-One-Donor-Out (LODO) Validation Strategy</h3>
          <p className="text-sm font-ui text-text-secondary leading-relaxed max-w-4xl">
            To ensure the machine learning model generalizes to new individuals (a critical requirement for astronauts), the data is split by donor rather than randomly. During training, the pipeline holds out an entire donor's 10 samples as the test set. The model is trained on the remaining 4 donors and evaluated. This is repeated 5 times (once per donor) to establish a rigorous, unbiased estimate of real-world performance.
          </p>
        </div>
      </section>
    </div>
  );
};

export default TheData;
