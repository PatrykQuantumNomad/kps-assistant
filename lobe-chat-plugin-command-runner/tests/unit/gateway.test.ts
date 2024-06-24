import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { Request, Response } from 'express';
import fetchResult  from '../../src/api/fetch';
import gatewayHandler from '../../src/api/gateway';
import { ApiError } from '../../src/utils/errors';
import jwt from 'jsonwebtoken';

// Mock environment variables
const kubectlBaseUrl = 'http://mock-kubectl-service';
const popeyeBaseUrl = 'http://mock-popeye-service'
const costBaseUrl = 'http://mock-cost-service'
const helmBaseUrl = 'http://mock-helm-service'

process.env.BASE_URL_KUBECTL = kubectlBaseUrl;
process.env.BASE_URL_POPEYE = popeyeBaseUrl;
process.env.BASE_URL_COST = costBaseUrl;
process.env.BASE_URL_HELM = helmBaseUrl;

process.env.KUBERT_KEYCLOAK_CLIENT = "lobechat";

vi.mock("../../src/api/fetch")
vi.mock('jsonwebtoken');

describe('gatewayHandler', () => {
  let req: Partial<Request>;
  let res: Partial<Response>;
  let statusMock;
  let sendMock;
  let setHeaderMock;

  beforeEach(() => {
    statusMock = vi.fn().mockReturnThis();
    sendMock = vi.fn();
    setHeaderMock = vi.fn().mockReturnThis();

    req = {
      method: 'POST',
      url: '/api/gateway',
      body: {
        apiName: 'executeKubectl',
        arguments: JSON.stringify({ command: 'kubectl get pods' })
      },
      headers: {
        'x-lobe-chat-auth': 'mock-token',
        'x-lobe-trace': 'mock-trace'        
      },
      requestId: 'test'
    };
    res = {
      status: statusMock,
      send: sendMock,
      setHeader: setHeaderMock
    };

    vi.mocked(jwt.decode).mockImplementation((token) => {
      if (token === 'mock-token') {
        return { accessToken: 'inner-mock-token' };
      } else if (token === 'inner-mock-token') {
        return { azp: 'lobechat', exp: Math.floor(Date.now() / 1000) + 60 }; // valid token
      }
      return null;
    });
  });

  afterEach(() => {
    vi.resetAllMocks();
  });

  it('should respond with 200 and the API response', async () => {
    vi.mocked(fetchResult).mockResolvedValue('success');

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(200);
    expect(setHeaderMock).toHaveBeenCalledWith('Content-Type', 'text/html; charset=utf-8');
    expect(sendMock).toHaveBeenCalledWith('success');
  });

  it('should respond with 400 for unsupported API name', async () => {
    req.body.apiName = 'unsupportedAPI';

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(400);
    expect(sendMock).toHaveBeenCalledWith({ body: '[RequestID: test],[TraceID]: mock-trace, Unsupported API name: unsupportedAPI', errorType: 400 });
  });

  it('should respond with 400 for invalid JSON in arguments', async () => {
    req.body.arguments = 'invalid-json';

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(400);
    expect(sendMock).toHaveBeenCalledWith({ body: '[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Invalid JSON in arguments', errorType: 400 });
  });

  it('should handle ApiError and respond with the correct status and message', async () => {
    vi.mocked(fetchResult).mockRejectedValue(new ApiError(500, 'Internal Error'));

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(500);
    expect(sendMock).toHaveBeenCalledWith({ body: 'Internal Error', errorType: 500 });
  });

  it('should handle unexpected errors and respond with status 500', async () => {
    vi.mocked(fetchResult).mockRejectedValue(new Error('Unexpected Error'));

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(500);
    expect(sendMock).toHaveBeenCalledWith({ body: 'Internal Server Error', errorType: 'PluginGatewayError' });
  });

  it('should respond with 400 when apiName is missing in the request payload', async () => {
    delete req.body.apiName;
  
    await gatewayHandler(req as Request, res as Response);
  
    expect(statusMock).toHaveBeenCalledWith(400);
    expect(sendMock).toHaveBeenCalledWith({ body: '[RequestID: test],[TraceID]: mock-trace, Unsupported API name: undefined', errorType: 400 });
  });

  it('should respond with 400 when arguments are missing in the request payload', async () => {
    delete req.body.arguments;
  
    await gatewayHandler(req as Request, res as Response);
  
    expect(statusMock).toHaveBeenCalledWith(400);
    expect(sendMock).toHaveBeenCalledWith({ body: '[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Invalid JSON in arguments', errorType: 400 });
  });

  it('should respond with 400 when command is missing in parsed arguments', async () => {
    req.body.arguments = JSON.stringify({});
  
    await gatewayHandler(req as Request, res as Response);
  
    expect(statusMock).toHaveBeenCalledWith(400);
    expect(sendMock).toHaveBeenCalledWith({ body: '[RequestID: ${req.requestId}],[TraceID]: ${traceHeader}, Missing required command in arguments', errorType: 400 });
  });

  it('should handle unexpected errors and respond with status 500', async () => {
    vi.mocked(fetchResult).mockRejectedValue(new Error('Unexpected Error'));

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(500);
    expect(sendMock).toHaveBeenCalledWith({ body: 'Internal Server Error', errorType: 'PluginGatewayError' });
  });

  it('should respond with 401 if x-lobe-chat-auth header is missing', async () => {
    if (req.headers) {
      delete req.headers['x-lobe-chat-auth'];
    }

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(401);
    expect(sendMock).toHaveBeenCalledWith({
      body: 'Missing security header',
      errorType: 401
    });
  });

  it('should respond with 401 if x-lobe-chat-auth token is invalid', async () => {
    vi.mocked(jwt.decode).mockReturnValue(null);

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(401);
    expect(sendMock).toHaveBeenCalledWith({
      body: 'Invalid JWT token',
      errorType: 401
    });
  });

  it('should respond with 401 if accessToken is missing in the JWT token', async () => {
    vi.mocked(jwt.decode).mockImplementation((token) => {
      if (token === 'mock-token') {
        return {}; // No accessToken
      }
      return null;
    });

    await gatewayHandler(req as Request, res as Response);

    expect(statusMock).toHaveBeenCalledWith(401);
    expect(sendMock).toHaveBeenCalledWith({
      body: 'Missing accessToken in JWT token',
      errorType: 401
    });
  });

  it('should respond with 500 for invalid API URL', async () => {
    process.env.BASE_URL_KUBECTL = '';
  
    await gatewayHandler(req as Request, res as Response);
  
    expect(statusMock).toHaveBeenCalledWith(500);
    expect(sendMock).toHaveBeenCalledWith({
      body: 'Internal Server Error',
      errorType: 'PluginGatewayError',
    });
  });
});
