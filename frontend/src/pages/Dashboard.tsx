import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Box,
  Chip,
  LinearProgress,
  Alert
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Image as ImageIcon,
  Description as ReportIcon,
  AccountTree as LineageIcon,
  TrendingUp as TrendingUpIcon
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

interface DashboardStats {
  total_images: number;
  total_annotations: number;
  total_reports: number;
  ai_annotations: number;
  human_annotations: number;
  completion_rate: number;
}

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const [imagesResponse, annotationsResponse, reportsResponse] = await Promise.all([
        axios.get('/api/images/'),
        axios.get('/api/annotations/statistics/summary'),
        axios.get('/api/reports/statistics/summary')
      ]);

      const totalImages = imagesResponse.data.total;
      const annotationStats = annotationsResponse.data;
      const reportStats = reportsResponse.data;

      setStats({
        total_images: totalImages,
        total_annotations: annotationStats.total_annotations,
        total_reports: reportStats.total_reports,
        ai_annotations: annotationStats.ai_annotations,
        human_annotations: annotationStats.human_annotations,
        completion_rate: reportStats.completion_rate
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch dashboard statistics');
    } finally {
      setLoading(false);
    }
  };

  const StatCard: React.FC<{
    title: string;
    value: number | string;
    icon: React.ReactNode;
    color: string;
    onClick?: () => void;
  }> = ({ title, value, icon, color, onClick }) => (
    <Card
      sx={{
        height: '100%',
        cursor: onClick ? 'pointer' : 'default',
        '&:hover': onClick ? { boxShadow: 3 } : {},
        borderLeft: `4px solid ${color}`,
      }}
      onClick={onClick}
    >
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <Box sx={{ color, mr: 2 }}>{icon}</Box>
          <Typography variant="h6" component="div">
            {title}
          </Typography>
        </Box>
        <Typography variant="h4" component="div" sx={{ fontWeight: 'bold', color }}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  );

  if (loading) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ mt: 4 }}>
          <LinearProgress />
          <Typography variant="h6" sx={{ mt: 2 }}>
            Loading dashboard...
          </Typography>
        </Box>
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg">
        <Box sx={{ mt: 4 }}>
          <Alert severity="error">{error}</Alert>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Dashboard
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Welcome to the Medical Image Annotation System
        </Typography>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Images"
            value={stats?.total_images || 0}
            icon={<ImageIcon />}
            color="#1976d2"
            onClick={() => navigate('/images')}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Annotations"
            value={stats?.total_annotations || 0}
            icon={<TrendingUpIcon />}
            color="#2e7d32"
            onClick={() => navigate('/images')}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Reports"
            value={stats?.total_reports || 0}
            icon={<ReportIcon />}
            color="#ed6c02"
            onClick={() => navigate('/reports')}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Completion Rate"
            value={`${stats?.completion_rate?.toFixed(1) || 0}%`}
            icon={<LineageIcon />}
            color="#9c27b0"
          />
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                AI vs Human Annotations
              </Typography>
              <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                <Chip
                  label={`AI: ${stats?.ai_annotations || 0}`}
                  color="primary"
                  variant="outlined"
                />
                <Chip
                  label={`Human: ${stats?.human_annotations || 0}`}
                  color="secondary"
                  variant="outlined"
                />
              </Box>
              <LinearProgress
                variant="determinate"
                value={stats ? (stats.ai_annotations / stats.total_annotations) * 100 : 0}
                sx={{ height: 8, borderRadius: 4 }}
              />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                <Button
                  variant="contained"
                  startIcon={<UploadIcon />}
                  onClick={() => navigate('/upload')}
                  fullWidth
                >
                  Upload New Images
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<ImageIcon />}
                  onClick={() => navigate('/images')}
                  fullWidth
                >
                  View Images
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<ReportIcon />}
                  onClick={() => navigate('/reports')}
                  fullWidth
                >
                  Generate Reports
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
