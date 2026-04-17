'use client';
import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '@/context/AuthContext';
import { api } from '@/lib/api';
import FileUpload from './FileUpload';
import TimelineView from './TimelineView';
import AlertsPanel from './AlertsPanel';
import HealthCharts from './HealthCharts';

const tabs = [
  { id: 'overview', label: 'Overview', icon: '📊' },
  { id: 'upload', label: 'Upload Report', icon: '📄' },
  { id: 'timeline', label: 'Timeline', icon: '🕐' },
  { id: 'reports', label: 'My Reports', icon: '📋' },
];

export default function PatientDashboard() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('overview');
  const [reports, setReports] = useState([]);
  const [timeline, setTimeline] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [rData, tData] = await Promise.all([api.getMyReports(), api.getTimeline()]);
      setReports(rData.reports || []);
      setTimeline(tData);
    } catch (e) { console.error(e); }
    setLoading(false);
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const allAnomalies = reports.flatMap(r => (r.anomalies || []).filter(a => a.status !== 'normal'));
  const allDrugInteractions = reports.flatMap(r => r.drug_interactions || []);
  const criticalCount = allAnomalies.filter(a => a.status === 'critical').length;
  const warningCount = allAnomalies.filter(a => a.status === 'warning').length;

  const stats = [
    { label: 'Total Reports', value: reports.length, color: 'from-primary-500 to-blue-500', icon: '📄' },
    { label: 'Critical Alerts', value: criticalCount, color: 'from-red-500 to-rose-500', icon: '🚨' },
    { label: 'Warnings', value: warningCount, color: 'from-amber-500 to-orange-500', icon: '⚠️' },
    { label: 'Drug Alerts', value: allDrugInteractions.length, color: 'from-purple-500 to-fuchsia-500', icon: '💊' },
  ];

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <aside className="w-72 bg-dark-900/80 backdrop-blur-xl border-r border-dark-700/50 p-6 flex flex-col fixed h-full z-20">
        <div className="flex items-center gap-3 mb-10">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center text-white text-lg">❤️</div>
          <span className="text-lg font-bold gradient-text">MedAnalyzer</span>
        </div>

        <nav className="flex-1 space-y-1">
          {tabs.map(tab => (
            <button key={tab.id} onClick={() => setActiveTab(tab.id)}
              className={`w-full text-left ${activeTab === tab.id ? 'nav-link-active' : 'nav-link'}`}>
              <span className="text-lg">{tab.icon}</span>
              <span>{tab.label}</span>
            </button>
          ))}
        </nav>

        <div className="border-t border-dark-700/50 pt-4 mt-4">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center text-white text-sm font-bold">
              {user?.name?.[0]?.toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-white text-sm font-medium truncate">{user?.name}</p>
              <p className="text-dark-500 text-xs truncate">{user?.email}</p>
            </div>
          </div>
          <button onClick={logout} className="w-full btn-secondary text-sm py-2">Sign Out</button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 ml-72 p-8">
        <div className="max-w-6xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-2xl font-bold text-white">
                {activeTab === 'overview' && 'Dashboard Overview'}
                {activeTab === 'upload' && 'Upload Report'}
                {activeTab === 'timeline' && 'Health Timeline'}
                {activeTab === 'reports' && 'My Reports'}
              </h1>
              <p className="text-dark-400 text-sm mt-1">Welcome back, {user?.name}</p>
            </div>
            {activeTab !== 'upload' && (
              <button onClick={() => setActiveTab('upload')} className="btn-primary flex items-center gap-2">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/></svg>
                Upload
              </button>
            )}
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="w-10 h-10 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin" />
            </div>
          ) : (
            <>
              {activeTab === 'overview' && (
                <div className="space-y-8 animate-fade-in">
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                    {stats.map((s, i) => (
                      <div key={i} className="glass-card p-5 animate-slide-up" style={{animationDelay:`${i*0.08}s`}}>
                        <div className="flex items-center justify-between mb-3">
                          <span className="text-2xl">{s.icon}</span>
                          <span className={`text-3xl font-black bg-gradient-to-r ${s.color} bg-clip-text text-transparent`}>{s.value}</span>
                        </div>
                        <p className="text-dark-400 text-sm font-medium">{s.label}</p>
                      </div>
                    ))}
                  </div>
                  {timeline?.trends && Object.keys(timeline.trends).length > 0 && <HealthCharts trends={timeline.trends} />}
                  {allAnomalies.length > 0 && <AlertsPanel anomalies={allAnomalies} drugInteractions={allDrugInteractions} />}
                  {reports.length === 0 && (
                    <div className="glass-card p-12 text-center">
                      <div className="text-6xl mb-4">📋</div>
                      <h3 className="text-xl font-semibold text-white mb-2">No Reports Yet</h3>
                      <p className="text-dark-400 mb-6">Upload your first medical report to get started with AI analysis</p>
                      <button onClick={() => setActiveTab('upload')} className="btn-primary">Upload Your First Report</button>
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'upload' && <FileUpload onUploadComplete={() => { loadData(); setActiveTab('overview'); }} />}
              {activeTab === 'timeline' && <TimelineView timeline={timeline} />}
              {activeTab === 'reports' && (
                <div className="space-y-4 animate-fade-in">
                  {reports.length === 0 ? (
                    <div className="glass-card p-12 text-center">
                      <p className="text-dark-400">No reports found. Upload one to get started.</p>
                    </div>
                  ) : reports.map((r, i) => (
                    <div key={r.id} className="glass-card-hover p-5 animate-slide-up" style={{animationDelay:`${i*0.05}s`}}>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4">
                          <div className={`w-3 h-3 rounded-full ${r.overall_status === 'critical' ? 'bg-red-500 animate-pulse' : r.overall_status === 'warning' ? 'bg-amber-500' : 'bg-emerald-500'}`} />
                          <div>
                            <h3 className="text-white font-semibold">{r.file_name}</h3>
                            <p className="text-dark-400 text-sm">{new Date(r.upload_date).toLocaleDateString('en-US', { year:'numeric', month:'long', day:'numeric' })}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-3">
                          <span className={r.overall_status === 'critical' ? 'badge-critical' : r.overall_status === 'warning' ? 'badge-warning' : 'badge-normal'}>
                            {r.overall_status?.toUpperCase()}
                          </span>
                          <span className="text-dark-500 text-sm">{(r.anomalies||[]).filter(a=>a.status!=='normal').length} alerts</span>
                        </div>
                      </div>
                      {r.structured_data?.summary && <p className="text-dark-400 text-sm mt-3 pl-7">{r.structured_data.summary}</p>}
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  );
}
