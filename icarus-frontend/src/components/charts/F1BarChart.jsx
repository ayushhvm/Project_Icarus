import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ReferenceLine, ResponsiveContainer, Cell } from 'recharts';
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-bg-secondary border border-border p-3 rounded shadow-lg">
        <p className="text-text-secondary font-ui text-xs mb-1">{payload[0].payload.fold}</p>
        <p className="text-accent-primary font-body text-lg">{payload[0].value.toFixed(4)}</p>
      </div>
    );
  }
  return null;
};

const F1BarChart = () => {
  const { data, loading, error } = useStaticData('lodo_results.json');

  if (loading) return <LoadingState message="Loading CV metrics..." />;
  if (error || !data) return <div className="text-danger">Error loading ML results</div>;

  const chartData = data.fold_f1.map((f1, i) => ({
    fold: `Fold ${i + 1}`,
    f1: Number(f1.toFixed(4))
  }));

  const maxF1 = Math.max(...chartData.map(d => d.f1));
  const minF1 = Math.min(...chartData.map(d => d.f1));
  const meanF1 = data.mean_f1;


  return (
    <div className="w-full h-[400px]">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f1f1f" vertical={false} />
          <XAxis 
            dataKey="fold" 
            tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Sans", sans-serif' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
          />
          <YAxis 
            domain={[0, 1]} 
            tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Mono", monospace' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
          />
          <RechartsTooltip content={<CustomTooltip />} cursor={{ fill: '#141414' }} />
          
          <ReferenceLine y={0.20} stroke="#8a8580" strokeDasharray="3 3" label={{ position: 'top', value: 'Random Chance (0.2)', fill: '#8a8580', fontSize: 10 }} />
          <ReferenceLine y={meanF1} stroke="#c4956a" strokeDasharray="3 3" label={{ position: 'bottom', value: `Mean: ${meanF1.toFixed(2)}`, fill: '#c4956a', fontSize: 10 }} />
          
          <Bar dataKey="f1" radius={[4, 4, 0, 0]} animationDuration={1500}>
            {chartData.map((entry, index) => {
              let fill = '#4a8fe8'; // accent-blue
              if (entry.f1 === maxF1) fill = '#e8624a'; // accent-primary
              else if (entry.f1 === minF1) fill = '#2a5a9c'; // dimmed blue
              return <Cell key={`cell-${index}`} fill={fill} />;
            })}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default F1BarChart;
