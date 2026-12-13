
import { Routes, Route } from 'react-router-dom'

import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import EventDetails from './components/EventDetails'
import BookingConfirmation from './pages/BookingConfirmation'
import MyBookings from './pages/MyBooking'

import ProtectedRoute from './components/ProtectedRouts'
import AdminRoute from './components/AdminRoute'
import AdminDashboard from './pages/AdminDashboard'
import EventForm from './pages/EventForm'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/events/:id" element={<EventDetails />} />

      <Route element={<ProtectedRoute />}>
        <Route
          path="/booking-confirmation"
          element={<BookingConfirmation />}
        />
        <Route path="/my-bookings" element={<MyBookings />} />
      </Route>

      <Route element={<AdminRoute />}>
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/events/new" element={<EventForm />} />
        <Route path="/admin/events/:id/edit" element={<EventForm />} />
    </Route>
    </Routes>
  )
}

export default App
