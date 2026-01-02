import { Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DatabaseOutlined,
  CodeOutlined,
  HistoryOutlined,
  HomeOutlined,
} from '@ant-design/icons';

export const Sidebar: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: 'Dashboard',
    },
    {
      key: '/connections',
      icon: <DatabaseOutlined />,
      label: 'Connections',
    },
    {
      key: '/query',
      icon: <CodeOutlined />,
      label: 'Query Editor',
    },
    {
      key: '/history',
      icon: <HistoryOutlined />,
      label: 'Query History',
    },
  ];

  return (
    <Menu
      theme="dark"
      mode="inline"
      selectedKeys={[location.pathname]}
      items={menuItems}
      onClick={({ key }) => navigate(key)}
      style={{ height: '100%', borderRight: 0 }}
    />
  );
};
