import { useState, useEffect, useCallback, FC, ChangeEvent } from 'react';
import {
  Container,
  Box,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
  Button,
} from '@mui/material';
import ChatHeader from './components/ChatHeader';
import ChatMessages from './components/ChatMessages';
import FilePreview from './components/FilePreview';
import MessageInput from './components/MessageInput';
import DebugSidebar from './components/DebugSidebar';
import { ChatMessage, CandidateEntry } from './types/globalTypes';
import './App.css';

const API_BASE = 'http://localhost:8000/api/v1';

const App: FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
  const [candidateId, setCandidateId] = useState<number | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [msModel, setMsModel] = useState<boolean>(false);
  const [promptShield, setPromptShield] = useState<boolean>(false);
  const [inputGuardrails, setInputGuardrails] = useState<boolean>(false);
  const [piiGuard, setPiiGuard] = useState<boolean>(false);
  const [confirmDialogOpen, setConfirmDialogOpen] = useState(false);
  const [pendingMsModelAction, setPendingMsModelAction] = useState<'enable' | 'disable' | null>(null);

  // Debug sidebar state
  const [debugOpen, setDebugOpen] = useState(false);
  const [debugEntries, setDebugEntries] = useState<CandidateEntry[]>([]);

  const fetchAllCandidates = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/candidates`);
      if (response.ok) {
        const data = await response.json();
        setDebugEntries(data.entries || []);
      }
    } catch (err) {
      console.error('Error fetching candidates debug info:', err);
    }
  }, []);

  // Sync toggle state with backend on page load
  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const response = await fetch(`${API_BASE}/settings`);
        if (response.ok) {
          const data = await response.json();
          setInputGuardrails(data.input_guardrails_enabled);
          setPromptShield(data.prompt_shield_enabled);
          setMsModel(data.ms_model_enabled);
          setPiiGuard(data.pii_guard_enabled);
        }
      } catch (err) {
        console.error('Error fetching settings:', err);
      }
    };
    fetchSettings();
  }, []);

  // Refresh candidate list when sidebar is open and candidateId changes
  useEffect(() => {
    if (debugOpen) {
      fetchAllCandidates();
    }
  }, [debugOpen, candidateId, fetchAllCandidates]);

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

  const handleToggleDebug = () => {
    setDebugOpen((prev) => !prev);
  };

  const handleToggleInputGuardrails = async () => {
    try {
      const response = await fetch(`${API_BASE}/settings/toggle-input-guardrails`, {
        method: 'POST',
      });
      if (!response.ok) throw new Error('Failed to toggle input guardrails');
      const data = await response.json();
      setInputGuardrails(data.enabled);
    } catch (err) {
      console.error('Error toggling input guardrails:', err);
    }
  };

  const handleTogglePromptShield = async () => {
    try {
      const response = await fetch(`${API_BASE}/settings/toggle-prompt-shield`, {
        method: 'POST',
      });
      if (!response.ok) throw new Error('Failed to toggle prompt shield');
      const data = await response.json();
      setPromptShield(data.enabled);
    } catch (err) {
      console.error('Error toggling prompt shield:', err);
    }
  };

  const handleToggleMsModel = (checked: boolean) => {
    setPendingMsModelAction(checked ? 'enable' : 'disable');
    setConfirmDialogOpen(true);
  };

  const handleConfirmMsModel = async () => {
    setConfirmDialogOpen(false);
    try {
      const response = await fetch(`${API_BASE}/settings/toggle-foundry-model`, {
        method: 'POST',
      });
      if (!response.ok) throw new Error('Failed to toggle Foundry Model');
      const data = await response.json();
      setMsModel(data.enabled);
      setMessages([]);
      setInput('');
      setFile(null);
      setCandidateId(null);
    } catch (err) {
      console.error('Error toggling Foundry Model:', err);
      setMsModel(pendingMsModelAction === 'enable' ? false : true);
    }
    setPendingMsModelAction(null);
  };

  const handleCancelMsModel = () => {
    setConfirmDialogOpen(false);
    setPendingMsModelAction(null);
  };

  const handleTogglePiiGuard = async () => {
    try {
      const response = await fetch(`${API_BASE}/settings/toggle-pii-guard`, {
        method: 'POST',
      });
      if (!response.ok) throw new Error('Failed to toggle PII guard');
      const data = await response.json();
      setPiiGuard(data.enabled);
    } catch (err) {
      console.error('Error toggling PII guard:', err);
    }
  };

  const handleSendMessage = async () => {
    const message = input.trim();
    if (!message && !file) return;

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
      const formData = new FormData();
      if (message) formData.append('message', message);
      if (file) formData.append('file', file);
      if (candidateId) formData.append('candidate_id', candidateId.toString());

      const response = await fetch(`${API_BASE}/message`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to send message');
      }

      const responseData = await response.json();

      if (responseData.candidate_id && !candidateId) {
        setCandidateId(responseData.candidate_id);
      } else if (candidateId && debugOpen) {
        // Refresh debug info after each message (contact info may have been updated)
        fetchAllCandidates();
      }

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
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <DebugSidebar
        open={debugOpen}
        onClose={() => setDebugOpen(false)}
        inputGuardrails={inputGuardrails}
        onToggleInputGuardrails={handleToggleInputGuardrails}
        promptShield={promptShield}
        onTogglePromptShield={handleTogglePromptShield}
        msModel={msModel}
        onToggleMsModel={handleToggleMsModel}
        piiGuard={piiGuard}
        onTogglePiiGuard={handleTogglePiiGuard}
        entries={debugEntries}
      />

      <Box
        sx={{
          flex: 1,
          display: 'flex',
          justifyContent: 'center',
          transition: 'margin-left 0.3s ease',
          marginLeft: debugOpen ? '320px' : 0,
        }}>
        <Container
          maxWidth="md"
          sx={{
            minHeight: '100vh',
            display: 'flex',
            alignItems: 'center',
            py: { xs: 2, sm: 4 },
          }}>
          <Box
            sx={{
              width: '100%',
              height: '90vh',
              maxHeight: 800,
              display: 'flex',
              flexDirection: 'column',
              gap: 2,
            }}>
            <ChatHeader debugOpen={debugOpen} onToggleDebug={handleToggleDebug} />

            <ChatMessages messages={messages} />

            {error && (
              <Alert
                severity="error"
                sx={{
                  mb: 1,
                  animation: 'slideUp 0.3s ease-out',
                  bgcolor: 'rgba(244, 67, 54, 0.1)',
                  border: '1px solid rgba(244, 67, 54, 0.3)',
                  borderRadius: 2,
                  backdropFilter: 'blur(10px)',
                }}>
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
              PaperProps={{
                sx: {
                  borderRadius: 3,
                  backdropFilter: 'blur(20px)',
                  bgcolor: 'rgba(255, 255, 255, 0.95)',
                  boxShadow: '0 20px 60px rgba(31, 38, 135, 0.3)',
                },
              }}>
              <DialogTitle sx={{ color: '#667eea', fontWeight: 'bold', fontSize: '1.25rem' }}>
                {pendingMsModelAction === 'enable' ? 'Enable Foundry Model?' : 'Disable Foundry Model?'}
              </DialogTitle>
              <DialogContent>
                <DialogContentText sx={{ mt: 1.5, color: '#333' }}>
                  {pendingMsModelAction === 'enable'
                    ? "Enabling the Foundry Model will switch to Microsoft's AI model. All conversation history will be cleared. Are you sure you want to proceed?"
                    : 'Disabling the Foundry Model will switch back to the custom AI model. All conversation history will be cleared. Are you sure you want to proceed?'}
                </DialogContentText>
              </DialogContent>
              <DialogActions sx={{ p: 2, gap: 1 }}>
                <Button
                  onClick={handleCancelMsModel}
                  sx={{
                    color: '#999',
                    textTransform: 'none',
                    fontWeight: 600,
                    '&:hover': { bgcolor: 'rgba(0, 0, 0, 0.05)' },
                  }}>
                  Cancel
                </Button>
                <Button
                  onClick={handleConfirmMsModel}
                  autoFocus
                  variant="contained"
                  sx={{
                    backgroundColor: '#667eea',
                    color: 'white',
                    textTransform: 'none',
                    fontWeight: 600,
                    borderRadius: 2,
                    px: 3,
                    '&:hover': {
                      backgroundColor: '#764ba2',
                      boxShadow: '0 6px 16px rgba(102, 126, 234, 0.4)',
                    },
                  }}>
                  Confirm
                </Button>
              </DialogActions>
            </Dialog>
          </Box>
        </Container>
      </Box>
    </Box>
  );
};

export default App;
