import { motion } from 'framer-motion';

const SectionHeader = ({ title, subtitle, icon: Icon }) => {
  return (
    <motion.div 
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="mb-8 border-b border-border pb-4"
    >
      <div className="flex items-center gap-3 mb-2">
        {Icon && <Icon className="w-6 h-6 text-accent-primary" />}
        <h2 className="text-2xl font-display tracking-wide text-text-primary uppercase">
          {title}
        </h2>
      </div>
      {subtitle && (
        <p className="text-text-secondary font-ui text-sm max-w-3xl leading-relaxed">
          {subtitle}
        </p>
      )}
    </motion.div>
  );
};

export default SectionHeader;
