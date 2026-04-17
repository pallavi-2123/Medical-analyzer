'use client';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';

const CHART_COLORS = {
  'Fasting Blood Sugar': '#f59e0b',
  'Post Prandial Sugar': '#f97316',
  'Hba1C': '#ef4444',
  'Systolic Bp': '#8b5cf6',
  'Diastolic Bp': '#a78bfa',
  'Hemoglobin': '#10b981',
  'Total Cholesterol': '#3b82f6',
  'Serum Creatinine': '#ec4899',
  'Tsh': '#06b6d4',
};

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-dark-800 border border-dark-600 rounded-xl p-3 shadow-xl">
      <p className="text-dark-400 text-xs mb-1">{label}</p>
      {payload.map((p, i) => (
        <p key={i} className="text-white text-sm font-semibold">{p.value} {p.payload?.unit || ''}</p>
      ))}
    </div>
  );
};

export default function HealthCharts({ trends }) {
  if (!trends || Object.keys(trends).length === 0) {
    return (
      <div className="glass-card p-8 text-center">
        <p className="text-dark-400">Not enough data for charts. Upload more reports to see trends.</p>
      </div>
    );
  }

  const chartEntries = Object.entries(trends).filter(([, data]) => data.length >= 1);

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-white flex items-center gap-2">📈 Health Trends</h2>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {chartEntries.map(([param, data]) => {
          const color = CHART_COLORS[param] || '#6366f1';
          const formattedData = data.map(d => ({
            ...d,
            date: d.date ? new Date(d.date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : 'N/A',
          }));

          return (
            <div key={param} className="glass-card p-5 animate-slide-up">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-white font-semibold text-sm">{param}</h3>
                <div className="flex items-center gap-2">
                  <span className="text-dark-400 text-xs">{data[data.length-1]?.value} {data[data.length-1]?.unit}</span>
                  {data.length >= 2 && (
                    <span className={`text-xs ${data[data.length-1]?.value > data[data.length-2]?.value ? 'text-red-400' : 'text-emerald-400'}`}>
                      {data[data.length-1]?.value > data[data.length-2]?.value ? '↑' : '↓'}
                    </span>
                  )}
                </div>
              </div>
              <ResponsiveContainer width="100%" height={180}>
                <AreaChart data={formattedData}>
                  <defs>
                    <linearGradient id={`gradient-${param}`} x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                      <stop offset="95%" stopColor={color} stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={{ stroke: '#334155' }} />
                  <YAxis tick={{ fill: '#64748b', fontSize: 11 }} axisLine={{ stroke: '#334155' }} width={45} />
                  <Tooltip content={<CustomTooltip />} />
                  <Area type="monotone" dataKey="value" stroke={color} strokeWidth={2} fill={`url(#gradient-${param})`} dot={{ fill: color, r: 4, strokeWidth: 2, stroke: '#0f172a' }} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          );
        })}
      </div>
    </div>
  );
}
