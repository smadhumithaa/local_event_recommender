import { Routes, Route, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import InterestSelection from './pages/InterestSelection';
import Profile from './pages/Profile';
import EventDetail from './pages/EventDetail';
import SavedEvents from './pages/SavedEvents';
import OrganizerDashboard from './pages/OrganizerDashboard';
import CreateEvent from './pages/CreateEvent';
import ProtectedRoute from './components/ProtectedRoute';
import { useAuth } from './context/AuthContext';

function App() {
  const { logout } = useAuth();
  const location = useLocation();

  // FIX #1: Global scroll reset on route change
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />

      {/* Protected Routes */}
      <Route path="/" element={
        <ProtectedRoute>
          <Dashboard />
        </ProtectedRoute>
      } />

      <Route path="/interests" element={
        <ProtectedRoute>
          <InterestSelection />
        </ProtectedRoute>
      } />

      <Route path="/profile" element={
        <ProtectedRoute>
          <Profile />
        </ProtectedRoute>
      } />

      <Route path="/saved" element={
        <ProtectedRoute>
          <SavedEvents />
        </ProtectedRoute>
      } />

      <Route path="/events/:id" element={
        <ProtectedRoute>
          <EventDetail />
        </ProtectedRoute>
      } />

      {/* Organizer Routes */}
      <Route path="/organizer/dashboard" element={
        <ProtectedRoute>
          <OrganizerDashboard />
        </ProtectedRoute>
      } />

      <Route path="/organizer/create-event" element={
        <ProtectedRoute>
          <CreateEvent />
        </ProtectedRoute>
      } />

      <Route path="/organizer/edit-event/:id" element={
        <ProtectedRoute>
          <CreateEvent />
        </ProtectedRoute>
      } />
    </Routes>
  );
}

export default App;
