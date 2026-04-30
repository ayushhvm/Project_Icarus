import { motion } from 'framer-motion';

const LoadingState = ({ message = "Calibrating sensors..." }) => {
  return (
    <div className="w-full h-64 flex flex-col items-center justify-center gap-6">
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 4, ease: "linear" }}
        className="relative w-12 h-12 flex items-center justify-center"
      >
        <span className="text-3xl text-accent-primary font-display opacity-80">⊙</span>
        <motion.div 
          className="absolute inset-0 rounded-full border-t-2 border-accent-secondary"
          animate={{ rotate: -720 }}
          transition={{ repeat: Infinity, duration: 3, ease: "linear" }}
        />
      </motion.div>
      <motion.p 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ repeat: Infinity, duration: 1.5, repeatType: "reverse" }}
        className="font-ui text-sm text-text-secondary tracking-widest uppercase"
      >
        {message}
      </motion.p>
    </div>
  );
};

export default LoadingState;
