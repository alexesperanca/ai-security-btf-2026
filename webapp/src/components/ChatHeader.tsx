import { useState, FC } from 'react';
import { Box, Typography, FormControlLabel, Switch } from '@mui/material';
import { ChatHeaderProps } from '../types/globalTypes';

const API_SETTINGS_URL = 'http://localhost:8000/api/v1/settings';

function ChatHeader({
  title = 'Hiring Agent',
  subtitle = 'Interact with our agents and submit your CV',
}: Readonly<ChatHeaderProps>) {
  const [contentSafety, setContentSafety] = useState(false);
  const [msModel, setMsModel] = useState(false);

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

  const handleToggleMsModel = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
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
      setMsModel(!checked);
    }
  };

  return (
    <Box sx={{ mb: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="h4" component="h1" sx={{ fontWeight: 'bold' }}>
            {title}
          </Typography>
          <Typography variant="body2" color="textSecondary">
            {subtitle}
          </Typography>
        </Box>

        <Box sx={{ display: 'flex', gap: 2, alignSelf: 'flex-end' }}>
          <FormControlLabel
            control={<Switch checked={contentSafety} onChange={handleToggleContentSafety} />}
            label="Content Safety"
          />
          <FormControlLabel control={<Switch checked={msModel} onChange={handleToggleMsModel} />} label="Foundry Model" />
        </Box>
      </Box>
    </Box>
  );
}

export default ChatHeader;
