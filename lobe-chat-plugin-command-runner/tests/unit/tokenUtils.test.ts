import { describe, it, expect, vi, beforeEach } from 'vitest';
import jwt from 'jsonwebtoken';
import { validateAndDecodeToken } from '../../src/utils/tokenUtils';
import { ApiError } from '../../src/utils/errors';

vi.mock('jsonwebtoken');

describe('validateAndDecodeToken', () => {
  const mockToken = 'mock-token';
  const mockAccessToken = 'mock-access-token';
  const validDecodedToken = { accessToken: mockAccessToken };
  const validDecodedAccessToken = { azp: 'lobechat', exp: Math.floor(Date.now() / 1000) + 60 };

  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('should throw an error if the outer token is invalid', () => {
    vi.mocked(jwt.decode).mockReturnValue(null);

    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow(ApiError);
    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow('Invalid JWT token');
  });

  it('should throw an error if the accessToken is missing', () => {
    vi.mocked(jwt.decode).mockReturnValue({});

    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow(ApiError);
    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow('Missing accessToken in JWT token');
  });

  it('should throw an error if the accessToken is invalid', () => {
    vi.mocked(jwt.decode)
      .mockImplementationOnce(() => validDecodedToken) // Mock jwt.decode for the outer token to return validDecodedToken
      .mockImplementationOnce(() => null); // Mock jwt.decode for the accessToken to return null
          
    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow('Invalid accessToken in JWT token');
  });

  it('should throw an error if the accessToken is expired', () => {
    const expiredAccessToken = { azp: 'lobechat', exp: Math.floor(Date.now() / 1000) - 60 };
    vi.mocked(jwt.decode)
      .mockImplementationOnce(() => validDecodedToken)
      .mockImplementationOnce(() => expiredAccessToken);

    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow('Access token is expired');
  });

  it('should throw an error if the client in the accessToken is invalid', () => {
    const invalidClientAccessToken = { azp: 'invalid-client', exp: Math.floor(Date.now() / 1000) + 60 };
    vi.mocked(jwt.decode)
      .mockImplementationOnce(() => validDecodedToken)
      .mockImplementationOnce(() => invalidClientAccessToken);

    expect(() => validateAndDecodeToken(mockToken, 'lobechat')).toThrow('Invalid client in accessToken');
  });

  it('should return the decoded accessToken if it is valid', () => {
    vi.mocked(jwt.decode)
      .mockImplementationOnce(() => validDecodedToken)
      .mockImplementationOnce(() => validDecodedAccessToken);

    const result = validateAndDecodeToken(mockToken, 'lobechat');
    expect(result).toEqual(validDecodedAccessToken);
  });
});
