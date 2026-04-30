/**
 * RiskGauge — displays a single health outcome risk level
 * level: 'low' | 'elevated' | 'high'
 */
const LEVEL_STYLES = {
  low:      { color: 'var(--success)',          label: '●', bg: 'rgba(90,158,111,0.1)'  },
  elevated: { color: 'var(--warning)',          label: '●', bg: 'rgba(196,149,106,0.1)' },
  high:     { color: 'var(--accent-primary)',   label: '●', bg: 'rgba(232,98,74,0.1)'   },
}

const RiskGauge = ({ title, level, label, detail, citation }) => {
  const style = LEVEL_STYLES[level] || LEVEL_STYLES.low

  return (
    <div style={{
      background: style.bg,
      border: `1px solid ${style.color}33`,
      borderLeft: `3px solid ${style.color}`,
      borderRadius: '8px',
      padding: '16px',
      transition: 'all 0.3s ease',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
        <span style={{ fontFamily: 'var(--font-ui)', fontSize: '11px', color: 'var(--text-secondary)', letterSpacing: '0.1em', textTransform: 'uppercase' }}>
          {title}
        </span>
        <span style={{ fontFamily: 'var(--font-ui)', fontSize: '12px', fontWeight: 500, color: style.color }}>
          {style.label} {label}
        </span>
      </div>
      <p style={{ fontFamily: 'var(--font-body)', fontSize: '12px', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.5 }}>
        {detail}
      </p>
      {citation && (
        <p style={{ fontFamily: 'var(--font-body)', fontSize: '10px', color: 'var(--text-tertiary)', margin: '6px 0 0 0' }}>
          {citation}
        </p>
      )}
    </div>
  )
}

export default RiskGauge
