/**
 * @file index.tsx
 * @description Main component for fetching and displaying data using the LobeHub chat plugin SDK.
 * @version 1.0.0
 * @date 2024-06-13
 * @copyright 2024 Translucent Computing Inc
 */

import { lobeChat } from '@lobehub/chat-plugin-sdk/client';
import { memo, useEffect, useState, useRef} from 'react';
import { fetchKubectl } from '@/services/kubectl';
import { fetchPopeye } from '@/services/popeye';

// Render component is memoized to prevent unnecessary re-renders.
const Render = memo(() => {
  const [data, setData] = useState<string>();
  const [payload, setPayload] = useState<any>();
  const [error, setError] = useState<string | null>();
  const hasFetchedData = useRef(false); // Track if data has been fetched
  const savedData = useRef<string>(); // Store fetched data

  // Fetch the plugin payload when the component mounts.
  useEffect(() => {
    const fetchPayload = async () => {
      try {
        const payload = await lobeChat.getPluginPayload();
        if (payload && (payload.name === 'executeKubectl' || payload.name === 'executePopeye')) {
          setPayload(payload);
        } else {
          console.error('Invalid payload:', payload);
        }
      } catch {
        setError('Failed to fetch payload.');
      }
    };
    fetchPayload();
  }, []);

  // Fetch data based on the payload when the payload state changes.
  useEffect(() => {
    if (payload && !hasFetchedData.current) {
      const fetchData = async () => {
        try {
          let data;
          if (payload.name === 'executeKubectl') {
            data = await fetchKubectl(payload.arguments);
          } else if (payload.name === 'executePopeye') {
            data = await fetchPopeye(payload.arguments);
          } else {
            throw new Error('Invalid payload name.');
          }
          setData(data);
          savedData.current = data; // Save fetched data
          lobeChat.setPluginMessage(data);
          hasFetchedData.current = true; // Mark as fetched
        } catch {
          setError('Failed to fetch data.');
        }
      };
      fetchData();
    } else if (hasFetchedData.current && savedData.current) {
      setData(savedData.current); // Use saved data if already fetched
    }
  }, [payload]);


  return (
    <>
      {data ? (
        // Display the fetched data.
        <pre style={{ background: '#F8F8F8', whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
          {data}
        </pre>
      ) : (
        // Display a loading message if data is not yet available.
        <div style={{ color: 'gray', fontStyle: 'italic' }}>Loading...</div>
      )}
      {/* Display an error message if an error occurs. */}
      {error && <div style={{ color: 'red' }}>{error}</div>}
    </>
  );
});

export default Render;
