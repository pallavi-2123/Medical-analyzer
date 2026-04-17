'use client';
import { useState } from 'react';
import { useAuth } from '@/context/AuthContext';

export default function AuthPage({ initialMode = 'login', onBack }) {
  const { login, register } = useAuth();
  const [mode, setMode] = useState(initialMode);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', password: '', role: 'patient', age: '', gender: '' });

  const update = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (mode === 'login') {
        await login(form.email, form.password);
      } else {
        if (!form.name || form.name.length < 2) { setError('Name must be at least 2 characters'); setLoading(false); return; }
        if (!form.email) { setError('Email is required'); setLoading(false); return; }
        if (!form.password || form.password.length < 6) { setError('Password must be at least 6 characters'); setLoading(false); return; }
        const payload = {
          name: form.name,
          email: form.email,
          password: form.password,
          role: form.role,
          age: form.age ? parseInt(form.age) : null,
          gender: form.gender || null,
        };
        await register(payload);
      }
    } catch (err) {
      setError(err.message || 'Something went wrong');
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4 relative">
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/4 left-1/3 w-96 h-96 bg-primary-500/8 rounded-full blur-3xl" />
        <div className="absolute bottom-1/3 right-1/3 w-80 h-80 bg-medical-500/8 rounded-full blur-3xl" />
      </div>

      <div className="glass-card p-8 w-full max-w-md animate-slide-up relative z-10">
        {onBack && (
          <button onClick={onBack} className="text-dark-400 hover:text-white transition mb-4 flex items-center gap-2 text-sm">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
            Back
          </button>
        )}

        <div className="text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-primary-500 to-medical-500 flex items-center justify-center mx-auto mb-4">
            <svg className="w-7 h-7 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
          </div>
          <h2 className="text-2xl font-bold text-white">{mode === 'login' ? 'Welcome Back' : 'Create Account'}</h2>
          <p className="text-dark-400 text-sm mt-1">{mode === 'login' ? 'Sign in to your account' : 'Join MedAnalyzer today'}</p>
        </div>

        {error && (
          <div className="bg-red-500/10 border border-red-500/20 text-red-400 px-4 py-3 rounded-xl text-sm mb-6 animate-fade-in">{error}</div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === 'register' && (
            <>
              <div>
                <label className="text-dark-300 text-sm font-medium mb-1.5 block">Full Name</label>
                <input type="text" className="input-field" placeholder="Dr. John Smith" value={form.name} onChange={e => update('name', e.target.value)} required />
              </div>
              <div>
                <label className="text-dark-300 text-sm font-medium mb-1.5 block">I am a</label>
                <div className="grid grid-cols-2 gap-3">
                  {['patient', 'doctor'].map(r => (
                    <button key={r} type="button" onClick={() => update('role', r)}
                      className={`py-3 rounded-xl text-sm font-semibold transition-all duration-300 border ${form.role === r ? 'bg-primary-500/15 border-primary-500/40 text-primary-400' : 'bg-dark-800 border-dark-600 text-dark-400 hover:border-dark-500'}`}>
                      {r === 'patient' ? '🧑 Patient' : '👨‍⚕️ Doctor'}
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}
          <div>
            <label className="text-dark-300 text-sm font-medium mb-1.5 block">Email</label>
            <input type="email" className="input-field" placeholder="you@example.com" value={form.email} onChange={e => update('email', e.target.value)} required />
          </div>
          <div>
            <label className="text-dark-300 text-sm font-medium mb-1.5 block">Password</label>
            <input type="password" className="input-field" placeholder="••••••••" value={form.password} onChange={e => update('password', e.target.value)} required />
          </div>
          {mode === 'register' && (
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-dark-300 text-sm font-medium mb-1.5 block">Age</label>
                <input type="number" className="input-field" placeholder="30" value={form.age} onChange={e => update('age', e.target.value)} />
              </div>
              <div>
                <label className="text-dark-300 text-sm font-medium mb-1.5 block">Gender</label>
                <select className="input-field" value={form.gender} onChange={e => update('gender', e.target.value)}>
                  <option value="">Select</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </div>
            </div>
          )}
          <button type="submit" disabled={loading} className="btn-primary w-full py-3.5 text-base mt-2">
            {loading ? <span className="flex items-center justify-center gap-2"><span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"/>Processing...</span> : (mode === 'login' ? 'Sign In' : 'Create Account')}
          </button>
        </form>

        <p className="text-center text-dark-500 text-sm mt-6">
          {mode === 'login' ? "Don't have an account? " : 'Already have an account? '}
          <button onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError(''); }}
            className="text-primary-400 hover:text-primary-300 font-medium transition">
            {mode === 'login' ? 'Sign Up' : 'Sign In'}
          </button>
        </p>
      </div>
    </div>
  );
}
