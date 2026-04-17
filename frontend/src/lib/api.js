const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

async function request(url, options = {}) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;
  const headers = { ...options.headers };
  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }

  const res = await fetch(`${API_BASE}${url}`, { ...options, headers });
  const data = await res.json().catch(() => null);

  if (!res.ok) {
    const message = data?.detail || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
}

export const api = {
  // Auth
  register: (data) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: (data) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  getProfile: () => request('/api/auth/profile'),

  // Reports
  uploadReport: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return request('/api/reports/upload', { method: 'POST', body: formData });
  },
  getMyReports: () => request('/api/reports/my-reports'),
  getReport: (id) => request(`/api/reports/${id}`),
  deleteReport: (id) => request(`/api/reports/${id}`, { method: 'DELETE' }),

  // Timeline
  getTimeline: () => request('/api/timeline'),

  // Doctor
  getPatients: () => request('/api/patients'),
  getPatientDetail: (id) => request(`/api/patient/${id}`),
  getPatientSummaryPDF: (id) => `${API_BASE}/api/patient/${id}/summary-pdf`,
};
