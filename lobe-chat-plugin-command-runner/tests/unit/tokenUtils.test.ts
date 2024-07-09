import { describe, it, expect, vi, beforeEach } from "vitest"
import jwt, { TokenExpiredError } from "jsonwebtoken"
import { validateAndDecodeToken } from "../../src/utils/tokenUtils"
import { ApiError } from "../../src/utils/errors"

vi.mock("jsonwebtoken")

const KEYCLOAK_ISSUER_URL = "https://your-keycloak-url/realms/your-realm"
const KEYCLOAK_PREFIX_ROLE = "kubert-assistant-"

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
import { default as mockJwksClient } from "jwks-rsa"

describe("validateAndDecodeToken", () => {
    const mockToken = "mock-token"
    const mockAccessToken = "mock-access-token"
    const validDecodedToken = { accessToken: mockAccessToken }
    const validDecodedAccessToken = {
        azp: "lobechat",
        resource_access: {
            lobechat: {
                roles: ["kubert-assistant-view"],
            },
        },
    }

    beforeEach(() => {
        vi.resetAllMocks()
    })

    it("should throw an error if the outer token is invalid", async () => {
        vi.mocked(jwt.decode).mockReturnValue(null)

        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow(ApiError)
        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow("Invalid JWT token")
    })

    it("should throw an error if the accessToken is missing", async () => {
        vi.mocked(jwt.decode).mockReturnValue({})

        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow(ApiError)
        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow("Missing accessToken in JWT token")
    })

    it("should throw an error if the accessToken is invalid", async () => {
        vi.mocked(jwt.decode)
            .mockImplementationOnce(() => validDecodedToken) // Mock jwt.decode for the outer token to return validDecodedToken
            .mockImplementationOnce(() => null) // Mock jwt.decode for the accessToken to return null

        // Mock jwt.verify to call the callback with an error
        vi.mocked(jwt.verify).mockImplementation(
            (token, getKey, options, callback) => {
                callback(new Error("Invalid accessToken"), null)
            }
        )

        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow("Invalid Access Token")
    })

    it("should throw an error if the client in the accessToken is invalid", async () => {
        const invalidClientAccessToken = {
            azp: "invalid-client",
            exp: Math.floor(Date.now() / 1000) + 60,
        }
        vi.mocked(jwt.decode)
            .mockImplementationOnce(() => validDecodedToken)
            .mockImplementationOnce(() => invalidClientAccessToken)

        // Mock jwt.verify to call the callback with the invalid client access token
        vi.mocked(jwt.verify).mockImplementation(
            (token, getKey, options, callback) => {
                callback(null, invalidClientAccessToken)
            }
        )

        await expect(
            validateAndDecodeToken(
                mockToken,
                KEYCLOAK_ISSUER_URL,
                "lobechat",
                KEYCLOAK_PREFIX_ROLE
            )
        ).rejects.toThrow("Invalid client in accessToken")
    })

    it("should return the decoded accessToken if it is valid", async () => {
        vi.mocked(jwt.decode)
            .mockImplementationOnce(() => validDecodedToken)
            .mockImplementationOnce(() => validDecodedAccessToken)

        vi.mocked(jwt.verify).mockImplementation(
            (token, getKey, options, callback) => {
                callback(null, validDecodedAccessToken)
            }
        )

        const result = await validateAndDecodeToken(
            mockToken,
            KEYCLOAK_ISSUER_URL,
            "lobechat",
            KEYCLOAK_PREFIX_ROLE
        )
        expect(result).toEqual(validDecodedAccessToken)
    })
})
