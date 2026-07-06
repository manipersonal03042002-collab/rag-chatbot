import React, { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import useAuthStore from './store/authStore';
import { ChatProvider } from './context/ChatContext';
import MainLayout from './layouts/MainLayout';
import ChatPage from './pages/ChatPage';
import UploadPage from './pages/UploadPage';
import AdminPage from './pages/AdminPage';
import SettingsPage from './pages/SettingsPage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import ModeSelectionPage from './pages/ModeSelectionPage';

const ProtectedRoute = () => {
  const { user, loading } = useAuthStore();
  if (loading) return <div className="flex h-screen items-center justify-center bg-slate-950 text-white">Loading...</div>;
  return user ? <Outlet /> : <Navigate to="/login" />;
};

const AdminRoute = () => {
  const { user, loading } = useAuthStore();
  if (loading) return <div className="flex h-screen items-center justify-center bg-slate-950 text-white">Loading...</div>;

  // Check if email contains 'admin37'
  const isAdmin = user && (user.role === 'admin' || (user.email && user.email.includes('admin37')));

  return isAdmin ? <Outlet /> : <Navigate to="/" />;
};

const App = () => {
  const initialize = useAuthStore((state) => state.initialize);

  useEffect(() => {
    initialize();
  }, [initialize]);

  return (
    <ChatProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />

          <Route element={<ProtectedRoute />}>
            <Route element={<MainLayout />}>
              <Route path="/" element={<ModeSelectionPage />} />
              <Route path="/chat" element={<ChatPage />} />
              <Route path="/upload" element={<UploadPage />} />
              <Route path="/settings" element={<SettingsPage />} />

              <Route element={<AdminRoute />}>
                <Route path="/admin" element={<AdminPage />} />
              </Route>
            </Route>
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ChatProvider>
  );
};

export default App;
