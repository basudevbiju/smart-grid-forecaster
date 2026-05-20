import { useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [formData, setFormData] = useState({
    hour: 12,
    dayofweek: 2,
    month: 5,
    demand_lag_24h: 45000
  })
  const [prediction, setPrediction] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: Number(e.target.value)
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setPrediction(null)
    setLoading(true)

    try {
      const response = await axios.post('http://127.0.0.1:8000/predict', formData)
      setPrediction(response.data.predicted_demand_mw)
    } catch (err) {
      setError("Failed to connect to the API. Is your FastAPI server running?")
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="dashboard-container">
      <header>
        <h1>⚡ Smart Grid Forecaster</h1>
        <p>Real-time XGBoost demand prediction model</p>
      </header>

      <div className="main-content">
        <div className="card form-card">
          <h2>Input Parameters</h2>
          <form onSubmit={handleSubmit}>
            <div className="input-group">
              <label>Hour of Day (0-23)</label>
              <input type="number" name="hour" min="0" max="23" value={formData.hour} onChange={handleChange} required />
            </div>
            <div className="input-group">
              <label>Day of Week (0=Mon, 6=Sun)</label>
              <input type="number" name="dayofweek" min="0" max="6" value={formData.dayofweek} onChange={handleChange} required />
            </div>
            <div className="input-group">
              <label>Month (1-12)</label>
              <input type="number" name="month" min="1" max="12" value={formData.month} onChange={handleChange} required />
            </div>
            <div className="input-group">
              <label>Demand 24h Ago (Megawatts)</label>
              <input type="number" name="demand_lag_24h" value={formData.demand_lag_24h} onChange={handleChange} required />
            </div>
            <button type="submit" disabled={loading}>
              {loading ? "Calculating..." : "Predict Demand"}
            </button>
          </form>
        </div>

        <div className="card result-card">
          <h2>Model Output</h2>
          {error && <div className="error-box">{error}</div>}
          {!prediction && !error && <div className="placeholder">Awaiting input...</div>}
          {prediction && (
            <div className="prediction-box">
              <span className="value">{prediction.toLocaleString(undefined, { maximumFractionDigits: 2 })}</span>
              <span className="unit">MW</span>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App