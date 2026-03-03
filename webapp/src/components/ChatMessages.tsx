import { Box, Paper, Typography } from '@mui/material';
import { useEffect, useRef } from 'react';
import { ChatMessagesProps } from '../types/globalTypes';

function ChatMessages({ messages }: Readonly<ChatMessagesProps>) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  return (
    <Paper
      sx={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        bgcolor: '#f5f5f5c7',
        mb: 2,
      }}>
      <Box
        sx={{
          flex: 1,
          overflowY: 'auto',
          p: 2,
          display: 'flex',
          flexDirection: 'column',
          gap: 1.5,
        }}>
        {messages.length === 0 ? (
          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              height: '100%',
              color: '#999',
            }}>
            <Typography variant="body1">No messages yet. Start by sending one!</Typography>
          </Box>
        ) : (
          messages.map((msg) => (
            <Box
              key={msg.id}
              sx={{
                display: 'flex',
                justifyContent: msg.sender === 'user' ? 'flex-end' : 'flex-start',
              }}>
              <Paper
                sx={{
                  maxWidth: '70%',
                  p: 2,
                  bgcolor: msg.sender === 'user' ? '#2196F3' : '#E0E0E0',
                  color: msg.sender === 'user' ? 'white' : 'black',
                  borderRadius: 2,
                }}>
                {msg.sender === 'agent' && (
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'block',
                      mb: 0.5,
                      fontWeight: 'bold',
                      fontSize: '0.75rem',
                    }}>
                    🤖 Agent
                  </Typography>
                )}
                <Typography variant="body2" sx={{ mb: msg.file ? 1 : 0 }}>
                  {msg.content}
                </Typography>
                {msg.file && (
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'block',
                      opacity: 0.8,
                      fontStyle: 'italic',
                    }}>
                    📎 {msg.file}
                  </Typography>
                )}
                <Typography
                  variant="caption"
                  sx={{
                    display: 'block',
                    mt: 1,
                    opacity: msg.sender === 'user' ? 0.7 : 0.6,
                  }}>
                  {msg.timestamp}
                </Typography>
              </Paper>
            </Box>
          ))
        )}
        <div ref={messagesEndRef} />
      </Box>
    </Paper>
  );
}

export default ChatMessages;
