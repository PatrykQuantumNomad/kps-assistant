import { lobeChat } from '@lobehub/chat-plugin-sdk/client';
import { memo, useEffect, useState} from 'react';
import { fetchKubectl } from '@/services/kubectl';
import { fetchPopeye } from '@/services/popeye';

const Render = memo(() => {
  const [data, setData] = useState<string>();
  const [payload, setPayload] = useState<any>();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchPayload = async () => {
      try {
        const payload = await lobeChat.getPluginPayload();
        if (payload && (payload.name === 'executeKubectl' || payload.name === 'executePopeye')) {
          setPayload(payload);
        } else {
          console.error('Invalid payload:', payload);
        }
      } catch (err) {
        setError('Failed to fetch payload.');
      }
    };
    fetchPayload();
  }, []);

  useEffect(() => {
    if (payload) {
      const fetchData = async () => {
        try {
          console.log(payload)
          let data;
          if (payload.name === 'executeKubectl') {
            data = await fetchKubectl(payload.arguments);
          } else if (payload.name === 'executePopeye') {
            data = await fetchPopeye(payload.arguments);
          } else {
            throw new Error('Invalid payload name.');
          }
          setData(data);
          lobeChat.setPluginMessage(data);
        } catch (err) {
          setError('Failed to fetch data.');
        }
      };
      fetchData();
    }
  }, [payload]);


  return (
    <>
      {data ? (
        <pre style={{ background: '#F8F8F8', whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
          {data}
        </pre>
      ) : (
        <div style={{ color: 'gray', fontStyle: 'italic' }}>Loading...</div>
      )}
      {error && <div style={{ color: 'red' }}>{error}</div>}
    </>
  );
});

export default Render;
