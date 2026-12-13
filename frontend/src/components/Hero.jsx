
import './Hero.css'

function Hero({ search, setSearch }) {
  return (
    <section className="hero">
      <div className="hero-content">
        <span className="hero-tag">
          YOUR NEXT EXPERIENCE STARTS HERE
        </span>

        <h1>
          Discover Events.
          <br />
          <span>Create Memories.</span>
        </h1>

        <p>
          Find amazing concerts, workshops, conferences
          and experiences happening around you.
        </p>

        <div className="hero-search">
          <span>⌕</span>

          <input
            type="text"
            placeholder="Search events..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />

          <button
            onClick={() =>
              document.getElementById('events')?.scrollIntoView({
                behavior: 'smooth'
              })
            }
          >
            Explore Now
          </button>
        </div>

        <div className="hero-note">
          Discover experiences worth remembering.
        </div>
      </div>
    </section>
  )
}

export default Hero
