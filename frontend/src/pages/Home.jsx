
import { useState, useEffect } from 'react'
import Navbar from '../components/Navbar'
import Hero from '../components/Hero'
import EventCard from '../components/EventCard'
import Footer from '../components/Footer'
import API from '../services/api'
import './Home.css'

const categories = [
  'All',
  'concert',
  'conference',
  'workshop',
  'sports',
  'business'
]

function Home() {
  const [events, setEvents] = useState([])
  const [search, setSearch] = useState('')
  const [activeCategory, setActiveCategory] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchEvents()
  }, [])

  const fetchEvents = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await API.get('events/')

      setEvents(response.data.data)
    } catch (err) {
      console.error('Error fetching events:', err)
      setError('Unable to load events. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const filteredEvents = events.filter((event) => {
    const matchesSearch =
      event.name.toLowerCase().includes(search.toLowerCase()) ||
      event.venue.toLowerCase().includes(search.toLowerCase())

    const matchesCategory =
      activeCategory === 'All' ||
      event.category.toLowerCase() === activeCategory.toLowerCase()

    return matchesSearch && matchesCategory
  })

  return (
    <>
      <Navbar />

      <Hero search={search} setSearch={setSearch} />

      <section className="categories-section" id="categories">
        <div className="section-heading">
          <div>
            <span className="section-label">EXPLORE</span>
            <h2>Browse Categories</h2>
          </div>
        </div>

        <div className="category-list">
          {categories.map((category) => (
            <button
              key={category}
              className={`category-btn ${
                activeCategory === category ? 'active' : ''
              }`}
              onClick={() => setActiveCategory(category)}
            >
              {category === 'All'
                ? 'All Events'
                : category.charAt(0).toUpperCase() + category.slice(1)}
            </button>
          ))}
        </div>
      </section>

      <section className="events-section" id="events">
        <div className="section-heading">
          <div>
            <span className="section-label">DON'T MISS OUT</span>
            <h2>Upcoming Events</h2>
            <p>Find your next unforgettable experience.</p>
          </div>
        </div>

        {loading ? (
          <p className="status-message">Loading events...</p>
        ) : error ? (
          <div className="error-message">
            <p>{error}</p>
            <button onClick={fetchEvents}>Try Again</button>
          </div>
        ) : filteredEvents.length > 0 ? (
          <div className="events-grid">
            {filteredEvents.map((event) => (
              <EventCard key={event.id} event={event} />
            ))}
          </div>
        ) : (
          <p className="status-message">
            No events found.
          </p>
        )}
      </section>

      <Footer />
    </>
  )
}

export default Home
