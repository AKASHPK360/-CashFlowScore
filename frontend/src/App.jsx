import { useState } from 'react'
import './App.css'

const API = 'http://localhost:8081'

const initialForm = {
  business_age_years: 5,
  monthly_upi_volume: 150000,
  monthly_bank_volume: 200000,
  monthly_cash_volume: 50000,
  gst_filing_regularity: 98,
  gst_turnover: 400000,
  bounce_frequency: 0,
  avg_monthly_balance: 80000,
  income_stability: 0.9,
  seasonality_score: 0.2,
  loan_default_history: 0,
  monthly_business_expenses: 180000,
  existing_monthly_emi: 10000,
  requested_loan_amount: 500000,
  requested_tenure_months: 36
}

const labels = {
  business_age_years: 'Business Age (Years)',
  monthly_upi_volume: 'Monthly UPI Volume (₹)',
  monthly_bank_volume: 'Monthly Bank Volume (₹)',
  monthly_cash_volume: 'Monthly Cash Volume (₹)',
  gst_filing_regularity: 'GST Filing Regularity (%)',
  gst_turnover: 'GST Turnover (₹)',
  bounce_frequency: 'Bounce Frequency',
  avg_monthly_balance: 'Average Monthly Balance (₹)',
  income_stability: 'Income Stability (0–1)',
  seasonality_score: 'Seasonality Score (0–1)',
  loan_default_history: 'Loan Default History',
  monthly_business_expenses: 'Monthly Business Expenses (₹)',
  existing_monthly_emi: 'Existing Monthly EMI (₹)',
  requested_loan_amount: 'Requested Loan Amount (₹)',
  requested_tenure_months: 'Requested Tenure (Months)'
}

const money = value =>
  value == null
    ? '—'
    : '₹' + Number(value).toLocaleString('en-IN')

