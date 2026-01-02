import { useState } from 'react';
import { Typography, Button, Modal, Spin, Alert } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { useConnections } from '../hooks/useConnections';
import { ConnectionForm } from '../components/connections/ConnectionForm';
import { ConnectionList } from '../components/connections/ConnectionList';

const { Title } = Typography;

export const Connections: React.FC = () => {
  const [modalVisible, setModalVisible] = useState(false);
  const {
    connections,
    loading,
    error,
    addConnection,
    deleteConnection,
    testConnection,
  } = useConnections();

  const handleAddConnection = async (values: any) => {
    const success = await addConnection(values);
    if (success) {
      setModalVisible(false);
    }
    return success;
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>Database Connections</Title>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setModalVisible(true)}
        >
          Add Connection
        </Button>
      </div>

      {error && (
        <Alert
          message="Error"
          description={error}
          type="error"
          closable
          style={{ marginBottom: 16 }}
        />
      )}

      {loading && connections.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '50px 0' }}>
          <Spin size="large" />
          <p style={{ marginTop: 16 }}>Loading connections...</p>
        </div>
      ) : (
        <ConnectionList
          connections={connections}
          onDelete={deleteConnection}
          onTest={testConnection}
        />
      )}

      <Modal
        title="Add Database Connection"
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={600}
      >
        <ConnectionForm
          onSubmit={handleAddConnection}
          onCancel={() => setModalVisible(false)}
          loading={loading}
        />
      </Modal>
    </div>
  );
};
