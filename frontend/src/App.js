import React, { useState, useEffect } from 'react';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  Button,
  Container,
  Grid,
  Paper,
  Snackbar,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
} from '@mui/material';
import { ReactFlow, ReactFlowProvider, addEdge, useNodesState, useEdgesState, Controls, Background } from 'reactflow';
import 'reactflow/dist/style.css';

import WorkflowBuilder from './components/WorkflowBuilder';
import ComponentLibrary from './components/ComponentLibrary';
import ConfigurationPanel from './components/ConfigurationPanel';
import ChatInterface from './components/ChatInterface';
import { apiService } from './services/apiService';

function App() {
  const [workflows, setWorkflows] = useState([]);
  const [selectedWorkflow, setSelectedWorkflow] = useState(null);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [showChat, setShowChat] = useState(false);
  const [showNewWorkflow, setShowNewWorkflow] = useState(false);
  const [newWorkflowName, setNewWorkflowName] = useState('');
  const [newWorkflowDescription, setNewWorkflowDescription] = useState('');
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' });

  useEffect(() => {
    loadWorkflows();
  }, []);

  const loadWorkflows = async () => {
    try {
      const data = await apiService.getWorkflows();
      setWorkflows(data);
    } catch (error) {
      showSnackbar('Error loading workflows', 'error');
    }
  };

  const showSnackbar = (message, severity = 'info') => {
    setSnackbar({ open: true, message, severity });
  };

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  const handleCreateWorkflow = async () => {
    try {
      const workflow = await apiService.createWorkflow({
        name: newWorkflowName,
        description: newWorkflowDescription,
      });
      setWorkflows([...workflows, workflow]);
      setSelectedWorkflow(workflow);
      setShowNewWorkflow(false);
      setNewWorkflowName('');
      setNewWorkflowDescription('');
      showSnackbar('Workflow created successfully', 'success');
    } catch (error) {
      showSnackbar('Error creating workflow', 'error');
    }
  };

  const handleSelectWorkflow = async (workflow) => {
    try {
      const fullWorkflow = await apiService.getWorkflow(workflow.id);
      setSelectedWorkflow(fullWorkflow);
      
      // Load workflow components and convert to nodes
      const components = await apiService.getWorkflowComponents(workflow.id);
      const workflowNodes = components.map(comp => ({
        id: comp.id.toString(),
        type: comp.component_type,
        position: { x: comp.position_x, y: comp.position_y },
        data: { 
          label: comp.name,
          component: comp,
          config: comp.configuration || {}
        },
      }));
      
      setNodes(workflowNodes);
      
      // Load connections and convert to edges
      const connections = await apiService.getWorkflowConnections(workflow.id);
      const workflowEdges = connections.map(conn => ({
        id: `e${conn.source_component_id}-${conn.target_component_id}`,
        source: conn.source_component_id.toString(),
        target: conn.target_component_id.toString(),
        type: 'smoothstep',
        animated: true,
      }));
      
      setEdges(workflowEdges);
      
    } catch (error) {
      showSnackbar('Error loading workflow', 'error');
    }
  };

  const handleNodeClick = (event, node) => {
    setSelectedNode(node);
  };

  const handleNodeDragStop = async (event, node) => {
    try {
      await apiService.updateComponent(node.id, {
        position_x: node.position.x,
        position_y: node.position.y,
      });
    } catch (error) {
      showSnackbar('Error updating component position', 'error');
    }
  };

  const handleConnect = async (params) => {
    try {
      await apiService.createConnection(selectedWorkflow.id, {
        source_component_id: parseInt(params.source),
        target_component_id: parseInt(params.target),
      });
      
      setEdges((eds) => addEdge(params, eds));
    } catch (error) {
      showSnackbar('Error creating connection', 'error');
    }
  };

  const handleAddComponent = async (componentType) => {
    if (!selectedWorkflow) {
      showSnackbar('Please select a workflow first', 'warning');
      return;
    }

    try {
      const component = await apiService.createComponent(selectedWorkflow.id, {
        component_type: componentType,
        name: `${componentType.replace('_', ' ').toUpperCase()} Component`,
        position_x: Math.random() * 400,
        position_y: Math.random() * 400,
        configuration: getDefaultConfig(componentType),
      });

      const newNode = {
        id: component.id.toString(),
        type: componentType,
        position: { x: component.position_x, y: component.position_y },
        data: { 
          label: component.name,
          component: component,
          config: component.configuration || {}
        },
      };

      setNodes((nds) => [...nds, newNode]);
      showSnackbar('Component added successfully', 'success');
    } catch (error) {
      showSnackbar('Error adding component', 'error');
    }
  };

  const getDefaultConfig = (componentType) => {
    const configs = {
      user_query: { placeholder: 'Enter your question...', max_length: 1000 },
      knowledge_base: { collection_name: 'default', similarity_threshold: 0.7, max_results: 5 },
      llm_engine: { provider: 'openai', model: 'gpt-3.5-turbo', temperature: 0.7, max_tokens: 1000 },
      output: { show_timestamp: true, show_source: true, max_response_length: 2000 },
    };
    return configs[componentType] || {};
  };

  const handleUpdateComponent = async (componentId, updates) => {
    try {
      await apiService.updateComponent(componentId, updates);
      setNodes((nds) =>
        nds.map((node) =>
          node.id === componentId.toString()
            ? { ...node, data: { ...node.data, config: { ...node.data.config, ...updates.configuration } } }
            : node
        )
      );
      showSnackbar('Component updated successfully', 'success');
    } catch (error) {
      showSnackbar('Error updating component', 'error');
    }
  };

  const handleExecuteWorkflow = () => {
    if (!selectedWorkflow) {
      showSnackbar('Please select a workflow first', 'warning');
      return;
    }
    setShowChat(true);
  };

  return (
    <ReactFlowProvider>
      <Box sx={{ flexGrow: 1, height: '100vh', display: 'flex', flexDirection: 'column' }}>
        {/* Header */}
        <AppBar position="static">
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              Intelligent Workflow Builder
            </Typography>
            <Button color="inherit" onClick={() => setShowNewWorkflow(true)}>
              New Workflow
            </Button>
            <Button 
              color="inherit" 
              onClick={handleExecuteWorkflow}
              disabled={!selectedWorkflow}
            >
              Chat with Stack
            </Button>
          </Toolbar>
        </AppBar>

        {/* Main Content */}
        <Box sx={{ flexGrow: 1, display: 'flex' }}>
          {/* Left Sidebar - Component Library */}
          <Box sx={{ width: 250, borderRight: 1, borderColor: 'divider' }}>
            <ComponentLibrary onAddComponent={handleAddComponent} />
          </Box>

          {/* Center - Workflow Builder */}
          <Box sx={{ flexGrow: 1, position: 'relative' }}>
            <WorkflowBuilder
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onNodeClick={handleNodeClick}
              onNodeDragStop={handleNodeDragStop}
              onConnect={handleConnect}
            />
          </Box>

          {/* Right Sidebar - Configuration Panel */}
          <Box sx={{ width: 300, borderLeft: 1, borderColor: 'divider' }}>
            <ConfigurationPanel
              selectedNode={selectedNode}
              onUpdateComponent={handleUpdateComponent}
            />
          </Box>
        </Box>

        {/* Workflow Selection Dialog */}
        <Dialog open={!selectedWorkflow && workflows.length > 0} maxWidth="md" fullWidth>
          <DialogTitle>Select a Workflow</DialogTitle>
          <DialogContent>
            <Grid container spacing={2}>
              {workflows.map((workflow) => (
                <Grid item xs={12} sm={6} key={workflow.id}>
                  <Paper 
                    sx={{ p: 2, cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}
                    onClick={() => handleSelectWorkflow(workflow)}
                  >
                    <Typography variant="h6">{workflow.name}</Typography>
                    <Typography variant="body2" color="text.secondary">
                      {workflow.description}
                    </Typography>
                  </Paper>
                </Grid>
              ))}
            </Grid>
          </DialogContent>
        </Dialog>

        {/* New Workflow Dialog */}
        <Dialog open={showNewWorkflow} onClose={() => setShowNewWorkflow(false)}>
          <DialogTitle>Create New Workflow</DialogTitle>
          <DialogContent>
            <TextField
              autoFocus
              margin="dense"
              label="Workflow Name"
              fullWidth
              variant="outlined"
              value={newWorkflowName}
              onChange={(e) => setNewWorkflowName(e.target.value)}
            />
            <TextField
              margin="dense"
              label="Description"
              fullWidth
              multiline
              rows={3}
              variant="outlined"
              value={newWorkflowDescription}
              onChange={(e) => setNewWorkflowDescription(e.target.value)}
            />
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setShowNewWorkflow(false)}>Cancel</Button>
            <Button onClick={handleCreateWorkflow} variant="contained">
              Create
            </Button>
          </DialogActions>
        </Dialog>

        {/* Chat Interface */}
        <ChatInterface
          open={showChat}
          onClose={() => setShowChat(false)}
          workflow={selectedWorkflow}
        />

        {/* Snackbar */}
        <Snackbar
          open={snackbar.open}
          autoHideDuration={6000}
          onClose={handleCloseSnackbar}
        >
          <Alert onClose={handleCloseSnackbar} severity={snackbar.severity}>
            {snackbar.message}
          </Alert>
        </Snackbar>
      </Box>
    </ReactFlowProvider>
  );
}

export default App;
