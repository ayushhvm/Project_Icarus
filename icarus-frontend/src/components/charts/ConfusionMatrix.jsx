import { useStaticData } from '../../hooks/useStaticData';
import LoadingState from '../LoadingState';

const ConfusionMatrix = () => {
  const { data, loading, error } = useStaticData('lodo_results.json');

  if (loading) return <LoadingState message="Building confusion matrix..." />;
  if (error || !data || !data.confusion_matrix) return <div className="text-danger">Error loading confusion matrix</div>;

  const matrix = data.confusion_matrix;
  const labels = data.dose_labels || ["0 Gy", "0.1 Gy", "0.5 Gy", "2 Gy", "8 Gy"];
  
  // Find max value to normalize colors
  let maxVal = 0;
  matrix.forEach(row => row.forEach(val => { if (val > maxVal) maxVal = val; }));

  const getBackgroundColor = (val, isDiagonal) => {
    if (val === 0) return 'transparent';
    const intensity = val / maxVal;
    
    if (isDiagonal) {
      // True positives: accent-primary based
      return `rgba(232, 98, 74, ${Math.max(0.2, intensity)})`;
    } else {
      // Errors: blue-grey based
      return `rgba(74, 143, 232, ${Math.max(0.1, intensity * 0.7)})`;
    }
  };

  return (
    <div className="w-full overflow-x-auto bg-bg-card border border-border p-6 rounded-lg">
      <div className="min-w-max mx-auto">
        <div className="text-center text-text-secondary text-sm font-ui mb-2">Predicted Dose</div>
        
        <div className="flex">
          <div className="flex items-center justify-center -rotate-90 text-text-secondary text-sm font-ui w-8">
            <span className="whitespace-nowrap">Actual Dose</span>
          </div>
          
          <div>
            {/* Top Header Row */}
            <div className="flex border-b border-border">
              <div className="w-20 h-10"></div> {/* Corner */}
              {labels.map(label => (
                <div key={`col-${label}`} className="w-20 h-10 flex items-center justify-center font-ui text-sm text-text-primary">
                  {label}
                </div>
              ))}
            </div>
            
            {/* Matrix Rows */}
            {matrix.map((row, i) => (
              <div key={`row-${i}`} className="flex border-b border-border last:border-0">
                <div className="w-20 h-16 flex items-center justify-end pr-4 font-ui text-sm text-text-primary border-r border-border">
                  {labels[i]}
                </div>
                {row.map((val, j) => (
                  <div 
                    key={`cell-${i}-${j}`} 
                    className="w-20 h-16 flex flex-col items-center justify-center border-r border-border last:border-0 transition-colors duration-200"
                    style={{ backgroundColor: getBackgroundColor(val, i === j) }}
                  >
                    <span className={`font-body ${i === j ? 'text-text-primary font-bold' : 'text-text-secondary'} text-lg`}>
                      {val}
                    </span>
                  </div>
                ))}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ConfusionMatrix;
