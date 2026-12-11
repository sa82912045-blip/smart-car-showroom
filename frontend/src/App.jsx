


import { useEffect, useState } from 'react'
import './App.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const initialCarForm = {
  make: 'Toyota',
  model: '',
  year: 2020,
  price: 45,
  mileage: 50000,
  city: 'Lahore',
  condition: 'Used',
  fuel: 'Petrol',
  transmission: 'Automatic'
}

function App() {
  // Car Inventory
  const [cars, setCars] = useState([])
  // List Your Car Form
const [listingForm, setListingForm] = useState({
  seller_name: '',
  seller_phone: '',
  make: '',
  model: '',
  year: '',
  price_lakh: '',
  mileage_km: '',
  city: '',
  condition: 'Used',
  fuel: 'Petrol',
  transmission: 'Automatic',
  description: ''
})

  const [listingMessage, setListingMessage] = useState('')
  const [listingLoading, setListingLoading] = useState(false)
  const [publicListings, setPublicListings] = useState([])
  const [listingsLoading, setListingsLoading] = useState(true)
  const [listingsError, setListingsError] = useState('')
  const [loading, setLoading] = useState(true)
  const [selectedCar, setSelectedCar] = useState(null)
  const [carMessage, setCarMessage] = useState('')
  const [carSaving, setCarSaving] = useState(false)

  const [agentMessages, setAgentMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! Tell me your budget and car preferences. I will help you find suitable cars.'
    }
  ])

  const [agentInput, setAgentInput] = useState('')

  // Admin Car Form
  const [carForm, setCarForm] = useState(initialCarForm)
  const [editingCarId, setEditingCarId] = useState(null)
  const [carFormMessage, setCarFormMessage] = useState('')
  const [carFormLoading, setCarFormLoading] = useState(false)

  // ML Price Estimator
  const [priceForm, setPriceForm] = useState({
    make: 'Toyota',
    model_name: 'Corolla',
    year: 2020,
    mileage_km: 50000,
    fuel: 'Petrol',
    transmission: 'Automatic'
  })

  const [priceResult, setPriceResult] = useState(null)
  const [priceLoading, setPriceLoading] = useState(false)

  // Selling Request
  const [sellingForm, setSellingForm] = useState({
    customer_name: '',
    phone: '',
    make: 'Toyota',
    model_name: '',
    year: 2020,
    mileage_km: 50000,
    fuel: 'Petrol',
    transmission: 'Automatic'
  })

  const [sellingResult, setSellingResult] = useState(null)
  const [sellingLoading, setSellingLoading] = useState(false)

  // Inspection Request
  const [inspectionForm, setInspectionForm] = useState({
    customer_name: '',
    phone: '',
    make: '',
    model: '',
    year: 2020,
    city: '',
    preferred_date: '',
    notes: ''
  })

  const [inspectionResult, setInspectionResult] = useState(null)
  const [inspectionLoading, setInspectionLoading] = useState(false)

  // Maintenance Request
  const [maintenanceForm, setMaintenanceForm] = useState({
    customer_name: '',
    phone: '',
    make: '',
    model: '',
    year: 2020,
    city: '',
    service_type: 'General Maintenance',
    preferred_date: '',
    notes: ''
  })

  const [maintenanceResult, setMaintenanceResult] = useState(null)
  const [maintenanceLoading, setMaintenanceLoading] = useState(false)

  // AI Buying Agent
  const [message, setMessage] = useState('')
  const [agentReply, setAgentReply] = useState('')
  const [agentLoading, setAgentLoading] = useState(false)
  // Admin Authentication
  const [adminToken, setAdminToken] = useState(
    sessionStorage.getItem('adminToken') || ''
  )
  const [adminUsername, setAdminUsername] = useState('')
  const [adminPassword, setAdminPassword] = useState('')
  const [adminLoginError, setAdminLoginError] = useState('')
  const [adminLoginLoading, setAdminLoginLoading] = useState(false)
  // Admin Dashboard
