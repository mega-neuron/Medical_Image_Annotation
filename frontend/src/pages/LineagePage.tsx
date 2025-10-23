import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  Card,
  CardContent,
  Button,
  Alert,
  CircularProgress,
  Chip,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions
} from '@mui/material';
import {
  AccountTree as LineageIcon,
  Visibility as ViewIcon,
  Dataset as DatasetIcon,
  ModelTraining as ModelIcon,
  HealthAndSafety as HealthIcon
} from '@mui/icons-material';
import axios from 'axios';

interface DatasetVersion {
  id: number;
  name: string;
  version: string;
  description: string;
  image_count: number;
  annotation_count: number;
  created_at: string;
}

interface LineageStats {
  total_images: number;
  total_annotations: number;
  total_datasets: number;
  ai_annotations: number;
  human_annotations: number;
  ai_annotation_percentage: number;
  lineage_tracking_enabled: boolean;
  neo4j_connected: boolean;
}

interface LineageTrace {
  node_type: string;
  node_id: number;
  lineage: any;
  trace_timestamp: string;
}

const LineagePage: React.FC = () => {
  const [datasets, setDatasets] = useState<DatasetVersion[]>([]);
  const [stats, setStats] = useState<LineageStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [traceDialogOpen, setTraceDialogOpen] = useState(false);
  const [traceData, setTraceData] = useState<LineageTrace | null>(null);
  const [traceForm, setTraceForm] = useState({
    node_type: '',
    node_id: ''
  });

  useEffect(() => {
    fetchDatasets();
    fetchStats();
  }, []);

  const fetchDatasets = async () => {
    try {
      const response = await axios.get('/api/lineage/datasets');
      setDatasets(response.data.datasets);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch datasets');
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/lineage/statistics/overview');
      setStats(response.data);
    } catch (err: any) {
      console.error('Failed to fetch lineage statistics:', err);
    }
  };

  const handleTraceData = async () => {
    if (!traceForm.node_type || !traceForm.node_id) {
      setError('Please fill in both node type and node ID');
      return;
    }

    try {
      const response = await axios.get(`/api/lineage/trace/${traceForm.node_type}/${traceForm.node_id}`);
      setTraceData(response.data);
      setTraceDialogOpen(true);
      setError(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to trace lineage');
    }
  };

  const handleCreateDataset = async () => {
    // This would typically open a dialog to create a new dataset
    // For now, we'll just show a placeholder
    setError('Dataset creation feature coming soon');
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

  return (
    <Container maxWidth="lg">
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Data Lineage Tracking
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Track and visualize data flow through the medical image annotation system
        </Typography>
      </Box>

      {/* System Health */}
      {stats && (
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <HealthIcon color="primary" />
            System Health
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color={stats.neo4j_connected ? 'success.main' : 'error.main'}>
                  {stats.neo4j_connected ? '✓' : '✗'}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Neo4j Connection
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="primary.main">
                  {stats.total_images}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Total Images
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="secondary.main">
                  {stats.total_annotations}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Total Annotations
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="info.main">
                  {stats.total_datasets}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Dataset Versions
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Paper>
      )}

      {/* Trace Data Lineage */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <LineageIcon color="primary" />
          Trace Data Lineage
        </Typography>
        
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={4}>
            <FormControl fullWidth>
              <InputLabel>Node Type</InputLabel>
              <Select
                value={traceForm.node_type}
                onChange={(e) => setTraceForm(prev => ({ ...prev, node_type: e.target.value }))}
                label="Node Type"
              >
                <MenuItem value="Image">Image</MenuItem>
                <MenuItem value="Dataset">Dataset</MenuItem>
                <MenuItem value="Annotation">Annotation</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="Node ID"
              type="number"
              value={traceForm.node_id}
              onChange={(e) => setTraceForm(prev => ({ ...prev, node_id: e.target.value }))}
              placeholder="Enter node ID"
            />
          </Grid>

          <Grid item xs={12} sm={4}>
            <Button
              variant="contained"
              onClick={handleTraceData}
              startIcon={<ViewIcon />}
              fullWidth
            >
              Trace Lineage
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {/* Dataset Management */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <DatasetIcon color="primary" />
            Dataset Versions
          </Typography>
          <Button
            variant="contained"
            onClick={handleCreateDataset}
            startIcon={<DatasetIcon />}
          >
            Create Dataset
          </Button>
        </Box>

        {datasets.length === 0 ? (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography variant="h6" color="text.secondary">
              No datasets found
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Create your first dataset version to start tracking lineage
            </Typography>
          </Box>
        ) : (
          <Grid container spacing={2}>
            {datasets.map((dataset) => (
              <Grid item xs={12} sm={6} md={4} key={dataset.id}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      {dataset.name}
                    </Typography>
                    <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                      Version: {dataset.version}
                    </Typography>
                    
                    {dataset.description && (
                      <Typography variant="body2" sx={{ mb: 2 }}>
                        {dataset.description}
                      </Typography>
                    )}

                    <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
                      <Chip
                        label={`${dataset.image_count} images`}
                        size="small"
                        color="primary"
                      />
                      <Chip
                        label={`${dataset.annotation_count} annotations`}
                        size="small"
                        color="secondary"
                      />
                    </Box>

                    <Typography variant="caption" color="text.secondary">
                      Created: {new Date(dataset.created_at).toLocaleDateString()}
                    </Typography>

                    <Box sx={{ mt: 2 }}>
                      <Button
                        size="small"
                        startIcon={<ViewIcon />}
                        onClick={() => {
                          setTraceForm({ node_type: 'Dataset', node_id: dataset.id.toString() });
                          handleTraceData();
                        }}
                      >
                        View Lineage
                      </Button>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}
      </Paper>

      {/* AI vs Human Annotations */}
      {stats && (
        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <ModelIcon color="primary" />
            Annotation Distribution
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h3" color="primary.main">
                  {stats.ai_annotations}
                </Typography>
                <Typography variant="h6" gutterBottom>
                  AI Generated
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {stats.ai_annotation_percentage.toFixed(1)}% of total annotations
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h3" color="secondary.main">
                  {stats.human_annotations}
                </Typography>
                <Typography variant="h6" gutterBottom>
                  Human Created
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {(100 - stats.ai_annotation_percentage).toFixed(1)}% of total annotations
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Paper>
      )}

      {error && (
        <Alert severity="error" sx={{ mt: 3 }}>
          {error}
        </Alert>
      )}

      {/* Lineage Trace Dialog */}
      <Dialog
        open={traceDialogOpen}
        onClose={() => setTraceDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          Data Lineage Trace
        </DialogTitle>
        <DialogContent>
          {traceData && (
            <Box>
              <Typography variant="subtitle1" gutterBottom>
                Node: {traceData.node_type} #{traceData.node_id}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Traced at: {new Date(traceData.trace_timestamp).toLocaleString()}
              </Typography>
              
              <Paper sx={{ p: 2, backgroundColor: '#f8f9fa' }}>
                <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'monospace', fontSize: '0.875rem' }}>
                  {JSON.stringify(traceData.lineage, null, 2)}
                </pre>
              </Paper>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTraceDialogOpen(false)}>
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default LineagePage;
