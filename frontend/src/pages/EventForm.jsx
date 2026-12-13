
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import API from '../services/api'
import Navbar from '../components/Navbar'
import './EventForm.css'

const initialForm = {
  name: '',
  venue: '',
  category: 'concert',
  event_date: '',
  ticket_price: '',
  total_seats: '',
}

function EventForm() {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = Boolean(id)

  const [form, setForm] = useState(initialForm)
  const [image, setImage] = useState(null)
  const [preview, setPreview] = useState('')
  const [loading, setLoading] = useState(false)
  const [fetching, setFetching] = useState(isEdit)
  const [error, setError] = useState('')

  useEffect(() => {
    if (isEdit) fetchEvent()
  }, [id])

  const fetchEvent = async () => {
    try {
      const response = await API.get(`events/${id}`)
      const event = response.data.data

      const date = new Date(event.event_date)
      const localDate = new Date(
        date.getTime() - date.getTimezoneOffset() * 60000
      ).toISOString().slice(0, 16)

      setForm({
        name: event.name,
        venue: event.venue,
        category: event.category,
        event_date: localDate,
        ticket_price: event.ticket_price,
        total_seats: event.total_seats,
      })

      setPreview(event.event_image || '')
    } catch (err) {
      setError('Unable to load event details.')
    } finally {
      setFetching(false)
    }
  }

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  const handleImageChange = (e) => {
    const file = e.target.files[0]

    if (file) {
      setImage(file)
      setPreview(URL.createObjectURL(file))
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (!form.event_date || new Date(form.event_date) <= new Date()) {
      setError('Please select a future event date and time.')
      return
    }

    setLoading(true)

    try {
      const data = new FormData()

      data.append('name', form.name.trim())
      data.append('venue', form.venue.trim())
      data.append('category', form.category)
      data.append(
        'event_date',
        new Date(form.event_date).toISOString()
      )
      data.append('ticket_price', form.ticket_price)

      if (!isEdit) {
        data.append('total_seats', form.total_seats)
      }

      if (image) {
        data.append('event_image', image)
      }

      if (isEdit) {
        await API.patch(`events/${id}`, data)
      } else {
        await API.post('events/', data)
      }

      navigate('/admin')
    } catch (err) {
      const responseData = err.response?.data

      if (responseData?.data) {
        const messages = Object.entries(responseData.data)
          .map(([field, errors]) =>
            `${field}: ${Array.isArray(errors) ? errors.join(', ') : errors}`
          )
        setError(messages.join(' | '))
      } else {
        setError(
          responseData?.message || 'Something went wrong. Please try again.'
        )
      }
    } finally {
      setLoading(false)
    }
  }

  if (fetching) {
    return (
      <>
        <Navbar />
        <p className="event-form-loading">Loading event details...</p>
      </>
    )
  }

  return (
    <>
      <Navbar />

      <div className="event-form-page">
        <div className="event-form-container">

          <Link to="/admin" className="back-admin-link">
            ← Back to Dashboard
          </Link>

          <div className="event-form-heading">
            <p>EVENT MANAGEMENT</p>
            <h1>{isEdit ? 'Edit Event' : 'Create New Event'}</h1>
            <span>
              {isEdit
                ? 'Update your event information.'
                : 'Fill in the details to publish a new event.'}
            </span>
          </div>

          <form onSubmit={handleSubmit} className="event-form">

            <div className="form-section">
              <h2>Basic Information</h2>

              <div className="event-input-group">
                <label>Event Name *</label>
                <input
                  type="text"
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  placeholder="Enter event name"
                  maxLength={200}
                  required
                />
              </div>

              <div className="event-input-group">
                <label>Venue *</label>
                <input
                  type="text"
                  name="venue"
                  value={form.venue}
                  onChange={handleChange}
                  placeholder="Enter event venue"
                  maxLength={255}
                  required
                />
              </div>

              <div className="event-input-group">
                <label>Category *</label>
                <select
                  name="category"
                  value={form.category}
                  onChange={handleChange}
                  required
                >
                  <option value="concert">Concert</option>
                  <option value="conference">Conference</option>
                  <option value="sports">Sports</option>
                  <option value="theatre">Theatre</option>
                </select>
              </div>
            </div>

            <div className="form-section">
              <h2>Schedule and Pricing</h2>

              <div className="event-input-group">
                <label>Event Date and Time *</label>
                <input
                  type="datetime-local"
                  name="event_date"
                  value={form.event_date}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="event-form-grid">
                <div className="event-input-group">
                  <label>Ticket Price (₹) *</label>
                  <input
                    type="number"
                    name="ticket_price"
                    value={form.ticket_price}
                    onChange={handleChange}
                    min="0"
                    step="0.01"
                    placeholder="500"
                    required
                  />
                </div>

                {!isEdit && (
                  <div className="event-input-group">
                    <label>Total Seats *</label>
                    <input
                      type="number"
                      name="total_seats"
                      value={form.total_seats}
                      onChange={handleChange}
                      min="1"
                      step="1"
                      placeholder="100"
                      required
                    />
                  </div>
                )}
              </div>

              {isEdit && (
                <p className="event-form-note">
                  To increase capacity, use the Add Seats feature.
                </p>
              )}
            </div>

            <div className="form-section">
              <h2>Event Image</h2>

              <label className="event-image-upload">
                {preview ? (
                  <img src={preview} alt="Event preview" />
                ) : (
                  <>
                    <span>＋</span>
                    <strong>Upload Event Image</strong>
                    <small>Choose an image from your device</small>
                  </>
                )}

                <input
                  type="file"
                  accept="image/*"
                  onChange={handleImageChange}
                />
              </label>
            </div>

            {error && (
              <div className="event-form-error">
                {error}
              </div>
            )}

            <div className="event-form-actions">
              <Link to="/admin" className="event-cancel-btn">
                Cancel
              </Link>

              <button
                type="submit"
                className="event-submit-btn"
                disabled={loading}
              >
                {loading
                  ? 'Saving...'
                  : isEdit
                    ? 'Update Event'
                    : 'Create Event'}
              </button>
            </div>

          </form>
        </div>
      </div>
    </>
  )
}

export default EventForm
