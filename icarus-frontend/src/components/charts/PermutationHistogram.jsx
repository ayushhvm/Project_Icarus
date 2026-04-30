import { AreaChart, Area, XAxis, YAxis, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip as RechartsTooltip } from 'recharts';
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-bg-secondary border border-border p-2 rounded shadow-lg">
        <p className="text-text-secondary font-ui text-xs">F1: {payload[0].payload.x.toFixed(3)}</p>
        <p className="text-text-primary font-body text-sm">Count: {payload[0].value}</p>
      </div>
    );
  }
  return null;
};

const PermutationHistogram = () => {
  const { data, loading, error } = useStaticData('permutation_results.json');

  if (loading) return <LoadingState message="Simulating null distribution..." />;
  if (error || !data) return <div className="text-danger">Error loading permutation data</div>;

  // We need to bin the null distribution values
  const numBins = 20;
  const values = data.null_f1_distribution;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const binWidth = (max - min) / numBins;

  const bins = Array.from({ length: numBins }, (_, i) => ({
    x: min + (i * binWidth) + (binWidth / 2),
    count: 0
  }));

  values.forEach(v => {
    const binIndex = Math.min(Math.floor((v - min) / binWidth), numBins - 1);
    bins[binIndex].count += 1;
  });


  return (
    <div className="w-full h-[300px]">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={bins} margin={{ top: 20, right: 30, left: 0, bottom: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f1f1f" vertical={false} />
          <XAxis 
            dataKey="x" 
            tickFormatter={(val) => val.toFixed(2)}
            type="number"
            domain={['dataMin', 1.0]} // Extend domain to 1.0 to show the true F1
            tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Mono", monospace' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
          />
          <YAxis 
            tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Mono", monospace' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
          />
          <RechartsTooltip content={<CustomTooltip />} />
          
          {/* The true observation reference line */}
          <ReferenceLine 
            x={data.observed_f1} 
            stroke="#e8624a" 
            strokeWidth={2}
            label={{ position: 'top', value: `True F1 = ${data.observed_f1.toFixed(3)}\n${data.p_value_label}`, fill: '#e8624a', fontSize: 12, fontFamily: '"DM Sans", sans-serif' }} 
          />
          
          <Area 
            type="monotone" 
            dataKey="count" 
            stroke="#4a8fe8" 
            fill="rgba(74, 143, 232, 0.2)" 
            strokeWidth={2}
            animationDuration={1500}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};

export default PermutationHistogram;