const [adminData, setAdminData] = useState({
  selling: [],
  inspection: [],
  maintenance: [],
  listings: []
})

  const [adminLoading, setAdminLoading] = useState(false)
  const [adminError, setAdminError] = useState('')

  // Fetch Cars
  const fetchCars = async () => {
    try {
      const response = await fetch(`${API}/api/cars/`)

      if (!response.ok) {
        throw new Error('Unable to load cars')
      }

      const data = await response.json()
      setCars(data.cars || [])
    } catch (error) {
      console.error('Car loading error:', error)
    } finally {
      setLoading(false)
    }
  }

  // Fetch Approved Marketplace Listings
  const fetchPublicListings = async () => {
    try {
      setListingsLoading(true)
      setListingsError('')

      const response = await fetch(`${API}/api/listings/`)

      if (!response.ok) {
        throw new Error('Unable to load marketplace listings')
      }

      const data = await response.json()
      setPublicListings(data.listings || [])
    } catch (error) {
      setListingsError(error.message)
    } finally {
      setListingsLoading(false)
    }
  }

  // Handle Listing Form Changes
  const handleListingChange = (event) => {
    const { name, value } = event.target

    setListingForm((previous) => ({
      ...previous,
      [name]: value
    }))
  }

  // Submit Car Listing
  const submitCarListing = async (event) => {
    event.preventDefault()
    setListingLoading(true)
    setListingMessage('')

    try {
      const response = await fetch(`${API}/api/listings/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...listingForm,
          year: Number(listingForm.year),
          price_lakh: Number(listingForm.price_lakh),
          mileage_km: Number(listingForm.mileage_km)
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Please check the information and try again.'
        )
      }

      setListingMessage(
        `Your car listing was submitted successfully! Listing ID: ${data.listing_id}. It is waiting for admin approval.`
      )

      setListingForm({
        seller_name: '',
        seller_phone: '',
        make: '',
        model: '',
        year: '',
        price_lakh: '',
        mileage_km: '',
        city: '',
        condition: 'Used',
        fuel: 'Petrol',
        transmission: 'Automatic',
        description: ''
      })
    } catch (error) {
      setListingMessage(error.message)
    } finally {
      setListingLoading(false)
    }
  }

  // Load data when the app starts
  useEffect(() => {
    fetchCars()
    fetchPublicListings()
  }, [])
  // Car Form Input Handler
  const handleCarFormChange = (event) => {
    const { name, value } = event.target

    setCarForm((previous) => ({
      ...previous,
      [name]: value
    }))
  }

  // Edit Car
  const handleEditCar = (car) => {
    setEditingCarId(car.id)

    setCarForm({
      make: car.make || 'Toyota',
      model: car.model || '',
      year: car.year || 2020,
      price: car.price_lakh || 0,
      mileage: car.mileage_km || 0,
      city: car.city || 'Lahore',
      condition: car.condition || 'Used',
      fuel: car.fuel || 'Petrol',
      transmission: car.transmission || 'Automatic'
    })

    setCarFormMessage('Editing selected car')
    scrollToSection('admin')
  }

  // Delete Car
  const handleDeleteCar = async (carId) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this car?'
    )

    if (!confirmed) return

    try {
      const response = await fetch(`${API}/api/cars/${carId}`, {
        method: 'DELETE'
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to delete car')
      }

      alert('Car deleted successfully!')
      setSelectedCar(null)
      await fetchCars()
    } catch (error) {
      alert(error.message)
    }
  }

  // Reset Car Form
  const resetCarForm = () => {
    setCarForm(initialCarForm)
    setEditingCarId(null)
    setCarFormMessage('')
  }

  // Add or Update Car
  const saveCar = async (event) => {
    event.preventDefault()
    setCarFormLoading(true)
    setCarFormMessage('')

    const url = editingCarId
      ? `${API}/api/cars/${editingCarId}`
      : `${API}/api/cars/`

    const method = editingCarId ? 'PUT' : 'POST'

    try {
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          make: carForm.make,
          model: carForm.model,
          year: Number(carForm.year),
          price: Number(carForm.price),
          mileage: Number(carForm.mileage),
          city: carForm.city,
          condition: carForm.condition,
          fuel: carForm.fuel,
          transmission: carForm.transmission
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to save car')
      }

      await fetchCars()
      setCarForm(initialCarForm)
      setEditingCarId(null)
      setCarFormMessage(data.message || 'Car saved successfully')
    } catch (error) {
      setCarFormMessage(error.message)
    } finally {
      setCarFormLoading(false)
    }
  }


  // ML Price Prediction
  const estimatePrice = async (event) => {
    event.preventDefault()
    setPriceLoading(true)
    setPriceResult(null)

    try {
      const response = await fetch(`${API}/api/price/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(priceForm)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Prediction failed')
      }

      setPriceResult(data.prediction)
    } catch (error) {
      setPriceResult({ error: error.message })
    } finally {
      setPriceLoading(false)
    }
  }

  // Submit Selling Request
  const submitSellingRequest = async (event) => {
    event.preventDefault()
    setSellingLoading(true)
    setSellingResult(null)

    try {
      const response = await fetch(`${API}/api/selling/submit`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(sellingForm)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Submission failed')
      }

      setSellingResult(data.result)
    } catch (error) {
      setSellingResult({ error: error.message })
    } finally {
      setSellingLoading(false)
    }
  }

  // Submit Inspection Request
  const submitInspectionRequest = async (event) => {
    event.preventDefault()
    setInspectionLoading(true)
    setInspectionResult(null)

    try {
      const response = await fetch(`${API}/api/inspection/book`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(inspectionForm)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Inspection booking failed')
      }

      setInspectionResult(data)
    } catch (error) {
      setInspectionResult({ error: error.message })
    } finally {
      setInspectionLoading(false)
    }
  }

  // Submit Maintenance Request
  const submitMaintenanceRequest = async (event) => {
    event.preventDefault()
    setMaintenanceLoading(true)
    setMaintenanceResult(null)

    try {
      const response = await fetch(`${API}/api/maintenance/book`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(maintenanceForm)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Maintenance request failed')
      }

      setMaintenanceResult(data)
    } catch (error) {
      setMaintenanceResult({ error: error.message })
    } finally {
      setMaintenanceLoading(false)
    }
  }

  // AI Buying Agent
  const sendMessage = async (event) => {
    event.preventDefault()

    const userMessage = agentInput.trim()
    if (!userMessage) return

    setAgentMessages((previous) => [
      ...previous,
      { role: 'user', content: userMessage }
    ])

    setAgentInput('')
    setAgentLoading(true)

    try {
      const response = await fetch(`${API}/api/agent/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: userMessage })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'AI Agent failed')
      }

      setAgentMessages((previous) => [
        ...previous,
        { role: 'assistant', content: data.response }
      ])
    } catch (error) {
      setAgentMessages((previous) => [
        ...previous,
        { role: 'assistant', content: 'Error: ' + error.message }
      ])
    } finally {
      setAgentLoading(false)
    }
  }
  const handleAdminLogin = async (event) => {
  event.preventDefault()

  setAdminLoginLoading(true)
  setAdminLoginError('')

  try {
    const response = await fetch(`${API}/api/admin/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: adminUsername,
        password: adminPassword
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Admin login failed')
    }

    sessionStorage.setItem('adminToken', data.access_token)
    setAdminToken(data.access_token)
    setAdminPassword('')

    await loadAdminDashboard(data.access_token)

  } catch (error) {
    setAdminLoginError(error.message)
  } finally {
    setAdminLoginLoading(false)
  }
}
  // Load Admin Dashboard
