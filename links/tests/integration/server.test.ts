import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import request from "supertest"
import jwt from "jsonwebtoken"
import app from "../../src/server"

// Mock the configuration module
vi.mock("../../src/config", () => ({
    KEYCLOAK_CLIENT_ID: "lobechat",
    KEYCLOAK_ISSUER_URL: "http://keycloak.mock",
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
        vi.resetAllMocks()
    })

    it("should respond to POST /api/gateway with 200 status", async () => {
        const res = await request(app)
            .post("/api/links")
            .send({})
            .set("Content-Type", "application/json")
            .set("x-lobe-chat-auth", "mock-token")
            .set("x-lobe-trace", "mock-trace")
        expect(res.status).toBe(200)
    })
})
