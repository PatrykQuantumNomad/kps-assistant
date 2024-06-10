import { RequestData } from '@/type';

export const fetchPopeye = async (params: RequestData) => {
  const res = await fetch('/api/popeye', {
    body: JSON.stringify(params),
    method: 'POST',
  });

  return res.text();
};
