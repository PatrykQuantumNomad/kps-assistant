import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import request from "supertest"
import jwt from "jsonwebtoken"
import app from "../../src/server"
import createFetchMock from "vitest-fetch-mock"

// Mock environment variables
const kubectlBaseUrl = "http://mock-kubectl-service"
const popeyeBaseUrl = "http://mock-popeye-service"
const costBaseUrl = "http://mock-cost-service"
const helmBaseUrl = "http://mock-helm-service"
const keycloakIssuerUrl = "http://keycloak.mock"

// Mock the configuration module
vi.mock("../../src/config", () => ({
    KEYCLOAK_CLIENT_ID: "lobechat",
    KEYCLOAK_ISSUER_URL: "http://keycloak.mock",
    KEYCLOAK_PREFIX_ROLE: "kubert-assistant-",
    BASE_URL_KUBECTL: "http://mock-kubectl-service",
    BASE_URL_POPEYE: "http://mock-popeye-service",
    BASE_URL_COST: "http://mock-cost-service",
    BASE_URL_HELM: "http://mock-helm-service",
    SSO_ENABLED: true,
    getApiUrl: (apiName) => {
        switch (apiName) {
            case "executeKubectl":
                return "http://mock-kubectl-service"
            case "executePopeye":
                return "http://mock-popeye-service"
            case "executeCost":
                return "http://mock-cost-service"
            case "executeHelm":
                return "http://mock-helm-service"
            default:
                throw new Error(`Invalid API name: ${apiName}`)
        }
    },
}))

// Mocking jwks-rsa with a module factory
vi.mock("jwks-rsa", () => {
    const mockJwksClient = {
        getSigningKey: vi.fn(),
    }
    return {
        __esModule: true,
        default: () => mockJwksClient,
    }
})

// Importing after mocking
import jwksClient from "jwks-rsa"

vi.mock("jsonwebtoken")

const fetchMocker = createFetchMock(vi)

describe("Server API Endpoints", () => {
    beforeEach(() => {
        // Reset the mock implementation
        jwksClient().getSigningKey.mockReset()

        // Mock the getSigningKey method to return a valid key
        jwksClient().getSigningKey.mockImplementation((kid, callback) => {
            callback(null, {
                getPublicKey: () => "mock-public-key",
            })
        })

        // Mock JWT verification
        vi.mocked(jwt.verify).mockImplementation(
            (token, key, options, callback) => {
                if (token === "inner-mock-token") {
                    callback(null, {
                        azp: "lobechat",
                        resource_access: {
                            lobechat: {
                                roles: ["kubert-assistant-view"],
                            },
                        },
                    })
                } else {
                    callback(new Error("Invalid token"))
                }
            }
        )

        fetchMocker.enableMocks()
        // Mock the fetch requests
        fetchMocker.mockIf(/^http:\/\/mock-/, (req) => {
            const url = req.url.replace(/\/$/, "") // Remove trailing slash
            if (url === kubectlBaseUrl) {
                return {
                    body: JSON.stringify({ result: "kubectl success" }),
                    status: 200,
                }
            } else if (url === popeyeBaseUrl) {
                return {
                    body: JSON.stringify({ result: "popeye success" }),
                    status: 200,
                }
            } else if (url === costBaseUrl) {
                return {
                    body: JSON.stringify({ result: "cost success" }),
                    status: 200,
                }
            } else if (url === helmBaseUrl) {
                return {
                    body: JSON.stringify({ result: "helm success" }),
                    status: 200,
                }
            }
            return {
                status: 404,
                body: "Not Found",
            }
        })

        // Mock JWT decoding
        vi.mocked(jwt.decode).mockImplementation((token) => {
            if (token === "mock-token") {
                return { accessToken: "inner-mock-token" }
            } else if (token === "inner-mock-token") {
                return {
                    azp: "lobechat",
                    resource_access: {
                        lobechat: {
                            roles: ["kubert-assistant-view"],
                        },
                    },
                } // valid token
            }
            return null
        })
    })

    afterEach(() => {
        fetchMocker.disableMocks()
        vi.resetAllMocks()
    })

    it("should respond to POST /api/gateway with 200 status", async () => {
        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "executeKubectl", // Updated to use a string directly for validation
                arguments: JSON.stringify({ command: "kubectl get pods" }),
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")
        expect(res.status).toBe(200)
    })

    it("should respond with 401 if x-lobe-chat-auth header is missing", async () => {
        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "executeKubectl",
                arguments: JSON.stringify({ command: "kubectl get pods" }),
            })
            .set("Content-Type", "application/json")

        expect(res.status).toBe(401)
        expect(res.body).toEqual({
            body: "Missing security header",
            errorType: 401,
        })
    })

    it("should respond with 401 if x-lobe-chat-auth token is invalid", async () => {
        vi.mocked(jwt.decode).mockReturnValue(null)

        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "executeKubectl",
                arguments: JSON.stringify({ command: "kubectl get pods" }),
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "invalid-token")
            .set("x-lobe-trace", "mock-trace")

        expect(res.status).toBe(401)
        expect(res.body).toEqual({
            body: "Invalid JWT token",
            errorType: 401,
        })
    })

    it("should respond with 405 for non-POST requests", async () => {
        const res = await request(app).get("/api/gateway")

        expect(res.status).toBe(405)
        expect(res.body).toEqual({
            body: "[gateway] only allow POST method",
            errorType: "PluginGatewayError",
        })
    })

    it("should respond with 400 for unsupported API name", async () => {
        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "unsupportedAPI",
                arguments: JSON.stringify({ command: "some command" }),
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")

        expect(res.status).toBe(400)
        expect(res.body.body).toMatch("Unsupported API name: unsupportedAPI")
    })

    it("should respond with 400 for invalid arguments", async () => {
        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "executeKubectl",
                arguments: "invalid-json",
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")

        expect(res.status).toBe(400)
        expect(res.body.body).toMatch("Invalid JSON in arguments")
    })

    it("should respond with 400 for missing fields", async () => {
        const res = await request(app)
            .post("/api/gateway")
            .send({
                arguments: JSON.stringify({ command: "kubectl get pods" }), // Missing apiName
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")

        expect(res.status).toBe(400)
        expect(res.body).toEqual({
            errors: [
                {
                    location: "body",
                    msg: "API name must be a string",
                    path: "apiName",
                    type: "field",
                    value: undefined,
                },
            ],
        })
    })

    it("should respond with 401 if client in accessToken is invalid", async () => {
        vi.mocked(jwt.decode).mockImplementation((token) => {
            if (token === "mock-token") {
                return { accessToken: "inner-mock-token" }
            }
            return null
        })

        vi.mocked(jwt.verify).mockImplementation(
            (token, key, options, callback) => {
                if (token === "inner-mock-token") {
                    callback(null, {
                        azp: "invalid-client",
                        exp: Math.floor(Date.now() / 1000) + 60,
                    })
                } else {
                    callback(new Error("Invalid token"))
                }
            }
        )

        const res = await request(app)
            .post("/api/gateway")
            .send({
                apiName: "executeKubectl",
                arguments: JSON.stringify({ command: "kubectl get pods" }),
            })
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")

        expect(res.status).toBe(401)
        expect(res.body).toEqual({
            body: "Invalid client in accessToken",
            errorType: 401,
        })
    })
})
