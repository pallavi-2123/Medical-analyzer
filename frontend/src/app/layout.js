import './globals.css';

export const metadata = {
  title: 'Medical Report Analyzer | AI-Powered Health Timeline',
  description: 'AI-powered medical report analysis system. Upload medical reports, extract health data, build timelines, detect anomalies and drug interactions.',
  keywords: 'medical, health, AI, report analyzer, timeline, anomaly detection',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet" />
      </head>
      <body className="min-h-screen">{children}</body>
    </html>
  );
}
