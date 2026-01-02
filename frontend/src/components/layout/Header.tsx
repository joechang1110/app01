import { Layout, Typography, Space } from 'antd';
import { DatabaseOutlined } from '@ant-design/icons';

const { Header: AntHeader } = Layout;
const { Title } = Typography;

export const Header: React.FC = () => {
  return (
    <AntHeader
      style={{
        display: 'flex',
        alignItems: 'center',
        padding: '0 24px',
        background: '#001529',
        position: 'sticky',
        top: 0,
        zIndex: 1,
        width: '100%',
      }}
    >
      <Space align="center" size="middle">
        <DatabaseOutlined style={{ fontSize: '24px', color: '#1890ff' }} />
        <Title
          level={3}
          style={{
            color: 'white',
            margin: 0,
            fontWeight: 600,
          }}
        >
          Database Query Tool
        </Title>
      </Space>
    </AntHeader>
  );
};
