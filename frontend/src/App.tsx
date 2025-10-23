import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Box } from '@mui/material';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import ImageUpload from './pages/ImageUpload';
import ImageViewer from './pages/ImageViewer';
import AnnotationWorkspace from './pages/AnnotationWorkspace';
import ReportsPage from './pages/ReportsPage';
import LineagePage from './pages/LineagePage';
import LoginPage from './pages/LoginPage';
import { AuthProvider, useAuth } from './contexts/AuthContext';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  return user ? <>{children}</> : <Navigate to="/login" />;
}

function App() {
  return (
    <AuthProvider>
      <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
        <Navbar />
        <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="/upload" element={<ProtectedRoute><ImageUpload /></ProtectedRoute>} />
            <Route path="/images" element={<ProtectedRoute><ImageViewer /></ProtectedRoute>} />
            <Route path="/images/:id" element={<ProtectedRoute><AnnotationWorkspace /></ProtectedRoute>} />
            <Route path="/reports" element={<ProtectedRoute><ReportsPage /></ProtectedRoute>} />
            <Route path="/lineage" element={<ProtectedRoute><LineagePage /></ProtectedRoute>} />
          </Routes>
        </Box>
      </Box>
    </AuthProvider>
  );
}

export default App;
