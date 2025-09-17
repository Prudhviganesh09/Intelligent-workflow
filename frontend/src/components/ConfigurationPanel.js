import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Switch,
  FormControlLabel,
  Slider,
  Button,
  Divider,
} from '@mui/material';

const ConfigurationPanel = ({ selectedNode, onUpdateComponent }) => {
  const [config, setConfig] = useState({
    provider: 'openai',
    model: 'gpt-3.5-turbo',
  });
  const [hasChanges, setHasChanges] = useState(false);

  useEffect(() => {
    if (selectedNode) {
      const defaultConfig = {
        provider: 'openai',
        model: 'gpt-3.5-turbo',
        ...selectedNode.data.config
      };
      setConfig(defaultConfig);
      setHasChanges(false);
    }
  }, [selectedNode]);

  const handleConfigChange = (key, value) => {
    setConfig(prev => ({ ...prev, [key]: value }));
    setHasChanges(true);
  };

  const handleSave = () => {
    if (selectedNode && hasChanges) {
      onUpdateComponent(selectedNode.id, {
        configuration: config,
      });
      setHasChanges(false);
    }
  };

  const renderUserQueryConfig = () => (
    <Box>
      <TextField
        fullWidth
        label="Placeholder Text"
        value={config.placeholder || ''}
        onChange={(e) => handleConfigChange('placeholder', e.target.value)}
        margin="normal"
        size="small"
      />
      <TextField
        fullWidth
        label="Max Length"
        type="number"
        value={config.max_length || 1000}
        onChange={(e) => handleConfigChange('max_length', parseInt(e.target.value))}
        margin="normal"
        size="small"
      />
    </Box>
  );

  const renderKnowledgeBaseConfig = () => (
    <Box>
      <TextField
        fullWidth
        label="Collection Name"
        value={config.collection_name || ''}
        onChange={(e) => handleConfigChange('collection_name', e.target.value)}
        margin="normal"
        size="small"
      />
      <Typography gutterBottom sx={{ mt: 2 }}>
        Similarity Threshold: {config.similarity_threshold || 0.7}
      </Typography>
      <Slider
        value={config.similarity_threshold || 0.7}
        onChange={(e, value) => handleConfigChange('similarity_threshold', value)}
        min={0}
        max={1}
        step={0.1}
        marks
        valueLabelDisplay="auto"
      />
      <TextField
        fullWidth
        label="Max Results"
        type="number"
        value={config.max_results || 5}
        onChange={(e) => handleConfigChange('max_results', parseInt(e.target.value))}
        margin="normal"
        size="small"
      />
      <FormControlLabel
        control={
          <Switch
            checked={config.use_reranking || false}
            onChange={(e) => handleConfigChange('use_reranking', e.target.checked)}
          />
        }
        label="Use Reranking"
      />
    </Box>
  );

  const renderLLMEngineConfig = () => (
    <Box>
      <FormControl fullWidth margin="normal" size="small">
        <InputLabel>Provider</InputLabel>
        <Select
          value={config.provider || 'openai'}
          onChange={(e) => {
            const newProvider = e.target.value;
            handleConfigChange('provider', newProvider);
            // Reset model to a valid default for the new provider
            const defaultModel = newProvider === 'gemini' ? 'gemini-pro' : 'gpt-3.5-turbo';
            handleConfigChange('model', defaultModel);
          }}
        >
          <MenuItem value="openai">OpenAI</MenuItem>
          <MenuItem value="gemini">Google Gemini</MenuItem>
        </Select>
      </FormControl>
      
      <FormControl fullWidth margin="normal" size="small">
        <InputLabel>Model</InputLabel>
        <Select
          value={config.model || 'gpt-3.5-turbo'}
          onChange={(e) => handleConfigChange('model', e.target.value)}
        >
          <MenuItem value="gpt-3.5-turbo">GPT-3.5 Turbo</MenuItem>
          <MenuItem value="gpt-3.5-turbo-16k">GPT-3.5 Turbo 16K</MenuItem>
          <MenuItem value="gpt-4">GPT-4</MenuItem>
          <MenuItem value="gpt-4-turbo-preview">GPT-4 Turbo</MenuItem>
          <MenuItem value="gemini-pro">Gemini Pro</MenuItem>
          <MenuItem value="gemini-pro-vision">Gemini Pro Vision</MenuItem>
        </Select>
      </FormControl>

      <Typography gutterBottom sx={{ mt: 2 }}>
        Temperature: {config.temperature || 0.7}
      </Typography>
      <Slider
        value={config.temperature || 0.7}
        onChange={(e, value) => handleConfigChange('temperature', value)}
        min={0}
        max={2}
        step={0.1}
        marks
        valueLabelDisplay="auto"
      />

      <TextField
        fullWidth
        label="Max Tokens"
        type="number"
        value={config.max_tokens || 1000}
        onChange={(e) => handleConfigChange('max_tokens', parseInt(e.target.value))}
        margin="normal"
        size="small"
      />

      <TextField
        fullWidth
        label="Custom Prompt (Optional)"
        multiline
        rows={3}
        value={config.custom_prompt || ''}
        onChange={(e) => handleConfigChange('custom_prompt', e.target.value)}
        margin="normal"
        size="small"
      />

      <FormControlLabel
        control={
          <Switch
            checked={config.use_web_search || false}
            onChange={(e) => handleConfigChange('use_web_search', e.target.checked)}
          />
        }
        label="Use Web Search"
      />
    </Box>
  );

  const renderOutputConfig = () => (
    <Box>
      <FormControlLabel
        control={
          <Switch
            checked={config.show_timestamp || true}
            onChange={(e) => handleConfigChange('show_timestamp', e.target.checked)}
          />
        }
        label="Show Timestamp"
      />
      <FormControlLabel
        control={
          <Switch
            checked={config.show_source || true}
            onChange={(e) => handleConfigChange('show_source', e.target.checked)}
          />
        }
        label="Show Source"
      />
      <TextField
        fullWidth
        label="Max Response Length"
        type="number"
        value={config.max_response_length || 2000}
        onChange={(e) => handleConfigChange('max_response_length', parseInt(e.target.value))}
        margin="normal"
        size="small"
      />
    </Box>
  );

  const renderConfig = () => {
    if (!selectedNode) return null;

    switch (selectedNode.type) {
      case 'user_query':
        return renderUserQueryConfig();
      case 'knowledge_base':
        return renderKnowledgeBaseConfig();
      case 'llm_engine':
        return renderLLMEngineConfig();
      case 'output':
        return renderOutputConfig();
      default:
        return <Typography>No configuration available</Typography>;
    }
  };

  if (!selectedNode) {
    return (
      <Box sx={{ p: 2, height: '100%' }}>
        <Typography variant="h6" gutterBottom>
          Configuration
        </Typography>
        <Typography color="text.secondary">
          Select a component to configure its settings
        </Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 2, height: '100%', overflow: 'auto' }}>
      <Typography variant="h6" gutterBottom>
        Configuration
      </Typography>
      
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom>
          {selectedNode.data.label}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Type: {selectedNode.type.replace('_', ' ').toUpperCase()}
        </Typography>
      </Paper>

      <Divider sx={{ my: 2 }} />

      {renderConfig()}

      {hasChanges && (
        <Box sx={{ mt: 3 }}>
          <Button
            variant="contained"
            fullWidth
            onClick={handleSave}
          >
            Save Changes
          </Button>
        </Box>
      )}
    </Box>
  );
};

export default ConfigurationPanel;