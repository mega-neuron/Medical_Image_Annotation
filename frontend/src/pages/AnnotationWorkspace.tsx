import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  Button,
  TextField,
  Alert,
  CircularProgress,
  Chip,
  Card,
  CardContent,
  Divider
} from '@mui/material';
import {
  Add as AddIcon,
  Description as ReportIcon,
  AutoFixHigh as AIIcon
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';

interface ImageDetails {
  id: number;
  filename: string;
  modality: string;
  body_part: string;
  patient_id: string;
  study_id: string;
  image_size: string;
  ai_summary: string;
  ai_findings: any;
  ai_confidence: number;
}

interface Report {
  id: number;
  original_text: string;
  ai_summary: string;
  ai_findings: any;
  ai_impression: string;
  ai_recommendations: string;
  processing_status: string;
  ai_confidence: number;
}

const AnnotationWorkspace: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [imageDetails, setImageDetails] = useState<ImageDetails | null>(null);
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reportText, setReportText] = useState('');
  const [submittingReport, setSubmittingReport] = useState(false);

  useEffect(() => {
    if (id) {
      fetchImageDetails();
      fetchReports();
    }
  }, [id]);

  const fetchImageDetails = async () => {
    try {
      const response = await axios.get(`/api/images/${id}`);
      setImageDetails(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch image details');
    }
  };

  const fetchReports = async () => {
    try {
      const response = await axios.get(`/api/reports/?image_id=${id}`);
      setReports(response.data.reports);
    } catch (err: any) {
      console.error('Failed to fetch reports:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitReport = async () => {
    if (!reportText.trim()) {
      setError('Please enter report text');
      return;
    }

    setSubmittingReport(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('image_id', id!);
      formData.append('report_text', reportText);

      await axios.post('/api/reports/summarize', formData);
      
      setReportText('');
      fetchReports(); // Refresh reports
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to submit report');
    } finally {
      setSubmittingReport(false);
    }
  };

  if (loading) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  if (error && !imageDetails) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ mt: 4 }}>
          <Alert severity="error">{error}</Alert>
          <Button onClick={() => navigate('/images')} sx={{ mt: 2 }}>
            Back to Images
          </Button>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Image Annotation Workspace
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Annotate and analyze medical images with AI assistance
        </Typography>
      </Box>

      {imageDetails && (
        <Grid container spacing={3}>
          {/* Image Information */}
          <Grid item xs={12} md={4}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Image Information
              </Typography>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Filename
                </Typography>
                <Typography variant="body1" noWrap>
                  {imageDetails.filename}
                </Typography>
              </Box>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Modality
                </Typography>
                <Chip label={imageDetails.modality} size="small" color="primary" />
              </Box>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Body Part
                </Typography>
                <Chip label={imageDetails.body_part} size="small" color="secondary" />
              </Box>

              {imageDetails.patient_id && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Patient ID
                  </Typography>
                  <Typography variant="body1">
                    {imageDetails.patient_id}
                  </Typography>
                </Box>
              )}

              {imageDetails.study_id && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Study ID
                  </Typography>
                  <Typography variant="body1">
                    {imageDetails.study_id}
                  </Typography>
                </Box>
              )}

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Image Size
                </Typography>
                <Typography variant="body1">
                  {imageDetails.image_size}
                </Typography>
              </Box>

              {imageDetails.ai_confidence && (
                <Box sx={{ mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    AI Confidence
                  </Typography>
                  <Chip
                    label={`${(imageDetails.ai_confidence * 100).toFixed(1)}%`}
                    size="small"
                    color={imageDetails.ai_confidence >= 0.8 ? 'success' : 'warning'}
                  />
                </Box>
              )}
            </Paper>
          </Grid>

          {/* Image Display and AI Analysis */}
          <Grid item xs={12} md={8}>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                Image Display
              </Typography>
              
              <Box sx={{ 
                width: '100%', 
                height: 400, 
                backgroundColor: '#f5f5f5',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                border: '1px solid #ddd',
                borderRadius: 1,
                mb: 2
              }}>
                <img
                  src={`/api/images/${id}/file`}
                  alt={imageDetails.filename}
                  style={{
                    maxWidth: '100%',
                    maxHeight: '100%',
                    objectFit: 'contain'
                  }}
                />
              </Box>

              {imageDetails.ai_summary && (
                <Box>
                  <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <AIIcon color="primary" />
                    AI Analysis Summary
                  </Typography>
                  <Typography variant="body1" sx={{ mb: 2 }}>
                    {imageDetails.ai_summary}
                  </Typography>
                </Box>
              )}

              {imageDetails.ai_findings && Object.keys(imageDetails.ai_findings).length > 0 && (
                <Box>
                  <Typography variant="h6" gutterBottom>
                    AI Findings
                  </Typography>
                  <Card sx={{ backgroundColor: '#f8f9fa' }}>
                    <CardContent>
                      <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit' }}>
                        {JSON.stringify(imageDetails.ai_findings, null, 2)}
                      </pre>
                    </CardContent>
                  </Card>
                </Box>
              )}
            </Paper>

            {/* Report Generation */}
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <ReportIcon color="primary" />
                Generate Radiology Report
              </Typography>
              
              <TextField
                fullWidth
                multiline
                rows={6}
                label="Enter radiology report text"
                value={reportText}
                onChange={(e) => setReportText(e.target.value)}
                placeholder="Enter the radiology report text for AI analysis..."
                sx={{ mb: 2 }}
              />

              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}

              <Button
                variant="contained"
                onClick={handleSubmitReport}
                disabled={submittingReport || !reportText.trim()}
                startIcon={<AddIcon />}
              >
                {submittingReport ? 'Processing...' : 'Generate AI Summary'}
              </Button>
            </Paper>
          </Grid>

          {/* Existing Reports */}
          {reports.length > 0 && (
            <Grid item xs={12}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom>
                  Generated Reports
                </Typography>
                
                {reports.map((report) => (
                  <Card key={report.id} sx={{ mb: 2 }}>
                    <CardContent>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                        <Typography variant="subtitle1">
                          Report #{report.id}
                        </Typography>
                        <Chip
                          label={report.processing_status}
                          color={report.processing_status === 'completed' ? 'success' : 'warning'}
                          size="small"
                        />
                      </Box>

                      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                        Original Text: {report.original_text.substring(0, 200)}...
                      </Typography>

                      {report.ai_summary && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle2" gutterBottom>
                            AI Summary:
                          </Typography>
                          <Typography variant="body2">
                            {report.ai_summary}
                          </Typography>
                        </Box>
                      )}

                      {report.ai_impression && (
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle2" gutterBottom>
                            AI Impression:
                          </Typography>
                          <Typography variant="body2">
                            {report.ai_impression}
                          </Typography>
                        </Box>
                      )}

                      {report.ai_recommendations && (
                        <Box>
                          <Typography variant="subtitle2" gutterBottom>
                            AI Recommendations:
                          </Typography>
                          <Typography variant="body2">
                            {report.ai_recommendations}
                          </Typography>
                        </Box>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </Paper>
            </Grid>
          )}
        </Grid>
      )}
    </Container>
  );
};

export default AnnotationWorkspace;
