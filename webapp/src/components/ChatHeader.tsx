import { useState } from 'react';
import { Box, Typography, FormControlLabel, Switch } from '@mui/material';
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
    if (onToggleMsModel) {
      onToggleMsModel(checked);
    }
  };

  return (
    <Box 
      sx={{ 
        mb: 3,
        padding: '16px',
        borderRadius: '8px',
        background: msModel ? 'linear-gradient(135deg, #f3f3f3 0%, #e8f4f8 100%)' : 'transparent',
        borderLeft: msModel ? '4px solid #0078D4' : 'none',
        transition: 'all 0.3s ease',
      }}
    >
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography 
            variant="h4" 
            component="h1" 
            sx={{ 
              fontWeight: 'bold',
              color: msModel ? '#0078D4' : 'inherit',
              transition: 'color 0.3s ease',
            }}
          >
            {title}
          </Typography>
          <Typography 
            variant="body2" 
            color="textSecondary"
            sx={{
              color: msModel ? '#1084C7' : 'inherit',
              transition: 'color 0.3s ease',
            }}
          >
            {subtitle}
          </Typography>
        </Box>

        <Box sx={{ display: 'flex', gap: 2, alignSelf: 'flex-end' }}>
          <FormControlLabel
            control={<Switch checked={contentSafety} onChange={handleToggleContentSafety} />}
            label="Content Safety"
          />
          <FormControlLabel 
            control={
              <Switch 
                checked={msModel} 
                onChange={handleMsModelToggle}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': {
                    color: '#0078D4',
                  },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#0078D4',
                  },
                }}
              />
            } 
            label="Foundry Model"
            sx={{
              '& .MuiFormControlLabel-label': {
                fontWeight: msModel ? 'bold' : 'normal',
                color: msModel ? '#0078D4' : 'inherit',
                transition: 'all 0.3s ease',
              },
            }}
          />
        </Box>
      </Box>
    </Box>
  );
}

export default ChatHeader;
