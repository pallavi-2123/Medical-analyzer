'use client';
import { useState, useRef } from 'react';
import { api } from '@/lib/api';

export default function FileUpload({ onUploadComplete }) {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const inputRef = useRef(null);

  const handleDrag = (e) => { e.preventDefault(); e.stopPropagation(); setDragActive(e.type === 'dragenter' || e.type === 'dragover'); };
  const handleDrop = (e) => { e.preventDefault(); setDragActive(false); if (e.dataTransfer.files?.[0]) validateAndSet(e.dataTransfer.files[0]); };

  const validateAndSet = (f) => {
    const ext = f.name.split('.').pop().toLowerCase();
    if (!['pdf', 'jpg', 'jpeg', 'png'].includes(ext)) { setError('Only PDF, JPG, PNG files are supported'); return; }
    if (f.size > 10 * 1024 * 1024) { setError('File must be under 10MB'); return; }
    setFile(f);
    setError('');
    setResult(null);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError('');
    try {
      const data = await api.uploadReport(file);
      setResult(data.report);
    } catch (e) {
      setError(e.message || 'Upload failed');
    }
    setUploading(false);
  };

  if (result) {
    const sd = result.structured_data || {};
    const anomalies = (result.anomalies || []).filter(a => a.status !== 'normal');
    return (
      <div className="space-y-6 animate-fade-in">
        <div className="glass-card p-6 border-emerald-500/30">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 rounded-full bg-emerald-500/20 flex items-center justify-center text-xl">✅</div>
            <div><h3 className="text-white font-semibold text-lg">Analysis Complete</h3><p className="text-dark-400 text-sm">{result.file_name}</p></div>
          </div>
          {sd.summary && <p className="text-dark-300 bg-dark-900/50 rounded-xl p-4 text-sm">{sd.summary}</p>}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {sd.diseases?.length > 0 && (
            <div className="glass-card p-5">
              <h4 className="text-white font-semibold mb-3 flex items-center gap-2">🩺 Conditions Detected</h4>
              <div className="flex flex-wrap gap-2">{sd.diseases.map((d,i) => <span key={i} className="bg-red-500/10 text-red-400 border border-red-500/20 px-3 py-1 rounded-lg text-sm">{d}</span>)}</div>
            </div>
          )}
          {sd.medicines?.length > 0 && (
            <div className="glass-card p-5">
              <h4 className="text-white font-semibold mb-3 flex items-center gap-2">💊 Medications Found</h4>
              <div className="flex flex-wrap gap-2">{sd.medicines.map((m,i) => <span key={i} className="bg-blue-500/10 text-blue-400 border border-blue-500/20 px-3 py-1 rounded-lg text-sm">{m}</span>)}</div>
            </div>
          )}
        </div>

        {sd.lab_values?.length > 0 && (
          <div className="glass-card p-5">
            <h4 className="text-white font-semibold mb-4 flex items-center gap-2">🔬 Lab Values</h4>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {sd.lab_values.map((lv, i) => {
                const anom = (result.anomalies||[]).find(a => a.parameter === lv.name);
                const status = anom?.status || 'normal';
                return (
                  <div key={i} className={`p-3 rounded-xl border ${status==='critical'?'bg-red-500/5 border-red-500/20':status==='warning'?'bg-amber-500/5 border-amber-500/20':'bg-emerald-500/5 border-emerald-500/20'}`}>
                    <div className="flex justify-between items-center">
                      <span className="text-dark-300 text-sm">{lv.name}</span>
                      <span className={status==='critical'?'badge-critical':status==='warning'?'badge-warning':'badge-normal'}>{status}</span>
                    </div>
                    <p className="text-white font-bold text-lg mt-1">{lv.value} <span className="text-dark-500 text-sm font-normal">{lv.unit}</span></p>
                    <p className="text-dark-500 text-xs">Ref: {lv.reference_range}</p>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {anomalies.length > 0 && (
          <div className="glass-card p-5">
            <h4 className="text-white font-semibold mb-3">⚠️ Alerts</h4>
            <div className="space-y-2">{anomalies.map((a,i) => (
              <div key={i} className={`p-3 rounded-xl text-sm ${a.status==='critical'?'bg-red-500/10 text-red-300 border border-red-500/20':'bg-amber-500/10 text-amber-300 border border-amber-500/20'}`}>{a.message}</div>
            ))}</div>
          </div>
        )}

        {(result.drug_interactions||[]).length > 0 && (
          <div className="glass-card p-5 border-purple-500/30">
            <h4 className="text-white font-semibold mb-3">💊 Drug Interactions</h4>
            <div className="space-y-2">{result.drug_interactions.map((di,i) => (
              <div key={i} className="bg-purple-500/10 border border-purple-500/20 p-3 rounded-xl">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-purple-300 font-semibold text-sm">{di.drug_a} + {di.drug_b}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${di.severity==='critical'?'bg-red-500/20 text-red-400':di.severity==='high'?'bg-orange-500/20 text-orange-400':'bg-yellow-500/20 text-yellow-400'}`}>{di.severity}</span>
                </div>
                <p className="text-dark-400 text-xs">{di.description}</p>
              </div>
            ))}</div>
          </div>
        )}

        <button onClick={() => { if (onUploadComplete) onUploadComplete(); }} className="btn-primary">Go to Dashboard</button>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto animate-fade-in">
      <div className={`glass-card p-10 text-center cursor-pointer transition-all duration-300 ${dragActive ? 'border-primary-500 bg-primary-500/5 scale-[1.01]' : 'hover:border-dark-500'}`}
        onDragEnter={handleDrag} onDragOver={handleDrag} onDragLeave={handleDrag} onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}>
        <input ref={inputRef} type="file" accept=".pdf,.jpg,.jpeg,.png" className="hidden" onChange={e => e.target.files?.[0] && validateAndSet(e.target.files[0])} />
        <div className="w-16 h-16 rounded-2xl bg-primary-500/10 flex items-center justify-center mx-auto mb-4">
          <svg className="w-8 h-8 text-primary-400" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/></svg>
        </div>
        <h3 className="text-white font-semibold text-lg mb-2">Drop your medical report here</h3>
        <p className="text-dark-400 text-sm mb-1">or click to browse</p>
        <p className="text-dark-500 text-xs">Supports PDF, JPG, PNG (max 10MB)</p>
      </div>

      {error && <div className="bg-red-500/10 border border-red-500/20 text-red-400 px-4 py-3 rounded-xl text-sm mt-4">{error}</div>}

      {file && !uploading && (
        <div className="glass-card p-5 mt-6 flex items-center justify-between animate-slide-up">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-primary-500/15 flex items-center justify-center text-lg">📄</div>
            <div>
              <p className="text-white font-medium text-sm">{file.name}</p>
              <p className="text-dark-500 text-xs">{(file.size/1024/1024).toFixed(2)} MB</p>
            </div>
          </div>
          <div className="flex gap-2">
            <button onClick={() => setFile(null)} className="btn-secondary text-sm py-2 px-4">Remove</button>
            <button onClick={handleUpload} className="btn-primary text-sm py-2 px-4">Analyze Report</button>
          </div>
        </div>
      )}

      {uploading && (
        <div className="glass-card p-8 mt-6 text-center animate-fade-in">
          <div className="w-12 h-12 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin mx-auto mb-4" />
          <h3 className="text-white font-semibold mb-1">Analyzing Report...</h3>
          <p className="text-dark-400 text-sm">Running OCR → NLP → Anomaly Detection</p>
        </div>
      )}
    </div>
  );
}
