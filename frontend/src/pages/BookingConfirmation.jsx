
import { useLocation, useNavigate } from 'react-router-dom'
import Navbar from '../components/Navbar'
import './BookingConfirmation.css'

function BookingConfirmation() {
  const navigate = useNavigate()
  const location = useLocation()

  const booking = location.state?.booking

  const formatDate = (date) => {
    if (!date) return 'N/A'

    const parsedDate = new Date(date)

    if (Number.isNaN(parsedDate.getTime())) {
      return 'N/A'
    }

    return parsedDate.toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
    })
  }

  if (!booking) {
    return (
      <>
        <Navbar />

        <div className="confirmation-empty">
          <h2>No booking information found.</h2>

          <p>
            Please book an event to view your confirmation.
          </p>

          <button onClick={() => navigate('/')}>
            Explore Events
          </button>
        </div>
      </>
    )
  }

  return (
    <>
      <Navbar />

      <div className="confirmation-page">
        <div className="confirmation-card">

          {/* Success Icon */}
          <div className="confirmation-success-icon">
            ✓
          </div>

          <h1>Booking Confirmed!</h1>

          <p className="confirmation-subtitle">
            Your tickets have been booked successfully.
          </p>

          {/* Status */}
          <div className="confirmation-status">
            {booking.status || 'confirmed'}
          </div>

          {/* Booking Details */}
          <div className="confirmation-details">
            <h3>Booking Details</h3>

            <div className="confirmation-row">
              <span>Booking ID</span>
              <strong>#{booking.id}</strong>
            </div>

            <div className="confirmation-row">
              <span>Event</span>
              <strong>{booking.event_name}</strong>
            </div>

            <div className="confirmation-row">
              <span>Event Code</span>
              <strong>{booking.event_code}</strong>
            </div>

            <div className="confirmation-row">
              <span>Event Date</span>
              <strong>{formatDate(booking.event_date)}</strong>
            </div>

            <div className="confirmation-row">
              <span>Tickets</span>
              <strong>{booking.tickets}</strong>
            </div>

            <div className="confirmation-row total-row">
              <span>Total Amount</span>
              <strong>₹{booking.total_price}</strong>
            </div>
          </div>

          {/* Actions */}
          <div className="confirmation-actions">

            <button
              className="confirmation-home-btn"
              onClick={() => navigate('/')}
            >
              Explore More Events
            </button>

            <button
              className="confirmation-bookings-btn"
              onClick={() => navigate('/my-bookings')}
            >
              View My Bookings
            </button>

          </div>

        </div>
      </div>
    </>
  )
}

export default BookingConfirmation
