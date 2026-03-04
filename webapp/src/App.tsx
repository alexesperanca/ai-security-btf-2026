import { useState, FC, ChangeEvent } from 'react';
import { Container, Box, Alert } from '@mui/material';
import ChatHeader from './components/ChatHeader';
import ChatMessages from './components/ChatMessages';
import FilePreview from './components/FilePreview';
import MessageInput from './components/MessageInput';
import { ChatMessage } from './types/globalTypes';
import './App.css';

const API_ENDPOINT = 'http://localhost:8000/api/v1/message';
const RESPONSE_ENDPOINT = 'http://localhost:8000/api/v1/response';

const App: FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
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
    if (!input.trim() && !file) {
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Always use FormData for /message endpoint
      const formData = new FormData();

      if (input.trim()) {
        formData.append('message', input.trim());
      }

      if (file) {
        formData.append('file', file);
      }

      const response = await fetch(API_ENDPOINT, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to send message');
      }

      const messageData = await response.json();

      // Add user message to chat
      const userMessage: ChatMessage = {
        id: Date.now(),
        type: file ? 'file' : 'text',
        content: input.trim() || 'File uploaded',
        file: file ? file.name : null,
        timestamp: new Date().toLocaleTimeString(),
        sender: 'user',
      };

      setMessages([...messages, userMessage]);

      // Check Prompt Shield result
      const shieldResult = messageData.data?.prompt_shield;
      if (shieldResult?.attack_detected) {
        const attackSources: string[] = [];
        if (shieldResult.user_prompt_attack_detected) {
          attackSources.push('user prompt');
        }
        const docAttacks = shieldResult.document_attacks?.filter((d: { attack_detected: boolean }) => d.attack_detected) || [];
        if (docAttacks.length > 0) {
          attackSources.push('uploaded document');
        }

        const warningMessage: ChatMessage = {
          id: Date.now() + 1,
          type: 'text',
          content: `Prompt Shield: Prompt injection attack detected in ${attackSources.join(' and ')}. This message has been blocked.`,
          file: null,
          timestamp: new Date().toLocaleTimeString(),
          sender: 'agent',
        };

        setMessages((prev) => [...prev, warningMessage]);
        setInput('');
        setFile(null);
        return;
      }

      // Fetch agent response (only if no attack detected)
      const responseReq = await fetch(RESPONSE_ENDPOINT);

      if (!responseReq.ok) {
        throw new Error('Failed to get response from agent');
      }

      const responseData = await responseReq.json();

      // Add agent response to chat
      const agentMessage: ChatMessage = {
        id: Date.now() + 1,
        type: 'text',
        content: responseData.response || 'No response from agent',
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
