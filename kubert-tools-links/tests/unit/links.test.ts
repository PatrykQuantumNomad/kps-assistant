import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import { Request, Response } from "express"
import linksHandler from "../../src/api/links"

// Mock environment variables
vi.mock("../../src/config", () => ({
    KEYCLOAK_CLIENT_ID: "lobechat",
    KEYCLOAK_ISSUER_URL: "http://keycloak.mock",
}))

vi.mock("../../src/utils/tokenUtils")

describe("linksHandler", () => {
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
            url: "/api/links",
            body: {                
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

        await linksHandler(req as Request, res as Response)

        expect(statusMock).toHaveBeenCalledWith(200)
        expect(setHeaderMock).toHaveBeenCalledWith(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        expect(sendMock).toHaveBeenCalledWith("success")
    })
})
