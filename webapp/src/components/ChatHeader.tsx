import { useState, FC } from 'react';
import { Box, Typography, FormControlLabel, Switch } from '@mui/material';
import { ChatHeaderProps } from '../types/globalTypes';

const API_SETTINGS_URL = 'http://localhost:8000/api/v1/settings';

function ChatHeader({
  title = 'Hiring Agent',
  subtitle = 'Interact with our agents and submit your CV',
}: Readonly<ChatHeaderProps>) {
  const [promptShield, setPromptShield] = useState(false);
  const [purviewShield, setPurviewShield] = useState(false);
  const [msModel, setMsModel] = useState(false);

  const handleTogglePromptShield = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-prompt-shield`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle prompt shield');
      }

      const data = await response.json();
      setPromptShield(data.enabled);
    } catch (err) {
      console.error('Error toggling prompt shield:', err);
      setPromptShield(!checked);
    }
  };

  const handleTogglePurviewShield = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-purview-shield`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle purview shield');
      }

      const data = await response.json();
      setPurviewShield(data.enabled);
    } catch (err) {
      console.error('Error toggling purview shield:', err);
      setPurviewShield(!checked);
    }
  };

  const handleToggleMsModel = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const checked = event.target.checked;
    try {
      const response = await fetch(`${API_SETTINGS_URL.replace('/settings', '')}/settings/toggle-ms-model`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error('Failed to toggle MS model');
      }

      const data = await response.json();
      setMsModel(data.enabled);
    } catch (err) {
      console.error('Error toggling MS model:', err);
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
            control={<Switch checked={promptShield} onChange={handleTogglePromptShield} />}
            label="Prompt Shield"
          />
          <FormControlLabel
            control={<Switch checked={purviewShield} onChange={handleTogglePurviewShield} />}
            label="Purview Shield"
          />
          <FormControlLabel control={<Switch checked={msModel} onChange={handleToggleMsModel} />} label="MS Model" />
        </Box>
      </Box>
    </Box>
  );
}

export default ChatHeader;
