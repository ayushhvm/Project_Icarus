import { useMemo } from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponentModule from 'react-plotly.js/factory';
const Plot = (createPlotlyComponentModule.default || createPlotlyComponentModule)(Plotly);
import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const GeneHeatmap = () => {
  const { data: heatmapData, loading: heatLoading, error: heatError } = useStaticData('heatmap.json');
  const { data: metaData, loading: metaLoading, error: metaError } = useStaticData('metadata.json');

  const processedData = useMemo(() => {
    if (!heatmapData || !metaData) return null;

    // Create mapping of gsm -> dose
    const doseMap = {};
    metaData.forEach(m => {
      doseMap[m.gsm] = m.dose_gy;
    });

    // Extract original x, y, z
    // x: ["GSM...", ...], y: ["GENE...", ...], z: [[...], [...]]
    const origX = heatmapData.x || heatmapData.samples;
    const origY = heatmapData.y || heatmapData.genes;
    const origZ = heatmapData.z || heatmapData.z_scores;

    // Create array of samples with original index and dose
    const sampleList = origX.map((gsm, i) => ({
      gsm,
      origIndex: i,
      dose: doseMap[gsm] !== undefined ? doseMap[gsm] : 0
    }));

    // Sort by dose
    sampleList.sort((a, b) => a.dose - b.dose);

    // Reorder Z matrix
    const sortedZ = origY.map((_, rowIndex) => {
      return sampleList.map(s => origZ[rowIndex][s.origIndex]);
    });

    const sortedDoses = sampleList.map(s => s.dose);
    const indices = sampleList.map((_, i) => i);

    // Calculate center positions for ticks
    const doseGroups = {};
    sampleList.forEach((s, i) => {
      if (!doseGroups[s.dose]) doseGroups[s.dose] = [];
      doseGroups[s.dose].push(i);
    });

    const tickvals = [];
    const ticktext = [];
    Object.keys(doseGroups).sort((a, b) => Number(a) - Number(b)).forEach(dose => {
      const arr = doseGroups[dose];
      const mid = arr[Math.floor(arr.length / 2)];
      tickvals.push(mid);
      ticktext.push(`${dose} Gy`);
    });

    return {
      genes: origY,
      indices,
      sortedZ,
      sortedDoses,
      tickvals,
      ticktext
    };
  }, [heatmapData, metaData]);

  if (heatLoading || metaLoading) return <LoadingState message="Rendering expression matrix..." />;
  if (heatError || metaError || !processedData) return <div className="text-danger p-4 border border-danger/30 rounded">Error loading Heatmap data</div>;

  const { genes, indices, sortedZ, sortedDoses, tickvals, ticktext } = processedData;

  const heatmapColorscale = [
    [0.0, '#0a2342'],
    [0.5, '#0f0f0f'],
    [1.0, '#e8624a']
  ];

  const doseColorscale = [
    [0, '#4a8fe8'],
    [0.2, '#5a9e6f'],
    [0.5, '#c4956a'],
    [0.8, '#e8624a'],
    [1.0, '#a11f1f']
  ];

  return (
    <div className="w-full overflow-hidden bg-bg-card border border-border rounded-lg p-2">
      <Plot
        data={[
          // Main Heatmap
          {
            x: indices,
            y: genes,
            z: sortedZ,
            type: 'heatmap',
            colorscale: heatmapColorscale,
            zmid: 0,
            showscale: true,
            colorbar: { tickfont: { color: '#8a8580' }, len: 0.9, y: 0.45 },
            yaxis: 'y1',
            hoverinfo: 'x+y+z'
          },
          // Annotation Strip
          {
            x: indices,
            y: ['Dose Class'],
            z: [sortedDoses],
            type: 'heatmap',
            colorscale: doseColorscale,
            showscale: false,
            yaxis: 'y2',
            hoverinfo: 'text',
            text: [sortedDoses.map(d => `${d} Gy`)]
          }
        ]}
        layout={{
          autosize: true,
          margin: { l: 80, r: 0, b: 60, t: 10 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: 'transparent',
          font: { family: '"DM Mono", monospace', color: '#8a8580', size: 10 },
          xaxis: { 
            tickvals,
            ticktext,
            tickfont: { size: 12, color: '#f0ede8' },
            showgrid: false,
            zeroline: false
          },
          yaxis: { 
            domain: [0, 0.94],
            autorange: 'reversed',
            showgrid: false
          },
          yaxis2: {
            domain: [0.96, 1],
            showticklabels: false,
            showgrid: false,
            zeroline: false
          }
        }}
        useResizeHandler={true}
        className="w-full min-h-[600px]"
        config={{ displayModeBar: false }}
      />
    </div>
  );
};

export default GeneHeatmap;
