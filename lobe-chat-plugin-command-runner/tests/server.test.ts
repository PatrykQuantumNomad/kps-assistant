import request from 'supertest';
import nock from 'nock';
import fetch from 'node-fetch';
import app from '../src/server';

process.env.BASE_URL_KUBECTL = 'http://localhost:3001/kubectl';

// Explicitly declare the type of global.fetch
(global as any).fetch = fetch;

describe('Server API Endpoints', () => {
  beforeAll(() => {
    // Mock the external API request
    nock('http://localhost:3001')
      .post('/kubectl', { command: 'kubectl get pods' })
      .reply(200, { result: 'success' });
  });

  afterAll(() => {
    nock.cleanAll();
    nock.restore();
  });

  it('should respond to POST /api/gateway with 200 status', async () => {
    const res = await request(app)
      .post('/api/gateway')
      .send({
        apiName: 'executeKubectl', // Updated to use a string directly for validation
        arguments: JSON.stringify({ command: 'kubectl get pods' })
      })
      .set('Content-Type', 'application/json');
    expect(res.status).toBe(200);    
  });

  it('should respond with 405 for non-POST requests', async () => {
    const res = await request(app).get('/api/gateway');

    expect(res.status).toBe(405);
    expect(res.body).toEqual({
      body: "[gateway] only allow POST method",
      errorType: "PluginGatewayError",
    });
  });

  it('should respond with 400 for unsupported API name', async () => {
    const res = await request(app)
      .post('/api/gateway')
      .send({
        apiName: 'unsupportedAPI',
        arguments: JSON.stringify({ command: 'some command' })
      })
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(400);
    expect(res.body).toEqual({
      "body": "Unsupported API name: unsupportedAPI",
      "errorType": 400,
    });
  });

  it('should respond with 400 for invalid arguments', async () => {
    const res = await request(app)
      .post('/api/gateway')
      .send({
        apiName: 'executeKubectl',
        arguments: 'invalid-json'
      })
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(400);
    expect(res.body).toEqual({
      "body": "Invalid JSON in arguments",
      "errorType": 400,
    });
  });

  it('should respond with 400 for missing fields', async () => {
    const res = await request(app)
      .post('/api/gateway')
      .send({
        arguments: JSON.stringify({ command: 'kubectl get pods' }) // Missing apiName
      })
      .set('Content-Type', 'application/json');

    expect(res.status).toBe(400);
    expect(res.body).toEqual({
      errors: [
        {
          location: 'body',
          msg: 'API name must be a string',
          path: 'apiName',
          type: 'field',
          value: undefined
        }
      ]
    });
  });
});
