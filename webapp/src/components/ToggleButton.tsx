import { FC } from 'react';
import { FormControlLabel, Switch, SwitchProps } from '@mui/material';

interface ToggleButtonProps extends Omit<SwitchProps, 'onChange'> {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}

/**
 * Modular toggle switch button component
 */
const ToggleButton: FC<ToggleButtonProps> = ({ label, checked, onChange, ...props }) => {
  return (
    <FormControlLabel
      control={
        <Switch
          checked={checked}
          onChange={(e) => onChange(e.target.checked)}
          {...props}
        />
      }
      label={label}
    />
  );
};

export default ToggleButton;
