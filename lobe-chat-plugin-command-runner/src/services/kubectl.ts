import { RequestData } from '@/type';

export const fetchKubectl = async (params: RequestData) => {
  const res = await fetch('/api/kubectl', {
    body: JSON.stringify(params),
    method: 'POST',
  });

  return res.text();
};
