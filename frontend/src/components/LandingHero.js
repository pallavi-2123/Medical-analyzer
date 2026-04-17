'use client';
import { useState } from 'react';
import AuthPage from '@/components/AuthPage';
import { useAuth } from '@/context/AuthContext';

const HeartIcon = () => (
  <svg className="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
);
const ShieldIcon = () => (
  <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
);
const ActivityIcon = () => (
  <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
);
const ZapIcon = () => (
  <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
);
const FileIcon = () => (
  <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
);

export default function LandingHero() {
  const [showAuth, setShowAuth] = useState(false);
  const [authMode, setAuthMode] = useState('login');

  if (showAuth) return <AuthPage initialMode={authMode} onBack={() => setShowAuth(false)} />;

  const features = [
    { icon: <FileIcon />, title: 'Smart OCR', desc: 'Extract data from PDF & image reports automatically' },
    { icon: <ActivityIcon />, title: 'Health Timeline', desc: 'Chronological view of your complete health journey' },
    { icon: <ZapIcon />, title: 'Anomaly Detection', desc: 'AI-powered alerts for abnormal lab values' },
    { icon: <ShieldIcon />, title: 'Drug Interactions', desc: 'Detect dangerous medication combinations' },
  ];

  return (
    <div className="min-h-screen relative overflow-hidden">
      {/* Background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-primary-500/10 rounded-full blur-3xl animate-float" />
        <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-medical-500/10 rounded-full blur-3xl animate-float" style={{animationDelay:'1.5s'}} />
        <div className="absolute top-1/2 left-1/2 w-64 h-64 bg-purple-500/5 rounded-full blur-3xl animate-float" style={{animationDelay:'3s'}} />
      </div>

      {/* Nav */}
      <nav className="relative z-10 flex items-center justify-between px-8 py-5 max-w-7xl mx-auto">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center">
            <HeartIcon />
          </div>
          <span className="text-xl font-bold gradient-text">MedAnalyzer</span>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={() => { setAuthMode('login'); setShowAuth(true); }} className="btn-secondary">Sign In</button>
          <button onClick={() => { setAuthMode('register'); setShowAuth(true); }} className="btn-primary">Get Started</button>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative z-10 max-w-7xl mx-auto px-8 pt-16 pb-20">
        <div className="text-center max-w-4xl mx-auto animate-fade-in">
          <div className="inline-flex items-center gap-2 bg-primary-500/10 border border-primary-500/20 rounded-full px-4 py-1.5 mb-6">
            <span className="w-2 h-2 bg-primary-400 rounded-full animate-pulse-soft" />
            <span className="text-primary-300 text-sm font-medium">AI-Powered Healthcare Intelligence</span>
          </div>
          <h1 className="text-5xl md:text-7xl font-black leading-tight mb-6">
            <span className="text-white">Medical Report</span><br />
            <span className="gradient-text">Analyzer & Timeline</span>
          </h1>
          <p className="text-lg md:text-xl text-dark-400 max-w-2xl mx-auto mb-10 leading-relaxed">
            Upload your medical reports and let AI extract insights, build health timelines,
            detect anomalies, and identify drug interactions — all in real time.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <button onClick={() => { setAuthMode('register'); setShowAuth(true); }}
              className="btn-primary text-lg px-8 py-4 rounded-2xl flex items-center gap-2 group">
              Start Analyzing
              <svg className="w-5 h-5 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
            </button>
            <button onClick={() => { setAuthMode('login'); setShowAuth(true); }}
              className="btn-secondary text-lg px-8 py-4 rounded-2xl">
              Doctor Login
            </button>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-24">
          {features.map((f, i) => (
            <div key={i} className="glass-card-hover p-6 animate-slide-up" style={{animationDelay:`${i*0.1}s`}}>
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500/20 to-medical-500/20 flex items-center justify-center text-primary-400 mb-4">
                {f.icon}
              </div>
              <h3 className="text-white font-semibold text-lg mb-2">{f.title}</h3>
              <p className="text-dark-400 text-sm leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-8 max-w-2xl mx-auto mt-20">
          {[['99.2%', 'OCR Accuracy'], ['< 5s', 'Analysis Time'], ['50+', 'Lab Parameters']].map(([val, label], i) => (
            <div key={i} className="text-center">
              <div className="text-3xl font-bold gradient-text">{val}</div>
              <div className="text-dark-500 text-sm mt-1">{label}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
