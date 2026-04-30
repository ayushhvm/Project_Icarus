import { motion } from 'framer-motion';
import Navigation from './Navigation';

const PageShell = ({ children }) => {
  return (
    <div className="min-h-screen bg-bg-primary text-text-primary flex flex-col">
      <Navigation />
      
      {/* Page Content with framer-motion transition */}
      <motion.main 
        className="flex-1 pt-24 pb-16 px-6 max-w-7xl mx-auto w-full"
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -10 }}
        transition={{ duration: 0.3, ease: 'easeOut' }}
      >
        {children}
      </motion.main>

      {/* Standard Footer */}
      <footer className="border-t border-border mt-auto">
        <div className="max-w-7xl mx-auto px-6 py-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2 opacity-50">
            <span className="text-accent-primary font-display">⊙</span>
            <span className="font-display italic tracking-widest text-sm">ICARUS</span>
          </div>
          <p className="text-text-secondary text-xs font-ui">
            Transcriptomic Biodosimetry & Space Radiation Simulator
          </p>
        </div>
      </footer>
    </div>
  );
};

export default PageShell;
