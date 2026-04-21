import React, { useState } from 'react';
import axios from 'axios';
import { 
  Container, Row, Col, Card, Form, Button, Alert, 
  Spinner, Tabs, Tab, Navbar, Nav, ProgressBar, Badge 
} from 'react-bootstrap';
import { 
  Mic, CheckCircle, XCircle, AlertTriangle, 
  Search, Upload, Globe, Shield, BarChart, 
  Zap, Users, Award, Clock, Filter, Download 
} from 'react-icons/fa';
import './App.css';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('single');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) {
      setError('Please enter news text to verify');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('text', text);
      
      const response = await axios.post(`${API_BASE_URL}/verify`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Verification failed');
    } finally {
      setLoading(false);
    }
  };

  const getVerdictColor = (verdict) => {
    switch (verdict) {
      case 'REAL NEWS': return 'success';
      case 'FAKE NEWS': return 'danger';
      case 'UNVERIFIED': return 'warning';
      default: return 'secondary';
    }
  };

  const getVerdictIcon = (verdict) => {
    switch (verdict) {
      case 'REAL NEWS': return <CheckCircle className="text-success" />;
      case 'FAKE NEWS': return <XCircle className="text-danger" />;
      case 'UNVERIFIED': return <AlertTriangle className="text-warning" />;
      default: return null;
    }
  };

  return (
    <div className="app-container">
      {/* Navbar */}
      <Navbar bg="white" expand="lg" className="shadow-sm py-3">
        <Container>
          <Navbar.Brand href="#" className="fw-bold fs-3">
            <span className="text-primary">Truth</span>Guard
          </Navbar.Brand>
          <Nav className="ms-auto">
            <Nav.Link href="#features">Features</Nav.Link>
            <Nav.Link href="#how-it-works">How It Works</Nav.Link>
            <Nav.Link href="#api">API</Nav.Link>
            <Button variant="primary" className="ms-3">Get Started</Button>
          </Nav>
        </Container>
      </Navbar>

      {/* Hero Section */}
      <div className="hero-section">
        <Container>
          <Row className="align-items-center">
            <Col lg={6}>
              <h1 className="hero-title">AI-Powered Fake News Detection</h1>
              <p className="hero-subtitle">
                Verify news authenticity in real-time using advanced AI, live news verification, 
                and trusted source analysis.
              </p>
              <Button variant="primary" size="lg" className="px-4">
                <Zap className="me-2" /> Try Now
              </Button>
            </Col>
            <Col lg={6}>
              <Card className="border-0 shadow-lg">
                <Card.Body className="p-4">
                  <h5 className="mb-3">Quick Verification</h5>
                  <Form onSubmit={handleSubmit}>
                    <Form.Group className="mb-3">
                      <Form.Control
                        as="textarea"
                        rows={4}
                        value={text}
                        onChange={(e) => setText(e.target.value)}
                        placeholder="Paste news text here..."
                        className="border-2"
                      />
                    </Form.Group>
                    <Button 
                      type="submit" 
                      variant="primary" 
                      disabled={loading || !text.trim()}
                      className="w-100"
                    >
                      {loading ? (
                        <>
                          <Spinner size="sm" className="me-2" />
                          Verifying...
                        </>
                      ) : (
                        <>
                          <Search className="me-2" />
                          Verify News
                        </>
                      )}
                    </Button>
                  </Form>
                </Card.Body>
              </Card>
            </Col>
          </Row>
        </Container>
      </div>

      {/* Main Content */}
      <Container className="py-5">
        <Row className="mb-5">
          <Col>
            <h2 className="text-center mb-4">How It Works</h2>
            <Row className="g-4">
              <Col md={3}>
                <Card className="text-center border-0 shadow-sm h-100">
                  <Card.Body>
                    <div className="feature-icon mb-3">
                      <Globe size={40} />
                    </div>
                    <h5>Live News Fetch</h5>
                    <p className="text-muted">Fetches latest news from trusted sources worldwide</p>
                  </Card.Body>
                </Card>
              </Col>
              <Col md={3}>
                <Card className="text-center border-0 shadow-sm h-100">
                  <Card.Body>
                    <div className="feature-icon mb-3">
                      <Shield size={40} />
                    </div>
                    <h5>Source Verification</h5>
                    <p className="text-muted">Checks credibility using Reuters, BBC, AP, etc.</p>
                  </Card.Body>
                </Card>
              </Col>
              <Col md={3}>
                <Card className="text-center border-0 shadow-sm h-100">
                  <Card.Body>
                    <div className="feature-icon mb-3">
                      <BarChart size={40} />
                    </div>
                    <h5>AI Analysis</h5>
                    <p className="text-muted">Uses ML models and semantic similarity scoring</p>
                  </Card.Body>
                </Card>
              </Col>
              <Col md={3}>
                <Card className="text-center border-0 shadow-sm h-100">
                  <Card.Body>
                    <div className="feature-icon mb-3">
                      <Award size={40} />
                    </div>
                    <h5>Final Verdict</h5>
                    <p className="text-muted">Provides confidence score and detailed explanation</p>
                  </Card.Body>
                </Card>
              </Col>
            </Row>
          </Col>
        </Row>

        {/* Results Section */}
        {result && (
          <Row className="mb-5">
            <Col>
              <Card className={`result-card result-${result.verdict.toLowerCase().split(' ')[0]}`}>
                <Card.Body>
                  <div className="d-flex align-items-center justify-content-between mb-4">
                    <div className="d-flex align-items-center">
                      {getVerdictIcon(result.verdict)}
                      <h3 className="mb-0 ms-3">{result.verdict}</h3>
                    </div>
                    <Badge bg={getVerdictColor(result.verdict)} className="fs-6">
                      {(result.confidence * 100).toFixed(1)}% Confidence
                    </Badge>
                  </div>

                  <div className="mb-4">
                    <h5>Score Breakdown</h5>
                    <Row className="g-3">
                      <Col md={4}>
                        <div className="text-center p-3 bg-light rounded">
                          <h6 className="text-primary">Similarity</h6>
                          <h3 className="text-primary">{(result.component_scores.semantic_similarity * 100).toFixed(1)}%</h3>
                        </div>
                      </Col>
                      <Col md={4}>
                        <div className="text-center p-3 bg-light rounded">
                          <h6 className="text-success">Credibility</h6>
                          <h3 className="text-success">{(result.component_scores.source_credibility * 100).toFixed(1)}%</h3>
                        </div>
                      </Col>
                      <Col md={4}>
                        <div className="text-center p-3 bg-light rounded">
                          <h6 className="text-info">ML Score</h6>
                          <h3 className="text-info">{(result.component_scores.ml_prediction * 100).toFixed(1)}%</h3>
                        </div>
                      </Col>
                    </Row>
                  </div>

                  <div className="mb-4">
                    <h5>Final Score</h5>
                    <ProgressBar 
                      now={result.weighted_score * 100} 
                      label={`${(result.weighted_score * 100).toFixed(1)}%`}
                      variant={getVerdictColor(result.verdict)}
                      className="mb-2"
                      style={{ height: '25px' }}
                    />
                    <div className="d-flex justify-content-between small text-muted">
                      <span>0%</span>
                      <span>40% (FAKE)</span>
                      <span>75% (REAL)</span>
                      <span>100%</span>
                    </div>
                  </div>

                  <Alert variant={getVerdictColor(result.verdict)}>
                    <strong>Explanation:</strong> {result.explanation}
                  </Alert>

                  {result.supporting_articles && result.supporting_articles.length > 0 && (
                    <div className="mt-4">
                      <h5>Trusted Sources Found</h5>
                      <div className="row g-2">
                        {result.supporting_articles.slice(0, 3).map((article, idx) => (
                          <div key={idx} className="col-md-4">
                            <Card className="h-100">
                              <Card.Body>
                                <h6 className="text-truncate">{article.title}</h6>
                                <small className="text-muted">{article.source}</small>
                              </Card.Body>
                            </Card>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </Card.Body>
              </Card>
            </Col>
          </Row>
        )}

        {/* Trusted Sources */}
        <Row className="mb-5">
          <Col>
            <h2 className="text-center mb-4">Trusted Sources</h2>
            <div className="trusted-sources">
              {['Reuters', 'BBC News', 'Associated Press', 'The Hindu', 'NDTV', 
                'The Indian Express', 'Times of India', 'Hindustan Times'].map((source, idx) => (
                <span key={idx} className="source-badge">{source}</span>
              ))}
            </div>
          </Col>
        </Row>
      </Container>

      {/* Footer */}
      <footer className="footer">
        <Container>
          <Row>
            <Col md={4}>
              <h5>TruthGuard</h5>
              <p className="text-light">AI-powered fake news detection for a more informed world.</p>
            </Col>
            <Col md={2}>
              <h6>Product</h6>
              <div className="footer-links">
                <a href="#features">Features</a><br />
                <a href="#pricing">Pricing</a><br />
                <a href="#api">API</a>
              </div>
            </Col>
            <Col md={2}>
              <h6>Company</h6>
              <div className="footer-links">
                <a href="#about">About</a><br />
                <a href="#blog">Blog</a><br />
                <a href="#contact">Contact</a>
              </div>
            </Col>
            <Col md={4}>
              <h6>Subscribe</h6>
              <Form className="d-flex">
                <Form.Control type="email" placeholder="Email address" className="me-2" />
                <Button variant="primary">Subscribe</Button>
              </Form>
            </Col>
          </Row>
          <hr className="my-4" />
          <div className="text-center text-light">
            © 2024 TruthGuard. All rights reserved.
          </div>
        </Container>
      </footer>

      {error && (
        <Alert variant="danger" className="position-fixed top-0 end-0 m-3" dismissible onClose={() => setError(null)}>
          {error}
        </Alert>
      )}
    </div>
  );
}

export default App;