import Plotly from 'plotly.js-dist-min';
import createPlotlyComponentModule from 'react-plotly.js/factory';
const Plot = (createPlotlyComponentModule.default || createPlotlyComponentModule)(Plotly);
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const VolcanoPlot = () => {
  const { data, loading, error } = useStaticData('de_results.json');

  if (loading) return <LoadingState message="Mapping differential expression..." />;
  if (error || !data) return <div className="text-danger p-4 border border-danger/30 rounded">Error loading DE data</div>;

  // X: log2fc, Y: -log10(fdr_qval)
  const x = data.map(d => d.log2fc);
  const y = data.map(d => -Math.log10(Math.max(d.fdr_qval, 1e-300))); // prevent log(0)
  
  // Highlight colors
  const colors = data.map(d => d.significant ? '#e8624a' : 'rgba(138, 133, 128, 0.3)');
  const texts = data.map(d => `Gene: ${d.gene}<br>Log2FC: ${d.log2fc}<br>FDR: ${d.fdr_qval.toExponential(2)}`);

  const canonical = ['DDB2', 'FDXR', 'CDKN1A', 'GADD45A', 'SESN1', 'MDM2', 'BBC3'];
  const textLabels = data.map(d => canonical.includes(d.gene) ? d.gene : '');
  
  // Custom label positioning to prevent overlaps
  const positions = data.map(d => {
    if (d.gene === 'FDXR') return 'top left';
    if (d.gene === 'CDKN1A') return 'bottom right';
    if (d.gene === 'SESN1') return 'bottom left';
    if (d.gene === 'MDM2') return 'top right';
    if (d.gene === 'BBC3') return 'bottom right';
    return 'top right';
  });

  const maxY = Math.max(...y) * 1.1; // Add 10% padding
  const maxX = Math.max(...x.map(Math.abs)) * 1.1;

  return (
    <div className="w-full h-full bg-bg-card border border-border rounded-lg p-2">
      <Plot
        data={[{
          x, y, hovertext: texts,
          mode: 'markers+text',
          type: 'scatter',
          textposition: positions,
          textfont: { family: '"DM Mono", monospace', color: '#f0ede8', size: 10 },
          text: textLabels,
          marker: {
            color: colors,
            size: data.map(d => d.significant ? 6 : 4),
            line: { width: 0 }
          },
          hoverinfo: 'text'
        }]}
        layout={{
          autosize: true,
          margin: { l: 50, r: 20, b: 50, t: 30 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: 'transparent',
          font: { family: '"DM Sans", sans-serif', color: '#8a8580' },
          xaxis: { title: 'Log2 Fold Change', gridcolor: '#1f1f1f', zerolinecolor: '#2a2a2a', zerolinewidth: 2 },
          yaxis: { title: '-Log10(FDR)', gridcolor: '#1f1f1f', zerolinecolor: '#2a2a2a' },
          shapes: [
            { type: 'line', x0: -maxX, x1: maxX, y0: -Math.log10(0.05), y1: -Math.log10(0.05), line: { color: '#8a8580', width: 1, dash: 'dash' } },
            { type: 'line', x0: -1, x1: -1, y0: 0, y1: maxY, line: { color: '#8a8580', width: 1, dash: 'dash' } },
            { type: 'line', x0: 1, x1: 1, y0: 0, y1: maxY, line: { color: '#8a8580', width: 1, dash: 'dash' } }
          ],
          hovermode: 'closest'
        }}
        useResizeHandler={true}
        className="w-full h-full min-h-[500px]"
        config={{ displayModeBar: false }}
      />
    </div>
  );
};

export default VolcanoPlot;
