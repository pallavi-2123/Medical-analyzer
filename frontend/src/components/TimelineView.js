'use client';

export default function TimelineView({ timeline }) {
  if (!timeline || !timeline.entries?.length) {
    return (
      <div className="glass-card p-12 text-center animate-fade-in">
        <div className="text-5xl mb-4">🕐</div>
        <h3 className="text-xl font-semibold text-white mb-2">No Timeline Data</h3>
        <p className="text-dark-400">Upload medical reports to build your health timeline</p>
      </div>
    );
  }

  const statusColors = {
    critical: { dot: 'bg-red-500', line: 'border-red-500/30', bg: 'bg-red-500/5', text: 'text-red-400', border: 'border-red-500/20' },
    warning: { dot: 'bg-amber-500', line: 'border-amber-500/30', bg: 'bg-amber-500/5', text: 'text-amber-400', border: 'border-amber-500/20' },
    normal: { dot: 'bg-emerald-500', line: 'border-emerald-500/30', bg: 'bg-emerald-500/5', text: 'text-emerald-400', border: 'border-emerald-500/20' },
  };

  return (
    <div className="space-y-1 animate-fade-in">
      {timeline.entries.map((entry, i) => {
        const colors = statusColors[entry.status] || statusColors.normal;
        const anomalies = (entry.anomalies || []).filter(a => a.status !== 'normal');
        const dateStr = entry.date ? new Date(entry.date + 'T00:00:00').toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' }) : 'Unknown Date';

        return (
          <div key={i} className="flex gap-6 animate-slide-up" style={{ animationDelay: `${i * 0.08}s` }}>
            {/* Timeline Line */}
            <div className="flex flex-col items-center">
              <div className={`w-4 h-4 rounded-full ${colors.dot} ring-4 ring-dark-900 z-10 ${entry.status === 'critical' ? 'animate-pulse' : ''}`} />
              {i < timeline.entries.length - 1 && <div className={`w-0.5 flex-1 border-l-2 border-dashed ${colors.line} mt-1`} />}
            </div>

            {/* Content */}
            <div className={`flex-1 glass-card p-5 mb-4 border ${colors.border}`}>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <span className="text-white font-semibold">{dateStr}</span>
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${entry.status === 'critical' ? 'badge-critical' : entry.status === 'warning' ? 'badge-warning' : 'badge-normal'}`}>
                    {entry.status.toUpperCase()}
                  </span>
                </div>
              </div>

              <p className="text-dark-300 text-sm mb-3">{entry.summary}</p>

              {entry.diseases?.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mb-3">
                  {entry.diseases.map((d, j) => (
                    <span key={j} className="bg-red-500/10 text-red-400 border border-red-500/15 px-2 py-0.5 rounded text-xs">{d}</span>
                  ))}
                </div>
              )}

              {entry.lab_values?.length > 0 && (
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 mb-3">
                  {entry.lab_values.slice(0, 6).map((lv, j) => {
                    const anom = (entry.anomalies || []).find(a => a.parameter === lv.name);
                    const s = anom?.status || 'normal';
                    return (
                      <div key={j} className={`p-2 rounded-lg text-xs ${s === 'critical' ? 'bg-red-500/10 border border-red-500/15' : s === 'warning' ? 'bg-amber-500/10 border border-amber-500/15' : 'bg-dark-800/80 border border-dark-700/50'}`}>
                        <span className="text-dark-400">{lv.name}</span>
                        <p className="text-white font-semibold">{lv.value} {lv.unit}</p>
                      </div>
                    );
                  })}
                </div>
              )}

              {anomalies.length > 0 && (
                <div className="space-y-1">
                  {anomalies.slice(0, 3).map((a, j) => (
                    <p key={j} className={`text-xs ${a.status === 'critical' ? 'text-red-400' : 'text-amber-400'}`}>
                      {a.status === 'critical' ? '🔴' : '🟡'} {a.message}
                    </p>
                  ))}
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
