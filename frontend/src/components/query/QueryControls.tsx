import { Space, Button, Switch, Typography } from 'antd';
import {
  PlayCircleOutlined,
  ClearOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';

const { Text } = Typography;

interface QueryControlsProps {
  onExecute: () => void;
  onClear: () => void;
  onValidate?: () => void;
  loading?: boolean;
  disabled?: boolean;
  addLimit?: boolean;
  onAddLimitChange?: (checked: boolean) => void;
}

export const QueryControls: React.FC<QueryControlsProps> = ({
  onExecute,
  onClear,
  onValidate,
  loading = false,
  disabled = false,
  addLimit = true,
  onAddLimitChange,
}) => {
  return (
    <Space wrap style={{ marginBottom: 16 }}>
      <Button
        type="primary"
        icon={<PlayCircleOutlined />}
        onClick={onExecute}
        loading={loading}
        disabled={disabled}
        size="large"
      >
        Execute Query
      </Button>

      {onValidate && (
        <Button
          icon={<CheckCircleOutlined />}
          onClick={onValidate}
          disabled={disabled}
        >
          Validate
        </Button>
      )}

      <Button icon={<ClearOutlined />} onClick={onClear} disabled={disabled}>
        Clear
      </Button>

      {onAddLimitChange && (
        <Space>
          <Text>Auto-add LIMIT:</Text>
          <Switch
            checked={addLimit}
            onChange={onAddLimitChange}
            checkedChildren="ON"
            unCheckedChildren="OFF"
          />
        </Space>
      )}
    </Space>
  );
};