const loadAdminDashboard = async (token = adminToken) => {
  if (!token) {
    setAdminError('Please login as admin first.')
    return
  }

  setAdminLoading(true)
  setAdminError('')

  try {
    const headers = {
      Authorization: `Bearer ${token}`
    }

    const [
      sellingRes,
      inspectionRes,
      maintenanceRes,
      listingsRes
    ] = await Promise.all([
      fetch(`${API}/api/admin/selling-requests`, { headers }),
      fetch(`${API}/api/admin/inspection-requests`, { headers }),
      fetch(`${API}/api/admin/maintenance-requests`, { headers }),
      fetch(`${API}/api/admin/car-listings/pending`, { headers })
    ])

    const responses = [
      sellingRes,
      inspectionRes,
      maintenanceRes,
      listingsRes
    ]

    if (responses.some((res) => res.status === 401)) {
      sessionStorage.removeItem('adminToken')
      setAdminToken('')
      setAdminData({
        selling: [],
        inspection: [],
        maintenance: [],
        listings: []
      })
      setAdminError('Your admin session expired. Please login again.')
      return
    }

    if (responses.some((res) => !res.ok)) {
      throw new Error('Could not load admin data. Please try again.')
    }

    const [selling, inspection, maintenance, listings] =
      await Promise.all([
        sellingRes.json(),
        inspectionRes.json(),
        maintenanceRes.json(),
        listingsRes.json()
      ])

    setAdminData({
      selling: selling.requests || [],
      inspection: inspection.requests || [],
      maintenance: maintenance.requests || [],
      listings: listings.listings || []
    })

  } catch (error) {
    setAdminError(error.message)
  } finally {
    setAdminLoading(false)
  }
}
// Approve or Reject Marketplace Listing
const updateListingStatus = async (listingId, newStatus) => {
  if (!adminToken) {
    setAdminError('Please login as admin first.')
    return
  }

  try {
    setAdminError('')

    const response = await fetch(
      `${API}/api/admin/car-listings/${listingId}`,
      {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${adminToken}`
        },
        body: JSON.stringify({
          status: newStatus
        })
      }
    )

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.detail || 'Could not update listing status.')
    }

    await loadAdminDashboard(adminToken)

  } catch (error) {
    setAdminError(error.message)
  }
}
   // Update Admin Request Status
  const updateAdminStatus = async (type, requestId, newStatus) => {
    const endpoints = {
      selling: 'selling-requests',
      inspection: 'inspection-requests',
      maintenance: 'maintenance-requests'
    }

    try {
      const response = await fetch(
        `${API}/api/admin/${endpoints[type]}/${requestId}`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${adminToken}`
          },
          body: JSON.stringify({ status: newStatus })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Status update failed')
      }

      await loadAdminDashboard()
    } catch (error) {
      setAdminError(error.message)
    }
  }

  // Delete Admin Request
  const deleteAdminRequest = async (type, requestId) => {
    const confirmed = window.confirm(
      'Are you sure you want to permanently delete this request?'
    )

    if (!confirmed) return

    const endpoints = {
      selling: 'selling-requests',
      inspection: 'inspection-requests',
      maintenance: 'maintenance-requests'
    }

    try {
      setAdminError('')

      const response = await fetch(
        `${API}/api/admin/${endpoints[type]}/${requestId}`,
        {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${adminToken}`
          }
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Request deletion failed')
      }

      await loadAdminDashboard()
      alert('Request deleted successfully!')
    } catch (error) {
      setAdminError(error.message)
    }
  }
  // Navigation Helper
  const scrollToSection = (id) => {
    document.getElementById(id)?.scrollIntoView({
      behavior: 'smooth'
    })
  }

  // Keep your existing return (...) JSX below this line.
  // PART 2 STARTS HERE

  return (
    <div className="app">

      {/* NAVBAR */}
      <nav className="navbar">
        <h2>
          Auto<span>Hub</span>
        </h2>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#cars">Buy Cars</a>
          <a href="#marketplace">Live Marketplace</a>
          <a href="#estimator">Price Estimator</a>
          <a href="#selling">Sell Cars</a>
          <a href="#inspection">Inspection</a>
          <a href="#maintenance">Maintenance</a>
          <a href="#admin">Admin</a>
          <a href="#agent">AI Agent</a>
        </div>

        <button
          className="login-btn"
          onClick={() => scrollToSection('admin')}
        >
          Admin
        </button>
      </nav>

      {/* HERO */}
      <section className="hero" id="home">
        <div className="hero-content">
          <p className="tagline">
            YOUR SMART CAR MARKETPLACE
          </p>

          <h1>Find Your Perfect Car With AI</h1>

          <p>
            Explore cars, estimate prices with Machine Learning
            and get assistance from our AI agents.
          </p>

          <div className="hero-buttons">
            <button onClick={() => scrollToSection('cars')}>
              Explore Cars
            </button>

            <button
              className="secondary-btn"
              onClick={() => scrollToSection('selling')}
            >
              Sell Your Car
            </button>
          </div>
        </div>
      </section>

 {/* AVAILABLE CARS */}
<section className="cars-section" id="cars">
  <h2>Explore Available Cars</h2>
  <p>Browse cars currently listed in our database.</p>

  {loading ? (
    <p>Loading cars...</p>
  ) : cars.length === 0 ? (
    <p>No cars available.</p>
  ) : (
    <div className="cars-grid">
      {cars.slice(0, 12).map((car) => (
        <div className="car-card" key={car.id}>
          <div className="car-image">
            {car.make} {car.model}
          </div>

          <div className="car-details">
            <h3>{car.make} {car.model}</h3>

            <p>Year: {car.year}</p>
            <p>
              Mileage: {Number(car.mileage_km).toLocaleString()} km
            </p>
            <p>City: {car.city}</p>
            <p>Fuel: {car.fuel || 'Not specified'}</p>
            <p>Transmission: {car.transmission || 'Not specified'}</p>
            <p>Condition: {car.condition}</p>

            <h3 className="car-price">
              PKR {car.price_lakh} Lakh
            </h3>

            <button onClick={() => setSelectedCar(car)}>
              View Details
            </button>

            <button onClick={() => handleEditCar(car)}>
              Edit Car
            </button>

            <button
              type="button"
              className="delete-btn"
              onClick={() => handleDeleteCar(car.id)}
            >
              Delete Car
            </button>
          </div>
        </div>
      ))}
    </div>
  )}
</section>

{/* CAR DETAILS MODAL */}
{selectedCar && (
  <div className="car-modal-overlay">
    <div className="car-modal">
      <button
        className="close-modal"
        onClick={() => setSelectedCar(null)}
      >
        ×
      </button>

      <h2>
        {selectedCar.make} {selectedCar.model}
      </h2>

      <p>Year: {selectedCar.year}</p>

      <p>
        Mileage: {Number(selectedCar.mileage_km).toLocaleString()} km
      </p>

      <p>City: {selectedCar.city}</p>
      <p>Condition: {selectedCar.condition}</p>
      <p>Fuel: {selectedCar.fuel || 'Not specified'}</p>
      <p>Transmission: {selectedCar.transmission || 'Not specified'}</p>

      <h3>PKR {selectedCar.price_lakh} Lakh</h3>

      <button onClick={() => setSelectedCar(null)}>
        Close Details
      </button>
    </div>
  </div>
)}
{/* PUBLIC CAR MARKETPLACE */}
<section className="cars-section" id="marketplace">
  <h2>Live Car Marketplace</h2>
  <p>Explore cars approved by our admin team.</p>

  <button
    type="button"
    className="primary-btn"
    onClick={fetchPublicListings}
    disabled={listingsLoading}
  >
    {listingsLoading ? 'Refreshing...' : 'Refresh Listings'}
  </button>

  {listingsLoading ? (
    <p>Loading marketplace listings...</p>
  ) : listingsError ? (
    <p>{listingsError}</p>
  ) : publicListings.length === 0 ? (
    <p>No approved listings available.</p>
  ) : (
    <div className="cars-grid">
      {publicListings.map((car) => (
        <div className="car-card" key={car.id}>
          <div className="car-image">
            {car.make} {car.model}
          </div>

          <div className="car-details">
            <h3>{car.make} {car.model}</h3>

            <p>Year: {car.year}</p>
            <p>
              Mileage: {Number(car.mileage_km).toLocaleString()} km
            </p>
            <p>City: {car.city}</p>
            <p>Condition: {car.condition}</p>
            <p>Fuel: {car.fuel}</p>
            <p>Transmission: {car.transmission}</p>

            <h3 className="car-price">
              PKR {car.price_lakh} Lakh
            </h3>

            <span className="status-badge approved">
              Admin Approved
            </span>
          </div>
        </div>
      ))}
    </div>
  )}</section>
{/* LIST YOUR CAR */}
<section className="section section-light" id="list-your-car">
  <div className="container">
    <div className="section-heading">
      <span className="section-tag">SELL YOUR CAR</span>
      <h2>List Your Car</h2>
      <p>Submit your car details for admin approval.</p>
    </div>

    <div className="form-card">
      {listingMessage && (
        <p className="form-message">{listingMessage}</p>
      )}

      <form onSubmit={submitCarListing} className="listing-form">
        <div className="form-grid">
          <div className="form-group">
            <label>Your Name</label>
            <input name="seller_name" placeholder="Your Name"
              value={listingForm.seller_name}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Phone Number</label>
            <input type="tel" name="seller_phone" placeholder="Phone Number"
              value={listingForm.seller_phone}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Car Make</label>
            <input name="make" placeholder="e.g. Toyota"
              value={listingForm.make}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Car Model</label>
            <input name="model" placeholder="e.g. Corolla"
              value={listingForm.model}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Manufacturing Year</label>
            <input type="number" name="year" placeholder="e.g. 2022"
              min="1900" max="2100"
              value={listingForm.year}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Price (Lakh)</label>
            <input type="number" name="price_lakh"
              placeholder="e.g. 45" min="0.01" step="0.01"
              value={listingForm.price_lakh}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Mileage (KM)</label>
            <input type="number" name="mileage_km"
              placeholder="e.g. 50000" min="0"
              value={listingForm.mileage_km}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>City</label>
            <input name="city" placeholder="e.g. Lahore"
              value={listingForm.city}
              onChange={handleListingChange} required />
          </div>

          <div className="form-group">
            <label>Car Condition</label>
            <select name="condition" value={listingForm.condition}
              onChange={handleListingChange} required>
              <option value="Used">Used</option>
              <option value="New">New</option>
            </select>
          </div>

          <div className="form-group">
            <label>Fuel Type</label>
            <select name="fuel" value={listingForm.fuel}
              onChange={handleListingChange} required>
              <option value="Petrol">Petrol</option>
              <option value="Diesel">Diesel</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Electric">Electric</option>
            </select>
          </div>

          <div className="form-group">
            <label>Transmission</label>
            <select name="transmission" value={listingForm.transmission}
              onChange={handleListingChange} required>
              <option value="Automatic">Automatic</option>
              <option value="Manual">Manual</option>
            </select>
          </div>

          <div className="form-group">
            <label>Description</label>
            <textarea name="description"
              placeholder="Describe your car"
              rows="3"
              value={listingForm.description}
              onChange={handleListingChange} />
          </div>
        </div>

        <button type="submit" className="primary-btn"
          disabled={listingLoading}>
          {listingLoading ? "Submitting..." : "Submit Car Listing"}
        </button>
      </form>
    </div>
  </div>
</section>
      {/* PRICE ESTIMATOR */}
      <section className="section" id="estimator">
        <div className="container">
          <div className="section-heading">
            <span className="section-tag">ML FEATURE</span>
            <h2>Car Price Estimator</h2>
            <p>Enter car details to get an estimated market price using our Machine Learning model.</p>
          </div>

          <div className="form-card">
            <form onSubmit={estimatePrice}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Car Make</label>
                  <input
                    type="text"
                    name="make"
                    value={priceForm.make}
                    onChange={(e) =>
                      setPriceForm({ ...priceForm, make: e.target.value })
                    }
                    placeholder="e.g. Toyota"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Model</label>
                  <input
                    type="text"
                    name="model_name"
                    value={priceForm.model_name}
                    onChange={(e) =>
                      setPriceForm({ ...priceForm, model_name: e.target.value })
                    }
                    placeholder="e.g. Corolla"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Year</label>
                  <input
                    type="number"
                    name="year"
                    value={priceForm.year}
                    onChange={(e) =>
                      setPriceForm({ ...priceForm, year: e.target.value })
                    }
                    placeholder="e.g. 2020"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Mileage (KM)</label>
                  <input
                    type="number"
                    name="mileage_km"
                    value={priceForm.mileage_km}
                    onChange={(e) =>
                      setPriceForm({ ...priceForm, mileage_km: e.target.value })
                    }
                    placeholder="e.g. 50000"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Fuel Type</label>
                  <select
                    name="fuel"
                    value={priceForm.fuel}
                    onChange={(e) =>
                      setPriceForm({ ...priceForm, fuel: e.target.value })
                    }
                    required
                  >
                    <option value="">Select fuel</option>
                    <option value="Petrol">Petrol</option>
                    <option value="Diesel">Diesel</option>
                    <option value="Hybrid">Hybrid</option>
                    <option value="Electric">Electric</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Transmission</label>
                  <select
                    name="transmission"
                    value={priceForm.transmission}
                    onChange={(e) =>
                      setPriceForm({
                        ...priceForm,
                        transmission: e.target.value,
                      })
                    }
                    required
                  >
                    <option value="">Select transmission</option>
                    <option value="Manual">Manual</option>
                    <option value="Automatic">Automatic</option>
                  </select>
                </div>
              </div>

              <button type="submit" className="primary-btn" disabled={priceLoading}>
                {priceLoading ? "Calculating..." : "Estimate Car Price"}
              </button>
            </form>

            {priceResult && (
              <div className="result-card">
                <h3>Estimated Car Price</h3>
                <h2>
                  PKR{" "}
                  {Number(
                    priceResult.predicted_price_pkr ??
                    priceResult.predicted_price ??
                    0
                  ).toLocaleString("en-PK")}
                </h2>
                <p>
                  This is an estimated value generated by the Machine Learning
                  model. Actual market prices may vary.
                </p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* SELL YOUR CAR */}
      <section className="section section-light" id="selling">
        <div className="container">
          <div className="section-heading">
            <span className="section-tag">SELL YOUR CAR</span>
            <h2>Want to Sell Your Car?</h2>
            <p>Submit your car details and our team will contact you.</p>
          </div>

          <div className="form-card">
            <form onSubmit={submitSellingRequest}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Car Make</label>
                  <input
                    type="text"
                    value={sellingForm.make}
                    onChange={(e) =>
                      setSellingForm({ ...sellingForm, make: e.target.value })
                    }
                    placeholder="e.g. Honda"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Car Model</label>
                  <input
                    type="text"
                    value={sellingForm.model_name}
                    onChange={(e) =>
                      setSellingForm({
                        ...sellingForm,
                        model_name: e.target.value,
                      })
                    }
                    placeholder="e.g. Civic"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Year</label>
                  <input
                    type="number"
                    value={sellingForm.year}
                    onChange={(e) =>
                      setSellingForm({ ...sellingForm, year: e.target.value })
                    }
                    placeholder="e.g. 2021"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Mileage (KM)</label>
                  <input
                    type="number"
                    value={sellingForm.mileage_km}
                    onChange={(e) =>
                      setSellingForm({
                        ...sellingForm,
                        mileage_km: e.target.value,
                      })
                    }
                    placeholder="e.g. 30000"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Fuel Type</label>
                  <select
                    value={sellingForm.fuel}
                    onChange={(e) =>
                      setSellingForm({ ...sellingForm, fuel: e.target.value })
                    }
                    required
                  >
                    <option value="">Select fuel</option>
                    <option value="Petrol">Petrol</option>
                    <option value="Diesel">Diesel</option>
                    <option value="Hybrid">Hybrid</option>
                    <option value="Electric">Electric</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Transmission</label>
                  <select
                    value={sellingForm.transmission}
                    onChange={(e) =>
                      setSellingForm({
                        ...sellingForm,
                        transmission: e.target.value,
                      })
                    }
                    required
                  >
                    <option value="">Select transmission</option>
                    <option value="Manual">Manual</option>
                    <option value="Automatic">Automatic</option>
                  </select>
                </div>
              </div>

              <button
                type="submit"
                className="primary-btn"
                disabled={sellingLoading}
              >
                {sellingLoading ? "Submitting..." : "Submit Selling Request"}
              </button>
            </form>

            {sellingResult && (
              <div className="result-card">
                <h3>Request Submitted</h3>
                <p>
                  {typeof sellingResult === "string"
                    ? sellingResult
                    : sellingResult.message || "Your selling request has been submitted successfully."}
                </p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* PART 4 STARTS HERE */}
            {/* INSPECTION BOOKING */}
      <section className="section" id="inspection">
        <div className="container">
          <div className="section-heading">
            <span className="section-tag">CAR INSPECTION</span>
            <h2>Book a Car Inspection</h2>
            <p>Request a professional inspection for your vehicle.</p>
          </div>

          <div className="form-card">
            <form onSubmit={submitInspectionRequest}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Your Name</label>
                  <input
                    type="text"
                    value={inspectionForm.customer_name}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        customer_name: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Phone Number</label>
                  <input
                    type="tel"
                    value={inspectionForm.phone}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        phone: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Car Make</label>
                  <input
                    type="text"
                    value={inspectionForm.make}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        make: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Car Model</label>
                  <input
                    type="text"
                    value={inspectionForm.model_name}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        model_name: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Preferred Date</label>
                  <input
                    type="date"
                    value={inspectionForm.preferred_date}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        preferred_date: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>City</label>
                  <input
                    type="text"
                    value={inspectionForm.city}
                    onChange={(e) =>
                      setInspectionForm({
                        ...inspectionForm,
                        city: e.target.value,
                      })
                    }
                    required
                  />
                </div>
              </div>

              <button type="submit" className="primary-btn" disabled={inspectionLoading}>
                {inspectionLoading ? "Booking..." : "Book Inspection"}
              </button>
            </form>

            {inspectionResult && (
              <div className="result-card">
                <p>
                  {typeof inspectionResult === "string"
                    ? inspectionResult
                    : inspectionResult.message || "Inspection request submitted successfully."}
                </p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* MAINTENANCE BOOKING */}
      <section className="section section-light" id="maintenance">
        <div className="container">
          <div className="section-heading">
            <span className="section-tag">CAR MAINTENANCE</span>
            <h2>Book Maintenance Service</h2>
            <p>Submit your vehicle maintenance requirements.</p>
          </div>

          <div className="form-card">
            <form onSubmit={submitMaintenanceRequest}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Your Name</label>
                  <input
                    type="text"
                    value={maintenanceForm.customer_name}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        customer_name: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Phone Number</label>
                  <input
                    type="tel"
                    value={maintenanceForm.phone}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        phone: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Car Make</label>
                  <input
                    type="text"
                    value={maintenanceForm.make}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        make: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Car Model</label>
                  <input
                    type="text"
                    value={maintenanceForm.model_name}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        model_name: e.target.value,
                      })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Service Type</label>
                  <select
                    value={maintenanceForm.service_type}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        service_type: e.target.value,
                      })
                    }
                    required
                  >
                    <option value="">Select service</option>
                    <option value="General Service">General Service</option>
                    <option value="Oil Change">Oil Change</option>
                    <option value="Engine Repair">Engine Repair</option>
                    <option value="Brake Service">Brake Service</option>
                    <option value="AC Service">AC Service</option>
                    <option value="Other">Other</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>City</label>
                  <input
                    type="text"
                    value={maintenanceForm.city}
                    onChange={(e) =>
                      setMaintenanceForm({
                        ...maintenanceForm,
                        city: e.target.value,
                      })
                    }
                    required
                  />
                </div>
              </div>

              <button type="submit" className="primary-btn" disabled={maintenanceLoading}>
                {maintenanceLoading ? "Booking..." : "Book Maintenance"}
              </button>
            </form>

            {maintenanceResult && (
              <div className="result-card">
                <p>
                  {typeof maintenanceResult === "string"
                    ? maintenanceResult
                    : maintenanceResult.message || "Maintenance request submitted successfully."}
                </p>
              </div>
            )}
          </div>
        </div>
      </section>


{/* ADMIN DASHBOARD */}
<section className="module-card" id="admin">
  <div className="section-heading">
    <span className="section-tag">ADMIN PANEL</span>
    <h2>Admin Dashboard</h2>
    <p>Manage car inventory and customer requests.</p>
  </div>

  {/* ADD / EDIT CAR */}
  <div className="form-card">
    <h3>{editingCarId ? "Edit Car" : "Add New Car"}</h3>

    {carFormMessage && (
      <p className="form-message">{carFormMessage}</p>
    )}

    <form onSubmit={saveCar}>
      <div className="form-grid">
        <div className="form-group">
          <label>Make</label>
          <input
            type="text"
            name="make"
            value={carForm.make}
            onChange={handleCarFormChange}
            placeholder="e.g. Toyota"
            required
          />
        </div>

        <div className="form-group">
          <label>Model</label>
          <input
            type="text"
            name="model"
            value={carForm.model}
            onChange={handleCarFormChange}
            placeholder="e.g. Corolla"
            required
          />
        </div>

        <div className="form-group">
          <label>Year</label>
          <input
            type="number"
            name="year"
            value={carForm.year}
            onChange={handleCarFormChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Price (Lakh)</label>
          <input
            type="number"
            step="0.01"
            name="price"
            value={carForm.price}
            onChange={handleCarFormChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Mileage (KM)</label>
          <input
            type="number"
            name="mileage"
            value={carForm.mileage}
            onChange={handleCarFormChange}
            required
          />
        </div>

        <div className="form-group">
          <label>City</label>
          <input
            type="text"
            name="city"
            value={carForm.city}
            onChange={handleCarFormChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Condition</label>
          <select
            name="condition"
            value={carForm.condition}
            onChange={handleCarFormChange}
            required
          >
            <option value="Used">Used</option>
            <option value="New">New</option>
          </select>
        </div>

        <div className="form-group">
          <label>Fuel</label>
          <select
            name="fuel"
            value={carForm.fuel}
            onChange={handleCarFormChange}
            required
          >
            <option value="Petrol">Petrol</option>
            <option value="Diesel">Diesel</option>
            <option value="Hybrid">Hybrid</option>
            <option value="Electric">Electric</option>
          </select>
        </div>

        <div className="form-group">
          <label>Transmission</label>
          <select
            name="transmission"
            value={carForm.transmission}
            onChange={handleCarFormChange}
            required
          >
            <option value="Manual">Manual</option>
            <option value="Automatic">Automatic</option>
          </select>
        </div>
      </div>

      <div className="form-actions">
        <button
          type="submit"
          className="primary-btn"
          disabled={carFormLoading}
        >
          {carFormLoading
            ? "Saving..."
            : editingCarId
            ? "Update Car"
            : "Add Car"}
        </button>

        {editingCarId && (
          <button
            type="button"
            className="secondary-btn"
            onClick={resetCarForm}
          >
            Cancel Edit
          </button>
        )}
      </div>
    </form>
  </div>
  {/* ADMIN LOGIN */}
  {!adminToken && (
    <div className="form-card">
      <h3>Admin Login</h3>

      <form onSubmit={handleAdminLogin}>
        <div className="form-group">
          <label>Username</label>
          <input
            type="text"
            value={adminUsername}
            onChange={(e) => setAdminUsername(e.target.value)}
            placeholder="Enter admin username"
            required
          />
        </div>

        <div className="form-group">
          <label>Password</label>
          <input
            type="password"
            value={adminPassword}
            onChange={(e) => setAdminPassword(e.target.value)}
            placeholder="Enter admin password"
            required
          />
        </div>

        {adminLoginError && (
          <p className="error-message">{adminLoginError}</p>
        )}

        <button
          type="submit"
          className="primary-btn"
          disabled={adminLoginLoading}
        >
          {adminLoginLoading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  )}
  {/* MARKETPLACE LISTINGS */}
<div className="admin-requests">
  <div className="admin-header">
    <div>
      <h3>Pending Marketplace Listings</h3>
      <p>Review and manage cars submitted by sellers.</p>
    </div>

    <span className="status-badge pending">
      {adminData.listings?.length || 0} Pending
    </span>
  </div>

  <div className="request-groups">
    {adminData.listings?.length > 0 ? (
      adminData.listings.map((listing) => (
        <div className="request-card" key={listing.id}>
          <div className="request-card-heading">
            <h4>
              {listing.make} {listing.model} ({listing.year})
            </h4>

            <span className="status-badge pending">
              {listing.status}
            </span>
          </div>

          <p><strong>Seller:</strong> {listing.seller_name}</p>
          <p><strong>Phone:</strong> {listing.seller_phone}</p>
          <p><strong>Price:</strong> {listing.price_lakh} Lakh</p>
          <p><strong>Mileage:</strong> {listing.mileage_km} KM</p>
          <p><strong>City:</strong> {listing.city}</p>
          <p><strong>Condition:</strong> {listing.condition}</p>
          <p><strong>Fuel:</strong> {listing.fuel}</p>
          <p><strong>Transmission:</strong> {listing.transmission}</p>
          <p><strong>Description:</strong> {listing.description || 'No description'}</p>

          <div className="form-actions">
            <button
              type="button"
              className="primary-btn"
              onClick={() => updateListingStatus(listing.id, 'approved')}
            >
              Approve Listing
            </button>

            <button
              type="button"
              className="delete-btn"
              onClick={() => updateListingStatus(listing.id, 'rejected')}
            >
              Reject Listing
            </button>
          </div>
        </div>
      ))
    ) : (
      <p>No pending marketplace listings found.</p>
    )}
  </div>
</div>
  {/* CUSTOMER REQUESTS */}
  <div className="admin-requests">
    <div className="admin-header">
      <div>
        <h3>Customer Requests</h3>
        <p>Manage selling, inspection and maintenance requests.</p>
      </div>

      <button
        type="button"
        className="secondary-btn"
        onClick={loadAdminDashboard}
        disabled={adminLoading}
      >
        {adminLoading ? "Loading..." : "Refresh Requests"}
      </button>
    </div>

    {adminError && (
      <p className="error-message">{adminError}</p>
    )}

    <div className="request-groups">


      {/* SELLING REQUESTS */}
      <div className="request-group">
        <h3>Selling Requests</h3>

        {adminData.selling?.length > 0 ? (
          adminData.selling.map((request) => {
            const status = (
              request.status || "Pending"
            ).toLowerCase()

            return (
              <div className="request-card" key={request.id}>
                <div className="request-card-heading">
                  <h4>{request.make} {request.model}</h4>

                  <span className={`status-badge ${status}`}>
                    {request.status || "Pending"}
                  </span>
                </div>

                <p>
                  <strong>Customer:</strong> {request.customer_name}
                </p>
                <p>
                  <strong>Phone:</strong> {request.phone}
                </p>
                <p>
                  <strong>Year:</strong> {request.year}
                </p>

                <div className="request-status-row">
                  <label className="status-label">
                    Update Status
                  </label>

                  <select
                    className={`status-select ${status}`}
                    value={request.status || "Pending"}
                    onChange={(e) =>
                      updateAdminStatus(
                        "selling",
                        request.id,
                        e.target.value
                      )
                    }
                  >
                    <option value="Pending">Pending</option>
                    <option value="Approved">Approved</option>
                    <option value="Rejected">Rejected</option>
                    <option value="Completed">Completed</option>
                  </select>
                </div>

                <button
                  type="button"
                  className="delete-btn"
                  onClick={() =>
                    deleteAdminRequest("selling", request.id)
                  }
                >
                  Delete Request
                </button>
              </div>
            )
          })
        ) : (
          <p>No selling requests found.</p>
        )}
      </div>

      {/* INSPECTION REQUESTS */}
      <div className="request-group">
        <h3>Inspection Requests</h3>

        {adminData.inspection?.length > 0 ? (
          adminData.inspection.map((request) => {
            const status = (
              request.status || "Pending"
            ).toLowerCase()

            return (
              <div className="request-card" key={request.id}>
                <div className="request-card-heading">
                  <h4>{request.make} {request.model}</h4>

                  <span className={`status-badge ${status}`}>
                    {request.status || "Pending"}
                  </span>
                </div>

                <p>
                  <strong>Customer:</strong> {request.customer_name}
                </p>
                <p>
                  <strong>Phone:</strong> {request.phone}
                </p>
                <p>
                  <strong>City:</strong> {request.city}
                </p>

                <div className="request-status-row">
                  <label className="status-label">
                    Update Status
                  </label>

                  <select
                    className={`status-select ${status}`}
                    value={request.status || "Pending"}
                    onChange={(e) =>
                      updateAdminStatus(
                        "inspection",
                        request.id,
                        e.target.value
                      )
                    }
                  >
                    <option value="Pending">Pending</option>
                    <option value="Approved">Approved</option>
                    <option value="Rejected">Rejected</option>
                    <option value="Completed">Completed</option>
                  </select>
                </div>

                <button
                  type="button"
                  className="delete-btn"
                  onClick={() =>
                    deleteAdminRequest("inspection", request.id)
                  }
                >
                  Delete Request
                </button>
              </div>
            )
          })
        ) : (
          <p>No inspection requests found.</p>
        )}
      </div>

      {/* MAINTENANCE REQUESTS */}
      <div className="request-group">
        <h3>Maintenance Requests</h3>

        {adminData.maintenance?.length > 0 ? (
          adminData.maintenance.map((request) => {
            const status = (
              request.status || "Pending"
            ).toLowerCase()

            return (
              <div className="request-card" key={request.id}>
                <div className="request-card-heading">
                  <h4>{request.make} {request.model}</h4>

                  <span className={`status-badge ${status}`}>
                    {request.status || "Pending"}
                  </span>
                </div>

                <p>
                  <strong>Customer:</strong> {request.customer_name}
                </p>
                <p>
                  <strong>Phone:</strong> {request.phone}
                </p>
                <p>
                  <strong>Service:</strong> {request.service_type}
                </p>

                <div className="request-status-row">
                  <label className="status-label">
                    Update Status
                  </label>

                  <select
                    className={`status-select ${status}`}
                    value={request.status || "Pending"}
                    onChange={(e) =>
                      updateAdminStatus(
                        "maintenance",
                        request.id,
                        e.target.value
                      )
                    }
                  >
                    <option value="Pending">Pending</option>
                    <option value="Approved">Approved</option>
                    <option value="Rejected">Rejected</option>
                    <option value="Completed">Completed</option>
                  </select>
                </div>

                <button
                  type="button"
                  className="delete-btn"
                  onClick={() =>
                    deleteAdminRequest("maintenance", request.id)
                  }
                >
                  Delete Request
                </button>
              </div>
            )
          })
        ) : (
          <p>No maintenance requests found.</p>
        )}
      </div>

    </div>
  </div>
</section>

{/* AI BUYING AGENT */}
<section className="module-card section-light" id="agent">
  <div className="section-heading">
    <span className="section-tag">AGENTIC AI</span>
    <h2>AI Car Buying Assistant</h2>
    <p>
      Tell the assistant your budget and preferences. It will search
      available cars and help you compare suitable options.
    </p>
  </div>

  <div className="agent-card">
    <div className="agent-messages">
      {agentMessages.map((message, index) => (
        <div
          className={`agent-message ${message.role}`}
          key={index}
        >
          <strong>
            {message.role === "user" ? "You" : "AI Assistant"}
          </strong>

          <p>{message.content}</p>
        </div>
      ))}
    </div>

    <form onSubmit={sendMessage} className="agent-input-form">
      <input
        type="text"
        value={agentInput}
        onChange={(e) => setAgentInput(e.target.value)}
        placeholder="e.g. Toyota under 50 lakh in Lahore"
        required
      />

      <button
        type="submit"
        className="primary-btn"
        disabled={agentLoading}
      >
        {agentLoading ? "Thinking..." : "Send"}
      </button>
    </form>
  </div>
</section>

      {/* FOOTER */}
      <footer className="footer">
        <div className="container">
          <h2>AutoHub</h2>
          <p>
            Smart Car Showroom powered by Machine Learning and Agentic AI.
          </p>
          <p>
            © {new Date().getFullYear()} AutoHub. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
   );
}

export default App;
