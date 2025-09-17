import React from 'react';
import {
  Box,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
} from '@mui/material';
import {
  Search as SearchIcon,
  LibraryBooks as LibraryIcon,
  SmartToy as AIIcon,
  Chat as ChatIcon,
} from '@mui/icons-material';

const ComponentLibrary = ({ onAddComponent }) => {
  const components = [
    {
      type: 'user_query',
      name: 'User Query',
      description: 'Entry point for user questions',
      icon: <SearchIcon />,
      color: '#1976d2',
    },
    {
      type: 'knowledge_base',
      name: 'Knowledge Base',
      description: 'Document processing and search',
      icon: <LibraryIcon />,
      color: '#388e3c',
    },
    {
      type: 'llm_engine',
      name: 'LLM Engine',
      description: 'AI response generation',
      icon: <AIIcon />,
      color: '#f57c00',
    },
    {
      type: 'output',
      name: 'Output',
      description: 'Display final response',
      icon: <ChatIcon />,
      color: '#7b1fa2',
    },
  ];

  const handleDragStart = (event, componentType) => {
    event.dataTransfer.setData('application/reactflow', componentType);
    event.dataTransfer.effectAllowed = 'move';
  };

  return (
    <Box sx={{ height: '100%', p: 2 }}>
      <Typography variant="h6" gutterBottom>
        Component Library
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Drag components to the canvas to build your workflow
      </Typography>
      
      <List>
        {components.map((component, index) => (
          <React.Fragment key={component.type}>
            <Paper
              elevation={2}
              sx={{
                mb: 1,
                cursor: 'grab',
                '&:hover': {
                  elevation: 4,
                },
                '&:active': {
                  cursor: 'grabbing',
                },
              }}
              draggable
              onDragStart={(e) => handleDragStart(e, component.type)}
              onClick={() => onAddComponent(component.type)}
            >
              <ListItem disablePadding>
                <ListItemButton>
                  <ListItemIcon sx={{ color: component.color }}>
                    {component.icon}
                  </ListItemIcon>
                  <ListItemText
                    primary={component.name}
                    secondary={component.description}
                    primaryTypographyProps={{
                      fontSize: '14px',
                      fontWeight: 'bold',
                    }}
                    secondaryTypographyProps={{
                      fontSize: '12px',
                    }}
                  />
                </ListItemButton>
              </ListItem>
            </Paper>
            {index < components.length - 1 && <Divider sx={{ my: 1 }} />}
          </React.Fragment>
        ))}
      </List>
    </Box>
  );
};

export default ComponentLibrary;
