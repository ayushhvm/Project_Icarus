import { useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Tooltip as RechartsTooltip, Cell } from 'recharts';
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const d = payload[0].payload;
    return (
      <div className="bg-bg-secondary border border-border p-3 rounded shadow-lg max-w-[300px]">
        <p className="text-text-primary font-ui font-bold mb-1">{d.pathway}</p>
        <p className="text-text-secondary font-body text-xs mb-1">
          p-value: <span className="text-accent-secondary">{d.pval.toExponential(2)}</span>
        </p>
        <p className="text-text-tertiary font-ui text-xs">
          Overlap: {d.overlap}
        </p>
      </div>
    );
  }
  return null;
};

const PathwayChart = () => {
  const { data, loading, error } = useStaticData('pathway_enrichment.json');
  const [view, setView] = useState('confirmatory'); // 'confirmatory' or 'non_canonical'

  if (loading) return <LoadingState message="Mapping pathways..." />;
  if (error || !data) return <div className="text-danger">Error loading pathways</div>;

  const chartData = data[view] || [];
  
  // Convert p-values to -log10 for visualization, reverse to show top at top
  const formattedData = [...chartData]
    .sort((a, b) => a.pval - b.pval)
    .slice(0, 15) // top 15
    .reverse()
    .map(d => ({
      ...d,
      negLogP: -Math.log10(d.pval),
      shortName: d.pathway.length > 35 ? d.pathway.substring(0, 35) + '...' : d.pathway
    }));


  return (
    <div className="w-full flex flex-col h-[500px]">
      <div className="flex gap-2 mb-4">
        <button 
          onClick={() => setView('confirmatory')}
          className={`px-4 py-1.5 text-sm font-ui border transition-colors ${view === 'confirmatory' ? 'border-accent-primary text-accent-primary bg-accent-primary/10' : 'border-border text-text-secondary bg-transparent hover:text-text-primary'}`}
        >
          Canonical Pathways
        </button>
        <button 
          onClick={() => setView('non_canonical')}
          className={`px-4 py-1.5 text-sm font-ui border transition-colors ${view === 'non_canonical' ? 'border-accent-secondary text-accent-secondary bg-accent-secondary/10' : 'border-border text-text-secondary bg-transparent hover:text-text-primary'}`}
        >
          Novel Discoveries
        </button>
      </div>

      <div className="flex-1 min-h-0">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart 
            data={formattedData} 
            layout="vertical"
            margin={{ top: 0, right: 30, left: 10, bottom: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#1f1f1f" horizontal={false} />
            <XAxis 
              type="number"
              domain={[0, 'dataMax']}
              tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Mono", monospace' }}
              tickFormatter={(value) => value.toFixed(1)}
              axisLine={{ stroke: '#2a2a2a' }}
              tickLine={false}
              name="-log10(p-value)"
            />
            <YAxis 
              dataKey="shortName" 
              type="category"
              tick={{ fill: '#f0ede8', fontSize: 11, fontFamily: '"DM Sans", sans-serif' }}
              axisLine={{ stroke: '#2a2a2a' }}
              tickLine={false}
              width={200}
            />
            <RechartsTooltip content={<CustomTooltip />} cursor={{ fill: '#141414' }} />
            
            <Bar dataKey="negLogP" radius={[0, 4, 4, 0]} animationDuration={1000} key={view}>
              {formattedData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={view === 'confirmatory' ? '#e8624a' : '#c4956a'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default PathwayChart;