function App() {
  const [form, setForm] = useState(initialForm)
  const [result, setResult] = useState(null)
  const [explanation, setExplanation] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const updateForm = (key, value) => {
    setForm(prev => ({
      ...prev,
      [key]: Number(value)
    }))
  }

  async function calculateScore(e) {
    e.preventDefault()

    setLoading(true)
    setError('')
    setResult(null)
    setExplanation('')

    try {
      const response = await fetch(`${API}/api/score`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ features: form })
      })

      if (!response.ok) {
        throw new Error(`Scoring API error: ${response.status}`)
      }

      const data = await response.json()
      setResult(data)

      try {
        const aiResponse = await fetch(`${API}/api/ai/explain`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            creditScore: data.credit_score,
            positiveClassProbability:
              Number(data.positive_class_probability) / 100,
            eligibilityStatus: data.eligibility_status,
            decisionReason: data.decision_reason,
            financialInputs: {
              monthlyRevenue: form.gst_turnover,
              monthlyExpenses: form.monthly_business_expenses,
              existingMonthlyEmi: form.existing_monthly_emi,
              requestedLoanAmount: form.requested_loan_amount,
              requestedTenureMonths: form.requested_tenure_months
            },
            modelFeatureValues: form
          })
        })

        if (!aiResponse.ok) {
          throw new Error(`AI API error: ${aiResponse.status}`)
        }

        const aiData = await aiResponse.json()
        setExplanation(aiData.explanation)

      } catch (err) {
        setExplanation(`AI explanation unavailable: ${err.message}`)
      }

    } catch (err) {
      setError(
        err.message +
        '. Make sure Spring Boot is running on port 8081.'
      )
    } finally {
      setLoading(false)
    }
  }

  const score = result?.credit_score ?? '—'

  return (
    <div className="app-shell">

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">C</div>
          <div>
            <h2>CashFlow<span>Score</span></h2>
            <small>AI CREDIT INTELLIGENCE</small>
          </div>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <div className="nav-item active">▦ Overview</div>
        <div className="nav-item">◈ Credit Analysis</div>
        <div className="nav-item">▤ Applications</div>
        <div className="nav-item">✧ AI Insights</div>

        <div className="sidebar-bottom">
          <span className="status-dot"></span>
          <div>
            <strong>System operational</strong>
            <small>Prototype environment</small>
          </div>
        </div>

      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <p className="breadcrumb">WORKSPACE / OVERVIEW</p>
            <h1>Credit Intelligence Dashboard</h1>
          </div>

          <span className="live-badge">● LIVE SYSTEM</span>
        </header>

        <section className="welcome">

          <div>
            <p className="eyebrow">
              AI POWERED CREDIT INTELLIGENCE
            </p>

            <h2>
              Understand the business.
              <br />
              <span>Measure its credit potential.</span>
            </h2>

            <p>
              Intelligent financial analysis powered by
              Machine Learning and Generative AI.
            </p>
          </div>

          <div className="welcome-art">✧</div>

        </section>

        <section className="metrics">

          <div className="metric-card">
            <p className="metric-label">CREDIT SCORE</p>
            <h2>{score}<small>/100</small></h2>
            <p className="metric-foot">XGBoost model output</p>
          </div>

          <div className="metric-card">
            <p className="metric-label">ELIGIBILITY</p>
            <h2 className="status-value">
              {result?.eligibility_status || 'PENDING'}
            </h2>
            <p className="metric-foot">Prototype decision engine</p>
          </div>

          <div className="metric-card">
            <p className="metric-label">RECOMMENDED LOAN</p>
            <h2>{money(result?.recommended_loan_amount)}</h2>
            <p className="metric-foot">Prototype recommendation</p>
          </div>

          <div className="metric-card">
            <p className="metric-label">CONFIDENCE</p>
            <h2>
              {result
                ? `${Number(result.confidence).toFixed(1)}%`
                : '—'}
            </h2>
            <p className="metric-foot">Model prediction confidence</p>
          </div>

        </section>

        <div className="content-grid">

          <section className="panel">

            <div className="panel-heading">
              <div>
                <p className="eyebrow">NEW ASSESSMENT</p>
                <h3>Business Financial Profile</h3>
              </div>
              <span className="step-badge">INPUT</span>
            </div>

            <form onSubmit={calculateScore}>

              <div className="form-grid">

                {Object.entries(labels).map(([key, label]) => (

                  <label className="field" key={key}>

                    <span>{label}</span>

                    <input
                      type="number"
                      step="any"
                      required
                      value={form[key]}
                      onChange={e =>
                        updateForm(key, e.target.value)
                      }
                    />

                  </label>

                ))}

              </div>

              {error && (
                <div className="error-message">
                  {error}
                </div>
              )}

              <button
                className="analyze-button"
                disabled={loading}
              >
                {loading
                  ? 'Analyzing...'
                  : '✧ Generate Credit Assessment'}
              </button>

            </form>

          </section>

          <div className="right-column">

            <section className="panel">

              <p className="eyebrow">MODEL OUTPUT</p>
              <h3>Credit Score</h3>

              <div className="score-display">
                {score}
              </div>

              <div className="score-track">
                <div
                  style={{
                    width: `${Math.min(
                      100,
                      Math.max(0, Number(score) || 0)
                    )}%`
                  }}
                />
              </div>

              <p className="decision-box">
                {result?.decision_reason ||
                  'Submit financial details to generate your assessment.'}
              </p>

            </section>

            <section className="panel">

              <p className="eyebrow">LOAN BREAKDOWN</p>
              <h3>Repayment Overview</h3>

              <div className="loan-row">
                <span>Requested Amount</span>
                <strong>{money(result?.requested_loan_amount)}</strong>
              </div>

              <div className="loan-row">
                <span>Recommended Amount</span>
                <strong>{money(result?.recommended_loan_amount)}</strong>
              </div>

              <div className="loan-row">
                <span>Monthly EMI</span>
                <strong>{money(result?.estimated_monthly_emi)}</strong>
              </div>

              <div className="loan-row">
                <span>Tenure</span>
                <strong>
                  {result
                    ? `${result.recommended_tenure_months} months`
                    : '—'}
                </strong>
              </div>

            </section>

          </div>

        </div>

        <section className="panel ai-panel">

          <div className="ai-heading">
            <div className="ai-icon">✧</div>

            <div>
              <p className="eyebrow">GENERATIVE AI · GROQ</p>
              <h3>AI Credit Explanation</h3>
            </div>

            <span className="ai-tag">SPRING AI</span>
          </div>

          <div className="ai-content">
            {explanation ||
              'Your AI-generated credit explanation will appear here after assessment.'}
          </div>

        </section>

        <footer>
          <span>© 2026 CashFlowScore</span>
          <span>
            Synthetic-data prototype only. Not a credit decision or loan offer.
          </span>
        </footer>

      </main>

    </div>
  )
}

export default App
