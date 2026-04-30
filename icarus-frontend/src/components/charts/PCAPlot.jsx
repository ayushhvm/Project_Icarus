import { useState } from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponentModule from 'react-plotly.js/factory';
const Plot = (createPlotlyComponentModule.default || createPlotlyComponentModule)(Plotly);
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const PCAPlot = () => {
  const { data, loading, error } = useStaticData('pca.json');
  const [colorBy, setColorBy] = useState('dose'); // 'dose' or 'donor'

  if (loading) return <LoadingState message="Loading PCA projections..." />;
  if (error || !data) return <div className="text-danger p-4 border border-danger/30 rounded">Error loading PCA data</div>;

  const { samples, variance_explained } = data;

  const x = samples.map(s => s.pc1);
  const y = samples.map(s => s.pc2);
  const z = samples.map(s => s.pc3);
  const text = samples.map(s => `Sample: ${s.sample_id}<br>Dose: ${s.dose_gy} Gy<br>Time: ${s.timepoint}<br>Donor: ${s.donor_id}`);

  // Color mapping logic
  const marker = colorBy === 'dose' 
    ? {
        color: samples.map(s => s.dose_gy),
        colorscale: [
          [0, '#4a8fe8'],     // 0 Gy - Blue
          [0.2, '#5a9e6f'],   // 0.1 Gy - Green
          [0.5, '#c4956a'],   // 0.5 Gy - Gold
          [0.8, '#e8624a'],   // 2.0 Gy - Orange/Red
          [1.0, '#a11f1f']    // 8.0 Gy - Dark Red
        ],
        showscale: true,
        colorbar: { title: 'Dose (Gy)', tickfont: { color: '#f0ede8' }, titlefont: { color: '#f0ede8' } },
        size: 8,
        line: { color: '#0f0f0f', width: 1 }
      }
    : {
        color: samples.map(s => s.donor_id),
        colorscale: 'Set3', // Plotly categorical
        showscale: false,
        size: 8,
        line: { color: '#0f0f0f', width: 1 }
      };

  return (
    <div className="w-full h-full flex flex-col">
      <div className="flex justify-end mb-2">
        <div className="bg-bg-secondary p-1 rounded border border-border inline-flex">
          <button 
            onClick={() => setColorBy('dose')}
            className={`px-3 py-1 text-xs font-ui rounded transition-colors ${colorBy === 'dose' ? 'bg-bg-card text-accent-primary' : 'text-text-secondary'}`}
          >
            Color by Dose
          </button>
          <button 
            onClick={() => setColorBy('donor')}
            className={`px-3 py-1 text-xs font-ui rounded transition-colors ${colorBy === 'donor' ? 'bg-bg-card text-accent-primary' : 'text-text-secondary'}`}
          >
            Color by Donor
          </button>
        </div>
      </div>
      
      <div className="flex-1 bg-bg-card border border-border rounded-lg overflow-hidden">
        <Plot
          data={[{
            x, y, z, text,
            mode: 'markers',
            type: 'scatter3d',
            marker,
            hoverinfo: 'text'
          }]}
          layout={{
            autosize: true,
            margin: { l: 0, r: 0, b: 0, t: 0 },
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            font: { family: '"DM Sans", sans-serif', color: '#8a8580' },
            scene: {
              xaxis: { title: `PC1 (${(variance_explained[0] * 100).toFixed(1)}%)`, showgrid: true, gridcolor: '#1f1f1f', backgroundcolor: '#0f0f0f', zerolinecolor: '#2a2a2a' },
              yaxis: { title: `PC2 (${(variance_explained[1] * 100).toFixed(1)}%)`, showgrid: true, gridcolor: '#1f1f1f', backgroundcolor: '#0f0f0f', zerolinecolor: '#2a2a2a' },
              zaxis: { title: `PC3 (${(variance_explained[2] * 100).toFixed(1)}%)`, showgrid: true, gridcolor: '#1f1f1f', backgroundcolor: '#0f0f0f', zerolinecolor: '#2a2a2a' },
              camera: { eye: { x: 1.5, y: 1.5, z: 1.2 } }
            }
          }}
          useResizeHandler={true}
          className="w-full h-full min-h-[500px]"
          config={{ displayModeBar: false }}
        />
      </div>
    </div>
  );
};

export default PCAPlot;
