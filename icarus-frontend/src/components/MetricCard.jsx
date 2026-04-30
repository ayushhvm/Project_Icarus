import { useState, useEffect } from 'react';
import { useInView } from 'react-intersection-observer';
import { motion } from 'framer-motion';

const MetricCard = ({ 
  label, 
  value, 
  prefix = '', 
  suffix = '', 
  decimals = 0, 
  duration = 2,
  description = null 
}) => {
  const { ref, inView } = useInView({
    triggerOnce: true,
    threshold: 0.1,
  });

  const [currentValue, setCurrentValue] = useState(0);

  useEffect(() => {
    if (!inView) return;
    
    let startTimestamp = null;
    const step = (timestamp) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / (duration * 1000), 1);
      // easeOutExpo
      const easeProgress = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress);
      setCurrentValue(easeProgress * value);
      if (progress < 1) {
        window.requestAnimationFrame(step);
      } else {
        setCurrentValue(value);
      }
    };
    window.requestAnimationFrame(step);
  }, [inView, value, duration]);

  const formattedValue = Number(currentValue).toLocaleString(undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  });

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 15 }}
      animate={inView ? { opacity: 1, y: 0 } : { opacity: 0, y: 15 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
      className="bg-bg-card hover:bg-bg-card-hover transition-colors duration-200 rounded-lg border border-border p-6 flex flex-col justify-between h-full"
    >
      <h3 className="text-text-secondary font-ui text-sm font-medium tracking-wide uppercase mb-3">
        {label}
      </h3>
      
      <div className="flex flex-col gap-1">
        <div 
          className="text-4xl font-body text-text-primary flex items-baseline drop-shadow-[0_0_8px_var(--accent-glow)]"
          style={{ textShadow: '0 0 12px var(--accent-glow)' }}
        >
          {prefix && <span className="text-2xl text-text-secondary mr-1">{prefix}</span>}
          
          {formattedValue}
          
          {suffix && <span className="text-xl text-text-secondary ml-1">{suffix}</span>}
        </div>
        
        {description && (
          <p className="text-text-tertiary text-xs mt-2 font-ui">{description}</p>
        )}
      </div>
    </motion.div>
  );
};

export default MetricCard;
