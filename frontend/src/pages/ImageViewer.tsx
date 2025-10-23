import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Pagination,
  Alert,
  CircularProgress
} from '@mui/material';
import { Search as SearchIcon, Visibility as ViewIcon } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

interface Image {
  id: number;
  filename: string;
  modality: string;
  body_part: string;
  patient_id: string;
  study_id: string;
  image_size: string;
  created_at: string;
  ai_summary: string;
  ai_confidence: number;
}

const ImageViewer: React.FC = () => {
  const navigate = useNavigate();
  const [images, setImages] = useState<Image[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [filters, setFilters] = useState({
    modality: '',
    body_part: '',
    search: ''
  });

  useEffect(() => {
    fetchImages();
  }, [page, filters]);

  const fetchImages = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams({
        skip: ((page - 1) * 12).toString(),
        limit: '12'
      });

      if (filters.modality) params.append('modality', filters.modality);
      if (filters.body_part) params.append('body_part', filters.body_part);

      const response = await axios.get(`/api/images/?${params}`);
      setImages(response.data.images);
      setTotalPages(Math.ceil(response.data.total / 12));
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to fetch images');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (field: string) => (event: any) => {
    setFilters(prev => ({
      ...prev,
      [field]: event.target.value
    }));
    setPage(1);
  };

  const handleSearch = () => {
    setPage(1);
    fetchImages();
  };

  const modalities = [
    'CT', 'MRI', 'X-ray', 'Ultrasound', 'PET', 'SPECT', 'Mammography', 'Dental'
  ];

  const bodyParts = [
    'Head', 'Neck', 'Chest', 'Abdomen', 'Pelvis', 'Spine', 'Extremities', 'Breast', 'Heart', 'Lung'
  ];

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'success';
    if (confidence >= 0.6) return 'warning';
    return 'error';
  };

  if (loading && images.length === 0) {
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
          Medical Images
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Browse and manage medical images
        </Typography>
      </Box>

      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} sm={4}>
            <FormControl fullWidth>
              <InputLabel>Modality</InputLabel>
              <Select
                value={filters.modality}
                onChange={handleFilterChange('modality')}
                label="Modality"
              >
                <MenuItem value="">All Modalities</MenuItem>
                {modalities.map((modality) => (
                  <MenuItem key={modality} value={modality}>
                    {modality}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={4}>
            <FormControl fullWidth>
              <InputLabel>Body Part</InputLabel>
              <Select
                value={filters.body_part}
                onChange={handleFilterChange('body_part')}
                label="Body Part"
              >
                <MenuItem value="">All Body Parts</MenuItem>
                {bodyParts.map((part) => (
                  <MenuItem key={part} value={part}>
                    {part}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={4}>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <TextField
                fullWidth
                label="Search"
                value={filters.search}
                onChange={handleFilterChange('search')}
                placeholder="Search by filename, patient ID..."
              />
              <Button
                variant="contained"
                onClick={handleSearch}
                startIcon={<SearchIcon />}
              >
                Search
              </Button>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {images.map((image) => (
          <Grid item xs={12} sm={6} md={4} key={image.id}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography variant="h6" component="h2" gutterBottom noWrap>
                  {image.filename}
                </Typography>
                
                <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
                  <Chip label={image.modality} size="small" color="primary" />
                  <Chip label={image.body_part} size="small" color="secondary" />
                </Box>

                {image.ai_summary && (
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {image.ai_summary.length > 100 
                      ? `${image.ai_summary.substring(0, 100)}...` 
                      : image.ai_summary
                    }
                  </Typography>
                )}

                {image.ai_confidence && (
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Typography variant="caption" color="text.secondary">
                      AI Confidence:
                    </Typography>
                    <Chip
                      label={`${(image.ai_confidence * 100).toFixed(1)}%`}
                      size="small"
                      color={getConfidenceColor(image.ai_confidence)}
                    />
                  </Box>
                )}

                <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
                  Uploaded: {new Date(image.created_at).toLocaleDateString()}
                </Typography>

                {image.patient_id && (
                  <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                    Patient ID: {image.patient_id}
                  </Typography>
                )}
              </CardContent>

              <CardActions>
                <Button
                  size="small"
                  startIcon={<ViewIcon />}
                  onClick={() => navigate(`/images/${image.id}`)}
                >
                  View & Annotate
                </Button>
              </CardActions>
            </Card>
          </Grid>
        ))}
      </Grid>

      {images.length === 0 && !loading && (
        <Box sx={{ textAlign: 'center', py: 4 }}>
          <Typography variant="h6" color="text.secondary">
            No images found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your filters or upload new images
          </Typography>
        </Box>
      )}

      {totalPages > 1 && (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <Pagination
            count={totalPages}
            page={page}
            onChange={(event, value) => setPage(value)}
            color="primary"
          />
        </Box>
      )}
    </Container>
  );
};

export default ImageViewer;
