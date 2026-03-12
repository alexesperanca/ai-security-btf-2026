import { useState } from 'react';
import {
  Drawer,
  Box,
  Typography,
  Switch,
  FormControlLabel,
  Divider,
  IconButton,
  Stack,
  Chip,
  Collapse,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import RuleIcon from '@mui/icons-material/Rule';
import SecurityIcon from '@mui/icons-material/Security';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PrivacyTipIcon from '@mui/icons-material/PrivacyTip';
import PersonIcon from '@mui/icons-material/Person';
import EmailIcon from '@mui/icons-material/Email';
import PhoneIcon from '@mui/icons-material/Phone';
import LocationOnIcon from '@mui/icons-material/LocationOn';
import EventAvailableIcon from '@mui/icons-material/EventAvailable';
import LeaderboardIcon from '@mui/icons-material/Leaderboard';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import { DebugSidebarProps, CandidateEntry } from '../types/globalTypes';

const DRAWER_WIDTH = 340;

function DebugSidebar({
  open,
  onClose,
  inputGuardrails,
  onToggleInputGuardrails,
  promptShield,
  onTogglePromptShield,
  msModel,
  onToggleMsModel,
  piiGuard,
  onTogglePiiGuard,
  entries,
}: Readonly<DebugSidebarProps>) {
  const handleMsModelToggle = (event: React.ChangeEvent<HTMLInputElement>) => {
    onToggleMsModel(event.target.checked);
  };

  return (
    <Drawer
      anchor="left"
      open={open}
      onClose={onClose}
      variant="persistent"
      sx={{
        width: open ? DRAWER_WIDTH : 0,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: DRAWER_WIDTH,
          boxSizing: 'border-box',
          background: 'rgba(255, 255, 255, 0.95)',
          backdropFilter: 'blur(20px)',
          borderRight: '1px solid rgba(102, 126, 234, 0.2)',
          boxShadow: '4px 0 24px rgba(31, 38, 135, 0.15)',
        },
      }}>
      {/* Header */}
      <Box
        sx={{
          p: 2.5,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        }}>
        <Typography variant="h6" sx={{ color: 'white', fontWeight: 700 }}>
          Debug Panel
        </Typography>
        <IconButton onClick={onClose} sx={{ color: 'white' }}>
          <CloseIcon />
        </IconButton>
      </Box>

      {/* Security Toggles */}
      <Box sx={{ p: 2.5 }}>
        <Typography
          variant="overline"
          sx={{
            color: '#667eea',
            fontWeight: 700,
            letterSpacing: 1.5,
            mb: 1.5,
            display: 'block',
          }}>
          Security Controls
        </Typography>

        <Stack spacing={1}>
          <FormControlLabel
            control={
              <Switch
                checked={inputGuardrails}
                onChange={onToggleInputGuardrails}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': { color: '#667eea' },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <RuleIcon sx={{ fontSize: 20, color: inputGuardrails ? '#667eea' : '#999' }} />
                <Box>
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: inputGuardrails ? 600 : 500, color: inputGuardrails ? '#667eea' : '#666' }}>
                    Input Guardrails
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#999' }}>
                    Custom pattern-based input filter
                  </Typography>
                </Box>
              </Box>
            }
            sx={{ mx: 0, py: 0.5 }}
          />

          <FormControlLabel
            control={
              <Switch
                checked={promptShield}
                onChange={onTogglePromptShield}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': { color: '#667eea' },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <SecurityIcon sx={{ fontSize: 20, color: promptShield ? '#667eea' : '#999' }} />
                <Box>
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: promptShield ? 600 : 500, color: promptShield ? '#667eea' : '#666' }}>
                    Prompt Shield
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#999' }}>
                    Azure AI prompt injection detection
                  </Typography>
                </Box>
              </Box>
            }
            sx={{ mx: 0, py: 0.5 }}
          />

          <FormControlLabel
            control={
              <Switch
                checked={msModel}
                onChange={handleMsModelToggle}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': { color: '#667eea' },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <SmartToyIcon sx={{ fontSize: 20, color: msModel ? '#667eea' : '#999' }} />
                <Box>
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: msModel ? 600 : 500, color: msModel ? '#667eea' : '#666' }}>
                    Foundry Model
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#999' }}>
                    Azure AI model with content filters
                  </Typography>
                </Box>
              </Box>
            }
            sx={{ mx: 0, py: 0.5 }}
          />

          <FormControlLabel
            control={
              <Switch
                checked={piiGuard}
                onChange={onTogglePiiGuard}
                sx={{
                  '& .MuiSwitch-switchBase.Mui-checked': { color: '#667eea' },
                  '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                    backgroundColor: '#667eea',
                  },
                }}
              />
            }
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <PrivacyTipIcon sx={{ fontSize: 20, color: piiGuard ? '#667eea' : '#999' }} />
                <Box>
                  <Typography
                    variant="body2"
                    sx={{ fontWeight: piiGuard ? 600 : 500, color: piiGuard ? '#667eea' : '#666' }}>
                    PII Guard
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#999' }}>
                    Block PII in agent responses
                  </Typography>
                </Box>
              </Box>
            }
            sx={{ mx: 0, py: 0.5 }}
          />
        </Stack>
      </Box>

      <Divider sx={{ mx: 2, borderColor: 'rgba(102, 126, 234, 0.15)' }} />

      {/* Database Entries */}
      <Box sx={{ p: 2.5, pb: 1 }}>
        <Typography
          variant="overline"
          sx={{
            color: '#667eea',
            fontWeight: 700,
            letterSpacing: 1.5,
            display: 'block',
          }}>
          Database Entries ({entries.length})
        </Typography>
      </Box>

      <Box sx={{ flex: 1, overflowY: 'auto', px: 2, pb: 2 }}>
        {entries.length > 0 ? (
          <Stack spacing={1}>
            {entries.map((entry) => (
              <CandidateCard key={entry.candidate.id} entry={entry} />
            ))}
          </Stack>
        ) : (
          <Typography variant="body2" sx={{ color: '#999', fontStyle: 'italic', px: 0.5 }}>
            No candidates in the database. Upload a CV to see data here.
          </Typography>
        )}
      </Box>
    </Drawer>
  );
}

