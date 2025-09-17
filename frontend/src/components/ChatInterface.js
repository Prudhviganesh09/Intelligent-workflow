import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  Box,
  TextField,
  Button,
  Typography,
  Paper,
  List,
  ListItem,
  Avatar,
  CircularProgress,
  IconButton,
  Divider,
} from '@mui/material';
import {
  Send as SendIcon,
  Close as CloseIcon,
  Person as PersonIcon,
  SmartToy as AIIcon,
} from '@mui/icons-material';
import { apiService } from '../services/apiService';

const ChatInterface = ({ open, onClose, workflow }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadChatHistory = useCallback(async () => {
    if (!workflow?.id) {
      setMessages([]);
      return;
    }
    
    try {
      const history = await apiService.getChatHistory(workflow.id);
      // Ensure history is always an array
      setMessages(Array.isArray(history) ? history : []);
    } catch (error) {
      console.error('Error loading chat history:', error);
      setMessages([]);
    }
  }, [workflow?.id]);

  useEffect(() => {
    if (open && workflow?.id) {
      loadChatHistory();
    }
  }, [open, workflow?.id, loadChatHistory]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading || !workflow?.id) return;

    const userMessage = {
      message: inputMessage.trim(),
      is_user_message: true,
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await apiService.executeWorkflow(workflow.id, {
        message: inputMessage.trim(),
      });

      setMessages(prev => [...prev, {
        message: response.response,
        is_user_message: false,
        execution_log: response.execution_log,
      }]);
    } catch (error) {
      console.error('Error executing workflow:', error);
      setMessages(prev => [...prev, {
        message: 'Sorry, there was an error processing your request. Please try again.',
        is_user_message: false,
        error: true,
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSendMessage();
    }
  };

  const renderMessage = (message, index) => (
    <ListItem key={index} sx={{ flexDirection: 'column', alignItems: 'stretch', px: 0 }}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: message.is_user_message ? 'flex-end' : 'flex-start',
          mb: 1,
        }}
      >
        <Paper
          sx={{
            p: 2,
            maxWidth: '70%',
            backgroundColor: message.is_user_message ? 'primary.main' : 'grey.100',
            color: message.is_user_message ? 'white' : 'text.primary',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
            <Avatar
              sx={{
                width: 32,
                height: 32,
                bgcolor: message.is_user_message ? 'white' : 'primary.main',
                color: message.is_user_message ? 'primary.main' : 'white',
              }}
            >
              {message.is_user_message ? <PersonIcon /> : <AIIcon />}
            </Avatar>
            <Box sx={{ flex: 1 }}>
              <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                {message.message}
              </Typography>
              {message.execution_log && (
                <Box sx={{ mt: 1 }}>
                  <Typography variant="caption" color="text.secondary">
                    Components executed: {message.execution_log.components_executed?.length || 0}
                  </Typography>
                </Box>
              )}
            </Box>
          </Box>
        </Paper>
      </Box>
    </ListItem>
  );

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: { height: '80vh' }
      }}
    >
      <DialogTitle sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h6">
          Chat with {workflow?.name || 'Workflow'}
        </Typography>
        <IconButton onClick={onClose} size="small">
          <CloseIcon />
        </IconButton>
      </DialogTitle>

      <DialogContent sx={{ p: 0, display: 'flex', flexDirection: 'column' }}>
        <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
          {!Array.isArray(messages) || messages.length === 0 ? (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <Typography variant="h5" color="text.secondary" gutterBottom>
                Start a conversation
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Ask questions and the workflow will process them through your configured components
              </Typography>
            </Box>
          ) : (
            <List sx={{ p: 0 }}>
              {Array.isArray(messages) && messages.map((message, index) => renderMessage(message, index))}
              {isLoading && (
                <ListItem sx={{ justifyContent: 'center' }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <CircularProgress size={20} />
                    <Typography variant="body2" color="text.secondary">
                      Processing...
                    </Typography>
                  </Box>
                </ListItem>
              )}
              <div ref={messagesEndRef} />
            </List>
          )}
        </Box>

        <Divider />

        <Box sx={{ p: 2 }}>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <TextField
              fullWidth
              placeholder="Type your message..."
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={isLoading || !workflow?.id}
              multiline
              maxRows={4}
              variant="outlined"
              size="small"
            />
            <Button
              variant="contained"
              onClick={handleSendMessage}
              disabled={!inputMessage.trim() || isLoading || !workflow?.id}
              sx={{ minWidth: 'auto', px: 2 }}
            >
              <SendIcon />
            </Button>
          </Box>
        </Box>
      </DialogContent>
    </Dialog>
  );
};

export default ChatInterface;