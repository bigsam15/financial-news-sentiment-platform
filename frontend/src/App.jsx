import { useEffect, useState } from "react";
import axios from "axios";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";
import "./App.css";

const API_BASE_URL = "http://127.0.0.1:8000";

const sampleHeadlines = [
  "Apple shares rise after stronger than expected quarterly earnings.",
  "Tesla stock falls after weaker delivery numbers.",
  "Microsoft reports strong cloud revenue growth.",
  "Banking stocks remain flat as investors await the next interest rate decision.",
  "Oil prices decline as demand concerns weigh on global markets.",
];

function App() {
  const [text, setText] = useState(sampleHeadlines[0]);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [summary, setSummary] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [batchText, setBatchText] = useState(sampleHeadlines.join("\n"));
  const [batchResult, setBatchResult] = useState(null);
  const [activeTab, setActiveTab] = useState("single");
  const [loading, setLoading] = useState(false);
  const [batchLoading, setBatchLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchModelInfo();
    fetchHistory();
    fetchSummary();
  }, []);

  const fetchModelInfo = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/model-info`);
      setModelInfo(response.data);
    } catch {
      setModelInfo(null);
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/history?limit=12`);
      setHistory(response.data.records);
    } catch {
      setHistory([]);
    }
  };

  const fetchSummary = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/analytics/summary`);
      setSummary(response.data);
    } catch {
      setSummary(null);
    }
  };

  const refreshStoredData = async () => {
    await fetchHistory();
    await fetchSummary();
  };

  const analyseSentiment = async (event) => {
    event.preventDefault();
    setError("");
    setResult(null);

    if (!text.trim()) {
      setError("Please enter a financial news headline or article.");
      return;
    }

    try {
      setLoading(true);

      const response = await axios.post(`${API_BASE_URL}/api/analyse`, {
        text,
        save_to_history: true,
      });

      setResult(response.data);
      await refreshStoredData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Sentiment analysis failed. Make sure the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const analyseBatch = async (event) => {
    event.preventDefault();
    setError("");
    setBatchResult(null);

    const texts = batchText
      .split("\n")
      .map((item) => item.trim())
      .filter(Boolean);

    if (texts.length === 0) {
      setError("Please enter at least one headline for batch analysis.");
      return;
    }

    try {
      setBatchLoading(true);

      const response = await axios.post(`${API_BASE_URL}/api/analyse-batch`, {
        texts,
        save_to_history: true,
      });

      setBatchResult(response.data);
      await refreshStoredData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Batch analysis failed. Make sure the backend is running."
      );
    } finally {
      setBatchLoading(false);
    }
  };

  const deleteRecord = async (recordId) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/history/${recordId}`);
      await refreshStoredData();
    } catch {
      setError("Could not delete record.");
    }
  };

  const clearHistory = async () => {
    try {
      await axios.delete(`${API_BASE_URL}/api/history`);
      setResult(null);
      setBatchResult(null);
      await refreshStoredData();
    } catch {
      setError("Could not clear history.");
    }
  };

  const sentimentChartData = result
    ? [
        { name: "Positive", score: Math.round(result.scores.positive * 100) },
        { name: "Neutral", score: Math.round(result.scores.neutral * 100) },
        { name: "Negative", score: Math.round(result.scores.negative * 100) },
      ]
    : [];

  const summaryPieData = summary
    ? [
        { name: "Positive", value: summary.positive_count },
        { name: "Neutral", value: summary.neutral_count },
        { name: "Negative", value: summary.negative_count },
      ]
    : [];

  const batchPieData = batchResult
    ? [
        { name: "Positive", value: batchResult.summary.positive_count },
        { name: "Neutral", value: batchResult.summary.neutral_count },
        { name: "Negative", value: batchResult.summary.negative_count },
      ]
    : [];

  const riskTrendData = history
    .slice()
    .reverse()
    .map((item, index) => ({
      name: `#${index + 1}`,
      risk: item.risk.risk_score,
    }));

  return (
    <main className="app">
      <section className="hero">
        <div className="hero-content">
          <p className="eyebrow">Financial NLP Intelligence Platform</p>
          <h1>Transformer-Based Financial Sentiment Analysis</h1>
          <p className="hero-text">
            Analyse financial news using a FinBERT-powered backend with
            persistent database logging, sentiment confidence, financial risk
            scoring, keyword signals, and market-level analytics.
          </p>

          <div className="hero-actions">
            <button onClick={() => setActiveTab("single")}>Single Analysis</button>
            <button className="secondary" onClick={() => setActiveTab("batch")}>
              Batch Scan
            </button>
            <button className="secondary" onClick={() => setActiveTab("database")}>
              Database Analytics
            </button>
          </div>
        </div>

        <div className="model-panel">
          <span>Active Model</span>
          <strong>{modelInfo?.active_model || "FinBERT"}</strong>

          <span>Storage</span>
          <strong>SQLAlchemy Database Logging</strong>

          <span>Outputs</span>
          <strong>Sentiment · Confidence · Risk · History</strong>
        </div>
      </section>

      <section className="metrics-row">
        <div className="metric-card">
          <span>Total Analyses</span>
          <strong>{summary?.total_analyses ?? 0}</strong>
        </div>
        <div className="metric-card">
          <span>Average Confidence</span>
          <strong>{summary ? `${(summary.average_confidence * 100).toFixed(1)}%` : "0%"}</strong>
        </div>
        <div className="metric-card">
          <span>Average Risk</span>
          <strong>{summary?.average_risk_score ?? 0}/100</strong>
        </div>
        <div className="metric-card">
          <span>High Risk Items</span>
          <strong>{summary?.high_risk_count ?? 0}</strong>
        </div>
      </section>

      <section className="tabs">
        <button
          className={activeTab === "single" ? "tab active" : "tab"}
          onClick={() => setActiveTab("single")}
        >
          Single Analysis
        </button>
        <button
          className={activeTab === "batch" ? "tab active" : "tab"}
          onClick={() => setActiveTab("batch")}
        >
          Batch Market Scan
        </button>
        <button
          className={activeTab === "database" ? "tab active" : "tab"}
          onClick={() => setActiveTab("database")}
        >
          Database Analytics
        </button>
      </section>

      {error && <p className="error">{error}</p>}

      {activeTab === "single" && (
        <>
          <section className="dashboard-grid">
            <div className="card input-card">
              <h2>Analyse Financial Text</h2>
              <p className="muted">
                Results are saved to the backend database for historical
                tracking and analytics.
              </p>

              <form onSubmit={analyseSentiment} className="form">
                <textarea
                  value={text}
                  onChange={(event) => setText(event.target.value)}
                  rows="8"
                />

                <button type="submit" disabled={loading}>
                  {loading ? "Analysing..." : "Run Sentiment Analysis"}
                </button>
              </form>

              <div className="samples">
                {sampleHeadlines.map((headline) => (
                  <button
                    key={headline}
                    type="button"
                    className="sample-button"
                    onClick={() => setText(headline)}
                  >
                    {headline}
                  </button>
                ))}
              </div>
            </div>

            <div className="card result-card">
              <h2>Prediction Output</h2>

              {result ? (
                <>
                  <div className={`sentiment-badge ${result.prediction.toLowerCase()}`}>
                    {result.prediction}
                  </div>

                  <p className="confidence">
                    Confidence:{" "}
                    <strong>{(result.confidence * 100).toFixed(1)}%</strong>
                  </p>

                  <div className={`risk-card ${result.risk.risk_level.toLowerCase()}`}>
                    <span>Financial Risk Signal</span>
                    <strong>{result.risk.risk_level}</strong>
                    <p>{result.risk.risk_score}/100</p>
                  </div>

                  <p className="interpretation">{result.interpretation}</p>
                </>
              ) : (
                <p className="muted">
                  Sentiment, confidence, and risk interpretation will appear
                  after analysis.
                </p>
              )}
            </div>
          </section>

          {result && (
            <section className="analytics-grid">
              <div className="card chart-card">
                <h2>Sentiment Confidence Distribution</h2>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={sentimentChartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis unit="%" />
                    <Tooltip />
                    <Bar dataKey="score" />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <KeywordSignals result={result} />
            </section>
          )}
        </>
      )}

      {activeTab === "batch" && (
        <>
          <section className="dashboard-grid">
            <div className="card input-card">
              <h2>Batch Market Sentiment Scan</h2>
              <p className="muted">
                Paste multiple financial headlines, one per line. Each result is
                saved to the database.
              </p>

              <form onSubmit={analyseBatch} className="form">
                <textarea
                  value={batchText}
                  onChange={(event) => setBatchText(event.target.value)}
                  rows="12"
                />

                <button type="submit" disabled={batchLoading}>
                  {batchLoading ? "Scanning..." : "Run Batch Analysis"}
                </button>
              </form>
            </div>

            <div className="card">
              <h2>Batch Summary</h2>

              {batchResult ? (
                <>
                  <div className="batch-summary">
                    <div>
                      <span>Total Items</span>
                      <strong>{batchResult.total_items}</strong>
                    </div>
                    <div>
                      <span>Average Risk</span>
                      <strong>{batchResult.summary.average_risk_score}</strong>
                    </div>
                    <div>
                      <span>Negative Items</span>
                      <strong>{batchResult.summary.negative_count}</strong>
                    </div>
                  </div>

                  <ResponsiveContainer width="100%" height={260}>
                    <PieChart>
                      <Pie data={batchPieData} dataKey="value" nameKey="name" outerRadius={90} label>
                        {batchPieData.map((entry) => (
                          <Cell key={entry.name} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </>
              ) : (
                <p className="muted">Batch market scan results will appear here.</p>
              )}
            </div>
          </section>

          {batchResult && (
            <section className="card">
              <h2>Batch Results</h2>
              <div className="batch-list">
                {batchResult.results.map((item, index) => (
                  <div className="batch-item" key={`${item.text}-${index}`}>
                    <p>{item.text}</p>
                    <div>
                      <strong>{item.prediction}</strong>
                      <span>{(item.confidence * 100).toFixed(1)}% confidence</span>
                      <span>{item.risk.risk_level} risk</span>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </>
      )}

      {activeTab === "database" && (
        <>
          <section className="analytics-grid">
            <div className="card chart-card">
              <h2>Stored Sentiment Distribution</h2>
              <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                  <Pie data={summaryPieData} dataKey="value" nameKey="name" outerRadius={90} label>
                    {summaryPieData.map((entry) => (
                      <Cell key={entry.name} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="card chart-card">
              <h2>Stored Risk Trend</h2>
              <ResponsiveContainer width="100%" height={280}>
                <LineChart data={riskTrendData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Line dataKey="risk" strokeWidth={3} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </section>

          <section className="card">
            <div className="section-header">
              <div>
                <h2>Database History</h2>
                <p className="muted">
                  Persistent sentiment records stored by the backend.
                </p>
              </div>

              <button className="danger-button" onClick={clearHistory}>
                Clear History
              </button>
            </div>

            <div className="history-list">
              {history.length ? (
                history.map((item) => (
                  <div className="history-item" key={item.id}>
                    <p>{item.text}</p>
                    <div>
                      <strong>{item.prediction}</strong>
                      <span>{item.risk.risk_level} risk</span>
                      <button className="mini-button" onClick={() => deleteRecord(item.id)}>
                        Delete
                      </button>
                    </div>
                  </div>
                ))
              ) : (
                <p className="muted">No stored analyses yet.</p>
              )}
            </div>
          </section>
        </>
      )}
    </main>
  );
}

function KeywordSignals({ result }) {
  return (
    <div className="card">
      <h2>Keyword Signals</h2>

      <SignalGroup
        title="Positive Terms"
        terms={result.keyword_signals.positive_terms}
        className="positive-tag"
      />

      <SignalGroup
        title="Negative Terms"
        terms={result.keyword_signals.negative_terms}
        className="negative-tag"
      />

      <SignalGroup
        title="Market Terms"
        terms={result.keyword_signals.market_terms}
        className="market-tag"
      />
    </div>
  );
}

function SignalGroup({ title, terms, className }) {
  return (
    <div className="signal-section">
      <h3>{title}</h3>
      <div className="tag-list">
        {terms.length ? (
          terms.map((term) => (
            <span className={`tag ${className}`} key={term}>
              {term}
            </span>
          ))
        ) : (
          <p className="muted">No signals found.</p>
        )}
      </div>
    </div>
  );
}

export default App;