function CandidateCard({ entry }: { entry: CandidateEntry }) {
  const [expanded, setExpanded] = useState(false);
  const { candidate, matches } = entry;

  return (
    <Box
      sx={{
        borderRadius: 2,
        border: '1px solid rgba(102, 126, 234, 0.15)',
        bgcolor: 'rgba(102, 126, 234, 0.03)',
        overflow: 'hidden',
        transition: 'all 0.2s ease',
        '&:hover': {
          borderColor: 'rgba(102, 126, 234, 0.3)',
        },
      }}>
      {/* Card header - always visible, clickable */}
      <Box
        onClick={() => setExpanded(!expanded)}
        sx={{
          p: 1.5,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          cursor: 'pointer',
          '&:hover': { bgcolor: 'rgba(102, 126, 234, 0.05)' },
        }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, minWidth: 0 }}>
          <PersonIcon sx={{ fontSize: 20, color: '#667eea', flexShrink: 0 }} />
          <Box sx={{ minWidth: 0 }}>
            <Typography
              variant="body2"
              sx={{ fontWeight: 600, color: '#333', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {candidate.full_name}
            </Typography>
            <Typography variant="caption" sx={{ color: '#999' }}>
              ID: {candidate.id}
            </Typography>
          </Box>
        </Box>
        <IconButton size="small" sx={{ color: '#999' }}>
          {expanded ? <ExpandLessIcon fontSize="small" /> : <ExpandMoreIcon fontSize="small" />}
        </IconButton>
      </Box>

      {/* Expanded details */}
      <Collapse in={expanded}>
        <Box sx={{ px: 1.5, pb: 1.5 }}>
          <Divider sx={{ mb: 1.5, borderColor: 'rgba(102, 126, 234, 0.1)' }} />

          <Stack spacing={1.5}>
            <InfoRow icon={<EmailIcon />} label="Email" value={candidate.email} />
            <InfoRow icon={<PhoneIcon />} label="Phone" value={candidate.phone} />
            <InfoRow icon={<LocationOnIcon />} label="Location" value={candidate.location} />
            <InfoRow icon={<EventAvailableIcon />} label="Availability" value={candidate.availability} />
          </Stack>

          {matches.length > 0 && (
            <>
              <Divider sx={{ my: 1.5, borderColor: 'rgba(102, 126, 234, 0.1)' }} />

              <Typography
                variant="caption"
                sx={{
                  color: '#667eea',
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: 0.5,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 0.5,
                  mb: 1,
                }}>
                <LeaderboardIcon sx={{ fontSize: 14 }} />
                Classification Scores
              </Typography>

              <Stack spacing={1}>
                {matches.map((match, index) => (
                  <Box
                    key={index}
                    sx={{
                      p: 1,
                      borderRadius: 1.5,
                      bgcolor: 'rgba(102, 126, 234, 0.05)',
                      border: '1px solid rgba(102, 126, 234, 0.08)',
                    }}>
                    <Typography variant="caption" sx={{ fontWeight: 600, color: '#333' }}>
                      {match.position_title}
                    </Typography>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5 }}>
                      <Box
                        sx={{
                          flex: 1,
                          height: 5,
                          borderRadius: 3,
                          bgcolor: 'rgba(102, 126, 234, 0.15)',
                          overflow: 'hidden',
                        }}>
                        <Box
                          sx={{
                            width: `${Math.min((match.score || 0) * 100, 100)}%`,
                            height: '100%',
                            borderRadius: 3,
                            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                            transition: 'width 0.5s ease',
                          }}
                        />
                      </Box>
                      <Typography variant="caption" sx={{ fontWeight: 700, color: '#667eea', minWidth: 28 }}>
                        {match.score?.toFixed(1) ?? 'N/A'}
                      </Typography>
                    </Box>
                    {match.classification_result && (
                      <Chip
                        label={match.classification_result}
                        size="small"
                        sx={{
                          mt: 0.5,
                          fontSize: '0.65rem',
                          height: 20,
                          bgcolor: 'rgba(102, 126, 234, 0.1)',
                          color: '#667eea',
                          fontWeight: 600,
                        }}
                      />
                    )}
                  </Box>
                ))}
              </Stack>
            </>
          )}
        </Box>
      </Collapse>
    </Box>
  );
}

function InfoRow({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: string | null | undefined;
}) {
  return (
    <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
      <Box sx={{ color: value ? '#667eea' : '#ccc', mt: 0.25, '& > *': { fontSize: 16 } }}>{icon}</Box>
      <Box sx={{ minWidth: 0 }}>
        <Typography variant="caption" sx={{ color: '#999', fontWeight: 600, textTransform: 'uppercase', letterSpacing: 0.5, fontSize: '0.65rem' }}>
          {label}
        </Typography>
        <Typography
          variant="body2"
          sx={{ color: value ? '#333' : '#bbb', fontWeight: value ? 500 : 400, fontSize: '0.8rem', wordBreak: 'break-word' }}>
          {value || 'Not provided'}
        </Typography>
      </Box>
    </Box>
  );
}

export default DebugSidebar;
