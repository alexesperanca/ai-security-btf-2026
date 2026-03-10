import { useState } from 'react';
import { Box, Typography, FormControlLabel, Switch, Paper, Stack } from '@mui/material';
import SecurityIcon from '@mui/icons-material/Security';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import { ChatHeaderProps } from '../types/globalTypes';

function ChatHeader({
  title = 'Hiring Agent',
  subtitle = 'Interact with our agents and submit your CV',
  msModel = false,
  onToggleMsModel,
}: Readonly<ChatHeaderProps>) {
  const [contentSafety, setContentSafety] = useState(false);

  const API_SETTINGS_URL = 'http://localhost:8000/api/v1/settings';

  const handleToggleContentSafety = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
    // Only allow toggling if msModel is enabled
    if (!msModel) return;
    
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-content-safety`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle content safety');
      }

      const data = await response.json();
      setContentSafety(data.enabled);
    } catch (err) {
      console.error('Error toggling content safety:', err);
      setContentSafety(!checked);
    }
  };

  const handleMsModelToggle = (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
    // Reset content safety when disabling foundry model
    if (!checked) {
      setContentSafety(false);
    }
    if (onToggleMsModel) {
      onToggleMsModel(checked);
    }
  };

  return (
    <Paper
      sx={{ 
        p: 2.5,
        bgcolor: 'rgba(255, 255, 255, 0.8)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255, 255, 255, 0.3)',
        borderRadius: 3,
        boxShadow: '0 8px 32px rgba(31, 38, 135, 0.15)',
        transition: 'all 0.3s ease',
        animation: 'fadeIn 0.5s ease-out',
      }}
    >
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 2 }}>
        <Box>
          <Typography 
            variant="h4" 
            component="h1" 
            sx={{ 
              fontWeight: 700,
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              backgroundClip: 'text',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              mb: 0.5,
            }}
          >
            {title}
          </Typography>
          <Typography 
            variant="body2" 
            sx={{
              color: '#666',
              fontWeight: 500,
            }}
          >
            {subtitle}
          </Typography>
        </Box>

        <Stack 
          direction="row" 
          spacing={3}
          sx={{ display: 'flex' }}
        >
          <FormControlLabel
            control={
              <Switch 
                checked={contentSafety} 
                onChange={handleToggleContentSafety}
                disabled={!msModel}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': {
                    color: '#667eea',
                  },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                  '& .MuiSwitch-switchBase.Mui-disabled': {
                    opacity: 0.5,
                  },
                  '& .MuiSwitch-track.Mui-disabled': {
                    backgroundColor: '#ccc',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                <SecurityIcon sx={{ fontSize: 18, color: contentSafety ? '#667eea' : msModel ? '#999' : '#ccc' }} />
                <span>Content Safety</span>
              </Box>
            }
            sx={{
              opacity: msModel ? 1 : 0.6,
              transition: 'opacity 0.3s ease',
              cursor: msModel ? 'pointer' : 'not-allowed',
              '& .MuiFormControlLabel-label': {
                fontWeight: contentSafety ? 600 : 500,
                color: contentSafety ? '#667eea' : msModel ? '#666' : '#999',
                transition: 'all 0.2s ease',
                fontSize: '0.95rem',
              },
            }}
          />
          <FormControlLabel 
            control={
              <Switch 
                checked={msModel} 
                onChange={handleMsModelToggle}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': {
                    color: '#667eea',
                  },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                <SmartToyIcon sx={{ fontSize: 18, color: msModel ? '#667eea' : '#999' }} />
                <span>Foundry Model</span>
              </Box>
            }
            sx={{
              '& .MuiFormControlLabel-label': {
                fontWeight: msModel ? 600 : 500,
                color: msModel ? '#667eea' : '#666',
                transition: 'all 0.2s ease',
                fontSize: '0.95rem',
              },
            }}
          />
        </Stack>
      </Box>
    </Paper>
  );
}

export default ChatHeader;
