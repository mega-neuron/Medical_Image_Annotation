import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Paper,
  Button,
  LinearProgress,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Grid,
  Card,
  CardContent
} from '@mui/material';
import { CloudUpload as UploadIcon } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

interface UploadResult {
  id: number;
  filename: string;
  status: string;
  task_id: string;
  message: string;
}

const ImageUpload: React.FC = () => {
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<UploadResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    modality: '',
    body_part: '',
    patient_id: '',
    study_id: '',
    series_id: '',
    instance_id: '',
    study_date: ''
  });

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleInputChange = (field: string) => (event: any) => {
    setFormData(prev => ({
      ...prev,
      [field]: event.target.value
    }));
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file to upload');
      return;
    }

    if (!formData.modality || !formData.body_part) {
      setError('Please fill in required fields (Modality and Body Part)');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const uploadFormData = new FormData();
      uploadFormData.append('file', selectedFile);
      uploadFormData.append('modality', formData.modality);
      uploadFormData.append('body_part', formData.body_part);
      
      if (formData.patient_id) uploadFormData.append('patient_id', formData.patient_id);
      if (formData.study_id) uploadFormData.append('study_id', formData.study_id);
      if (formData.series_id) uploadFormData.append('series_id', formData.series_id);
      if (formData.instance_id) uploadFormData.append('instance_id', formData.instance_id);
      if (formData.study_date) uploadFormData.append('study_date', formData.study_date);

      const response = await axios.post('/api/images/upload', uploadFormData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setUploadResult(response.data);
      setSelectedFile(null);
      setFormData({
        modality: '',
        body_part: '',
        patient_id: '',
        study_id: '',
        series_id: '',
        instance_id: '',
        study_date: ''
      });
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const modalities = [
    'CT', 'MRI', 'X-ray', 'Ultrasound', 'PET', 'SPECT', 'Mammography', 'Dental'
  ];

  const bodyParts = [
    'Head', 'Neck', 'Chest', 'Abdomen', 'Pelvis', 'Spine', 'Extremities', 'Breast', 'Heart', 'Lung'
  ];

  return (
    <Container maxWidth="md">
      <Box sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Upload Medical Images
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Upload medical images for AI analysis and annotation
        </Typography>
      </Box>

      <Paper sx={{ p: 3 }}>
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Box
              sx={{
                border: '2px dashed #ccc',
                borderRadius: 2,
                p: 4,
                textAlign: 'center',
                backgroundColor: '#fafafa',
                cursor: 'pointer',
                '&:hover': {
                  backgroundColor: '#f0f0f0',
                },
              }}
              onClick={() => document.getElementById('file-input')?.click()}
            >
              <input
                id="file-input"
                type="file"
                accept="image/*"
                onChange={handleFileSelect}
                style={{ display: 'none' }}
              />
              <UploadIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" gutterBottom>
                {selectedFile ? selectedFile.name : 'Click to select an image file'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Supported formats: JPEG, PNG, DICOM
              </Typography>
            </Box>
          </Grid>

          <Grid item xs={12} sm={6}>
            <FormControl fullWidth required>
              <InputLabel>Modality</InputLabel>
              <Select
                value={formData.modality}
                onChange={handleInputChange('modality')}
                label="Modality"
              >
                {modalities.map((modality) => (
                  <MenuItem key={modality} value={modality}>
                    {modality}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={6}>
            <FormControl fullWidth required>
              <InputLabel>Body Part</InputLabel>
              <Select
                value={formData.body_part}
                onChange={handleInputChange('body_part')}
                label="Body Part"
              >
                {bodyParts.map((part) => (
                  <MenuItem key={part} value={part}>
                    {part}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Patient ID (Optional)"
              value={formData.patient_id}
              onChange={handleInputChange('patient_id')}
              placeholder="Anonymized patient identifier"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Study ID (Optional)"
              value={formData.study_id}
              onChange={handleInputChange('study_id')}
              placeholder="Study identifier"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Series ID (Optional)"
              value={formData.series_id}
              onChange={handleInputChange('series_id')}
              placeholder="Series identifier"
            />
          </Grid>

          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Instance ID (Optional)"
              value={formData.instance_id}
              onChange={handleInputChange('instance_id')}
              placeholder="Instance identifier"
            />
          </Grid>

          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Study Date (Optional)"
              type="datetime-local"
              value={formData.study_date}
              onChange={handleInputChange('study_date')}
              InputLabelProps={{
                shrink: true,
              }}
            />
          </Grid>

          {error && (
            <Grid item xs={12}>
              <Alert severity="error">{error}</Alert>
            </Grid>
          )}

          {uploading && (
            <Grid item xs={12}>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" gutterBottom>
                  Uploading and processing image...
                </Typography>
                <LinearProgress />
              </Box>
            </Grid>
          )}

          {uploadResult && (
            <Grid item xs={12}>
              <Card sx={{ backgroundColor: '#e8f5e8' }}>
                <CardContent>
                  <Typography variant="h6" color="success.main" gutterBottom>
                    Upload Successful!
                  </Typography>
                  <Typography variant="body2">
                    Image ID: {uploadResult.id}
                  </Typography>
                  <Typography variant="body2">
                    Filename: {uploadResult.filename}
                  </Typography>
                  <Typography variant="body2">
                    Status: {uploadResult.status}
                  </Typography>
                  <Typography variant="body2">
                    {uploadResult.message}
                  </Typography>
                  <Button
                    variant="contained"
                    onClick={() => navigate(`/images/${uploadResult.id}`)}
                    sx={{ mt: 2 }}
                  >
                    View Image
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          )}

          <Grid item xs={12}>
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
              <Button
                variant="outlined"
                onClick={() => navigate('/images')}
                disabled={uploading}
              >
                Cancel
              </Button>
              <Button
                variant="contained"
                onClick={handleUpload}
                disabled={uploading || !selectedFile}
                startIcon={<UploadIcon />}
              >
                {uploading ? 'Uploading...' : 'Upload Image'}
              </Button>
            </Box>
          </Grid>
        </Grid>
      </Paper>
    </Container>
  );
};

export default ImageUpload;
