import axios from 'axios';

// API base URL - uses Vite proxy in development
const API_BASE_URL = '/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Token ${token}`;
    }
    return config;
});

// Handle auth errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// Auth endpoints
export const authAPI = {
    register: (username, email, password) =>
        api.post('/auth/register/', { username, email, password }),

    login: (username, password) =>
        api.post('/auth/login/', { username, password }),

    logout: () => api.post('/auth/logout/'),

    getCurrentUser: () => api.get('/auth/user/'),
};

// Data endpoints
export const dataAPI = {
    uploadCSV: (file) => {
        const formData = new FormData();
        formData.append('file', file);
        return api.post('/upload/', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
    },

    getHistory: () => api.get('/history/'),

    getSessionDetail: (sessionId) => api.get(`/session/${sessionId}/`),

    getSummary: (sessionId) => api.get(`/summary/${sessionId}/`),

    getReport: (sessionId) =>
        api.get(`/report/${sessionId}/`, { responseType: 'blob' }),

    deleteSession: (sessionId) => api.delete(`/session/${sessionId}/delete/`),
};

export default api;
