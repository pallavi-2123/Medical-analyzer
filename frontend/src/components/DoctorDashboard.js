'use client';
import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '@/context/AuthContext';
import { api } from '@/lib/api';
import TimelineView from './TimelineView';
import AlertsPanel from './AlertsPanel';
import HealthCharts from './HealthCharts';

export default function DoctorDashboard() {
  const { user, logout } = useAuth();
  const [patients, setPatients] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [patientDetail, setPatientDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [view, setView] = useState('list');

  const loadPatients = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.getPatients();
      setPatients(data.patients || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }, []);

  useEffect(() => { loadPatients(); }, [loadPatients]);

  const selectPatient = async (p) => {
    setSelectedPatient(p);
    setDetailLoading(true);
    setView('detail');
    try {
      const data = await api.getPatientDetail(p.id);
      setPatientDetail(data);
    } catch (e) { console.error(e); }
    setDetailLoading(false);
  };

  const downloadPDF = (patientId) => {
    const token = localStorage.getItem('token');
    const url = `/api/patient/${patientId}/summary-pdf`;
    window.open(url, '_blank');
  };

  const criticalPatients = patients.filter(p => p.latest_status === 'critical');
  const warningPatients = patients.filter(p => p.latest_status === 'warning');

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <aside className="w-72 bg-dark-900/80 backdrop-blur-xl border-r border-dark-700/50 p-6 flex flex-col fixed h-full z-20">
        <div className="flex items-center gap-3 mb-10">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center text-white text-lg">🩺</div>
          <span className="text-lg font-bold gradient-text">MedAnalyzer</span>
        </div>

        <nav className="flex-1 space-y-1">
          <button onClick={() => { setView('list'); setSelectedPatient(null); }}
            className={`w-full text-left ${view === 'list' ? 'nav-link-active' : 'nav-link'}`}>
            <span className="text-lg">👥</span><span>All Patients</span>
          </button>
          {selectedPatient && (
            <button className="nav-link-active w-full text-left">
              <span className="text-lg">🧑</span><span className="truncate">{selectedPatient.name}</span>
            </button>
          )}
        </nav>

        <div className="border-t border-dark-700/50 pt-4 mt-4">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-full bg-gradient-to-br from-medical-500 to-primary-500 flex items-center justify-center text-white text-sm font-bold">
              {user?.name?.[0]?.toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-white text-sm font-medium truncate">Dr. {user?.name}</p>
              <p className="text-dark-500 text-xs">Doctor</p>
            </div>
          </div>
          <button onClick={logout} className="w-full btn-secondary text-sm py-2">Sign Out</button>
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 ml-72 p-8">
        <div className="max-w-6xl mx-auto">
          {view === 'list' && (
            <div className="animate-fade-in">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h1 className="text-2xl font-bold text-white">Patient Overview</h1>
                  <p className="text-dark-400 text-sm mt-1">{patients.length} patients registered</p>
                </div>
              </div>

              {/* Stats */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">
                {[
                  { label: 'Total Patients', value: patients.length, icon: '👥', color: 'from-primary-500 to-blue-500' },
                  { label: 'Critical Cases', value: criticalPatients.length, icon: '🚨', color: 'from-red-500 to-rose-500' },
                  { label: 'Warnings', value: warningPatients.length, icon: '⚠️', color: 'from-amber-500 to-orange-500' },
                ].map((s, i) => (
                  <div key={i} className="glass-card p-5">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-2xl">{s.icon}</span>
                      <span className={`text-3xl font-black bg-gradient-to-r ${s.color} bg-clip-text text-transparent`}>{s.value}</span>
                    </div>
                    <p className="text-dark-400 text-sm">{s.label}</p>
                  </div>
                ))}
              </div>

              {loading ? (
                <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin" /></div>
              ) : patients.length === 0 ? (
                <div className="glass-card p-12 text-center">
                  <div className="text-5xl mb-4">👥</div>
                  <h3 className="text-xl font-semibold text-white mb-2">No Patients Yet</h3>
                  <p className="text-dark-400">Patients will appear here once they register and upload reports.</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {patients.map((p, i) => (
                    <div key={p.id} onClick={() => selectPatient(p)}
                      className="glass-card-hover p-5 cursor-pointer animate-slide-up" style={{ animationDelay: `${i * 0.05}s` }}>
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-4">
                          <div className={`w-11 h-11 rounded-full flex items-center justify-center text-white font-bold ${p.latest_status === 'critical' ? 'bg-gradient-to-br from-red-500 to-rose-600' : p.latest_status === 'warning' ? 'bg-gradient-to-br from-amber-500 to-orange-600' : 'bg-gradient-to-br from-emerald-500 to-teal-600'}`}>
                            {p.name?.[0]?.toUpperCase()}
                          </div>
                          <div>
                            <h3 className="text-white font-semibold">{p.name}</h3>
                            <p className="text-dark-400 text-sm">{p.email} {p.age ? `• ${p.age} yrs` : ''} {p.gender ? `• ${p.gender}` : ''}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-4">
                          <div className="text-right">
                            <p className="text-dark-300 text-sm">{p.total_reports} reports</p>
                            {p.latest_report_date && <p className="text-dark-500 text-xs">{new Date(p.latest_report_date).toLocaleDateString()}</p>}
                          </div>
                          <span className={p.latest_status === 'critical' ? 'badge-critical' : p.latest_status === 'warning' ? 'badge-warning' : 'badge-normal'}>
                            {p.latest_status?.toUpperCase()}
                          </span>
                          <svg className="w-5 h-5 text-dark-500" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M9 18l6-6-6-6"/></svg>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {view === 'detail' && (
            <div className="animate-fade-in">
              <button onClick={() => { setView('list'); setSelectedPatient(null); setPatientDetail(null); }}
                className="text-dark-400 hover:text-white transition mb-6 flex items-center gap-2 text-sm">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
                Back to Patients
              </button>

              {detailLoading ? (
                <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin" /></div>
              ) : patientDetail ? (
                <div className="space-y-8">
                  {/* Patient Header */}
                  <div className="glass-card p-6">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4">
                        <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center text-white text-2xl font-bold">
                          {patientDetail.patient?.name?.[0]?.toUpperCase()}
                        </div>
                        <div>
                          <h2 className="text-xl font-bold text-white">{patientDetail.patient?.name}</h2>
                          <p className="text-dark-400 text-sm">
                            {patientDetail.patient?.email}
                            {patientDetail.patient?.age ? ` • ${patientDetail.patient.age} years` : ''}
                            {patientDetail.patient?.gender ? ` • ${patientDetail.patient.gender}` : ''}
                          </p>
                        </div>
                      </div>
                      <button onClick={() => downloadPDF(selectedPatient.id)} className="btn-primary flex items-center gap-2">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>
                        Download Summary PDF
                      </button>
                    </div>
                  </div>

                  {/* Reports List */}
                  {patientDetail.reports?.length > 0 && (
                    <div className="glass-card p-5">
                      <h3 className="text-white font-semibold mb-4">📋 Reports ({patientDetail.reports.length})</h3>
                      <div className="space-y-2">
                        {patientDetail.reports.map((r, i) => (
                          <div key={i} className="flex items-center justify-between p-3 rounded-xl bg-dark-800/50 border border-dark-700/30">
                            <div className="flex items-center gap-3">
                              <div className={`w-2.5 h-2.5 rounded-full ${r.overall_status === 'critical' ? 'bg-red-500' : r.overall_status === 'warning' ? 'bg-amber-500' : 'bg-emerald-500'}`} />
                              <div>
                                <p className="text-white text-sm font-medium">{r.file_name}</p>
                                <p className="text-dark-500 text-xs">{r.summary}</p>
                              </div>
                            </div>
                            <span className="text-dark-400 text-xs">{new Date(r.upload_date).toLocaleDateString()}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Charts */}
                  {patientDetail.timeline?.trends && Object.keys(patientDetail.timeline.trends).length > 0 && (
                    <HealthCharts trends={patientDetail.timeline.trends} />
                  )}

                  {/* Timeline */}
                  {patientDetail.timeline?.entries?.length > 0 && (
                    <div>
                      <h3 className="text-xl font-bold text-white mb-4">🕐 Health Timeline</h3>
                      <TimelineView timeline={patientDetail.timeline} />
                    </div>
                  )}

                  {/* Alerts */}
                  {(() => {
                    const allAnomalies = (patientDetail.timeline?.entries || []).flatMap(e => (e.anomalies || []).filter(a => a.status !== 'normal'));
                    return allAnomalies.length > 0 ? <AlertsPanel anomalies={allAnomalies} drugInteractions={[]} /> : null;
                  })()}
                </div>
              ) : (
                <div className="glass-card p-12 text-center"><p className="text-dark-400">Could not load patient data.</p></div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
