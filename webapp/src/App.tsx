import { useState, FC, ChangeEvent } from 'react';
import { Container, Box, Alert, Dialog, DialogTitle, DialogContent, DialogContentText, DialogActions, Button } from '@mui/material';
import ChatHeader from './components/ChatHeader';
import ChatMessages from './components/ChatMessages';
import FilePreview from './components/FilePreview';
import MessageInput from './components/MessageInput';
import { ChatMessage } from './types/globalTypes';
import './App.css';

const API_ENDPOINT = 'http://localhost:8000/api/v1/message';
const API_SETTINGS_URL = 'http://localhost:8000/api/v1/settings';

const App: FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
  const [candidateId, setCandidateId] = useState<number | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [msModel, setMsModel] = useState<boolean>(false);
  const [confirmDialogOpen, setConfirmDialogOpen] = useState(false);
  const [pendingMsModelState, setPendingMsModelState] = useState(false);

  const handleFileSelect = (e: ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
    }
  };

  const handleRemoveFile = () => {
    setFile(null);
  };

  const handleToggleMsModel = (checked: boolean) => {
    if (checked) {
      // Show confirmation dialog when enabling
      setPendingMsModelState(true);
      setConfirmDialogOpen(true);
    } else {
      // Disable without confirmation
      disableMsModel();
    }
  };

  const handleConfirmMsModel = async () => {
    setConfirmDialogOpen(false);
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-foundry-model`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle Foundry Model');
      }

      const data = await response.json();
      setMsModel(data.enabled);
      // Clear messages when enabling Foundry Model
      if (data.enabled) {
        setMessages([]);
        setInput('');
        setFile(null);
      }
    } catch (err) {
      console.error('Error toggling Foundry Model:', err);
      setMsModel(true);
    }
  };

  const handleCancelMsModel = () => {
    setConfirmDialogOpen(false);
    setPendingMsModelState(false);
  };

  const disableMsModel = async () => {
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-foundry-model`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle Foundry Model');
      }

      const data = await response.json();
      setMsModel(data.enabled);
    } catch (err) {
      console.error('Error toggling Foundry Model:', err);
      setMsModel(false);
    }
  };

  const handleSendMessage = async () => {
    const message = input.trim();
    if (!message && !file) {
      return;
    }

    const userMessage: ChatMessage = {
      id: Date.now(),
      type: file ? 'file' : 'text',
      content: message,
      file: file ? file.name : null,
      timestamp: new Date().toLocaleTimeString(),
      sender: 'user',
    };

    setMessages([...messages, userMessage]);

    setLoading(true);
    setError(null);

    try {
      // Use FormData for /message endpoint
      const formData = new FormData();

      if (message) {
        formData.append('message', message);
      }

      if (file) {
        formData.append('file', file);
      }

      // Include candidate_id if available (from previous CV upload)
      if (candidateId) {
        formData.append('candidate_id', candidateId.toString());
      }

      const response = await fetch(API_ENDPOINT, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to send message');
      }

      const responseData = await response.json();

      // Extract and store candidate_id from response (especially from file uploads)
      if (responseData.candidate_id && !candidateId) {
        setCandidateId(responseData.candidate_id);
      }

      // Add agent response to chat
      const agentMessage: ChatMessage = {
        id: Date.now() + 1,
        type: 'text',
        content: responseData.agent_response,
        file: null,
        timestamp: new Date().toLocaleTimeString(),
        sender: 'agent',
      };

      setMessages((prev) => [...prev, agentMessage]);

      setInput('');
      setFile(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container 
      maxWidth="md"
      sx={{
        minHeight: '100vh',
        transition: 'background 0.3s ease',
      }}
    >
      <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column', py: 2 }}>
        <ChatHeader 
          msModel={msModel}
          onToggleMsModel={handleToggleMsModel}
        />

        <ChatMessages messages={messages} />

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <FilePreview file={file} onRemove={handleRemoveFile} />

        <MessageInput
          value={input}
          onChange={setInput}
          onSend={handleSendMessage}
          onFileSelect={handleFileSelect}
          loading={loading}
          disabled={!input.trim() && !file}
        />

        <Dialog
          open={confirmDialogOpen}
          onClose={handleCancelMsModel}
          aria-labelledby="alert-dialog-title"
          aria-describedby="alert-dialog-description"
        >
          <DialogTitle id="alert-dialog-title" sx={{ color: '#0078D4', fontWeight: 'bold' }}>
            Enable Foundry Model?
          </DialogTitle>
          <DialogContent>
            <DialogContentText id="alert-dialog-description">
              Enabling the Foundry Model will switch to Microsoft's AI model. <strong>All conversation history will be cleared.</strong> Are you sure you want to proceed?
            </DialogContentText>
          </DialogContent>
          <DialogActions>
            <Button onClick={handleCancelMsModel} sx={{ color: '#666' }}>
              Cancel
            </Button>
            <Button 
              onClick={handleConfirmMsModel} 
              autoFocus
              sx={{ 
                backgroundColor: '#0078D4',
                color: 'white',
                '&:hover': {
                  backgroundColor: '#106EBE',
                },
              }}
              variant="contained"
            >
              Confirm
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </Container>
  );
};

export default App;
