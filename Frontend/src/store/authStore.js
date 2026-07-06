import { create } from 'zustand';
import { jwtDecode } from 'jwt-decode';
import api from '../services/api';

const useAuthStore = create((set) => ({
    user: null,
    loading: true,

    initialize: () => {
        const token = localStorage.getItem('token');
        if (token) {
            try {
                const decoded = jwtDecode(token);
                set({ user: { email: decoded.sub, ...decoded }, loading: false });
            } catch (error) {
                console.error("Invalid token", error);
                localStorage.removeItem('token');
                set({ user: null, loading: false });
            }
        } else {
            set({ loading: false });
        }
    },

    login: async (email, password) => {
        try {
            // Backend expects form data, not JSON
            const formData = new URLSearchParams();
            formData.append('username', email);
            formData.append('password', password);

            const response = await api.post('/auth/login', formData, {
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded'
                }
            });
            const { access_token } = response.data;
            localStorage.setItem('token', access_token);
            const decoded = jwtDecode(access_token);
            set({ user: { email: decoded.sub, ...decoded } });
            return decoded;
        } catch (error) {
            throw error;
        }
    },

    signup: async (email, password, fullName) => {
        try {
            await api.post('/auth/signup', { email, password, full_name: fullName });
        } catch (error) {
            throw error;
        }
    },

    logout: () => {
        localStorage.removeItem('token');
        set({ user: null });
    }
}));

export default useAuthStore;
