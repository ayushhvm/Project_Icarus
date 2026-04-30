import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Cell, Tooltip as RechartsTooltip } from 'recharts';
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const CustomTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <div className="bg-bg-secondary border border-border p-3 rounded shadow-lg">
        <p className="text-text-primary font-ui font-bold mb-1">{data.gene}</p>
        <p className="text-text-secondary font-body text-xs mb-1">
          Mean |SHAP|: <span className="text-accent-primary">{data.mean_abs_shap.toFixed(4)}</span>
        </p>
        <p className="text-text-tertiary font-ui text-xs">
          Effect: {data.direction === 'up' ? 'Upregulated with Dose' : 'Downregulated with Dose'}
        </p>
      </div>
    );
  }
  return null;
};

const SHAPChart = () => {
  const { data, loading, error } = useStaticData('shap_values.json');

  if (loading) return <LoadingState message="Computing feature importances..." />;
  if (error || !data) return <div className="text-danger">Error loading SHAP values</div>;

  // Sort by mean_abs_shap descending, take top 20, then reverse for Recharts vertical layout
  const chartData = [...data]
    .sort((a, b) => b.mean_abs_shap - a.mean_abs_shap)
    .slice(0, 20)
    .reverse();


  return (
    <div className="w-full h-[600px]">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart 
          data={chartData} 
          layout="vertical"
          margin={{ top: 20, right: 30, left: 40, bottom: 20 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#1f1f1f" horizontal={false} />
          <XAxis 
            type="number"
            tick={{ fill: '#8a8580', fontSize: 12, fontFamily: '"DM Mono", monospace' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
          />
          <YAxis 
            dataKey="gene" 
            type="category"
            tick={{ fill: '#f0ede8', fontSize: 12, fontFamily: '"DM Sans", sans-serif' }}
            axisLine={{ stroke: '#2a2a2a' }}
            tickLine={false}
            width={80}
          />
          <RechartsTooltip content={<CustomTooltip />} cursor={{ fill: '#141414' }} />
          
          <Bar dataKey="mean_abs_shap" radius={[0, 4, 4, 0]} animationDuration={1500}>
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.direction === 'up' ? '#e8624a' : '#4a8fe8'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default SHAPChart;
