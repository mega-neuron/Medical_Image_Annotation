import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  Card,
  CardContent,
  Chip,
  Alert,
  CircularProgress,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import {
  Description as ReportIcon,
  AutoFixHigh as AIIcon,
  TrendingUp as TrendingUpIcon
} from '@mui/icons-material';
import axios from 'axios';

interface Report {
  id: number;
  image_id: number;
  original_text: string;
  ai_summary: string;
  ai_findings: any;
  ai_impression: string;
  ai_recommendations: string;
  processing_status: string;
  ai_confidence: number;
  processing_time: number;
  created_at: string;
}

interface ReportStats {
  total_reports: number;
  completed_reports: number;
  pending_reports: number;
  processing_reports: number;
  failed_reports: number;
  completion_rate: number;
  average_processing_time: number;
  average_confidence: number;
}

const ReportsPage: React.FC = () => {
  const [reports, setReports] = useState<Report[]>([]);
  const [stats, setStats] = useState<ReportStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    processing_status: '',
    search: ''
  });

  useEffect(() => {
    fetchReports();
    fetchStats();
  }, [filters]);

  const fetchReports = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      
      if (filters.processing_status) {
        params.append('processing_status', filters.processing_status);
      }

      const response = await axios.get(`/api/reports/?${params}`);
      let filteredReports = response.data.reports;

      if (filters.search) {
        filteredReports = filteredReports.filter((report: Report) =>
          report.original_text.toLowerCase().includes(filters.search.toLowerCase()) ||
          report.ai_summary?.toLowerCase().includes(filters.search.toLowerCase())
        );
      }

      setReports(filteredReports);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch reports');
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/reports/statistics/summary');
      setStats(response.data);
    } catch (err: any) {
      console.error('Failed to fetch report statistics:', err);
    }
  };

  const handleFilterChange = (field: string) => (event: any) => {
    setFilters(prev => ({
      ...prev,
      [field]: event.target.value
    }));
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'success';
      case 'processing': return 'warning';
      case 'pending': return 'info';
      case 'failed': return 'error';
      default: return 'default';
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'success';
    if (confidence >= 0.6) return 'warning';
    return 'error';
  };

  if (loading && reports.length === 0) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Radiology Reports
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          AI-generated summaries and analysis of radiology reports
        </Typography>
      </Box>

      {/* Statistics Cards */}
      {stats && (
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderLeft: '4px solid #1976d2' }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <ReportIcon sx={{ color: '#1976d2', mr: 1 }} />
                  <Typography variant="h6">Total Reports</Typography>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#1976d2' }}>
                  {stats.total_reports}
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderLeft: '4px solid #2e7d32' }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <TrendingUpIcon sx={{ color: '#2e7d32', mr: 1 }} />
                  <Typography variant="h6">Completed</Typography>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#2e7d32' }}>
                  {stats.completed_reports}
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderLeft: '4px solid #ed6c02' }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <AIIcon sx={{ color: '#ed6c02', mr: 1 }} />
                  <Typography variant="h6">Completion Rate</Typography>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#ed6c02' }}>
                  {stats.completion_rate.toFixed(1)}%
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderLeft: '4px solid #9c27b0' }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <AIIcon sx={{ color: '#9c27b0', mr: 1 }} />
                  <Typography variant="h6">Avg Confidence</Typography>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#9c27b0' }}>
                  {stats.average_confidence ? (stats.average_confidence * 100).toFixed(1) : 0}%
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Filters */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={4}>
            <FormControl fullWidth>
              <InputLabel>Status</InputLabel>
              <Select
                value={filters.processing_status}
                onChange={handleFilterChange('processing_status')}
                label="Status"
              >
                <MenuItem value="">All Statuses</MenuItem>
                <MenuItem value="completed">Completed</MenuItem>
                <MenuItem value="processing">Processing</MenuItem>
                <MenuItem value="pending">Pending</MenuItem>
                <MenuItem value="failed">Failed</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={8}>
            <TextField
              fullWidth
              label="Search Reports"
              value={filters.search}
              onChange={handleFilterChange('search')}
              placeholder="Search by report text or AI summary..."
            />
          </Grid>
        </Grid>
      </Paper>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Reports List */}
      <Grid container spacing={3}>
        {reports.map((report) => (
          <Grid item xs={12} key={report.id}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6">
                    Report #{report.id} - Image #{report.image_id}
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Chip
                      label={report.processing_status}
                      color={getStatusColor(report.processing_status)}
                      size="small"
                    />
                    {report.ai_confidence && (
                      <Chip
                        label={`${(report.ai_confidence * 100).toFixed(1)}%`}
                        color={getConfidenceColor(report.ai_confidence)}
                        size="small"
                      />
                    )}
                  </Box>
                </Box>

                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  Created: {new Date(report.created_at).toLocaleString()}
                </Typography>

                {report.processing_time && (
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    Processing Time: {report.processing_time.toFixed(2)}s
                  </Typography>
                )}

                <Box sx={{ mb: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Original Text:
                  </Typography>
                  <Typography variant="body2" sx={{ 
                    backgroundColor: '#f5f5f5', 
                    p: 2, 
                    borderRadius: 1,
                    maxHeight: 100,
                    overflow: 'auto'
                  }}>
                    {report.original_text}
                  </Typography>
                </Box>

                {report.ai_summary && (
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <AIIcon color="primary" />
                      AI Summary:
                    </Typography>
                    <Typography variant="body2" sx={{ 
                      backgroundColor: '#e8f5e8', 
                      p: 2, 
                      borderRadius: 1 
                    }}>
                      {report.ai_summary}
                    </Typography>
                  </Box>
                )}

                {report.ai_impression && (
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" gutterBottom>
                      AI Impression:
                    </Typography>
                    <Typography variant="body2" sx={{ 
                      backgroundColor: '#fff3e0', 
                      p: 2, 
                      borderRadius: 1 
                    }}>
                      {report.ai_impression}
                    </Typography>
                  </Box>
                )}

                {report.ai_recommendations && (
                  <Box>
                    <Typography variant="subtitle2" gutterBottom>
                      AI Recommendations:
                    </Typography>
                    <Typography variant="body2" sx={{ 
                      backgroundColor: '#e3f2fd', 
                      p: 2, 
                      borderRadius: 1 
                    }}>
                      {report.ai_recommendations}
                    </Typography>
                  </Box>
                )}

                {report.ai_findings && Object.keys(report.ai_findings).length > 0 && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="subtitle2" gutterBottom>
                      AI Findings:
                    </Typography>
                    <Box sx={{ 
                      backgroundColor: '#f8f9fa', 
                      p: 2, 
                      borderRadius: 1,
                      fontFamily: 'monospace',
                      fontSize: '0.875rem'
                    }}>
                      <pre style={{ whiteSpace: 'pre-wrap', margin: 0 }}>
                        {JSON.stringify(report.ai_findings, null, 2)}
                      </pre>
                    </Box>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {reports.length === 0 && !loading && (
        <Box sx={{ textAlign: 'center', py: 4 }}>
          <Typography variant="h6" color="text.secondary">
            No reports found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your filters or generate new reports
          </Typography>
        </Box>
      )}
    </Container>
  );
};

export default ReportsPage;
