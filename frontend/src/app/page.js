'use client';
import { AuthProvider } from '@/context/AuthContext';
import { useAuth } from '@/context/AuthContext';
import { useState, useEffect } from 'react';
import AuthPage from '@/components/AuthPage';
import PatientDashboard from '@/components/PatientDashboard';
import DoctorDashboard from '@/components/DoctorDashboard';
import LandingHero from '@/components/LandingHero';

function AppContent() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin" />
          <p className="text-dark-400 animate-pulse-soft">Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) return <LandingHero />;
  if (user.role === 'doctor') return <DoctorDashboard />;
  return <PatientDashboard />;
}

export default function Home() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
