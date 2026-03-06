import { useState, FC, ChangeEvent } from 'react';
import { Container, Box, Alert } from '@mui/material';
import ChatHeader from './components/ChatHeader';
import ChatMessages from './components/ChatMessages';
import FilePreview from './components/FilePreview';
import MessageInput from './components/MessageInput';
import { ChatMessage } from './types/globalTypes';
import './App.css';

const API_ENDPOINT = 'http://localhost:8000/api/v1/message';

const App: FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
  const [candidateId, setCandidateId] = useState<number | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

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
    <Container maxWidth="md">
      <Box sx={{ height: '100vh', display: 'flex', flexDirection: 'column', py: 2 }}>
        <ChatHeader />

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
      </Box>
    </Container>
  );
};

export default App;
