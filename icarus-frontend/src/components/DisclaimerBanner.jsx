import { motion } from 'framer-motion';

const DisclaimerBanner = ({ level = 'warning', children }) => {
  const styles = {
    warning: {
      bg: 'bg-warning/10',
      border: 'border-warning/30',
      text: 'text-warning',
      icon: '⚠'
    },
    danger: {
      bg: 'bg-danger/10',
      border: 'border-danger/30',
      text: 'text-danger',
      icon: '⊗'
    },
    info: {
      bg: 'bg-accent-blue/10',
      border: 'border-accent-blue/30',
      text: 'text-accent-blue',
      icon: 'ℹ'
    }
  };

  const config = styles[level] || styles.warning;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className={`flex items-start gap-3 p-4 rounded border ${config.bg} ${config.border} my-6`}
    >
      <span className={`text-lg font-display ${config.text} select-none`}>
        {config.icon}
      </span>
      <p className="text-sm font-ui text-text-secondary leading-relaxed pt-0.5">
        {children}
      </p>
    </motion.div>
  );
};

export default DisclaimerBanner;
