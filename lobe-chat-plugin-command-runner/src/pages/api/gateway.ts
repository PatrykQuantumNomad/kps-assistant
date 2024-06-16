/**
 * @file gateway.ts
 * @description API gateway handler for executing kubectl and popeye commands based on the request payload.
 * @version 1.0.0
 * @date 2024-06-15
 * @copyright 2024 Translucent Computing Inc
 *
 * This file provides a handler for the API gateway that routes requests to the appropriate internal API based on the
 * provided apiName. It supports development mode handling and robust error handling, including custom error responses.
 */

// Custom error class for handling API errors
class ApiError extends Error {
  status: number;
  success: boolean;

  constructor(status: number, message: string, success: boolean = false) {
    super(message);
    this.status = status;
    this.success = success;
  }
}

export const config = {
  runtime: 'edge',
};

export default async (req: Request) => {
  // if (process.env.NODE_ENV === 'development') {
  //   const { createGatewayOnEdgeRuntime } = await import('@lobehub/chat-plugins-gateway');
  //   return createGatewayOnEdgeRuntime()(req);
  // }

  try {
    // Parse the request payload
    const { apiName, arguments: args, manifest } = await req.json();
    const { command } = JSON.parse(args);

    // Determine the API endpoint based on apiName from the manifest
    const apiConfig = manifest.api.find((api: { name: string }) => api.name === apiName);
    if (!apiConfig) {
      return new Response('Invalid apiName', { status: 400 });
    }

    const apiUrl = apiConfig.url; // Use the full URL directly from the manifest

    // Make the API request
    const apiResponse = await fetch(apiUrl, {
      body: JSON.stringify({ command }),
      headers: { 'Content-Type': 'application/json' },
      method: 'POST',
    });

    // Check if the API response is ok (status in the range 200-299)
    if (!apiResponse.ok) {
      const errorMessage = await apiResponse.text();
      throw new ApiError(apiResponse.status, errorMessage);
    }

    // Handle different response types based on the Content-Type header
    const contentType = apiResponse.headers.get('Content-Type');
    let responseBody;

    if (contentType?.includes('application/json')) {
      responseBody = await apiResponse.json();
    } else if (contentType?.includes('text')) {
      responseBody = await apiResponse.text();
    } else {
      responseBody = await apiResponse.arrayBuffer();
    }

    // Return the API response with appropriate Content-Type header
    return new Response(responseBody, {
      headers: { 'Content-Type': contentType?? 'application/octet-stream' },
      status: apiResponse.status
    });


  } catch (error) {
    if (error instanceof ApiError) {
      return new Response(JSON.stringify({ message: error.message, success: error.success }), {
        headers: { 'Content-Type': 'application/json' },
        status: error.status
      });
    }
    return new Response('Internal Server Error', { status: 500 });
  }
};
