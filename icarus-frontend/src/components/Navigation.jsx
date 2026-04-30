import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { NavLink, useLocation } from 'react-router-dom';

const TABS = [
  { path: '/', label: 'Mission Control' },
  { path: '/data', label: 'Data' },
  { path: '/expression', label: 'Expression' },
  { path: '/ml-results', label: 'ML Results' },
  { path: '/interpretation', label: 'Interpretation' },
  { path: '/simulator', label: 'Simulator' }
];

const Navigation = () => {
  const [scrolled, setScrolled] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 20);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled 
          ? 'bg-bg-primary/80 backdrop-blur-md border-b border-border shadow-md' 
          : 'bg-transparent border-b border-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-2 cursor-pointer">
          <span className="text-accent-primary text-xl font-display">⊙</span>
          <span className="font-display italic font-light text-2xl tracking-widest text-text-primary">
            ICARUS
          </span>
        </div>

        {/* Tabs */}
        <nav className="hidden md:flex items-center gap-8 h-full">
          {TABS.map((tab) => {
            const isActive = location.pathname === tab.path;
            return (
              <NavLink
                key={tab.path}
                to={tab.path}
                className={`relative h-full flex items-center text-sm font-ui transition-colors duration-150 ${
                  isActive ? 'text-accent-primary' : 'text-text-secondary hover:text-text-primary'
                }`}
              >
                {tab.label}
                {isActive && (
                  <motion.div
                    layoutId="activeTabIndicator"
                    className="absolute bottom-0 left-0 right-0 h-[2px] bg-accent-primary"
                    transition={{ type: "spring", stiffness: 300, damping: 30 }}
                  />
                )}
              </NavLink>
            );
          })}
        </nav>
      </div>
    </header>
  );
};

export default Navigation;
