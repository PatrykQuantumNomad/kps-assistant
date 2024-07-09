import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import { Request, Response } from "express"
import fetchResult from "../../src/api/fetch"
import { ApiError } from "../../src/utils/errors"
import gatewayHandler from "../../src/api/gateway"
import * as config from "../../src/config"
import createFetchMock from "vitest-fetch-mock"

// Mock environment variables
vi.mock("../../src/config", () => ({
    KEYCLOAK_CLIENT_ID: "lobechat",
    KEYCLOAK_ISSUER_URL: "http://keycloak.mock",
    KEYCLOAK_PREFIX_ROLE: "kubert-assistant-",
    BASE_URL_KUBECTL: "http://mock-kubectl-service",
    BASE_URL_POPEYE: "http://mock-popeye-service",
    BASE_URL_COST: "http://mock-cost-service",
    BASE_URL_HELM: "http://mock-helm-service",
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

vi.mock("../../src/api/fetch")
vi.mock("../../src/utils/tokenUtils")

describe("gatewayHandler", () => {
    let req: Partial<Request>
    let res: Partial<Response>
    let statusMock
    let sendMock
    let setHeaderMock

    beforeEach(() => {
        statusMock = vi.fn().mockReturnThis()
        sendMock = vi.fn()
        setHeaderMock = vi.fn().mockReturnThis()

        req = {
            method: "POST",
            url: "/api/gateway",
            body: {
                apiName: "executeKubectl",
                arguments: JSON.stringify({ command: "kubectl get pods" }),
            },
            headers: {
                "x-lobe-chat-auth": "mock-token",
                "x-lobe-trace": "mock-trace",
            },
            requestId: "test",
        }
        res = {
            status: statusMock,
            send: sendMock,
            setHeader: setHeaderMock,
        }
    })

    afterEach(() => {
        vi.resetAllMocks()
    })

    it("should respond with 200 and the API response", async () => {
        vi.mocked(fetchResult).mockResolvedValue("success")

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(200)
        expect(setHeaderMock).toHaveBeenCalledWith(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        expect(sendMock).toHaveBeenCalledWith("success")
    })

    it("should respond with 400 for unsupported API name", async () => {
        req.body.apiName = "unsupportedAPI"

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(400)
        expect(sendMock).toHaveBeenCalledWith({
            body: "[RequestId: test], [TraceId: mock-trace], Unsupported API name: unsupportedAPI",
            errorType: 400,
        })
    })

    it("should respond with 400 for invalid JSON in arguments", async () => {
        req.body.arguments = "invalid-json"

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(400)
        expect(sendMock).toHaveBeenCalledWith({
            body: "[RequestId: test], [TraceId: mock-trace], Invalid JSON in arguments",
            errorType: 400,
        })
    })

    it("should handle ApiError and respond with the correct status and message", async () => {
        vi.mocked(fetchResult).mockRejectedValue(
            new ApiError(500, "Internal Error")
        )

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(500)
        expect(sendMock).toHaveBeenCalledWith({
            body: "Internal Error",
            errorType: 500,
        })
    })

    it("should handle unexpected errors and respond with status 500", async () => {
        vi.mocked(fetchResult).mockRejectedValue(new Error("Unexpected Error"))

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(500)
        expect(sendMock).toHaveBeenCalledWith({
            body: "Internal Server Error",
            errorType: "PluginGatewayError",
        })
    })

    it("should respond with 400 when apiName is missing in the request payload", async () => {
        delete req.body.apiName

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(400)
        expect(sendMock).toHaveBeenCalledWith({
            body: "[RequestId: test], [TraceId: mock-trace], Unsupported API name: undefined",
            errorType: 400,
        })
    })

    it("should respond with 400 when arguments are missing in the request payload", async () => {
        delete req.body.arguments

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(400)
        expect(sendMock).toHaveBeenCalledWith({
            body: "[RequestId: test], [TraceId: mock-trace], Invalid JSON in arguments",
            errorType: 400,
        })
    })

    it("should respond with 400 when command is missing in parsed arguments", async () => {
        req.body.arguments = JSON.stringify({})

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(400)
        expect(sendMock).toHaveBeenCalledWith({
            body: "[RequestId: test], [TraceId: mock-trace], Missing required command in arguments",
            errorType: 400,
        })
    })

    it("should handle unexpected errors and respond with status 500", async () => {
        vi.mocked(fetchResult).mockRejectedValue(new Error("Unexpected Error"))

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(500)
        expect(sendMock).toHaveBeenCalledWith({
            body: "Internal Server Error",
            errorType: "PluginGatewayError",
        })
    })

    it("should respond with 401 if x-lobe-chat-auth header is missing", async () => {
        if (req.headers) {
            delete req.headers["x-lobe-chat-auth"]
        }

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(401)
        expect(sendMock).toHaveBeenCalledWith({
            body: "Missing security header",
            errorType: 401,
        })
    })

    it("should respond with 500 for invalid API URL", async () => {
        // Mock the getApiUrl function to return an empty string
        const getApiUrlSpy = vi
            .spyOn(config, "getApiUrl")
            .mockReturnValueOnce("")

        await gatewayHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(500)
        expect(sendMock).toHaveBeenCalledWith({
            body: "Internal Server Error",
            errorType: "PluginGatewayError",
        })
    })
})
