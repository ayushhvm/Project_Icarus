import { useInView } from 'react-intersection-observer';
import { motion } from 'framer-motion';

const nodes = [
  { id: 1, label: 'GEO Data', sub: '50 Samples' },
  { id: 2, label: 'LODO CV', sub: '10 Folds' },
  { id: 3, label: 'DE Selection', sub: 'Top 150 Genes' },
  { id: 4, label: 'Random Forest', sub: '5-class model' },
  { id: 5, label: 'SHAP', sub: 'Importances' },
  { id: 6, label: 'Pathway Enrichment', sub: 'GSEA' }
];

const PipelineFlow = () => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });

  return (
    <div className="w-full py-12 overflow-x-auto" ref={ref}>
      <div className="min-w-max flex items-center justify-between relative px-4">
        {/* The background dashed line */}
        <div className="absolute left-16 right-16 top-2 h-[2px] border-t-2 border-dashed border-border-accent z-0" />
        
        {/* The animated fill line */}
        <motion.div 
          className="absolute left-16 top-2 h-[2px] border-t-2 border-solid border-accent-primary z-0 origin-left"
          initial={{ scaleX: 0 }}
          animate={inView ? { scaleX: 1 } : { scaleX: 0 }}
          transition={{ duration: 1.5, ease: "easeInOut", delay: 0.2 }}
          style={{ right: '4rem' }}
        />

        {/* Nodes */}
        {nodes.map((node, i) => (
          <motion.div 
            key={node.id}
            initial={{ opacity: 0, y: 20 }}
            animate={inView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
            transition={{ duration: 0.4, delay: 0.1 + (i * 0.2) }}
            className="relative z-10 flex flex-col items-center gap-4 w-32"
          >
            <div className="w-4 h-4 rounded-full bg-bg-primary border-2 border-accent-primary drop-shadow-[0_0_8px_var(--accent-glow)]" />
            <div className="text-center mt-2">
              <div className="text-sm font-ui font-bold text-text-primary mb-1">{node.label}</div>
              <div className="text-xs font-ui text-text-tertiary">{node.sub}</div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
};

export default PipelineFlow;
