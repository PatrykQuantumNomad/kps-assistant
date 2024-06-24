import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import fetchResult from '../../src/api/fetch';
import { ApiError } from '../../src/utils/errors';

describe('fetchResult', () => {
  const validApiURL = 'http://mock-service';
  const validCommand = { command: 'kubectl get pods' };

  beforeEach(() => {
    global.fetch = vi.fn();
  });

  afterEach(() => {
    vi.resetAllMocks();
  });

  it('should throw an error if apiURL is invalid', async () => {
    await expect(fetchResult('', validCommand)).rejects.toThrow(ApiError);
    await expect(fetchResult('', validCommand)).rejects.toThrow('Invalid API URL: ');
  });

  it('should throw an error if the request fails', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 500,
    });

    await expect(fetchResult(validApiURL, validCommand)).rejects.toThrow(ApiError);
    await expect(fetchResult(validApiURL, validCommand)).rejects.toThrow('Kubectl request failed with status 500');
  });

  it('should throw an error if the response format is invalid', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({}), // Invalid response format
    });

    await expect(fetchResult(validApiURL, validCommand)).rejects.toThrow(ApiError);
    await expect(fetchResult(validApiURL, validCommand)).rejects.toThrow('Invalid response format: "result" property is missing');
  });

  it('should return the result from the response', async () => {
    const mockResponse = { result: 'success' };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockResponse,
    });

    const result = await fetchResult(validApiURL, validCommand);

    expect(result).toBe('success');
  });
});
