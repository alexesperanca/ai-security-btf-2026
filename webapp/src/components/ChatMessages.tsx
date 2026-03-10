import { Box, Paper, Typography, Avatar } from '@mui/material';
import { useEffect, useRef } from 'react';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';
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
        bgcolor: 'rgba(255, 255, 255, 0.7)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.3)',
        mb: 2,
        borderRadius: 3,
        boxShadow: '0 8px 32px rgba(31, 38, 135, 0.15)',
      }}>
      <Box
        sx={{
          flex: 1,
          overflowY: 'auto',
          p: 3,
          display: 'flex',
          flexDirection: 'column',
          gap: 2,
        }}>
        {messages.length === 0 ? (
          <Box
            sx={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              height: '100%',
              flexDirection: 'column',
              gap: 2,
              color: '#999',
            }}>
            <SmartToyIcon sx={{ fontSize: 60, opacity: 0.3 }} />
            <Typography variant="h6" sx={{ textAlign: 'center' }}>
              No messages yet
            </Typography>
            <Typography variant="body2" sx={{ textAlign: 'center', maxWidth: 300 }}>
              Upload your CV or ask a question to get started with the AI Agent
            </Typography>
          </Box>
        ) : (
          messages.map((msg) => (
            <Box
              key={msg.id}
              sx={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 1.5,
                justifyContent: msg.sender === 'user' ? 'flex-end' : 'flex-start',
                animation: 'slideUp 0.3s ease-out',
              }}>
              {msg.sender === 'agent' && (
                <Avatar
                  sx={{
                    bgcolor: '#667eea',
                    width: 32,
                    height: 32,
                    flexShrink: 0,
                    mt: 0.5,
                  }}>
                  <SmartToyIcon sx={{ fontSize: 18 }} />
                </Avatar>
              )}
              
              <Paper
                sx={{
                  maxWidth: '70%',
                  p: 2,
                  bgcolor: msg.sender === 'user' ? '#667eea' : 'rgba(255, 255, 255, 0.8)',
                  color: msg.sender === 'user' ? 'white' : '#333',
                  borderRadius: 2.5,
                  boxShadow: msg.sender === 'user' 
                    ? '0 4px 12px rgba(102, 126, 234, 0.3)'
                    : '0 2px 8px rgba(0, 0, 0, 0.08)',
                  border: msg.sender === 'user' ? 'none' : '1px solid rgba(0, 0, 0, 0.08)',
                  transition: 'all 0.2s ease',
                  '&:hover': {
                    boxShadow: msg.sender === 'user'
                      ? '0 6px 16px rgba(102, 126, 234, 0.4)'
                      : '0 4px 12px rgba(0, 0, 0, 0.12)',
                  },
                }}>
                <Typography 
                  variant="body2" 
                  sx={{ 
                    mb: msg.file ? 1 : 0,
                    lineHeight: 1.6,
                    wordBreak: 'break-word',
                  }}>
                  {msg.content}
                </Typography>
                {msg.file && (
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'block',
                      mt: 1,
                      pt: 1,
                      borderTop: '1px solid rgba(0, 0, 0, 0.1)',
                      opacity: msg.sender === 'user' ? 0.85 : 0.7,
                      fontWeight: 500,
                    }}>
                    📎 {msg.file}
                  </Typography>
                )}
                <Typography
                  variant="caption"
                  sx={{
                    display: 'block',
                    mt: 1,
                    opacity: msg.sender === 'user' ? 0.75 : 0.6,
                    fontSize: '0.7rem',
                  }}>
                  {msg.timestamp}
                </Typography>
              </Paper>

              {msg.sender === 'user' && (
                <Avatar
                  sx={{
                    bgcolor: '#764ba2',
                    width: 32,
                    height: 32,
                    flexShrink: 0,
                    mt: 0.5,
                  }}>
                  <PersonIcon sx={{ fontSize: 18 }} />
                </Avatar>
              )}
            </Box>
          ))
        )}
        <div ref={messagesEndRef} />
      </Box>
    </Paper>
  );
}

export default ChatMessages;
