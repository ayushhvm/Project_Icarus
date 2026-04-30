import { Routes, Route, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import PageShell from './components/PageShell';
import MissionControl from './pages/MissionControl';
import TheData from './pages/TheData';
import Expression from './pages/Expression';
import MLResults from './pages/MLResults';
import Interpretation from './pages/Interpretation';
import Simulator from './pages/Simulator';

// Placeholder components for routes
const Placeholder = ({ title }) => (
  <div className="space-y-4">
    <h1 className="text-4xl font-display text-accent-primary">{title}</h1>
    <p className="text-text-secondary h-[200vh]">Scroll down to see the navbar effect.</p>
  </div>
);

function App() {
  const location = useLocation();

  return (
    <PageShell>
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={<MissionControl />} />
          <Route path="/data" element={<TheData />} />
          <Route path="/expression" element={<Expression />} />
          <Route path="/ml-results" element={<MLResults />} />
          <Route path="/interpretation" element={<Interpretation />} />
          <Route path="/simulator" element={<Simulator />} />
        </Routes>
      </AnimatePresence>
    </PageShell>
  );
}

export default App;
